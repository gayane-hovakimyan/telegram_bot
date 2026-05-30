from aiogram import Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

import db
from i18n import t
from keyboards import main_menu

router = Router()


@router.message()
async def catch_all(message: Message, state: FSMContext) -> None:
    """Reached only when no other handler matched and no FSM state is active."""
    # If we're inside an FSM state, an unmatched message means the user sent
    # something unexpected (e.g. a photo). Just re-prompt by ignoring it.
    current = await state.get_state()
    if current is not None:
        return
    lang = await db.get_user_lang(message.from_user.id)
    await message.answer(t("use_menu", lang), reply_markup=main_menu(lang))
