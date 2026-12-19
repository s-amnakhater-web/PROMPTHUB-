from flask import (
    Blueprint, render_template, request,
    redirect, session, abort, flash
)

from controllers.auth import login_required
from models.database import get_db
from models.variables import (
    extract_variables, save_variables, get_variables
)


prompts = Blueprint("prompts", __name__)


# Helper functions

def get_categories():
    return get_db().execute(
        "SELECT * FROM categories ORDER BY name"
    ).fetchall()


def get_prompt(prompt_id, owner=False):

    row = get_db().execute(
        "SELECT * FROM prompts WHERE id = ?",
        (prompt_id,)
    ).fetchone()

    if not row:
        abort(404)

    if owner:

        if row["owner_id"] != session.get("user_id"):
            abort(403)

    elif row["status"] != "published" or row["is_hidden"]:
        abort(404)

    return row


def is_admin():

    user = get_db().execute(
        "SELECT role FROM users WHERE id = ?",
        (session.get("user_id"),)
    ).fetchone()

    return bool(user and user["role"] == "admin")


@prompts.app_context_processor
def permissions():
    return {"is_admin": is_admin()}


# Tags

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


def get_tags(prompt_id):

    rows = get_db().execute("""
        SELECT t.name FROM tags t
        JOIN prompt_tags pt ON t.id = pt.tag_id
        WHERE pt.prompt_id = ?
        ORDER BY t.name
    """, (prompt_id,)).fetchall()

    return ", ".join(r["name"] for r in rows)


# Profile

@prompts.route("/profile", methods=["GET", "POST"])
@login_required
def profile():

    db = get_db()
    uid = session["user_id"]

    user = db.execute("""
        SELECT id, name, email, biography, role
        FROM users WHERE id = ?
    """, (uid,)).fetchone()

    if not user:
        abort(404)

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        bio = request.form.get("biography", "").strip()

        if name and len(name) <= 100 and len(bio) <= 500:

            with db:
                db.execute("""
                    UPDATE users SET name = ?, biography = ?
                    WHERE id = ?
                """, (name, bio, uid))

            session["user_name"] = name

            flash("Profile updated.")
            return redirect("/profile")

        flash("Invalid profile information.")

    return render_template("profile.html", user=user)


# Dashboard

@prompts.route("/dashboard")
@login_required
def dashboard():

    rows = get_db().execute("""
        SELECT p.*, c.name AS category_name,
               ROUND(AVG(r.score), 1) AS average_rating
        FROM prompts p
        JOIN categories c ON c.id = p.category_id
        LEFT JOIN ratings r ON r.prompt_id = p.id
        WHERE p.owner_id = ?
        GROUP BY p.id
        ORDER BY p.id DESC
    """, (session["user_id"],)).fetchall()

    return render_template("dashboard.html", rows=rows)


# Create and edit

@prompts.route("/new", methods=["GET", "POST"])
@login_required
def create():
    return editor()


@prompts.route("/edit/<int:prompt_id>", methods=["GET", "POST"])
@login_required
def edit(prompt_id):
    return editor(prompt_id)


