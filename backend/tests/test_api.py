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
        with self.app.app_context():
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

    def test_soft_delete_preserves_admin_visibility_and_edit_history(self):
        user_token = self.signup()
        h = {"Authorization": f"Bearer {user_token}"}
        created = self.client.post("/api/messages", json={
            "subject": "Initial subject",
            "description": "An initial message requesting a conversation.",
            "reasons": ["question"]
        }, headers=h)
        self.assertEqual(created.status_code, 201)
        message_id = created.json["message"]["id"]
        updated = self.client.put(f"/api/messages/{message_id}", json={
            "subject": "Updated subject",
            "description": "A new version with changed details for the conversation.",
            "reasons": ["collaboration", "question"]
        }, headers=h)
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.json["message"]["subject"], "Updated subject")

        denied = self.client.get(f"/api/messages/{message_id}/history", headers=h)
        self.assertEqual(denied.status_code, 403)
        other_token = self.signup("unrelated@example.com")
        denied_edit = self.client.put(f"/api/messages/{message_id}", json={
            "subject": "Unauthorized change",
            "description": "This edit should not be allowed by the server.",
            "reasons": ["other"]
        }, headers={"Authorization": f"Bearer {other_token}"})
        self.assertEqual(denied_edit.status_code, 403)

        deleted = self.client.delete(f"/api/messages/{message_id}", headers=h)
        self.assertEqual(deleted.status_code, 204)
        self.assertEqual(self.client.get("/api/messages", headers=h).json["messages"], [])
        after_delete_edit = self.client.put(f"/api/messages/{message_id}", json={
            "subject": "Deleted message change",
            "description": "This should be blocked after it is hidden.",
            "reasons": ["other"]
        }, headers=h)
        self.assertEqual(after_delete_edit.status_code, 403)

        with self.app.app_context():
            db.session.add(User(name="Owner", email="owner@example.com",
                                role="admin", password_hash=generate_password_hash("password123")))
            db.session.commit()
        admin_login = self.client.post("/api/auth/login", json={
            "email": "owner@example.com", "password": "password123"
        })
        ah = {"Authorization": "Bearer " + admin_login.json["token"]}
        admin_messages = self.client.get("/api/messages", headers=ah).json["messages"]
        self.assertEqual(len(admin_messages), 1)
        self.assertTrue(admin_messages[0]["hidden_by_user"])
        self.assertEqual(admin_messages[0]["subject"], "Updated subject")
        revisions = self.client.get(f"/api/messages/{message_id}/history", headers=ah).json["revisions"]
        self.assertEqual(len(revisions), 2)
        self.assertEqual(revisions[0]["subject"], "Initial subject")
        self.assertEqual(revisions[1]["subject"], "Updated subject")

    def test_readiness_checks_database(self):
        response = self.client.get("/api/ready")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["database"], "connected")

    def test_contact_requires_auth(self):
        response = self.client.post("/api/messages", json={})
        self.assertEqual(response.status_code, 401)


if __name__ == "__main__":
    unittest.main()
