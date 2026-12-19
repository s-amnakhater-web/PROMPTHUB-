import re
import sqlite3

from functools import wraps

from flask import (
    Blueprint, render_template, request,
    redirect, session, flash
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from models.database import get_db


auth = Blueprint("auth", __name__)


# Login protection

def login_required(view):

    @wraps(view)
    def wrapped(*args, **kwargs):

        if "user_id" not in session:
            flash("Please login first.")
            return redirect("/login")

        return view(*args, **kwargs)

    return wrapped


# Registration

@auth.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "").strip()

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get("password", "")

        pattern = r"[^@\s]+@[^@\s]+\.[^@\s]+"

        if not name or len(name) > 100:

            flash("Enter a valid name.")

        elif not re.fullmatch(pattern, email):

            flash("Enter a valid email address.")

        elif len(password) < 8:

            flash("Password must contain at least 8 characters.")

        else:

            db = get_db()

            try:

                with db:

                    db.execute("""
                        INSERT INTO users
                        (name, email, password_hash)
                        VALUES (?, ?, ?)
                    """, (
                        name,
                        email,
                        generate_password_hash(password)
                    ))

                flash("Account created successfully.")

                return redirect("/login")

            except sqlite3.IntegrityError:

                flash("Email already registered.")

            except sqlite3.DatabaseError:

                flash("Could not create account. Try again.")

    return render_template(
        "auth.html",
        mode="register"
    )


# Login

@auth.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get("password", "")

        user = get_db().execute("""
            SELECT * FROM users
            WHERE email = ?
        """, (email,)).fetchone()

        if user and check_password_hash(
            user["password_hash"], password
        ):

            session.clear()

            session["user_id"] = user["id"]
            session["user_name"] = user["name"]

            return redirect("/dashboard")

        flash("Invalid email or password.")

    return render_template(
        "auth.html",
        mode="login"
    )


# Logout

@auth.route("/logout", methods=["POST"])
def logout():

    session.clear()

    flash("Logged out successfully.")

    return redirect("/library")