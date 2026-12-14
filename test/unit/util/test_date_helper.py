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


def test_format_db_date_handles_missing_and_multiple_fields():
    data = {
        "fromDate": date(2026, 1, 5),
        "toDate": date(2026, 1, 31),
    }
    formatted = format_db_date(data, ["fromDate", "toDate", "missingDate"])
    assert formatted["fromDate"] == datetime(2026, 1, 5, tzinfo=timezone.utc)
    assert formatted["toDate"] == datetime(2026, 1, 31, tzinfo=timezone.utc)
    assert "missingDate" not in formatted


def test_format_ui_date_converts_to_date():
    data = {
        "paymentDate": datetime(2026, 5, 20, 10, 30, 0, tzinfo=timezone.utc),
        "other": 123
    }
    formatted = format_ui_date(data, ["paymentDate"])
    assert isinstance(formatted["paymentDate"], date)
    assert formatted["paymentDate"] == date(2026, 5, 20)


def test_format_ui_date_handles_none_and_missing_fields():
    data = {"paymentDate": None}
    formatted = format_ui_date(data, ["paymentDate", "missingDate"])
    assert formatted["paymentDate"] is None
    assert "missingDate" not in formatted
