"""The main CV-creation flow.

Linear Q&A through personal info, optional photo, summary, personal details,
skills, then three looping sections (languages, work experience, education).
Final two steps are a template picker and a palette picker before PDF delivery.

State persistence rules:
- Scalar fields on `users` persist immediately via `db.update_user_field`.
  This means a user can /cancel halfway and pick up where they left off.
- Loop entries (languages, work, education) buffer in FSM state and flush to
  their own table only after all sub-fields are collected. /cancel mid-entry
  drops the partial entry — entries are either complete or absent.
"""

from __future__ import annotations

import os
import re
from typing import Any, Optional

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import BufferedInputFile, CallbackQuery, Message

import db
from i18n import t
from keyboards import (
    language_level_picker,
    main_menu,
    palette_picker,
    template_picker,
    yes_no_kb,
)
from services.pdf import PALETTES, TEMPLATES, build_cv_pdf
from states import CreateCV

router = Router()

# Roughly RFC-2822-ish, but we keep it permissive on purpose.
_EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")

# Photos are saved next to the database, one file per user (overwritten on
# re-upload). Kept out of git via .gitignore (the *.db rule also covers this).
_PHOTOS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "photos")
_PHOTOS_DIR = os.path.normpath(_PHOTOS_DIR)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

async def _lang(user_id: int) -> str:
    return await db.get_user_lang(user_id)


def _is_skip(text: Optional[str]) -> bool:
    return bool(text) and text.strip().lower() == "/skip"


def _value_or_none(message: Message) -> Optional[str]:
    text = (message.text or "").strip()
    if _is_skip(text):
        return None
    return text or None


async def _advance(
    message: Message,
    state: FSMContext,
    next_state,
    prompt_key: str,
    reply_markup=None,
    **fmt,
) -> None:
    lang = await _lang(message.from_user.id)
    await state.set_state(next_state)
    await message.answer(t(prompt_key, lang, **fmt), reply_markup=reply_markup)


async def _update_buf(state: FSMContext, key: str, field: str, value: Any) -> dict:
    data = await state.get_data()
    buf: dict = dict(data.get(key, {}))
    buf[field] = value
    await state.update_data({key: buf})
    return buf


# ---------------------------------------------------------------------------
# Entry & /cancel
# ---------------------------------------------------------------------------

@router.callback_query(F.data == "m:create")
async def cb_start_create(cq: CallbackQuery, state: FSMContext) -> None:
    lang = await _lang(cq.from_user.id)
    await state.clear()
    await state.set_state(CreateCV.full_name)
    await cq.answer()
    try:
        await cq.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    await cq.bot.send_message(cq.from_user.id, t("ask_full_name", lang))


@router.message(CreateCV(), Command("cancel"))
async def cmd_cancel_in_flow(message: Message, state: FSMContext) -> None:
    lang = await _lang(message.from_user.id)
    await state.clear()
    await message.answer(t("cancelled", lang), reply_markup=main_menu(lang))


# ---------------------------------------------------------------------------
# Personal info — linear chain
# ---------------------------------------------------------------------------

@router.message(CreateCV.full_name)
async def st_full_name(message: Message, state: FSMContext) -> None:
    await db.update_user_field(message.from_user.id, "full_name", _value_or_none(message))
    await _advance(message, state, CreateCV.job_title, "ask_job_title")


@router.message(CreateCV.job_title)
async def st_job_title(message: Message, state: FSMContext) -> None:
    await db.update_user_field(message.from_user.id, "job_title", _value_or_none(message))
    await _advance(message, state, CreateCV.email, "ask_email")


@router.message(CreateCV.email)
async def st_email(message: Message, state: FSMContext) -> None:
    text = (message.text or "").strip()
    if _is_skip(text):
        await db.update_user_field(message.from_user.id, "email", None)
        await _advance(message, state, CreateCV.phone, "ask_phone")
        return
    if not _EMAIL_RE.match(text):
        lang = await _lang(message.from_user.id)
        await message.answer(t("validation_email", lang))
        return
    await db.update_user_field(message.from_user.id, "email", text)
    await _advance(message, state, CreateCV.phone, "ask_phone")


@router.message(CreateCV.phone)
async def st_phone(message: Message, state: FSMContext) -> None:
    await db.update_user_field(message.from_user.id, "phone", _value_or_none(message))
    await _advance(message, state, CreateCV.location, "ask_location")


@router.message(CreateCV.location)
async def st_location(message: Message, state: FSMContext) -> None:
    await db.update_user_field(message.from_user.id, "location", _value_or_none(message))
    await _advance(message, state, CreateCV.linkedin, "ask_linkedin")


