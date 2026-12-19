from repositories.version_repository import VersionRepository
from flask import (
    Blueprint, render_template, request,
    redirect, session, abort, flash
)

from controllers.auth import login_required
from models.database import get_db
from repositories.prompt_repository import PromptRepository
from repositories.user_repository import UserRepository
from repositories.community_repository import CommunityRepository
from repositories.collection_repository import CollectionRepository
from models.variables import (
    extract_variables, save_variables, get_variables
)


prompts = Blueprint("prompts", __name__)


# Helper functions

def get_categories():
    return PromptRepository.get_categories()


def get_prompt(prompt_id, owner=False):

    row = PromptRepository.find_by_id(prompt_id)

    if not row:
        abort(404)

    if owner:

        if row["owner_id"] != session.get("user_id"):
            abort(403)

    elif row["status"] != "published" or row["is_hidden"]:
        abort(404)

    return row


def is_admin():
    return UserRepository.is_admin(session.get("user_id"))


@prompts.app_context_processor
def permissions():
    return {"is_admin": is_admin()}


# Tags

def save_tags(db, prompt_id, text):
    PromptRepository.save_tags(db, prompt_id, text)


def get_tags(prompt_id):
    return PromptRepository.get_tags(prompt_id)


# Profile

@prompts.route("/profile", methods=["GET", "POST"])
@login_required
def profile():

    db = get_db()
    uid = session["user_id"]

    user = UserRepository.find_profile(uid)

    if not user:
        abort(404)

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        bio = request.form.get("biography", "").strip()

        if name and len(name) <= 100 and len(bio) <= 500:

            UserRepository.update_profile(uid, name, bio)

            session["user_name"] = name

            flash("Profile updated.")
            return redirect("/profile")

        flash("Invalid profile information.")

    return render_template("profile.html", user=user)


# Dashboard

@prompts.route("/dashboard")
@login_required
def dashboard():

    rows = PromptRepository.find_by_owner(session["user_id"])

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

        valid = PromptRepository.category_exists(category)

        if error:
            flash(error)

        elif not title or not body or len(title) > 200:
            flash("Enter a valid title and template.")

        elif not valid or status not in ("draft", "published"):
            flash("Invalid category or status.")

        else:

            with db:

                if row:

                    VersionRepository.save(db, prompt_id)
                    PromptRepository.update(
                        db, prompt_id, session["user_id"],
                        title, body, status, category
                    )

                else:

                    prompt_id = PromptRepository.create(
                        db, session["user_id"], title,
                        body, status, category
                    )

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

    PromptRepository.delete(prompt_id, session["user_id"])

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

    rows, tags = PromptRepository.search(q, category, tag, sort)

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

    row = PromptRepository.find_visible(prompt_id, session.get("user_id"))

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

    CommunityRepository.rate(session["user_id"], prompt_id, score)

    flash("Rating saved.")

    return redirect(f"/workbench/{prompt_id}")


# Bookmark

