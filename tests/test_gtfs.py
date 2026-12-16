import io
import json
import zipfile
from datetime import datetime, timedelta

import pytest

from e1vse2.gtfs import CACHE_FILE, Timetable, TimetableError, extract, load

# Stops: 98 Dr. Lluch, 94 Beterò, 29 Empalme, 105 La Granja, 114 Mas del Rosari, 115 Ll. Llarga.
FEED = {
    "trips.txt": """route_id,service_id,trip_id,trip_headsign,shape_id
V4-29-115,WEEK,shuttle-1,Ll. Llarga - Terramelar,s
V4-29-115,WEEK,shuttle-2,Ll. Llarga - Terramelar,s
V4-29-115,WEEKEND,shuttle-sun,Ll. Llarga - Terramelar,s
V4-94-115,WEEK,through-1,Ll. Llarga - Terramelar,s
V4-98-114,WEEK,rosari-1,Mas del Rosari,s
V4-115-29,WEEK,back-1,Empalme,s
""",
    "stop_times.txt": """trip_id,arrival_time,departure_time,stop_id,stop_sequence
shuttle-1,08:08:00,08:08:00,29,1
shuttle-1,08:10:00,08:10:00,105,2
shuttle-1,08:20:00,08:20:00,115,3
shuttle-2,24:08:00,24:08:00,29,1
shuttle-2,24:20:00,24:20:00,115,2
shuttle-sun,10:16:00,10:16:00,29,1
shuttle-sun,10:30:00,10:30:00,115,2
through-1,07:00:00,07:00:00,94,1
through-1,07:09:00,07:09:00,29,2
through-1,07:21:00,07:21:00,115,3
rosari-1,08:00:00,08:00:00,98,1
rosari-1,08:12:00,08:12:00,29,2
rosari-1,08:30:00,08:30:00,114,3
back-1,08:30:00,08:30:00,115,1
back-1,08:42:00,08:42:00,29,2
""",
    "calendar.txt": (
        "service_id,monday,tuesday,wednesday,thursday,friday,saturday,sunday,start_date,end_date\n"
        """WEEK, 1, 1, 1, 1, 1, 0, 0, 20260101, 20271231
WEEKEND, 0, 0, 0, 0, 0, 1, 1, 20260101, 20271231
"""
    ),
    "calendar_dates.txt": """service_id,date,exception_type
WEEK,20261208,2
WEEKEND,20261208,1
""",
}


def feed_bytes(files=FEED) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name, text in files.items():
            archive.writestr(name, text)
    return buffer.getvalue()


@pytest.fixture
def timetable():
    return Timetable(extract(feed_bytes()))


def clock(t: str, day: str = "2026-12-16") -> datetime:  # 16/12/2026 is a Wednesday
    return datetime.fromisoformat(f"{day}T{t}")


def times(departures):
    return [(d.at.strftime("%H:%M"), d.starts_here) for d in departures]


def test_the_shuttle_starts_at_empalme(timetable):
    assert times(timetable.upcoming(clock("08:00"))) == [("08:08", True)]


def test_a_tram_passing_through_to_lloma_llarga_is_told_apart(timetable):
    assert times(timetable.upcoming(clock("06:30"))) == [("07:09", False)]


def test_other_destinations_and_the_way_back_are_left_out(timetable):
    assert timetable.upcoming(clock("08:09"), horizon=timedelta(hours=1)) == []


def test_weekend_service_on_weekends(timetable):
    assert times(timetable.upcoming(clock("10:00", "2026-12-20"))) == [("10:16", True)]


def test_a_holiday_swaps_the_weekday_service_for_the_weekend_one(timetable):
    # 8 December is a Tuesday and a public holiday.
    assert times(timetable.upcoming(clock("10:00", "2026-12-08"))) == [("10:16", True)]
    assert timetable.upcoming(clock("08:00", "2026-12-08")) == []


def test_past_midnight_departures_belong_to_the_day_before(timetable):
    upcoming = timetable.upcoming(clock("00:01", "2026-12-17"))
    assert times(upcoming) == [("00:08", True)]
    assert upcoming[0].at == clock("00:08", "2026-12-17")


def test_the_horizon_is_respected(timetable):
    assert timetable.upcoming(clock("07:00"), horizon=timedelta(minutes=30)) == [
        d for d in timetable.upcoming(clock("07:00")) if d.at <= clock("07:30")
    ]


def test_a_file_that_is_not_gtfs_is_an_error():
    with pytest.raises(TimetableError):
        extract(b"<html>not a zip</html>")
    with pytest.raises(TimetableError):
        extract(feed_bytes({"trips.txt": FEED["trips.txt"]}))


def test_load_downloads_once_and_then_uses_the_cache(tmp_path):
    calls = []

    def fetch():
        calls.append(1)
        return feed_bytes()

    first = load(clock("08:00"), fetch=fetch, folder=tmp_path)
    second = load(clock("08:00", "2026-12-20"), fetch=fetch, folder=tmp_path)
    assert len(calls) == 1
    assert times(first.upcoming(clock("08:00"))) == times(second.upcoming(clock("08:00")))
    assert (tmp_path / CACHE_FILE).exists()


def test_load_refreshes_a_cache_older_than_a_week(tmp_path):
    calls = []

    def fetch():
        calls.append(1)
        return feed_bytes()

    load(clock("08:00"), fetch=fetch, folder=tmp_path)
    load(clock("08:00", "2026-12-24"), fetch=fetch, folder=tmp_path)
    assert len(calls) == 2


def test_a_failed_refresh_falls_back_to_the_old_copy(tmp_path, capsys):
    load(clock("08:00"), fetch=feed_bytes, folder=tmp_path)

    def broken():
        raise TimetableError("offline")

    stale = load(clock("08:00", "2026-12-30"), fetch=broken, folder=tmp_path)
    assert times(stale.upcoming(clock("08:00", "2026-12-30"))) == [("08:08", True)]
    assert "2026-12-16" in capsys.readouterr().err


def test_no_cache_and_no_network_is_an_error(tmp_path):
    def broken():
        raise TimetableError("offline")

    with pytest.raises(TimetableError):
        load(clock("08:00"), fetch=broken, folder=tmp_path)


def test_a_corrupt_cache_is_downloaded_again(tmp_path):
    (tmp_path / CACHE_FILE).write_text("{not json", encoding="utf-8")
    data = load(clock("08:00"), fetch=feed_bytes, folder=tmp_path).data
    assert json.loads((tmp_path / CACHE_FILE).read_text(encoding="utf-8")) == data
