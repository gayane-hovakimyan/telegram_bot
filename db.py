"""SQLite layer for the CV bot.

Tables:
- users            one row per Telegram user with all scalar CV fields
- work_experience  one row per work entry (FK to users)
- education        one row per education entry (FK to users)
- languages        one row per spoken-language entry (FK to users) — name + level
"""

from typing import Any, Optional

import aiosqlite

from config import DATABASE_PATH


SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    telegram_id      INTEGER PRIMARY KEY,
    interface_lang   TEXT DEFAULT 'en',
    full_name        TEXT,
    job_title        TEXT,
    profile_summary  TEXT,
    email            TEXT,
    phone            TEXT,
    location         TEXT,
    linkedin         TEXT,
    github           TEXT,
    photo_path       TEXT,
    dob              TEXT,
    place_of_birth   TEXT,
    nationality      TEXT,
    technical_skills TEXT,
    soft_skills      TEXT,
    spoken_languages TEXT,           -- legacy free-form, used by minimal template
    cv_palette       TEXT DEFAULT 'navy',
    cv_template      TEXT DEFAULT 'minimal',
    updated_at       TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS work_experience (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    telegram_id  INTEGER NOT NULL REFERENCES users(telegram_id) ON DELETE CASCADE,
    position     TEXT,
    company      TEXT,
    period       TEXT,
    description  TEXT,
    sort_order   INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS education (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    telegram_id  INTEGER NOT NULL REFERENCES users(telegram_id) ON DELETE CASCADE,
    institution  TEXT,
    degree       TEXT,
    period       TEXT,
    sort_order   INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS languages (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    telegram_id  INTEGER NOT NULL REFERENCES users(telegram_id) ON DELETE CASCADE,
    name         TEXT NOT NULL,
    level        TEXT,                -- one of: Native, C2, C1, B2, B1, A2, A1
    sort_order   INTEGER NOT NULL DEFAULT 0
);
"""

# Whitelist of scalar columns on `users` that handlers are allowed to set
# through `update_user_field()`. Prevents accidental SQL injection through
# state names being used as column names.
USER_UPDATABLE_FIELDS = {
    "interface_lang",
    "full_name",
    "job_title",
    "profile_summary",
    "email",
    "phone",
    "location",
    "linkedin",
    "github",
    "photo_path",
    "dob",
    "place_of_birth",
    "nationality",
    "technical_skills",
    "soft_skills",
    "spoken_languages",
    "cv_palette",
    "cv_template",
}


# Idempotent ALTER statements run on every startup. Errors are swallowed —
# SQLite raises if a column already exists, which is fine.
MIGRATIONS = [
    "ALTER TABLE users ADD COLUMN cv_palette TEXT DEFAULT 'navy'",
    "ALTER TABLE users ADD COLUMN cv_template TEXT DEFAULT 'minimal'",
    "ALTER TABLE users ADD COLUMN job_title TEXT",
    "ALTER TABLE users ADD COLUMN profile_summary TEXT",
    "ALTER TABLE users ADD COLUMN phone TEXT",
    "ALTER TABLE users ADD COLUMN photo_path TEXT",
    "ALTER TABLE users ADD COLUMN dob TEXT",
    "ALTER TABLE users ADD COLUMN place_of_birth TEXT",
    "ALTER TABLE users ADD COLUMN nationality TEXT",
]


async def init_db() -> None:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("PRAGMA foreign_keys = ON")
        await db.executescript(SCHEMA)
        for sql in MIGRATIONS:
            try:
                await db.execute(sql)
            except Exception:
                pass  # column already exists
        await db.commit()


# ---------------------------------------------------------------------------
# users
# ---------------------------------------------------------------------------

async def _ensure_user_row(db: aiosqlite.Connection, telegram_id: int) -> None:
    await db.execute(
        "INSERT OR IGNORE INTO users (telegram_id) VALUES (?)",
        (telegram_id,),
    )


async def upsert_user_lang(telegram_id: int, interface_lang: str) -> None:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await _ensure_user_row(db, telegram_id)
        await db.execute(
            "UPDATE users SET interface_lang = ?, updated_at = CURRENT_TIMESTAMP WHERE telegram_id = ?",
            (interface_lang, telegram_id),
        )
        await db.commit()


async def get_user(telegram_id: int) -> Optional[dict]:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM users WHERE telegram_id = ?",
            (telegram_id,),
        ) as cur:
            row = await cur.fetchone()
            return dict(row) if row else None


async def get_user_lang(telegram_id: int) -> str:
    user = await get_user(telegram_id)
    return (user["interface_lang"] if user and user.get("interface_lang") else "en")


async def update_user_field(telegram_id: int, field: str, value: Any) -> None:
    if field not in USER_UPDATABLE_FIELDS:
        raise ValueError(f"Field {field!r} is not in the user-updatable allowlist")
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await _ensure_user_row(db, telegram_id)
        # Field name is allowlisted above, so f-string interpolation is safe.
        await db.execute(
            f"UPDATE users SET {field} = ?, updated_at = CURRENT_TIMESTAMP WHERE telegram_id = ?",
            (value, telegram_id),
        )
        await db.commit()


# ---------------------------------------------------------------------------
# work_experience
# ---------------------------------------------------------------------------

async def add_work_entry(
    telegram_id: int,
    position: Optional[str],
    company: Optional[str],
    period: Optional[str],
    description: Optional[str],
) -> int:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await _ensure_user_row(db, telegram_id)
        # Next sort_order = current max + 1
        async with db.execute(
            "SELECT COALESCE(MAX(sort_order), -1) + 1 FROM work_experience WHERE telegram_id = ?",
            (telegram_id,),
        ) as cur:
            row = await cur.fetchone()
            sort_order = row[0] if row else 0
        cur = await db.execute(
            """
            INSERT INTO work_experience (telegram_id, position, company, period, description, sort_order)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (telegram_id, position, company, period, description, sort_order),
        )
        await db.commit()
        return cur.lastrowid


async def list_work(telegram_id: int) -> list[dict]:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM work_experience WHERE telegram_id = ? ORDER BY sort_order ASC, id ASC",
            (telegram_id,),
        ) as cur:
            return [dict(r) async for r in cur]


