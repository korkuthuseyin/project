# Event Ticketing System

A comprehensive event ticketing system API built with FastAPI and PostgreSQL for managing concerts, sports games, and theater shows.

## 🎯 Features

- **User Management**: Registration, authentication, and role-based access control (Customer, Organizer, Admin)
- **Event Management**: Create and manage events with full CRUD operations
- **Venue & Seat Management**: Manage venues and seating arrangements
- **Ticket Booking**: Book tickets with automatic double-booking prevention
- **Payment Processing**: Handle payments for bookings with transaction tracking
- **Review System**: Users can review attended events
- **Analytics**: Comprehensive insights on popular events, sales reports, and seat availability

## 🏗️ Architecture

### Database Schema (ER Diagram)

The system implements the following entities and relationships:

- **User** → Stores all system users with different roles
- **Organizer** → Linked to users with organizer role (1:1 with User)
- **Venue** → Physical locations where events take place
- **Seat** → Individual seats in each venue (N:1 with Venue)
- **Event** → Events created by organizers at venues
- **Booking** → User bookings for events
- **Ticket** → Individual tickets assigned to seats (prevents double-booking)
- **Payment** → Payment records linked to bookings (1:1 with Booking)
- **Review** → User reviews for events

### Key Relationships
- Organizer creates Events (1:N)
- Event takes place at Venue (N:1)
- Venue contains Seats (1:N)
- Event generates Tickets assigned to Seats (1:1 per event)
- Users make Bookings (1:N)
- Booking linked to Payment (1:1)
- Users write Reviews about Events (1:N)

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Docker Desktop (for PostgreSQL)
- pip (Python package manager)

### Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd "/Users/korkut/Desktop/25 guz/blg317/project"
   ```

2. **Start PostgreSQL with Docker:**
   ```bash
   docker-compose up -d
   ```
   
   This will start PostgreSQL on port 5432 with the database schema automatically initialized.

3. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On macOS/Linux
   # or
   venv\Scripts\activate  # On Windows
   ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Verify the .env file exists:**
   ```bash
   cat .env
   ```
   
   Should contain:
   ```
   DATABASE_URL=postgresql://ticketing_user:ticketing_pass@localhost:5432/ticketing_db
   SECRET_KEY=09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   ```

6. **Seed the database with sample data:**
   ```bash
   python database/seed.py
   ```

7. **Start the API server:**
   ```bash
   uvicorn app.main:app --reload
   ```

   The API will be available at: http://localhost:8000

## 📚 API Documentation

Once the server is running, access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔑 Sample Credentials

After running the seed script, you can use these credentials:

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@ticketing.com | admin123 |
| Organizer | organizer1@concerts.com | password123 |
| Organizer | organizer2@sports.com | password123 |
| Customer | customer1@example.com | password123 |
| Customer | customer2-5@example.com | password123 |

## 📖 API Usage Examples

### 1. Authentication

**Login:**
```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=customer1@example.com&password=password123"
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

Use the token in subsequent requests:
```bash
Authorization: Bearer <access_token>
```

### 2. Browse Events

```bash
curl "http://localhost:8000/api/events/"
```

### 3. Check Seat Availability

```bash
curl "http://localhost:8000/api/analytics/event/1/seat-availability"
```

### 4. Book Tickets

```bash
curl -X POST "http://localhost:8000/api/bookings/" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "event_id": 1,
    "seat_ids": [1, 2, 3]
  }'
```

### 5. Process Payment

```bash
curl -X POST "http://localhost:8000/api/payments/" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "booking_id": 1,
    "payment_method": "credit_card"
  }'
```

### 6. Write a Review

```bash
curl -X POST "http://localhost:8000/api/reviews/" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "event_id": 1,
    "rating": 5,
    "comment": "Amazing concert!"
  }'
```

## 🎭 User Roles & Permissions

### Customer
- Browse events and venues
- Book tickets
- Make payments
- View their bookings and tickets
- Write reviews for attended events
- View booking statistics

### Organizer
- All customer permissions
- Create and manage events
- View sales reports for their events
- Access event analytics

### Admin
- All organizer permissions
- Manage venues and seats
- Manage all events (not just their own)
- View all users
- Full system access

## 🔒 Security Features

- Password hashing using bcrypt
- JWT-based authentication
- Role-based access control
- Database constraints for data integrity
- Double-booking prevention at database level
- SQL injection prevention through ORM

## 🗄️ Database Management

### View Database

Access the PostgreSQL database:
```bash
docker exec -it ticketing_postgres psql -U ticketing_user -d ticketing_db
```

Common commands:
```sql
\dt                  -- List all tables
\d "User"           -- Describe User table
SELECT * FROM "Event";  -- View all events
```

### Reset Database

```bash
docker-compose down -v
docker-compose up -d
python database/seed.py
```

## 🧪 Testing

You can test the API endpoints using:
1. Swagger UI at http://localhost:8000/docs
2. ReDoc at http://localhost:8000/redoc
3. curl commands (see examples above)
4. Postman or similar API testing tools

## 📁 Project Structure

```
project/
├── app/
│   ├── main.py              # FastAPI application entry point
│   ├── config.py            # Configuration settings
│   ├── database.py          # Database connection
│   ├── auth.py              # Authentication utilities
│   ├── models/
│   │   └── __init__.py      # SQLAlchemy models
│   ├── schemas/
│   │   └── __init__.py      # Pydantic schemas
│   └── routes/
│       ├── auth.py          # Authentication endpoints
│       ├── users.py         # User management endpoints
│       ├── events.py        # Event management endpoints
│       ├── venues.py        # Venue management endpoints
│       ├── bookings.py      # Booking endpoints
│       ├── payments.py      # Payment endpoints
│       ├── reviews.py       # Review endpoints
│       └── analytics.py     # Analytics endpoints
├── database/
│   ├── schema.sql           # Database schema
│   └── seed.py              # Sample data seeding script
├── docs/
│   └── PROJECT_DOCUMENTATION.md
├── docker-compose.yml       # Docker configuration
├── requirements.txt         # Python dependencies
├── .env                     # Environment variables
├── .env.example            # Example environment variables
├── .gitignore              # Git ignore file
└── README.md               # This file
```

## 🛠️ Technology Stack

- **Backend Framework**: FastAPI 0.104.1
- **Database**: PostgreSQL 15
- **ORM**: SQLAlchemy 2.0.23
- **Authentication**: JWT (python-jose)
- **Password Hashing**: bcrypt
- **Validation**: Pydantic 2.5.0
- **API Documentation**: Swagger/OpenAPI (auto-generated by FastAPI)
- **Containerization**: Docker

## 🐛 Troubleshooting

### Database Connection Error
```bash
# Ensure PostgreSQL is running
docker ps

# Restart PostgreSQL
docker-compose restart
```

### Port Already in Use
```bash
# Check what's using port 8000
lsof -i :8000

# Or use a different port
uvicorn app.main:app --reload --port 8001
```

### Module Not Found Error
```bash
# Ensure you're in the project directory
cd "/Users/korkut/Desktop/25 guz/blg317/project"

# Activate virtual environment
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

## 📝 License

This project is created for educational purposes as part of BLG317 course project.

## 👥 Contributors

- Project developed as part of BLG317 Database Systems course

## 📞 Support

For questions or issues, please refer to the course materials or contact the course instructor.
