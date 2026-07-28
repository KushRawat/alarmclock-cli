from datetime import datetime, time, timedelta

from alarm import next_occurrence, parse_when

NOW = datetime(2026, 7, 28, 12, 0, 0)  # fake clock: Tue 28 Jul, noon


def test_parse_absolute():
    assert parse_when("07:30") == time(7, 30)
    assert parse_when("23:59") == time(23, 59)


def test_parse_durations():
    assert parse_when("10s") == timedelta(seconds=10)
    assert parse_when("25m") == timedelta(minutes=25)
    assert parse_when("2h") == timedelta(hours=2)


def test_parse_rejects_non_time_tokens():
    for tok in ["tea", "24:00", "12:60", "7:5", "1h30m", "-5m", "m", ""]:
        assert parse_when(tok) is None, tok


def test_future_time_stays_today():
    assert next_occurrence(time(13, 0), NOW) == datetime(2026, 7, 28, 13, 0)


def test_past_time_rolls_to_tomorrow():
    assert next_occurrence(time(7, 30), NOW) == datetime(2026, 7, 29, 7, 30)


def test_exact_now_rolls_to_tomorrow():
    assert next_occurrence(time(12, 0), NOW) == datetime(2026, 7, 29, 12, 0)


def test_midnight_rollover():
    late = datetime(2026, 7, 28, 23, 59, 0)
    assert next_occurrence(time(0, 5), late) == datetime(2026, 7, 29, 0, 5)


def test_relative_is_offset_from_now():
    assert next_occurrence(timedelta(minutes=25), NOW) == datetime(2026, 7, 28, 12, 25)
