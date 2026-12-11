from bson import ObjectId
from datetime import date
from app.util.format_helper import format_db_fields, format_ui_field, format_ui_fields


def test_format_db_fields_removes_none_values():
    model = {
        "name": "Property 1",
        "description": None,
        "acquiredDate": date(2026, 1, 1),
        "notes": None
    }
    cleaned = format_db_fields(model, ["acquiredDate"])
    assert "description" not in cleaned
    assert "notes" not in cleaned
    assert cleaned["name"] == "Property 1"
    assert "acquiredDate" in cleaned


def test_format_ui_field_converts_objectid_to_string():
    oid = ObjectId()
    doc = {
        "_id": oid,
        "name": "Unit 4B"
    }
    formatted = format_ui_field(doc, [])
    assert formatted["_id"] == str(oid)
    assert isinstance(formatted["_id"], str)


def test_format_ui_fields_processes_list():
    oid1 = ObjectId()
    oid2 = ObjectId()
    docs = [
        {"_id": oid1, "name": "A"},
        {"_id": oid2, "name": "B"}
    ]
    formatted_list = format_ui_fields(docs, [])
    assert len(formatted_list) == 2
    assert formatted_list[0]["_id"] == str(oid1)
    assert formatted_list[1]["_id"] == str(oid2)
