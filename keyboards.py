from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardRemove,
)

from i18n import LANG_NAMES, LANGS, t


def remove_bottom_kb() -> ReplyKeyboardRemove:
    return ReplyKeyboardRemove()


def _back_row(lang: str) -> list[InlineKeyboardButton]:
    return [InlineKeyboardButton(text=t("back_to_menu", lang), callback_data="go:main")]


def back_to_main_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[_back_row(lang)])


# ---------------------------------------------------------------------------
# Language picker
# ---------------------------------------------------------------------------

def language_picker(prefix: str = "lang") -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton(text=LANG_NAMES[code], callback_data=f"{prefix}:{code}")] for code in LANGS]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def language_picker_with_back(lang: str, prefix: str = "setlang") -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton(text=LANG_NAMES[code], callback_data=f"{prefix}:{code}")] for code in LANGS]
    rows.append(_back_row(lang))
    return InlineKeyboardMarkup(inline_keyboard=rows)


# ---------------------------------------------------------------------------
# Main menu
# ---------------------------------------------------------------------------

def main_menu(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t("menu_create_cv", lang), callback_data="m:create")],
            [InlineKeyboardButton(text=t("menu_my_cv", lang), callback_data="m:mycv")],
            [InlineKeyboardButton(text=t("menu_language", lang), callback_data="m:lang")],
            [InlineKeyboardButton(text=t("menu_help", lang), callback_data="m:help")],
        ]
    )


# ---------------------------------------------------------------------------
# Yes / No (work_more, edu_more)
# ---------------------------------------------------------------------------

def yes_no_kb(lang: str, prefix: str) -> InlineKeyboardMarkup:
    """Two-button keyboard with callback data `<prefix>:yes` / `<prefix>:no`."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=t("btn_add_another", lang), callback_data=f"{prefix}:yes"),
                InlineKeyboardButton(text=t("btn_done", lang), callback_data=f"{prefix}:no"),
            ]
        ]
    )


# ---------------------------------------------------------------------------
# My CV view actions
# ---------------------------------------------------------------------------

def my_cv_actions(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t("btn_regenerate", lang), callback_data="mycv:regen")],
            [InlineKeyboardButton(text=t("btn_change_template", lang), callback_data="mycv:template")],
            [InlineKeyboardButton(text=t("btn_change_palette", lang), callback_data="mycv:palette")],
            [InlineKeyboardButton(text=t("btn_edit", lang), callback_data="mycv:edit")],
            [InlineKeyboardButton(text=t("btn_delete", lang), callback_data="mycv:delete")],
            _back_row(lang),
        ]
    )


def confirm_delete_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t("btn_confirm_delete", lang), callback_data="mycv:delete:yes")],
            _back_row(lang),
        ]
    )


# ---------------------------------------------------------------------------
# Palette picker
# ---------------------------------------------------------------------------

# Imported lazily-by-name so the file stays free of cross-service imports at
# module load. Mirrors services.pdf.PALETTE_ORDER.
_PALETTE_KEYS = ["navy", "burgundy", "forest", "charcoal"]


def palette_picker(lang: str, prefix: str) -> InlineKeyboardMarkup:
    """Two-by-two grid of palette options.

    Callback data: f"{prefix}:{palette_key}".
    """
    buttons = [
        InlineKeyboardButton(text=t(f"palette_{key}", lang), callback_data=f"{prefix}:{key}")
        for key in _PALETTE_KEYS
    ]
    # Render in 2x2 grid
    rows = [buttons[0:2], buttons[2:4]]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def palette_picker_with_back(lang: str, prefix: str) -> InlineKeyboardMarkup:
    kb = palette_picker(lang, prefix)
    kb.inline_keyboard.append(_back_row(lang))
    return kb


# ---------------------------------------------------------------------------
# Template picker
# ---------------------------------------------------------------------------

_TEMPLATE_KEYS = ["minimal", "detailed"]


def template_picker(lang: str, prefix: str) -> InlineKeyboardMarkup:
    """One-column list of CV templates. Callback: f"{prefix}:{template_key}"."""
    rows = [
        [InlineKeyboardButton(text=t(f"template_{key}", lang), callback_data=f"{prefix}:{key}")]
        for key in _TEMPLATE_KEYS
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def template_picker_with_back(lang: str, prefix: str) -> InlineKeyboardMarkup:
    kb = template_picker(lang, prefix)
    kb.inline_keyboard.append(_back_row(lang))
    return kb


# ---------------------------------------------------------------------------
# Language level picker
# ---------------------------------------------------------------------------

# Mirrors db.LANGUAGE_LEVELS. Kept here so this module has no DB import.
_LEVELS = ["Native", "C2", "C1", "B2", "B1", "A2", "A1"]


def language_level_picker(lang: str, prefix: str = "lvl") -> InlineKeyboardMarkup:
    """7 level buttons in 2 rows + a Skip option."""
    row1 = [InlineKeyboardButton(text=lv, callback_data=f"{prefix}:{lv}") for lv in _LEVELS[:4]]
    row2 = [InlineKeyboardButton(text=lv, callback_data=f"{prefix}:{lv}") for lv in _LEVELS[4:]]
    skip_row = [InlineKeyboardButton(text=t("btn_skip", lang), callback_data=f"{prefix}:_skip")]
    return InlineKeyboardMarkup(inline_keyboard=[row1, row2, skip_row])
