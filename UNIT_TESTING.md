# Unit Testing Standards & Guidelines

This document outlines the testing architecture, standards, patterns, and best practices for writing unit tests in the `property-be` FastAPI backend application.

---

## 1. Testing Philosophy & Objectives

- **Isolation**: Each unit test must execute independently without reliance on external services, live databases, or network connections.
- **Determinism**: Tests must yield identical results across all runs and environments (local, CI/CD, containerized).
- **Speed**: In-memory mocks (`mongomock`) and FastAPI's `TestClient` ensure suites run in seconds.
- **Pattern**: Every test function follows the **AAA (Arrange, Act, Assert)** pattern.

---

## 2. Directory Structure

Tests are organized under `test/`, mirroring the `app/` hierarchy:

```
test/
├── conftest.py                     # Shared global fixtures (mock DB, auth, test client)
├── unit/
│   ├── controller/                 # HTTP endpoint tests, status codes, auth overrides
│   │   ├── test_property_controller.py
│   │   ├── test_due_controller.py
│   │   ├── test_tenant_controller.py
│   │   └── ...
│   ├── model/                      # MongoDB CRUD & soft-delete query logic
│   │   ├── test_property_model.py
│   │   └── ...
│   ├── schema/                     # Pydantic v2 validation, constraints, serialization
│   │   ├── test_property_schema.py
│   │   └── ...
│   └── util/                       # Helper functions (JWT, password, date converters)
│       ├── test_security_helper.py
│       ├── test_date_helper.py
│       └── ...
└── __init__.py
```

---

## 3. Global Fixtures (`test/conftest.py`)

Centralize shared fixtures in `test/conftest.py` so they are automatically discovered by `pytest` across all test modules.

```python
# test/conftest.py
import mongomock
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.controller.security_controller import get_current_user
from app.schema.user_schema import User


@pytest.fixture
def mock_db():
    """Provides an isolated in-memory MongoDB database."""
    client = mongomock.MongoClient()
    db = client["prop-mgmt"]
    return db


@pytest.fixture
def mock_user():
    """Returns a dummy authenticated user object."""
    return User(
        id="64f1a2b3c4d5e6f7a8b9c0d1",
        username="test_admin",
        email="admin@test.com",
    )


@pytest.fixture
def client(mock_user):
    """
    FastAPI TestClient with authentication automatically overridden.
    Cleaned up automatically after test execution.
    """
    app.dependency_overrides[get_current_user] = lambda: mock_user
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def unauthenticated_client():
    """FastAPI TestClient without dependency overrides to verify 401s."""
    app.dependency_overrides.clear()
    with TestClient(app) as test_client:
        yield test_client
```

---

## 4. Layer-Specific Testing Standards

### 4.1 Model Layer Testing (`test/unit/model/`)

Model tests verify database operations (PyMongo queries), field serialization, and soft-delete business logic using `mongomock`.

#### Standards:
- Patch the target module's `collection` attribute with `mock_db[table_name]`.
- Always assert soft-delete behavior: verify deleted items have `{"deleted": True}` and are excluded from `find_all()` and `find_one()`.
- Convert MongoDB `ObjectId` properly.

```python
# test/unit/model/test_property_model.py
import pytest
from bson import ObjectId
import app.model.property_model as property_model


@pytest.fixture(autouse=True)
def setup_collection(mock_db, monkeypatch):
    collection = mock_db[property_model.table]
    monkeypatch.setattr(property_model, "collection", collection)
    return collection


def test_find_all_excludes_soft_deleted_records(setup_collection):
    # Arrange
    active_doc = {"name": "Active Villa", "deleted": False}
    deleted_doc = {"name": "Old Villa", "deleted": True}
    setup_collection.insert_many([active_doc, deleted_doc])

    # Act
    results = property_model.find_all()

    # Assert
    assert len(results) == 1
    assert results[0]["name"] == "Active Villa"


def test_delete_marks_record_as_deleted(setup_collection):
    # Arrange
    inserted = setup_collection.insert_one({"name": "Downtown Condo"})
    model_id = str(inserted.inserted_id)

    # Act
    property_model.delete(model_id)

    # Assert
    raw_doc = setup_collection.find_one({"_id": ObjectId(model_id)})
    assert raw_doc["deleted"] is True
```

---

### 4.2 Controller Layer Testing (`test/unit/controller/`)

Controller tests verify HTTP routing, status codes, response envelope format (`api_response`), and authentication guards.

#### Standards:
- Use `TestClient`.
- Mock or monkeypatch underlying model calls if testing the controller in pure isolation, or use the `mock_db` fixture.
- Verify status codes (e.g. `201 CREATED`, `200 OK`, `401 UNAUTHORIZED`, `404 NOT_FOUND`).
- Verify response envelope keys: `status`, `message`, `data`, `error`.

