import app.model.due_model as repository
import app.service.due_service as service
from fastapi import APIRouter, Depends, status
from ..schema.due_schema import Due
from ..schema.user_schema import User
from .security_controller import get_current_user
from typing import Annotated
from ..util.response_wrapper import api_response

router = APIRouter()


@router.delete("/dues/{due_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(
    _current_user: Annotated[User, Depends(get_current_user)],
    due_id: str
):
    repository.delete(due_id)
    return api_response(data=None, message="Due deleted successfully")


@router.get("/dues")
def find_all(
    _current_user: Annotated[User, Depends(get_current_user)],
    name: str | None = None,
    property: str | None = None
):
    return service.find_all(name, property)


@router.get("/dues/{due_id}")
def find_one(
    _current_user: Annotated[User, Depends(get_current_user)],
    due_id: str
):
    return service.find_one(due_id)


@router.post("/dues", status_code=status.HTTP_201_CREATED)
def save(
    _current_user: Annotated[User, Depends(get_current_user)],
    new_due: Due
):
    json = new_due.model_dump()
    result = repository.save(json)
    json["_id"] = str(result.inserted_id)
    return api_response(data=json, message="Due saved successfully")


@router.patch("/dues/{due_id}")
def update(
    _current_user: Annotated[User, Depends(get_current_user)],
    due_id: str,
    due: Due
):
    json = due.model_dump()
    repository.update(due_id, json)
    json["_id"] = due_id
    return api_response(data=json, message="Due updated successfully")
