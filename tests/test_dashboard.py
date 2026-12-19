from fastapi.testclient import TestClient

from app import create_app
from banking_connector import AppCredentials


def test_dashboard_requires_authentication_and_renders_html():
    client = TestClient(create_app(credentials=AppCredentials("customer", "strong-password")))

    assert client.get("/dashboard").status_code == 401
    response = client.get("/dashboard", auth=("customer", "strong-password"))
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Connect a bank" in response.text
    assert "Plaid.create" in response.text
    assert response.headers["cache-control"] == "no-store"


def test_dashboard_data_only_returns_masked_account_number():
    client = TestClient(create_app(credentials=AppCredentials("customer", "strong-password")))
    created = client.post("/accounts", auth=("customer", "strong-password"), json={
        "account_number": "123456789012", "account_type": "checking", "balance": "125.50"
    })
    assert created.status_code == 201

    response = client.get("/dashboard/data", auth=("customer", "strong-password"))
    assert response.status_code == 200
    payload = response.json()
    assert payload["accounts"][0]["account_last4"] == "9012"
    assert payload["accounts"][0]["balance"] == "125.50"
    assert "123456789012" not in response.text


def test_dashboard_data_validates_date_range():
    client = TestClient(create_app(credentials=AppCredentials("customer", "strong-password")))
    response = client.get("/dashboard/data?start_date=2026-09-10&end_date=2026-09-01", auth=("customer", "strong-password"))
    assert response.status_code == 422
