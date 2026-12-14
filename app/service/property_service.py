from collections.abc import Iterable
import app.model.property_model as repository
from ..util.response_wrapper import api_response
from ..util.sanitize_helper import blank_sensitive_fields


def find_one(
    property_id: str,
    sensitive_fields: Iterable[str] | None = None,
):
    if len(property_id) < 24:
        return api_response(data=None, message="No property found")

    result = repository.find_one(property_id)
    if sensitive_fields is not None and result is not None:
        result = blank_sensitive_fields(result, sensitive_fields)
    message = "Property found" if result else "No property found"
    return api_response(data=result, message=message)