async def clear_work(telegram_id: int) -> None:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("DELETE FROM work_experience WHERE telegram_id = ?", (telegram_id,))
        await db.commit()


# ---------------------------------------------------------------------------
# education
# ---------------------------------------------------------------------------

async def add_education_entry(
    telegram_id: int,
    institution: Optional[str],
    degree: Optional[str],
    period: Optional[str],
) -> int:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await _ensure_user_row(db, telegram_id)
        async with db.execute(
            "SELECT COALESCE(MAX(sort_order), -1) + 1 FROM education WHERE telegram_id = ?",
            (telegram_id,),
        ) as cur:
            row = await cur.fetchone()
            sort_order = row[0] if row else 0
        cur = await db.execute(
            """
            INSERT INTO education (telegram_id, institution, degree, period, sort_order)
            VALUES (?, ?, ?, ?, ?)
            """,
            (telegram_id, institution, degree, period, sort_order),
        )
        await db.commit()
        return cur.lastrowid


async def list_education(telegram_id: int) -> list[dict]:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM education WHERE telegram_id = ? ORDER BY sort_order ASC, id ASC",
            (telegram_id,),
        ) as cur:
            return [dict(r) async for r in cur]


async def clear_education(telegram_id: int) -> None:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("DELETE FROM education WHERE telegram_id = ?", (telegram_id,))
        await db.commit()


# ---------------------------------------------------------------------------
# languages (structured: name + level)
# ---------------------------------------------------------------------------

# Levels in display order, strongest first. Used by the keyboard picker.
LANGUAGE_LEVELS = ["Native", "C2", "C1", "B2", "B1", "A2", "A1"]


async def add_language(
    telegram_id: int,
    name: str,
    level: Optional[str],
) -> int:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await _ensure_user_row(db, telegram_id)
        async with db.execute(
            "SELECT COALESCE(MAX(sort_order), -1) + 1 FROM languages WHERE telegram_id = ?",
            (telegram_id,),
        ) as cur:
            row = await cur.fetchone()
            sort_order = row[0] if row else 0
        cur = await db.execute(
            """
            INSERT INTO languages (telegram_id, name, level, sort_order)
            VALUES (?, ?, ?, ?)
            """,
            (telegram_id, name, level, sort_order),
        )
        await db.commit()
        return cur.lastrowid


async def list_languages(telegram_id: int) -> list[dict]:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM languages WHERE telegram_id = ? ORDER BY sort_order ASC, id ASC",
            (telegram_id,),
        ) as cur:
            return [dict(r) async for r in cur]


async def clear_languages(telegram_id: int) -> None:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("DELETE FROM languages WHERE telegram_id = ?", (telegram_id,))
        await db.commit()


# ---------------------------------------------------------------------------
# combined
# ---------------------------------------------------------------------------

async def clear_cv(telegram_id: int) -> None:
    """Wipe CV content but keep interface_lang, cv_palette and cv_template."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("DELETE FROM work_experience WHERE telegram_id = ?", (telegram_id,))
        await db.execute("DELETE FROM education WHERE telegram_id = ?", (telegram_id,))
        await db.execute("DELETE FROM languages WHERE telegram_id = ?", (telegram_id,))
        await db.execute(
            """
            UPDATE users
               SET full_name = NULL, job_title = NULL, profile_summary = NULL,
                   email = NULL, phone = NULL, location = NULL,
                   linkedin = NULL, github = NULL, photo_path = NULL,
                   dob = NULL, place_of_birth = NULL, nationality = NULL,
                   technical_skills = NULL, soft_skills = NULL, spoken_languages = NULL,
                   updated_at = CURRENT_TIMESTAMP
             WHERE telegram_id = ?
            """,
            (telegram_id,),
        )
        await db.commit()


async def has_cv_content(telegram_id: int) -> bool:
    user = await get_user(telegram_id)
    if not user:
        return False
    fields = (
        "full_name", "job_title", "profile_summary",
        "email", "phone", "location", "linkedin", "github",
        "dob", "place_of_birth", "nationality",
        "technical_skills", "soft_skills", "spoken_languages",
    )
    if any(user.get(f) for f in fields):
        return True
    work = await list_work(telegram_id)
    edu = await list_education(telegram_id)
    langs = await list_languages(telegram_id)
    return bool(work or edu or langs)
