from datetime import datetime

from api.sync import get_date_from

NOW = datetime(2026, 12, 30)


def test_no_transactions_takes_30_days():
    assert get_date_from(None, NOW) == datetime(2026, 11, 30)


def test_existing_transactions_overlap_3_days():
    last = datetime(2026, 12, 20)
    assert get_date_from(last, NOW) == datetime(2026, 12, 17)