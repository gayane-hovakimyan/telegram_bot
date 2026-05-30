from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

import db
from i18n import LANGS, t
from keyboards import (
    language_picker,
    language_picker_with_back,
    main_menu,
    remove_bottom_kb,
)
from states import Onboarding

router = Router()


async def show_main_menu(message_or_cq, lang: str, prefix: str = "") -> None:
    """Send the main menu. Accepts either Message or CallbackQuery."""
    text = (f"{prefix}\n\n" if prefix else "") + t("menu_prompt", lang)
    if isinstance(message_or_cq, CallbackQuery):
        await message_or_cq.bot.send_message(
            message_or_cq.from_user.id, text, reply_markup=main_menu(lang)
        )
    else:
        await message_or_cq.answer(text, reply_markup=main_menu(lang))


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    user = await db.get_user(message.from_user.id)

    if user and user.get("interface_lang"):
        lang = user["interface_lang"]
        await message.answer("⁣", reply_markup=remove_bottom_kb())
        await show_main_menu(message, lang, prefix=t("welcome_intro", lang))
        return

    # New user — ask language first (this single screen is trilingual).
    await message.answer("Welcome! 👋", reply_markup=remove_bottom_kb())
    await state.set_state(Onboarding.lang)
    await message.answer(t("choose_language", "en"), reply_markup=language_picker("lang"))


@router.callback_query(Onboarding.lang, F.data.startswith("lang:"))
async def onb_lang(cq: CallbackQuery, state: FSMContext) -> None:
    lang = cq.data.split(":", 1)[1]
    if lang not in LANGS:
        await cq.answer("Unknown language")
        return
    await db.upsert_user_lang(cq.from_user.id, lang)
    await state.clear()
    try:
        await cq.message.edit_text(t("welcome_intro", lang))
    except Exception:
        pass
    await cq.bot.send_message(
        cq.from_user.id, t("menu_prompt", lang), reply_markup=main_menu(lang)
    )
    await cq.answer()


# ---------------------------------------------------------------------------
# Main menu callbacks
# ---------------------------------------------------------------------------

@router.callback_query(F.data == "go:main")
async def go_main(cq: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    lang = await db.get_user_lang(cq.from_user.id)
    await cq.answer()
    try:
        await cq.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    await cq.bot.send_message(
        cq.from_user.id, t("menu_prompt", lang), reply_markup=main_menu(lang)
    )


@router.callback_query(F.data == "m:help")
async def menu_help(cq: CallbackQuery) -> None:
    lang = await db.get_user_lang(cq.from_user.id)
    await cq.answer()
    await cq.bot.send_message(
        cq.from_user.id, t("help_text", lang), reply_markup=main_menu(lang)
    )


@router.callback_query(F.data == "m:lang")
async def menu_lang(cq: CallbackQuery) -> None:
    lang = await db.get_user_lang(cq.from_user.id)
    await cq.answer()
    await cq.bot.send_message(
        cq.from_user.id,
        t("choose_language", lang),
        reply_markup=language_picker_with_back(lang, prefix="setlang"),
    )


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

@router.message(Command("menu"))
async def cmd_menu(message: Message, state: FSMContext) -> None:
    await state.clear()
    lang = await db.get_user_lang(message.from_user.id)
    await show_main_menu(message, lang)


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    lang = await db.get_user_lang(message.from_user.id)
    await message.answer(t("help_text", lang), reply_markup=main_menu(lang))
