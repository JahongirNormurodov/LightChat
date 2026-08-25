<div align="center">

# ⚡ LightChat

**Real-time chat API — FastAPI · PostgreSQL · Redis · WebSocket**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.141-009688?style=flat-square&logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-336791?style=flat-square&logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-7-DC382D?style=flat-square&logo=redis&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-ready-2496ED?style=flat-square&logo=docker&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

</div>

---

## 📖 Loyiha haqida

**LightChat** — real-time xabar almashish uchun mo'ljallangan backend API. Foydalanuvchilar ro'yxatdan o'tib, chat xonalari yaratadilar va WebSocket orqali tezkor xabar almashishlari mumkin.

### Asosiy imkoniyatlar

- 🔐 **JWT autentifikatsiya** — access + refresh token, email tasdiqlash, parolni tiklash
- 💬 **Real-time xabar** — WebSocket orqali jonli broadcast
- 🏠 **Chat xonalari** — private/group chat, a'zolik tizimi
- 📝 **Xabar tarixi** — pagination bilan saqlash va o'qish
- 🗄️ **Cache** — Redis orqali tezlashtirilgan operatsiyalar
- 📧 **Email** — SMTP orqali tasdiqlash va parol tiklash xatlari
- 📋 **Structured logging** — JSON formatda tizimli log
- 🐳 **Docker ready** — bir buyruq bilan ishga tushirish

---

## 🏗️ Arxitektura

Loyiha **Clean Architecture** prinsipida qurilgan:

```
LightChat/
├── main.py                  # FastAPI app, middleware, router
│
├── core/                    # Ilova yadrosi
│   ├── config.py            # Pydantic Settings (muhit o'zgaruvchilari)
│   ├── container.py         # Dependency Injection
│   ├── events.py            # Startup / shutdown lifespan
│   └── logging.py           # JSON structured logging
│
├── app/                     # Biznes logika (framework'dan mustaqil)
│   ├── domain/
│   │   ├── entities/        # User, Message, Chat, Token entity'lari
│   │   └── value_objects/   # Exceptions (DomainError va h.k.)
│   ├── interfaces/
│   │   └── repositories/    # Abstract repository interfeyslari
│   └── use_cases/
│       ├── auth/            # Register, Login, Logout, Refresh, VerifyEmail, ResetPassword
│       ├── chat/            # SendMessage, GetHistory
│       └── user/            # GetProfile, UpdateProfile
│
├── api/                     # HTTP qatlami
│   ├── error_handlers.py    # DomainError → HTTP response
│   ├── middleware.py        # Request/response logging
│   └── v1/
│       ├── routers/         # auth, users, chats, messages
│       ├── schemas/         # Pydantic request/response schema
│       └── dependencies/    # Auth dep, pagination
│
└── infrastructure/          # Tashqi tizimlar
    ├── database/
    │   ├── connection.py    # SQLAlchemy async engine
    │   ├── models/          # ORM modellari (User, Chat, Message, Token)
    │   └── repositories/    # Repository implementatsiyalari
    ├── cache/               # Redis client va cache service
    ├── security/            # JWT handler, Argon2 password hasher
    ├── email/               # SMTP email service
    └── websocket/           # ConnectionManager (broadcast)
```

---

## 🛠️ Texnologiyalar

| Qatlam | Texnologiya |
|---|---|
| **Framework** | FastAPI 0.141 |
| **Runtime** | Python 3.12, Uvicorn |
| **Database** | PostgreSQL 15 + SQLAlchemy 2.0 (async) |
| **Driver** | asyncpg |
| **Migrations** | Alembic |
| **Cache** | Redis 7 |
| **Auth** | PyJWT, Argon2 (pwdlib) |
| **Validation** | Pydantic v2, pydantic-settings |
| **Logging** | Loguru + JSON formatter |
| **Email** | aiosmtplib / Mailpit (dev) |
| **Package manager** | uv |
| **Containerization** | Docker, Docker Compose |

---

## 🚀 O'rnatish va ishga tushirish

### Talab qilinadigan dasturlar

