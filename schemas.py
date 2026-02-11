from pydantic import BaseModel, Field
from typing import List, Optional


class HotelSummary(BaseModel):
    hotel_id: str = Field(description="Id of the hotel")
    name: str = Field(description="Name of the hotel")
    city: str = Field(description="City premises")
    distance_km: Optional[float] = Field(description="Distance calculated")


class HotelSearchResult(BaseModel):
    success: bool
    hotels: List[HotelSummary] = Field(description="List of all the hotels")
    error_code: int | None = None
    error_message: str | None = None


class HotelOfferSummary(BaseModel):
    offer_id: str = Field(description="Room offer id")
    hotel_id: str = Field(description="Hotel Id")
    hotel_name: str = Field(description="Name of the Hotel")
    address: str | None = Field(description="Address of the hotel")
    price_total: float = Field(description="Offer price")
    currency: str = Field(description="Local currency used in the hotel")
    checkin: str = Field(description="checkin date")


class OfferResult(BaseModel):
    success: bool
    offers: List[HotelOfferSummary] = Field(description="List of offers", default_factory=list)
    error_code: int | None = None
    error_message: str | None = None


class BookingResult(BaseModel):
    success: bool
    booking_id: str | None = Field(description="Hotel Booking Id", default_factory=None)
    status: str | None = Field(description="Booking status", default_factory=None)
    hotel_name: str | None = None
    address: str | None = None
    checkin: str | None = None
    price_total: float | None = None
    currency: str | None = None
    error_message: Optional[str] = None
    error_code: Optional[int] = None
