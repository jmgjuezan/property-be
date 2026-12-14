import app.model.exclusion_model as repository
import app.service.exclusion_service as service
from datetime import date
from fastapi import APIRouter, Depends, status
from ..schema.exclusion_schema import Exclusion
from ..schema.user_schema import User
from .security_controller import get_current_user
from typing import Annotated
from ..util.response_wrapper import api_response

router = APIRouter()


@router.delete("/exclusions/{exclusion_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(
    _current_user: Annotated[User, Depends(get_current_user)],
    exclusion_id: str
):
    repository.delete(exclusion_id)
    return api_response(data=None, message="Exclusion deleted successfully")


@router.get("/exclusions")
def find_all(
    _current_user: Annotated[User, Depends(get_current_user)],
    name: str | None = None,
    property: str | None = None,
    from_date: date | None = None,
    to_date: date | None = None
):
    return service.find_all(name, property, from_date, to_date)


@router.get("/exclusions/{exclusion_id}")
def find_one(
    _current_user: Annotated[User, Depends(get_current_user)],
    exclusion_id: str
):
    return service.find_one(exclusion_id)


@router.post("/exclusions", status_code=status.HTTP_201_CREATED)
def save(
    _current_user: Annotated[User, Depends(get_current_user)],
    new_exclusion: Exclusion
):
    json = new_exclusion.model_dump()
    result = repository.save(json)
    json["_id"] = str(result.inserted_id)
    return api_response(data=json, message="Exclusion saved successfully")


@router.patch("/exclusions/{exclusion_id}")
def update(
    _current_user: Annotated[User, Depends(get_current_user)],
    exclusion_id: str,
    exclusion: Exclusion
):
    json = exclusion.model_dump()
    repository.update(exclusion_id, json)
    json["_id"] = exclusion_id
    return api_response(data=json, message="Exclusion updated successfully")
