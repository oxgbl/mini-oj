#!/bin/bash
set -e

echo "=== Mini OJ Dev Setup ==="

# Check prerequisites
command -v docker >/dev/null 2>&1 || { echo "Docker is required. Install Docker Desktop first."; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "Python 3.11+ is required."; exit 1; }

# Start database services
echo "Starting PostgreSQL and Redis..."
docker compose up -d postgres redis

# Wait for services
echo "Waiting for services to be ready..."
sleep 5

# Install backend dependencies
echo "Installing backend dependencies..."
cd backend
pip install -e ".[dev]"
cd ..

# Run migrations
echo "Running database migrations..."
cd backend
alembic revision --autogenerate -m "initial"
alembic upgrade head
cd ..

# Seed data
echo "Seeding sample data..."
cd backend
python -m scripts.seed_problems
cd ..

# Build judge sandbox
echo "Building judge sandbox image..."
docker build -t mini-oj-judge:latest ./judge-sandbox

# Install frontend dependencies
echo "Installing frontend dependencies..."
cd frontend
npm install
cd ..

echo ""
echo "=== Setup complete! ==="
echo "Start backend:  cd backend && uvicorn app.main:app --reload"
echo "Start frontend: cd frontend && npm run dev"
echo "Start judge:    cd backend && celery -A app.tasks.celery_app worker -Q judge --concurrency=4"
