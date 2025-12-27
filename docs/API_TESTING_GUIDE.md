# API Testing Guide

This guide provides comprehensive examples for testing all API endpoints of the Event Ticketing System.

## Setup

1. Start the system:
   ```bash
   ./start.sh
   ```

2. The API will be available at: `http://localhost:8000`

3. Interactive documentation: `http://localhost:8000/docs`

## Environment Setup

```bash
export API_BASE="http://localhost:8000"
export TOKEN=""  # Will be set after login
```

## 1. Authentication & User Management

### 1.1 Register a New Customer

```bash
curl -X POST "${API_BASE}/api/users/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "newuser@example.com",
    "password": "securepass123",
    "first_name": "John",
    "last_name": "Doe",
    "phone": "+1234567890",
    "role": "customer"
  }'
```

### 1.2 Login

```bash
curl -X POST "${API_BASE}/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=customer1@example.com&password=password123"
```

**Save the token:**
```bash
export TOKEN="<paste_access_token_here>"
```

### 1.3 Get Current User Info

```bash
curl -X GET "${API_BASE}/api/users/me" \
  -H "Authorization: Bearer ${TOKEN}"
```

### 1.4 Update User Profile

```bash
curl -X PUT "${API_BASE}/api/users/me" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Johnny",
    "phone": "+9876543210"
  }'
```

## 2. Organizer Operations

### 2.1 Login as Organizer

```bash
curl -X POST "${API_BASE}/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=organizer1@concerts.com&password=password123"
```

### 2.2 Get Organizer Profile

```bash
curl -X GET "${API_BASE}/api/users/organizer/me" \
  -H "Authorization: Bearer ${TOKEN}"
```

### 2.3 Create an Event

```bash
curl -X POST "${API_BASE}/api/events/" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Summer Music Festival",
    "description": "An amazing outdoor concert featuring local artists",
    "event_type": "concert",
    "event_date": "2025-07-15T19:00:00",
    "duration_minutes": 240,
    "base_price": 65.00,
    "venue_id": 1
  }'
```

### 2.4 View My Events

```bash
curl -X GET "${API_BASE}/api/events/organizer/my-events" \
  -H "Authorization: Bearer ${TOKEN}"
```

### 2.5 Update an Event

```bash
curl -X PUT "${API_BASE}/api/events/1" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "base_price": 80.00,
    "status": "upcoming"
  }'
```

### 2.6 Get Sales Report

```bash
curl -X GET "${API_BASE}/api/analytics/event/1/sales" \
  -H "Authorization: Bearer ${TOKEN}"
```

### 2.7 Get All My Sales

```bash
curl -X GET "${API_BASE}/api/analytics/organizer/my-sales" \
  -H "Authorization: Bearer ${TOKEN}"
```

## 3. Event Discovery (No Auth Required)

### 3.1 List All Events

```bash
curl -X GET "${API_BASE}/api/events/"
```

### 3.2 Filter Events by Type

```bash
# Get only concerts
curl -X GET "${API_BASE}/api/events/?event_type=concert"

# Get only sports events
curl -X GET "${API_BASE}/api/events/?event_type=sports"
```

### 3.3 Get Event Details

```bash
curl -X GET "${API_BASE}/api/events/1"
```

### 3.4 Get Popular Events

```bash
curl -X GET "${API_BASE}/api/analytics/popular-events?limit=5"
```

### 3.5 Check Seat Availability

```bash
curl -X GET "${API_BASE}/api/analytics/event/1/seat-availability"
```

## 4. Venue Management (Admin Only)

### 4.1 Login as Admin

```bash
curl -X POST "${API_BASE}/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@ticketing.com&password=admin123"
```

### 4.2 Create a Venue

```bash
curl -X POST "${API_BASE}/api/venues/" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Downtown Arena",
    "address": "456 Main Street",
    "city": "San Francisco",
    "country": "USA",
    "capacity": 120,
    "description": "Modern indoor arena"
  }'
```

### 4.3 Add Seats to Venue

```bash
# Add a single seat
curl -X POST "${API_BASE}/api/venues/1/seats" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "venue_id": 1,
    "row_number": "F",
    "seat_number": "1",
    "seat_type": "standard"
  }'
```

### 4.4 Add Multiple Seats

```bash
curl -X POST "${API_BASE}/api/venues/1/seats/bulk" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '[
    {
      "venue_id": 1,
      "row_number": "F",
      "seat_number": "2",
      "seat_type": "standard"
    },
    {
      "venue_id": 1,
      "row_number": "F",
      "seat_number": "3",
      "seat_type": "standard"
    }
  ]'
```

### 4.5 List Venue Seats

```bash
curl -X GET "${API_BASE}/api/venues/1/seats"
```

## 5. Booking Tickets

### 5.1 Login as Customer

```bash
curl -X POST "${API_BASE}/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=customer1@example.com&password=password123"
```

### 5.2 Create a Booking

```bash
curl -X POST "${API_BASE}/api/bookings/" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "event_id": 1,
    "seat_ids": [1, 2, 3]
  }'
```

**Response includes booking_id - save it!**

### 5.3 View My Bookings

```bash
curl -X GET "${API_BASE}/api/bookings/" \
  -H "Authorization: Bearer ${TOKEN}"
```

### 5.4 Get Booking Details

```bash
curl -X GET "${API_BASE}/api/bookings/1" \
  -H "Authorization: Bearer ${TOKEN}"
```

### 5.5 Get Booking Tickets

