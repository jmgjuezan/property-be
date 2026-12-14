import app.model.tenant_model as repository
from ..util.response_wrapper import api_response

def find_one(
    tenant_id: str
):
    if len(tenant_id) < 24:
        return api_response(data=None, message="No tenant found")

    result = repository.find_one(tenant_id)
    message = "Tenant found" if result else "No tenant found"
    return api_response(data=result, message=message)
