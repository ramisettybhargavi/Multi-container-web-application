#!/bin/bash

set -e

echo "🚀 Setting up DevOps Multi-Container Web Stack (Python FastAPI)"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    print_error "Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Create environment file if it doesn't exist
if [ ! -f .env ]; then
    print_status "Creating environment file..."
    cp .env.example .env
    print_warning "Please review and update the .env file with your configurations"
fi

# Create necessary directories
print_status "Creating necessary directories..."
mkdir -p logs/backend
mkdir -p logs/nginx
mkdir -p scripts/backups
mkdir -p monitoring/grafana/dashboards
mkdir -p nginx/ssl

# Build and start services
print_status "Building Docker images..."
docker-compose build

print_status "Starting services..."
docker-compose up -d

# Wait for services to be healthy
print_status "Waiting for services to be ready..."
sleep 30

# Check service health
print_status "Checking service health..."

services=("frontend" "backend" "mongo" "redis" "prometheus" "grafana")
failed_services=()

for service in "${services[@]}"; do
    if docker-compose ps | grep -q "${service}.*healthy\|${service}.*Up"; then
        print_status "✅ $service is running"
    else
        print_error "❌ $service failed to start"
        failed_services+=("$service")
    fi
done

# Display service URLs
if [ ${#failed_services[@]} -eq 0 ]; then
    print_status "🎉 All services are running successfully!"
    echo ""
    echo "📊 Service URLs:"
    echo "   Frontend:    http://localhost:8080"
    echo "   Backend API: http://localhost:3001"
    echo "   API Docs:    http://localhost:3001/api/docs"
    echo "   Interactive: http://localhost:3001/api/redoc"
    echo "   Prometheus:  http://localhost:9090"
    echo "   Grafana:     http://localhost:3000 (admin/admin123)"
    echo "   Health:      http://localhost:3001/api/health"
    echo "   Metrics:     http://localhost:3001/metrics"
    echo ""
    print_status "🔧 Useful commands:"
    echo "   View logs:     docker-compose logs -f [service_name]"
    echo "   Stop all:      docker-compose down"
    echo "   Restart:       docker-compose restart [service_name]"
    echo "   Scale backend: docker-compose up -d --scale backend=3"
    echo "   Run tests:     make test"
else
    print_error "Some services failed to start: ${failed_services[*]}"
    echo "Check logs with: docker-compose logs [service_name]"
    exit 1
fi

# Run initial tests
print_status "Running initial health checks..."
if curl -f http://localhost:3001/api/health > /dev/null 2>&1; then
    print_status "✅ Backend health check passed"
else
    print_warning "⚠️  Backend health check failed - service may still be starting"
fi

if curl -f http://localhost:8080 > /dev/null 2>&1; then
    print_status "✅ Frontend health check passed"
else
    print_warning "⚠️  Frontend health check failed - service may still be starting"
fi

print_status "🚀 Setup complete! Your Python FastAPI application is ready for development and testing."