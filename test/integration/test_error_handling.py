import pytest
from fastapi import status


@pytest.mark.integration
def test_validation_error_returns_422(authenticated_client):
    # Invalid property payload: name is too short (min_length=5)
    invalid_payload = {
        "name": "Ab",
        "currentTenant": -5  # ge=0 violation
    }
    res = authenticated_client.post("/api/v1/properties", json=invalid_payload)
    assert res.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    body = res.json()
    assert "detail" in body
    assert any("name" in str(err) for err in body["detail"])


@pytest.mark.integration
def test_all_endpoints_reject_unauthenticated_requests(unauthenticated_client):
    endpoints = [
        "/api/v1/properties",
        "/api/v1/tenants",
        "/api/v1/dues",
        "/api/v1/payments",
        "/api/v1/exclusions"
    ]
    for endpoint in endpoints:
        res = unauthenticated_client.get(endpoint)
        assert res.status_code == status.HTTP_401_UNAUTHORIZED, f"Expected 401 on {endpoint}"


@pytest.mark.integration
def test_health_check_endpoint(unauthenticated_client):
    res = unauthenticated_client.get("/api/health")
    assert res.status_code == status.HTTP_200_OK
    assert res.json() == "ok"
