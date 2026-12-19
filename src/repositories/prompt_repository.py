from models.database import get_db


class PromptRepository:

    @staticmethod
    def get_categories():
        return get_db().execute(
            "SELECT * FROM categories ORDER BY name"
        ).fetchall()

    @staticmethod
    def find_by_id(prompt_id):
        return get_db().execute(
            "SELECT * FROM prompts WHERE id = ?",
            (prompt_id,)
        ).fetchone()

    @staticmethod
    def find_by_owner(user_id):
        return get_db().execute("""
            SELECT p.*, c.name AS category_name,
                   ROUND(AVG(r.score), 1) AS average_rating
            FROM prompts p
            JOIN categories c ON c.id = p.category_id
            LEFT JOIN ratings r ON r.prompt_id = p.id
            WHERE p.owner_id = ?
            GROUP BY p.id
            ORDER BY p.id DESC
        """, (user_id,)).fetchall()

    @staticmethod
    def create(db, owner_id, title, body, status, category_id):
        cursor = db.execute("""
            INSERT INTO prompts
            (owner_id, title, body, status, category_id)
            VALUES (?, ?, ?, ?, ?)
        """, (owner_id, title, body, status, category_id))

        return cursor.lastrowid

    @staticmethod
    def update(db, prompt_id, owner_id, title,
               body, status, category_id):
        db.execute("""
            UPDATE prompts
            SET title = ?, body = ?,
                status = ?, category_id = ?
            WHERE id = ? AND owner_id = ?
        """, (
            title, body, status, category_id,
            prompt_id, owner_id
        ))

    @staticmethod
    def delete(prompt_id, owner_id):
        db = get_db()

        with db:
            db.execute("""
                DELETE FROM prompts
                WHERE id = ? AND owner_id = ?
            """, (prompt_id, owner_id))

    @staticmethod
    def get_tags(prompt_id):
        rows = get_db().execute("""
            SELECT t.name FROM tags t
            JOIN prompt_tags pt ON t.id = pt.tag_id
            WHERE pt.prompt_id = ?
            ORDER BY t.name
        """, (prompt_id,)).fetchall()

        return ", ".join(r["name"] for r in rows)
