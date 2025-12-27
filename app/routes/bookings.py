from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List
import uuid
from decimal import Decimal
from app.database import get_db
from app.models import Booking, Ticket, Event, Seat, User
from app.schemas import BookingCreate, BookingResponse, TicketResponse
from app.auth import get_current_user

router = APIRouter()


@router.post("/", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
def create_booking(
    booking: BookingCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new booking with tickets
    
    - **event_id**: ID of the event to book
    - **seat_ids**: List of seat IDs to book
    
    This endpoint includes double-booking prevention logic.
    Seats are checked for availability before booking.
    """
    # Verify event exists
    event = db.query(Event).filter(Event.event_id == booking.event_id).first()
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    
    # Check if event is bookable
    if event.status not in ['upcoming', 'ongoing']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot book tickets for {event.status} event"
        )
    
    # Verify all seats exist and belong to the event's venue
    seats = db.query(Seat).filter(
        Seat.seat_id.in_(booking.seat_ids),
        Seat.venue_id == event.venue_id
    ).all()
    
    if len(seats) != len(booking.seat_ids):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="One or more seats not found or don't belong to the event venue"
        )
    
    # Check for double booking - see if any of these seats are already booked for this event
    existing_tickets = db.query(Ticket).filter(
        and_(
            Ticket.event_id == booking.event_id,
            Ticket.seat_id.in_(booking.seat_ids),
            Ticket.status == 'valid'
        )
    ).all()
    
    if existing_tickets:
        booked_seat_ids = [ticket.seat_id for ticket in existing_tickets]
        booked_seats = [seat for seat in seats if seat.seat_id in booked_seat_ids]
        seat_info = ", ".join([f"{seat.row_number}-{seat.seat_number}" for seat in booked_seats])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"The following seats are already booked: {seat_info}"
        )
    
    # Calculate total amount (could vary by seat type in future)
    total_amount = Decimal(str(event.base_price)) * len(booking.seat_ids)
    
    # Create booking
    db_booking = Booking(
        user_id=current_user.user_id,
        event_id=booking.event_id,
        total_amount=total_amount,
        status='pending'
    )
    
    db.add(db_booking)
    db.flush()  # Get booking_id without committing
    
    # Create tickets for each seat
    for seat in seats:
        ticket_code = f"TKT-{uuid.uuid4().hex[:8].upper()}"
        db_ticket = Ticket(
            booking_id=db_booking.booking_id,
            event_id=booking.event_id,
            seat_id=seat.seat_id,
            price=event.base_price,
            ticket_code=ticket_code,
            status='valid'
        )
        db.add(db_ticket)
    
    db.commit()
    db.refresh(db_booking)
    
    return db_booking


@router.get("/", response_model=List[BookingResponse])
def list_my_bookings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all bookings for the current user"""
    bookings = db.query(Booking).filter(
        Booking.user_id == current_user.user_id
    ).order_by(Booking.booking_date.desc()).all()
    
    return bookings


@router.get("/{booking_id}", response_model=BookingResponse)
def get_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific booking by ID"""
    booking = db.query(Booking).filter(Booking.booking_id == booking_id).first()
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    # Check if user owns this booking (unless admin)
    if current_user.role != 'admin' and booking.user_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this booking"
        )
    
    return booking


@router.get("/{booking_id}/tickets", response_model=List[TicketResponse])
def get_booking_tickets(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all tickets for a specific booking"""
    booking = db.query(Booking).filter(Booking.booking_id == booking_id).first()
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    # Check if user owns this booking (unless admin)
    if current_user.role != 'admin' and booking.user_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this booking's tickets"
        )
    
    tickets = db.query(Ticket).filter(Ticket.booking_id == booking_id).all()
    return tickets


@router.post("/{booking_id}/cancel", response_model=BookingResponse)
def cancel_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Cancel a booking and its associated tickets"""
    booking = db.query(Booking).filter(Booking.booking_id == booking_id).first()
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    # Check if user owns this booking (unless admin)
    if current_user.role != 'admin' and booking.user_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to cancel this booking"
        )
    
    # Check if booking can be cancelled
    if booking.status in ['cancelled', 'refunded']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Booking is already {booking.status}"
        )
    
    # Update booking status
    booking.status = 'cancelled'
    
    # Cancel all tickets
    tickets = db.query(Ticket).filter(Ticket.booking_id == booking_id).all()
    for ticket in tickets:
        ticket.status = 'cancelled'
    
    db.commit()
    db.refresh(booking)
    
    return booking
