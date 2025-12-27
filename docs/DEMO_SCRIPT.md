# Event Ticketing System - Demo Script

## 🎯 Demo Objectives

This demo script walks through the key features of the Event Ticketing System, showcasing:
- User authentication and authorization
- Event browsing and booking
- Double-booking prevention
- Payment processing
- Review system
- Analytics and reporting

## 🎬 Pre-Demo Setup

### 1. Start the System
```bash
cd "/Users/korkut/Desktop/25 guz/blg317/project"
./start.sh
```

Wait until you see: "Application startup complete"

### 2. Open Browser
- Main Tab: http://localhost:8000/docs (Swagger UI)
- Alternative: http://localhost:8000/redoc

### 3. Verify System Health
```bash
curl http://localhost:8000/health
```

Expected: `{"status": "healthy"}`

## 📋 Demo Flow

### Part 1: System Overview (2 minutes)

**What to say:**
> "Welcome to our Event Ticketing System. This is a comprehensive platform built with FastAPI and PostgreSQL that enables users to discover events, book tickets, and manage bookings. Let me show you the interactive API documentation powered by Swagger."

**Actions:**
1. Show Swagger UI at http://localhost:8000/docs
2. Scroll through the endpoint categories
3. Point out the 8 main sections:
   - Authentication
   - Users
   - Events
   - Venues
   - Bookings
   - Payments
   - Reviews
   - Analytics

**What to highlight:**
- 40+ API endpoints
- RESTful design
- Interactive testing
- Automatic documentation

---

### Part 2: Database Design (3 minutes)

**What to say:**
> "The system is built on a robust relational database with 9 interconnected tables. Let me show you the entity relationships."

**Show on screen:**
Open `docs/ER_DIAGRAM_DESCRIPTION.md`

**Key points to mention:**
1. **9 Core Entities:**
   - User (with roles)
   - Organizer
   - Venue & Seat
   - Event
   - Booking & Payment
   - Ticket
   - Review

2. **Critical Relationships:**
   - Organizer creates Events (1:N)
   - Event at Venue (N:1)
   - Venue has Seats (1:N)
   - Unique constraint prevents double-booking

3. **Data Integrity:**
   - Foreign key constraints
   - Check constraints for enums
   - Unique constraints
   - Cascade deletes where appropriate

**Optional - Show in database:**
```bash
docker exec -it ticketing_postgres psql -U ticketing_user -d ticketing_db
\dt
\d "User"
\d "Ticket"
\q
```

---

### Part 3: User Roles & Authentication (4 minutes)

#### 3.1 Customer Registration

**What to say:**
> "Let's start by registering a new customer user."

**In Swagger UI:**
1. Navigate to `POST /api/users/register`
2. Click "Try it out"
3. Use this JSON:
```json
{
  "email": "demo@customer.com",
  "password": "demo123456",
  "first_name": "Demo",
  "last_name": "Customer",
  "phone": "+1234567890",
  "role": "customer"
}
```
4. Click "Execute"
5. Show successful response (201 Created)

**Point out:**
- Password is hashed (not stored plain text)
- Email must be unique
- Role validation

#### 3.2 Login

**What to say:**
> "Now let's login to get an authentication token."

**In Swagger UI:**
1. Navigate to `POST /api/auth/login`
2. Click "Try it out"
3. Enter:
   - username: `demo@customer.com`
   - password: `demo123456`
4. Click "Execute"
5. **Copy the access_token from response**

**Point out:**
- JWT token-based authentication
- Token expires in 30 minutes
- Stateless authentication

#### 3.3 Authorize

**What to say:**
> "Let's use this token to authorize our API requests."

**In Swagger UI:**
1. Click the **"Authorize"** button at the top
2. Paste the token in the format: `Bearer <token>`
3. Click "Authorize"
4. Close the dialog

**Point out:**
- All subsequent requests will include this token
- Token identifies the user
- Role-based permissions enforced

---

### Part 4: Browsing Events (3 minutes)

#### 4.1 List All Events

**What to say:**
> "Let's see what events are available. This endpoint is public - no authentication needed."

**In Swagger UI:**
1. Navigate to `GET /api/events/`
2. Click "Try it out"
3. Click "Execute"
4. Show the list of 5 sample events

**Point out:**
- Different event types (concert, sports, theater)
- Event dates, venues, prices
- Event status

#### 4.2 Get Event Details

**What to say:**
> "Let's get detailed information about the Rock Concert."

**In Swagger UI:**
1. Navigate to `GET /api/events/{event_id}`
2. Click "Try it out"
3. Enter event_id: `1`
4. Click "Execute"

**Point out:**
- Complete event information
- Organizer and venue IDs
- Base price and status

#### 4.3 Check Seat Availability

**What to say:**
> "Before booking, let's check which seats are available."

**In Swagger UI:**
1. Navigate to `GET /api/analytics/event/{event_id}/seat-availability`
2. Click "Try it out"
3. Enter event_id: `1`
4. Click "Execute"

