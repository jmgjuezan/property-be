import app.model.due_model as repository
from ..util.response_wrapper import api_response


def find_all(
    name: str | None = None,
    property: str | None = None,
    require_filters: bool = False,
):
    if require_filters and (
        not name or not name.strip() or not property or not property.strip()
    ):
        return api_response(data=[], message="No due found")

    results = repository.find_all(name, property)
    message = "Due found" if len(results) > 0 else "No due found"
    return api_response(data=results, message=message)


def find_one(
    due_id: str
):
    if len(due_id) < 24:
        return api_response(data=None, message="No due found")

    result = repository.find_one(due_id)
    message = "Due found" if result else "No due found"
    return api_response(data=result, message=message)
