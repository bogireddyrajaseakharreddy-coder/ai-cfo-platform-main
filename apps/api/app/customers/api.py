from fastapi import APIRouter
from sqlalchemy import select

from app.auth.access import Access
from app.customers.model import Customer
from app.customers.schema import CustomerCreate, CustomerResponse

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.post("", response_model=CustomerResponse, status_code=201)
def create_customer(request: CustomerCreate, access: Access):
    access.organization(request.organization_id, write=True)
    customer = Customer(**request.model_dump())
    access.db.add(customer)
    access.db.commit()
    return customer


@router.get("", response_model=list[CustomerResponse])
def list_customers(organization_id: int, access: Access):
    access.organization(organization_id)
    return access.db.scalars(
        select(Customer).where(Customer.organization_id == organization_id).order_by(Customer.name, Customer.id)
    ).all()


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(customer_id: int, access: Access):
    return access.record(Customer, customer_id, "Customer")
