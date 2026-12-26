import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.db.engine import engine
from app.main import app

PUBLIC = {("POST", "/users"), ("POST", "/auth/login"), ("GET", "/health")}
ENDPOINTS = sorted(
    (method.upper(), path) for path, methods in app.openapi()["paths"].items() for method in methods
)


@pytest.mark.parametrize("method,path", [e for e in ENDPOINTS if e not in PUBLIC])
def test_every_data_endpoint_needs_login(method, path):
    url = path.replace("{", "").replace("}", "")
    for part in path.split("/"):
        if part.startswith("{"):
            url = path.replace(part, "1")
    assert TestClient(app).request(method, url).status_code == 401


def test_health():
    assert TestClient(app).get("/health").json() == {"status": "ok"}


def test_password_is_never_returned(business):
    assert set(business.get("/users/me")) == {"id", "email", "full_name"}


def test_sign_up_rules(business):
    business.post("/users", expect=409, email=business.email.upper(), password="another-password")
    business.post("/users", expect=422, email="new@example.com", password="short")


def test_wrong_password(business):
    assert business.http.post("/auth/login", data={"username": business.email, "password": "no"}).status_code == 401


def test_two_businesses_can_share_a_name(business, other):
    assert business.id != other.id
    assert [o["id"] for o in business.get("/organizations")] == [business.id]


def test_other_organisation_is_invisible(business, other):
    invoice = other.sent_invoice()
    payment = other.pay(invoice, "50")
    customer = other.get("/customers", organization_id=other.id)[0]["id"]
    vendor = other.post("/vendors", organization_id=other.id, name="Paper Co")["id"]
    entry = other.get("/journal-entries", organization_id=other.id)[0]["id"]

    lists = ["/customers", "/vendors", "/invoices", "/payments", "/accounts", "/journal-entries", "/dashboard/summary"]
    for path in lists:
        business.get(path, expect=404, organization_id=other.id)
    for path in (
        f"/organizations/{other.id}",
        f"/customers/{customer}",
        f"/vendors/{vendor}",
        f"/invoices/{invoice['id']}",
        f"/payments/{payment['id']}",
        f"/journal-entries/{entry}",
    ):
        business.get(path, expect=404)
    for path in (
        f"/invoices/{invoice['id']}/send",
        f"/invoices/{invoice['id']}/cancel",
        f"/payments/{payment['id']}/cancel",
        f"/journal-entries/{entry}/reverse",
    ):
        business.post(path, expect=404)
    business.post("/customers", expect=404, organization_id=other.id, name="X")
    business.post("/vendors", expect=404, organization_id=other.id, name="X")
    business.post("/assistant", expect=404, organization_id=other.id, question="How much cash?")
    business.pay(invoice, "1", expect=404)


def test_cannot_use_another_organisations_records(business, other):
    business.invoice(customer_id=other.customer(), expect=404)
    mine = business.get("/accounts", organization_id=business.id)[0]["id"]
    theirs = other.get("/accounts", organization_id=other.id)[0]["id"]
    business.post(
        "/journal-entries",
        expect=404,
        organization_id=business.id,
        entry_date="2026-01-01",
        description="x",
        lines=[{"account_id": mine, "debit": "5"}, {"account_id": theirs, "credit": "5"}],
    )


def test_viewer_can_read_but_not_change(business):
    with engine.begin() as connection:
        connection.execute(text("update organization_members set role = 'VIEWER'"))
    business.get("/customers", organization_id=business.id)
    business.post("/customers", expect=403, organization_id=business.id, name="X")
