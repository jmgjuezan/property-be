from app.util.response_wrapper import api_response


def test_api_response_defaults():
    res = api_response()
    assert res["status"] is True
    assert res["message"] == "Success"
    assert res["data"] is None
    assert res["error"] is None


def test_api_response_custom_payload():
    payload = {"id": "123", "name": "Test Property"}
    res = api_response(data=payload, message="Found property", status=True)
    assert res["status"] is True
    assert res["message"] == "Found property"
    assert res["data"] == payload
    assert res["error"] is None


def test_api_response_error_payload():
    res = api_response(data=None, message="Failed", status=False, error="Invalid input")
    assert res["status"] is False
    assert res["message"] == "Failed"
    assert res["error"] == "Invalid input"
    assert set(res.keys()) == {"status", "message", "data", "error"}


def test_api_response_preserves_empty_list_data():
    res = api_response(data=[], message="No record found")
    assert res == {
        "status": True,
        "message": "No record found",
        "data": [],
        "error": None,
    }