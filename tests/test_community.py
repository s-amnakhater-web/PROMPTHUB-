from tests.test_setup import BaseTest


class CommunityTests(BaseTest):

    # UT-11: Reject invalid rating

    def test_invalid_rating(self):

        self.login_user()

        self.db.execute.return_value.fetchone.return_value = {
            "id": 1,
            "status": "published",
            "is_hidden": 0
        }

        for score in [0, 6, -1]:

            with self.subTest(score=score):

                response = self.client.post(
                    "/rate/1",
                    data={"score": score}
                )

                self.assertEqual(response.status_code, 400)

        for call in self.db.execute.call_args_list:
            self.assertNotIn(
                "INSERT INTO ratings", call.args[0]
            )


    # UT-12: Prevent unauthorized admin access

    def test_member_admin_access(self):

        self.login_user()

        self.db.execute.return_value.fetchone.return_value = {
            "role": "member"
        }

        response = self.client.get("/admin/reports")

        self.assertEqual(response.status_code, 403)