from datetime import date
import app.model.exclusion_model as repository
from ..util.response_wrapper import api_response


def find_all(
    name: str | None = None,
    property: str | None = None,
    from_date: date | None = None,
    to_date: date | None = None,
    require_filters: bool = False,
):
    if require_filters and (
        not name or not name.strip() or not property or not property.strip()
    ):
        return api_response(data=[], message="No exclusion found")

    results = repository.find_all(name, property, from_date, to_date)
    message = "Exclusion found" if len(results) > 0 else "No exclusion found"
    return api_response(data=results, message=message)


def find_one(
    exclusion_id: str,
):
    if len(exclusion_id) < 24:
        return api_response(data=None, message="No exclusion found")

    result = repository.find_one(exclusion_id)
    message = "Exclusion found" if result else "No exclusion found"
    return api_response(data=result, message=message)
