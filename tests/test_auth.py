from tests.test_setup import BaseTest
from unittest.mock import patch


class AuthTests(BaseTest):

    # UT-01: Invalid registration email

    def test_invalid_email(self):

        self.db.execute.return_value.fetchone.return_value = None

        response = self.client.post("/register", data={
            "name": "Test User",
            "email": "wrong-email",
            "password": "Password123"
        })

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            b"Enter a valid email address.",
            response.data
        )

        for call in self.db.execute.call_args_list:
            self.assertNotIn(
                "INSERT INTO users", call.args[0]
            )


    # UT-02: Incorrect password

    @patch("patterns.password_adapter.check_password_hash",
           return_value=False)
    def test_wrong_password(self, mock_password):

        self.db.execute.return_value.fetchone.return_value = {
            "id": 1,
            "name": "Test User",
            "password_hash": "test-hash",
            "role": "member"
        }

        response = self.client.post("/login", data={
            "email": "test@example.com",
            "password": "WrongPassword"
        })

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            b"Invalid email or password.",
            response.data
        )

        with self.client.session_transaction() as session:
            self.assertNotIn("user_id", session)


    # UT-03: Logout

    def test_logout(self):

        self.login_user()

        response = self.client.post("/logout")

        self.assertEqual(response.status_code, 302)

        self.assertTrue(
            response.location.endswith("/library")
        )

        with self.client.session_transaction() as session:
            self.assertNotIn("user_id", session)


    # UT-04: Empty profile name

    def test_empty_profile_name(self):

        self.login_user()

        self.db.execute.return_value.fetchone.return_value = {
            "id": 1,
            "name": "Test User",
            "email": "test@example.com",
            "biography": "",
            "role": "member"
        }

        response = self.client.post("/profile", data={
            "name": "   ",
            "biography": "Student"
        })

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            b"Invalid profile information.",
            response.data
        )

        for call in self.db.execute.call_args_list:
            self.assertNotIn(
                "UPDATE users", call.args[0]
            )