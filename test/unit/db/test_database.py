import importlib
import pymongo
import pytest
import app.db.database as database


@pytest.fixture(autouse=True)
def restore_database_module():
    original_client = getattr(database, "client", None)
    original_db = getattr(database, "db", None)
    original_conn = database.CONNECTION_STRING
    yield
    database.client = original_client
    database.db = original_db
    database.CONNECTION_STRING = original_conn


def test_database_initializes_client_and_db_from_env(monkeypatch):
    captured = {}
    fake_db = object()

    class FakeClient:
        def __init__(self, conn_str):
            captured["conn_str"] = conn_str

        def __getitem__(self, name):
            captured["db_name"] = name
            return fake_db

    monkeypatch.setenv("DATABASE_URL", "mongodb://testhost:27017")
    monkeypatch.setattr(pymongo, "MongoClient", FakeClient)

    reloaded = importlib.reload(database)

    assert reloaded.DATABASE_NAME == "prop-mgmt"
    assert reloaded.CONNECTION_STRING == "mongodb://testhost:27017"
    assert captured == {
        "conn_str": "mongodb://testhost:27017",
        "db_name": "prop-mgmt",
    }
    assert reloaded.db is fake_db


def test_database_defaults_connection_string_to_empty_when_unset(monkeypatch):
    captured = {}

    class FakeClient:
        def __init__(self, conn_str):
            captured["conn_str"] = conn_str

        def __getitem__(self, name):
            return {"name": name}

    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setattr("dotenv.find_dotenv", lambda: "")
    monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: False)
    monkeypatch.setattr(pymongo, "MongoClient", FakeClient)

    reloaded = importlib.reload(database)

    assert reloaded.CONNECTION_STRING == ""
    assert captured["conn_str"] == ""


def test_database_logs_error_when_connection_fails(monkeypatch, capsys):
    def failing_client(_conn_str):
        raise RuntimeError("connection failed")

    monkeypatch.setenv("DATABASE_URL", "mongodb://badhost:27017")
    monkeypatch.setattr(pymongo, "MongoClient", failing_client)

    importlib.reload(database)

    captured_out = capsys.readouterr().out
    assert "Error connecting to MongoDB: connection failed" in captured_out
