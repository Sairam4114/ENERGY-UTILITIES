"""Automated test suite for OG UTILITIES Plans Management APIs."""

from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.database import Base, get_db
from backend.main import app
from backend.models.plan import UserPlanSubscription, UtilityPlan

TEST_ENGINE = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=TEST_ENGINE)


@pytest.fixture(autouse=True)
def reset_database():
    """Create fresh tables and seed plans before each test."""
    Base.metadata.create_all(bind=TEST_ENGINE)
    db = TestingSessionLocal()
    try:
        db.add_all(
            [
                UtilityPlan(
                    plan_code="ELEC-STD-12",
                    plan_name="Standard Electricity Plan",
                    utility_type="ELECTRICITY",
                    description="Fixed-rate electricity plan.",
                    rate_amount=Decimal("0.1020"),
                    rate_currency="USD",
                    rate_unit="kWh",
                    contract_duration_months=12,
                    is_active=True,
                ),
                UtilityPlan(
                    plan_code="ELEC-INACTIVE",
                    plan_name="Legacy Electricity Plan",
                    utility_type="ELECTRICITY",
                    description="Retired plan.",
                    rate_amount=Decimal("0.0900"),
                    rate_currency="USD",
                    rate_unit="kWh",
                    contract_duration_months=12,
                    is_active=False,
                ),
                UtilityPlan(
                    plan_code="GAS-STD-12",
                    plan_name="Standard Natural Gas Plan",
                    utility_type="NATURAL_GAS",
                    description="Fixed-rate natural gas plan.",
                    rate_amount=Decimal("0.1020"),
                    rate_currency="USD",
                    rate_unit="CCF",
                    contract_duration_months=12,
                    is_active=True,
                ),
            ]
        )
        db.commit()
    finally:
        db.close()

    yield
    Base.metadata.drop_all(bind=TEST_ENGINE)


@pytest.fixture
def db_session():
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def _register_and_login(client: TestClient, email: str, mobile: str) -> str:
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Test User",
            "email": email,
            "mobile_number": mobile,
            "password": "SecurePassword@123",
        },
    )
    assert reg.status_code == 201
    login = client.post(
        "/api/v1/auth/login",
        json={"username": email, "password": "SecurePassword@123"},
    )
    assert login.status_code == 200
    return login.json()["data"]["access_token"]


class TestPlansCatalogAPI:
    def test_list_active_plans_only(self, client):
        resp = client.get("/api/plans")
        assert resp.status_code == 200
        plans = resp.json()["plans"]
        assert len(plans) == 2
        assert all(p["is_active"] is True for p in plans)

    def test_filter_plans_by_utility_type(self, client):
        elec = client.get("/api/plans?utility_type=ELECTRICITY")
        assert elec.status_code == 200
        assert len(elec.json()["plans"]) == 1
        assert elec.json()["plans"][0]["utility_type"] == "ELECTRICITY"

        gas = client.get("/api/plans?utility_type=NATURAL_GAS")
        assert gas.status_code == 200
        assert len(gas.json()["plans"]) == 1
        assert gas.json()["plans"][0]["utility_type"] == "NATURAL_GAS"

    def test_get_inactive_plan_rejected(self, client):
        resp = client.get("/api/plans/2")
        assert resp.status_code == 400


class TestMyPlansAPI:
    def test_new_user_has_no_plans(self, client):
        token = _register_and_login(client, "user1@example.com", "9876543210")
        resp = client.get("/api/my-plans", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200
        assert resp.json() == {"success": True, "has_plans": False, "plans": []}

    def test_subscribe_electricity_only(self, client):
        token = _register_and_login(client, "elec@example.com", "9876543211")
        sub = client.post(
            "/api/my-plans",
            json={"plan_ids": [1]},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert sub.status_code == 201
        assert len(sub.json()["plans"]) == 1

        my_plans = client.get("/api/my-plans", headers={"Authorization": f"Bearer {token}"})
        assert my_plans.status_code == 200
        body = my_plans.json()
        assert body["has_plans"] is True
        assert len(body["plans"]) == 1
        assert body["plans"][0]["utility_type"] == "ELECTRICITY"

    def test_subscribe_natural_gas_only(self, client):
        token = _register_and_login(client, "gas@example.com", "9876543212")
        sub = client.post(
            "/api/my-plans",
            json={"plan_ids": [3]},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert sub.status_code == 201
        my_plans = client.get("/api/my-plans", headers={"Authorization": f"Bearer {token}"})
        body = my_plans.json()
        assert body["has_plans"] is True
        assert len(body["plans"]) == 1
        assert body["plans"][0]["utility_type"] == "NATURAL_GAS"

    def test_subscribe_both_plans(self, client):
        token = _register_and_login(client, "both@example.com", "9876543213")
        sub = client.post(
            "/api/my-plans",
            json={"plan_ids": [1, 3]},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert sub.status_code == 201
        my_plans = client.get("/api/my-plans", headers={"Authorization": f"Bearer {token}"})
        body = my_plans.json()
        assert body["has_plans"] is True
        assert len(body["plans"]) == 2
        types = {p["utility_type"] for p in body["plans"]}
        assert types == {"ELECTRICITY", "NATURAL_GAS"}

    def test_duplicate_active_electricity_rejected(self, client):
        token = _register_and_login(client, "dup@example.com", "9876543214")
        assert (
            client.post(
                "/api/my-plans",
                json={"plan_ids": [1]},
                headers={"Authorization": f"Bearer {token}"},
            ).status_code
            == 201
        )
        dup = client.post(
            "/api/my-plans",
            json={"plan_ids": [1]},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert dup.status_code == 409

    def test_invalid_and_inactive_plan_rollback(self, client, db_session):
        token = _register_and_login(client, "rollback@example.com", "9876543215")
        resp = client.post(
            "/api/my-plans",
            json={"plan_ids": [1, 2]},  # plan 2 is inactive
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 400
        assert db_session.query(UserPlanSubscription).count() == 0

        resp_missing = client.post(
            "/api/my-plans",
            json={"plan_ids": [1, 999]},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp_missing.status_code == 404
        assert db_session.query(UserPlanSubscription).count() == 0

    def test_user_isolation_and_auth_required(self, client):
        assert client.get("/api/my-plans").status_code == 401
        assert client.post("/api/my-plans", json={"plan_ids": [1]}).status_code == 401

        token_a = _register_and_login(client, "a@example.com", "9876543216")
        token_b = _register_and_login(client, "b@example.com", "9876543217")
        client.post(
            "/api/my-plans",
            json={"plan_ids": [1]},
            headers={"Authorization": f"Bearer {token_a}"},
        )
        b_plans = client.get("/api/my-plans", headers={"Authorization": f"Bearer {token_b}"})
        assert b_plans.status_code == 200
        assert b_plans.json()["has_plans"] is False
