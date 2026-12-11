import pytest
from datetime import date
from pydantic import ValidationError
from app.schema.tenant_schema import Tenant


def test_valid_tenant():
    tenant = Tenant(
        firstName="Alice",
        middleName="Marie",
        lastName="Smith",
        property="Prop-123",
        moveInDate=date(2026, 1, 1),
        rentAmount=1500
    )
    assert tenant.firstName == "Alice"
    assert tenant.rentAmount == 1500


def test_tenant_invalid_names():
    with pytest.raises(ValidationError):
        Tenant(
            firstName="A",  # min_length=2
            lastName="Smith",
            property="Prop-1",
            moveInDate=date(2026, 1, 1),
            rentAmount=1000
        )


def test_tenant_zero_or_negative_rent():
    with pytest.raises(ValidationError):
        Tenant(
            firstName="Alice",
            lastName="Smith",
            property="Prop-1",
            moveInDate=date(2026, 1, 1),
            rentAmount=0  # must be gt=0
        )
