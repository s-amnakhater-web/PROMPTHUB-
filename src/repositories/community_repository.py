from models.database import get_db


class CommunityRepository:

    @staticmethod
    def rate(user_id, prompt_id, score):
        db = get_db()

        with db:
            db.execute("""
                INSERT INTO ratings(user_id, prompt_id, score)
                VALUES (?, ?, ?)
                ON CONFLICT(user_id, prompt_id)
                DO UPDATE SET score = excluded.score
            """, (user_id, prompt_id, score))

    @staticmethod
    def bookmark(user_id, prompt_id):
        db = get_db()

        with db:
            cursor = db.execute("""
                INSERT OR IGNORE INTO bookmarks(user_id, prompt_id)
                VALUES (?, ?)
            """, (user_id, prompt_id))

        return cursor.rowcount

    @staticmethod
    def remove_bookmark(bookmark_id, user_id):
        db = get_db()

        with db:
            cursor = db.execute("""
                DELETE FROM bookmarks
                WHERE id = ? AND user_id = ?
            """, (bookmark_id, user_id))

        return cursor.rowcount

    @staticmethod
    def find_pending_report(user_id, prompt_id):
        return get_db().execute("""
            SELECT id FROM reports
            WHERE user_id = ? AND prompt_id = ?
            AND status = 'pending'
        """, (user_id, prompt_id)).fetchone()

    @staticmethod
    def create_report(user_id, prompt_id, reason):
        db = get_db()

        with db:
            db.execute("""
                INSERT INTO reports(user_id, prompt_id, reason)
                VALUES (?, ?, ?)
            """, (user_id, prompt_id, reason))

    @staticmethod
    def get_reports():
        return get_db().execute("""
            SELECT r.*, p.title, p.body, p.is_hidden,
                   u.name AS reporter_name
            FROM reports r
            JOIN prompts p ON p.id = r.prompt_id
            JOIN users u ON u.id = r.user_id
            ORDER BY r.id DESC
        """).fetchall()
