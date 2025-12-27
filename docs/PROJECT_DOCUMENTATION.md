# Event Ticketing System - Project Documentation

## Table of Contents
1. [Project Overview](#project-overview)
2. [System Architecture](#system-architecture)
3. [Database Design](#database-design)
4. [API Endpoints](#api-endpoints)
5. [Implementation Details](#implementation-details)
6. [Security Considerations](#security-considerations)
7. [Testing Guide](#testing-guide)
8. [Deployment Instructions](#deployment-instructions)

## 1. Project Overview

### 1.1 Purpose
The Event Ticketing System is a comprehensive web-based platform designed to facilitate the booking and management of tickets for various events including concerts, sports games, and theater shows.

### 1.2 Objectives
- Provide a user-friendly system for browsing and booking event tickets
- Enable event organizers to create and manage events
- Prevent double-booking through database constraints
- Support multiple user roles with appropriate permissions
- Provide analytics and reporting capabilities
- Ensure secure payment processing

### 1.3 Scope
The system supports three user roles:
- **Customers**: Browse events, book tickets, make payments, write reviews
- **Organizers**: Create and manage events, view sales reports
- **Administrators**: Full system access, venue management

## 2. System Architecture

### 2.1 Technology Stack

**Backend:**
- FastAPI 0.104.1 (Python web framework)
- Python 3.9+
- SQLAlchemy 2.0.23 (ORM)
- Pydantic 2.5.0 (data validation)
- python-jose (JWT authentication)
- passlib with bcrypt (password hashing)

**Database:**
- PostgreSQL 15 (relational database)
- Docker containerization

**API Documentation:**
- Swagger/OpenAPI (auto-generated)
- ReDoc

### 2.2 Architecture Pattern

The system follows a three-tier architecture:

1. **Presentation Layer**: Swagger UI and ReDoc for API interaction
2. **Application Layer**: FastAPI with RESTful endpoints
3. **Data Layer**: PostgreSQL database with SQLAlchemy ORM

### 2.3 Design Patterns Used

- **Repository Pattern**: Database access through SQLAlchemy ORM
- **Dependency Injection**: FastAPI's dependency system for auth and database sessions
- **Factory Pattern**: Token generation and password hashing
- **Singleton Pattern**: Settings configuration

## 3. Database Design

### 3.1 Entity-Relationship Model

#### Entities

1. **User**
   - Primary Key: user_id
   - Attributes: email, password_hash, first_name, last_name, phone, role
   - Role constraint: CHECK (role IN ('customer', 'organizer', 'admin'))

2. **Organizer**
   - Primary Key: organizer_id
   - Foreign Key: user_id → User
   - Attributes: organization_name, description, website

3. **Venue**
   - Primary Key: venue_id
   - Attributes: name, address, city, country, capacity, description

4. **Seat**
   - Primary Key: seat_id
   - Foreign Key: venue_id → Venue
   - Attributes: row_number, seat_number, seat_type
   - Unique constraint: (venue_id, row_number, seat_number)

5. **Event**
   - Primary Key: event_id
   - Foreign Keys: organizer_id → Organizer, venue_id → Venue
   - Attributes: title, description, event_type, event_date, duration_minutes, base_price, status

6. **Booking**
   - Primary Key: booking_id
   - Foreign Keys: user_id → User, event_id → Event
   - Attributes: booking_date, total_amount, status

7. **Payment**
   - Primary Key: payment_id
   - Foreign Key: booking_id → Booking (unique)
   - Attributes: payment_method, payment_status, transaction_id, payment_date, amount

8. **Ticket**
   - Primary Key: ticket_id
   - Foreign Keys: booking_id → Booking, event_id → Event, seat_id → Seat
   - Attributes: price, ticket_code, status
   - Unique constraint: (event_id, seat_id) - prevents double booking

9. **Review**
   - Primary Key: review_id
   - Foreign Keys: user_id → User, event_id → Event
   - Attributes: rating, comment, review_date
   - Unique constraint: (user_id, event_id) - one review per user per event

### 3.2 Relationships

- **Organizer creates Events**: 1:N (One organizer can create many events)
- **Event takes place at Venue**: N:1 (Many events can be at one venue)
- **Venue contains Seats**: 1:N (One venue has many seats)
- **Event generates Tickets**: 1:N (One event has many tickets)
- **Ticket assigned to Seat**: N:1 (Many tickets can reference one seat, but only one per event)
- **User makes Bookings**: 1:N (One user can make many bookings)
- **Booking linked to Payment**: 1:1 (One booking has one payment)
- **Booking contains Tickets**: 1:N (One booking can have multiple tickets)
- **User writes Reviews**: 1:N (One user can write many reviews)
- **Event has Reviews**: 1:N (One event can have many reviews)

### 3.3 Key Database Constraints

1. **Referential Integrity**:
   - Foreign keys with appropriate ON DELETE actions
   - CASCADE for dependent data (e.g., tickets when booking deleted)
   - RESTRICT for critical dependencies (e.g., cannot delete event with bookings)

2. **Double-Booking Prevention**:
   - UNIQUE constraint on (event_id, seat_id) in Ticket table
   - Application-level checking before booking creation

3. **Data Validation**:
   - CHECK constraints for enums (role, event_type, status, etc.)
   - NOT NULL constraints for required fields
   - CHECK constraints for positive values (prices, capacity)

4. **Indexes**:
   - Primary keys (automatic)
   - Foreign keys for join performance
   - Email for user lookup
   - Event date for chronological queries
   - Composite indexes for frequently queried combinations

### 3.4 Normalization

The database follows Third Normal Form (3NF):
- All attributes depend on the primary key
- No transitive dependencies
- No repeating groups
- Organizer separated from User to eliminate redundancy

## 4. API Endpoints

### 4.1 Authentication (`/api/auth`)

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/login` | User login, returns JWT token | No |

### 4.2 Users (`/api/users`)

| Method | Endpoint | Description | Auth Required | Role |
|--------|----------|-------------|---------------|------|
| POST | `/register` | Register new user | No | - |
| GET | `/me` | Get current user info | Yes | Any |
| PUT | `/me` | Update current user | Yes | Any |
| GET | `/` | List all users | Yes | Admin |
| POST | `/organizer` | Create organizer profile | Yes | Organizer/Admin |
| GET | `/organizer/me` | Get organizer profile | Yes | Organizer/Admin |

### 4.3 Events (`/api/events`)

| Method | Endpoint | Description | Auth Required | Role |
|--------|----------|-------------|---------------|------|
| POST | `/` | Create event | Yes | Organizer/Admin |
| GET | `/` | List all events | No | - |
| GET | `/{event_id}` | Get event details | No | - |
| PUT | `/{event_id}` | Update event | Yes | Owner/Admin |
| DELETE | `/{event_id}` | Delete event | Yes | Owner/Admin |
| GET | `/organizer/my-events` | Get organizer's events | Yes | Organizer/Admin |

### 4.4 Venues (`/api/venues`)

| Method | Endpoint | Description | Auth Required | Role |
|--------|----------|-------------|---------------|------|
| POST | `/` | Create venue | Yes | Admin |
| GET | `/` | List venues | No | - |
| GET | `/{venue_id}` | Get venue details | No | - |
| PUT | `/{venue_id}` | Update venue | Yes | Admin |
| DELETE | `/{venue_id}` | Delete venue | Yes | Admin |
| POST | `/{venue_id}/seats` | Add seat to venue | Yes | Admin |
| GET | `/{venue_id}/seats` | List venue seats | No | - |
| POST | `/{venue_id}/seats/bulk` | Add multiple seats | Yes | Admin |

### 4.5 Bookings (`/api/bookings`)

| Method | Endpoint | Description | Auth Required | Role |
|--------|----------|-------------|---------------|------|
| POST | `/` | Create booking | Yes | Any |
| GET | `/` | List user's bookings | Yes | Any |
| GET | `/{booking_id}` | Get booking details | Yes | Owner/Admin |
| GET | `/{booking_id}/tickets` | Get booking tickets | Yes | Owner/Admin |
| POST | `/{booking_id}/cancel` | Cancel booking | Yes | Owner/Admin |

### 4.6 Payments (`/api/payments`)

| Method | Endpoint | Description | Auth Required | Role |
|--------|----------|-------------|---------------|------|
| POST | `/` | Process payment | Yes | Any |
| GET | `/` | List user's payments | Yes | Any |
| GET | `/{payment_id}` | Get payment details | Yes | Owner/Admin |
| GET | `/booking/{booking_id}` | Get payment by booking | Yes | Owner/Admin |

### 4.7 Reviews (`/api/reviews`)

| Method | Endpoint | Description | Auth Required | Role |
|--------|----------|-------------|---------------|------|
| POST | `/` | Create review | Yes | Any |
| GET | `/event/{event_id}` | Get event reviews | No | - |
| GET | `/my-reviews` | Get user's reviews | Yes | Any |
| GET | `/{review_id}` | Get review details | No | - |
| PUT | `/{review_id}` | Update review | Yes | Owner |
| DELETE | `/{review_id}` | Delete review | Yes | Owner/Admin |

### 4.8 Analytics (`/api/analytics`)

| Method | Endpoint | Description | Auth Required | Role |
|--------|----------|-------------|---------------|------|
| GET | `/popular-events` | Get popular events | No | - |
| GET | `/event/{event_id}/sales` | Get event sales report | Yes | Owner/Admin |
| GET | `/event/{event_id}/seat-availability` | Check seat availability | No | - |
| GET | `/organizer/my-sales` | Get organizer sales | Yes | Organizer/Admin |
| GET | `/user/booking-history` | Get user statistics | Yes | Any |

## 5. Implementation Details

### 5.1 Authentication Flow

1. User submits credentials to `/api/auth/login`
2. System verifies password using bcrypt
3. JWT token generated with user email as subject
4. Token returned to client
5. Client includes token in Authorization header for protected routes
6. System validates token and extracts user information
7. User permissions checked based on role

### 5.2 Booking Process with Double-Booking Prevention

1. User selects event and seats
2. System validates:
   - Event exists and is bookable
   - Seats exist and belong to event's venue
3. Database query checks for existing valid tickets for same event + seats
4. If any seats are booked, request is rejected with specific seat information
5. If available, booking is created in pending status
6. Tickets are created with unique codes for each seat
7. Unique constraint on (event_id, seat_id) provides database-level protection
8. Transaction committed atomically

### 5.3 Review Restrictions

Users can only review events they have attended:
1. System checks if user has a confirmed booking for the event
2. Joins Booking and Ticket tables to verify attendance
3. Prevents duplicate reviews with unique constraint on (user_id, event_id)

### 5.4 Payment Processing

1. Booking created in 'pending' status
2. User initiates payment with payment method
3. Payment record created with transaction ID
4. On successful payment, booking status updated to 'confirmed'
5. Payment and booking updates happen in same transaction

### 5.5 Error Handling

- **404 Not Found**: Resource doesn't exist
- **400 Bad Request**: Invalid input or business logic violation
- **401 Unauthorized**: Missing or invalid authentication
- **403 Forbidden**: Insufficient permissions
- **409 Conflict**: Duplicate resource (e.g., email already exists)

## 6. Security Considerations

### 6.1 Authentication Security

- Passwords hashed using bcrypt (cost factor 12)
- JWT tokens with expiration (30 minutes default)
- Tokens include minimal information (just email)
- No sensitive data in tokens

### 6.2 Authorization

- Role-based access control enforced at endpoint level
- Ownership verification for resource access
- Admin overrides for appropriate operations

### 6.3 Database Security

- Parameterized queries through SQLAlchemy (SQL injection prevention)
- Connection pooling with credentials in environment variables
- Database user has minimal required privileges

### 6.4 Data Validation

- Pydantic models validate all input
- Type checking for all fields
- Format validation (email, dates, enums)
- Range validation (prices, ratings)

### 6.5 Best Practices Implemented

- Environment variables for sensitive configuration
- CORS middleware for API access control
- Password complexity requirements
- Token-based authentication (stateless)

## 7. Testing Guide

### 7.1 Unit Testing Approach

Test each endpoint with:
- Valid inputs (happy path)
- Invalid inputs (validation errors)
- Missing authentication
- Insufficient permissions
- Edge cases

### 7.2 Integration Testing

Test workflows:
1. User registration → Login → Browse events
2. Organizer creates event → Customer books tickets
3. Booking → Payment → Review
4. Double-booking prevention
5. Permission checks

### 7.3 Manual Testing with Swagger

1. Open http://localhost:8000/docs
2. Click "Authorize" button
3. Login and copy access token
4. Paste token in authorization dialog
5. Test endpoints interactively

## 8. Deployment Instructions

### 8.1 Development Deployment

```bash
# Start PostgreSQL
docker-compose up -d

# Install dependencies
pip install -r requirements.txt

# Seed database
python database/seed.py

# Run server
uvicorn app.main:app --reload
```

### 8.2 Production Considerations

1. **Environment Variables**:
   - Use strong SECRET_KEY
   - Secure database credentials
   - Configure appropriate token expiration

2. **Database**:
   - Regular backups
   - Connection pooling configuration
   - Performance monitoring

3. **API Server**:
   - Use production ASGI server (Gunicorn + Uvicorn)
   - Enable HTTPS
   - Configure CORS appropriately
   - Set up logging and monitoring

4. **Scalability**:
   - Database read replicas
   - Caching layer (Redis)
   - Load balancing
   - CDN for static content

### 8.3 Monitoring

- API response times
- Database query performance
- Error rates
- Authentication failures
- Booking success rate

## 9. Future Enhancements

1. **Email notifications** for bookings and payments
2. **Seat pricing tiers** based on seat type
3. **Discount codes** and promotional offers
4. **Waiting list** for sold-out events
5. **Mobile app integration**
6. **QR code tickets** for validation
7. **Advanced search** with filters
8. **Recommendation system** based on user preferences
9. **Multi-language support**
10. **Social media integration** for event sharing

## 10. Conclusion

The Event Ticketing System provides a robust, scalable solution for managing event tickets with comprehensive features for users, organizers, and administrators. The system prioritizes data integrity, security, and user experience while maintaining flexibility for future enhancements.

---

**Document Version**: 1.0  
**Last Updated**: December 2024  
**Project**: BLG317 Database Systems Course Project
