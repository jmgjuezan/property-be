from collections.abc import Iterable
import app.model.tenant_model as repository
from ..util.response_wrapper import api_response
from ..util.sanitize_helper import blank_sensitive_fields


def find_one(
    tenant_id: str,
    sensitive_fields: Iterable[str] | None = None,
):
    if len(tenant_id) < 24:
        return api_response(data=None, message="No tenant found")

    result = repository.find_one(tenant_id)
    if sensitive_fields is not None and result is not None:
        result = blank_sensitive_fields(result, sensitive_fields)
    message = "Tenant found" if result else "No tenant found"
    return api_response(data=result, message=message)
