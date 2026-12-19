import sys
import unittest

from pathlib import Path
from unittest.mock import MagicMock, patch

from flask import Flask


src = Path(__file__).resolve().parent.parent / "src"

sys.path.insert(0, str(src))


from controllers.auth import auth
from controllers.prompts import prompts


class BaseTest(unittest.TestCase):

    def setUp(self):

        self.app = Flask(
            __name__,
            template_folder=str(src / "templates")
        )

        self.app.config["TESTING"] = True
        self.app.config["SECRET_KEY"] = "test-only-key"

        self.app.register_blueprint(auth)
        self.app.register_blueprint(prompts)

        self.client = self.app.test_client()

        self.db = MagicMock()

        self.auth_db = patch(
            "controllers.auth.get_db",
            return_value=self.db
        )

        self.prompt_db = patch(
            "controllers.prompts.get_db",
            return_value=self.db
        )

        self.auth_db.start()
        self.prompt_db.start()

        self.addCleanup(self.auth_db.stop)
        self.addCleanup(self.prompt_db.stop)

    def login_user(self):

        with self.client.session_transaction() as session:

            session["user_id"] = 1
            session["user_name"] = "Test User"