from unittest.mock import MagicMock
from fastapi import status
import app.controller.property_controller as controller


def test_get_properties_returns_list(client, monkeypatch):
    mock_data = [{"_id": "64f1a2b3c4d5e6f7a8b9c0d1", "name": "Ocean View Villa"}]
    monkeypatch.setattr(controller.repository, "find_all", lambda: mock_data)

    res = client.get("/api/v1/properties")
    assert res.status_code == status.HTTP_200_OK
    body = res.json()
    assert body["status"] is True
    assert body["message"] == "Property found"
    assert len(body["data"]) == 1
    assert body["data"][0]["name"] == "Ocean View Villa"


def test_get_properties_empty_returns_no_property_found(client, monkeypatch):
    monkeypatch.setattr(controller.repository, "find_all", lambda: [])

    res = client.get("/api/v1/properties")
    assert res.status_code == status.HTTP_200_OK
    body = res.json()
    assert body["message"] == "No property found"
    assert body["data"] == []


def test_get_property_by_id_short_id(client):
    res = client.get("/api/v1/properties/short_id_123")
    assert res.status_code == status.HTTP_200_OK
    body = res.json()
    assert body["message"] == "No property found"
    assert body["data"] is None


def test_save_property(client, monkeypatch):
    mock_insert_result = MagicMock()
    mock_insert_result.inserted_id = "64f1a2b3c4d5e6f7a8b9c0d2"
    monkeypatch.setattr(controller.repository, "save", lambda _: mock_insert_result)

    payload = {
        "name": "Grand Palace Heights",
        "address": "456 Imperial Road, Downtown District",
        "currentTenant": 3,
        "maxTenant": 8,
        "acquiredDate": "2026-02-01",
        "standBy": False
    }
    res = client.post("/api/v1/properties", json=payload)
    assert res.status_code == status.HTTP_201_CREATED
    body = res.json()
    assert body["status"] is True
    assert body["data"]["_id"] == "64f1a2b3c4d5e6f7a8b9c0d2"
    assert body["message"] == "Property saved successfully"


def test_delete_property(client, monkeypatch):
    monkeypatch.setattr(controller.repository, "delete", lambda _: None)

    res = client.delete("/api/v1/properties/64f1a2b3c4d5e6f7a8b9c0d1")
    assert res.status_code == status.HTTP_204_NO_CONTENT


def test_unauthenticated_request_rejected(unauthenticated_client):
    res = unauthenticated_client.get("/api/v1/properties")
    assert res.status_code == status.HTTP_401_UNAUTHORIZED


def test_get_private_property_by_id_keeps_address(client, monkeypatch):
    import app.service.property_service as property_service

    mock_doc = {
        "_id": "64f1a2b3c4d5e6f7a8b9c0d1",
        "name": "Ocean View Villa",
        "address": "123 Secret Beach Rd, Suite 100",
    }
    monkeypatch.setattr(property_service.repository, "find_one", lambda _: mock_doc)

    res = client.get("/api/v1/properties/64f1a2b3c4d5e6f7a8b9c0d1")
    assert res.status_code == status.HTTP_200_OK
    body = res.json()
    assert body["data"]["address"] == "123 Secret Beach Rd, Suite 100"


def test_get_public_property_by_id_sanitizes_address(unauthenticated_client, monkeypatch):
    import app.service.property_service as property_service

    mock_doc = {
        "_id": "64f1a2b3c4d5e6f7a8b9c0d1",
        "name": "Ocean View Villa",
        "address": "123 Secret Beach Rd, Suite 100",
    }
    monkeypatch.setattr(property_service.repository, "find_one", lambda _: mock_doc)

    res = unauthenticated_client.get("/api/v1/public/properties/64f1a2b3c4d5e6f7a8b9c0d1")
    assert res.status_code == status.HTTP_200_OK
    body = res.json()
    assert body["status"] is True
    assert body["message"] == "Property found"
    assert body["data"]["name"] == "Ocean View Villa"
    assert body["data"]["address"] == ""
    assert mock_doc["address"] == "123 Secret Beach Rd, Suite 100"


def test_get_public_property_by_id_not_found(unauthenticated_client, monkeypatch):
    import app.service.property_service as property_service

    monkeypatch.setattr(property_service.repository, "find_one", lambda _: None)

    res = unauthenticated_client.get("/api/v1/public/properties/64f1a2b3c4d5e6f7a8b9c0d1")
    assert res.status_code == status.HTTP_200_OK
    body = res.json()
    assert body["message"] == "No property found"
    assert body["data"] is None
