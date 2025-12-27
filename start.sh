#!/bin/bash

# Event Ticketing System - Start Script
# This script starts the entire system with one command

echo "🎫 Event Ticketing System - Startup Script"
echo "==========================================="
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker Desktop first."
    exit 1
fi

echo "✅ Docker is running"
echo ""

# Start PostgreSQL
echo "🐘 Starting PostgreSQL database..."
docker-compose up -d

# Wait for PostgreSQL to be ready
echo "⏳ Waiting for database to be ready..."
sleep 5

# Check if database is ready
until docker exec ticketing_postgres pg_isready -U ticketing_user -d ticketing_db > /dev/null 2>&1
do
    echo "   Waiting for database connection..."
    sleep 2
done

echo "✅ Database is ready"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install/update dependencies
echo "📥 Installing dependencies..."
pip install -q -r requirements.txt

echo "✅ Dependencies installed"
echo ""

# Check if database needs seeding
echo "🌱 Checking if database needs seeding..."
SEED_CHECK=$(docker exec ticketing_postgres psql -U ticketing_user -d ticketing_db -t -c "SELECT COUNT(*) FROM \"User\";")

if [ "$SEED_CHECK" -eq "0" ]; then
    echo "🌱 Seeding database with sample data..."
    python database/seed.py
    echo "✅ Database seeded"
else
    echo "✅ Database already contains data (skip seeding)"
fi

echo ""
echo "==========================================="
echo "🚀 Starting FastAPI server..."
echo "==========================================="
echo ""
echo "📖 API Documentation will be available at:"
echo "   • Swagger UI: http://localhost:8000/docs"
echo "   • ReDoc:      http://localhost:8000/redoc"
echo ""
echo "🔑 Sample credentials:"
echo "   • Admin:      admin@ticketing.com / admin123"
echo "   • Organizer:  organizer1@concerts.com / password123"
echo "   • Customer:   customer1@example.com / password123"
echo ""
echo "Press Ctrl+C to stop the server"
echo "==========================================="
echo ""

# Start the server
uvicorn app.main:app --reload
