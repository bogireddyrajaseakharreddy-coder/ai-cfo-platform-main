from fastapi import APIRouter

from app.auth.access import Access
from app.dashboard.service import DashboardSummary, summary

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def dashboard_summary(organization_id: int, access: Access):
    access.organization(organization_id)
    return summary(access.db, organization_id)
