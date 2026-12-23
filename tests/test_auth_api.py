"""Automated test suite for OG UTILITIES authentication and JWT authorization APIs."""

from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.config import get_settings
from backend.database import Base, get_db
from backend.main import app
from backend.models.user import User

settings = get_settings()

# Isolated in-memory SQLite engine for fast, deterministic API integration tests
TEST_ENGINE = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=TEST_ENGINE)


@pytest.fixture(autouse=True)
def reset_database():
    """Create fresh tables before each test and drop them afterward."""
    Base.metadata.create_all(bind=TEST_ENGINE)
    yield
    Base.metadata.drop_all(bind=TEST_ENGINE)


@pytest.fixture
def db_session():
    """Provide a test database session."""
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client(db_session):
    """Provide a FastAPI TestClient with overridden get_db dependency."""

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


VALID_USER = {
    "full_name": "Sairam",
    "email": "sairam@example.com",
    "mobile_number": "9876543210",
    "password": "SecurePassword@123",
}


class TestRegistrationAPI:
    """Tests for POST /api/v1/auth/register."""

    def test_successful_registration(self, client):
        resp = client.post("/api/v1/auth/register", json=VALID_USER)
        assert resp.status_code == 201
        body = resp.json()
        assert body["success"] is True
        assert body["message"] == "User registered successfully"
        assert body["data"]["full_name"] == "Sairam"
        assert body["data"]["email"] == "sairam@example.com"
        assert body["data"]["user_id"].startswith("OG-")
        assert len(body["data"]["user_id"]) == 9
        assert body["data"]["user_id"][3:].isdigit()
        assert "password" not in body["data"]
        assert "password_hash" not in body["data"]

    def test_duplicate_email(self, client):
        assert client.post("/api/v1/auth/register", json=VALID_USER).status_code == 201
        dup = {**VALID_USER, "mobile_number": "9123456789"}
        resp = client.post("/api/v1/auth/register", json=dup)
        assert resp.status_code == 409
        assert resp.json()["success"] is False

    def test_duplicate_mobile_number(self, client):
        assert client.post("/api/v1/auth/register", json=VALID_USER).status_code == 201
        dup = {**VALID_USER, "email": "other@example.com"}
        resp = client.post("/api/v1/auth/register", json=dup)
        assert resp.status_code == 409
        assert resp.json()["success"] is False

    def test_invalid_email(self, client):
        bad = {**VALID_USER, "email": "not-an-email"}
        resp = client.post("/api/v1/auth/register", json=bad)
        assert resp.status_code == 422

    def test_invalid_mobile_number(self, client):
        bad = {**VALID_USER, "mobile_number": "12345"}
        resp = client.post("/api/v1/auth/register", json=bad)
        assert resp.status_code == 422

    def test_weak_password(self, client):
        bad = {**VALID_USER, "password": "weak"}
        resp = client.post("/api/v1/auth/register", json=bad)
        assert resp.status_code == 422

    def test_empty_mandatory_fields(self, client):
        resp = client.post(
            "/api/v1/auth/register",
            json={"full_name": "", "email": "", "mobile_number": "", "password": ""},
        )
        assert resp.status_code == 422


class TestLoginAPI:
    """Tests for POST /api/v1/auth/login."""

    def test_login_with_email(self, client):
        client.post("/api/v1/auth/register", json=VALID_USER)
        resp = client.post(
            "/api/v1/auth/login",
            json={"username": "sairam@example.com", "password": "SecurePassword@123"},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        assert body["data"]["token_type"] == "bearer"
        assert body["data"]["access_token"]
        assert body["data"]["user"]["email"] == "sairam@example.com"

    def test_login_with_mobile_number(self, client):
        client.post("/api/v1/auth/register", json=VALID_USER)
        resp = client.post(
            "/api/v1/auth/login",
            json={"username": "9876543210", "password": "SecurePassword@123"},
        )
        assert resp.status_code == 200
        assert resp.json()["data"]["access_token"]

    def test_incorrect_password(self, client):
        client.post("/api/v1/auth/register", json=VALID_USER)
        resp = client.post(
            "/api/v1/auth/login",
            json={"username": "sairam@example.com", "password": "WrongPassword@999"},
        )
        assert resp.status_code == 401
        assert resp.json()["message"] == "Invalid email/mobile number or password."

    def test_non_existing_user(self, client):
        resp = client.post(
            "/api/v1/auth/login",
            json={"username": "nobody@example.com", "password": "SecurePassword@123"},
        )
        assert resp.status_code == 401
        assert resp.json()["message"] == "Invalid email/mobile number or password."

    def test_inactive_account(self, client, db_session):
        client.post("/api/v1/auth/register", json=VALID_USER)
        user = db_session.query(User).filter(User.email == "sairam@example.com").first()
        user.is_active = False
        db_session.commit()

        resp = client.post(
            "/api/v1/auth/login",
            json={"username": "sairam@example.com", "password": "SecurePassword@123"},
        )
        assert resp.status_code == 403

    def test_missing_credentials(self, client):
        resp = client.post("/api/v1/auth/login", json={"username": "", "password": ""})
        assert resp.status_code == 422


class TestJWTAuthorization:
    """Tests for protected GET /api/v1/auth/me endpoint."""

    def test_valid_token(self, client):
        client.post("/api/v1/auth/register", json=VALID_USER)
        login_resp = client.post(
            "/api/v1/auth/login",
            json={"username": "sairam@example.com", "password": "SecurePassword@123"},
        )
        token = login_resp.json()["data"]["access_token"]

        me_resp = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert me_resp.status_code == 200
        data = me_resp.json()["data"]
        assert data["email"] == "sairam@example.com"
        assert data["mobile_number"] == "9876543210"
        assert "password_hash" not in data

    def test_invalid_token(self, client):
        resp = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer invalid.jwt.token"},
        )
        assert resp.status_code == 401

    def test_expired_token(self, client):
        client.post("/api/v1/auth/register", json=VALID_USER)
        past = datetime.now(timezone.utc) - timedelta(minutes=10)
        expired_token = jwt.encode(
            {
                "sub": "OG-123456",
                "iat": int((past - timedelta(minutes=30)).timestamp()),
                "exp": int(past.timestamp()),
                "type": "access",
            },
            settings.jwt_secret_key,
            algorithm=settings.jwt_algorithm,
        )
        resp = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {expired_token}"},
        )
        assert resp.status_code == 401

    def test_missing_token(self, client):
        resp = client.get("/api/v1/auth/me")
        assert resp.status_code == 401
