"""How long trams really take from Empalme to La Granja, measured from the panels themselves.

Trams to Empalme 1 destinations show on both panels, Empalme's and La Granja's. Recording both
every half minute and following each tram from one snapshot to the next gives, for every trip,
the moment it was last listed at Empalme (it has left) and the moment it was last listed at
La Granja (it has arrived). The traffic light is in there already: nothing is simulated.

What the rule needs is not quite the travel time, though. It compares a number on La Granja's
panel with a margin, so the useful figure is the *lead*: how many minutes more La Granja's panel
shows than are actually left before the tram leaves Empalme. The suggested margin is built on that.

The raw sightings are what gets stored, so the analysis can improve later without losing data.
"""

from __future__ import annotations

import csv
import math
from collections import defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from itertools import groupby
from pathlib import Path

from e1vse2.metro import EMPALME, LA_GRANJA, Arrival
from e1vse2.rule import LINE, PLATFORM_BY_DESTINATION, name_key

FIELDS = ["at", "station", "line", "destination", "wait", "minutes"]

SAME_TRAM_DRIFT = timedelta(minutes=3)
"""How far a tram's expected time may move between two snapshots and still be the same tram."""

MAX_POLL_GAP = timedelta(minutes=2)
"""Snapshots further apart than this do not continue a tram: the recorder was off in between."""

MAX_TRAVEL = timedelta(minutes=10)
"""A La Granja arrival this long after an Empalme departure is not the same tram."""

LEAD_WINDOW = timedelta(minutes=6)
"""Only La Granja sightings this close to the departure count towards the lead: that is where
the margin decides anything."""


@dataclass(frozen=True)
class Sighting:
    at: datetime
    station: int
    line: str
    destination: str
    minutes: int

    @property
    def expected(self) -> datetime:
        return self.at + timedelta(minutes=self.minutes)


@dataclass
class Track:
    """One tram followed across the snapshots of one station."""

    station: int
    sightings: list[Sighting] = field(default_factory=list)

    @property
    def last(self) -> Sighting:
        return self.sightings[-1]

    @property
    def key(self) -> str:
        return name_key(self.last.destination)

    @property
    def gone_at(self) -> datetime:
        """The last moment the panel listed it."""
        return self.last.at

    @property
    def seen_to_the_end(self) -> bool:
        """Whether it was still listed at 0 or 1 min, rather than lost while further away."""
        return self.last.minutes <= 1


@dataclass(frozen=True)
class Trip:
    destination: str
    left_empalme: datetime
    reached_la_granja: datetime
    leads: tuple[float, ...]
    """For each La Granja sighting shortly before departure: minutes shown minus minutes left."""

    @property
    def travel_minutes(self) -> float:
        return (self.reached_la_granja - self.left_empalme).total_seconds() / 60


def append_snapshot(path: Path, at: datetime, station: int, arrivals: Iterable[Arrival]) -> int:
    """Add one panel snapshot to a CSV file, creating it with a header if needed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    new = not path.exists()
    rows = 0
    with path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        if new:
            writer.writerow(FIELDS)
        for arrival in arrivals:
            minutes = "" if arrival.minutes is None else arrival.minutes
            writer.writerow(
                [at.isoformat(timespec="seconds"), station, arrival.line, arrival.destination,
                 arrival.wait, minutes]
            )  # fmt: skip
            rows += 1
    return rows


def read_sightings(paths: Iterable[Path]) -> list[Sighting]:
    sightings = []
    for path in paths:
        with path.open(newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                if row["minutes"] == "":
                    continue
                sightings.append(
                    Sighting(
                        at=datetime.fromisoformat(row["at"]),
                        station=int(row["station"]),
                        line=row["line"],
                        destination=row["destination"],
                        minutes=int(row["minutes"]),
                    )
                )
    return sightings


def follow(sightings: Iterable[Sighting]) -> list[Track]:
    """Group sightings into trams: same station, line and destination, and an expected time
    that only drifts a little from one snapshot to the next."""
    tracks: list[Track] = []
    open_tracks: dict[tuple, list[Track]] = defaultdict(list)
    ordered = sorted(sightings, key=lambda s: (s.at, s.station, s.minutes))

    for (_, station), snapshot in groupby(ordered, key=lambda s: (s.at, s.station)):
        taken: set[int] = set()
        for sighting in snapshot:
            group = open_tracks[(station, sighting.line, name_key(sighting.destination))]
            candidates = [
                track
                for track in group
                if id(track) not in taken
                and sighting.at - track.last.at <= MAX_POLL_GAP
                and abs(sighting.expected - track.last.expected) <= SAME_TRAM_DRIFT
            ]
            if candidates:
                track = min(candidates, key=lambda t: abs(sighting.expected - t.last.expected))
            else:
                track = Track(station=station)
                group.append(track)
                tracks.append(track)
            track.sightings.append(sighting)
            taken.add(id(track))
    return tracks


def trips(tracks: Sequence[Track]) -> list[Trip]:
    """Pair each Empalme 1 departure with its arrival at La Granja."""
    empalme_1 = {key for key, platform in PLATFORM_BY_DESTINATION.items() if platform == 1}

    def usable(track: Track, station: int) -> bool:
        return (
            track.station == station
            and track.last.line == LINE
            and track.key in empalme_1
            and track.seen_to_the_end
        )

    departures = sorted((t for t in tracks if usable(t, EMPALME)), key=lambda t: t.gone_at)
    arrivals = [t for t in tracks if usable(t, LA_GRANJA)]
    paired: set[int] = set()
    found = []

    for departure in departures:
        left = departure.gone_at
        candidates = [
            a
            for a in arrivals
            if id(a) not in paired
            and a.key == departure.key
            and left < a.gone_at <= left + MAX_TRAVEL
        ]
        if not candidates:
            continue
        arrival = min(candidates, key=lambda a: a.gone_at)
        paired.add(id(arrival))
        leads = tuple(
            s.minutes - (left - s.at).total_seconds() / 60
            for s in arrival.sightings
            if left - LEAD_WINDOW <= s.at < left
        )
        found.append(Trip(departure.last.destination, left, arrival.gone_at, leads))
    return found


def percentile(values: Sequence[float], q: float) -> float:
    """Nearest-rank percentile, q between 0 and 1."""
    if not values:
        raise ValueError("no values")
    ordered = sorted(values)
    return ordered[max(0, math.ceil(q * len(ordered)) - 1)]


def suggested_margin(leads: Sequence[float], walk: float, q: float = 0.9) -> int:
    """The margin for the rule: a tram is caught when La Granja shows at least walk + lead
    minutes, and the rule keeps trams showing more than the margin."""
    return max(0, math.ceil(walk + percentile(leads, q)) - 1)
