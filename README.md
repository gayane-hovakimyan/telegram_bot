# CV Creator Telegram Bot

A multilingual Telegram bot that walks users through a guided question flow and delivers a polished PDF resume.

## Features

- 🌐 Trilingual interface: **English / Russian / Armenian**
- 💬 Step-by-step Q&A flow with `/skip` and `/cancel` shortcuts
- 🔁 Add multiple work-experience and education entries in a loop
- 🎨 **Modern two-column sidebar layout** with 4 colour palettes (Navy, Burgundy, Forest, Charcoal) — pick at the end of the flow or change anytime from “My CV”
- 💾 SQLite persistence — pick up where you left off, regenerate the PDF anytime
- 📄 PDF rendered with ReportLab on A4, Unicode-font aware

## CV sections

1. Personal info — full name, email, location, LinkedIn, GitHub
2. Technical skills
3. Soft skills
4. Spoken languages
5. Work experience (multiple entries)
6. Education (multiple entries)

## Setup

```bash
cd resume_bot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# edit .env — paste BOT_TOKEN from @BotFather
python bot.py
```

## Fonts

ReportLab's built-in fonts are Latin-only. For Russian and Armenian PDF content to render correctly, `FONT_REGULAR_PATH` and `FONT_BOLD_PATH` in `.env` must point to a TTF/TTC that covers the scripts you need.

| Script | Default macOS path | Coverage |
| --- | --- | --- |
| Latin + Cyrillic | `/System/Library/Fonts/Helvetica.ttc` | ✅ EN, ✅ RU, ❌ HY |
| Latin + Armenian | `/System/Library/Fonts/Supplemental/Mshtakan.ttc` | ✅ EN, ❌ RU, ✅ HY |
| All three | Download `DejaVuSans.ttf` + `DejaVuSans-Bold.ttf` | ✅ EN, ✅ RU, ✅ HY |

The shipped default works for English and Russian. For full Armenian support, drop a multi-script font into `assets/fonts/` and point the env vars at it.

## Commands

- `/start` — onboarding / main menu
- `/menu` — main menu
- `/cancel` — exit the current step
- `/skip` — skip an optional field

## File layout

```
bot.py                # entry point
config.py             # env loading
db.py                 # aiosqlite schema and CRUD
states.py             # FSM state groups
i18n.py               # STRINGS dict + t() function
keyboards.py          # inline keyboards
handlers/             # routers (start, create_cv, my_cv, settings, fallback)
services/pdf.py       # ReportLab CV renderer
```
