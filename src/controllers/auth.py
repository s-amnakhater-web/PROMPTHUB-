
import sqlite3
from functools import wraps

from flask import (
    Blueprint, flash, redirect, render_template,
    request, session, url_for
)
from werkzeug.security import generate_password_hash, check_password_hash
from models.database import get_db

auth = Blueprint("auth", __name__)


def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("auth.login"))
        return func(*args, **kwargs)
    return wrapper


@auth.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or "@" not in email or len(password) < 8:
            flash("Please enter valid information.")
        else:
            db = get_db()
            try:
                db.execute(
                    "INSERT INTO users(name, email, password_hash) VALUES (?, ?, ?)",
                    (name, email, generate_password_hash(password))
                )
                db.commit()
                flash("Account created. Please log in.")
                return redirect(url_for("auth.login"))
            except sqlite3.IntegrityError:
                db.rollback()
                flash("Email is already registered.")

    return render_template("auth.html", mode="register")


@auth.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = get_db().execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()

        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            return redirect(url_for("home"))

        flash("Incorrect email or password.")

    return render_template("auth.html", mode="login")


@auth.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

