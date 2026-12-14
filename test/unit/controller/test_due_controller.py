import pytest
from unittest.mock import MagicMock
from fastapi import status
import app.controller.due_controller as controller


def test_get_dues(client, monkeypatch):
    mock_dues = [{"_id": "64f1a2b3c4d5e6f7a8b9c0d1", "property": "Prop-1", "totalAmount": 1200.0}]
    monkeypatch.setattr(controller.repository, "find_all", lambda *args: mock_dues)

    res = client.get("/api/v1/dues")
    assert res.status_code == status.HTTP_200_OK
    body = res.json()
    assert body["status"] is True
    assert len(body["data"]) == 1


def test_get_dues_forwards_name_and_property_filters(client, monkeypatch):
    captured = {}

    def fake_find_all(name=None, property=None):
        captured["name"] = name
        captured["property"] = property
        return [{"_id": "64f1a2b3c4d5e6f7a8b9c0d1", "name": name, "property": property}]

    monkeypatch.setattr(controller.repository, "find_all", fake_find_all)

    res = client.get("/api/v1/dues?name=Alice&property=Prop-1")
    assert res.status_code == status.HTTP_200_OK
    assert captured == {"name": "Alice", "property": "Prop-1"}
    assert len(res.json()["data"]) == 1


def test_get_public_dues_forwards_name_and_property_filters(unauthenticated_client, monkeypatch):
    captured = {}

    def fake_find_all(name=None, property=None):
        captured["name"] = name
        captured["property"] = property
        return [{"_id": "64f1a2b3c4d5e6f7a8b9c0d1", "name": name, "property": property}]

    monkeypatch.setattr(controller.repository, "find_all", fake_find_all)

    res = unauthenticated_client.get("/api/v1/public/dues?name=Bob&property=Prop-2")
    assert res.status_code == status.HTTP_200_OK
    assert captured == {"name": "Bob", "property": "Prop-2"}
    assert len(res.json()["data"]) == 1


@pytest.mark.parametrize(
    "query_string",
    [
        "",
        "?name=Bob",
        "?property=Prop-2",
        "?name=&property=Prop-2",
        "?name=Bob&property=",
        "?name=%20%20&property=Prop-2",
        "?name=Bob&property=%20%20",
    ],
)
def test_get_public_dues_returns_no_data_when_name_or_property_blank(
    unauthenticated_client, monkeypatch, query_string
):
    called = False

    def fail_if_called(*_args):
        nonlocal called
        called = True
        return [{"_id": "1", "name": "Bob"}]

    monkeypatch.setattr(controller.repository, "find_all", fail_if_called)

    res = unauthenticated_client.get(f"/api/v1/public/dues{query_string}")
    assert res.status_code == status.HTTP_200_OK
    body = res.json()
    assert body["status"] is True
    assert body["message"] == "No due found"
    assert body["data"] == []
    assert called is False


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
