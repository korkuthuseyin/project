from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import List
from app.database import get_db
from app.models import User, Organizer
from app.schemas import UserCreate, UserResponse, UserUpdate, OrganizerCreate, OrganizerResponse
from app.auth import get_password_hash, get_current_user, get_current_admin

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user
    
    - **email**: Unique email address
    - **password**: Password (min 6 characters)
    - **first_name**: First name
    - **last_name**: Last name
    - **phone**: Phone number (optional)
    - **role**: User role (customer, organizer, admin)
    """
    # Check if email already exists
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    hashed_password = get_password_hash(user.password)
    db_user = User(
        email=user.email,
        password_hash=hashed_password,
        first_name=user.first_name,
        last_name=user.last_name,
        phone=user.phone,
        role=user.role
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user


@router.get("/me", response_model=UserResponse)
def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current authenticated user information"""
    return current_user


@router.put("/me", response_model=UserResponse)
def update_current_user(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update current user information"""
    if user_update.first_name is not None:
        current_user.first_name = user_update.first_name
    if user_update.last_name is not None:
        current_user.last_name = user_update.last_name
    if user_update.phone is not None:
        current_user.phone = user_update.phone
    
    db.commit()
    db.refresh(current_user)
    return current_user


@router.get("/", response_model=List[UserResponse])
def list_users(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """List all users (Admin only)"""
    users = db.query(User).offset(skip).limit(limit).all()
    return users


@router.post("/organizer", response_model=OrganizerResponse, status_code=status.HTTP_201_CREATED)
def create_organizer_profile(
    organizer_data: OrganizerCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create organizer profile for current user
    
    User must have 'organizer' or 'admin' role
    """
    if current_user.role not in ['organizer', 'admin']:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User role must be 'organizer' or 'admin' to create organizer profile"
        )
    
    # Check if organizer profile already exists
    existing_organizer = db.query(Organizer).filter(Organizer.user_id == current_user.user_id).first()
    if existing_organizer:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Organizer profile already exists"
        )
    
    db_organizer = Organizer(
        user_id=current_user.user_id,
        organization_name=organizer_data.organization_name,
        description=organizer_data.description,
        website=organizer_data.website
    )
    
    db.add(db_organizer)
    db.commit()
    db.refresh(db_organizer)
    
    return db_organizer


@router.get("/organizer/me", response_model=OrganizerResponse)
def get_my_organizer_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's organizer profile"""
    organizer = db.query(Organizer).filter(Organizer.user_id == current_user.user_id).first()
    if not organizer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organizer profile not found"
        )
    return organizer
