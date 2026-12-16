"""When the Lloma Llarga shuttle leaves Empalme 2, from Metrovalencia's official timetable.

Metrovalencia publishes its timetable as GTFS, the format Google Maps reads. Empalme is a single
stop there, platforms not told apart, but the shuttle stands out by its shape: its trips *start*
at Empalme and end at Lloma Llarga. A tram that starts its run at a station leaves on time, with
no delay carried from earlier stops, which is what makes the timetable usable for Empalme 2.

Trams that run through Empalme to Lloma Llarga without starting there (early mornings, from
Beterò) are kept apart: nobody has checked yet which platform they use.

The feed is a 1 MB zip with a 7 MB stop_times.txt, so it is read once and boiled down to the few
hundred departures that matter, cached as JSON and refreshed weekly.
"""

from __future__ import annotations

import csv
import io
import json
import os
import sys
import urllib.request
import zipfile
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path

from e1vse2.metro import EMPALME, USER_AGENT

FEED_URL = "https://www.metrovalencia.es/google_transit_feed/google_transit.zip"
LLOMA_LLARGA = 115
MAX_AGE = timedelta(days=7)
CACHE_FILE = "lloma-llarga.json"

WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


class TimetableError(Exception):
    """The timetable could not be obtained."""


@dataclass(frozen=True)
class Departure:
    at: datetime
    """Local time, naive: the timetable is in Spanish time and so is the clock it is compared to."""
    starts_here: bool
    """True for the shuttle, which leaves from Empalme 2. False for trams passing through."""


def _rows(feed: zipfile.ZipFile, name: str) -> csv.DictReader:
    raw = feed.read(name)
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("latin-1")
    reader = csv.DictReader(io.StringIO(text))
    reader.fieldnames = [f.strip() for f in reader.fieldnames or []]
    return reader


def _clean(row: dict) -> dict:
    return {key: (value or "").strip() for key, value in row.items()}


def extract(feed_bytes: bytes) -> dict:
    """Boil a GTFS zip down to the departures from Empalme towards Lloma Llarga."""
    try:
        feed = zipfile.ZipFile(io.BytesIO(feed_bytes))
        trips = {r["trip_id"]: r["service_id"] for r in map(_clean, _rows(feed, "trips.txt"))}
        stops_of = defaultdict(list)
        for row in map(_clean, _rows(feed, "stop_times.txt")):
            stops_of[row["trip_id"]].append(
                (int(row["stop_sequence"]), row["stop_id"], row["departure_time"])
            )
        calendar = [_clean(r) for r in _rows(feed, "calendar.txt")]
        exceptions = [_clean(r) for r in _rows(feed, "calendar_dates.txt")]
    except (zipfile.BadZipFile, KeyError, ValueError) as error:
        raise TimetableError(f"the timetable file is not a usable GTFS feed: {error}") from error

    departures: dict[str, list[list]] = defaultdict(list)
    for trip_id, stops in stops_of.items():
        stops.sort()
        ids = [stop_id for _, stop_id, _ in stops]
        if ids[-1] != str(LLOMA_LLARGA) or str(EMPALME) not in ids:
            continue
        leaves = stops[ids.index(str(EMPALME))][2]
        departures[trips[trip_id]].append([leaves, ids[0] == str(EMPALME)])

    used = set(departures)
    return {
        "source": FEED_URL,
        "calendar": {
            r["service_id"]: {
                "days": [r[day] == "1" for day in WEEKDAYS],
                "start": r["start_date"],
                "end": r["end_date"],
            }
            for r in calendar
            if r["service_id"] in used
        },
        "exceptions": [
            [r["date"], r["service_id"], r["exception_type"] == "1"]
            for r in exceptions
            if r["service_id"] in used
        ],
        "departures": {sid: sorted(times) for sid, times in departures.items()},
    }


class Timetable:
    def __init__(self, data: dict):
        self.data = data

    def services_on(self, day: date) -> set[str]:
        stamp = day.strftime("%Y%m%d")
        running = {
            sid
            for sid, c in self.data["calendar"].items()
            if c["start"] <= stamp <= c["end"] and c["days"][day.weekday()]
        }
        for when, sid, added in self.data["exceptions"]:
            if when == stamp:
                (running.add if added else running.discard)(sid)
        return running

    def upcoming(self, now: datetime, horizon: timedelta = timedelta(hours=1)) -> list[Departure]:
        """Departures from now until now + horizon, including past-midnight ones of yesterday's
        service (GTFS writes those as 24:10:00 and so on)."""
        found = []
        for day in (now.date() - timedelta(days=1), now.date()):
            midnight = datetime.combine(day, datetime.min.time())
            for sid in self.services_on(day):
                for clock, starts_here in self.data["departures"].get(sid, []):
                    hours, minutes, seconds = (int(part) for part in clock.split(":"))
                    at = midnight + timedelta(hours=hours, minutes=minutes, seconds=seconds)
                    if now <= at <= now + horizon:
                        found.append(Departure(at, starts_here))
        return sorted(found, key=lambda d: d.at)


def cache_dir() -> Path:
    if override := os.environ.get("E1VSE2_CACHE"):
        return Path(override)
    if sys.platform == "win32" and (local := os.environ.get("LOCALAPPDATA")):
        return Path(local) / "e1vse2"
    return Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "e1vse2"


def download(timeout: float = 30.0) -> bytes:
    request = urllib.request.Request(FEED_URL, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.read()
    except OSError as error:
        raise TimetableError(f"could not download the timetable: {error}") from error


def load(
    now: datetime,
    fetch: Callable[[], bytes] = download,
    folder: Path | None = None,
) -> Timetable:
    """The shuttle timetable, from the cache while it is under a week old. If a refresh fails,
    an older copy is better than nothing, and says so on stderr."""
    path = (folder or cache_dir()) / CACHE_FILE
    cached = None
    if path.exists():
        try:
            cached = json.loads(path.read_text(encoding="utf-8"))
        except ValueError:
            cached = None
    if cached and now - datetime.fromisoformat(cached["fetched"]) < MAX_AGE:
        return Timetable(cached)

    try:
        data = extract(fetch())
    except TimetableError as error:
        if cached:
            print(f"Uso un horario guardado del {cached['fetched'][:10]}: {error}", file=sys.stderr)
            return Timetable(cached)
        raise

    data["fetched"] = now.isoformat(timespec="seconds")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")
    return Timetable(data)
