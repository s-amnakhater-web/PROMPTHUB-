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


    @staticmethod
    def get_bookmarks(uid):
        db = get_db()
        bookmarks = db.execute("""
            SELECT b.id AS bookmark_id,
                   p.id AS prompt_id, p.title, p.body
            FROM bookmarks b
            JOIN prompts p ON p.id = b.prompt_id
            WHERE b.user_id = ?
            AND p.status = 'published'
            AND p.is_hidden = 0
        """, (uid,)).fetchall()
        return bookmarks


    @staticmethod
    def get_collection_items(uid):
        db = get_db()
        items = db.execute("""
            SELECT ci.collection_id, ci.bookmark_id,
                   p.id AS prompt_id, p.title
            FROM collection_items ci
            JOIN collections c ON c.id = ci.collection_id
            JOIN bookmarks b ON b.id = ci.bookmark_id
            JOIN prompts p ON p.id = b.prompt_id
            WHERE c.user_id = ? AND b.user_id = ?
            AND p.status = 'published'
            AND p.is_hidden = 0
        """, (uid, uid)).fetchall()
        return items


    @staticmethod
    def moderate(report_id, moderator_id, action, status):
        db = get_db()
        with db:

            cursor = db.execute("""
                UPDATE reports
                SET status = ?, moderator_id = ?,
                    reviewed_at = CURRENT_TIMESTAMP
                WHERE id = ? AND status = 'pending'
            """, (status, moderator_id, report_id))

            if not cursor.rowcount:
                return False

            if action == "hide":

                db.execute("""
                    UPDATE prompts SET is_hidden = 1
                    WHERE id = (
                        SELECT prompt_id FROM reports WHERE id = ?
                    )
                """, (report_id,))
        return True
