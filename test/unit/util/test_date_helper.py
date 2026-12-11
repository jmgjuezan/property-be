from datetime import date, datetime, timezone
from app.util.date_helper import format_db_date, format_ui_date


def test_format_db_date_converts_to_utc_datetime():
    data = {
        "paymentDate": date(2026, 5, 20),
        "unrelated": "text"
    }
    formatted = format_db_date(data, ["paymentDate"])
    assert isinstance(formatted["paymentDate"], datetime)
    assert formatted["paymentDate"].year == 2026
    assert formatted["paymentDate"].month == 5
    assert formatted["paymentDate"].day == 20
    assert formatted["paymentDate"].tzinfo == timezone.utc
    assert formatted["unrelated"] == "text"


def test_format_db_date_handles_none():
    data = {"paymentDate": None}
    formatted = format_db_date(data, ["paymentDate"])
    assert formatted["paymentDate"] is None


def test_format_ui_date_converts_to_date():
    data = {
        "paymentDate": datetime(2026, 5, 20, 10, 30, 0, tzinfo=timezone.utc),
        "other": 123
    }
    formatted = format_ui_date(data, ["paymentDate"])
    assert isinstance(formatted["paymentDate"], date)
    assert formatted["paymentDate"] == date(2026, 5, 20)
