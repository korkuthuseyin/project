from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import uuid
from app.database import get_db
from app.models import Payment, Booking, User
from app.schemas import PaymentCreate, PaymentResponse
from app.auth import get_current_user

router = APIRouter()


@router.post("/", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
def create_payment(
    payment: PaymentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Process payment for a booking
    
    - **booking_id**: ID of the booking to pay for
    - **payment_method**: Payment method (credit_card, debit_card, paypal, bank_transfer)
    - **transaction_id**: Optional external transaction ID
    """
    # Verify booking exists
    booking = db.query(Booking).filter(Booking.booking_id == payment.booking_id).first()
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    # Check if user owns this booking (unless admin)
    if current_user.role != 'admin' and booking.user_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to pay for this booking"
        )
    
    # Check if payment already exists
    existing_payment = db.query(Payment).filter(Payment.booking_id == payment.booking_id).first()
    if existing_payment:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Payment already exists for this booking"
        )
    
    # Check booking status
    if booking.status == 'cancelled':
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot pay for cancelled booking"
        )
    
    # Generate transaction ID if not provided
    transaction_id = payment.transaction_id or f"TXN-{uuid.uuid4().hex[:12].upper()}"
    
    # Create payment
    db_payment = Payment(
        booking_id=payment.booking_id,
        payment_method=payment.payment_method,
        payment_status='completed',  # In real system, this would be 'pending' initially
        transaction_id=transaction_id,
        amount=booking.total_amount
    )
    
    db.add(db_payment)
    
    # Update booking status to confirmed after successful payment
    booking.status = 'confirmed'
    
    db.commit()
    db.refresh(db_payment)
    
    return db_payment


@router.get("/", response_model=List[PaymentResponse])
def list_my_payments(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all payments made by the current user"""
    payments = db.query(Payment).join(Booking).filter(
        Booking.user_id == current_user.user_id
    ).order_by(Payment.payment_date.desc()).all()
    
    return payments


@router.get("/{payment_id}", response_model=PaymentResponse)
def get_payment(
    payment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific payment by ID"""
    payment = db.query(Payment).filter(Payment.payment_id == payment_id).first()
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )
    
    # Check if user owns this payment (unless admin)
    booking = db.query(Booking).filter(Booking.booking_id == payment.booking_id).first()
    if current_user.role != 'admin' and booking.user_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this payment"
        )
    
    return payment


@router.get("/booking/{booking_id}", response_model=PaymentResponse)
def get_payment_by_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get payment for a specific booking"""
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
            detail="Not authorized to view this booking's payment"
        )
    
    payment = db.query(Payment).filter(Payment.booking_id == booking_id).first()
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found for this booking"
        )
    
    return payment
