#!/bin/bash

# TURL Quick Start Script

echo "🚀 Starting TURL - Tiny URL Service"
echo "=================================="

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi

# Check if Docker Compose is available
if ! command -v docker-compose > /dev/null 2>&1; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose and try again."
    exit 1
fi

echo "✅ Docker and Docker Compose are available"

# Create data directory if it doesn't exist
mkdir -p data/mongodb/init

# Build and start services
echo "🔨 Building Docker images..."
docker-compose build

echo "🚀 Starting services..."
docker-compose up -d

# Wait for services to be healthy
echo "⏳ Waiting for services to start..."
sleep 10

# Check service health
echo "🔍 Checking service health..."

# Check API health
if curl -s http://localhost:8080/health > /dev/null; then
    echo "✅ API service is healthy"
else
    echo "⚠️  API service is not responding yet"
fi

# Check web interface
if curl -s http://localhost:8080/ > /dev/null; then
    echo "✅ Web interface is accessible"
else
    echo "⚠️  Web interface is not accessible yet"
fi

echo ""
echo "🎉 TURL is now running!"
echo ""
echo "📱 Web Interface: http://localhost:8080"
echo "📚 API Documentation: http://localhost:8080/docs"
echo "🔧 API Health Check: http://localhost:8080/health"
echo ""
echo "📋 Useful commands:"
echo "  View logs:     docker-compose logs -f"
echo "  Stop services: docker-compose down"
echo "  Restart:       docker-compose restart"
echo ""
echo "🔗 Try creating a short URL at http://localhost:8080"
