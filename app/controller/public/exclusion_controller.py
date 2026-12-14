import app.service.exclusion_service as service
from datetime import date
from fastapi import APIRouter

router = APIRouter()


@router.get("/public/exclusions")
def find_all(
    name: str | None = None,
    property: str | None = None,
    from_date: date | None = None,
    to_date: date | None = None
):
    return service.find_all(name, property, from_date, to_date, require_filters=True)


@router.get("/public/exclusions/{exclusion_id}")
def find_one(
    exclusion_id: str
):
    return service.find_one(exclusion_id)
