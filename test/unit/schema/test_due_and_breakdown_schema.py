import pytest
from datetime import date
from pydantic import ValidationError
from app.schema.due_schema import Due
from app.schema.breakdown_schema import Breakdown


def test_valid_breakdown():
    item = Breakdown(
        amount=500.0,
        electricity=50.0,
        name="Unit 1A",
        water=25.0
    )
    assert item.amount == 500.0
    assert item.name == "Unit 1A"


def test_breakdown_negative_electricity():
    with pytest.raises(ValidationError):
        Breakdown(
            amount=500.0,
            electricity=-10.0,
            name="Unit 1A",
            water=25.0
        )


def test_valid_due_with_breakdown():
    due = Due(
        property="Prop-1",
        totalAmount=2500.0,
        dueDate=date(2026, 6, 1),
        dueFor="June 2026",
        breakdown=[
            Breakdown(amount=1200.0, electricity=100.0, name="Room 1", water=50.0)
        ]
    )
    assert due.totalAmount == 2500.0
    assert len(due.breakdown) == 1


def test_due_zero_total_amount():
    with pytest.raises(ValidationError):
        Due(
            property="Prop-1",
            totalAmount=0.0,
            dueDate=date(2026, 6, 1),
            dueFor="June 2026"
        )
