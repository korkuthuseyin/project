# Quick Reference Guide

## 🚀 Start the System
```bash
./start.sh
```
Open browser: http://localhost:8000/docs

## 🔑 Login Credentials
| Role | Email | Password |
|------|-------|----------|
| Admin | admin@ticketing.com | admin123 |
| Organizer | organizer1@concerts.com | password123 |
| Customer | customer1@example.com | password123 |

## 🎯 Common Tasks

### As Customer
1. **Browse events**: GET `/api/events/`
2. **Check seats**: GET `/api/analytics/event/1/seat-availability`
3. **Book tickets**: POST `/api/bookings/` with `{"event_id": 1, "seat_ids": [1,2,3]}`
4. **Pay**: POST `/api/payments/` with `{"booking_id": 1, "payment_method": "credit_card"}`
5. **Review**: POST `/api/reviews/` with `{"event_id": 1, "rating": 5, "comment": "Great!"}`

### As Organizer
1. **Create event**: POST `/api/events/` 
2. **View my events**: GET `/api/events/organizer/my-events`
3. **Sales report**: GET `/api/analytics/event/1/sales`
4. **All sales**: GET `/api/analytics/organizer/my-sales`

### As Admin
1. **Create venue**: POST `/api/venues/`
2. **Add seats**: POST `/api/venues/1/seats/bulk`
3. **List users**: GET `/api/users/`

## 📁 File Locations
- **API Code**: `/app/`
- **Database**: `/database/`
- **Docs**: `/docs/`
- **Config**: `/.env`, `/docker-compose.yml`

## 🛠️ Useful Commands
```bash
# Start
./start.sh

# Stop
./stop.sh

# Reset database
./reset.sh

# Manual start
docker-compose up -d
uvicorn app.main:app --reload

# Access database
docker exec -it ticketing_postgres psql -U ticketing_user -d ticketing_db
```

## 📚 Documentation Files
1. **README.md** - Setup & overview
2. **PROJECT_DOCUMENTATION.md** - Technical details
3. **API_TESTING_GUIDE.md** - Testing examples
4. **DEMO_SCRIPT.md** - Presentation guide
5. **SUBMISSION_CHECKLIST.md** - Final checklist

## 🔗 Important URLs
- API: http://localhost:8000
- Swagger: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health: http://localhost:8000/health

## 💡 Tips
- Use Swagger UI for easy testing
- Click "Authorize" after login
- Sample data is pre-loaded
- Check logs for errors
- All endpoints documented in Swagger

## 🐛 Troubleshooting
- **DB Error**: Run `docker-compose restart`
- **Port in use**: Change port in `uvicorn` command
- **Module not found**: Run `pip install -r requirements.txt`
- **401 Error**: Token expired, login again

---
Created: December 24, 2025
