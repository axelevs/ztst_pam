.PHONY: help install start stop restart build logs clean test lint format init create-admin shell-backend shell-db

# Default target
.DEFAULT_GOAL := help

# Colors for output
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[1;33m
NC := \033[0m # No Color

##@ General

help: ## Показать эту справку
	@echo "$(BLUE)PAM System - Makefile Commands$(NC)"
	@echo ""
	@awk 'BEGIN {FS = ":.*##"; printf "\nUsage:\n  make $(GREEN)<target>$(NC)\n"} /^[a-zA-Z_-]+:.*?##/ { printf "  $(GREEN)%-20s$(NC) %s\n", $$1, $$2 } /^##@/ { printf "\n$(BLUE)%s$(NC)\n", substr($$0, 5) } ' $(MAKEFILE_LIST)

##@ Installation

install: ## Полная автоматическая установка
	@echo "$(BLUE)Starting installation...$(NC)"
	@chmod +x install.sh
	@./install.sh

init: ## Инициализация проекта (генерация ключей, .env)
	@echo "$(BLUE)Initializing project...$(NC)"
	@cd backend && cp .env.example .env
	@echo "$(GREEN)Generating SECRET_KEY...$(NC)"
	@python3 -c "import secrets; print('SECRET_KEY=' + secrets.token_urlsafe(64))" >> backend/.env.tmp
	@echo "$(GREEN)Generating JWT_SECRET_KEY...$(NC)"
	@python3 -c "import secrets; print('JWT_SECRET_KEY=' + secrets.token_urlsafe(64))" >> backend/.env.tmp
	@echo "$(GREEN)Generating CREDENTIAL_ENCRYPTION_KEY...$(NC)"
	@python3 -c "from cryptography.fernet import Fernet; print('CREDENTIAL_ENCRYPTION_KEY=' + Fernet.generate_key().decode())" >> backend/.env.tmp
	@cat backend/.env.tmp >> backend/.env
	@rm backend/.env.tmp
	@echo "$(GREEN).env file created with generated keys$(NC)"

##@ Docker Operations

build: ## Собрать Docker images
	@echo "$(BLUE)Building Docker images...$(NC)"
	@cd docker && docker-compose build

start: ## Запустить все сервисы
	@echo "$(BLUE)Starting services...$(NC)"
	@cd docker && docker-compose up -d
	@echo "$(GREEN)Services started!$(NC)"
	@$(MAKE) status

stop: ## Остановить все сервисы
	@echo "$(YELLOW)Stopping services...$(NC)"
	@cd docker && docker-compose down
	@echo "$(GREEN)Services stopped$(NC)"

restart: ## Перезапустить все сервисы
	@echo "$(BLUE)Restarting services...$(NC)"
	@cd docker && docker-compose restart
	@echo "$(GREEN)Services restarted$(NC)"

status: ## Показать статус сервисов
	@echo "$(BLUE)Services status:$(NC)"
	@cd docker && docker-compose ps

logs: ## Показать логи всех сервисов
	@cd docker && docker-compose logs -f

logs-backend: ## Показать логи backend
	@cd docker && docker-compose logs -f backend

logs-db: ## Показать логи PostgreSQL
	@cd docker && docker-compose logs -f postgres

logs-redis: ## Показать логи Redis
	@cd docker && docker-compose logs -f redis

##@ Database

db-migrate: ## Запустить миграции базы данных
	@echo "$(BLUE)Running database migrations...$(NC)"
	@cd docker && docker-compose exec backend alembic upgrade head
	@echo "$(GREEN)Migrations completed$(NC)"

db-reset: ## Сбросить базу данных (ОСТОРОЖНО!)
	@echo "$(YELLOW)WARNING: This will delete all data!$(NC)"
	@read -p "Are you sure? [y/N] " -n 1 -r; \
	echo; \
	if [ "$$REPLY" = "y" ] || [ "$$REPLY" = "Y" ]; then \
		cd docker && docker-compose exec postgres psql -U pam_user -d pam_db -c "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"; \
		echo "$(GREEN)Database reset$(NC)"; \
	fi

db-shell: ## Подключиться к PostgreSQL shell
	@cd docker && docker-compose exec postgres psql -U pam_user -d pam_db

redis-shell: ## Подключиться к Redis CLI
	@cd docker && docker-compose exec redis redis-cli

##@ Development

shell-backend: ## Открыть shell в backend контейнере
	@cd docker && docker-compose exec backend /bin/bash

shell-db: ## Открыть shell в PostgreSQL контейнере
	@cd docker && docker-compose exec postgres /bin/bash

create-admin: ## Создать администратора
	@echo "$(BLUE)Creating admin user...$(NC)"
	@cd docker && docker-compose exec backend python scripts/create_admin.py

test: ## Запустить тесты backend
	@echo "$(BLUE)Running backend tests...$(NC)"
	@cd docker && docker-compose exec backend pytest
	@echo "$(GREEN)Tests completed$(NC)"

test-cov: ## Запустить тесты с покрытием
	@echo "$(BLUE)Running tests with coverage...$(NC)"
	@cd docker && docker-compose exec backend pytest --cov=app --cov-report=html
	@echo "$(GREEN)Coverage report: backend/htmlcov/index.html$(NC)"

test-system: ## Тестировать всю систему
	@echo "$(BLUE)Running system tests...$(NC)"
	@chmod +x test-system.sh
	@./test-system.sh

lint: ## Проверить код (flake8, mypy)
	@echo "$(BLUE)Linting code...$(NC)"
	@cd docker && docker-compose exec backend flake8 app
	@cd docker && docker-compose exec backend mypy app
	@echo "$(GREEN)Linting completed$(NC)"

format: ## Форматировать код (black)
	@echo "$(BLUE)Formatting code...$(NC)"
	@cd docker && docker-compose exec backend black app
	@echo "$(GREEN)Code formatted$(NC)"

##@ Cleanup

clean: ## Полная очистка (контейнеры, volumes, images)
	@echo "$(YELLOW)WARNING: This will remove all containers, volumes, and images!$(NC)"
	@read -p "Are you sure? [y/N] " -n 1 -r; \
	echo; \
	if [ "$$REPLY" = "y" ] || [ "$$REPLY" = "Y" ]; then \
		cd docker && docker-compose down -v --rmi all; \
		echo "$(GREEN)Cleaned up$(NC)"; \
	fi

clean-logs: ## Очистить файлы логов
	@echo "$(BLUE)Cleaning logs...$(NC)"
	@rm -rf backend/logs/*
	@echo "$(GREEN)Logs cleaned$(NC)"

clean-recordings: ## Очистить записи сессий
	@echo "$(YELLOW)WARNING: This will delete all session recordings!$(NC)"
	@read -p "Are you sure? [y/N] " -n 1 -r; \
	echo; \
	if [ "$$REPLY" = "y" ] || [ "$$REPLY" = "Y" ]; then \
		rm -rf backend/recordings/*; \
		echo "$(GREEN)Recordings cleaned$(NC)"; \
	fi

##@ Quick Actions

dev: build start ## Сборка и запуск для разработки
	@echo "$(GREEN)Development environment ready!$(NC)"
	@echo "Backend API: http://localhost:8000"
	@echo "API Docs: http://localhost:8000/docs"

health: ## Проверить здоровье сервисов
	@echo "$(BLUE)Checking services health...$(NC)"
	@echo -n "Backend API: "
	@curl -s http://localhost:8000/health > /dev/null && echo "$(GREEN)✓ OK$(NC)" || echo "$(YELLOW)✗ Down$(NC)"
	@echo -n "PostgreSQL: "
	@cd docker && docker-compose exec -T postgres pg_isready -U pam_user > /dev/null && echo "$(GREEN)✓ OK$(NC)" || echo "$(YELLOW)✗ Down$(NC)"
	@echo -n "Redis: "
	@cd docker && docker-compose exec -T redis redis-cli ping > /dev/null && echo "$(GREEN)✓ OK$(NC)" || echo "$(YELLOW)✗ Down$(NC)"

urls: ## Показать URL сервисов
	@echo "$(BLUE)Service URLs:$(NC)"
	@echo "  Backend API:     http://localhost:8000"
	@echo "  API Docs:        http://localhost:8000/docs"
	@echo "  ReDoc:           http://localhost:8000/redoc"
	@echo "  PostgreSQL:      localhost:5432"
	@echo "  Redis:           localhost:6379"
	@echo "  SSH Proxy:       localhost:2222"
	@echo "  RDP Proxy:       localhost:13389"

##@ Production

prod-build: ## Сборка для production
	@echo "$(BLUE)Building for production...$(NC)"
	@cd docker && docker-compose -f docker-compose.yml -f docker-compose.prod.yml build
	@echo "$(GREEN)Production build completed$(NC)"

prod-start: ## Запуск в production режиме
	@echo "$(BLUE)Starting in production mode...$(NC)"
	@cd docker && docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
	@echo "$(GREEN)Production services started$(NC)"
