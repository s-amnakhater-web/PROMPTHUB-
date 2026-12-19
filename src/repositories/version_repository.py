from models.database import get_db


class VersionRepository:

    @staticmethod
    def save(db, prompt_id):

        db.execute("""
            INSERT INTO prompt_versions
            (
                prompt_id,
                version_number,
                title,
                body,
                status,
                category_id
            )
            SELECT
                p.id,
                COALESCE(
                    (
                        SELECT MAX(v.version_number)
                        FROM prompt_versions v
                        WHERE v.prompt_id = p.id
                    ), 0
                ) + 1,
                p.title,
                p.body,
                p.status,
                p.category_id
            FROM prompts p
            WHERE p.id = ?
        """, (prompt_id,))

    @staticmethod
    def find_by_prompt(prompt_id):

        return get_db().execute("""
            SELECT *
            FROM prompt_versions
            WHERE prompt_id = ?
            ORDER BY version_number DESC
        """, (prompt_id,)).fetchall()
