# Integration Testing Standards & Guidelines

This document establishes the architecture, standards, and best practices for writing and maintaining **Integration Tests** in the `property-be` FastAPI backend application.

---

## 1. Overview & Scope

While **unit tests** isolate individual functions and mock the database, **integration tests** validate how multiple application components work together across the full HTTP request-response cycle:

```
HTTP Client (TestClient / HTTPX)
       │
       ▼
  FastAPI App (Lifespan, Middleware, CORS)
       │
       ▼
Controller Layer (Routing, Path/Query Params, Auth Guards)
       │
       ▼
  Schema Layer (Pydantic v2 Request/Response Validation)
       │
       ▼
   Model Layer (Persistence & Format Conversions)
       │
       ▼
MongoDB Database (Real Test Database or Containerized Mongo)
```

### Key Objectives
* **Real Authentication Flow**: Test logging in via `/login`, receiving real JWT tokens, and accessing protected endpoints with valid/invalid bearer credentials.
* **Full Data Lifecycle**: Verify that creating, reading, updating, and deleting records persists correctly in MongoDB and enforces soft-deletion rules across layers.
* **Database & Serialization Integrity**: Ensure BSON `ObjectId` and `datetime` types are correctly translated between MongoDB, Pydantic schemas, and JSON responses.

---

## 2. Directory Structure

Integration tests are separated from unit tests under `test/integration/`:

```
test/
├── unit/                           # Isolated unit tests (mocked DB)
├── integration/                    # End-to-end integration tests
│   ├── conftest.py                 # Integration-specific fixtures (test DB, real auth)
│   ├── test_auth_workflow.py       # Login, token expiration, unauthorized access
│   ├── test_property_lifecycle.py  # Full Property CRUD and soft-delete verification
│   ├── test_tenant_lifecycle.py    # Tenant creation, updates, and property relations
│   ├── test_payment_workflow.py    # Dues and payments end-to-end flow
│   └── test_error_handling.py      # 400, 401, 404, 422 full pipeline responses
└── conftest.py                     # Root configuration
```

---

## 3. Database Strategy for Integration Tests

Integration tests require a real MongoDB engine to validate indexes, sorting, query operators (`$or`, `$set`, `$exists`), and BSON `ObjectId` behavior.

### 3.1 Test Database Isolation
* **Never run integration tests against development or production databases.**
* Set an isolated test database name via environment variables:
  ```env
  DATABASE_URL=mongodb://localhost:27017
  DATABASE_NAME=prop-mgmt-test
  ```
* Clean collection data before or after each test to ensure determinism without dropping the entire database.

### 3.2 Running MongoDB for Tests
1. **Local Docker Container**:
   ```bash
   docker run -d --name prop-mongo-test -p 27017:27017 mongo:7.0
   ```
2. **Automated Testcontainers (CI / Automated Local)**:
   Using `testcontainers-mongodb` spins up and tears down an ephemeral Docker container automatically during the test session.

---

## 4. Integration Test Fixtures (`test/integration/conftest.py`)

The integration `conftest.py` sets up the real database connection, seeds a test user, and provides an HTTP client with genuine JWT authentication.

```python
# test/integration/conftest.py
import os
import pymongo
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db.database import db
from app.util.security_helper import get_password_hash, create_access_token

TEST_DB_NAME = "prop-mgmt-test"


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    """Verify we are connected to the test database and clean up after session."""
    client = pymongo.MongoClient(os.getenv("DATABASE_URL", "mongodb://localhost:27017"))
    test_db = client[TEST_DB_NAME]
    
    # Ensure test environment points to test database
    import app.db.database as db_module
    db_module.db = test_db
    
    yield test_db

    # Clean up test database after all tests complete
    client.drop_database(TEST_DB_NAME)
    client.close()


@pytest.fixture(autouse=True)
def clean_collections(setup_test_database):
    """Wipe collection documents between tests to ensure test isolation."""
    yield
    for collection_name in setup_test_database.list_collection_names():
        setup_test_database[collection_name].delete_many({})


@pytest.fixture
def test_user(setup_test_database):
    """Seeds a test user with a hashed password in MongoDB."""
    user_data = {
        "username": "integration_tester",
        "email": "tester@example.com",
        "password": get_password_hash("TestPassword123!"),
    }
    setup_test_database["users"].insert_one(user_data)
    return user_data


@pytest.fixture
def authenticated_client(test_user):
    """
    Returns a TestClient with a real JWT Bearer token generated from the seeded user.
    """
    token = create_access_token(data={"sub": test_user["username"]})
    with TestClient(app) as client:
        client.headers.update({"Authorization": f"Bearer {token}"})
        yield client


@pytest.fixture
def unauthenticated_client():
    """Returns a bare TestClient without credentials."""
    with TestClient(app) as client:
        yield client
```

---

## 5. End-to-End Test Examples

### 5.1 Full CRUD & Soft-Delete Lifecycle Test

This test verifies the entire pipeline: saving a property via HTTP POST, retrieving it, updating it via PATCH, soft-deleting it via DELETE, and asserting it is excluded from future queries.

