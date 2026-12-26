from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.accounts.api import router as accounts
from app.agents.api import router as assistant
from app.auth.access import Db
from app.auth.api import router as auth
from app.core.config import settings
from app.customers.api import router as customers
from app.dashboard.api import router as dashboard
from app.invoices.api import router as invoices
from app.journal_entries.api import router as journal_entries
from app.organizations.api import router as organizations
from app.payments.api import router as payments
from app.users.api import router as users
from app.vendors.api import router as vendors

app = FastAPI(title=settings.app_name, version=settings.app_version)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.web_origin],
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)

for router in (
    auth, users, organizations, dashboard, customers, vendors, invoices, payments, accounts, journal_entries, assistant
):
    app.include_router(router)


@app.get("/health", tags=["Health"])
def health(db: Db):
    db.execute(text("select 1"))
    return {"status": "ok"}
