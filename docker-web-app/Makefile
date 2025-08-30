# Makefile for Python FastAPI DevOps Project
.PHONY: help setup build up down logs test clean backup restore

# Default target
help:
	@echo "Available commands:"
	@echo "  setup     - Initialize the project and start services"
	@echo "  build     - Build all Docker images"
	@echo "  up        - Start all services"
	@echo "  down      - Stop all services"
	@echo "  logs      - Show logs for all services"
	@echo "  test      - Run backend tests"
	@echo "  clean     - Clean up containers and images"
	@echo "  backup    - Backup database"
	@echo "  restore   - Restore database from backup"

setup:
	@echo "🚀 Setting up the Python FastAPI project..."
	chmod +x scripts/setup.sh
	./scripts/setup.sh

build:
	@echo "🔨 Building Docker images..."
	docker-compose build

up:
	@echo "⬆️  Starting services..."
	docker-compose up -d

down:
	@echo "⬇️  Stopping services..."
	docker-compose down

logs:
	@echo "📄 Showing logs..."
	docker-compose logs -f

logs-backend:
	@echo "📄 Showing backend logs..."
	docker-compose logs -f backend

logs-frontend:
	@echo "📄 Showing frontend logs..."
	docker-compose logs -f frontend

test:
	@echo "🧪 Running backend tests..."
	docker-compose exec backend python -m pytest tests/ -v
	@echo "🧪 Running frontend tests..."
	docker-compose exec frontend npm test -- --watchAll=false

clean:
	@echo "🧹 Cleaning up..."
	docker-compose down -v
	docker system prune -f

backup:
	@echo "💾 Creating database backup..."
	./scripts/backup.sh

restore:
	@echo "🔄 Restoring database..."
	./scripts/restore.sh

dev-backend:
	@echo "🔧 Starting backend in development mode..."
	cd backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

dev-frontend:
	@echo "🔧 Starting frontend in development mode..."
	cd frontend && npm start

health:
	@echo "🏥 Checking service health..."
	curl -f http://localhost:3001/api/health | python -m json.tool

metrics:
	@echo "📊 Checking metrics..."
	curl -f http://localhost:3001/metrics

scale-backend:
	@echo "📈 Scaling backend to 3 instances..."
	docker-compose up -d --scale backend=3

performance-test:
	@echo "⚡ Running performance tests..."
	./scripts/performance-test.sh

lint-backend:
	@echo "🔍 Linting backend code..."
	docker-compose exec backend python -m flake8 app/
	docker-compose exec backend python -m black --check app/

format-backend:
	@echo "✨ Formatting backend code..."
	docker-compose exec backend python -m black app/
	docker-compose exec backend python -m isort app/

install-dev:
	@echo "📦 Installing development dependencies..."
	cd backend && pip install -r requirements-dev.txt
	cd frontend && npm install