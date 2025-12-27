"""
Seed script to populate the database with sample data
Run this script after database initialization to add test data
"""
import sys
import os
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import User, Organizer, Venue, Seat, Event
from app.auth import get_password_hash


def seed_database():
    db: Session = SessionLocal()
    
    try:
        print("Starting database seeding...")
        
        # Create Admin User
        print("Creating admin user...")
        admin = User(
            email="admin@ticketing.com",
            password_hash=get_password_hash("admin123"),
            first_name="Admin",
            last_name="User",
            phone="+1234567890",
            role="admin"
        )
        db.add(admin)
        db.flush()
        
        # Create Organizer Users
        print("Creating organizer users...")
        organizer1_user = User(
            email="organizer1@concerts.com",
            password_hash=get_password_hash("password123"),
            first_name="John",
            last_name="Smith",
            phone="+1234567891",
            role="organizer"
        )
        db.add(organizer1_user)
        db.flush()
        
        organizer1 = Organizer(
            user_id=organizer1_user.user_id,
            organization_name="Live Music Productions",
            description="Premier concert and music event organizer",
            website="https://livemusicprod.com"
        )
        db.add(organizer1)
        
        organizer2_user = User(
            email="organizer2@sports.com",
            password_hash=get_password_hash("password123"),
            first_name="Sarah",
            last_name="Johnson",
            phone="+1234567892",
            role="organizer"
        )
        db.add(organizer2_user)
        db.flush()
        
        organizer2 = Organizer(
            user_id=organizer2_user.user_id,
            organization_name="Sports Events International",
            description="Professional sports event management",
            website="https://sportsevents.com"
        )
        db.add(organizer2)
        db.flush()
        
        # Create Customer Users
        print("Creating customer users...")
        customers = [
            User(
                email=f"customer{i}@example.com",
                password_hash=get_password_hash("password123"),
                first_name=f"Customer{i}",
                last_name="Test",
                phone=f"+123456789{i}",
                role="customer"
            )
            for i in range(1, 6)
        ]
        for customer in customers:
            db.add(customer)
        
        # Create Venues
        print("Creating venues...")
        venue1 = Venue(
            name="Madison Square Garden",
            address="4 Pennsylvania Plaza",
            city="New York",
            country="USA",
            capacity=100,
            description="World-famous arena for concerts and sports"
        )
        db.add(venue1)
        
        venue2 = Venue(
            name="The Grand Theater",
            address="123 Broadway Street",
            city="New York",
            country="USA",
            capacity=50,
            description="Historic theater for live performances"
        )
        db.add(venue2)
        
        venue3 = Venue(
            name="City Stadium",
            address="789 Sports Avenue",
            city="Los Angeles",
            country="USA",
            capacity=80,
            description="Modern stadium for sporting events"
        )
        db.add(venue3)
        db.flush()
        
        # Create Seats for Venue 1 (Madison Square Garden - 100 seats)
        print("Creating seats for Madison Square Garden...")
        seats_venue1 = []
        for row in ['A', 'B', 'C', 'D', 'E']:
            for seat_num in range(1, 21):  # 20 seats per row
                seat_type = 'vip' if row in ['A', 'B'] else 'standard'
                seats_venue1.append(Seat(
                    venue_id=venue1.venue_id,
                    row_number=row,
                    seat_number=str(seat_num),
                    seat_type=seat_type
                ))
        
        for seat in seats_venue1:
            db.add(seat)
        
        # Create Seats for Venue 2 (The Grand Theater - 50 seats)
        print("Creating seats for The Grand Theater...")
        seats_venue2 = []
        for row in ['A', 'B', 'C', 'D', 'E']:
            for seat_num in range(1, 11):  # 10 seats per row
                seat_type = 'premium' if row == 'A' else 'standard'
                seats_venue2.append(Seat(
                    venue_id=venue2.venue_id,
                    row_number=row,
                    seat_number=str(seat_num),
                    seat_type=seat_type
                ))
        
        for seat in seats_venue2:
            db.add(seat)
        
        # Create Seats for Venue 3 (City Stadium - 80 seats)
        print("Creating seats for City Stadium...")
        seats_venue3 = []
        for row in ['A', 'B', 'C', 'D']:
            for seat_num in range(1, 21):  # 20 seats per row
                seat_type = 'vip' if row == 'A' else 'standard'
                seats_venue3.append(Seat(
                    venue_id=venue3.venue_id,
                    row_number=row,
                    seat_number=str(seat_num),
                    seat_type=seat_type
                ))
        
        for seat in seats_venue3:
            db.add(seat)
        
        db.flush()
        
        # Create Events
        print("Creating events...")
        events = [
            Event(
                organizer_id=organizer1.organizer_id,
                venue_id=venue1.venue_id,
                title="Rock Concert: The Beatles Tribute",
                description="A spectacular tribute to The Beatles with live performances of their greatest hits",
                event_type="concert",
                event_date=datetime.now() + timedelta(days=30),
                duration_minutes=180,
                base_price=75.00,
                status="upcoming"
            ),
            Event(
                organizer_id=organizer1.organizer_id,
                venue_id=venue2.venue_id,
                title="Jazz Night: Miles Davis Experience",
                description="An evening of smooth jazz featuring local talented musicians",
                event_type="concert",
                event_date=datetime.now() + timedelta(days=15),
                duration_minutes=120,
                base_price=50.00,
                status="upcoming"
            ),
            Event(
                organizer_id=organizer2.organizer_id,
                venue_id=venue3.venue_id,
                title="Championship Basketball Game",
                description="Exciting playoff game between top teams",
                event_type="sports",
                event_date=datetime.now() + timedelta(days=20),
                duration_minutes=150,
                base_price=100.00,
                status="upcoming"
            ),
            Event(
                organizer_id=organizer1.organizer_id,
                venue_id=venue2.venue_id,
                title="Broadway Musical: Hamilton",
                description="The award-winning musical about American founding father Alexander Hamilton",
                event_type="theater",
                event_date=datetime.now() + timedelta(days=45),
                duration_minutes=165,
                base_price=120.00,
                status="upcoming"
            ),
            Event(
                organizer_id=organizer2.organizer_id,
                venue_id=venue3.venue_id,
                title="Soccer Championship Final",
                description="The ultimate showdown for the championship title",
                event_type="sports",
                event_date=datetime.now() + timedelta(days=60),
                duration_minutes=120,
                base_price=85.00,
                status="upcoming"
            ),
        ]
        
        for event in events:
            db.add(event)
        
        db.commit()
        print("Database seeding completed successfully!")
        
        # Print summary
        print("\n" + "="*50)
        print("SAMPLE DATA SUMMARY")
        print("="*50)
        print(f"Admin user: admin@ticketing.com / admin123")
        print(f"Organizer 1: organizer1@concerts.com / password123")
        print(f"Organizer 2: organizer2@sports.com / password123")
        print(f"Customers: customer1@example.com to customer5@example.com / password123")
        print(f"\nVenues created: 3")
        print(f"Total seats created: 230")
        print(f"Events created: 5")
        print("="*50)
        
    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
