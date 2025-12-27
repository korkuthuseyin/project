from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, DECIMAL, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class User(Base):
    __tablename__ = "User"
    
    user_id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    phone = Column(String(20))
    role = Column(String(20), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    organizer = relationship("Organizer", back_populates="user", uselist=False, cascade="all, delete-orphan")
    bookings = relationship("Booking", back_populates="user", cascade="all, delete-orphan")
    reviews = relationship("Review", back_populates="user", cascade="all, delete-orphan")
    
    __table_args__ = (
        CheckConstraint("role IN ('customer', 'organizer', 'admin')", name='check_user_role'),
    )


class Organizer(Base):
    __tablename__ = "organizer"
    
    organizer_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('User.user_id', ondelete='CASCADE'), unique=True, nullable=False)
    organization_name = Column(String(255), nullable=False)
    description = Column(Text)
    website = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="organizer")
    events = relationship("Event", back_populates="organizer", cascade="all, delete-orphan")


class Venue(Base):
    __tablename__ = "venue"
    
    venue_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    address = Column(Text, nullable=False)
    city = Column(String(100), nullable=False)
    country = Column(String(100), nullable=False)
    capacity = Column(Integer, nullable=False)
    description = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    seats = relationship("Seat", back_populates="venue", cascade="all, delete-orphan")
    events = relationship("Event", back_populates="venue")
    
    __table_args__ = (
        CheckConstraint('capacity > 0', name='check_venue_capacity'),
    )


class Seat(Base):
    __tablename__ = "seat"
    
    seat_id = Column(Integer, primary_key=True, index=True)
    venue_id = Column(Integer, ForeignKey('venue.venue_id', ondelete='CASCADE'), nullable=False, index=True)
    row_number = Column(String(10), nullable=False)
    seat_number = Column(String(10), nullable=False)
    seat_type = Column(String(50), default='standard')
    
    # Relationships
    venue = relationship("Venue", back_populates="seats")
    tickets = relationship("Ticket", back_populates="seat")
    
    __table_args__ = (
        CheckConstraint("seat_type IN ('standard', 'vip', 'premium', 'balcony')", name='check_seat_type'),
    )


class Event(Base):
    __tablename__ = "event"
    
    event_id = Column(Integer, primary_key=True, index=True)
    organizer_id = Column(Integer, ForeignKey('organizer.organizer_id', ondelete='CASCADE'), nullable=False, index=True)
    venue_id = Column(Integer, ForeignKey('venue.venue_id', ondelete='RESTRICT'), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    event_type = Column(String(50), nullable=False, index=True)
    event_date = Column(DateTime(timezone=True), nullable=False, index=True)
    duration_minutes = Column(Integer)
    base_price = Column(DECIMAL(10, 2), nullable=False)
    status = Column(String(20), default='upcoming')
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    organizer = relationship("Organizer", back_populates="events")
    venue = relationship("Venue", back_populates="events")
    bookings = relationship("Booking", back_populates="event")
    tickets = relationship("Ticket", back_populates="event")
    reviews = relationship("Review", back_populates="event", cascade="all, delete-orphan")
    
    __table_args__ = (
        CheckConstraint("event_type IN ('concert', 'sports', 'theater', 'conference', 'other')", name='check_event_type'),
        CheckConstraint("status IN ('upcoming', 'ongoing', 'completed', 'cancelled')", name='check_event_status'),
        CheckConstraint('base_price >= 0', name='check_base_price'),
    )


class Booking(Base):
    __tablename__ = "booking"
    
    booking_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('User.user_id', ondelete='CASCADE'), nullable=False, index=True)
    event_id = Column(Integer, ForeignKey('event.event_id', ondelete='RESTRICT'), nullable=False, index=True)
    booking_date = Column(DateTime(timezone=True), server_default=func.now())
    total_amount = Column(DECIMAL(10, 2), nullable=False)
    status = Column(String(20), default='pending')
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="bookings")
    event = relationship("Event", back_populates="bookings")
    tickets = relationship("Ticket", back_populates="booking", cascade="all, delete-orphan")
    payment = relationship("Payment", back_populates="booking", uselist=False, cascade="all, delete-orphan")
    
    __table_args__ = (
        CheckConstraint("status IN ('pending', 'confirmed', 'cancelled', 'refunded')", name='check_booking_status'),
        CheckConstraint('total_amount >= 0', name='check_total_amount'),
    )


class Payment(Base):
    __tablename__ = "payment"
    
    payment_id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey('booking.booking_id', ondelete='CASCADE'), unique=True, nullable=False)
    payment_method = Column(String(50), nullable=False)
    payment_status = Column(String(20), default='pending')
    transaction_id = Column(String(255))
    payment_date = Column(DateTime(timezone=True), server_default=func.now())
    amount = Column(DECIMAL(10, 2), nullable=False)
    
    # Relationships
    booking = relationship("Booking", back_populates="payment")
    
    __table_args__ = (
        CheckConstraint("payment_method IN ('credit_card', 'debit_card', 'paypal', 'bank_transfer')", name='check_payment_method'),
        CheckConstraint("payment_status IN ('pending', 'completed', 'failed', 'refunded')", name='check_payment_status'),
        CheckConstraint('amount >= 0', name='check_payment_amount'),
    )


class Ticket(Base):
    __tablename__ = "ticket"
    
    ticket_id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey('booking.booking_id', ondelete='CASCADE'), nullable=False)
    event_id = Column(Integer, ForeignKey('event.event_id', ondelete='RESTRICT'), nullable=False, index=True)
    seat_id = Column(Integer, ForeignKey('seat.seat_id', ondelete='RESTRICT'), nullable=False, index=True)
    price = Column(DECIMAL(10, 2), nullable=False)
    ticket_code = Column(String(50), unique=True, nullable=False)
    status = Column(String(20), default='valid')
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    booking = relationship("Booking", back_populates="tickets")
    event = relationship("Event", back_populates="tickets")
    seat = relationship("Seat", back_populates="tickets")
    
    __table_args__ = (
        CheckConstraint("status IN ('valid', 'used', 'cancelled')", name='check_ticket_status'),
        CheckConstraint('price >= 0', name='check_ticket_price'),
    )


class Review(Base):
    __tablename__ = "review"
    
    review_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('User.user_id', ondelete='CASCADE'), nullable=False, index=True)
    event_id = Column(Integer, ForeignKey('event.event_id', ondelete='CASCADE'), nullable=False, index=True)
    rating = Column(Integer, nullable=False)
    comment = Column(Text)
    review_date = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="reviews")
    event = relationship("Event", back_populates="reviews")
    
    __table_args__ = (
        CheckConstraint('rating >= 1 AND rating <= 5', name='check_rating_range'),
    )
