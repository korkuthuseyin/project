from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import List
from app.database import get_db
from app.models import Event, Ticket, Review, Seat, Booking, Organizer, User
from app.schemas import EventSalesReport, PopularEvent, SeatAvailability
from app.auth import get_current_user, get_current_organizer

router = APIRouter()


@router.get("/popular-events", response_model=List[PopularEvent])
def get_popular_events(
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """
    Get most popular events based on ticket sales and ratings
    
    - **limit**: Number of events to return (default: 10)
    """
    # Query events with ticket counts and average ratings
    results = db.query(
        Event,
        func.count(Ticket.ticket_id).label('tickets_sold'),
        func.avg(Review.rating).label('avg_rating')
    ).outerjoin(
        Ticket, and_(Ticket.event_id == Event.event_id, Ticket.status == 'valid')
    ).outerjoin(
        Review, Review.event_id == Event.event_id
    ).filter(
        Event.status.in_(['upcoming', 'ongoing'])
    ).group_by(
        Event.event_id
    ).order_by(
        func.count(Ticket.ticket_id).desc()
    ).limit(limit).all()
    
    popular_events = []
    for event, tickets_sold, avg_rating in results:
        popular_events.append(PopularEvent(
            event_id=event.event_id,
            title=event.title,
            event_type=event.event_type,
            event_date=event.event_date,
            tickets_sold=tickets_sold or 0,
            average_rating=float(avg_rating) if avg_rating else None
        ))
    
    return popular_events


@router.get("/event/{event_id}/sales", response_model=EventSalesReport)
def get_event_sales_report(
    event_id: int,
    current_user: User = Depends(get_current_organizer),
    db: Session = Depends(get_db)
):
    """
    Get sales report for a specific event (Organizer/Admin only)
    
    Shows total tickets sold, revenue, and available seats
    """
    # Verify event exists
    event = db.query(Event).filter(Event.event_id == event_id).first()
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    
    # Check if user owns this event (unless admin)
    if current_user.role != 'admin':
        organizer = db.query(Organizer).filter(Organizer.user_id == current_user.user_id).first()
        if not organizer or event.organizer_id != organizer.organizer_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to view sales for this event"
            )
    
    # Get tickets sold count and total revenue
    tickets_query = db.query(
        func.count(Ticket.ticket_id).label('total_tickets'),
        func.sum(Ticket.price).label('total_revenue')
    ).filter(
        Ticket.event_id == event_id,
        Ticket.status == 'valid'
    ).first()
    
    total_tickets_sold = tickets_query.total_tickets or 0
    total_revenue = tickets_query.total_revenue or 0
    
    # Get total seats in venue
    total_seats = db.query(func.count(Seat.seat_id)).filter(
        Seat.venue_id == event.venue_id
    ).scalar()
    
    available_seats = total_seats - total_tickets_sold
    
    return EventSalesReport(
        event_id=event.event_id,
        event_title=event.title,
        total_tickets_sold=total_tickets_sold,
        total_revenue=total_revenue,
        available_seats=available_seats
    )


@router.get("/event/{event_id}/seat-availability", response_model=List[SeatAvailability])
def get_event_seat_availability(
    event_id: int,
    db: Session = Depends(get_db)
):
    """
    Get seat availability for a specific event
    
    Shows which seats are available and which are booked
    """
    # Verify event exists
    event = db.query(Event).filter(Event.event_id == event_id).first()
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    
    # Get all seats for the venue
    seats = db.query(Seat).filter(Seat.venue_id == event.venue_id).all()
    
    # Get booked seats for this event
    booked_tickets = db.query(Ticket).filter(
        Ticket.event_id == event_id,
        Ticket.status == 'valid'
    ).all()
    
    booked_seat_ids = {ticket.seat_id for ticket in booked_tickets}
    
    # Create seat availability list
    seat_availability = []
    for seat in seats:
        is_available = seat.seat_id not in booked_seat_ids
        seat_availability.append(SeatAvailability(
            seat_id=seat.seat_id,
            row_number=seat.row_number,
            seat_number=seat.seat_number,
            seat_type=seat.seat_type,
            is_available=is_available,
            price=event.base_price if is_available else None
        ))
    
    return seat_availability


@router.get("/organizer/my-sales", response_model=List[EventSalesReport])
def get_organizer_sales_reports(
    current_user: User = Depends(get_current_organizer),
    db: Session = Depends(get_db)
):
    """
    Get sales reports for all events by current organizer
    """
    # Get organizer profile
    organizer = db.query(Organizer).filter(Organizer.user_id == current_user.user_id).first()
    if not organizer:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User does not have an organizer profile"
        )
    
    # Get all events by this organizer
    events = db.query(Event).filter(Event.organizer_id == organizer.organizer_id).all()
    
    reports = []
    for event in events:
        # Get tickets sold count and total revenue
        tickets_query = db.query(
            func.count(Ticket.ticket_id).label('total_tickets'),
            func.sum(Ticket.price).label('total_revenue')
        ).filter(
            Ticket.event_id == event.event_id,
            Ticket.status == 'valid'
        ).first()
        
        total_tickets_sold = tickets_query.total_tickets or 0
        total_revenue = tickets_query.total_revenue or 0
        
        # Get total seats in venue
        total_seats = db.query(func.count(Seat.seat_id)).filter(
            Seat.venue_id == event.venue_id
        ).scalar()
        
        available_seats = total_seats - total_tickets_sold
        
        reports.append(EventSalesReport(
            event_id=event.event_id,
            event_title=event.title,
            total_tickets_sold=total_tickets_sold,
            total_revenue=total_revenue,
            available_seats=available_seats
        ))
    
    return reports


@router.get("/user/booking-history")
def get_user_booking_statistics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get booking statistics for the current user
    """
    # Get total bookings
    total_bookings = db.query(func.count(Booking.booking_id)).filter(
        Booking.user_id == current_user.user_id
    ).scalar()
    
    # Get confirmed bookings
    confirmed_bookings = db.query(func.count(Booking.booking_id)).filter(
        Booking.user_id == current_user.user_id,
        Booking.status == 'confirmed'
    ).scalar()
    
    # Get total spent
    total_spent = db.query(func.sum(Booking.total_amount)).filter(
        Booking.user_id == current_user.user_id,
        Booking.status == 'confirmed'
    ).scalar() or 0
    
    # Get total tickets
    total_tickets = db.query(func.count(Ticket.ticket_id)).join(Booking).filter(
        Booking.user_id == current_user.user_id,
        Ticket.status == 'valid'
    ).scalar()
    
    return {
        "user_id": current_user.user_id,
        "total_bookings": total_bookings,
        "confirmed_bookings": confirmed_bookings,
        "total_spent": float(total_spent),
        "total_tickets": total_tickets
    }
