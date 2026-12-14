# Coding Standards & Guidelines

This document defines the architectural patterns, coding conventions, and best practices for developing and maintaining the `property-be` backend service.

---

## 1. Architecture & Layering

The application follows a clean 4-tier modular architecture. Code must stay strictly within its designated layer:

```
app/
├── main.py              # Application entry point, lifespan, middleware, router mounts
├── controller/          # HTTP request/response layer, endpoint routing, auth guards
├── schema/              # Pydantic v2 schemas: validation, payload shapes, DTOs
├── model/               # Persistence & database layer: queries, MongoDB operations
├── db/                  # Database client initialization & connection lifecycle
└── util/                # Pure utility functions, helpers (security, date, formatting)
```

### Layer Responsibilities

| Layer | Responsibility | Allowed Dependencies | Forbidden Logic |
| :--- | :--- | :--- | :--- |
| **Controller** (`app/controller/`) | HTTP routing, path/query param parsing, dependency injection, status codes | Schemas, Models, Utilities | Direct DB queries, business calculation logic |
| **Schema** (`app/schema/`) | Request/response data models, input validation, typing, serialization | Pydantic, Standard typing | Database access, HTTP exceptions |
| **Model** (`app/model/`) | Collection definitions, MongoDB CRUD operations, soft-delete filtering | `app/db/database.py`, format helpers | FastAPI router dependencies, HTTP request objects |
| **Database** (`app/db/`) | MongoDB connection client management, connection pooling | PyMongo, Config/Settings | Business models, controllers |
| **Util** (`app/util/`) | Reusable helpers (JWT auth, date transformation, response envelope) | Standard library, minimal libraries | Controllers, circular imports |

---

## 2. Python Standards & Conventions

### 2.1 Language & Typing
- **Target Version**: Python 3.10+ (modern syntax standards).
- **Type Hints**: All function signatures (controllers, models, utilities) **must** include type annotations for arguments and return values.
  ```python
  # Good: Modern union syntax and return types
  def find_one(model_id: str) -> dict | None:
      ...

  # Avoid: Untyped or legacy typing
  def find_one(model_id):
      ...
  ```
- **Union Types**: Use `X | Y` instead of `Optional[X]` or `Union[X, Y]`.
- **Collections**: Use built-in generics `list[str]`, `dict[str, Any]` rather than `typing.List`, `typing.Dict`.

### 2.2 Naming Conventions (PEP 8)
- **Files & Modules**: `snake_case.py` (e.g. `property_controller.py`, `due_model.py`, `format_helper.py`).
- **Classes**: `PascalCase` (e.g. `PropertyCreate`, `TokenPayload`, `AppSettings`).
- **Functions & Methods**: `snake_case()` (e.g. `find_all()`, `create_access_token()`).
- **Variables**: `snake_case` (e.g. `query_filter`, `updated_property`).
- **Constants**: `UPPER_SNAKE_CASE` (e.g. `ACCESS_TOKEN_EXPIRE_MINUTES`, `DATABASE_NAME`).

### 2.3 Import Ordering
Group imports in the following order, separated by a single blank line:
1. Standard library imports (`os`, `datetime`, `typing`)
2. Third-party library imports (`fastapi`, `pydantic`, `pymongo`, `jwt`)
3. Local application imports (`app.schema`, `..util.response_wrapper`)

*Avoid wildcard imports (`from module import *`).*

---

## 3. FastAPI Standards

### 3.1 Endpoint Declarations & Router Organization
- Each domain entity must have its own router in `app/controller/<entity>_controller.py`.
- Instantiate routers without hardcoded prefix in the controller:
  ```python
  router = APIRouter()
  ```
- Register routers in `app/main.py` with standard API versioning and OpenAPI tags:
  ```python
  app.include_router(property_router, prefix="/api/v1", tags=["Property"])
  ```