**Point out:**
- Shows all seats with availability status
- Seat types (VIP, standard)
- Row and seat numbers
- Real-time availability

---

### Part 5: Booking Process (5 minutes)

#### 5.1 Create a Booking

**What to say:**
> "Now let's book 3 seats for the concert."

**In Swagger UI:**
1. Navigate to `POST /api/bookings/`
2. Click "Try it out"
3. Use this JSON (choose available seat IDs):
```json
{
  "event_id": 1,
  "seat_ids": [1, 2, 3]
}
```
4. Click "Execute"
5. **Note the booking_id from response** (e.g., 1)

**Point out:**
- System checks seat availability
- Calculates total amount automatically
- Creates tickets with unique codes
- Booking starts in "pending" status

#### 5.2 View Booking Details

**What to say:**
> "Let's see the details of our booking."

**In Swagger UI:**
1. Navigate to `GET /api/bookings/{booking_id}`
2. Click "Try it out"
3. Enter the booking_id from previous step
4. Click "Execute"

**Point out:**
- Shows total amount
- Current status (pending)
- Booking date

#### 5.3 View Tickets

**What to say:**
> "Each booking generates individual tickets for each seat."

**In Swagger UI:**
1. Navigate to `GET /api/bookings/{booking_id}/tickets`
2. Click "Try it out"
3. Enter the booking_id
4. Click "Execute"

**Point out:**
- Each ticket has unique code
- Ticket assigned to specific seat
- Price per ticket
- Can be used for QR code generation

---

### Part 6: Double-Booking Prevention (3 minutes)

**What to say:**
> "One of the critical features is preventing double-booking. Let me demonstrate."

#### 6.1 Attempt to Book Same Seats

**In Swagger UI:**
1. Navigate to `POST /api/bookings/`
2. Click "Try it out"
3. Try to book the SAME seats again:
```json
{
  "event_id": 1,
  "seat_ids": [1, 2]
}
```
4. Click "Execute"

**Point out:**
- Returns 400 Bad Request
- Error message lists the specific seats already booked
- Database constraint prevents double-booking
- Application validates before database

**What to say:**
> "The system prevents double-booking at both the application and database level. The unique constraint on event_id and seat_id in the Ticket table ensures data integrity."

---

### Part 7: Payment Processing (3 minutes)

**What to say:**
> "Now let's process the payment for our booking."

**In Swagger UI:**
1. Navigate to `POST /api/payments/`
2. Click "Try it out"
3. Use this JSON:
```json
{
  "booking_id": 1,
  "payment_method": "credit_card",
  "transaction_id": "DEMO-TXN-12345"
}
```
4. Click "Execute"

**Point out:**
- Payment linked 1:1 with booking
- Transaction ID recorded
- Payment status updated
- Booking status changes to "confirmed"

#### 7.1 Verify Booking Confirmation

**In Swagger UI:**
1. Navigate to `GET /api/bookings/{booking_id}`
2. Enter booking_id: `1`
3. Click "Execute"

**Point out:**
- Status now shows "confirmed"
- Payment recorded

---

### Part 8: Review System (3 minutes)

**What to say:**
> "After attending the event, users can write reviews."

#### 8.1 Write a Review

**In Swagger UI:**
1. Navigate to `POST /api/reviews/`
2. Click "Try it out"
3. Use this JSON:
```json
{
  "event_id": 1,
  "rating": 5,
  "comment": "Amazing concert! The sound quality was perfect and the atmosphere was electric. Highly recommended!"
}
```
4. Click "Execute"

**Point out:**
- Users can only review events they attended
- System verifies booking exists
- Rating must be 1-5
- One review per user per event

#### 8.2 View Event Reviews

**In Swagger UI:**
1. Navigate to `GET /api/reviews/event/{event_id}`
2. Enter event_id: `1`
3. Click "Execute"

**Point out:**
- All reviews for the event
- Ratings and comments
- Review dates
- User IDs

---

### Part 9: Organizer Features (4 minutes)

**What to say:**
> "Let me show you the organizer perspective. Organizers can create events and view sales analytics."

#### 9.1 Login as Organizer

**In Swagger UI:**
1. Click "Authorize" button
2. Navigate to `POST /api/auth/login`
3. Login with:
   - username: `organizer1@concerts.com`
   - password: `password123`
4. Copy new token
5. Click "Authorize" and paste new token

#### 9.2 View My Events

**In Swagger UI:**
1. Navigate to `GET /api/events/organizer/my-events`
2. Click "Execute"

**Point out:**
- Shows only events created by this organizer
- Can see all event details

#### 9.3 View Sales Report

**In Swagger UI:**
1. Navigate to `GET /api/analytics/event/{event_id}/sales`
2. Enter event_id: `1`
3. Click "Execute"

**Point out:**
- Total tickets sold
- Total revenue generated
- Available seats remaining
- Real-time analytics

