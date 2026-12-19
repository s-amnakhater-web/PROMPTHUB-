import os

from flask import Flask, session, redirect, url_for

from config import CONFIGS
from controllers.auth import auth
from controllers.prompts import prompts
from models.database import close_db, init_db


def create_app(config_name="production", test_config=None):

    app = Flask(__name__)

    app.config.from_object(CONFIGS[config_name])

    if test_config is not None:
        app.config.update(test_config)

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

    return app


if __name__ == "__main__":
    create_app("development").run()
