
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    abort,
    flash
)

from controllers.auth import login_required
from models.database import get_db


prompts = Blueprint("prompts", __name__)


def get_categories():
    db = get_db()

    return db.execute(
        "SELECT id, name FROM categories ORDER BY name"
    ).fetchall()


def get_owned_prompt(prompt_id):
    db = get_db()

    row = db.execute(
        "SELECT * FROM prompts WHERE id = ?",
        (prompt_id,)
    ).fetchone()

    if row is None:
        abort(404)

    if row["owner_id"] != session["user_id"]:
        abort(403)

    return row


def valid_prompt_data(title, body, status, category_id):
    if not title or not body:
        return False

    if status not in ("draft", "published"):
        return False

    category = get_db().execute(
        "SELECT id FROM categories WHERE id = ?",
        (category_id,)
    ).fetchone()

    return category is not None


# Member Dashboard
@prompts.route("/dashboard")
@login_required
def dashboard():
    db = get_db()

    rows = db.execute(
        """
        SELECT *
        FROM prompts
        WHERE owner_id = ?
        ORDER BY id DESC
        """,
        (session["user_id"],)
    ).fetchall()

    return render_template(
        "dashboard.html",
        rows=rows
    )


# Create Prompt
@prompts.route("/new", methods=["GET", "POST"])
@login_required
def create():
    db = get_db()

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        body = request.form.get("body", "").strip()
        status = request.form.get("status", "draft")
        category_id = request.form.get(
            "category_id", type=int
        )

        if not valid_prompt_data(
            title, body, status, category_id
        ):
            flash("Please enter valid prompt information.")

        else:
            db.execute(
                """
                INSERT INTO prompts
                (owner_id, category_id, title, body, status)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    session["user_id"],
                    category_id,
                    title,
                    body,
                    status
                )
            )

            db.commit()

            flash("Prompt created successfully.")

            return redirect(
                url_for("prompts.dashboard")
            )

    return render_template(
        "editor.html",
        row=None,
        categories=get_categories()
    )


# Edit Prompt
@prompts.route("/edit/<int:prompt_id>", methods=["GET", "POST"])
@login_required
def edit(prompt_id):
    db = get_db()

    row = get_owned_prompt(prompt_id)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        body = request.form.get("body", "").strip()
        status = request.form.get("status", "draft")
        category_id = request.form.get(
            "category_id", type=int
        )

        if not valid_prompt_data(
            title, body, status, category_id
        ):
            flash("Please enter valid prompt information.")

        else:
            db.execute(
                """
                UPDATE prompts
                SET title = ?,
                    body = ?,
                    status = ?,
                    category_id = ?
                WHERE id = ?
                  AND owner_id = ?
                """,
                (
                    title,
                    body,
                    status,
                    category_id,
                    prompt_id,
                    session["user_id"]
                )
            )

            db.commit()

            flash("Prompt updated successfully.")

            return redirect(
                url_for("prompts.dashboard")
            )

    return render_template(
        "editor.html",
        row=row,
        categories=get_categories()
    )


# Delete Prompt
@prompts.route("/delete/<int:prompt_id>", methods=["POST"])
@login_required
def delete(prompt_id):
    db = get_db()

    get_owned_prompt(prompt_id)

    db.execute(
        """
        DELETE FROM prompts
        WHERE id = ? AND owner_id = ?
        """,
        (prompt_id, session["user_id"])
    )

    db.commit()

    flash("Prompt deleted.")

    return redirect(
        url_for("prompts.dashboard")
    )


# Public Library + Search + Filter + Sort
@prompts.route("/library")
def library():
    db = get_db()

    q = request.args.get("q", "").strip()
    category_id = request.args.get(
        "category_id", type=int
    )
    sort = request.args.get("sort", "newest")

    allowed_sorts = {
        "newest": "p.id DESC",
        "oldest": "p.id ASC",
        "title": "p.title COLLATE NOCASE ASC"
    }

    if sort not in allowed_sorts:
        sort = "newest"

    sql = """
        SELECT
            p.*,
            c.name AS category_name
        FROM prompts p
        JOIN categories c
            ON p.category_id = c.id
        WHERE p.status = 'published'
          AND p.is_hidden = 0
          AND (
              p.title LIKE ?
              OR p.body LIKE ?
          )
    """

    params = [
        f"%{q}%",
        f"%{q}%"
    ]

    if category_id is not None:
        sql += " AND p.category_id = ?"
        params.append(category_id)

    sql += " ORDER BY " + allowed_sorts[sort]

    rows = db.execute(
        sql, params
    ).fetchall()

    return render_template(
        "home.html",
        rows=rows,
        q=q,
        categories=get_categories(),
        selected_category=category_id,
        selected_sort=sort
    )


# Workbench
@prompts.route("/workbench/<int:prompt_id>")
def workbench(prompt_id):
    db = get_db()

    row = db.execute(
        """
        SELECT *
        FROM prompts
        WHERE id = ?
          AND status = 'published'
          AND is_hidden = 0
        """,
        (prompt_id,)
    ).fetchone()

    if row is None:
        abort(404)

    return render_template(
        "workbench.html",
        row=row
    )
