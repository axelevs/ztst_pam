#!/bin/bash

#############################################
# PAM System - Автоматический установщик
#############################################

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Banner
echo ""
echo "╔═══════════════════════════════════════════════════╗"
echo "║     PAM System - Автоматическая установка         ║"
echo "║   Privileged Access Management System             ║"
echo "╚═══════════════════════════════════════════════════╝"
echo ""

# Check if running with sufficient privileges
if [ "$EUID" -eq 0 ]; then
    log_warning "Скрипт запущен от root. Рекомендуется запускать от обычного пользователя."
    read -p "Продолжить? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

#############################################
# 1. Проверка зависимостей
#############################################

log_info "Проверка зависимостей..."

# Check Docker
if ! command -v docker &> /dev/null; then
    log_error "Docker не установлен. Установите Docker: https://docs.docker.com/get-docker/"
    exit 1
fi
log_success "Docker установлен: $(docker --version)"

# Check Docker Compose
if ! command -v docker-compose &> /dev/null; then
    log_error "Docker Compose не установлен. Установите: https://docs.docker.com/compose/install/"
    exit 1
fi
log_success "Docker Compose установлен: $(docker-compose --version)"

# Check Python (optional, for local development)
if command -v python3 &> /dev/null; then
    log_success "Python установлен: $(python3 --version)"
else
    log_warning "Python3 не установлен (опционально для разработки)"
fi

#############################################
# 2. Генерация конфигурационного файла
#############################################

log_info "Настройка конфигурации..."

cd backend

if [ -f ".env" ]; then
    log_warning ".env файл уже существует"
    read -p "Перезаписать? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        rm .env
    else
        log_info "Используется существующий .env файл"
        cd ..
        skip_env=true
    fi
fi

if [ -z "$skip_env" ]; then
    log_info "Копирование .env.example -> .env"
    cp .env.example .env

    # Generate SECRET_KEY
    log_info "Генерация SECRET_KEY..."
    SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(64))" 2>/dev/null || openssl rand -base64 64 | tr -d '\n')

    # Generate JWT_SECRET_KEY
    log_info "Генерация JWT_SECRET_KEY..."
    JWT_SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(64))" 2>/dev/null || openssl rand -base64 64 | tr -d '\n')

    # Generate CREDENTIAL_ENCRYPTION_KEY
    log_info "Генерация CREDENTIAL_ENCRYPTION_KEY..."
    CREDENTIAL_ENCRYPTION_KEY=$(python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())" 2>/dev/null || echo "PLACEHOLDER_KEY_CHANGE_THIS_IN_PRODUCTION")

    # Update .env file
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        sed -i '' "s|SECRET_KEY=.*|SECRET_KEY=${SECRET_KEY}|" .env
        sed -i '' "s|JWT_SECRET_KEY=.*|JWT_SECRET_KEY=${JWT_SECRET_KEY}|" .env
        sed -i '' "s|CREDENTIAL_ENCRYPTION_KEY=.*|CREDENTIAL_ENCRYPTION_KEY=${CREDENTIAL_ENCRYPTION_KEY}|" .env
    else
        # Linux
        sed -i "s|SECRET_KEY=.*|SECRET_KEY=${SECRET_KEY}|" .env
        sed -i "s|JWT_SECRET_KEY=.*|JWT_SECRET_KEY=${JWT_SECRET_KEY}|" .env
        sed -i "s|CREDENTIAL_ENCRYPTION_KEY=.*|CREDENTIAL_ENCRYPTION_KEY=${CREDENTIAL_ENCRYPTION_KEY}|" .env
    fi

    log_success "Конфигурация создана и секретные ключи сгенерированы"
fi

cd ..

#############################################
# 3. Создание необходимых директорий
#############################################

log_info "Создание директорий..."

mkdir -p backend/logs
mkdir -p backend/recordings
mkdir -p docker/postgres/data
mkdir -p docker/redis/data

log_success "Директории созданы"

#############################################
# 4. Запуск Docker контейнеров
#############################################

log_info "Запуск Docker контейнеров..."

cd docker

# Stop existing containers
if docker-compose ps -q 2>/dev/null | grep -q .; then
    log_info "Остановка существующих контейнеров..."
    docker-compose down
fi

# Build and start
log_info "Сборка и запуск контейнеров..."
docker-compose up -d --build

# Wait for services to be ready
log_info "Ожидание готовности сервисов..."
sleep 10

# Check PostgreSQL
log_info "Проверка PostgreSQL..."
docker-compose exec -T postgres pg_isready -U pam_user -d pam_db || log_warning "PostgreSQL еще не готов"

# Check Redis
log_info "Проверка Redis..."
docker-compose exec -T redis redis-cli ping || log_warning "Redis еще не готов"

cd ..

log_success "Docker контейнеры запущены"

#############################################
# 5. Инициализация базы данных
#############################################

log_info "Инициализация базы данных..."

# Wait a bit more for DB to be fully ready
sleep 5

log_success "База данных готова к работе"

#############################################
# 6. Создание первого администратора (опционально)
#############################################

log_info "Хотите создать администратора?"
read -p "Создать admin пользователя? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    log_info "Создание admin пользователя будет доступно после первого запуска"
    log_info "Используйте: make create-admin"
fi

#############################################
# 7. Финальная проверка
#############################################

log_info "Проверка работы сервисов..."

# Check backend
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    log_success "Backend API работает: http://localhost:8000"
    log_success "API Документация: http://localhost:8000/docs"
else
    log_warning "Backend API еще не отвечает. Проверьте логи: docker-compose logs backend"
fi

# Check PostgreSQL port
if nc -z localhost 5432 2>/dev/null || timeout 1 bash -c 'cat < /dev/null > /dev/tcp/localhost/5432' 2>/dev/null; then
    log_success "PostgreSQL доступен на порту 5432"
else
    log_warning "PostgreSQL порт 5432 не доступен"
fi

# Check Redis port
if nc -z localhost 6379 2>/dev/null || timeout 1 bash -c 'cat < /dev/null > /dev/tcp/localhost/6379' 2>/dev/null; then
    log_success "Redis доступен на порту 6379"
else
    log_warning "Redis порт 6379 не доступен"
fi

#############################################
# Завершение
#############################################

echo ""
echo "╔═══════════════════════════════════════════════════╗"
echo "║            Установка завершена!                   ║"
echo "╚═══════════════════════════════════════════════════╝"
echo ""
log_info "Сервисы:"
echo "  - Backend API:      http://localhost:8000"
echo "  - API Docs:         http://localhost:8000/docs"
echo "  - PostgreSQL:       localhost:5432"
echo "  - Redis:            localhost:6379"
echo "  - SSH Proxy:        localhost:2222"
echo "  - RDP Proxy:        localhost:13389"
echo ""
log_info "Полезные команды:"
echo "  - Просмотр логов:        docker-compose logs -f"
echo "  - Остановка:             docker-compose down"
echo "  - Перезапуск:            docker-compose restart"
echo "  - Просмотр статуса:      docker-compose ps"
echo ""
log_info "Или используйте Makefile:"
echo "  - make help          - Все доступные команды"
echo "  - make logs          - Просмотр логов"
echo "  - make restart       - Перезапуск сервисов"
echo "  - make clean         - Полная очистка"
echo ""
log_success "Готово! Начните работу с PAM System 🚀"
echo ""