- [Docker](https://www.docker.com/) & Docker Compose
- [uv](https://docs.astral.sh/uv/) (local dev uchun)

---

### 1. Repositoryni klonlash

```bash
git clone https://github.com/sizning-username/lightchat.git
cd lightchat
```

---

### 2. Muhit o'zgaruvchilarini sozlash

```bash
cp .env.example .env
```

`.env` faylini tahrirlang:

```env
# Database
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/lightchat

# Redis
REDIS_URL=redis://localhost:6379/0

# JWT — yangi key generatsiya qiling:
# python -c "import secrets; print(secrets.token_hex(32))"
SECRET_KEY=your-super-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Email (ixtiyoriy)
SMTP_HOST=localhost
SMTP_PORT=587
SMTP_USER=
SMTP_PASS=

# App
DEBUG=false
CORS_ORIGINS=["http://localhost:3000"]
```

---

### 3a. Docker Compose bilan (tavsiya etiladi)

```bash
docker compose up --build
```

Bu buyruq bir vaqtda quyidagilarni ishga tushiradi:

| Servis | URL |
|---|---|
| FastAPI ilovasi | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| Mailpit (email UI) | http://localhost:8025 |
| PostgreSQL | localhost:5432 |
| Redis | localhost:6379 |

---

### 3b. Local development

```bash
# Dependencylarni o'rnatish
uv sync

# PostgreSQL va Redis'ni ishga tushirish
docker run -d --name postgres \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=lightchat \
  -p 5432:5432 postgres:15-alpine

docker run -d --name redis -p 6379:6379 redis:7-alpine

# Migration'larni ishga tushirish
uv run alembic upgrade head

# Dev server
uv run fastapi dev main.py
```

---

### 4. Migratsiyalar

```bash
# Yangi migratsiya yaratish
uv run alembic revision --autogenerate -m "description"

# Migratsiyani qo'llash
uv run alembic upgrade head

# Orqaga qaytarish
uv run alembic downgrade -1
```

---

## 📡 API Endpointlar

Ilova ishga tushgach interaktiv dokumentatsiya mavjud:
- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

### 🔐 Auth

| Method | Endpoint | Tavsif |
|---|---|---|
| `POST` | `/api/v1/auth/register` | Ro'yxatdan o'tish |
| `POST` | `/api/v1/auth/login` | Kirish (access + refresh token) |
| `POST` | `/api/v1/auth/logout` | Chiqish (refresh tokenni bekor qilish) |
| `POST` | `/api/v1/auth/refresh` | Access tokenni yangilash |
| `POST` | `/api/v1/auth/verify-email` | Emailni tasdiqlash |
| `POST` | `/api/v1/auth/reset-password` | Parolni tiklash so'rovi |
| `POST` | `/api/v1/auth/reset-password/confirm` | Parolni tiklashni tasdiqlash |

---

### 👤 Users

| Method | Endpoint | Tavsif |
|---|---|---|
| `GET` | `/api/v1/users/me` | O'z profilini ko'rish |
| `PATCH` | `/api/v1/users/me` | Profilni tahrirlash |

---

### 💬 Chats

| Method | Endpoint | Tavsif |
|---|---|---|
| `POST` | `/api/v1/chats` | Yangi chat yaratish |
| `GET` | `/api/v1/chats` | O'z chatlarini ko'rish |

---

### 📨 Messages

| Method | Endpoint | Tavsif |
|---|---|---|
| `POST` | `/api/v1/chats/{chat_id}/messages` | Xabar yuborish |
| `GET` | `/api/v1/chats/{chat_id}/messages` | Xabar tarixini ko'rish |
| `WS` | `/ws/{chat_id}?token=<access_token>` | Real-time WebSocket ulanish |

---

### 🔌 WebSocket misol

```javascript
const token = "your-access-token";
const ws = new WebSocket(`ws://localhost:8000/ws/1?token=${token}`);

ws.onmessage = (event) => {
  const { event: type, data } = JSON.parse(event.data);
  // type: "new_message"
  // data: { id, chat_id, sender_id, content }
  console.log(data);
};
```

> ⚠️ WebSocket ulanish uchun `token` query parametri **majburiy**.
> Token yo'q → `4001`, noto'g'ri/muddati o'tgan → `4003` kodi bilan rad etiladi.

---

### 🏥 System

| Method | Endpoint | Tavsif |
|---|---|---|
| `GET` | `/health` | Ilovaning ishlash holati |

---

## 🔧 Muhit o'zgaruvchilari

| O'zgaruvchi | Majburiy | Default | Tavsif |
|---|---|---|---|
| `DATABASE_URL` | ✅ | — | PostgreSQL async URL |
| `SECRET_KEY` | ✅ | — | JWT imzolash kaliti (≥32 bayt) |
| `ALGORITHM` | | `HS256` | JWT algoritmi |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | | `30` | Access token muddati (daqiqa) |
| `REFRESH_TOKEN_EXPIRE_DAYS` | | `7` | Refresh token muddati (kun) |
| `REDIS_URL` | | `redis://localhost` | Redis ulanish URL |
| `SMTP_HOST` | | `localhost` | SMTP server |
| `SMTP_PORT` | | `587` | SMTP port |
| `SMTP_USER` | | `""` | SMTP login |
| `SMTP_PASS` | | `""` | SMTP parol |
| `DEBUG` | | `false` | Debug rejimi (SQL log) |
| `CORS_ORIGINS` | | `[]` | Ruxsat etilgan originlar |
| `DB_POOL_SIZE` | | `10` | DB connection pool hajmi |
| `MAX_UPLOAD_SIZE_BYTES` | | `5242880` | Maksimal fayl hajmi (5 MB) |

---

## 🧪 Testlar

```bash
# Testlarni ishga tushirish
uv run pytest tests/ -v

# Coverage bilan
uv run pytest tests/ -v --cov=. --cov-report=term-missing
```

---

## 🐳 Production deployment

```bash
# Image qurish
docker build -t lightchat:latest .

# Compose bilan ishga tushirish
docker compose up -d

# Log ko'rish
docker compose logs -f api

# Migratsiya ishga tushirish
docker compose exec api alembic upgrade head
```

> ⚠️ **Production oldidan**: `SECRET_KEY` ni yangi kuchli kalit bilan almashtiring:
> ```bash
> python -c "import secrets; print(secrets.token_hex(32))"
> ```

---

## 📄 Litsenziya

MIT License — [LICENSE](LICENSE)
