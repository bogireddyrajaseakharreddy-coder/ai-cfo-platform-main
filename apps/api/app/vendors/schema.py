from pydantic import BaseModel, ConfigDict, EmailStr, Field


class VendorCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    organization_id: int
    name: str = Field(min_length=1, max_length=255)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=50)
    address: str | None = Field(default=None, max_length=500)
    gst_number: str | None = Field(default=None, max_length=100)


class VendorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    organization_id: int
    name: str
    email: str | None
    phone: str | None
    address: str | None
    gst_number: str | None
