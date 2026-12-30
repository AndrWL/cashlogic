from datetime import datetime

from api.sync import get_date_from, split_period

NOW = datetime(2026, 12, 30)


def test_no_transactions_takes_30_days():
    assert get_date_from(None, NOW) == datetime(2026, 11, 30)


def test_existing_transactions_overlap_3_days():
    last = datetime(2026, 12, 20)
    assert get_date_from(last, NOW) == datetime(2026, 12, 17)


def test_short_period_is_one_window():
    start, end = datetime(2026, 12, 1), datetime(2026, 12, 10)
    assert split_period(start, end) == [(start, end)]


def test_long_period_is_split():
    assert split_period(datetime(2026, 11, 1), datetime(2026, 12, 16)) == [
        (datetime(2026, 11, 1), datetime(2026, 12, 1)),
        (datetime(2026, 12, 1), datetime(2026, 12, 16)),
    ]