@router.message(CreateCV.linkedin)
async def st_linkedin(message: Message, state: FSMContext) -> None:
    await db.update_user_field(message.from_user.id, "linkedin", _value_or_none(message))
    await _advance(message, state, CreateCV.github, "ask_github")


@router.message(CreateCV.github)
async def st_github(message: Message, state: FSMContext) -> None:
    await db.update_user_field(message.from_user.id, "github", _value_or_none(message))
    # Move on to photo. Photo state has a dedicated handler below since it
    # accepts a photo Message rather than text.
    await _advance(message, state, CreateCV.photo, "ask_photo")


# ---------------------------------------------------------------------------
# Photo upload (accepts a Telegram photo or /skip)
# ---------------------------------------------------------------------------

async def _save_photo(bot, message: Message) -> Optional[str]:
    """Download the largest version of an incoming photo, center-square crop,
    and save as JPEG at photos/<telegram_id>.jpg. Returns the absolute path."""
    if not message.photo:
        return None
    os.makedirs(_PHOTOS_DIR, exist_ok=True)
    photo = message.photo[-1]  # largest
    file = await bot.get_file(photo.file_id)
    dest = os.path.join(_PHOTOS_DIR, f"{message.from_user.id}.jpg")
    await bot.download_file(file.file_path, destination=dest)

    # Best-effort center-square crop with Pillow. If Pillow isn't installed the
    # PDF rendering uses the image as-is (potentially non-square).
    try:
        from PIL import Image, ImageOps  # type: ignore

        img = Image.open(dest)
        img = ImageOps.exif_transpose(img).convert("RGB")
        w, h = img.size
        m = min(w, h)
        left, top = (w - m) // 2, (h - m) // 2
        img = img.crop((left, top, left + m, top + m))
        img = img.resize((400, 400))
        img.save(dest, "JPEG", quality=88, optimize=True)
    except Exception:
        pass  # leave the raw download in place
    return dest


@router.message(CreateCV.photo, F.photo)
async def st_photo_image(message: Message, state: FSMContext) -> None:
    lang = await _lang(message.from_user.id)
    path = await _save_photo(message.bot, message)
    if path:
        await db.update_user_field(message.from_user.id, "photo_path", path)
        await message.answer(t("photo_received", lang))
    await _advance(message, state, CreateCV.profile_summary, "ask_profile_summary")


@router.message(CreateCV.photo)
async def st_photo_other(message: Message, state: FSMContext) -> None:
    # Skip or any non-photo text → don't save, advance.
    text = (message.text or "").strip()
    lang = await _lang(message.from_user.id)
    if _is_skip(text) or not text:
        # User explicitly skipped — clear any previously stored photo path.
        await db.update_user_field(message.from_user.id, "photo_path", None)
        await _advance(message, state, CreateCV.profile_summary, "ask_profile_summary")
        return
    # Non-photo, non-skip input — gently re-prompt.
    await message.answer(t("photo_invalid", lang))


# ---------------------------------------------------------------------------
# Profile summary + personal details
# ---------------------------------------------------------------------------

@router.message(CreateCV.profile_summary)
async def st_profile(message: Message, state: FSMContext) -> None:
    await db.update_user_field(message.from_user.id, "profile_summary", _value_or_none(message))
    await _advance(message, state, CreateCV.dob, "ask_dob")


@router.message(CreateCV.dob)
async def st_dob(message: Message, state: FSMContext) -> None:
    await db.update_user_field(message.from_user.id, "dob", _value_or_none(message))
    await _advance(message, state, CreateCV.place_of_birth, "ask_place_of_birth")


@router.message(CreateCV.place_of_birth)
async def st_place_of_birth(message: Message, state: FSMContext) -> None:
    await db.update_user_field(message.from_user.id, "place_of_birth", _value_or_none(message))
    await _advance(message, state, CreateCV.nationality, "ask_nationality")


@router.message(CreateCV.nationality)
async def st_nationality(message: Message, state: FSMContext) -> None:
    await db.update_user_field(message.from_user.id, "nationality", _value_or_none(message))
    await _advance(message, state, CreateCV.technical_skills, "ask_technical_skills")


# ---------------------------------------------------------------------------
# Skills + languages loop
# ---------------------------------------------------------------------------

@router.message(CreateCV.technical_skills)
async def st_tech_skills(message: Message, state: FSMContext) -> None:
    await db.update_user_field(message.from_user.id, "technical_skills", _value_or_none(message))
    await _advance(message, state, CreateCV.soft_skills, "ask_soft_skills")


@router.message(CreateCV.soft_skills)
async def st_soft_skills(message: Message, state: FSMContext) -> None:
    await db.update_user_field(message.from_user.id, "soft_skills", _value_or_none(message))
    # Entering the language loop — wipe any previously stored languages so
    # re-running the flow doesn't double the list. (Same pattern for work/edu
    # further down.)
    await db.clear_languages(message.from_user.id)
    await _advance(message, state, CreateCV.language_name, "ask_language_name")


