"""Which Empalme platform the next tram up to Campus leaves from.

Every tram heading up passes La Granja right after Empalme, whichever platform it left from, and
trams do not overtake each other. So the order on La Granja's panel is the order they leave
Empalme in, and the first one there you can still catch decides the platform. No travel times
are worked out: the traffic light before La Granja delays everyone alike and cannot reorder them.

When the answer is not clear, the verdict says so instead of guessing.
"""

from __future__ import annotations

import unicodedata
from collections.abc import Iterable
from dataclasses import dataclass
from enum import Enum

from e1vse2.metro import Arrival

LINE = "4"

MISSED_WITHIN = 3
"""A tram due at La Granja within this many minutes is treated as gone.

It covers two things: the run from Empalme to La Granja, which the panel puts at one or two
minutes but takes longer in practice, even with the traffic light green; and getting off the
metro and onto the tram platform. The test week is where this number gets settled.
"""


def name_key(name: str) -> str:
    """A station name reduced to plain lowercase letters and digits, so spelling variants match."""
    decomposed = unicodedata.normalize("NFKD", name)
    return "".join(c for c in decomposed.lower() if c.isascii() and c.isalnum())


PLATFORM_BY_DESTINATION = {
    name_key("Ll. Llarga - Terramelar"): 2,
    name_key("Mas del Rosari"): 1,
    name_key("Fira València"): 1,
    # Listed on the Empalme panel, which never shows Empalme 2, so it leaves from Empalme 1.
    # Still to be confirmed on the platform itself.
    name_key("Vicent Andrés Estellés"): 1,
}

HEADING_DOWN = {name_key("Dr. Lluch"), name_key("Empalme")}


class Outcome(Enum):
    PLATFORM = "platform"
    """A platform was chosen."""
    UNKNOWN_DESTINATION = "unknown_destination"
    """The next tram goes somewhere the rule has never seen."""
    TIE = "tie"
    """The next two trams leave from different platforms at the same minute."""
    NO_TRAMS = "no_trams"
    """The panel shows no tram heading up that can still be caught."""


@dataclass(frozen=True)
class Verdict:
    outcome: Outcome
    platform: int | None = None
    tram: Arrival | None = None


def decide(la_granja: Iterable[Arrival], margin: int = MISSED_WITHIN) -> Verdict:
    """The platform to wait at in Empalme, from the arrivals on La Granja's panel.

    Trams due at La Granja within `margin` minutes are treated as already gone.
    """
    heading_up = [
        tram
        for tram in la_granja
        if tram.line == LINE and name_key(tram.destination) not in HEADING_DOWN
    ]
    catchable = sorted(
        (t for t in heading_up if t.minutes is not None and t.minutes > margin),
        key=lambda t: t.minutes,
    )
    if not catchable:
        return Verdict(Outcome.NO_TRAMS)

    first = catchable[0]
    platform = PLATFORM_BY_DESTINATION.get(name_key(first.destination))
    if platform is None:
        return Verdict(Outcome.UNKNOWN_DESTINATION, tram=first)

    for other in catchable[1:]:
        if other.minutes != first.minutes:
            break
        other_platform = PLATFORM_BY_DESTINATION.get(name_key(other.destination))
        if other_platform != platform:
            return Verdict(Outcome.TIE, tram=first)

    return Verdict(Outcome.PLATFORM, platform=platform, tram=first)
