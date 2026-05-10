# FastAPI SQLite Template

FastAPI REST API with SQLite, feature-sliced project structure, SQLAlchemy ORM, and Pydantic v2.

## Project Structure

```text
.
├── app/
│   ├── main.py                          # App entry point, middleware, router registration
│   ├── common/
│   │   ├── middlewares/
│   │   │   ├── logging.py               # Request/response logging + X-Request-ID header
│   │   │   └── error_handler.py         # Global unhandled exception → 500 response
│   │   └── schemas/
│   │       ├── request.py               # Shared request types (PaginationParams)
│   │       └── response.py              # Shared response types (PaginatedResponse, ErrorResponse)
│   ├── infrastructure/
│   │   ├── database/
│   │   │   ├── base.py                  # SQLAlchemy engine, SessionLocal, Base
│   │   │   └── session.py               # get_db FastAPI dependency
│   │   ├── repositories/
│   │   │   └── base.py                  # Generic BaseRepository[Model] with CRUD
│   │   └── external/
│   │       └── base.py                  # ExternalServiceBase ABC for third-party integrations
│   └── features/
│       └── items/                       # Self-contained feature slice
│           ├── models.py                # SQLAlchemy ORM model
│           ├── schemas.py               # Pydantic request/response schemas
│           ├── repository.py            # ItemRepository extends BaseRepository
│           ├── service.py               # Business logic, raises HTTPException
│           └── router.py               # FastAPI routes, DI wiring
└── tests/
    ├── conftest.py                      # Shared fixtures (in-memory SQLite engine + session)
    └── features/
        └── items/
            ├── test_repository.py       # Unit tests: repository against in-memory SQLite
            ├── test_service.py          # Unit tests: service with mocked repository
            └── test_router.py          # Unit tests: router with mocked service
```

## Setup

**Requirements:** Python 3.11+

1. Create and activate a virtual environment:

```bash
python -m venv venv

# Linux/macOS
source venv/bin/activate

# Windows
venv\Scripts\activate
```

1. Install dependencies:

```bash
# Local development (includes linting, type checking, and tests)
pip install -r requirements-dev.txt

# Deployment (runtime only)
pip install -r requirements.txt
```

## Run Locally

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`.

| URL                            | Description  |
| ------------------------------ | ------------ |
| `http://localhost:8000/docs`   | Swagger UI   |
| `http://localhost:8000/redoc`  | ReDoc        |
| `http://localhost:8000/health` | Health check |

The SQLite database file `app.db` is created automatically on first run.
Override with the `DATABASE_URL` environment variable (supports any SQLAlchemy URL).

## API Endpoints

| Method   | Path          | Description                            |
| -------- | ------------- | -------------------------------------- |
| `GET`    | `/items/`     | List items (supports `skip` & `limit`) |
| `GET`    | `/items/{id}` | Get single item                        |
| `POST`   | `/items/`     | Create item                            |
| `PATCH`  | `/items/{id}` | Partial update                         |
| `DELETE` | `/items/{id}` | Delete item                            |

All list responses are paginated via `PaginatedResponse`:

```json
{
  "items": [...],
  "total": 42,
  "skip": 0,
  "limit": 100
}
```

### Example Requests

```bash
# Create
curl -X POST http://localhost:8000/items/ \
  -H "Content-Type: application/json" \
  -d '{"title": "My Item", "description": "Optional"}'

# List with pagination
curl "http://localhost:8000/items/?skip=0&limit=10"

# Partial update
curl -X PATCH http://localhost:8000/items/1 \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated Title"}'

# Delete
curl -X DELETE http://localhost:8000/items/1
```

## Run Unit Tests

```bash
pytest
```

Verbose:

```bash
pytest -v
```

Specific layer only:

```bash
pytest tests/features/items/test_service.py -v
```

Tests use an in-memory SQLite database (`:memory:`) — isolated per test function, no files written to disk.

Each layer is tested independently:

- **test_repository** — hits real (in-memory) DB, no mocks
- **test_service** — mocks the repository, tests business logic in isolation
- **test_router** — mocks the service, tests HTTP layer (status codes, request validation, response shape)

## Adding a New Feature

1. Create `app/features/<name>/` with: `models.py`, `schemas.py`, `repository.py`, `service.py`, `router.py`
1. Extend `BaseRepository[YourModel]` in `repository.py`
1. Register the router in `app/main.py`:

```python
from app.features.<name> import router as <name>_router
app.include_router(<name>_router.router)
```

1. Mirror the structure in `tests/features/<name>/` with `test_repository.py`, `test_service.py`, `test_router.py`

## Adding an External Integration

Subclass `ExternalServiceBase` in `app/infrastructure/external/`:

```python
# app/infrastructure/external/s3.py
from app.infrastructure.external.base import ExternalServiceBase

class S3Service(ExternalServiceBase):
    def health_check(self) -> bool:
        ...
```

Inject via FastAPI `Depends()` in the relevant feature router.
