from fastapi import APIRouter
from sqlalchemy import select

from app.auth.access import Access
from app.vendors.model import Vendor
from app.vendors.schema import VendorCreate, VendorResponse

router = APIRouter(prefix="/vendors", tags=["Vendors"])


@router.post("", response_model=VendorResponse, status_code=201)
def create_vendor(request: VendorCreate, access: Access):
    access.organization(request.organization_id, write=True)
    vendor = Vendor(**request.model_dump())
    access.db.add(vendor)
    access.db.commit()
    return vendor


@router.get("", response_model=list[VendorResponse])
def list_vendors(organization_id: int, access: Access):
    access.organization(organization_id)
    return access.db.scalars(
        select(Vendor).where(Vendor.organization_id == organization_id).order_by(Vendor.name, Vendor.id)
    ).all()


@router.get("/{vendor_id}", response_model=VendorResponse)
def get_vendor(vendor_id: int, access: Access):
    return access.record(Vendor, vendor_id, "Vendor")
