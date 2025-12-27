# Entity-Relationship Diagram Description

## Overview

The Event Ticketing System database is designed using standard Chen notation ER modeling principles. The model consists of nine core entities that collectively support the complete operational requirements of an event ticketing platform.

## Entities

### 1. User
**Purpose**: Stores all system users regardless of their role

**Attributes**:
- `user_id` (PK): Unique identifier
- `email`: Unique email address for login
- `password_hash`: Encrypted password
- `first_name`: User's first name
- `last_name`: User's last name
- `phone`: Contact number (optional)
- `role`: User role (customer, organizer, admin)
- `created_at`: Account creation timestamp
- `updated_at`: Last update timestamp

**Constraints**:
- Email must be unique
- Role must be one of: 'customer', 'organizer', 'admin'

### 2. Organizer
**Purpose**: Extended profile for users with organizer role

**Attributes**:
- `organizer_id` (PK): Unique identifier
- `user_id` (FK): References User
- `organization_name`: Name of the organizing company/entity
- `description`: Organization description
- `website`: Organization website URL
- `created_at`: Profile creation timestamp

**Relationships**:
- Linked 1:1 with User (one user can have one organizer profile)
- Creates Events (1:N)

### 3. Venue
**Purpose**: Physical locations where events take place

**Attributes**:
- `venue_id` (PK): Unique identifier
- `name`: Venue name
- `address`: Full street address
- `city`: City location
- `country`: Country location
- `capacity`: Total seating capacity
- `description`: Venue description
- `created_at`: Record creation timestamp

**Relationships**:
- Contains Seats (1:N)
- Hosts Events (1:N)

**Constraints**:
- Capacity must be greater than 0

### 4. Seat
**Purpose**: Individual seats within each venue

**Attributes**:
- `seat_id` (PK): Unique identifier
- `venue_id` (FK): References Venue
- `row_number`: Row identifier (e.g., 'A', '1', 'VIP')
- `seat_number`: Seat number within the row
- `seat_type`: Type of seat (standard, vip, premium, balcony)

**Relationships**:
- Belongs to Venue (N:1)
- Referenced by Tickets (1:N across different events)

**Constraints**:
- Unique constraint on (venue_id, row_number, seat_number)
- Seat type must be one of: 'standard', 'vip', 'premium', 'balcony'

### 5. Event
**Purpose**: Events organized at venues

**Attributes**:
- `event_id` (PK): Unique identifier
- `organizer_id` (FK): References Organizer
- `venue_id` (FK): References Venue
- `title`: Event title
- `description`: Detailed description
- `event_type`: Type of event (concert, sports, theater, conference, other)
- `event_date`: Date and time of the event
- `duration_minutes`: Duration in minutes
- `base_price`: Base ticket price
- `status`: Event status (upcoming, ongoing, completed, cancelled)
- `created_at`: Record creation timestamp
- `updated_at`: Last update timestamp

**Relationships**:
- Created by Organizer (N:1)
- Takes place at Venue (N:1)
- Has Bookings (1:N)
- Generates Tickets (1:N)
- Has Reviews (1:N)

**Constraints**:
- Event type must be one of: 'concert', 'sports', 'theater', 'conference', 'other'
- Status must be one of: 'upcoming', 'ongoing', 'completed', 'cancelled'
- Base price must be >= 0

### 6. Booking
**Purpose**: User bookings for events

**Attributes**:
- `booking_id` (PK): Unique identifier
- `user_id` (FK): References User
- `event_id` (FK): References Event
- `booking_date`: Timestamp when booking was made
- `total_amount`: Total cost of the booking
- `status`: Booking status (pending, confirmed, cancelled, refunded)
- `created_at`: Record creation timestamp

**Relationships**:
- Made by User (N:1)
- For Event (N:1)
- Has Payment (1:1)
- Contains Tickets (1:N)

**Constraints**:
- Status must be one of: 'pending', 'confirmed', 'cancelled', 'refunded'
- Total amount must be >= 0

### 7. Payment
**Purpose**: Payment records for bookings

**Attributes**:
- `payment_id` (PK): Unique identifier
- `booking_id` (FK): References Booking (unique)
- `payment_method`: Method of payment
- `payment_status`: Payment status
- `transaction_id`: External transaction reference
- `payment_date`: Timestamp of payment
- `amount`: Payment amount

**Relationships**:
- Linked to Booking (1:1 - one payment per booking)

**Constraints**:
- Payment method must be one of: 'credit_card', 'debit_card', 'paypal', 'bank_transfer'
- Payment status must be one of: 'pending', 'completed', 'failed', 'refunded'
- Amount must be >= 0
- Booking_id is unique (enforces 1:1 relationship)

### 8. Ticket
**Purpose**: Individual tickets for specific seats at events

**Attributes**:
- `ticket_id` (PK): Unique identifier
- `booking_id` (FK): References Booking
- `event_id` (FK): References Event
- `seat_id` (FK): References Seat
- `price`: Ticket price
- `ticket_code`: Unique ticket code for validation
- `status`: Ticket status (valid, used, cancelled)
- `created_at`: Record creation timestamp

**Relationships**:
- Part of Booking (N:1)
- For Event (N:1)
- Assigned to Seat (N:1)

**Constraints**:
- Unique constraint on (event_id, seat_id) - **CRITICAL for preventing double bookings**
- Status must be one of: 'valid', 'used', 'cancelled'
- Price must be >= 0
- Ticket code must be unique

### 9. Review
**Purpose**: User reviews and ratings for events

