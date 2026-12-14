import app.model.payment_model as repository
from ..util.response_wrapper import api_response


def find_all(
    paid_by: str | None = None,
    property: str | None = None,
    require_filters: bool = False,
):
    if require_filters and (
        not paid_by or not paid_by.strip() or not property or not property.strip()
    ):
        return api_response(data=[], message="No payment found")

    results = repository.find_all(paid_by, property)
    message = "Payment found" if len(results) > 0 else "No payment found"
    return api_response(data=results, message=message)


def find_one(
    payment_id: str
):
    if len(payment_id) < 24:
        return api_response(data=None, message="No payment found")

    result = repository.find_one(payment_id)
    message = "Payment found" if result else "No payment found"
    return api_response(data=result, message=message)
