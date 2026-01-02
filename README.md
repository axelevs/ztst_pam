# PAM System - Privileged Access Management

Система управления привилегированным доступом с многофакторной аутентификацией и управлением сессиями для протоколов SSH и RDP.

## Особенности

- **Session Management**: Управление привилегированными сессиями (SSH, RDP)
- **Multi-Factor Authentication (MFA)**: TOTP через Google Authenticator/Authy
- **Session Recording**: Запись и воспроизведение сессий
- **Audit Logging**: Полное логирование всех действий
- **Web Interface**: Веб-панель администрирования на React + TypeScript
- **Role-Based Access Control**: Управление правами доступа

## Технологический стек

### Backend
- Python 3.11+ с FastAPI (асинхронный REST API)
- PostgreSQL 16 (основная база данных)
- Redis 7 (кеш и управление сессиями)
- SQLAlchemy 2.0 (ORM)
- Paramiko (SSH proxy)
- Twisted (RDP proxy)
- pyotp + qrcode (MFA)

### Frontend
- React 18 + TypeScript
- Redux Toolkit (state management)
- Tailwind CSS
- Axios (HTTP клиент)

### Infrastructure
- Docker + Docker Compose
- Alembic (миграции БД)

## Быстрый старт ⚡

### Требования

- Docker и Docker Compose
- Python 3.11+ (для локальной разработки)
- Node.js 18+ (для frontend разработки)

### Автоматическая установка (Рекомендуется)

**Вариант 1: Используя install.sh**
```bash
cd pam-system
chmod +x install.sh
./install.sh
```

**Вариант 2: Используя Makefile**
```bash
cd pam-system
make install
```

Скрипт автоматически:
- ✅ Проверит зависимости
- ✅ Создаст .env файл
- ✅ Сгенерирует все секретные ключи
- ✅ Запустит все сервисы
- ✅ Проверит работоспособность

**Время установки: ~2-3 минуты**

📖 Подробная инструкция: [QUICKSTART.md](QUICKSTART.md)

### Ручная установка

<details>
<summary>Развернуть инструкцию</summary>

1. **Создайте .env файл** из примера:
```bash
cd backend
cp .env.example .env
```

2. **Сгенерируйте секретные ключи**:
```bash
# SECRET_KEY и JWT_SECRET_KEY
python -c "import secrets; print(secrets.token_urlsafe(64))"

# CREDENTIAL_ENCRYPTION_KEY
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Добавьте сгенерированные ключи в `.env` файл.

3. **Запустите Docker Compose**:
```bash
cd ../docker
docker-compose up -d
```

4. **Создайте администратора**:
```bash
make create-admin
```

5. **Проверьте работу**:
```bash
curl http://localhost:8000/health
open http://localhost:8000/docs
```

</details>

### Запущенные сервисы

После установки будут доступны:
- ✅ Backend API: http://localhost:8000
- ✅ API Docs: http://localhost:8000/docs
- ✅ PostgreSQL: localhost:5432
- ✅ Redis: localhost:6379
- ✅ SSH Proxy: localhost:2222
- ✅ RDP Proxy: localhost:13389

## Структура проекта

```
pam-system/
├── backend/                  # FastAPI Backend
│   ├── app/
│   │   ├── main.py          # Entry point
│   │   ├── config.py        # Конфигурация
│   │   ├── dependencies.py  # FastAPI dependencies
│   │   ├── api/v1/          # API endpoints
│   │   ├── models/          # SQLAlchemy модели
│   │   ├── schemas/         # Pydantic схемы
│   │   ├── services/        # Бизнес-логика
│   │   ├── proxy/           # SSH/RDP proxy серверы
│   │   ├── core/            # Ядро (security, MFA)
│   │   ├── db/              # Database configuration
│   │   └── cache/           # Redis кеш
│   ├── tests/               # Тесты
│   ├── requirements.txt     # Python зависимости
│   ├── .env.example         # Пример конфигурации
│   └── Dockerfile
│
├── frontend/                # React Frontend
│   ├── src/
│   │   ├── api/            # API клиенты
│   │   ├── components/     # React компоненты
│   │   ├── pages/          # Страницы
│   │   ├── store/          # Redux store
│   │   └── types/          # TypeScript типы
│   ├── package.json
│   └── Dockerfile
│
└── docker/                 # Docker configuration
    ├── docker-compose.yml
    ├── postgres/
    └── redis/
```

## Разработка

### Backend

```bash
cd backend

# Создайте виртуальное окружение
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Установите зависимости
pip install -r requirements.txt

# Запустите сервер для разработки
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Тестирование

```bash
cd backend
pytest
pytest --cov=app tests/  # С покрытием кода
```

## API Документация

После запуска сервера API документация доступна по адресу:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Реализованные компоненты

### ✅ Фаза 1: Основа (Завершена)
- [x] Структура проекта и директорий
- [x] Docker окружение (PostgreSQL + Redis)
- [x] Конфигурация приложения (Pydantic Settings)
- [x] SQLAlchemy настройка (async)
- [x] Модели пользователей и MFA
- [x] Security utilities (JWT, password hashing, encryption)
- [x] FastAPI приложение с CORS и middleware
- [x] Health check endpoints

### ✅ Фаза 4 & 5: Proxy Servers (Завершена)
- [x] Модели для Sessions и Servers
- [x] Session Recorder (asciicast для SSH, raw для RDP)
- [x] SSH Proxy сервер (Paramiko)
  - Проксирование SSH соединений
  - Запись сессий в формате asciicast
  - Двунаправленная передача данных
- [x] RDP Proxy сервер (Twisted)
  - Проксирование RDP соединений
  - Запись сессий
  - Асинхронная обработка

### ✅ Оптимизация установки (Завершена)
- [x] install.sh - автоматическая установка
- [x] Makefile с командами для управления
- [x] create_admin.py - создание администратора
- [x] QUICKSTART.md - руководство по быстрому старту

### ⏳ В разработке
- [ ] API endpoints для аутентификации
- [ ] MFA enrollment и verification
- [ ] Управление серверами (API)
- [ ] Интеграция proxy с API и базой данных
- [ ] Audit logging API
- [ ] Frontend UI

## Следующие шаги

1. **Фаза 2: MFA Implementation**
   - Создать MFA API endpoints
   - Реализовать TOTP генерацию и проверку
   - Создать QR коды для настройки

2. **Фаза 3: Server Management**
   - API для управления целевыми серверами
   - Шифрование credentials
   - Контроль доступа

3. **Фаза 4: SSH Proxy**
   - SSH proxy сервер (Paramiko)
   - Session recording
   - MFA integration

4. **Фаза 5: RDP Proxy**
   - RDP proxy сервер
   - Screen recording

5. **Фаза 6: Audit & Reporting**
   - Audit logging
   - Session playback
   - Compliance reporting

## Безопасность

- Все пароли хешируются с помощью bcrypt
- JWT токены для аутентификации
- Fernet encryption для хранения credentials
- MFA обязательна для привилегированных сессий
- Rate limiting на критичных endpoints
- Полное аудит логирование

## Лицензия

Проект для образовательных целей.

## Контакты

Для вопросов и предложений создавайте issues в репозитории.