**Attributes**:
- `review_id` (PK): Unique identifier
- `user_id` (FK): References User
- `event_id` (FK): References Event
- `rating`: Rating from 1 to 5
- `comment`: Review text (optional)
- `review_date`: Timestamp of review

**Relationships**:
- Written by User (N:1)
- About Event (N:1)

**Constraints**:
- Rating must be between 1 and 5 (inclusive)
- Unique constraint on (user_id, event_id) - one review per user per event

## Key Relationships

### Primary Relationships

1. **Organizer Creates Events** (1:N)
   - One organizer can create multiple events
   - Each event belongs to exactly one organizer
   - Relationship: CREATES
   - Cardinality: 1:N

2. **Event Takes Place at Venue** (N:1)
   - Multiple events can be held at the same venue
   - Each event is held at exactly one venue
   - Relationship: TAKES_PLACE_AT
   - Cardinality: N:1

3. **Venue Contains Seats** (1:N)
   - One venue has many seats
   - Each seat belongs to exactly one venue
   - Relationship: CONTAINS
   - Cardinality: 1:N

4. **Event Generates Tickets** (1:N)
   - One event has many tickets
   - Each ticket is for exactly one event
   - Relationship: GENERATES
   - Cardinality: 1:N

5. **Ticket Assigned to Seat** (N:1 per event)
   - Many tickets can reference the same seat (across different events)
   - Each ticket is assigned to exactly one seat
   - **Important**: Unique constraint (event_id, seat_id) ensures one ticket per seat per event
   - Relationship: ASSIGNED_TO
   - Cardinality: N:1 (with uniqueness constraint)

6. **User Makes Bookings** (1:N)
   - One user can make multiple bookings
   - Each booking is made by exactly one user
   - Relationship: MAKES
   - Cardinality: 1:N

7. **Booking Linked to Payment** (1:1)
   - One booking has exactly one payment
   - One payment is for exactly one booking
   - Relationship: PAID_BY
   - Cardinality: 1:1

8. **Booking Contains Tickets** (1:N)
   - One booking can contain multiple tickets
   - Each ticket belongs to exactly one booking
   - Relationship: CONTAINS
   - Cardinality: 1:N

9. **User Writes Reviews** (1:N)
   - One user can write multiple reviews
   - Each review is written by exactly one user
   - Relationship: WRITES
   - Cardinality: 1:N

10. **Event Has Reviews** (1:N)
    - One event can have multiple reviews
    - Each review is about exactly one event
    - Relationship: HAS
    - Cardinality: 1:N

## Critical Design Decisions

### 1. Double-Booking Prevention
- Implemented through UNIQUE constraint on (event_id, seat_id) in Ticket table
- This ensures that for any given event, each seat can only have one valid ticket
- Database-level enforcement provides data integrity guarantee

### 2. User Roles
- Single User table with role attribute instead of separate tables
- Simplifies authentication and authorization
- Organizer table provides extended profile for users with organizer role

### 3. Booking-Payment Separation
- Booking and Payment are separate entities with 1:1 relationship
- Allows bookings to exist in "pending" state before payment
- Facilitates payment retry scenarios
- Tracks payment history independently

### 4. Ticket Generation
- Tickets are created as part of booking process
- Each ticket has unique code for validation
- Ticket price stored to capture actual paid price (may differ from base_price)

### 5. Event Status Management
- Events have status field (upcoming, ongoing, completed, cancelled)
- Enables time-based business logic
- Prevents bookings for non-bookable events

## Referential Integrity

### Cascade Deletes
- User deleted → Organizer, Bookings, Reviews deleted
- Organizer deleted → Events deleted
- Venue deleted → Seats deleted
- Booking deleted → Tickets, Payment deleted
- Event deleted → Reviews deleted

### Restrict Deletes
- Venue cannot be deleted if Events reference it
- Event cannot be deleted if Bookings reference it
- Seat cannot be deleted if Tickets reference it

## Indexes

Performance indexes on:
- User.email (login queries)
- Event.event_date (chronological queries)
- Event.event_type (filtering)
- Event.organizer_id (organizer's events)
- Booking.user_id (user's bookings)
- Ticket.event_id (event tickets)
- Review.event_id (event reviews)

## Normalization

The database follows Third Normal Form (3NF):
- All non-key attributes depend on the primary key
- No transitive dependencies
- No repeating groups
- Organizer separated from User to avoid NULL values for non-organizers

## Data Integrity Features

1. **Check Constraints**: Enforce valid enum values and ranges
2. **Foreign Key Constraints**: Maintain referential integrity
3. **Unique Constraints**: Prevent duplicates where required
4. **Not Null Constraints**: Ensure required data is present
5. **Triggers**: Update timestamps automatically

## Visual Representation

```
USER ────────┐
  │          │
  │ 1:1      │ 1:N
  │          │
ORGANIZER    BOOKING ──1:1── PAYMENT
  │            │
  │ 1:N        │ 1:N
  │            │
EVENT ────────┤
  │            │
  │ N:1        │
  │            │
VENUE         TICKET
  │            │ │
  │ 1:N        │ │
  │            │ │ N:1
SEAT ─────────┘ │
                │
USER ───────────┘ (1:N Reviews)
  │
  └────────────> REVIEW <────── EVENT
                  (N:1)          (1:N)
```

## Summary

This ER model provides a robust foundation for an event ticketing system with:
- Clear separation of concerns
- Strong data integrity guarantees
- Prevention of double bookings
- Support for multiple user roles
- Comprehensive relationship tracking
- Scalable design for future enhancements

The design prioritizes data consistency, referential integrity, and business rule enforcement at the database level, ensuring system reliability and correctness.