def editor(prompt_id=None):

    db = get_db()

    row = get_prompt(prompt_id, True) if prompt_id else None

    tags = get_tags(prompt_id) if row else ""
    variables = get_variables(db, prompt_id) if row else []

    error = ""

    if request.method == "POST":

        form = request.form

        title = form.get("title", "").strip()
        body = form.get("body", "").strip()
        status = form.get("status", "draft")
        category = form.get("category_id", type=int)
        tags = form.get("tags", "")

        try:

            names = extract_variables(body)

            variables = [
                {
                    "name": name,
                    "default_value": form.get("default_" + name, ""),
                    "is_required": int("required_" + name in form)
                }
                for name in names
            ]

        except ValueError:
            error = "Invalid variable. Use {{topic}}."

        valid = db.execute(
            "SELECT id FROM categories WHERE id = ?",
            (category,)
        ).fetchone()

        if error:
            flash(error)

        elif not title or not body or len(title) > 200:
            flash("Enter a valid title and template.")

        elif not valid or status not in ("draft", "published"):
            flash("Invalid category or status.")

        else:

            with db:

                if row:

                    db.execute("""
                        UPDATE prompts
                        SET title = ?, body = ?,
                            status = ?, category_id = ?
                        WHERE id = ? AND owner_id = ?
                    """, (
                        title, body, status, category,
                        prompt_id, session["user_id"]
                    ))

                else:

                    cursor = db.execute("""
                        INSERT INTO prompts
                        (owner_id, title, body, status, category_id)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        session["user_id"], title,
                        body, status, category
                    ))

                    prompt_id = cursor.lastrowid

                save_tags(db, prompt_id, tags)

                save_variables(db, prompt_id, body, form)

            flash("Prompt saved successfully.")

            return redirect("/dashboard")

    return render_template(
        "editor.html",
        row=row,
        categories=get_categories(),
        tags_text=tags,
        variables=variables,
        variable_error=error
    )


# Delete prompt

@prompts.route("/delete/<int:prompt_id>", methods=["POST"])
@login_required
def delete(prompt_id):

    get_prompt(prompt_id, True)

    db = get_db()

    with db:
        db.execute("""
            DELETE FROM prompts
            WHERE id = ? AND owner_id = ?
        """, (prompt_id, session["user_id"]))

    flash("Prompt deleted.")

    return redirect("/dashboard")


# Library

@prompts.route("/library")
def library():

    db = get_db()

    q = request.args.get("q", "").strip()
    category = request.args.get("category_id", type=int)
    tag = request.args.get("tag", "").strip().lower()
    sort = request.args.get("sort", "newest")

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

    return render_template(
        "home.html",
        rows=rows,
        q=q,
        categories=get_categories(),
        selected_category=category,
        selected_sort=sort,
        tags=tags,
        selected_tag=tag
    )


# Workbench and draft privacy

def get_visible_prompt(prompt_id):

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
    """, (prompt_id, session.get("user_id"))).fetchone()

    if not row:
        abort(404)

    return row


@prompts.route("/workbench/<int:prompt_id>")
def workbench(prompt_id):

    row = get_visible_prompt(prompt_id)

    return render_template(
        "workbench.html",
        row=row,
        tags_text=get_tags(prompt_id)
    )


# Variables

@prompts.route("/variables/<int:prompt_id>")
def prompt_variables(prompt_id):

    get_visible_prompt(prompt_id)

    return {
        "variables": get_variables(get_db(), prompt_id)
    }


# Rating

@prompts.route("/rate/<int:prompt_id>", methods=["POST"])
@login_required
def rate_prompt(prompt_id):

    get_prompt(prompt_id)

    score = request.form.get("score", type=int)

    if score not in range(1, 6):
        abort(400)

    db = get_db()

    with db:

        db.execute("""
            INSERT INTO ratings(user_id, prompt_id, score)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id, prompt_id)
            DO UPDATE SET score = excluded.score
        """, (session["user_id"], prompt_id, score))

    flash("Rating saved.")

    return redirect(f"/workbench/{prompt_id}")


# Bookmark

@prompts.route("/bookmark/<int:prompt_id>", methods=["POST"])
@login_required
def bookmark_prompt(prompt_id):

    get_prompt(prompt_id)

    db = get_db()

    with db:

        cursor = db.execute("""
            INSERT OR IGNORE INTO bookmarks(user_id, prompt_id)
            VALUES (?, ?)
        """, (session["user_id"], prompt_id))

    flash("Bookmark saved." if cursor.rowcount
          else "Already bookmarked.")

    return redirect(f"/workbench/{prompt_id}")


# Report

@prompts.route("/report/<int:prompt_id>", methods=["POST"])
@login_required
def report_prompt(prompt_id):

    get_prompt(prompt_id)

    db = get_db()

    uid = session["user_id"]

    reason = request.form.get("reason", "").strip()

    existing = db.execute("""
        SELECT id FROM reports
        WHERE user_id = ? AND prompt_id = ?
        AND status = 'pending'
    """, (uid, prompt_id)).fetchone()

    if not reason or len(reason) > 500:

        flash("Enter a valid reason.")

    elif existing:

        flash("Already reported.")

    else:

        with db:

            db.execute("""
                INSERT INTO reports(user_id, prompt_id, reason)
                VALUES (?, ?, ?)
            """, (uid, prompt_id, reason))

        flash("Report submitted.")

    return redirect(f"/workbench/{prompt_id}")


# Bookmarks page

@prompts.route("/bookmarks")
@login_required
def bookmarks_page():

    db = get_db()
    uid = session["user_id"]

    bookmarks = db.execute("""
        SELECT b.id AS bookmark_id,
               p.id AS prompt_id, p.title, p.body
        FROM bookmarks b
        JOIN prompts p ON p.id = b.prompt_id
        WHERE b.user_id = ?
        AND p.status = 'published'
        AND p.is_hidden = 0
    """, (uid,)).fetchall()

    collections = db.execute(
        "SELECT * FROM collections WHERE user_id = ?",
        (uid,)
    ).fetchall()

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

    return render_template(
        "bookmarks.html",
        bookmarks=bookmarks,
        collections=collections,
        items=items
    )


