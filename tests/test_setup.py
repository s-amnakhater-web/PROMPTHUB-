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

        import importlib

        modules = [
            "controllers.auth",
            "controllers.prompts",
            "repositories.user_repository",
            "repositories.prompt_repository",
            "repositories.community_repository",
            "repositories.collection_repository",
            "repositories.version_repository",
            "models.variables"
        ]

        for name in modules:
            module = importlib.import_module(name)

            if hasattr(module, "get_db"):
                patcher = patch(
                    name + ".get_db",
                    return_value=self.db
                )
                patcher.start()
                self.addCleanup(patcher.stop)

    def login_user(self):

        with self.client.session_transaction() as session:

            session["user_id"] = 1
            session["user_name"] = "Test User"