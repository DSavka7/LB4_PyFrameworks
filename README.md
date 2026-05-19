# GeoIP Service

Authenticated IP geolocation REST API with a server-rendered dashboard, built with **FastAPI**, **MongoDB**, and **Jinja2**.

## Features

- JWT authentication (cookie-based for the web UI, Bearer for the API)
- IP geolocation via [ipwho.is](https://ipwho.is)
- Full MongoDB-backed request history (user, IP, timestamp, full geodata)
- Server-rendered Jinja2 dashboard with flash messages
- Clean layered architecture: routers → services → repositories → models
- Full test suite with in-memory fakes (no real MongoDB or HTTP calls)

## Project layout

```
app/
├── core/           # Config, exceptions, security, DB, logging
├── models/         # Internal domain models (User, GeoLocation, LookupRecord)
├── repositories/   # MongoDB persistence (UserRepository, HistoryRepository)
├── services/       # Business logic (AuthService, GeolocationService, LookupService)
├── api/
│   ├── deps.py     # FastAPI dependency providers
│   └── routers/    # health, auth, lookups
├── web/
│   ├── templates/  # Jinja2 templates
│   ├── static/     # CSS + JS
│   ├── deps.py     # Cookie auth helper
│   ├── flash.py    # Session-backed flash messages
│   └── router.py   # Server-rendered pages
├── schemas.py      # Pydantic request/response schemas
├── factory.py      # App factory (lifespan, middleware, routers)
└── main.py         # ASGI entrypoint
tests/
├── conftest.py     # In-memory fakes + fixtures
├── test_api.py     # REST API integration tests
├── test_frontend.py  # Web UI integration tests
└── test_geolocation_service.py  # Unit tests
```

## Setup

```bash
uv sync --dev
cp .env .env
# fill in JWT_SECRET_KEY and MONGODB_URI
```

## Run

```bash
uv run uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000

## API

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/api/v1/auth/register` | — | Register |
| POST | `/api/v1/auth/login` | — | Login → JWT |
| POST | `/api/v1/lookups` | Bearer | Lookup IP |
| GET  | `/api/v1/lookups/history` | Bearer | Recent history |
| GET  | `/api/v1/health` | — | Health check |

Interactive docs: http://127.0.0.1:8000/docs

## Web UI

| Path | Description |
|------|-------------|
| `/` | Dashboard with lookup form and history |
| `/login` | Login page |
| `/register` | Registration page |
| `/result` | Latest lookup result |

## Tests

```bash
uv run pytest
```