### 3.2 Synchronous vs Asynchronous Functions
> **CRITICAL**: Because this codebase uses synchronous `pymongo` for database operations, **endpoints calling PyMongo must be defined with standard `def`, NOT `async def`**.
>
> In FastAPI, `def` endpoints are automatically offloaded to a background threadpool, avoiding blocking the main event loop. Using `async def` with synchronous PyMongo will block the entire server process.

```python
# Correct for PyMongo (offloaded to threadpool automatically)
@router.get("/properties")
def find_all(_current_user: Annotated[User, Depends(get_current_user)]):
    results = repository.find_all()
    return api_response(data=results, message="Property found" if results else "No property found")

# Avoid: Blocking the asyncio event loop
@router.get("/properties")
async def find_all(...):
    results = repository.find_all()  # BLOCKS EVENT LOOP
    return ...
```

### 3.3 Dependency Injection
- Use `Annotated` with `Depends` for authentication, database sessions, and query/header dependencies:
  ```python
  from typing import Annotated
  from fastapi import Depends

  CurrentActiveUser = Annotated[User, Depends(get_current_user)]

  @router.get("/properties")
  def get_properties(current_user: CurrentActiveUser):
      ...
  ```

### 3.4 HTTP Status Codes & REST Semantics
- Use explicit `fastapi.status` constants:
  - `GET`: Default `200 OK`
  - `POST`: `status.HTTP_201_CREATED`
  - `DELETE`: `status.HTTP_200_OK` (when returning message wrapper) or `status.HTTP_204_NO_CONTENT`
  - `PATCH` / `PUT`: `200 OK`
- Use proper HTTP error exceptions:
  ```python
  raise HTTPException(
      status_code=status.HTTP_404_NOT_FOUND,
      detail="Property not found"
  )
  ```

### 3.5 Unified Response Wrapper
All controller endpoints should adhere to the established JSON response envelope `api_response()`:
```python
{
    "status": true,
    "message": "Property saved successfully",
    "data": { ... },
    "error": null
}
```

---

## 4. Pydantic (v2) Standards

### 4.1 Schema Definition & Validation
- Inherit from `pydantic.BaseModel`.
- Use `Field()` for constraints, documentation, and boundary validation:
  ```python
  from datetime import date
  from pydantic import BaseModel, Field

  class Property(BaseModel):
      name: str = Field(min_length=3, max_length=100, description="Property legal name")
      address: str | None = Field(default=None, min_length=10, max_length=250)
      current_tenant: int | None = Field(default=None, ge=0)
      max_tenant: int | None = Field(default=None, gt=0)
      acquired_date: date | None = Field(default=None)
      stand_by: bool | None = Field(default=None)
  ```

### 4.2 Handling Frontend CamelCase vs Backend Snake_Case
To keep Python code idiomatic (`snake_case`) while maintaining compatibility with the frontend (`camelCase`), configure `alias_generator` with `ConfigDict`:
```python
from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

class CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )
```

### 4.3 Serialization Methods
- Use Pydantic v2 methods:
  - `model.model_dump()` instead of deprecated `.dict()`.
  - `model.model_dump_json()` instead of deprecated `.json()`.
  - `Model.model_validate(obj)` instead of deprecated `Model.parse_obj(obj)`.

### 4.4 Schema Segregation (DTO Pattern)
Separate schemas according to lifecycle phase:
1. `EntityBase`: Shared common fields.
2. `EntityCreate`: Required fields for creation.
3. `EntityUpdate`: All fields optional for partial updates (`PATCH`).
4. `EntityResponse`: Shape returned to client including ID and formatted fields.

---

## 5. Uvicorn & Server Lifecycle

### 5.1 Lifespan Context Manager
Use FastAPI's `lifespan` handler (introduced in FastAPI / Starlette) rather than deprecated `@app.on_event("startup")` and `@app.on_event("shutdown")`:
```python
from contextlib import asynccontextmanager
from fastapi import FastAPI
from .db.database import close_db_connection, init_db_connection

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize client / check connectivity
    init_db_connection()
    yield
    # Shutdown: Close connections cleanly
    close_db_connection()

app = FastAPI(lifespan=lifespan)
```

