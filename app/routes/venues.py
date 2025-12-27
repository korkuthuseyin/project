from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Venue, Seat, User
from app.schemas import VenueCreate, VenueResponse, VenueUpdate, SeatCreate, SeatResponse
from app.auth import get_current_user, get_current_admin

router = APIRouter()


@router.post("/", response_model=VenueResponse, status_code=status.HTTP_201_CREATED)
def create_venue(
    venue: VenueCreate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Create a new venue (Admin only)
    
    - **name**: Venue name
    - **address**: Full address
    - **city**: City
    - **country**: Country
    - **capacity**: Total capacity
    - **description**: Venue description
    """
    db_venue = Venue(
        name=venue.name,
        address=venue.address,
        city=venue.city,
        country=venue.country,
        capacity=venue.capacity,
        description=venue.description
    )
    
    db.add(db_venue)
    db.commit()
    db.refresh(db_venue)
    
    return db_venue


@router.get("/", response_model=List[VenueResponse])
def list_venues(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all venues"""
    venues = db.query(Venue).offset(skip).limit(limit).all()
    return venues


@router.get("/{venue_id}", response_model=VenueResponse)
def get_venue(venue_id: int, db: Session = Depends(get_db)):
    """Get a specific venue by ID"""
    venue = db.query(Venue).filter(Venue.venue_id == venue_id).first()
    if not venue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Venue not found"
        )
    return venue


@router.put("/{venue_id}", response_model=VenueResponse)
def update_venue(
    venue_id: int,
    venue_update: VenueUpdate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update a venue (Admin only)"""
    venue = db.query(Venue).filter(Venue.venue_id == venue_id).first()
    if not venue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Venue not found"
        )
    
    update_data = venue_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(venue, field, value)
    
    db.commit()
    db.refresh(venue)
    
    return venue


@router.delete("/{venue_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_venue(
    venue_id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete a venue (Admin only)"""
    venue = db.query(Venue).filter(Venue.venue_id == venue_id).first()
    if not venue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Venue not found"
        )
    
    db.delete(venue)
    db.commit()
    
    return None


@router.post("/{venue_id}/seats", response_model=SeatResponse, status_code=status.HTTP_201_CREATED)
def create_seat(
    venue_id: int,
    seat: SeatCreate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Create a seat for a venue (Admin only)
    
    - **row_number**: Row identifier (e.g., 'A', '1', 'VIP')
    - **seat_number**: Seat number within the row
    - **seat_type**: Type of seat (standard, vip, premium, balcony)
    """
    # Verify venue exists
    venue = db.query(Venue).filter(Venue.venue_id == venue_id).first()
    if not venue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Venue not found"
        )
    
    # Check if seat already exists
    existing_seat = db.query(Seat).filter(
        Seat.venue_id == venue_id,
        Seat.row_number == seat.row_number,
        Seat.seat_number == seat.seat_number
    ).first()
    
    if existing_seat:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Seat {seat.row_number}-{seat.seat_number} already exists in this venue"
        )
    
    db_seat = Seat(
        venue_id=venue_id,
        row_number=seat.row_number,
        seat_number=seat.seat_number,
        seat_type=seat.seat_type
    )
    
    db.add(db_seat)
    db.commit()
    db.refresh(db_seat)
    
    return db_seat


@router.get("/{venue_id}/seats", response_model=List[SeatResponse])
def list_venue_seats(
    venue_id: int,
    db: Session = Depends(get_db)
):
    """Get all seats for a specific venue"""
    venue = db.query(Venue).filter(Venue.venue_id == venue_id).first()
    if not venue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Venue not found"
        )
    
    seats = db.query(Seat).filter(Seat.venue_id == venue_id).order_by(
        Seat.row_number, Seat.seat_number
    ).all()
    
    return seats


@router.post("/{venue_id}/seats/bulk", response_model=List[SeatResponse], status_code=status.HTTP_201_CREATED)
def create_seats_bulk(
    venue_id: int,
    seats: List[SeatCreate],
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Create multiple seats for a venue at once (Admin only)
    
    Useful for initializing venue seating layout
    """
    # Verify venue exists
    venue = db.query(Venue).filter(Venue.venue_id == venue_id).first()
    if not venue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Venue not found"
        )
    
    created_seats = []
    for seat in seats:
        # Check if seat already exists
        existing_seat = db.query(Seat).filter(
            Seat.venue_id == venue_id,
            Seat.row_number == seat.row_number,
            Seat.seat_number == seat.seat_number
        ).first()
        
        if not existing_seat:
            db_seat = Seat(
                venue_id=venue_id,
                row_number=seat.row_number,
                seat_number=seat.seat_number,
                seat_type=seat.seat_type
            )
            db.add(db_seat)
            created_seats.append(db_seat)
    
    db.commit()
    for seat in created_seats:
        db.refresh(seat)
    
    return created_seats
