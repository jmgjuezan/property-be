import app.model.exclusion_model as repository
from datetime import date
from fastapi import APIRouter
from ...util.response_wrapper import api_response

router = APIRouter()


@router.get("/public/exclusions")
def find_all(
    name: str | None = None,
    property: str | None = None,
    from_date: date | None = None,
    to_date: date | None = None
):
    results = repository.find_all(name, property, from_date, to_date)
    message = "Exclusion found" if len(results) > 0 else "No exclusion found"
    return api_response(data=results, message=message)


@router.get("/public/exclusions/{exclusion_id}")
def find_one(
    exclusion_id: str
):
    if len(exclusion_id) < 24:
        return api_response(data=None, message="No exclusion found")

    result = repository.find_one(exclusion_id)
    message = "Exclusion found" if result else "No exclusion found"
    return api_response(data=result, message=message)

