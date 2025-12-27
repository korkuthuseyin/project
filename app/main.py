from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import users, auth, events, venues, bookings, payments, reviews, analytics
from app.database import engine, Base

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Event Ticketing System API",
    description="""
    A comprehensive event ticketing system API for managing concerts, sports games, and theater shows.
    
    ## Features
    * **User Management**: Register, login, and manage user profiles with role-based access
    * **Event Management**: Create and manage events (organizers only)
    * **Venue & Seat Management**: Manage venues and seating arrangements
    * **Ticket Booking**: Book tickets with double-booking prevention
    * **Payment Processing**: Handle payments for bookings
    * **Review System**: Users can review attended events
    * **Analytics**: Get insights on popular events, sales reports, and seat availability
    
    ## User Roles
    * **Customer**: Can browse events, book tickets, write reviews
    * **Organizer**: Can create and manage events, view sales reports
    * **Admin**: Full system access and management
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(events.router, prefix="/api/events", tags=["Events"])
app.include_router(venues.router, prefix="/api/venues", tags=["Venues"])
app.include_router(bookings.router, prefix="/api/bookings", tags=["Bookings"])
app.include_router(payments.router, prefix="/api/payments", tags=["Payments"])
app.include_router(reviews.router, prefix="/api/reviews", tags=["Reviews"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics"])


@app.get("/", tags=["Root"])
def read_root():
    """Welcome endpoint"""
    return {
        "message": "Welcome to Event Ticketing System API",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health", tags=["Health"])
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}
