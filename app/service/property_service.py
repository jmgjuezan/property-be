import app.model.property_model as repository
from ..util.response_wrapper import api_response

def find_one(
    property_id: str
):
    if len(property_id) < 24:
        return api_response(data=None, message="No property found")

    result = repository.find_one(property_id)
    message = "Property found" if result else "No property found"
    return api_response(data=result, message=message)