# Create collection

@prompts.route("/collections/create", methods=["POST"])
@login_required
def create_collection():

    db = get_db()

    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()

    if not name or len(name) > 100:

        flash("Invalid collection name.")

    else:

        with db:

            cursor = db.execute("""
                INSERT OR IGNORE INTO collections
                (user_id, name, description)
                VALUES (?, ?, ?)
            """, (session["user_id"], name, description))

        flash("Collection created." if cursor.rowcount
              else "Collection already exists.")

    return redirect("/bookmarks")


# Add and remove collection items

@prompts.route("/collections/add", methods=["POST"])
@prompts.route("/collections/remove", methods=["POST"])
@login_required
def collection_item():

    db = get_db()
    uid = session["user_id"]

    cid = request.form.get("collection_id", type=int)
    bid = request.form.get("bookmark_id", type=int)

    valid = db.execute("""
        SELECT b.prompt_id
        FROM collections c
        JOIN bookmarks b ON b.user_id = c.user_id
        WHERE c.id = ? AND b.id = ? AND c.user_id = ?
    """, (cid, bid, uid)).fetchone()

    if not valid:
        abort(403)

    with db:

        if request.path == "/collections/add":

            get_prompt(valid["prompt_id"])

            cursor = db.execute("""
                INSERT OR IGNORE INTO collection_items
                (collection_id, bookmark_id)
                VALUES (?, ?)
            """, (cid, bid))

            flash("Added to collection." if cursor.rowcount
                  else "Already in collection.")

        else:

            cursor = db.execute("""
                DELETE FROM collection_items
                WHERE collection_id = ? AND bookmark_id = ?
            """, (cid, bid))

            flash("Removed from collection." if cursor.rowcount
                  else "Item not found.")

    return redirect("/bookmarks")


# Remove bookmark

@prompts.route("/bookmarks/remove/<int:bookmark_id>", methods=["POST"])
@login_required
def remove_bookmark(bookmark_id):

    db = get_db()

    with db:

        cursor = db.execute("""
            DELETE FROM bookmarks
            WHERE id = ? AND user_id = ?
        """, (bookmark_id, session["user_id"]))

    if not cursor.rowcount:
        abort(404)

    flash("Bookmark removed.")

    return redirect("/bookmarks")


# Delete collection

@prompts.route("/collections/delete/<int:collection_id>", methods=["POST"])
@login_required
def delete_collection(collection_id):

    db = get_db()

    with db:

        cursor = db.execute("""
            DELETE FROM collections
            WHERE id = ? AND user_id = ?
        """, (collection_id, session["user_id"]))

    if not cursor.rowcount:
        abort(404)

    flash("Collection deleted.")

    return redirect("/bookmarks")


# Admin dashboard

@prompts.route("/admin/reports")
@login_required
def admin_reports():

    if not is_admin():
        abort(403)

    reports = get_db().execute("""
        SELECT r.*, p.title, p.body, p.is_hidden,
               u.name AS reporter_name
        FROM reports r
        JOIN prompts p ON p.id = r.prompt_id
        JOIN users u ON u.id = r.user_id
        ORDER BY r.id DESC
    """).fetchall()

    return render_template(
        "admin.html",
        reports=reports
    )


# Admin moderation

@prompts.route("/admin/reports/<int:report_id>", methods=["POST"])
@login_required
def moderate_report(report_id):

    if not is_admin():
        abort(403)

    db = get_db()

    action = request.form.get("action")

    if action not in ("hide", "dismiss"):
        abort(400)

    status = "resolved" if action == "hide" else "dismissed"

    with db:

        cursor = db.execute("""
            UPDATE reports
            SET status = ?, moderator_id = ?,
                reviewed_at = CURRENT_TIMESTAMP
            WHERE id = ? AND status = 'pending'
        """, (status, session["user_id"], report_id))

        if not cursor.rowcount:
            abort(404)

        if action == "hide":

            db.execute("""
                UPDATE prompts SET is_hidden = 1
                WHERE id = (
                    SELECT prompt_id FROM reports WHERE id = ?
                )
            """, (report_id,))

    flash("Report reviewed.")

    return redirect("/admin/reports")