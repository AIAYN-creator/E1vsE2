from datetime import datetime, timezone

import pytest

from e1vse2.clock import spain_now


def utc(text: str) -> datetime:
    return datetime.fromisoformat(text).replace(tzinfo=timezone.utc)


@pytest.mark.parametrize(
    ("moment", "local"),
    [
        ("2026-12-17T07:08:00", "2026-12-17T08:08:00"),  # winter, UTC+1
        ("2026-07-01T06:08:00", "2026-07-01T08:08:00"),  # summer, UTC+2
        ("2026-03-29T00:59:59", "2026-03-29T01:59:59"),  # last second of winter time
        ("2026-03-29T01:00:00", "2026-03-29T03:00:00"),  # clocks jump forward
        ("2026-10-25T00:59:59", "2026-10-25T02:59:59"),  # last second of summer time
        ("2026-10-25T01:00:00", "2026-10-25T02:00:00"),  # clocks go back
        ("2027-03-28T01:00:00", "2027-03-28T03:00:00"),  # another year's last Sunday
        ("2026-12-31T23:30:00", "2027-01-01T00:30:00"),  # new year in Spain first
    ],
)
def test_spanish_time(moment, local):
    assert spain_now(utc(moment)) == datetime.fromisoformat(local)


def test_without_an_argument_it_is_now():
    assert spain_now().tzinfo is None
