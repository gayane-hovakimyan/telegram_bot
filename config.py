import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
DATABASE_PATH = os.getenv("DATABASE_PATH", "./resume_bot.db").strip()

# Unicode font for PDF generation. ReportLab's built-in Helvetica is Latin-1 only —
# Russian and Armenian glyphs become tofu boxes without registering a Unicode TTF.
FONT_REGULAR_PATH = os.getenv("FONT_REGULAR_PATH", "/System/Library/Fonts/Helvetica.ttc").strip()
FONT_BOLD_PATH = os.getenv("FONT_BOLD_PATH", "/System/Library/Fonts/Helvetica.ttc").strip()


def assert_configured() -> None:
    missing = [k for k, v in {"BOT_TOKEN": BOT_TOKEN}.items() if not v]
    if missing:
        raise RuntimeError(
            f"Missing required env vars: {', '.join(missing)}. "
            "Copy .env.example to .env and fill in the values."
        )
    for label, path in (("FONT_REGULAR_PATH", FONT_REGULAR_PATH), ("FONT_BOLD_PATH", FONT_BOLD_PATH)):
        if not os.path.exists(path):
            raise RuntimeError(
                f"{label} points to a missing file: {path}. "
                "Edit .env to point at an installed TTF/TTC."
            )
