from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery

import db
from i18n import LANGS, t
from keyboards import main_menu

router = Router()


@router.callback_query(F.data.startswith("setlang:"))
async def set_lang(cq: CallbackQuery, state: FSMContext) -> None:
    new_lang = cq.data.split(":", 1)[1]
    if new_lang not in LANGS:
        await cq.answer("Unknown language")
        return
    await db.upsert_user_lang(cq.from_user.id, new_lang)
    await state.clear()
    await cq.answer(t("lang_changed", new_lang))
    try:
        await cq.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    await cq.bot.send_message(
        cq.from_user.id,
        f"{t('lang_changed', new_lang)}\n\n{t('menu_prompt', new_lang)}",
        reply_markup=main_menu(new_lang),
    )
