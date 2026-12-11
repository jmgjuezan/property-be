import pytest
from datetime import date
from pydantic import ValidationError
from app.schema.exclusion_schema import Exclusion
from app.schema.payment_schema import Payment


def test_valid_exclusion():
    exc = Exclusion(
        name="Tenant A",
        property="Property 1",
        exclusionDate=date(2026, 7, 4)
    )
    assert exc.name == "Tenant A"
    assert exc.property == "Property 1"


def test_valid_payment():
    pay = Payment(
        paymentDate=date(2026, 8, 1),
        amount=500.0,
        paymentFor="August Rent",
        tenant="Tenant-1",
        property="Prop-1"
    )
    assert pay.amount == 500.0
    assert pay.tenant == "Tenant-1"


def test_payment_zero_amount():
    with pytest.raises(ValidationError):
        Payment(
            paymentDate=date(2026, 8, 1),
            amount=0.5,  # ge=1
            paymentFor="Rent",
            tenant="Tenant-1",
            property="Prop-1"
        )
