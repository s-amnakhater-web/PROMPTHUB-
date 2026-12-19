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


    @staticmethod
    def save_tags(db, prompt_id, text):

        db.execute(
            "DELETE FROM prompt_tags WHERE prompt_id = ?",
            (prompt_id,)
        )

        tags = {
            t.strip().lower()
            for t in text.split(",") if t.strip()
        }

        for tag in tags:

            db.execute(
                "INSERT OR IGNORE INTO tags(name) VALUES (?)",
                (tag,)
            )

            db.execute("""
                INSERT OR IGNORE INTO prompt_tags(prompt_id, tag_id)
                SELECT ?, id FROM tags WHERE name = ?
            """, (prompt_id, tag))


    @staticmethod
    def search(q, category, tag, sort):
        db = get_db()

        orders = {
            "newest": "p.id DESC",
            "oldest": "p.id ASC",
            "title": "p.title COLLATE NOCASE ASC",
            "highest": "average_rating DESC, p.id DESC"
        }

        sql = """
            SELECT p.*, c.name AS category_name,
                   u.name AS author_name,
                   ROUND(AVG(r.score), 1) AS average_rating,
                   COUNT(r.id) AS rating_count,

                   (SELECT GROUP_CONCAT(t.name, ', ')
                    FROM tags t
                    JOIN prompt_tags pt ON t.id = pt.tag_id
                    WHERE pt.prompt_id = p.id) AS tags

            FROM prompts p

            JOIN categories c ON c.id = p.category_id
            JOIN users u ON u.id = p.owner_id
            LEFT JOIN ratings r ON r.prompt_id = p.id

            WHERE p.status = 'published'
            AND p.is_hidden = 0

            AND (
                p.title LIKE ? OR p.body LIKE ?
                OR EXISTS (
                    SELECT 1 FROM prompt_tags pt
                    JOIN tags t ON t.id = pt.tag_id
                    WHERE pt.prompt_id = p.id
                    AND t.name LIKE ?
                )
            )
        """

        params = [f"%{q}%"] * 3

        if category is not None:

            sql += " AND p.category_id = ?"
            params.append(category)

        if tag:

            sql += """
                AND EXISTS (
                    SELECT 1 FROM prompt_tags pt
                    JOIN tags t ON t.id = pt.tag_id
                    WHERE pt.prompt_id = p.id
                    AND t.name = ?
                )
            """

            params.append(tag)

        sql += " GROUP BY p.id ORDER BY " + orders.get(sort, "p.id DESC")

        rows = db.execute(sql, params).fetchall()

        tags = db.execute("""
            SELECT DISTINCT t.name FROM tags t
            JOIN prompt_tags pt ON pt.tag_id = t.id
            JOIN prompts p ON p.id = pt.prompt_id
            WHERE p.status = 'published'
            AND p.is_hidden = 0
            ORDER BY t.name
        """).fetchall()

        return rows, tags


    @staticmethod
    def find_visible(prompt_id, user_id):
        row = get_db().execute("""
            SELECT p.*, u.name AS author_name,
                   c.name AS category_name,
                   ROUND(AVG(r.score), 1) AS average_rating,
                   COUNT(r.id) AS rating_count

            FROM prompts p

            JOIN users u ON u.id = p.owner_id
            JOIN categories c ON c.id = p.category_id
            LEFT JOIN ratings r ON r.prompt_id = p.id

            WHERE p.id = ?
            AND p.is_hidden = 0

            AND (
                p.status = 'published'
                OR (
                    p.status = 'draft'
                    AND p.owner_id = ?
                )
            )

            GROUP BY p.id
        """, (prompt_id, user_id)).fetchone()
        return row


    @staticmethod
    def category_exists(category_id):
        return get_db().execute(
            "SELECT id FROM categories WHERE id = ?",
            (category_id,)
        ).fetchone()

    @staticmethod
    def copy_prompt(prompt_id, owner_id, title):
        db = get_db()

        with db:
            cursor = db.execute("""
                INSERT INTO prompts
                (owner_id, category_id, title, body, status)
                SELECT ?, category_id, ?, body, 'draft'
                FROM prompts WHERE id = ?
            """, (owner_id, title, prompt_id))

            new_id = cursor.lastrowid

            db.execute("""
                INSERT INTO prompt_tags (prompt_id, tag_id)
                SELECT ?, tag_id
                FROM prompt_tags
                WHERE prompt_id = ?
            """, (new_id, prompt_id))

            db.execute("""
                INSERT INTO prompt_variables
                (prompt_id, name, default_value, is_required)
                SELECT ?, name, default_value, is_required
                FROM prompt_variables
                WHERE prompt_id = ?
            """, (new_id, prompt_id))

        return new_id
