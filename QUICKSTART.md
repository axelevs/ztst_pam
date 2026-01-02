# PAM System - Быстрый старт ⚡

## Автоматическая установка (Рекомендуется)

### Вариант 1: Один скрипт

```bash
cd pam-system
chmod +x install.sh
./install.sh
```

Скрипт автоматически:
- ✓ Проверит зависимости (Docker, Docker Compose)
- ✓ Создаст .env файл
- ✓ Сгенерирует все секретные ключи
- ✓ Запустит все сервисы в Docker
- ✓ Проверит работоспособность

**Время установки: ~2-3 минуты**

---

### Вариант 2: Используя Makefile

```bash
cd pam-system

# Один шаг - установка и запуск
make install

# Или пошагово:
make init      # Создать .env с ключами
make build     # Собрать Docker images
make start     # Запустить сервисы
```

---

## Ручная установка

### Шаг 1: Создать .env файл

```bash
cd backend
cp .env.example .env
```

### Шаг 2: Сгенерировать ключи

```bash
# SECRET_KEY
python3 -c "import secrets; print(secrets.token_urlsafe(64))"

# JWT_SECRET_KEY
python3 -c "import secrets; print(secrets.token_urlsafe(64))"

# CREDENTIAL_ENCRYPTION_KEY
python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Добавьте сгенерированные ключи в `.env` файл.

### Шаг 3: Запустить Docker

```bash
cd ../docker
docker-compose up -d
```

### Шаг 4: Проверить работу

```bash
# Проверка health endpoint
curl http://localhost:8000/health

# Открыть API документацию
open http://localhost:8000/docs
```

---

## Создание первого администратора

После установки создайте администратора:

```bash
# С помощью Makefile
make create-admin

# Или напрямую
cd docker
docker-compose exec backend python ../scripts/create_admin.py
```

Введите данные:
- Username: admin
- Email: admin@example.com
- Full Name: Administrator
- Password: (минимум 8 символов)

---

## Проверка работы сервисов

```bash
# Используя Makefile
make health

# Или вручную
curl http://localhost:8000/health
docker-compose ps
```

Должны работать:
- ✓ Backend API (http://localhost:8000)
- ✓ PostgreSQL (localhost:5432)
- ✓ Redis (localhost:6379)
- ✓ SSH Proxy (localhost:2222)
- ✓ RDP Proxy (localhost:13389)

---

## Полезные команды

### Makefile команды

```bash
make help          # Все доступные команды
make status        # Статус сервисов
make logs          # Просмотр логов
make logs-backend  # Логи backend
make restart       # Перезапуск
make stop          # Остановка
make clean         # Полная очистка
```

### Docker Compose команды

```bash
cd docker

# Просмотр логов
docker-compose logs -f
docker-compose logs -f backend

# Статус
docker-compose ps

# Перезапуск
docker-compose restart

# Остановка
docker-compose down

# Полная пересборка
docker-compose up -d --build
```

### Database команды

```bash
# Shell PostgreSQL
make db-shell
# или
docker-compose exec postgres psql -U pam_user -d pam_db

# Shell Redis
make redis-shell
# или
docker-compose exec redis redis-cli

# Список пользователей
docker-compose exec backend python scripts/create_admin.py --list
```

---

## Доступные URL

| Сервис | URL | Описание |
|--------|-----|----------|
| Backend API | http://localhost:8000 | REST API |
| API Docs | http://localhost:8000/docs | Swagger UI |
| ReDoc | http://localhost:8000/redoc | ReDoc документация |
| PostgreSQL | localhost:5432 | База данных |
| Redis | localhost:6379 | Кеш и сессии |
| SSH Proxy | localhost:2222 | SSH прокси |
| RDP Proxy | localhost:13389 | RDP прокси |

---

## Первые шаги после установки

### 1. Откройте API документацию

```
http://localhost:8000/docs
```

### 2. Создайте администратора

```bash
make create-admin
```

### 3. Проверьте health endpoint

```bash
curl http://localhost:8000/health
```

Ответ:
```json
{
  "status": "healthy",
  "app_name": "PAM System",
  "environment": "development",
  "version": "0.1.0"
}
```

### 4. Следующие этапы

- [ ] Реализовать API endpoints для аутентификации
- [ ] Настроить MFA (TOTP)
- [ ] Добавить управление серверами
- [ ] Протестировать SSH proxy
- [ ] Протестировать RDP proxy
- [ ] Создать frontend UI

---

## Troubleshooting

### Порты заняты

Если порты уже используются, измените их в `docker-compose.yml`:

```yaml
ports:
  - "8001:8000"  # Backend API
  - "5433:5432"  # PostgreSQL
  - "6380:6379"  # Redis
```

### Backend не запускается

Проверьте логи:

```bash
make logs-backend
# или
docker-compose logs backend
```

Частые проблемы:
- Не созданы секретные ключи в .env
- PostgreSQL еще не готов (подождите 10-15 секунд)
- Ошибка в Python коде (проверьте синтаксис)

### База данных не подключается

```bash
# Проверьте PostgreSQL
docker-compose exec postgres pg_isready -U pam_user -d pam_db

# Пересоздайте контейнер
docker-compose down
docker-compose up -d postgres
```

### Ошибка импорта модулей

```bash
# Пересоберите backend
docker-compose build backend
docker-compose up -d backend
```

---

## Полная переустановка

Если что-то пошло не так:

```bash
# С помощью Makefile
make clean

# Или вручную
cd docker
docker-compose down -v --rmi all
rm -rf ../backend/.env
cd ..
./install.sh
```

---

## Разработка

### Локальная разработка без Docker

```bash
cd backend

# Создать venv
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Установить зависимости
pip install -r requirements.txt

# Запустить PostgreSQL и Redis в Docker
cd ../docker
docker-compose up -d postgres redis

# Запустить backend локально
cd ../backend
uvicorn app.main:app --reload
```

### Тестирование

```bash
# Все тесты
make test

# С покрытием
make test-cov

# Линтинг
make lint

# Форматирование
make format
```

---

## Следующие шаги

1. **Ознакомьтесь с документацией**: [README.md](README.md)
2. **Изучите архитектуру**: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
3. **API Reference**: http://localhost:8000/docs
4. **План реализации**: См. файл плана в `~/.claude/plans/`

---

**Готово! PAM System установлена и готова к работе! 🚀**

Если возникли проблемы, создайте issue или обратитесь к документации.
