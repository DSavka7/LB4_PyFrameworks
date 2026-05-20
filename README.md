# GeoIP Service

Authenticated IP geolocation REST API with a server-rendered dashboard, built with FastAPI, MongoDB, Jinja2, and Motor.

---

# Features

* JWT authentication

  * Cookie-based authentication for the web interface
  * Bearer token authentication for the REST API
* IP geolocation using the external `ipwho.is` API
* MongoDB-backed lookup history
* Server-rendered frontend using Jinja2 templates
* Flash messages for frontend notifications
* Layered architecture:

  * Routers
  * Services
  * Repositories
  * Models
* Dependency Injection with FastAPI dependencies
* Automated test suite with in-memory fakes
* Clean separation between API and Web layers

---

# Tech Stack

* Python 3.12+
* FastAPI
* MongoDB
* Motor
* Jinja2
* PyJWT
* Uvicorn
* Pytest
* HTTPX
* UV package manager

---

# Project Structure

```text
LB_4/
├── app/
│   ├── api/
│   │   ├── deps.py
│   │   └── routers/
│   │       ├── auth.py
│   │       ├── health.py
│   │       ├── lookups.py
│   │       └── __init__.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── exception_handlers.py
│   │   ├── exceptions.py
│   │   ├── logging.py
│   │   └── security.py
│   │
│   ├── models/
│   │   └── __init__.py
│   │
│   ├── repositories/
│   │   ├── base.py
│   │   ├── history.py
│   │   ├── protocols.py
│   │   └── users.py
│   │
│   ├── services/
│   │   ├── auth.py
│   │   ├── geolocation.py
│   │   └── lookup.py
│   │
│   ├── web/
│   │   ├── static/
│   │   │   ├── css/
│   │   │   │   └── main.css
│   │   │   └── js/
│   │   │       └── main.js
│   │   │
│   │   ├── templates/
│   │   │   ├── components/
│   │   │   ├── pages/
│   │   │   └── partials/
│   │   │
│   │   ├── deps.py
│   │   ├── flash.py
│   │   ├── forms.py
│   │   ├── router.py
│   │   └── schemas.py
│   │
│   ├── factory.py
│   ├── main.py
│   ├── mappers.py
│   └── schemas.py
│
├── tests/
│   ├── conftest.py
│   ├── test_api.py
│   ├── test_frontend.py
│   └── test_geolocation_service.py
│
├── pyproject.toml
├── .env
└── README.md
```

---

# Installation

## 1. Clone the repository

```bash
git clone <your-repository-url>
cd LB_4
```

---

## 2. Install dependencies

Using UV:

```bash
uv sync --dev
```

Or using pip:

```bash
pip install -e .
pip install pytest pytest-asyncio asgi-lifespan
```

---

# Environment Variables

Create a `.env` file in the project root:

```env
JWT_SECRET_KEY=your_secret_key
MONGODB_URI=mongodb://localhost:27017
DATABASE_NAME=geoip_service
```

---

# Running the Application

Using UV:

```bash
uv run uvicorn app.main:app --reload
```

Using Python directly:

```bash
uvicorn app.main:app --reload
```

Application will be available at:

```text
http://127.0.0.1:8000
```

---

# API Documentation

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

ReDoc:

```text
http://127.0.0.1:8000/redoc
```

---

# REST API Endpoints

| Method | Endpoint                  | Auth         | Description                   |
| ------ | ------------------------- | ------------ | ----------------------------- |
| POST   | `/api/v1/auth/register`   | No           | Register a new user           |
| POST   | `/api/v1/auth/login`      | No           | Login and receive JWT token   |
| POST   | `/api/v1/lookups`         | Bearer Token | Perform IP geolocation lookup |
| GET    | `/api/v1/lookups/history` | Bearer Token | Get lookup history            |
| GET    | `/api/v1/health`          | No           | Health check                  |

---

# Web Interface

| Route       | Description                            |
| ----------- | -------------------------------------- |
| `/`         | Dashboard with lookup form and history |
| `/login`    | User login page                        |
| `/register` | User registration page                 |
| `/result`   | Latest geolocation result              |

---

# Authentication

The project supports two authentication flows:

## API Authentication

* JWT Bearer tokens
* Sent in the `Authorization` header

Example:

```http
Authorization: Bearer <token>
```

## Web Authentication

* JWT stored in secure HTTP cookies
* Automatically handled by the browser

---

# Running Tests

Run all tests:

```bash
uv run pytest
```

Or:

```bash
pytest
```

---

# Testing Strategy

The project uses:

* In-memory fake repositories
* Fake HTTP geolocation providers
* Integration tests for API and frontend
* Unit tests for business logic

No real MongoDB instance or external HTTP calls are required during testing.

---

# Example Request

## Lookup IP

```bash
curl -X POST http://127.0.0.1:8000/api/v1/lookups \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"ip":"8.8.8.8"}'
```

---

# Architecture Overview

```text
Client
   ↓
Routers (API / Web)
   ↓
Services
   ↓
Repositories
   ↓
MongoDB
```

* Routers handle HTTP requests
* Services contain business logic
* Repositories interact with MongoDB
* Models define application entities

---

# Development Notes

* Uses FastAPI lifespan events
* Async-first architecture
* Fully typed with Pydantic
* Structured for scalability and maintainability

---

# License

This project is intended for educational and learning purposes.
