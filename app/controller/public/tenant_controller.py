import app.service.tenant_service as service
from fastapi import APIRouter

router = APIRouter()


@router.get("/public/tenants/{tenant_id}")
def find_one(
    tenant_id: str
):
    return service.find_one(tenant_id, sensitive_fields=["middleName", "lastName"])
