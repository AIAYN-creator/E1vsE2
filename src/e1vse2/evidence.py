"""What the recorder's data says about the rule's assumptions.

tools/measure.py records several panels every half minute; only Empalme's and La Granja's are used
here. Every tram heading up passes La Granja. The Empalme panel lists Empalme 1 trams until they
leave; the shuttle only shows there on its way back from Lloma Llarga and drops off once it is
waiting at Empalme 2. So a Vicent Andrés Estellés tram reaching La Granja that the Empalme panel
never listed left from Empalme 2. That answers three questions:

1. Do all Vicent Andrés Estellés trams leave from Empalme 1?
2. Which Lloma Llarga trams show on the Empalme panel: the shuttle, or one coming from further
   back (not in the timetable as a shuttle)?
3. Does the shuttle keep to its timetable? Its arrivals at La Granja, against its departures.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from itertools import groupby
from pathlib import Path

from e1vse2.gtfs import Timetable
from e1vse2.metro import EMPALME, LA_GRANJA
from e1vse2.rule import LINE, SHUTTLE_MATCH, name_key

VICENT_ANDRES_ESTELLES = name_key("Vicent Andrés Estellés")
LLOMA_LLARGA = name_key("Ll. Llarga - Terramelar")

SAME_TRAM_DRIFT = timedelta(minutes=3)
MAX_POLL_GAP = timedelta(minutes=2)
RUN = (timedelta(minutes=-1), timedelta(minutes=6))
"""How long after leaving Empalme a tram can reach La Granja, generously."""
REAPPEARED = timedelta(minutes=5)
"""A tram first listed at 0 or 1 min this soon after another got to the station is that same
tram, dropped from the panel for a while and listed again while it stands there."""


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
class Event:
    """One tram followed across snapshots of one station, until it left the panel."""

    station: int
    sightings: list[Sighting] = field(default_factory=list)

    @property
    def last(self) -> Sighting:
        return self.sightings[-1]

    @property
    def key(self) -> str:
        return name_key(self.last.destination)

    @property
    def when(self) -> datetime:
        """When the panel last expected it."""
        return self.last.expected

    @property
    def reached(self) -> datetime:
        """When it got there: the first time the panel had it at its final count. A tram can stand
        at 0 min for several minutes, and when it would place it that much later."""
        first = next(s for s in self.sightings if s.minutes <= self.last.minutes)
        return first.expected

    @property
    def complete(self) -> bool:
        """Followed down to 0 or 1 min, not lost while still far off."""
        return self.last.minutes <= 1


def read(paths: Iterable[Path]) -> list[Sighting]:
    found = []
    for path in paths:
        with path.open(newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                if row["minutes"] == "":
                    continue
                at = datetime.fromisoformat(row["at"]).replace(tzinfo=None)  # local time
                found.append(
                    Sighting(at, int(row["station"]), row["line"], row["destination"],
                             int(row["minutes"]))
                )  # fmt: skip
    return found


def events(sightings: Iterable[Sighting]) -> list[Event]:
    """Group sightings into trams: same station, line and destination, consecutive snapshots,
    and an expected time that only drifts a little."""
    found: list[Event] = []
    open_events: dict[tuple, list[Event]] = defaultdict(list)
    ordered = sorted(sightings, key=lambda s: (s.at, s.station, s.minutes))
    for (_, station), snapshot in groupby(ordered, key=lambda s: (s.at, s.station)):
        taken: set[int] = set()
        for sighting in snapshot:
            group = open_events[(station, sighting.line, name_key(sighting.destination))]
            candidates = [
                e
                for e in group
                if id(e) not in taken
                and sighting.at - e.last.at <= MAX_POLL_GAP
                and abs(sighting.expected - e.last.expected) <= SAME_TRAM_DRIFT
            ]
            if candidates:
                event = min(candidates, key=lambda e: abs(sighting.expected - e.last.expected))
            else:
                event = Event(station)
                group.append(event)
                found.append(event)
            event.sightings.append(sighting)
            taken.add(id(event))
    return found


def covered(sightings: Sequence[Sighting], station: int, start: datetime, end: datetime) -> bool:
    """Whether the recorder was taking snapshots of this station all through [start, end]."""
    times = sorted({s.at for s in sightings if s.station == station and start - MAX_POLL_GAP
                    <= s.at <= end + MAX_POLL_GAP})  # fmt: skip
    if not times or times[0] > start + MAX_POLL_GAP or times[-1] < end - MAX_POLL_GAP:
        return False
    return all(b - a <= MAX_POLL_GAP for a, b in zip(times, times[1:], strict=False))


@dataclass(frozen=True)
class Finding:
    at: datetime
    """When the tram reached La Granja, or was due to leave Empalme for questions about Empalme."""
    verdict: str


def at_la_granja(found: Sequence[Event], key: str) -> list[Event]:
    """Trams to this destination that got to La Granja, each once."""
    arrivals = sorted(
        (e for e in found if e.station == LA_GRANJA and e.key == key and e.last.line == LINE
         and e.complete),
        key=lambda e: e.reached,
    )  # fmt: skip
    kept: list[Event] = []
    for event in arrivals:
        if (
            kept
            and event.sightings[0].minutes <= 1
            and event.reached - kept[-1].reached <= REAPPEARED
        ):
            continue
        kept.append(event)
    return kept


def left_from(found: Sequence[Event], sightings: Sequence[Sighting], key: str) -> list[Finding]:
    """For each tram to this destination reaching La Granja: did Empalme's panel show it?
    "empalme_1" if so, "empalme_2" if the panel was recorded and never showed it, and
    "unknown" if the recorder was off."""
    on_empalme = [e.when for e in found if e.station == EMPALME and e.key == key]
    results = []
    for arrival in at_la_granja(found, key):
        reached = arrival.reached
        if any(RUN[0] <= reached - left <= RUN[1] for left in on_empalme):
            verdict = "empalme_1"
        elif covered(sightings, EMPALME, reached - RUN[1] - timedelta(minutes=5), reached):
            verdict = "empalme_2"
        else:
            verdict = "unknown"
        results.append(Finding(reached, verdict))
    return results


def lloma_llarga_on_empalme(
    found: Sequence[Event], timetable: Timetable
) -> list[tuple[datetime, bool]]:
    """Trams to Lloma Llarga that the Empalme panel listed, each with whether it matches a
    scheduled shuttle departure (within SHUTTLE_MATCH)."""
    results = []
    for event in found:
        if event.station != EMPALME or event.key != LLOMA_LLARGA:
            continue
        nearby = timetable.upcoming(event.when - SHUTTLE_MATCH, horizon=2 * SHUTTLE_MATCH)
        results.append((event.when, any(d.starts_here for d in nearby)))
    return sorted(results)


@dataclass(frozen=True)
class ShuttleRun:
    scheduled: datetime
    reached_la_granja: datetime

    @property
    def minutes(self) -> float:
        return (self.reached_la_granja - self.scheduled).total_seconds() / 60


def shuttle_runs(found: Sequence[Event], timetable: Timetable) -> list[ShuttleRun]:
    """Each shuttle reaching La Granja, against the latest scheduled departure before it.
    Arrivals that fit a tram passing through to Lloma Llarga better are skipped."""
    runs = []
    window = timedelta(minutes=15)
    for arrival in at_la_granja(found, LLOMA_LLARGA):
        reached = arrival.reached
        before = [
            d for d in timetable.upcoming(reached - window, horizon=window) if d.at <= reached
        ]
        if not before:
            continue
        latest = max(before, key=lambda d: d.at)
        if latest.starts_here:
            runs.append(ShuttleRun(latest.at, reached))
    return runs
