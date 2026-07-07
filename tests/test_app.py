import os
import tempfile
import unittest

from portal import create_app
from portal.extensions import db
from portal.models import Tenant, User


class PortalTestCase(unittest.TestCase):
    def setUp(self):
        self.db_fd, self.db_path = tempfile.mkstemp(suffix=".db")
        self.app = create_app({
            "TESTING": True,
            "WTF_CSRF_ENABLED": False,
            "SQLALCHEMY_DATABASE_URI": "sqlite:///" + self.db_path,
            "SECRET_KEY": "test-secret",
        })
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()
            tenant = Tenant(tenant_code="TNT-TEST-001", name="Tenant Test", phone="628123")
            db.session.add(tenant)
            db.session.flush()
            user = User(username="tenanttest", full_name="Tenant Test", role="tenant", tenant_id=tenant.id)
            user.set_password("Password123!")
            frontliner = User(username="fronttest", full_name="Front Test", role="frontliner")
            frontliner.set_password("Password123!")
            db.session.add_all([user, frontliner])
            db.session.commit()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
        os.close(self.db_fd)
        os.unlink(self.db_path)

    def _csrf(self):
        with self.client.session_transaction() as session:
            session["_csrf_token"] = "test-token"
        return "test-token"

    def test_homepage(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Daftar / Pesan Sekarang", response.data)

    def test_tenant_login_and_dashboard(self):
        token = self._csrf()
        response = self.client.post("/login", data={
            "_csrf_token": token,
            "username": "tenanttest",
            "password": "Password123!",
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Dashboard Tenant", response.data)
        self.assertIn(b"TNT-TEST-001", response.data)

    def test_frontliner_cannot_be_tenant(self):
        token = self._csrf()
        self.client.post("/login", data={
            "_csrf_token": token,
            "username": "fronttest",
            "password": "Password123!",
        })
        response = self.client.get("/tenant/")
        self.assertEqual(response.status_code, 403)


if __name__ == "__main__":
    unittest.main()
