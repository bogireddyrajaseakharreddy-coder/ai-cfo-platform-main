from datetime import date, timedelta

import pytest


def ledger_is_balanced(business):
    lines = [line for e in business.get("/journal-entries", organization_id=business.id) for line in e["lines"]]
    assert sum(float(x["debit"]) for x in lines) == pytest.approx(sum(float(x["credit"]) for x in lines))


def entry(business, first, second, expect=201):
    ids = {a["code"]: a["id"] for a in business.get("/accounts", organization_id=business.id)}
    return business.post(
        "/journal-entries",
        expect=expect,
        organization_id=business.id,
        entry_date="2026-01-01",
        description="Owner puts money in",
        lines=[{"account_id": ids["1010"], "debit": first}, {"account_id": ids["3000"], "credit": second}],
    )


def test_new_organisation_has_default_accounts(business):
    balances = business.balances()
    assert len(balances) == 10 and set(balances.values()) == {0}
    business.post("/accounts", organization_id=business.id, code="5300", name="Travel", type="Expense")
    business.post("/accounts", expect=409, organization_id=business.id, code="5300", name="Again", type="Expense")


def test_customer_and_vendor(business):
    business.customer()
    business.post("/vendors", organization_id=business.id, name="Paper Co", gst_number="GST1")
    assert business.summary()["customers"] == business.summary()["vendors"] == 1


def test_journal_entry(business):
    created = entry(business, "500", "500")
    assert business.balances()["1010"] == business.balances()["3000"] == 500
    business.post(f"/journal-entries/{created['id']}/reverse")
    assert business.balances()["1010"] == 0
    business.post(f"/journal-entries/{created['id']}/reverse", expect=409)


def test_unbalanced_entry_is_refused(business):
    entry(business, "500", "400", expect=422)
    entry(business, "0", "0", expect=422)
    assert business.get("/journal-entries", organization_id=business.id) == []


def test_invoice_totals_and_ledger(business):
    draft = business.invoice()
    # 2 x 100, less 20, plus 20% tax on 180
    assert (draft["subtotal"], draft["discount"], draft["tax"], draft["total"]) == (
        "200.00", "20.00", "36.00", "216.00",
    )
    assert draft["status"] == "draft" and draft["invoice_number"] == "INV-0001"
    assert float(business.summary()["sales"]) == 0  # a draft is not a sale

    business.post(f"/invoices/{draft['id']}/send", expect=200)
    balances = business.balances()
    assert (balances["1100"], balances["4000"], balances["2100"]) == (216, 180, 36)
    business.post(f"/invoices/{draft['id']}/send", expect=409)
    ledger_is_balanced(business)


def test_rounding_still_balances(business):
    invoice = business.sent_invoice(
        item={"quantity": "3.33", "unit_price": "9.99", "discount": "0.01", "tax_rate": "17.5"}
    )
    assert float(invoice["items"][0]["line_total"]) == float(invoice["total"]) == 39.08
    ledger_is_balanced(business)


def test_payments(business):
    invoice = business.sent_invoice()
    business.pay(invoice, "300", expect=422)
    first = business.pay(invoice, "100")
    assert business.get(f"/invoices/{invoice['id']}")["status"] == "partially_paid"
    business.pay(invoice, "116", method="cash")
    paid = business.get(f"/invoices/{invoice['id']}")
    assert (paid["status"], paid["paid"], paid["outstanding"]) == ("paid", "216.00", "0.00")
    balances = business.balances()
    assert (balances["1010"], balances["1000"], balances["1100"]) == (100, 116, 0)
    business.pay(invoice, "1", expect=409)
    business.post(f"/invoices/{invoice['id']}/cancel", expect=409)

    business.post(f"/payments/{first['id']}/cancel", expect=200)
    business.post(f"/payments/{first['id']}/cancel", expect=409)
    after = business.get(f"/invoices/{invoice['id']}")
    assert (after["status"], after["outstanding"]) == ("partially_paid", "100.00")
    assert business.balances()["1010"] == 0
    ledger_is_balanced(business)


def test_cannot_pay_a_draft(business):
    business.pay(business.invoice(), "10", expect=409)


def test_cancelled_invoice_leaves_no_balance(business):
    invoice = business.sent_invoice()
    business.post(f"/invoices/{invoice['id']}/cancel", expect=200)
    assert set(business.balances().values()) == {0}
    assert float(business.summary()["outstanding"]) == float(business.summary()["sales"]) == 0


def test_system_entries_cannot_be_reversed_by_hand(business):
    business.sent_invoice()
    posted = business.get("/journal-entries", organization_id=business.id)[0]
    business.post(f"/journal-entries/{posted['id']}/reverse", expect=409)


def test_overdue_and_dashboard(business):
    yesterday = str(date.today() - timedelta(days=1))
    late = business.sent_invoice(due=yesterday)
    business.sent_invoice(invoice_number="B-1")
    business.pay(late, "16")
    assert business.get(f"/invoices/{late['id']}")["status"] == "overdue"
    result = {key: float(value) for key, value in business.summary().items()}
    assert result == {
        "customers": 2, "vendors": 0, "invoices": 2, "payments": 1, "sales": 360,
        "payments_received": 16, "outstanding": 416, "overdue": 200, "cash_and_bank": 16,
    }


def test_invoice_rules(business, other):
    business.invoice(invoice_number="A-1")
    business.invoice(invoice_number="A-1", expect=409)
    other.invoice(invoice_number="A-1")  # numbers only need to be unique in one organisation
    business.invoice(due="2025-01-01", expect=422)
    business.invoice(item={"discount": "999"}, expect=422)
    business.invoice(item={"unit_price": "0", "discount": "0"}, expect=422)