@router.message(CreateCV.language_name)
async def st_language_name(message: Message, state: FSMContext) -> None:
    text = _value_or_none(message)
    lang_ui = await _lang(message.from_user.id)
    if not text:
        # Skipped → no entry; move directly to language_more gate so user can
        # still bail out without an empty row.
        await state.set_state(CreateCV.language_more)
        await message.answer(t("ask_language_more", lang_ui), reply_markup=yes_no_kb(lang_ui, "lang_more"))
        return
    await state.update_data(_lang_buf={"name": text})
    await state.set_state(CreateCV.language_level)
    await message.answer(
        t("ask_language_level", lang_ui, name=text),
        reply_markup=language_level_picker(lang_ui, prefix="lvl"),
    )


@router.callback_query(CreateCV.language_level, F.data.startswith("lvl:"))
async def cb_language_level(cq: CallbackQuery, state: FSMContext) -> None:
    level = cq.data.split(":", 1)[1]
    if level == "_skip":
        level_value: Optional[str] = None
    elif level in db.LANGUAGE_LEVELS:
        level_value = level
    else:
        await cq.answer("Unknown level")
        return

    data = await state.get_data()
    buf = data.get("_lang_buf", {})
    name = buf.get("name")
    if name:
        await db.add_language(cq.from_user.id, name=name, level=level_value)
    await state.update_data(_lang_buf={})
    lang_ui = await _lang(cq.from_user.id)
    await cq.answer()
    try:
        await cq.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    await state.set_state(CreateCV.language_more)
    await cq.bot.send_message(
        cq.from_user.id,
        t("ask_language_more", lang_ui),
        reply_markup=yes_no_kb(lang_ui, "lang_more"),
    )


@router.callback_query(CreateCV.language_more, F.data.startswith("lang_more:"))
async def cb_language_more(cq: CallbackQuery, state: FSMContext) -> None:
    choice = cq.data.split(":", 1)[1]
    lang_ui = await _lang(cq.from_user.id)
    await cq.answer()
    try:
        await cq.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    if choice == "yes":
        await state.set_state(CreateCV.language_name)
        await cq.bot.send_message(cq.from_user.id, t("ask_language_name", lang_ui))
    else:
        await db.clear_work(cq.from_user.id)
        await db.clear_education(cq.from_user.id)
        await state.update_data(_work_buf={})
        await state.set_state(CreateCV.work_position)
        await cq.bot.send_message(cq.from_user.id, t("ask_work_position", lang_ui))


# ---------------------------------------------------------------------------
# Work experience loop
# ---------------------------------------------------------------------------

@router.message(CreateCV.work_position)
async def st_work_position(message: Message, state: FSMContext) -> None:
    await _update_buf(state, "_work_buf", "position", _value_or_none(message))
    await _advance(message, state, CreateCV.work_company, "ask_work_company")


@router.message(CreateCV.work_company)
async def st_work_company(message: Message, state: FSMContext) -> None:
    await _update_buf(state, "_work_buf", "company", _value_or_none(message))
    await _advance(message, state, CreateCV.work_period, "ask_work_period")


@router.message(CreateCV.work_period)
async def st_work_period(message: Message, state: FSMContext) -> None:
    await _update_buf(state, "_work_buf", "period", _value_or_none(message))
    await _advance(message, state, CreateCV.work_description, "ask_work_description")


@router.message(CreateCV.work_description)
async def st_work_description(message: Message, state: FSMContext) -> None:
    buf = await _update_buf(state, "_work_buf", "description", _value_or_none(message))
    if any(buf.get(k) for k in ("position", "company", "period", "description")):
        await db.add_work_entry(
            message.from_user.id,
            position=buf.get("position"),
            company=buf.get("company"),
            period=buf.get("period"),
            description=buf.get("description"),
        )
    await state.update_data(_work_buf={})
    lang = await _lang(message.from_user.id)
    await state.set_state(CreateCV.work_more)
    await message.answer(t("ask_work_more", lang), reply_markup=yes_no_kb(lang, "work_more"))


@router.callback_query(CreateCV.work_more, F.data.startswith("work_more:"))
async def cb_work_more(cq: CallbackQuery, state: FSMContext) -> None:
    choice = cq.data.split(":", 1)[1]
    lang = await _lang(cq.from_user.id)
    await cq.answer()
    try:
        await cq.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    if choice == "yes":
        await state.update_data(_work_buf={})
        await state.set_state(CreateCV.work_position)
        await cq.bot.send_message(cq.from_user.id, t("ask_work_position", lang))
    else:
        await state.update_data(_edu_buf={})
        await state.set_state(CreateCV.edu_institution)
        await cq.bot.send_message(cq.from_user.id, t("ask_edu_institution", lang))


