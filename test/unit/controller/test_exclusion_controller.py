from unittest.mock import MagicMock
from fastapi import status
import app.controller.exclusion_controller as controller


def test_get_exclusions(client, monkeypatch):
    mock_exclusions = [{"_id": "64f1a2b3c4d5e6f7a8b9c0d1", "name": "Tenant-1", "property": "Prop-1"}]
    monkeypatch.setattr(controller.repository, "find_all", lambda *args: mock_exclusions)

    res = client.get("/api/v1/exclusions")
    assert res.status_code == status.HTTP_200_OK
    body = res.json()
    assert body["status"] is True
    assert len(body["data"]) == 1


def test_save_exclusion(client, monkeypatch):
    mock_result = MagicMock()
    mock_result.inserted_id = "64f1a2b3c4d5e6f7a8b9c0d6"
    monkeypatch.setattr(controller.repository, "save", lambda _: mock_result)

    payload = {
        "name": "Jane Tenant",
        "property": "Building B",
        "exclusionDate": "2026-07-04"
    }
    res = client.post("/api/v1/exclusions", json=payload)
    assert res.status_code == status.HTTP_201_CREATED
    body = res.json()
    assert body["status"] is True
    assert body["data"]["_id"] == "64f1a2b3c4d5e6f7a8b9c0d6"


def test_delete_exclusion(client, monkeypatch):
    monkeypatch.setattr(controller.repository, "delete", lambda _: None)

    res = client.delete("/api/v1/exclusions/64f1a2b3c4d5e6f7a8b9c0d1")
    assert res.status_code == status.HTTP_204_NO_CONTENT
