from pydantic import BaseModel


class Property(BaseModel):
    id: int
    title: str
    location: str
    property_type: str
    bedrooms: int
    bathrooms: int
    price: int
    description: str


class SearchRequest(BaseModel):
    message: str


class InquiryRequest(BaseModel):
    property_id: int
    buyer_name: str
    buyer_email: str
    buyer_phone: str = ""
    message: str = ""
