from pydantic import BaseModel
from app.util.sanitize_helper import blank_sensitive_fields


class _DummySchema(BaseModel):
    name: str
    email: str


def test_blank_sensitive_fields_on_dict_does_not_mutate_original():
    original = {
        "_id": "123",
        "firstName": "John",
        "lastName": "Doe",
        "rentAmount": 1500,
    }
    sanitized = blank_sensitive_fields(original, ["firstName", "lastName", "missingField"])

    assert sanitized == {
        "_id": "123",
        "firstName": "",
        "lastName": "",
        "rentAmount": 1500,
    }
    assert "missingField" not in sanitized
    assert original["firstName"] == "John"


def test_blank_sensitive_fields_on_list_and_nested_structures():
    payload = [
        {
            "_id": "due-1",
            "name": "Alice",
            "totalAmount": 1000,
            "breakdown": [
                {"name": "Alice", "amount": 500},
                {"name": "Bob", "amount": 500},
            ],
        }
    ]
    sanitized = blank_sensitive_fields(payload, ["name"])

    assert sanitized[0]["name"] == ""
    assert sanitized[0]["totalAmount"] == 1000
    assert sanitized[0]["breakdown"] == [
        {"name": "", "amount": 500},
        {"name": "", "amount": 500},
    ]


def test_blank_sensitive_fields_handles_none_empty_fields_and_pydantic():
    assert blank_sensitive_fields(None, ["name"]) is None
    assert blank_sensitive_fields({"name": "Alice"}, []) == {"name": "Alice"}

    model = _DummySchema(name="Alice", email="alice@example.com")
    assert blank_sensitive_fields(model, ["email"]) == {"name": "Alice", "email": ""}


def test_blank_sensitive_fields_custom_blank_value():
    data = {"address": "123 Secret St", "name": "Villa"}
    assert blank_sensitive_fields(data, ["address"], blank_value=None) == {
        "address": None,
        "name": "Villa",
    }


def test_blank_sensitive_fields_nested_dict_generator_and_primitives():
    nested = {
        "tenant": {"firstName": "Alice", "lastName": "Smith"},
        "meta": {"address": "Hidden"},
    }
    fields_gen = (f for f in ("lastName", "address"))
    sanitized = blank_sensitive_fields(nested, fields_gen, blank_value="***")
    assert sanitized == {
        "tenant": {"firstName": "Alice", "lastName": "***"},
        "meta": {"address": "***"},
    }
    assert blank_sensitive_fields("plain-text", ["name"]) == "plain-text"
    assert blank_sensitive_fields(42, ["name"]) == 42
