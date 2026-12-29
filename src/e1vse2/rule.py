"""Which Empalme platform the next tram up to Campus leaves from.

Both platforms are compared on the same clock, departures from Empalme, each from its best source:

- Empalme 1: the live "next trains" panel of La Granja, the next stop up, less the time it takes
  to get there. Empalme's own panel can show the timetable instead of the real time, and then it
  drops a late tram before it has come. It is the fallback when La Granja's lists none.
- Empalme's panel also lists the shuttle, normally only while it is on its way back from Lloma
  Llarga, and the trams passing through to Lloma Llarga.
- Empalme 2: the timetable of the Lloma Llarga shuttle, which starts its run there and so leaves
  on time.

The first tram you can still reach decides. When the answer is not clear, the verdict says so
instead of guessing.
"""

from __future__ import annotations

import unicodedata
from collections.abc import Iterable
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from enum import Enum

from e1vse2.gtfs import Departure
from e1vse2.metro import Arrival

LINE = "4"

WALK = 1
"""Trams leaving sooner than this are gone: a tram the panel shows at "0 min" is already pulling
out. There is no point tuning it further. Miss Empalme 2 by a hair and the next tram is Empalme 1,
since the shuttle only runs every twenty minutes; miss Empalme 1 and you just ask again."""

HORIZON = 60
"""How far ahead an answer is given. Late in the evening trams to Campus are twenty minutes or more
apart, so a shorter look ahead would find none and say nothing useful."""

PANEL_REACH = 15
"""How far ahead the Empalme panel is trusted to list every Empalme 1 tram, at the least. It shows
about eight trams of all lines: some twenty minutes by day, longer at night. A timetabled shuttle
counts only up to the furthest tram the panel shows, or this, whichever is later; past it an
Empalme 1 tram could leave first without being on the panel yet."""

RUN_TO_LA_GRANJA = 3
"""Minutes from Empalme 1 to La Granja: the median recorded while Empalme's panel was live."""

TIE = timedelta(minutes=1)
"""Departures from different platforms closer than this are too close to call. The panel counts
whole minutes, so a tram shown at "4 min" leaves any time in the next minute after that."""


def name_key(name: str) -> str:
    """A station name reduced to plain lowercase letters and digits, so spelling variants match."""
    decomposed = unicodedata.normalize("NFKD", name)
    return "".join(c for c in decomposed.lower() if c.isascii() and c.isalnum())


EMPALME_1 = {name_key(n) for n in ("Mas del Rosari", "Fira València", "Vicent Andrés Estellés")}
HEADING_DOWN = {name_key(n) for n in ("Dr. Lluch", "Empalme")}
LLOMA_LLARGA = name_key("Ll. Llarga - Terramelar")

SHUTTLE_MATCH = timedelta(minutes=3)
"""A Lloma Llarga tram on the Empalme panel this close to a scheduled shuttle is that shuttle."""


class Outcome(Enum):
    PLATFORM = "platform"
    """A platform was chosen."""
    UNKNOWN_PLATFORM = "unknown_platform"
    """The next tram is one whose platform nobody has confirmed."""
    TIE = "tie"
    """The next two trams leave from different platforms at about the same time."""
    NO_TRAMS = "no_trams"
    """Nothing heading up that can still be caught within the horizon."""


@dataclass(frozen=True)
class Candidate:
    leaves: datetime
    platform: int | None
    destination: str
    source: str
    """"panel" for the live Empalme panel, "timetable" for the shuttle timetable."""


@dataclass(frozen=True)
class Verdict:
    outcome: Outcome
    platform: int | None = None
    first: Candidate | None = None
    """The tram the answer was decided on, or the one that made it unclear."""
    empalme_1: Candidate | None = None
    empalme_2: Candidate | None = None


def time_from_la_granja(empalme: Iterable[Arrival], la_granja: Iterable[Arrival]) -> list[Arrival]:
    """Empalme's panel with its Empalme 1 trams replaced by those La Granja is waiting for.

    A tram too close to La Granja to be still at Empalme is left out. If La Granja lists no
    Empalme 1 tram that is still at Empalme, Empalme's panel is returned as it is.
    """

    def from_empalme_1(tram: Arrival) -> bool:
        return tram.line == LINE and name_key(tram.destination) in EMPALME_1

    empalme = list(empalme)
    coming = [
        t
        for t in la_granja
        if from_empalme_1(t) and t.minutes is not None and t.minutes >= RUN_TO_LA_GRANJA
    ]
    if not coming:
        return empalme
    return [t for t in empalme if not from_empalme_1(t)] + [
        replace(t, wait=f"{t.minutes - RUN_TO_LA_GRANJA} min") for t in coming
    ]


def candidates(
    empalme: Iterable[Arrival], lloma_llarga: Iterable[Departure], now: datetime
) -> list[Candidate]:
    lloma_llarga = list(lloma_llarga)
    shuttles = [d.at for d in lloma_llarga if d.starts_here]
    found = []
    for tram in empalme:
        key = name_key(tram.destination)
        if tram.line != LINE or key in HEADING_DOWN or tram.minutes is None:
            continue
        leaves = now + timedelta(minutes=tram.minutes)
        if key in EMPALME_1:
            platform = 1
        elif key == LLOMA_LLARGA and any(abs(leaves - s) <= SHUTTLE_MATCH for s in shuttles):
            platform = 2
        else:
            platform = None
        found.append(Candidate(leaves, platform, tram.destination, "panel"))
    for departure in lloma_llarga:
        platform = 2 if departure.starts_here else None
        found.append(Candidate(departure.at, platform, "Ll. Llarga - Terramelar", "timetable"))
    return sorted(found, key=lambda c: c.leaves)


def decide(
    empalme: Iterable[Arrival],
    lloma_llarga: Iterable[Departure],
    now: datetime,
    walk: int = WALK,
) -> Verdict:
    """The platform to wait at, from the trams due at Empalme and the shuttle timetable."""
    empalme = list(empalme)
    shown = [a.minutes for a in empalme if a.minutes is not None]
    panel_reach = now + timedelta(minutes=max([PANEL_REACH, *shown]))
    reachable = [
        c
        for c in candidates(empalme, lloma_llarga, now)
        if now + timedelta(minutes=walk) <= c.leaves <= now + timedelta(minutes=HORIZON)
        and (c.source == "panel" or c.leaves <= panel_reach)
    ]
    first_1 = next((c for c in reachable if c.platform == 1), None)
    first_2 = next((c for c in reachable if c.platform == 2), None)
    if not reachable:
        return Verdict(Outcome.NO_TRAMS)

    first = reachable[0]
    if first.platform is None:
        return Verdict(Outcome.UNKNOWN_PLATFORM, first=first, empalme_1=first_1, empalme_2=first_2)

    for other in reachable[1:]:
        if other.leaves - first.leaves >= TIE:
            break
        if other.platform != first.platform:
            return Verdict(Outcome.TIE, first=first, empalme_1=first_1, empalme_2=first_2)

    return Verdict(
        Outcome.PLATFORM, first.platform, first=first, empalme_1=first_1, empalme_2=first_2
    )
