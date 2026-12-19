import re


def extract_variables(body):

    pattern = r"{{\s*([a-zA-Z_]\w*)\s*}}"

    names = re.findall(pattern, body, re.ASCII)

    remaining = re.sub(pattern, "", body, flags=re.ASCII)

    if "{" in remaining or "}" in remaining:
        raise ValueError("Invalid variable format")

    return list(dict.fromkeys(names))


def save_variables(db, prompt_id, body, form):

    names = extract_variables(body)

    db.execute("""
        DELETE FROM prompt_variables
        WHERE prompt_id = ?
    """, (prompt_id,))

    for name in names:

        default = form.get("default_" + name, "").strip()

        required = int("required_" + name in form)

        db.execute("""
            INSERT INTO prompt_variables
            (prompt_id, name, default_value, is_required)
            VALUES (?, ?, ?, ?)
        """, (prompt_id, name, default, required))


def get_variables(db, prompt_id):

    rows = db.execute("""
        SELECT name, default_value, is_required
        FROM prompt_variables
        WHERE prompt_id = ?
        ORDER BY id
    """, (prompt_id,)).fetchall()

    return [dict(row) for row in rows]