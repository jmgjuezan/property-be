from bson import ObjectId
from datetime import date, datetime, timezone
from app.util.format_helper import format_db_fields, format_ui_field, format_ui_fields


def test_format_db_fields_removes_none_values():
    model = {
        "name": "Property 1",
        "description": None,
        "acquiredDate": date(2026, 1, 1),
        "notes": None,
        "currentTenant": 0,
        "standBy": False,
    }
    cleaned = format_db_fields(model, ["acquiredDate"])
    assert "description" not in cleaned
    assert "notes" not in cleaned
    assert cleaned["name"] == "Property 1"
    assert cleaned["currentTenant"] == 0
    assert cleaned["standBy"] is False
    assert cleaned["acquiredDate"] == datetime(2026, 1, 1, tzinfo=timezone.utc)


def test_format_ui_field_converts_objectid_to_string():
    oid = ObjectId()
    doc = {
        "_id": oid,
        "name": "Unit 4B",
        "acquiredDate": datetime(2026, 2, 15, tzinfo=timezone.utc),
    }
    formatted = format_ui_field(doc, ["acquiredDate"])
    assert formatted["_id"] == str(oid)
    assert isinstance(formatted["_id"], str)
    assert formatted["acquiredDate"] == date(2026, 2, 15)


def test_format_ui_fields_processes_list():
    oid1 = ObjectId()
    oid2 = ObjectId()
    docs = (doc for doc in [
        {"_id": oid1, "name": "A"},
        {"_id": oid2, "name": "B"}
    ])
    formatted_list = format_ui_fields(docs, [])
    assert len(formatted_list) == 2
    assert formatted_list[0]["_id"] == str(oid1)
    assert formatted_list[1]["_id"] == str(oid2)


def test_format_ui_fields_handles_empty_iterable():
    assert format_ui_fields([], ["acquiredDate"]) == []
