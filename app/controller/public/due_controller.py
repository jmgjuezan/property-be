import app.service.due_service as service
from fastapi import APIRouter

router = APIRouter()


@router.get("/public/dues")
def find_all(
    name: str | None = None,
    property: str | None = None
):
    return service.find_all(name, property, require_filters=True)


@router.get("/public/dues/{due_id}")
def find_one(
    due_id: str
):
    return service.find_one(due_id)
