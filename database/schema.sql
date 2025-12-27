-- Event Ticketing System Database Schema
-- Based on the ER Diagram with entities: User, Organizer, Venue, Seat, Event, Ticket, Booking, Payment, Review

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Drop tables if they exist (for clean reinstall)
DROP TABLE IF EXISTS Review CASCADE;
DROP TABLE IF EXISTS Ticket CASCADE;
DROP TABLE IF EXISTS Payment CASCADE;
DROP TABLE IF EXISTS Booking CASCADE;
DROP TABLE IF EXISTS Event CASCADE;
DROP TABLE IF EXISTS Seat CASCADE;
DROP TABLE IF EXISTS Venue CASCADE;
DROP TABLE IF EXISTS Organizer CASCADE;
DROP TABLE IF EXISTS "User" CASCADE;

-- Create User Table
-- Stores all system users with different roles (customer, organizer, admin)
CREATE TABLE "User" (
    user_id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    phone VARCHAR(20),
    role VARCHAR(20) NOT NULL CHECK (role IN ('customer', 'organizer', 'admin')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create Organizer Table
-- Stores event organizer information (linked to User)
CREATE TABLE Organizer (
    organizer_id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL UNIQUE REFERENCES "User"(user_id) ON DELETE CASCADE,
    organization_name VARCHAR(255) NOT NULL,
    description TEXT,
    website VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create Venue Table
-- Stores venue information where events take place
CREATE TABLE Venue (
    venue_id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    address TEXT NOT NULL,
    city VARCHAR(100) NOT NULL,
    country VARCHAR(100) NOT NULL,
    capacity INTEGER NOT NULL CHECK (capacity > 0),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create Seat Table
-- Stores individual seats in each venue (1:N with Venue)
CREATE TABLE Seat (
    seat_id SERIAL PRIMARY KEY,
    venue_id INTEGER NOT NULL REFERENCES Venue(venue_id) ON DELETE CASCADE,
    row_number VARCHAR(10) NOT NULL,
    seat_number VARCHAR(10) NOT NULL,
    seat_type VARCHAR(50) DEFAULT 'standard' CHECK (seat_type IN ('standard', 'vip', 'premium', 'balcony')),
    UNIQUE(venue_id, row_number, seat_number)
);

-- Create Event Table
-- Stores events created by organizers at venues
CREATE TABLE Event (
    event_id SERIAL PRIMARY KEY,
    organizer_id INTEGER NOT NULL REFERENCES Organizer(organizer_id) ON DELETE CASCADE,
    venue_id INTEGER NOT NULL REFERENCES Venue(venue_id) ON DELETE RESTRICT,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    event_type VARCHAR(50) NOT NULL CHECK (event_type IN ('concert', 'sports', 'theater', 'conference', 'other')),
    event_date TIMESTAMP NOT NULL,
    duration_minutes INTEGER,
    base_price DECIMAL(10, 2) NOT NULL CHECK (base_price >= 0),
    status VARCHAR(20) DEFAULT 'upcoming' CHECK (status IN ('upcoming', 'ongoing', 'completed', 'cancelled')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create Booking Table
-- Stores booking information made by users
CREATE TABLE Booking (
    booking_id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES "User"(user_id) ON DELETE CASCADE,
    event_id INTEGER NOT NULL REFERENCES Event(event_id) ON DELETE RESTRICT,
    booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total_amount DECIMAL(10, 2) NOT NULL CHECK (total_amount >= 0),
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'confirmed', 'cancelled', 'refunded')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create Payment Table
-- Stores payment information for bookings (1:1 with Booking)
CREATE TABLE Payment (
    payment_id SERIAL PRIMARY KEY,
    booking_id INTEGER NOT NULL UNIQUE REFERENCES Booking(booking_id) ON DELETE CASCADE,
    payment_method VARCHAR(50) NOT NULL CHECK (payment_method IN ('credit_card', 'debit_card', 'paypal', 'bank_transfer')),
    payment_status VARCHAR(20) DEFAULT 'pending' CHECK (payment_status IN ('pending', 'completed', 'failed', 'refunded')),
    transaction_id VARCHAR(255),
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    amount DECIMAL(10, 2) NOT NULL CHECK (amount >= 0)
);

-- Create Ticket Table
-- Stores individual tickets assigned to seats for events
-- Each ticket is part of a booking and assigned to a specific seat (1:1 with Seat per Event)
CREATE TABLE Ticket (
    ticket_id SERIAL PRIMARY KEY,
    booking_id INTEGER NOT NULL REFERENCES Booking(booking_id) ON DELETE CASCADE,
    event_id INTEGER NOT NULL REFERENCES Event(event_id) ON DELETE RESTRICT,
    seat_id INTEGER NOT NULL REFERENCES Seat(seat_id) ON DELETE RESTRICT,
    price DECIMAL(10, 2) NOT NULL CHECK (price >= 0),
    ticket_code VARCHAR(50) UNIQUE NOT NULL,
    status VARCHAR(20) DEFAULT 'valid' CHECK (status IN ('valid', 'used', 'cancelled')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    -- Prevent double booking: one seat can only have one valid ticket per event
    UNIQUE(event_id, seat_id)
);

-- Create Review Table
-- Stores user reviews for events (Users write Reviews about Events - 1:N)
CREATE TABLE Review (
    review_id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES "User"(user_id) ON DELETE CASCADE,
    event_id INTEGER NOT NULL REFERENCES Event(event_id) ON DELETE CASCADE,
    rating INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
    comment TEXT,
    review_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    -- A user can only review an event once
    UNIQUE(user_id, event_id)
);

-- Create Indexes for better query performance
CREATE INDEX idx_user_email ON "User"(email);
CREATE INDEX idx_user_role ON "User"(role);
CREATE INDEX idx_event_date ON Event(event_date);
CREATE INDEX idx_event_type ON Event(event_type);
CREATE INDEX idx_event_organizer ON Event(organizer_id);
CREATE INDEX idx_event_venue ON Event(venue_id);
CREATE INDEX idx_booking_user ON Booking(user_id);
CREATE INDEX idx_booking_event ON Booking(event_id);
CREATE INDEX idx_ticket_event ON Ticket(event_id);
CREATE INDEX idx_ticket_seat ON Ticket(seat_id);
CREATE INDEX idx_seat_venue ON Seat(venue_id);
CREATE INDEX idx_review_event ON Review(event_id);
CREATE INDEX idx_review_user ON Review(user_id);

-- Create function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at
CREATE TRIGGER update_user_updated_at BEFORE UPDATE ON "User"
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_event_updated_at BEFORE UPDATE ON Event
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
