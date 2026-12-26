"""These tests use a stand-in for the language model. Gemini itself is not called."""

from app.agents import api, providers


class FakeModel:
    def __init__(self, *replies):
        self.replies = list(replies)
        self.seen = []

    def ask(self, instructions, message):
        self.seen.append(message)
        return self.replies.pop(0)


def ask(business, expect=200):
    return business.post("/assistant", expect=expect, organization_id=business.id, question="How much are we owed?")


def test_answers_from_the_users_own_records(business, other, monkeypatch):
    business.sent_invoice(invoice_number="MINE-1")
    other.sent_invoice(invoice_number="THEIRS-1")
    model = FakeModel("ACCOUNTANT", "unpaid_invoices", "You are owed 216.00.")
    monkeypatch.setattr(api, "get_model", lambda: model)
    assert ask(business) == {"answer": "You are owed 216.00.", "role": "ACCOUNTANT", "source": "unpaid_invoices"}
    assert "MINE-1" in model.seen[-1] and "THEIRS-1" not in model.seen[-1]


def test_unknown_tool_falls_back_to_the_summary(business, monkeypatch):
    monkeypatch.setattr(api, "get_model", lambda: FakeModel("hmm", "drop table users", "Nothing yet."))
    assert ask(business)["source"] == "business_summary"


def test_model_failure_is_a_clear_error(business, monkeypatch):
    monkeypatch.setattr(api, "get_model", lambda: FakeModel())
    assert "could not answer" in ask(business, expect=502)["detail"]


def test_without_a_key(business, monkeypatch):
    def missing():
        raise providers.NotConfigured

    monkeypatch.setattr(api, "get_model", missing)
    assert "not set up" in ask(business, expect=503)["detail"]
