from unittest.mock import MagicMock
from fastapi import status
import app.controller.due_controller as controller


def test_get_dues(client, monkeypatch):
    mock_dues = [{"_id": "64f1a2b3c4d5e6f7a8b9c0d1", "property": "Prop-1", "totalAmount": 1200.0}]
    monkeypatch.setattr(controller.repository, "find_all", lambda: mock_dues)

    res = client.get("/api/v1/dues")
    assert res.status_code == status.HTTP_200_OK
    body = res.json()
    assert body["status"] is True
    assert len(body["data"]) == 1


def test_save_due(client, monkeypatch):
    mock_result = MagicMock()
    mock_result.inserted_id = "64f1a2b3c4d5e6f7a8b9c0d4"
    monkeypatch.setattr(controller.repository, "save", lambda _: mock_result)

    payload = {
        "property": "Prop-1",
        "totalAmount": 1500.0,
        "dueDate": "2026-05-01",
        "dueFor": "May 2026"
    }
    res = client.post("/api/v1/dues", json=payload)
    assert res.status_code == status.HTTP_201_CREATED
    body = res.json()
    assert body["status"] is True
    assert body["data"]["_id"] == "64f1a2b3c4d5e6f7a8b9c0d4"


def test_delete_due(client, monkeypatch):
    monkeypatch.setattr(controller.repository, "delete", lambda _: None)

    res = client.delete("/api/v1/dues/64f1a2b3c4d5e6f7a8b9c0d1")
    assert res.status_code == status.HTTP_204_NO_CONTENT
