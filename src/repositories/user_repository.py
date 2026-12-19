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
