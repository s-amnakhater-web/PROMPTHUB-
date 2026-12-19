from models.database import get_db


class UserRepository:

    @staticmethod
    def find_by_email(email):
        return get_db().execute(
            """
            SELECT * FROM users
            WHERE email = ?
            """,
            (email,)
        ).fetchone()

    @staticmethod
    def create(name, email, password_hash):
        db = get_db()

        with db:
            cursor = db.execute(
                """
                INSERT INTO users
                (name, email, password_hash)
                VALUES (?, ?, ?)
                """,
                (name, email, password_hash)
            )

        return cursor.lastrowid

    @staticmethod
    def find_profile(user_id):
        return get_db().execute("""
            SELECT id, name, email, biography, role
            FROM users WHERE id = ?
        """, (user_id,)).fetchone()

    @staticmethod
    def update_profile(user_id, name, biography):
        db = get_db()

        with db:
            db.execute("""
                UPDATE users SET name = ?, biography = ?
                WHERE id = ?
            """, (name, biography, user_id))

    @staticmethod
    def is_admin(user_id):
        user = get_db().execute("""
            SELECT role FROM users WHERE id = ?
        """, (user_id,)).fetchone()

        return bool(user and user["role"] == "admin")
