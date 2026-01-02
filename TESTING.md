# PAM System - Тестирование и разработка

## Быстрое тестирование

### Автоматическое тестирование системы

```bash
# Запустить полное тестирование
make test-system

# Или напрямую
./test-system.sh
```

Тестовый скрипт проверяет:
- ✅ Docker сервисы (postgres, redis, backend, frontend)
- ✅ Сетевые порты (5432, 6379, 8000, 3000, 2222, 13389)
- ✅ HTTP endpoints (health, docs, frontend)
- ✅ Подключения к базам данных

---

## Пошаговое тестирование

### 1. Установка

```bash
cd pam-system

# Автоматическая установка
./install.sh

# Или используя Makefile
make install
```

### 2. Проверка сервисов

```bash
# Статус всех сервисов
make status

# Проверка здоровья
make health

# Просмотр URL
make urls
```

### 3. Проверка Backend API

```bash
# Health check
curl http://localhost:8000/health

# Ожидаемый ответ:
# {
#   "status": "healthy",
#   "app_name": "PAM System",
#   "environment": "development",
#   "version": "0.1.0"
# }

# API документация
open http://localhost:8000/docs
```

### 4. Проверка Frontend

```bash
# Открыть в браузере
open http://localhost:3000

# Должна открыться страница логина
```

### 5. Создание тестового пользователя

```bash
# Создать администратора
make create-admin

# Введите данные:
# Username: admin
# Email: admin@example.com
# Full Name: Administrator
# Password: admin123 (минимум 8 символов)
```

### 6. Тест логина

1. Откройте http://localhost:3000
2. Введите credentials:
   - Username: admin
   - Password: admin123
3. Нажмите "Login"
4. Должен открыться Dashboard

---

## Тестирование компонентов

### Backend тесты

```bash
# Запустить все тесты
make test

# С покрытием кода
make test-cov

# Просмотр отчета
open backend/htmlcov/index.html
```

### Линтинг и форматирование

```bash
# Проверка кода
make lint

# Форматирование
make format
```

---

## Тестирование Proxy серверов

### SSH Proxy

**Примечание:** SSH proxy требует дополнительной настройки целевого сервера в базе данных.

```bash
# Проверка порта SSH proxy
nc -zv localhost 2222

# Должно быть: Connection to localhost port 2222 [tcp/*] succeeded!
```

### RDP Proxy

```bash
# Проверка порта RDP proxy
nc -zv localhost 13389

# Должно быть: Connection to localhost port 13389 [tcp/*] succeeded!
```

---

## Просмотр логов

### Все сервисы

```bash
make logs

# Или
cd docker
docker-compose logs -f
```

### Конкретный сервис

```bash
# Backend
make logs-backend

# PostgreSQL
make logs-db

# Redis
make logs-redis

# Frontend
cd docker
docker-compose logs -f frontend
```

---

## Разработка

### Локальная разработка Backend

```bash
cd backend

# Создать virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Установить зависимости
pip install -r requirements.txt

# Запустить только БД через Docker
cd ../docker
docker-compose up -d postgres redis

# Запустить backend локально
cd ../backend
uvicorn app.main:app --reload

# Backend доступен на http://localhost:8000
```

### Локальная разработка Frontend

```bash
cd frontend

# Установить зависимости
npm install

# Создать .env
cp .env.example .env

# Запустить dev server
npm run dev

# Frontend доступен на http://localhost:3000
```

---

## Troubleshooting

### Backend не запускается

```bash
# Проверить логи
make logs-backend

# Частые проблемы:
# 1. PostgreSQL не готов - подождите 10-15 секунд
# 2. Не созданы ключи в .env - запустите make init
# 3. Ошибка импорта - пересоберите: make build
```

### Frontend не запускается

```bash
# Проверить логи
cd docker
docker-compose logs frontend

# Частые проблемы:
# 1. Node modules не установлены - пересоберите контейнер
# 2. Проблема с портом - измените порт в docker-compose.yml
```

### База данных не подключается

```bash
# Проверить PostgreSQL
cd docker
docker-compose exec postgres pg_isready -U pam_user -d pam_db

# Если не работает:
docker-compose restart postgres

# Или пересоздать:
docker-compose down
docker-compose up -d postgres
```

### Ошибка "Port already in use"

Измените порты в `docker/docker-compose.yml`:

```yaml
services:
  backend:
    ports:
      - "8001:8000"  # Изменить 8000 на 8001

  frontend:
    ports:
      - "3001:3000"  # Изменить 3000 на 3001
```

---

## Тестирование функциональности

### 1. Аутентификация

**Тест логина:**
1. Откройте http://localhost:3000
2. Введите credentials
3. Проверьте редирект на Dashboard
4. Проверьте сохранение токена в localStorage

**Тест logout:**
1. В Dashboard нажмите "Logout"
2. Должен произойти редирект на /login
3. Токен должен быть удален

### 2. Dashboard

1. Откройте Dashboard
2. Проверьте отображение статистики
3. Проверьте Quick Actions
4. Проверьте System Status

### 3. Навигация

1. Кликните "Servers" в sidebar
2. Должна открыться страница Servers
3. Повторите для Sessions и Audit Logs

### 4. API интеграция

```bash
# Получить токен
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'

# Использовать токен
TOKEN="your-access-token"
curl http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer $TOKEN"
```

---

## Производительность

### Проверка времени загрузки

```bash
# Backend
time curl http://localhost:8000/health

# Frontend
curl -o /dev/null -s -w "Time: %{time_total}s\n" http://localhost:3000
```

### Мониторинг ресурсов

```bash
# CPU и память Docker контейнеров
docker stats

# Только PAM сервисы
docker stats $(docker ps --filter name=pam- -q)
```

---

## Готово к продакшену?

Перед деплоем на продакшн проверьте:

- [ ] Все секретные ключи изменены
- [ ] DEBUG=False в backend/.env
- [ ] CORS настроен правильно
- [ ] SSL/TLS сертификаты настроены
- [ ] Firewall правила настроены
- [ ] Backup стратегия настроена
- [ ] Мониторинг настроен
- [ ] Логи отправляются в централизованное хранилище

---

## Дополнительная информация

- [README.md](README.md) - Общая документация
- [QUICKSTART.md](QUICKSTART.md) - Быстрый старт
- API Docs - http://localhost:8000/docs
