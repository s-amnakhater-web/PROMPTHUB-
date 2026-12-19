from tests.test_setup import BaseTest

from repositories.prompt_repository import PromptRepository


class PromptTests(BaseTest):

    # UT-05: Empty prompt title

    def test_empty_title(self):

        self.login_user()

        self.db.execute.return_value.fetchone.return_value = {
            "id": 1,
            "role": "member"
        }

        self.db.execute.return_value.fetchall.return_value = []

        response = self.client.post("/new", data={
            "title": "",
            "body": "Explain Python",
            "category_id": 1,
            "status": "draft"
        })

        self.assertIn(
            b"Enter a valid title and template.",
            response.data
        )

        for call in self.db.execute.call_args_list:
            self.assertNotIn(
                "INSERT INTO prompts", call.args[0]
            )


    # UT-06: Unauthorized editing

    def test_edit_other_prompt(self):

        self.login_user()

        self.db.execute.return_value.fetchone.return_value = {
            "id": 5,
            "owner_id": 2
        }

        response = self.client.post("/edit/5", data={
            "title": "Changed Title"
        })

        self.assertEqual(response.status_code, 403)


    # UT-07: Unauthorized deletion

    def test_delete_other_prompt(self):

        self.login_user()

        self.db.execute.return_value.fetchone.return_value = {
            "id": 5,
            "owner_id": 2
        }

        response = self.client.post("/delete/5")

        self.assertEqual(response.status_code, 403)

        for call in self.db.execute.call_args_list:
            self.assertNotIn(
                "DELETE FROM prompts", call.args[0]
            )


    # UT-08: Invalid publishing variables

    def test_invalid_publish(self):

        self.login_user()

        self.db.execute.return_value.fetchone.return_value = {
            "id": 1,
            "role": "member"
        }

        self.db.execute.return_value.fetchall.return_value = []

        response = self.client.post("/new", data={
            "title": "Study Helper",
            "body": "Explain {{123topic}}",
            "category_id": 1,
            "status": "published"
        })

        self.assertIn(
            b"Invalid variable.",
            response.data
        )

        for call in self.db.execute.call_args_list:
            self.assertNotIn(
                "INSERT INTO prompts", call.args[0]
            )


    # UT-09: Duplicate tags

    def test_duplicate_tags(self):

        PromptRepository.save_tags(
            self.db,
            1,
            "Python, python, AI, ai"
        )

        inserted = []

        for call in self.db.execute.call_args_list:

            if "INSERT OR IGNORE INTO tags" in call.args[0]:
                inserted.append(call.args[1][0])

        self.assertEqual(len(inserted), 2)

        self.assertEqual(set(inserted), {"python", "ai"})