```python
# test/unit/controller/test_property_controller.py
from fastapi import status


def test_get_properties_returns_success_envelope(client, monkeypatch):
    # Arrange
    fake_properties = [{"_id": "507f1f77bcf86cd799439011", "name": "Sunset Apartment"}]
    import app.controller.property_controller as controller
    monkeypatch.setattr(controller.repository, "find_all", lambda: fake_properties)

    # Act
    response = client.get("/api/v1/properties")

    # Assert
    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    assert body["status"] is True
    assert body["message"] == "Property found"
    assert len(body["data"]) == 1
    assert body["data"][0]["name"] == "Sunset Apartment"


def test_get_properties_requires_authentication(unauthenticated_client):
    # Act
    response = unauthenticated_client.get("/api/v1/properties")

    # Assert
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
```

---

### 4.3 Schema Layer Testing (`test/unit/schema/`)

Schema tests verify Pydantic v2 validation rules, field constraints, type conversions, and aliases.

#### Standards:
- Test valid payloads parse without errors.
- Test missing required fields and boundary violations raise `pydantic.ValidationError`.
- Test serialization methods (`model_dump()`, camelCase aliases).

```python
# test/unit/schema/test_property_schema.py
import pytest
from datetime import date
from pydantic import ValidationError
from app.schema.property_schema import Property


def test_property_valid_payload():
    # Arrange & Act
    prop = Property(
        name="Maple Leaf Apartments",
        address="1234 Main Street, City Center",
        currentTenant=5,
        maxTenant=10,
        acquiredDate=date(2025, 1, 1),
        standBy=False
    )

    # Assert
    assert prop.name == "Maple Leaf Apartments"
    assert prop.currentTenant == 5


def test_property_name_too_short_raises_validation_error():
    # Arrange & Act & Assert
    with pytest.raises(ValidationError) as exc_info:
        Property(name="Ab")  # min_length is 5

    assert "String should have at least 5 characters" in str(exc_info.value)


def test_property_negative_tenant_raises_validation_error():
    with pytest.raises(ValidationError) as exc_info:
        Property(name="Valid Property Name", currentTenant=-1)

    assert "Input should be greater than or equal to 0" in str(exc_info.value)
```

---

### 4.4 Utility Layer Testing (`test/unit/util/`)

Utility tests verify pure helper functions (JWT token creation/verification, password hashing, date formatters).

```python
# test/unit/util/test_security_helper.py
from app.util.security_helper import create_access_token, verify_password, get_password_hash
import jwt
import os


def test_password_hashing_and_verification():
    raw_password = "supersecretpassword123"
    hashed = get_password_hash(raw_password)

    assert hashed != raw_password
    assert verify_password(raw_password, hashed) is True
    assert verify_password("wrongpassword", hashed) is False


def test_create_access_token():
    payload = {"sub": "john_doe"}
    token = create_access_token(payload)

    assert isinstance(token, str)
    decoded = jwt.decode(token, os.getenv("SECRET_KEY", ""), algorithms=[os.getenv("ALGORITHM", "HS256")])
    assert decoded["sub"] == "john_doe"
    assert "exp" in decoded
```

---

## 5. Test Naming & Assertion Conventions

### 5.1 Naming Pattern
Name test functions following the structure:
`test_<function_or_endpoint>_<scenario>_<expected_behavior>`

**Examples:**
* `test_find_one_with_valid_id_returns_record()`
* `test_find_one_with_invalid_id_returns_no_record()`
* `test_save_property_with_missing_name_raises_422()`
* `test_delete_property_unauthenticated_returns_401()`

### 5.2 Assertion Best Practices
- Keep assertions targeted to the test's scenario.
- Avoid multiple assertions testing completely unrelated functionality in a single test.
- Check both HTTP status codes and response bodies in controller tests.

---

## 6. Useful Test Commands

Execute all test commands from the project root inside the virtual environment:

```bash
# Run all unit tests
pytest

# Run with verbose output
pytest -v

# Run only unit tests
pytest test/unit

# Run a specific test module
pytest test/unit/model/test_property_model.py

# Run a specific test function
pytest test/unit/model/test_property_model.py -k "test_delete_property"

# Run tests and show stdout (print statements / logs)
pytest -s

# Generate coverage report (terminal)
pytest --cov=app --cov-report=term-missing

# Generate HTML coverage report
pytest --cov=app --cov-report=html
```

---

## 7. Quality Gates & CI Recommendations

1. **Zero External Calls**: Tests must never connect to live MongoDB clusters or third-party APIs.
2. **Coverage Target**: Aim for **>= 80%** test coverage across `app/model`, `app/controller`, `app/schema`, and `app/util`.
3. **Pre-push Check**: Run `pytest` before every commit or PR to ensure no regressions are introduced.