@prompts.route("/bookmark/<int:prompt_id>", methods=["POST"])
@login_required
def bookmark_prompt(prompt_id):

    get_prompt(prompt_id)

    count = CommunityRepository.bookmark(session["user_id"], prompt_id)

    flash("Bookmark saved." if count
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

    existing = CommunityRepository.find_pending_report(uid, prompt_id)

    if not reason or len(reason) > 500:

        flash("Enter a valid reason.")

    elif existing:

        flash("Already reported.")

    else:

        CommunityRepository.create_report(uid, prompt_id, reason)

        flash("Report submitted.")

    return redirect(f"/workbench/{prompt_id}")


# Bookmarks page

@prompts.route("/bookmarks")
@login_required
def bookmarks_page():

    db = get_db()
    uid = session["user_id"]

    bookmarks = CommunityRepository.get_bookmarks(uid)

    collections = CollectionRepository.find_by_user(uid)

    items = CommunityRepository.get_collection_items(uid)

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

        count = CollectionRepository.create(
            session["user_id"], name, description
        )

        flash("Collection created." if count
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

    valid = CollectionRepository.find_valid_item(cid, bid, uid)

    if not valid:
        abort(403)

    with db:

        if request.path == "/collections/add":

            get_prompt(valid["prompt_id"])

            count = CollectionRepository.add_item(db, cid, bid)

            flash("Added to collection." if count
                  else "Already in collection.")

        else:

            count = CollectionRepository.remove_item(db, cid, bid)

            flash("Removed from collection." if count
                  else "Item not found.")

    return redirect("/bookmarks")


# Remove bookmark

@prompts.route("/bookmarks/remove/<int:bookmark_id>", methods=["POST"])
@login_required
def remove_bookmark(bookmark_id):

    count = CommunityRepository.remove_bookmark(bookmark_id, session["user_id"])

    if not count:
        abort(404)

    flash("Bookmark removed.")

    return redirect("/bookmarks")


# Delete collection

@prompts.route("/collections/delete/<int:collection_id>", methods=["POST"])
@login_required
def delete_collection(collection_id):

    count = CollectionRepository.delete(
        collection_id, session["user_id"]
    )

    if not count:
        abort(404)

    flash("Collection deleted.")

    return redirect("/bookmarks")


# Admin dashboard

@prompts.route("/admin/reports")
@login_required
def admin_reports():

    if not is_admin():
        abort(403)

    reports = CommunityRepository.get_reports()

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

    if not CommunityRepository.moderate(
        report_id, session["user_id"], action, status
    ):
        abort(404)

    flash("Report reviewed.")

    return redirect("/admin/reports")

# FR-21: Fork a published prompt

@prompts.route("/fork/<int:prompt_id>", methods=["POST"])
@login_required
def fork_prompt(prompt_id):

    row = get_prompt(prompt_id)

    if row["owner_id"] == session["user_id"]:
        abort(400)

    new_id = PromptRepository.copy_prompt(
        prompt_id,
        session["user_id"],
        ("Fork of " + row["title"])[:200]
    )

    flash("Prompt forked successfully.")
    return redirect(f"/edit/{new_id}")


# FR-22: Export prompt as a text file

@prompts.route("/export/<int:prompt_id>")
def export_prompt(prompt_id):

    from flask import Response

    row = get_visible_prompt(prompt_id)

    return Response(
        row["body"],
        content_type="text/plain; charset=utf-8",
        headers={
            "Content-Disposition":
                f'attachment; filename="prompt-{prompt_id}.txt"'
        }
    )


# FR-25: Duplicate personal prompt

@prompts.route("/duplicate/<int:prompt_id>", methods=["POST"])
@login_required
def duplicate_prompt(prompt_id):

    row = get_prompt(prompt_id, True)

    if row["is_hidden"]:
        abort(403)

    new_id = PromptRepository.copy_prompt(
        prompt_id,
        session["user_id"],
        ("Copy of " + row["title"])[:200]
    )

    flash("Prompt duplicated successfully.")
    return redirect(f"/edit/{new_id}")


# FR-24: Rename collection

@prompts.route("/collections/rename/<int:collection_id>",
               methods=["POST"])
@login_required
def rename_collection(collection_id):

    import sqlite3

    name = request.form.get("name", "").strip()

    if not name or len(name) > 100:
        flash("Invalid collection name.")
        return redirect("/bookmarks")

    try:
        count = CollectionRepository.rename(
            collection_id,
            session["user_id"],
            name
        )

        if not count:
            abort(404)

        flash("Collection renamed successfully.")

    except sqlite3.IntegrityError:
        flash("Collection name already exists.")

    return redirect("/bookmarks")


# FR-23: Prompt Version History

@prompts.route("/history/<int:prompt_id>")
@login_required
def prompt_history(prompt_id):

    row = get_prompt(prompt_id, True)

    versions = VersionRepository.find_by_prompt(prompt_id)

    return render_template(
        "history.html",
        row=row,
        versions=versions
    )
