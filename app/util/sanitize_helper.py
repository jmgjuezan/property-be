from collections.abc import Iterable
from typing import Any
from pydantic import BaseModel


def blank_sensitive_fields(
    data: Any,
    fields: Iterable[str],
    blank_value: Any = "",
) -> Any:
    """Recursively replace sensitive or PII fields in dicts/lists with a blank value."""
    field_set = set(fields)
    if not field_set or data is None:
        return data

    if isinstance(data, BaseModel):
        data = data.model_dump()

    if isinstance(data, list):
        return [blank_sensitive_fields(item, field_set, blank_value) for item in data]

    if isinstance(data, dict):
        return {
            key: (
                blank_value
                if key in field_set
                else blank_sensitive_fields(value, field_set, blank_value)
            )
            for key, value in data.items()
        }

    return data
