# TURL Makefile

.PHONY: help build up down logs clean restart status health test

# Default target
help: ## Show this help message
	@echo "TURL - Tiny URL Service"
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

# Docker commands
build: ## Build all Docker images
	docker-compose build

up: ## Start all services
	docker-compose up -d

down: ## Stop all services
	docker-compose down

restart: ## Restart all services
	docker-compose restart

logs: ## Show logs for all services
	docker-compose logs -f

logs-api: ## Show API logs
	docker-compose logs -f api

logs-nginx: ## Show Nginx logs
	docker-compose logs -f nginx

logs-mongodb: ## Show MongoDB logs
	docker-compose logs -f mongodb

# Status and health
status: ## Show status of all services
	docker-compose ps

health: ## Check health of all services
	@echo "Checking service health..."
	@echo "API Health:"
	@curl -s http://localhost:8080/health | jq . || echo "API not responding"
	@echo "\nNginx Health:"
	@curl -s -I http://localhost:8080/ | head -1 || echo "Nginx not responding"

# Development
dev-api: ## Run API in development mode
	cd api && python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000

dev-web: ## Run web server in development mode
	cd web && python -m http.server 3000

# Database
db-shell: ## Connect to MongoDB shell
	docker-compose exec mongodb mongosh

db-backup: ## Backup MongoDB database
	docker-compose exec mongodb mongodump --out /backup
	docker cp turl-mongodb:/backup ./backup

db-restore: ## Restore MongoDB database from backup
	docker cp ./backup turl-mongodb:/backup
	docker-compose exec mongodb mongorestore /backup

# Testing
test: ## Run tests
	@echo "Running tests..."
	@echo "API Tests:"
	@curl -s http://localhost:8080/health | jq . || echo "API health check failed"
	@echo "\nTesting URL creation:"
	@curl -s -X POST http://localhost:8080/api/urls \
		-H "Content-Type: application/json" \
		-d '{"original_url": "https://example.com"}' | jq . || echo "URL creation test failed"

# Cleanup
clean: ## Clean up containers, volumes, and images
	docker-compose down -v
	docker system prune -f
	docker volume prune -f

clean-all: ## Clean up everything including images
	docker-compose down -v --rmi all
	docker system prune -af
	docker volume prune -f

# Production
prod-build: ## Build production images
	docker-compose -f docker-compose.prod.yml build

prod-up: ## Start production services
	docker-compose -f docker-compose.prod.yml up -d

prod-down: ## Stop production services
	docker-compose -f docker-compose.prod.yml down

# Monitoring
monitor: ## Show resource usage
	docker stats

# Quick start
start: build up health ## Build, start, and check health
	@echo "TURL is running at http://localhost:8080"
	@echo "API docs at http://localhost:8080/docs"
