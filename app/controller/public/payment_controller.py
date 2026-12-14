import app.service.payment_service as service
from fastapi import APIRouter

router = APIRouter()


@router.get("/public/payments")
def find_all(
    paid_by: str | None = None,
    property: str | None = None
):
    return service.find_all(paid_by, property, require_filters=True)


@router.get("/public/payments/{payment_id}")
def find_one(
    payment_id: str
):
    return service.find_one(payment_id)

