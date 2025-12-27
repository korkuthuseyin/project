#!/bin/bash

# Event Ticketing System - Stop Script
# This script stops all services

echo "🛑 Stopping Event Ticketing System..."
echo "======================================="
echo ""

# Stop PostgreSQL
echo "🐘 Stopping PostgreSQL database..."
docker-compose down

echo ""
echo "✅ All services stopped"
echo ""
echo "To start again, run: ./start.sh"
