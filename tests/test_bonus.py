from tests.test_setup import BaseTest
from unittest.mock import patch


class BonusTests(BaseTest):

    # UT-13: Prevent forking your own prompt

    @patch("controllers.prompts.get_prompt")
    def test_fork_own_prompt(self, mock_prompt):

        self.login_user()

        mock_prompt.return_value = {
            "id": 1,
            "owner_id": 1,
            "status": "published",
            "is_hidden": 0
        }

        response = self.client.post("/fork/1")

        self.assertEqual(response.status_code, 400)

    # UT-14: Export prompt as TXT

    @patch("controllers.prompts.get_visible_prompt")
    def test_export_prompt(self, mock_prompt):

        mock_prompt.return_value = {
            "id": 1,
            "body": "Explain Python programming"
        }

        response = self.client.get("/export/1")

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data,
            b"Explain Python programming"
        )

        self.assertIn(
            "attachment",
            response.headers["Content-Disposition"]
        )

        self.assertEqual(
            response.mimetype,
            "text/plain"
        )

    # UT-15: Prevent unauthorized duplication

    def test_duplicate_other_prompt(self):

        self.login_user()

        self.db.execute.return_value.fetchone.return_value = {
            "id": 5,
            "owner_id": 2,
            "is_hidden": 0
        }

        response = self.client.post("/duplicate/5")

        self.assertEqual(response.status_code, 403)

    # UT-16: Reject empty collection name

    @patch("controllers.prompts.CollectionRepository.rename")
    def test_empty_collection_name(self, mock_rename):

        self.login_user()

        response = self.client.post(
            "/collections/rename/1",
            data={"name": "   "}
        )

        self.assertIn(
            response.status_code,
            [302, 400]
        )

        mock_rename.assert_not_called()
