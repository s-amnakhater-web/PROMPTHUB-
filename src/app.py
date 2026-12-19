import os
import secrets

from flask import Flask, session, redirect, url_for

from controllers.auth import auth
from controllers.prompts import prompts
from models.database import close_db, init_db


app = Flask(__name__)

app.secret_key = (
    os.environ.get("SECRET_KEY")
    or secrets.token_hex(32)
)

app.register_blueprint(auth)
app.register_blueprint(prompts)

app.teardown_appcontext(close_db)


with app.app_context():
    init_db()


@app.route("/")
def home():

    if session.get("user_id"):
        return redirect(url_for("prompts.dashboard"))

    return redirect(url_for("prompts.library"))


if __name__ == "__main__":
    app.run(debug=False)