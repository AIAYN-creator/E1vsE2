"""Spanish time, wherever the code runs.

The timetable is in Spanish local time. On a laptop in Valencia the machine's clock already is,
but servers (Vercel, most clouds) run on UTC, and a shuttle at 08:08 would be compared with 07:08.
Python's zoneinfo needs a timezone database that slim servers and Windows may not have, so this
applies the EU rule directly: CET (UTC+1), and CEST (UTC+2) from 01:00 UTC on the last Sunday of
March to 01:00 UTC on the last Sunday of October.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone


def _last_sunday(year: int, month: int) -> datetime:
    first_of_next = datetime(year + month // 12, month % 12 + 1, 1, tzinfo=timezone.utc)
    last_day = first_of_next - timedelta(days=1)
    return last_day - timedelta(days=(last_day.weekday() + 1) % 7)


def spain_now(utc: datetime | None = None) -> datetime:
    """The current time in mainland Spain, as a naive datetime like the timetable's."""
    utc = utc or datetime.now(timezone.utc)
    summer_starts = _last_sunday(utc.year, 3).replace(hour=1)
    summer_ends = _last_sunday(utc.year, 10).replace(hour=1)
    offset = 2 if summer_starts <= utc < summer_ends else 1
    return (utc + timedelta(hours=offset)).replace(tzinfo=None)
