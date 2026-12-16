import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
os.environ.setdefault("SECRET_KEY", "test-only-secret")
from app import app

class ChatbotEndpointTests(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True, SESSION_COOKIE_SECURE=False)
        self.client = app.test_client()

    def login_session(self, role="student"):
        with self.client.session_transaction() as session:
            session["user_id"] = 123
            session["role"] = role

    def send(self, message="How can I start an exam?", csrf=True):
        headers = {}
        if csrf:
            headers["X-CSRFToken"] = self.client.get("/csrf-token").get_json()["csrf_token"]
        return self.client.post("/api/chatbot", json={"message": message}, headers=headers)

    def test_login_required(self):
        with patch("ai.chatbot.answer") as answer:
            self.assertEqual(self.send().status_code, 401)
            answer.assert_not_called()

    def test_invalid_role(self):
        self.login_session("unknown")
        with patch("ai.chatbot.answer") as answer:
            self.assertEqual(self.send().status_code, 403)
            answer.assert_not_called()

    def test_missing_csrf(self):
        self.login_session()
        with patch("ai.chatbot.answer") as answer:
            self.assertEqual(self.send(csrf=False).status_code, 400)
            answer.assert_not_called()

    def test_invalid_message(self):
        self.login_session()
        self.assertEqual(self.send("").status_code, 400)

    def test_success(self):
        self.login_session()
        with patch("app.allow_request", return_value=True), patch("ai.chatbot.answer", return_value="Help") as answer:
            response = self.send()
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.get_json(), {"success": True, "response": "Help"})
            answer.assert_called_once_with("How can I start an exam?", "student")

    def test_rate_limit(self):
        self.login_session()
        with patch("app.allow_request", return_value=False), patch("ai.chatbot.answer") as answer:
            self.assertEqual(self.send().status_code, 429)
            answer.assert_not_called()

    def test_provider_error(self):
        self.login_session()
        with patch("app.allow_request", return_value=True), patch("ai.chatbot.answer", side_effect=RuntimeError):
            self.assertEqual(self.send().status_code, 503)

if __name__ == "__main__":
    unittest.main()