```bash
curl -X GET "${API_BASE}/api/bookings/1/tickets" \
  -H "Authorization: Bearer ${TOKEN}"
```

### 5.6 Test Double-Booking Prevention

Try to book the same seats again:
```bash
curl -X POST "${API_BASE}/api/bookings/" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "event_id": 1,
    "seat_ids": [1, 2]
  }'
```

**Expected:** 400 Bad Request with message about already booked seats

## 6. Payment Processing

### 6.1 Process Payment for Booking

```bash
curl -X POST "${API_BASE}/api/payments/" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "booking_id": 1,
    "payment_method": "credit_card",
    "transaction_id": "TXN123456"
  }'
```

### 6.2 View My Payments

```bash
curl -X GET "${API_BASE}/api/payments/" \
  -H "Authorization: Bearer ${TOKEN}"
```

### 6.3 Get Payment Details

```bash
curl -X GET "${API_BASE}/api/payments/1" \
  -H "Authorization: Bearer ${TOKEN}"
```

### 6.4 Get Payment by Booking

```bash
curl -X GET "${API_BASE}/api/payments/booking/1" \
  -H "Authorization: Bearer ${TOKEN}"
```

## 7. Reviews

### 7.1 Write a Review

**Note:** You can only review events you have attended (confirmed booking)

```bash
curl -X POST "${API_BASE}/api/reviews/" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "event_id": 1,
    "rating": 5,
    "comment": "Absolutely amazing concert! The sound quality was perfect and the atmosphere was electric!"
  }'
```

### 7.2 Get Reviews for an Event

```bash
curl -X GET "${API_BASE}/api/reviews/event/1"
```

### 7.3 Get My Reviews

```bash
curl -X GET "${API_BASE}/api/reviews/my-reviews" \
  -H "Authorization: Bearer ${TOKEN}"
```

### 7.4 Update a Review

```bash
curl -X PUT "${API_BASE}/api/reviews/1" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "rating": 4,
    "comment": "Great concert, but the parking was difficult."
  }'
```

### 7.5 Delete a Review

```bash
curl -X DELETE "${API_BASE}/api/reviews/1" \
  -H "Authorization: Bearer ${TOKEN}"
```

## 8. Analytics & Reports

### 8.1 Get User Booking Statistics

```bash
curl -X GET "${API_BASE}/api/analytics/user/booking-history" \
  -H "Authorization: Bearer ${TOKEN}"
```

### 8.2 Get Popular Events

```bash
curl -X GET "${API_BASE}/api/analytics/popular-events?limit=10"
```

## 9. Booking Cancellation

### 9.1 Cancel a Booking

```bash
curl -X POST "${API_BASE}/api/bookings/1/cancel" \
  -H "Authorization: Bearer ${TOKEN}"
```

## 10. Complete User Journey Example

Here's a complete flow from registration to review:

```bash
# 1. Register
curl -X POST "${API_BASE}/api/users/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "testuser@example.com",
    "password": "test123456",
    "first_name": "Test",
    "last_name": "User",
    "role": "customer"
  }'

# 2. Login
TOKEN=$(curl -X POST "${API_BASE}/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=testuser@example.com&password=test123456" \
  | jq -r '.access_token')

# 3. Browse events
curl -X GET "${API_BASE}/api/events/"

# 4. Check seat availability
curl -X GET "${API_BASE}/api/analytics/event/1/seat-availability"

# 5. Book tickets
BOOKING=$(curl -X POST "${API_BASE}/api/bookings/" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "event_id": 1,
    "seat_ids": [10, 11]
  }')

BOOKING_ID=$(echo $BOOKING | jq -r '.booking_id')

# 6. Process payment
curl -X POST "${API_BASE}/api/payments/" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d "{
    \"booking_id\": ${BOOKING_ID},
    \"payment_method\": \"credit_card\"
  }"

# 7. Get tickets
curl -X GET "${API_BASE}/api/bookings/${BOOKING_ID}/tickets" \
  -H "Authorization: Bearer ${TOKEN}"

# 8. Write review (after attending)
curl -X POST "${API_BASE}/api/reviews/" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "event_id": 1,
    "rating": 5,
    "comment": "Wonderful experience!"
  }'
```

## Testing Tips

1. **Use Swagger UI**: The easiest way to test is through http://localhost:8000/docs
2. **Save tokens**: Export tokens to environment variables for easier testing
3. **Check responses**: Always verify the response status and body
4. **Test error cases**: Try invalid inputs to test validation
5. **Test permissions**: Try accessing endpoints without proper authentication/authorization

## Common Issues

1. **401 Unauthorized**: Token expired or invalid - login again
2. **403 Forbidden**: Insufficient permissions - check user role
3. **404 Not Found**: Resource doesn't exist - verify IDs
4. **400 Bad Request**: Invalid input - check request body format

## Additional Tools

### Using jq for JSON parsing

```bash
# Extract specific field
curl -X GET "${API_BASE}/api/events/" | jq '.[0].title'

# Pretty print
curl -X GET "${API_BASE}/api/events/" | jq '.'

# Filter by field
curl -X GET "${API_BASE}/api/events/" | jq '.[] | select(.event_type == "concert")'
```

### Using Postman

1. Import the OpenAPI spec from http://localhost:8000/openapi.json
2. Set up environment variables for base URL and token
3. Create a collection for organized testing

---

For more information, see the main [README.md](../README.md) and [PROJECT_DOCUMENTATION.md](PROJECT_DOCUMENTATION.md).
