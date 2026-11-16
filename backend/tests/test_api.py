import os
import tempfile
import unittest

from sqlalchemy import select
from werkzeug.security import generate_password_hash

from app import User, create_app, db


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        database = os.path.join(self.temp_dir.name, "testing.db")
        self.app = create_app({
            "TESTING": True,
            "SECRET_KEY": "test-only-secret",
            "SQLALCHEMY_DATABASE_URI": "sqlite:///" + database,
        })
        self.client = self.app.test_client()

    def tearDown(self):
        db.session.remove()
        self.temp_dir.cleanup()

    def signup(self, email="reader@example.com"):
        response = self.client.post("/api/auth/register", json={
            "name": "Reader", "email": email, "password": "strongPassword123",
            "role": "admin",
        })
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json["user"]["role"], "user")
        return response.json["token"]

    def test_signup_cannot_become_admin(self):
        token = self.signup()
        response = self.client.post("/api/projects", json={
            "title": "Test", "summary": "Project", "category": "Web"
        }, headers={"Authorization": f"Bearer {token}"})
        self.assertEqual(response.status_code, 403)

    def test_private_messages_visible_only_to_author_and_admin(self):
        token = self.signup()
        h = {"Authorization": f"Bearer {token}"}
        response = self.client.post("/api/messages", json={
            "subject": "Working together", "description": "I would like to collaborate on a website.",
            "reasons": ["collaboration", "question"]
        }, headers=h)
        self.assertEqual(response.status_code, 201)
        second = self.signup("another@example.com")
        result = self.client.get("/api/messages", headers={"Authorization": f"Bearer {second}"})
        self.assertEqual(result.json["messages"], [])
        self.assertEqual(len(self.client.get("/api/messages", headers=h).json["messages"]), 1)

    def test_admin_can_manage_projects(self):
        self.signup()
        with self.app.app_context():
            admin = User(name="Owner", email="owner@example.com",
                         role="admin", password_hash=generate_password_hash("password123"))
            db.session.add(admin)
            db.session.commit()
        login = self.client.post("/api/auth/login", json={
            "email": "owner@example.com", "password": "password123"
        })
        h = {"Authorization": "Bearer " + login.json["token"]}
        created = self.client.post("/api/projects", json={
            "title": "Project Nest", "summary": "A portfolio management application.",
            "category": "Full stack", "stack": ["Vue", "Flask"],
            "published": True, "featured": True
        }, headers=h)
        self.assertEqual(created.status_code, 201)
        self.assertEqual(len(self.client.get("/api/projects").json["projects"]), 1)

    def test_contact_requires_auth(self):
        response = self.client.post("/api/messages", json={})
        self.assertEqual(response.status_code, 401)


if __name__ == "__main__":
    unittest.main()