```python
# test/integration/test_property_lifecycle.py
import pytest
from fastapi import status


@pytest.mark.integration
def test_property_full_crud_lifecycle(authenticated_client):
    # -------------------------------------------------------------
    # 1. CREATE (POST /api/v1/properties)
    # -------------------------------------------------------------
    new_property_payload = {
        "name": "Integration Plaza",
        "address": "100 Innovation Boulevard, Tech City",
        "currentTenant": 2,
        "maxTenant": 10,
        "acquiredDate": "2026-01-15",
        "standBy": False
    }

    create_res = authenticated_client.post("/api/v1/properties", json=new_property_payload)
    assert create_res.status_code == status.HTTP_201_CREATED
    
    create_body = create_res.json()
    assert create_body["status"] is True
    assert "data" in create_body
    property_id = create_body["data"]["_id"]
    assert len(property_id) == 24

    # -------------------------------------------------------------
    # 2. READ (GET /api/v1/properties/{id})
    # -------------------------------------------------------------
    get_res = authenticated_client.get(f"/api/v1/properties/{property_id}")
    assert get_res.status_code == status.HTTP_200_OK
    get_body = get_res.json()
    assert get_body["data"]["name"] == "Integration Plaza"
    assert get_body["data"]["_id"] == property_id

    # -------------------------------------------------------------
    # 3. UPDATE (PATCH /api/v1/properties/{id})
    # -------------------------------------------------------------
    update_payload = {
        "name": "Integration Plaza - Renovated",
        "address": "100 Innovation Boulevard, Tech City",
        "currentTenant": 5,
        "maxTenant": 12,
        "acquiredDate": "2026-01-15",
        "standBy": False
    }

    patch_res = authenticated_client.patch(f"/api/v1/properties/{property_id}", json=update_payload)
    assert patch_res.status_code == status.HTTP_200_OK
    assert patch_res.json()["data"]["name"] == "Integration Plaza - Renovated"

    # -------------------------------------------------------------
    # 4. DELETE (DELETE /api/v1/properties/{id})
    # -------------------------------------------------------------
    delete_res = authenticated_client.delete(f"/api/v1/properties/{property_id}")
    assert delete_res.status_code in [status.HTTP_200_OK, status.HTTP_204_NO_CONTENT]

    # -------------------------------------------------------------
    # 5. VERIFY SOFT DELETE
    # -------------------------------------------------------------
    # Verify GET by ID no longer finds the property
    post_delete_get = authenticated_client.get(f"/api/v1/properties/{property_id}")
    assert post_delete_get.json()["data"] is None

    # Verify GET all no longer includes the property
    list_res = authenticated_client.get("/api/v1/properties")
    listed_ids = [item["_id"] for item in list_res.json()["data"]]
    assert property_id not in listed_ids
```

---

### 5.2 Real Authentication Workflow Test

Validates the complete `/login` endpoint against real MongoDB password hashes and tests token expiration and rejection.

```python
# test/integration/test_auth_workflow.py
import pytest
from fastapi import status


@pytest.mark.integration
def test_login_and_authenticated_access_flow(unauthenticated_client, test_user):
    # 1. Attempt login with wrong password
    bad_login_res = unauthenticated_client.post(
        "/login",
        data={"username": test_user["username"], "password": "WrongPassword"}
    )
    assert bad_login_res.status_code == status.HTTP_401_UNAUTHORIZED

    # 2. Login with correct credentials
    login_res = unauthenticated_client.post(
        "/login",
        data={"username": test_user["username"], "password": "TestPassword123!"}
    )
    assert login_res.status_code == status.HTTP_200_OK
    token_data = login_res.json()
    assert "access_token" in token_data
    assert token_data["token_type"] == "bearer"

    # 3. Access protected endpoint using the retrieved token
    token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    protected_res = unauthenticated_client.get("/api/v1/properties", headers=headers)
    assert protected_res.status_code == status.HTTP_200_OK
```

---

## 6. Pytest Configuration & Test Execution

### 6.1 Registering Custom Markers (`pytest.ini`)
Configure `pytest.ini` in the repository root to distinguish integration tests from fast unit tests:

```ini
# pytest.ini
[pytest]
testpaths = test
markers =
    unit: Fast in-memory unit tests with mocked database.
    integration: Slower tests hitting real test database and full HTTP pipeline.
```

### 6.2 CLI Commands

```bash
# Run ONLY integration tests
pytest test/integration -m integration

# Run integration tests with verbose logs and real output
pytest test/integration -v -s

# Run a specific integration test file
pytest test/integration/test_property_lifecycle.py

# Run both unit and integration tests together
pytest
```

---

## 7. CI/CD Pipeline Best Practices

When running integration tests in automated pipelines (e.g., GitHub Actions):

1. **Use Service Containers**: Run MongoDB alongside the test job.
   ```yaml
   services:
     mongodb:
       image: mongo:7.0
       ports:
         - 27017:27017
   ```
2. **Environment Variables**: Inject `DATABASE_URL=mongodb://localhost:27017` and a dummy `SECRET_KEY`.
3. **Fail-Fast Policy**: Run fast unit tests first (`pytest test/unit`); only trigger integration tests (`pytest test/integration`) if all unit tests pass.
