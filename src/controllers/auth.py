import re
import sqlite3

from functools import wraps

from flask import (
    Blueprint, render_template, request,
    redirect, session, flash
)

from patterns.password_adapter import WerkzeugPasswordAdapter

from repositories.user_repository import UserRepository


auth = Blueprint("auth", __name__)

password_service = WerkzeugPasswordAdapter()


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

            try:
                UserRepository.create(
                    name,
                    email,
                    password_service.hash_password(password)
                )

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

        user = UserRepository.find_by_email(email)

        if user and password_service.verify_password(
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