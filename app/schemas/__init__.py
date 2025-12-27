from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional
from datetime import datetime
from decimal import Decimal


# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)
    role: str = Field(..., pattern="^(customer|organizer|admin)$")


class UserCreate(UserBase):
    password: str = Field(..., min_length=6)


class UserUpdate(BaseModel):
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)


class UserResponse(UserBase):
    user_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str


# Organizer Schemas
class OrganizerCreate(BaseModel):
    organization_name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    website: Optional[str] = Field(None, max_length=255)


class OrganizerUpdate(BaseModel):
    organization_name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    website: Optional[str] = Field(None, max_length=255)


class OrganizerResponse(BaseModel):
    organizer_id: int
    user_id: int
    organization_name: str
    description: Optional[str]
    website: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


# Venue Schemas
class VenueBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    address: str
    city: str = Field(..., min_length=1, max_length=100)
    country: str = Field(..., min_length=1, max_length=100)
    capacity: int = Field(..., gt=0)
    description: Optional[str] = None


class VenueCreate(VenueBase):
    pass


class VenueUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    address: Optional[str] = None
    city: Optional[str] = Field(None, min_length=1, max_length=100)
    country: Optional[str] = Field(None, min_length=1, max_length=100)
    capacity: Optional[int] = Field(None, gt=0)
    description: Optional[str] = None


class VenueResponse(VenueBase):
    venue_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# Seat Schemas
class SeatBase(BaseModel):
    row_number: str = Field(..., max_length=10)
    seat_number: str = Field(..., max_length=10)
    seat_type: str = Field(default='standard', pattern="^(standard|vip|premium|balcony)$")


class SeatCreate(SeatBase):
    venue_id: int


class SeatResponse(SeatBase):
    seat_id: int
    venue_id: int
    
    class Config:
        from_attributes = True


# Event Schemas
class EventBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    event_type: str = Field(..., pattern="^(concert|sports|theater|conference|other)$")
    event_date: datetime
    duration_minutes: Optional[int] = Field(None, gt=0)
    base_price: Decimal = Field(..., ge=0)


class EventCreate(EventBase):
    venue_id: int


class EventUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    event_type: Optional[str] = Field(None, pattern="^(concert|sports|theater|conference|other)$")
    event_date: Optional[datetime] = None
    duration_minutes: Optional[int] = Field(None, gt=0)
    base_price: Optional[Decimal] = Field(None, ge=0)
    status: Optional[str] = Field(None, pattern="^(upcoming|ongoing|completed|cancelled)$")


class EventResponse(EventBase):
    event_id: int
    organizer_id: int
    venue_id: int
    status: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Booking Schemas
class BookingCreate(BaseModel):
    event_id: int
    seat_ids: list[int] = Field(..., min_length=1)


class BookingResponse(BaseModel):
    booking_id: int
    user_id: int
    event_id: int
    booking_date: datetime
    total_amount: Decimal
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True


# Payment Schemas
class PaymentCreate(BaseModel):
    booking_id: int
    payment_method: str = Field(..., pattern="^(credit_card|debit_card|paypal|bank_transfer)$")
    transaction_id: Optional[str] = Field(None, max_length=255)


class PaymentResponse(BaseModel):
    payment_id: int
    booking_id: int
    payment_method: str
    payment_status: str
    transaction_id: Optional[str]
    payment_date: datetime
    amount: Decimal
    
    class Config:
        from_attributes = True


# Ticket Schemas
class TicketResponse(BaseModel):
    ticket_id: int
    booking_id: int
    event_id: int
    seat_id: int
    price: Decimal
    ticket_code: str
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True


# Review Schemas
class ReviewCreate(BaseModel):
    event_id: int
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None


class ReviewUpdate(BaseModel):
    rating: Optional[int] = Field(None, ge=1, le=5)
    comment: Optional[str] = None


class ReviewResponse(BaseModel):
    review_id: int
    user_id: int
    event_id: int
    rating: int
    comment: Optional[str]
    review_date: datetime
    
    class Config:
        from_attributes = True


# Analytics Schemas
class EventSalesReport(BaseModel):
    event_id: int
    event_title: str
    total_tickets_sold: int
    total_revenue: Decimal
    available_seats: int


class PopularEvent(BaseModel):
    event_id: int
    title: str
    event_type: str
    event_date: datetime
    tickets_sold: int
    average_rating: Optional[float]


class SeatAvailability(BaseModel):
    seat_id: int
    row_number: str
    seat_number: str
    seat_type: str
    is_available: bool
    price: Optional[Decimal] = None
