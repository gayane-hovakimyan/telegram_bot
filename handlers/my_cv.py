import os

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import BufferedInputFile, CallbackQuery

import db
from i18n import t
from keyboards import (
    confirm_delete_kb,
    main_menu,
    my_cv_actions,
    palette_picker_with_back,
    template_picker_with_back,
)
from services.pdf import PALETTES, TEMPLATES, build_cv_pdf
from states import CreateCV

router = Router()


def _format_cv_summary(
    user: dict,
    work: list[dict],
    edu: list[dict],
    languages: list[dict],
    lang: str,
) -> str:
    empty = t("field_empty", lang)
    lines = [t("my_cv_title", lang), ""]

    def row(label_key: str, value):
        label = t(label_key, lang)
        return f"• {label}: {value if value else empty}"

    lines.append(row("field_name", user.get("full_name")))
    if user.get("job_title"):
        lines.append(row("field_job_title", user.get("job_title")))
    lines.append(row("field_email", user.get("email")))
    if user.get("phone"):
        lines.append(row("field_phone", user.get("phone")))
    lines.append(row("field_location", user.get("location")))
    if user.get("linkedin"):
        lines.append(row("field_linkedin", user.get("linkedin")))
    if user.get("github"):
        lines.append(row("field_github", user.get("github")))
    if user.get("photo_path") and os.path.exists(user["photo_path"]):
        lines.append(row("field_photo", t("field_photo_attached", lang)))
    if user.get("profile_summary"):
        lines.append(row("field_profile", user.get("profile_summary")))
    if user.get("dob"):
        lines.append(row("field_dob", user.get("dob")))
    if user.get("place_of_birth"):
        lines.append(row("field_pob", user.get("place_of_birth")))
    if user.get("nationality"):
        lines.append(row("field_nationality", user.get("nationality")))
    lines.append(row("field_tech_skills", user.get("technical_skills")))
    lines.append(row("field_soft_skills", user.get("soft_skills")))

    # Languages — structured rows preferred; fall back to free-form text
    lines.append("")
    lines.append(f"{t('field_languages', lang)}:")
    if languages:
        for lg in languages:
            head = lg.get("name") or empty
            level = lg.get("level") or ""
            lines.append(f"  · {head}{f'  ({level})' if level else ''}")
    elif user.get("spoken_languages"):
        lines.append(f"  · {user['spoken_languages']}")
    else:
        lines.append(f"  {empty}")

    lines.append("")
    lines.append(f"{t('field_work', lang)}:")
    if work:
        for w in work:
            head = " — ".join(p for p in (w.get("position"), w.get("company")) if p) or empty
            period = w.get("period") or ""
            lines.append(f"  · {head}{f'  ({period})' if period else ''}")
    else:
        lines.append(f"  {empty}")

    lines.append("")
    lines.append(f"{t('field_education', lang)}:")
    if edu:
        for e in edu:
            head = ", ".join(p for p in (e.get("degree"), e.get("institution")) if p) or empty
            period = e.get("period") or ""
            lines.append(f"  · {head}{f'  ({period})' if period else ''}")
    else:
        lines.append(f"  {empty}")

    # Template currently selected
    tpl = user.get("cv_template") or "minimal"
    lines.append("")
    lines.append(row("field_template", t(f"template_{tpl}", lang)))

    return "\n".join(line for line in lines if line is not None)


@router.callback_query(F.data == "m:mycv")
async def cb_my_cv(cq: CallbackQuery) -> None:
    lang = await db.get_user_lang(cq.from_user.id)
    await cq.answer()
    if not await db.has_cv_content(cq.from_user.id):
        await cq.bot.send_message(
            cq.from_user.id, t("no_cv_yet", lang), reply_markup=main_menu(lang)
        )
        return

    user = await db.get_user(cq.from_user.id) or {}
    work = await db.list_work(cq.from_user.id)
    edu = await db.list_education(cq.from_user.id)
    languages = await db.list_languages(cq.from_user.id)
    summary = _format_cv_summary(user, work, edu, languages, lang)
    await cq.bot.send_message(cq.from_user.id, summary, reply_markup=my_cv_actions(lang))


