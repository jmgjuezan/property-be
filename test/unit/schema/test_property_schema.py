import pytest
from datetime import date
from pydantic import ValidationError
from app.schema.property_schema import Property


def test_valid_property():
    prop = Property(
        name="Sunnyvale Villa",
        address="1234 Sunnyvale Ave, Suite 100",
        currentTenant=4,
        maxTenant=10,
        acquiredDate=date(2025, 6, 1),
        standBy=False
    )
    assert prop.name == "Sunnyvale Villa"
    assert prop.currentTenant == 4
    assert prop.maxTenant == 10


def test_property_name_too_short():
    with pytest.raises(ValidationError) as exc:
        Property(name="Tiny")
    assert "at least 5 characters" in str(exc.value)


def test_property_address_too_short():
    with pytest.raises(ValidationError) as exc:
        Property(name="Valid Property Name", address="Short Rd")
    assert "at least 25 characters" in str(exc.value)


def test_property_negative_tenant():
    with pytest.raises(ValidationError):
        Property(name="Valid Name", currentTenant=-1)
