import app.service.property_service as service
from fastapi import APIRouter

router = APIRouter()


@router.get("/public/properties/{property_id}")
def find_one(
    property_id: str
):
    return service.find_one(property_id, sensitive_fields=["address"])
