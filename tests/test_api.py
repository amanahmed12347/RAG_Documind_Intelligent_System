"""API wiring and error-envelope tests that do not require external services."""

from rest_framework.test import APIClient
from django.test import SimpleTestCase

from accounts.jwt import generate_token


class InfrastructureTests(SimpleTestCase):
    def setUp(self):
        self.client = APIClient()

    def test_health_endpoint(self):
        response = self.client.get("/actuator/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "UP"})

    def test_frontend_entry_points(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get("/login.html").status_code, 200)
        self.assertEqual(self.client.get("/css/style.css").status_code, 200)
        self.assertEqual(self.client.get("/js/app.js").status_code, 200)

    def test_favicon_is_svg(self):
        response = self.client.get("/favicon.ico")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "image/svg+xml")


class AuthenticationTests(SimpleTestCase):
    def setUp(self):
        self.client = APIClient()

    def test_protected_endpoint_requires_token(self):
        response = self.client.get("/api/documents")
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["status"], 401)
        self.assertIn("message", response.json())

    def test_invalid_token_is_rejected(self):
        self.client.credentials(HTTP_AUTHORIZATION="Bearer not-a-token")
        response = self.client.get("/api/documents")
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["message"], "Invalid token")

    def test_signup_validation_uses_api_error_envelope(self):
        response = self.client.post(
            "/api/auth/signup",
            {"email": "person@example.com", "name": "Person"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        body = response.json()
        self.assertEqual(body["status"], 400)
        self.assertIn("timestamp", body)
        self.assertIn("password", body["message"])

    def test_ask_validation_uses_api_error_envelope(self):
        token = generate_token("person@example.com")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        response = self.client.post("/ask/stream", {}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["status"], 400)

    def test_generated_token_contains_subject_and_expiry(self):
        import jwt
        from django.conf import settings

        token = generate_token("person@example.com")
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
        self.assertEqual(payload["sub"], "person@example.com")
        self.assertIn("exp", payload)