#### 9.4 View All My Sales

**In Swagger UI:**
1. Navigate to `GET /api/analytics/organizer/my-sales`
2. Click "Execute"

**Point out:**
- Sales summary for all events
- Revenue tracking
- Performance metrics

#### 9.5 Create New Event

**What to say:**
> "Let's create a new event."

**In Swagger UI:**
1. Navigate to `POST /api/events/`
2. Click "Try it out"
3. Use this JSON:
```json
{
  "title": "Live Demo Concert",
  "description": "Special demo concert showcasing our ticketing system",
  "event_type": "concert",
  "event_date": "2025-08-01T20:00:00",
  "duration_minutes": 180,
  "base_price": 55.00,
  "venue_id": 2
}
```
4. Click "Execute"

**Point out:**
- Organizer creates event at specific venue
- Sets pricing
- Can manage after creation

---

### Part 10: Admin Features (3 minutes)

**What to say:**
> "Finally, let's look at admin capabilities."

#### 10.1 Login as Admin

**In Swagger UI:**
1. Navigate to `POST /api/auth/login`
2. Login with:
   - username: `admin@ticketing.com`
   - password: `admin123`
3. Update authorization with new token

#### 10.2 Create a Venue

**In Swagger UI:**
1. Navigate to `POST /api/venues/`
2. Click "Try it out"
3. Use this JSON:
```json
{
  "name": "Demo Convention Center",
  "address": "123 Demo Street",
  "city": "Istanbul",
  "country": "Turkey",
  "capacity": 200,
  "description": "State-of-the-art convention facility"
}
```
4. Click "Execute"
5. Note the venue_id

#### 10.3 Add Seats to Venue

**In Swagger UI:**
1. Navigate to `POST /api/venues/{venue_id}/seats/bulk`
2. Use the venue_id from above
3. Add sample seats:
```json
[
  {"venue_id": 4, "row_number": "A", "seat_number": "1", "seat_type": "vip"},
  {"venue_id": 4, "row_number": "A", "seat_number": "2", "seat_type": "vip"},
  {"venue_id": 4, "row_number": "B", "seat_number": "1", "seat_type": "standard"}
]
```
4. Click "Execute"

**Point out:**
- Admin manages infrastructure
- Creates venues and seat layouts
- Full system access

---

### Part 11: Analytics Dashboard (2 minutes)

**What to say:**
> "The system provides comprehensive analytics."

#### 11.1 Popular Events

**In Swagger UI:**
1. Navigate to `GET /api/analytics/popular-events`
2. Set limit: `5`
3. Click "Execute"

**Point out:**
- Ranked by ticket sales
- Shows average ratings
- Helps discover trending events

---

## 🎓 Key Points to Emphasize

### Technical Excellence
✅ RESTful API design  
✅ JWT authentication  
✅ Role-based authorization  
✅ Database normalization (3NF)  
✅ Data integrity constraints  
✅ Double-booking prevention  
✅ Automatic API documentation  

### Business Features
✅ Multi-role support  
✅ Complete booking flow  
✅ Payment tracking  
✅ Review system  
✅ Sales analytics  
✅ Seat management  

### Code Quality
✅ Well-documented code  
✅ Input validation  
✅ Error handling  
✅ Security best practices  
✅ Scalable architecture  

## 💡 Closing Statement

**What to say:**
> "This Event Ticketing System demonstrates a complete, production-ready implementation of a complex database-driven application. It handles all aspects of event management, from user registration to payment processing, with strong emphasis on data integrity and user experience. The system is built on solid database design principles, implements RESTful API best practices, and provides comprehensive documentation through Swagger. Thank you for your attention. I'm happy to answer any questions."

## ❓ Anticipated Questions & Answers

**Q: How do you prevent double-booking?**  
A: We use a unique constraint on (event_id, seat_id) in the Ticket table at the database level, plus application-level validation before creating bookings.

**Q: How is security implemented?**  
A: We use JWT tokens for authentication, bcrypt for password hashing, role-based access control for authorization, and parameterized queries through SQLAlchemy ORM to prevent SQL injection.

**Q: Can the system scale?**  
A: Yes. The architecture supports horizontal scaling with database read replicas, the API is stateless allowing for load balancing, and we use indexes for query optimization.

**Q: What happens if a user cancels?**  
A: Users can cancel bookings through the cancellation endpoint, which updates the booking status and marks tickets as cancelled, making those seats available again.

**Q: How do you handle concurrent bookings?**  
A: Database transactions ensure atomicity, and the unique constraint prevents race conditions. If two users try to book the same seat simultaneously, one will succeed and the other will get an error.

**Q: Is payment processing real?**  
A: This is a simulation. In production, we would integrate with payment gateways like Stripe or PayPal using their APIs, but the data flow and status tracking are production-ready.

---

**Demo Duration: ~30-35 minutes**  
**Recommended Practice: 2-3 times before presentation**

Good luck with your demo! 🎓🎉
