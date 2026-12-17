import unittest

from secure_app import app


class SecurityTests(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_sql_parameterization(self):
        response = self.client.get(
            "/",
            query_string={"name": "O'Connor"}
        )

        self.assertEqual(
            response.status_code, 200
        )

        self.assertIn(
            "O&#39;Connor",
            response.get_data(as_text=True)
        )

        self.assertIn(
            "<li>3 — O&#39;Connor</li>",
            response.get_data(as_text=True)
        )

    def test_xss_escaping(self):
        response = self.client.get(
            "/",
            query_string={"name": "<b>Hello</b>"}
        )

        html = response.get_data(as_text=True)

        self.assertIn(
            "&lt;b&gt;Hello&lt;/b&gt;",
            html
        )

        self.assertNotIn(
            "<b>Hello</b>",
            html
        )

    def test_csp(self):
        response = self.client.get("/")

        self.assertIn(
            "script-src 'none'",
            response.headers[
                "Content-Security-Policy"
            ]
        )

    def test_csrf_missing(self):
        self.client.get("/")

        response = self.client.post(
            "/update",
            data={"display_name": "New Name"}
        )

        self.assertEqual(
            response.status_code, 403
        )

    def test_csrf_invalid(self):
        self.client.get("/")

        response = self.client.post(
            "/update",
            data={
                "display_name": "New Name",
                "csrf_token": "invalid"
            }
        )

        self.assertEqual(
            response.status_code, 403
        )

    def test_csrf_valid(self):
        self.client.get("/")

        with self.client.session_transaction() as s:
            token = s["csrf_token"]

        response = self.client.post(
            "/update",
            data={
                "display_name": "New Name",
                "csrf_token": token
            },
            follow_redirects=True
        )

        self.assertEqual(
            response.status_code, 200
        )

        self.assertIn(
            "Current name: New Name",
            response.get_data(as_text=True)
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)