### 5.2 Uvicorn Execution Settings
- **Development**:
  ```bash
  uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
  ```
- **Production (Containers / Virtual Machines)**:
  ```bash
  uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4 --proxy-headers --forwarded-allow-ips "*"
  ```
- Never commit execution commands with hardcoded ports or secret flags in version control.

---

## 6. Database (MongoDB / PyMongo) Guidelines

### 6.1 Soft Delete Integrity
All standard queries (`find_all`, `find_one`) must respect soft-deleted documents:
```python
ACTIVE_FILTER = {
    "$or": [
        {"deleted": {"$exists": False}},
        {"deleted": False}
    ]
}
```

### 6.2 ObjectId Validation
Always validate an ID before instantiating `ObjectId(model_id)` to avoid uncaught `BSONError`:
```python
from bson import ObjectId
from bson.errors import InvalidId

def is_valid_object_id(model_id: str) -> bool:
    return ObjectId.is_valid(model_id)
```

### 6.3 Field Sanitization
- Remove `None` values prior to persisting updates (`format_db_fields`) so that existing values are not unintentionally overwritten by empty fields in partial updates.
- Ensure `_id` is converted to a string (`str(doc["_id"])`) before sending responses to the UI.

---

## 7. Security & Configuration Standards

### 7.1 Configuration Management
- Use `pydantic-settings` with Pydantic v2 `SettingsConfigDict` to parse and validate environment variables with strict typing:
  ```python
  from pydantic_settings import BaseSettings, SettingsConfigDict

  class Settings(BaseSettings):
      database_url: str
      secret_key: str
      algorithm: str = "HS256"
      access_token_expire_minutes: int = 15

      model_config = SettingsConfigDict(
          env_file=".env",
          env_file_encoding="utf-8",
          extra="ignore"
      )
  ```
- Keep all secrets in `.env`.
- Ensure `.env-template` is maintained with placeholder keys whenever a new environment variable is introduced.

### 7.2 Passwords & Security Best Practices
- **Password Hashing**: While the legacy implementation uses `passlib`, note that `passlib` is unmaintained and causes compatibility issues with modern `bcrypt>=4.0`. For new development or refactoring, adopt `pwdlib` (the modern standard recommended by official FastAPI documentation) or direct `bcrypt`.
- **JWT Handling**: JWT tokens must contain an expiration claim (`exp`), subject claim (`sub`), and be signed using an algorithm configured via environment variables (`HS256` or asymmetric `RS256`).
- **CORS**: Avoid wildcard origins with credentials enabled (`allow_credentials=True` with `allow_origins=["*"]`). Explicitly list allowed frontend origins via environment configuration.

---

## 8. Testing Standards

### 8.1 Structure & Tools
- Test framework: `pytest`.
- Mocking library for MongoDB: `mongomock`.
- Place unit tests under `test/unit/` mirroring the `app/` folder hierarchy (`test/unit/model/`, `test/unit/controller/`).

### 8.2 Testing Conventions
- Use fixtures for mock collections and test clients.
- Follow the **AAA** pattern:
  - **Arrange**: Set up mock database records and input data.
  - **Act**: Execute the function under test.
  - **Assert**: Verify return data, status, and side-effects.
- Test both happy paths and edge cases (e.g. invalid IDs, soft-deleted items, missing fields).

---

## 9. Code Quality & Tooling Standards

### 9.1 Modern Linting and Formatting
- **Ruff**: Recommended for high-performance formatting and linting (replaces Flake8, Black, isort, and pyupgrade in one tool).
- **Line Endings**: Always use **LF (`\n`)** line endings across all files; never use CRLF (`\r\n`).
- **Line Length**: 88 to 100 characters max.
- **Type Checking**: Strict type annotations checked with `mypy` or `pyright`.
- **Pre-commit**: Utilize pre-commit hooks or CI checks to enforce formatting and prevent commits with unformatted files or unresolved type errors.
