#!/bin/bash

# Event Ticketing System - Reset Script
# This script completely resets the database and starts fresh

echo "⚠️  Event Ticketing System - Database Reset"
echo "==========================================="
echo ""
echo "This will DELETE ALL DATA and reset the database!"
echo ""
read -p "Are you sure you want to continue? (yes/no): " confirm

if [ "$confirm" != "yes" ]; then
    echo "❌ Reset cancelled"
    exit 0
fi

echo ""
echo "🗑️  Stopping services and removing data..."
docker-compose down -v

echo ""
echo "🐘 Starting fresh PostgreSQL database..."
docker-compose up -d

echo "⏳ Waiting for database to be ready..."
sleep 5

until docker exec ticketing_postgres pg_isready -U ticketing_user -d ticketing_db > /dev/null 2>&1
do
    echo "   Waiting for database connection..."
    sleep 2
done

echo "✅ Database is ready"
echo ""

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

echo "🌱 Seeding database with sample data..."
python database/seed.py

echo ""
echo "==========================================="
echo "✅ Database reset complete!"
echo "==========================================="
echo ""
echo "To start the API server, run: ./start.sh"