# ---------------------------------------------------------------------------
# Education loop
# ---------------------------------------------------------------------------

@router.message(CreateCV.edu_institution)
async def st_edu_institution(message: Message, state: FSMContext) -> None:
    await _update_buf(state, "_edu_buf", "institution", _value_or_none(message))
    await _advance(message, state, CreateCV.edu_degree, "ask_edu_degree")


@router.message(CreateCV.edu_degree)
async def st_edu_degree(message: Message, state: FSMContext) -> None:
    await _update_buf(state, "_edu_buf", "degree", _value_or_none(message))
    await _advance(message, state, CreateCV.edu_period, "ask_edu_period")


@router.message(CreateCV.edu_period)
async def st_edu_period(message: Message, state: FSMContext) -> None:
    buf = await _update_buf(state, "_edu_buf", "period", _value_or_none(message))
    if any(buf.get(k) for k in ("institution", "degree", "period")):
        await db.add_education_entry(
            message.from_user.id,
            institution=buf.get("institution"),
            degree=buf.get("degree"),
            period=buf.get("period"),
        )
    await state.update_data(_edu_buf={})
    lang = await _lang(message.from_user.id)
    await state.set_state(CreateCV.edu_more)
    await message.answer(t("ask_edu_more", lang), reply_markup=yes_no_kb(lang, "edu_more"))


@router.callback_query(CreateCV.edu_more, F.data.startswith("edu_more:"))
async def cb_edu_more(cq: CallbackQuery, state: FSMContext) -> None:
    choice = cq.data.split(":", 1)[1]
    lang = await _lang(cq.from_user.id)
    await cq.answer()
    try:
        await cq.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    if choice == "yes":
        await state.update_data(_edu_buf={})
        await state.set_state(CreateCV.edu_institution)
        await cq.bot.send_message(cq.from_user.id, t("ask_edu_institution", lang))
    else:
        # Final two pickers: template, then palette.
        await state.set_state(CreateCV.template)
        await cq.bot.send_message(
            cq.from_user.id,
            t("pick_template", lang),
            reply_markup=template_picker(lang, prefix="tpl"),
        )


# ---------------------------------------------------------------------------
# Template picker
# ---------------------------------------------------------------------------

@router.callback_query(CreateCV.template, F.data.startswith("tpl:"))
async def cb_template(cq: CallbackQuery, state: FSMContext) -> None:
    template_key = cq.data.split(":", 1)[1]
    if template_key not in TEMPLATES:
        await cq.answer("Unknown template")
        return
    await db.update_user_field(cq.from_user.id, "cv_template", template_key)
    lang = await _lang(cq.from_user.id)
    await cq.answer()
    try:
        await cq.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    await state.set_state(CreateCV.palette)
    await cq.bot.send_message(
        cq.from_user.id,
        t("pick_palette", lang),
        reply_markup=palette_picker(lang, prefix="pal"),
    )


# ---------------------------------------------------------------------------
# Palette picker
# ---------------------------------------------------------------------------

@router.callback_query(CreateCV.palette, F.data.startswith("pal:"))
async def cb_palette(cq: CallbackQuery, state: FSMContext) -> None:
    palette_key = cq.data.split(":", 1)[1]
    if palette_key not in PALETTES:
        await cq.answer("Unknown palette")
        return
    await db.update_user_field(cq.from_user.id, "cv_palette", palette_key)
    lang = await _lang(cq.from_user.id)
    await cq.answer()
    try:
        await cq.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    await state.clear()
    await _deliver_pdf(cq.bot, cq.from_user.id, lang)


# ---------------------------------------------------------------------------
# PDF delivery
# ---------------------------------------------------------------------------

async def _deliver_pdf(bot, user_id: int, lang: str) -> None:
    user = await db.get_user(user_id) or {}
    work = await db.list_work(user_id)
    education = await db.list_education(user_id)
    languages = await db.list_languages(user_id)
    pdf_bytes = build_cv_pdf(
        user, work, education, lang,
        palette_key=user.get("cv_palette"),
        template_key=user.get("cv_template"),
        languages=languages,
    )
    safe_name = (user.get("full_name") or "cv").strip().replace(" ", "_") or "cv"
    filename = f"{safe_name}_CV.pdf"
    await bot.send_document(
        user_id,
        document=BufferedInputFile(pdf_bytes, filename=filename),
        caption=t("pdf_ready", lang),
    )
    await bot.send_message(user_id, t("menu_prompt", lang), reply_markup=main_menu(lang))