async def _render_and_send(cq: CallbackQuery, lang: str) -> None:
    user = await db.get_user(cq.from_user.id) or {}
    work = await db.list_work(cq.from_user.id)
    edu = await db.list_education(cq.from_user.id)
    languages = await db.list_languages(cq.from_user.id)
    pdf_bytes = build_cv_pdf(
        user, work, edu, lang,
        palette_key=user.get("cv_palette"),
        template_key=user.get("cv_template"),
        languages=languages,
    )
    safe_name = (user.get("full_name") or "cv").strip().replace(" ", "_") or "cv"
    await cq.bot.send_document(
        cq.from_user.id,
        document=BufferedInputFile(pdf_bytes, filename=f"{safe_name}_CV.pdf"),
        caption=t("pdf_ready", lang),
    )
    await cq.bot.send_message(cq.from_user.id, t("menu_prompt", lang), reply_markup=main_menu(lang))


@router.callback_query(F.data == "mycv:regen")
async def cb_regen(cq: CallbackQuery) -> None:
    lang = await db.get_user_lang(cq.from_user.id)
    await cq.answer()
    await _render_and_send(cq, lang)


# ----- Palette change -----

@router.callback_query(F.data == "mycv:palette")
async def cb_palette_prompt(cq: CallbackQuery) -> None:
    lang = await db.get_user_lang(cq.from_user.id)
    await cq.answer()
    await cq.bot.send_message(
        cq.from_user.id,
        t("change_palette_prompt", lang),
        reply_markup=palette_picker_with_back(lang, prefix="mycv:pal"),
    )


@router.callback_query(F.data.startswith("mycv:pal:"))
async def cb_palette_apply(cq: CallbackQuery) -> None:
    palette_key = cq.data.rsplit(":", 1)[1]
    if palette_key not in PALETTES:
        await cq.answer("Unknown palette")
        return
    await db.update_user_field(cq.from_user.id, "cv_palette", palette_key)
    lang = await db.get_user_lang(cq.from_user.id)
    await cq.answer(t("palette_changed", lang))
    try:
        await cq.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    await _render_and_send(cq, lang)


# ----- Template change -----

@router.callback_query(F.data == "mycv:template")
async def cb_template_prompt(cq: CallbackQuery) -> None:
    lang = await db.get_user_lang(cq.from_user.id)
    await cq.answer()
    await cq.bot.send_message(
        cq.from_user.id,
        t("change_template_prompt", lang),
        reply_markup=template_picker_with_back(lang, prefix="mycv:tpl"),
    )


@router.callback_query(F.data.startswith("mycv:tpl:"))
async def cb_template_apply(cq: CallbackQuery) -> None:
    template_key = cq.data.rsplit(":", 1)[1]
    if template_key not in TEMPLATES:
        await cq.answer("Unknown template")
        return
    await db.update_user_field(cq.from_user.id, "cv_template", template_key)
    lang = await db.get_user_lang(cq.from_user.id)
    await cq.answer(t("template_changed", lang))
    try:
        await cq.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    await _render_and_send(cq, lang)


# ----- Edit / Delete -----

@router.callback_query(F.data == "mycv:edit")
async def cb_edit(cq: CallbackQuery, state: FSMContext) -> None:
    """Re-enter the create flow from the top. Each step overwrites the stored
    value (or sets NULL on /skip). Loop sections are wiped before re-entry."""
    lang = await db.get_user_lang(cq.from_user.id)
    await cq.answer()
    await state.clear()
    await state.set_state(CreateCV.full_name)
    try:
        await cq.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    await cq.bot.send_message(cq.from_user.id, t("ask_full_name", lang))


@router.callback_query(F.data == "mycv:delete")
async def cb_delete_prompt(cq: CallbackQuery) -> None:
    lang = await db.get_user_lang(cq.from_user.id)
    await cq.answer()
    await cq.bot.send_message(
        cq.from_user.id, t("confirm_delete_q", lang), reply_markup=confirm_delete_kb(lang)
    )


@router.callback_query(F.data == "mycv:delete:yes")
async def cb_delete_confirm(cq: CallbackQuery) -> None:
    lang = await db.get_user_lang(cq.from_user.id)
    # Best-effort delete of stored photo on disk.
    user = await db.get_user(cq.from_user.id) or {}
    photo_path = user.get("photo_path")
    if photo_path and os.path.exists(photo_path):
        try:
            os.remove(photo_path)
        except OSError:
            pass
    await db.clear_cv(cq.from_user.id)
    await cq.answer()
    try:
        await cq.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    await cq.bot.send_message(
        cq.from_user.id, t("cv_deleted", lang), reply_markup=main_menu(lang)
    )
