from unittest.mock import MagicMock
from fastapi import status
import app.controller.tenant_controller as controller


def test_get_tenants(client, monkeypatch):
    mock_tenants = [{"_id": "64f1a2b3c4d5e6f7a8b9c0d1", "firstName": "Alice", "lastName": "Smith"}]
    monkeypatch.setattr(controller.repository, "find_all", lambda *args: mock_tenants)

    res = client.get("/api/v1/tenants")
    assert res.status_code == status.HTTP_200_OK
    body = res.json()
    assert body["status"] is True
    assert len(body["data"]) == 1
    assert body["data"][0]["firstName"] == "Alice"


def test_save_tenant(client, monkeypatch):
    mock_result = MagicMock()
    mock_result.inserted_id = "64f1a2b3c4d5e6f7a8b9c0d3"
    monkeypatch.setattr(controller.repository, "save", lambda _: mock_result)

    payload = {
        "firstName": "Robert",
        "middleName": "Lee",
        "lastName": "Johnson",
        "property": "Prop-Alpha",
        "moveInDate": "2026-03-01",
        "rentAmount": 1800
    }
    res = client.post("/api/v1/tenants", json=payload)
    assert res.status_code == status.HTTP_201_CREATED
    body = res.json()
    assert body["status"] is True
    assert body["data"]["_id"] == "64f1a2b3c4d5e6f7a8b9c0d3"


def test_delete_tenant(client, monkeypatch):
    monkeypatch.setattr(controller.repository, "delete", lambda _: None)

    res = client.delete("/api/v1/tenants/64f1a2b3c4d5e6f7a8b9c0d1")
    assert res.status_code == status.HTTP_204_NO_CONTENT
