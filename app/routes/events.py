from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.models import Event, Organizer, Venue, User
from app.schemas import EventCreate, EventResponse, EventUpdate
from app.auth import get_current_user, get_current_organizer

router = APIRouter()


@router.post("/", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(
    event: EventCreate,
    current_user: User = Depends(get_current_organizer),
    db: Session = Depends(get_db)
):
    """
    Create a new event (Organizer only)
    
    - **title**: Event title
    - **description**: Event description
    - **event_type**: Type of event (concert, sports, theater, conference, other)
    - **event_date**: Date and time of the event
    - **duration_minutes**: Duration in minutes
    - **base_price**: Base ticket price
    - **venue_id**: ID of the venue where event takes place
    """
    # Get organizer profile
    organizer = db.query(Organizer).filter(Organizer.user_id == current_user.user_id).first()
    if not organizer:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User does not have an organizer profile. Create one first."
        )
    
    # Verify venue exists
    venue = db.query(Venue).filter(Venue.venue_id == event.venue_id).first()
    if not venue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Venue not found"
        )
    
    # Create event
    db_event = Event(
        organizer_id=organizer.organizer_id,
        venue_id=event.venue_id,
        title=event.title,
        description=event.description,
        event_type=event.event_type,
        event_date=event.event_date,
        duration_minutes=event.duration_minutes,
        base_price=event.base_price
    )
    
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    
    return db_event


@router.get("/", response_model=List[EventResponse])
def list_events(
    skip: int = 0,
    limit: int = 100,
    event_type: Optional[str] = Query(None, regex="^(concert|sports|theater|conference|other)$"),
    status: Optional[str] = Query(None, regex="^(upcoming|ongoing|completed|cancelled)$"),
    db: Session = Depends(get_db)
):
    """
    List all events with optional filtering
    
    - **event_type**: Filter by event type
    - **status**: Filter by event status
    - **skip**: Number of records to skip
    - **limit**: Maximum number of records to return
    """
    query = db.query(Event)
    
    if event_type:
        query = query.filter(Event.event_type == event_type)
    if status:
        query = query.filter(Event.status == status)
    
    events = query.order_by(Event.event_date.desc()).offset(skip).limit(limit).all()
    return events


@router.get("/{event_id}", response_model=EventResponse)
def get_event(event_id: int, db: Session = Depends(get_db)):
    """Get a specific event by ID"""
    event = db.query(Event).filter(Event.event_id == event_id).first()
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    return event


@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    event_update: EventUpdate,
    current_user: User = Depends(get_current_organizer),
    db: Session = Depends(get_db)
):
    """
    Update an event (Organizer who created it or Admin only)
    """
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
                detail="Not authorized to update this event"
            )
    
    # Update fields
    update_data = event_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(event, field, value)
    
    db.commit()
    db.refresh(event)
    
    return event


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(
    event_id: int,
    current_user: User = Depends(get_current_organizer),
    db: Session = Depends(get_db)
):
    """
    Delete an event (Organizer who created it or Admin only)
    """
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
                detail="Not authorized to delete this event"
            )
    
    db.delete(event)
    db.commit()
    
    return None


@router.get("/organizer/my-events", response_model=List[EventResponse])
def get_my_events(
    current_user: User = Depends(get_current_organizer),
    db: Session = Depends(get_db)
):
    """Get all events created by the current organizer"""
    organizer = db.query(Organizer).filter(Organizer.user_id == current_user.user_id).first()
    if not organizer:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User does not have an organizer profile"
        )
    
    events = db.query(Event).filter(Event.organizer_id == organizer.organizer_id).all()
    return events
