from models.database import get_db


class CollectionRepository:

    @staticmethod
    def create(user_id, name, description):
        db = get_db()

        with db:
            cursor = db.execute("""
                INSERT OR IGNORE INTO collections
                (user_id, name, description)
                VALUES (?, ?, ?)
            """, (user_id, name, description))

        return cursor.rowcount

    @staticmethod
    def delete(collection_id, user_id):
        db = get_db()

        with db:
            cursor = db.execute("""
                DELETE FROM collections
                WHERE id = ? AND user_id = ?
            """, (collection_id, user_id))

        return cursor.rowcount

    @staticmethod
    def find_by_user(user_id):
        return get_db().execute("""
            SELECT * FROM collections
            WHERE user_id = ?
        """, (user_id,)).fetchall()

    @staticmethod
    def find_valid_item(collection_id, bookmark_id, user_id):
        return get_db().execute("""
            SELECT b.prompt_id
            FROM collections c
            JOIN bookmarks b ON b.user_id = c.user_id
            WHERE c.id = ? AND b.id = ?
            AND c.user_id = ?
        """, (
            collection_id,
            bookmark_id,
            user_id
        )).fetchone()

    @staticmethod
    def add_item(db, collection_id, bookmark_id):
        cursor = db.execute("""
            INSERT OR IGNORE INTO collection_items
            (collection_id, bookmark_id)
            VALUES (?, ?)
        """, (collection_id, bookmark_id))

        return cursor.rowcount

    @staticmethod
    def remove_item(db, collection_id, bookmark_id):
        cursor = db.execute("""
            DELETE FROM collection_items
            WHERE collection_id = ? AND bookmark_id = ?
        """, (collection_id, bookmark_id))

        return cursor.rowcount

    @staticmethod
    def rename(collection_id, user_id, name):
        db = get_db()

        with db:
            cursor = db.execute("""
                UPDATE collections
                SET name = ?
                WHERE id = ? AND user_id = ?
            """, (name, collection_id, user_id))

        return cursor.rowcount
