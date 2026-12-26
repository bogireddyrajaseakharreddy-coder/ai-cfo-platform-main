import itertools

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.core.config import settings
from app.db.engine import engine
from app.main import app
from app.models.base import Base

if not settings.database_name.endswith("_test"):
    pytest.exit("Tests empty the database, so its name must end in _test", returncode=1)

_ids = itertools.count(1)


@pytest.fixture(autouse=True)
def clean_database():
    yield
    names = ", ".join(table.name for table in Base.metadata.sorted_tables)
    with engine.begin() as connection:
        connection.execute(text(f"truncate {names} restart identity cascade"))


class Business:
    """A signed-in owner with one organisation."""

    def __init__(self):
        self.http = TestClient(app)
        self.email = f"owner{next(_ids)}@example.com"
        self.password = "a-long-password"
        assert self.http.post("/users", json={"email": self.email, "password": self.password}).status_code == 201
        token = self.http.post("/auth/login", data={"username": self.email, "password": self.password}).json()
        self.http.headers["Authorization"] = f"Bearer {token['access_token']}"
        self.id = self.post("/organizations", name="Demo Ltd")["id"]

    def post(self, path, expect=201, **body):
        response = self.http.post(path, json=body)
        assert response.status_code == expect, response.text
        return response.json()

    def get(self, path, expect=200, **params):
        response = self.http.get(path, params=params)
        assert response.status_code == expect, response.text
        return response.json()

    def balances(self):
        return {a["code"]: float(a["balance"]) for a in self.get("/accounts", organization_id=self.id)}

    def summary(self):
        return self.get("/dashboard/summary", organization_id=self.id)

    def customer(self):
        return self.post("/customers", organization_id=self.id, name="Acme")["id"]

    def invoice(self, due="2099-01-31", expect=201, **changes):
        item = {"product_name": "Work", "quantity": "2", "unit_price": "100", "discount": "20", "tax_rate": "20"}
        body = {
            "organization_id": self.id,
            "customer_id": changes.pop("customer_id", None) or self.customer(),
            "invoice_date": "2026-01-01",
            "due_date": due,
            "items": [item | changes.pop("item", {})],
        }
        return self.post("/invoices", expect=expect, **(body | changes))

    def sent_invoice(self, **changes):
        invoice = self.invoice(**changes)
        return self.post(f"/invoices/{invoice['id']}/send", expect=200)

    def pay(self, invoice, amount, method="bank_transfer", expect=201):
        return self.post(
            "/payments",
            expect=expect,
            invoice_id=invoice["id"],
            payment_date="2026-01-10",
            amount=amount,
            payment_method=method,
        )


@pytest.fixture
def business():
    return Business()


@pytest.fixture
def other():
    return Business()
