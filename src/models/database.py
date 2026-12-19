import sqlite3
from pathlib import Path
from flask import g, current_app


DB_PATH = Path(__file__).resolve().parent.parent / "prompthub.db"


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config.get("DATABASE", DB_PATH))
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")

    return g.db


def close_db(error=None):
    db = g.pop("db", None)

    if db is not None:
        db.close()


def init_db():
    db = get_db()

    schema_path = Path(__file__).with_name("schema.sql")

    db.executescript(
        schema_path.read_text(encoding="utf-8")
    )

    columns = {
        row[1] for row in db.execute("PRAGMA table_info(users)")
    }

    if "role" not in columns:
        db.execute("""
            ALTER TABLE users
            ADD COLUMN role TEXT NOT NULL DEFAULT 'member'
            CHECK(role IN ('member', 'admin'))
        """)

    if "biography" not in columns:
        db.execute("""
            ALTER TABLE users
            ADD COLUMN biography TEXT DEFAULT ''
        """)

    db.commit()