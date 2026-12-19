from getpass import getpass
from werkzeug.security import generate_password_hash

from wsgi import app
from models.database import get_db
from models.variables import extract_variables
from repositories.prompt_repository import PromptRepository


samples = [
    (
        "Study Assistant",
        "Explain {{topic}} to a {{level}} student.",
        "Education",
        "study, education",
        "published"
    ),
    (
        "Lab Report Helper",
        "Write a lab report outline about {{subject}}.",
        "Education",
        "lab, report",
        "published"
    ),
    (
        "Python Assistant",
        "Write a Python function to {{task}}.",
        "Programming",
        "python, coding",
        "published"
    ),
    (
        "Code Debugger",
        "Find and explain errors in {{code}}.",
        "Programming",
        "debugging, code",
        "published"
    ),
    (
        "Email Writer",
        "Write an email about {{topic}} to {{recipient}}.",
        "Writing",
        "email, writing",
        "published"
    ),
    (
        "Text Summarizer",
        "Summarize {{text}} in {{length}} words.",
        "Writing",
        "summary, writing",
        "published"
    ),
    (
        "Private Study Plan",
        "Create a study plan for {{subject}}.",
        "Education",
        "study, planning",
        "draft"
    )
]


def seed():

    db = get_db()

    email = "demo@prompthub.example"

    existing = db.execute(
        "SELECT id FROM users WHERE email = ?",
        (email,)
    ).fetchone()

    if existing:
        print("Demo account already exists.")
        return

    password = getpass("Choose demo password: ")

    if len(password) < 8:
        print("Password must be at least 8 characters.")
        return

    with db:

        user = db.execute("""
            INSERT INTO users
            (name, email, password_hash, role)
            VALUES (?, ?, ?, ?)
        """, (
            "Demo Student",
            email,
            generate_password_hash(password),
            "member"
        ))

        user_id = user.lastrowid

        for title, body, category, tags, status in samples:

            db.execute("""
                INSERT OR IGNORE INTO categories(name)
                VALUES (?)
            """, (category,))

            category_id = db.execute(
                "SELECT id FROM categories WHERE name = ?",
                (category,)
            ).fetchone()["id"]

            prompt = db.execute("""
                INSERT INTO prompts
                (owner_id, title, body, category_id, status)
                VALUES (?, ?, ?, ?, ?)
            """, (
                user_id, title, body,
                category_id, status
            ))

            prompt_id = prompt.lastrowid

            PromptRepository.save_tags(db, prompt_id, tags)

            for name in extract_variables(body):

                defaults = {
                    "level": "beginner",
                    "length": "100"
                }

                default = defaults.get(name, "")

                db.execute("""
                    INSERT INTO prompt_variables
                    (prompt_id, name, default_value, is_required)
                    VALUES (?, ?, ?, ?)
                """, (
                    prompt_id,
                    name,
                    default,
                    int(not default)
                ))

    print("Seed data created successfully!")
    print("6 published prompts")
    print("1 private draft")
    print("Demo email:", email)


if __name__ == "__main__":

    with app.app_context():
        seed()