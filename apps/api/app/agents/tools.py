"""The only things the assistant can do. Every tool reads, none can change data.

The organisation always comes from the signed-in request, never from the model.
"""
from app.accounts.service import list_with_balances
from app.dashboard.service import summary
from app.invoices.service import list_invoices


def business_summary(db, organization_id: int) -> dict:
    return summary(db, organization_id).model_dump(mode="json")


def unpaid_invoices(db, organization_id: int) -> list[dict]:
    fields = {"invoice_number", "customer_id", "due_date", "status", "total", "outstanding"}
    return [i.model_dump(mode="json", include=fields) for i in list_invoices(db, organization_id) if i.outstanding > 0]


def account_balances(db, organization_id: int) -> list[dict]:
    return [
        a.model_dump(mode="json", include={"code", "name", "type", "balance"})
        for a in list_with_balances(db, organization_id)
    ]


TOOLS = {f.__name__: f for f in (business_summary, unpaid_invoices, account_balances)}
