"""Read the "next trains" panel of a Metrovalencia station.

There is no public API. metrovalencia.es fills its panel by POSTing to a WordPress AJAX endpoint,
which answers with JSON wrapping an HTML fragment; this reads that same fragment.

Names are kept exactly as the panel writes them, accents included. Comparing them is the rule's
job, not this module's.
"""

from __future__ import annotations

import html
import json
import re
import urllib.parse
import urllib.request
from dataclasses import dataclass

from e1vse2 import __version__

ENDPOINT = "https://www.metrovalencia.es/wp-admin/admin-ajax.php"
USER_AGENT = f"e1vse2/{__version__} (+https://github.com/AIAYN-creator/E1vsE2)"

EMPALME = 29
LA_GRANJA = 105
PALAU_DE_CONGRESSOS = 55
CAMPUS = 103

_ITEM_MARKER = "item--proximos"
_LINE = re.compile(r"linea-(\d+)")
_DESTINATION = re.compile(r'<div class="nombre-estacion">\s*([^<]+?)\s*</div>')
_WAIT = re.compile(r'class="minutos[^"]*">\s*([^<]+?)\s*<')
_MINUTES = re.compile(r"^(\d+)\s*min")
_HOURS = re.compile(r"^(\d+)\s*h")


class PanelError(Exception):
    """The panel could not be read: network trouble, or an answer that is not the panel."""


@dataclass(frozen=True)
class Arrival:
    line: str
    destination: str
    wait: str
    """The wait exactly as the panel shows it, such as "7 min"."""

    @property
    def minutes(self) -> int | None:
        """The wait in whole minutes, or None when it cannot be read."""
        return parse_wait(self.wait)


def parse_wait(text: str) -> int | None:
    lowered = text.strip().lower()
    if lowered.startswith(("pr", "lleg")):  # "Próximo", "Llegando"
        return 0
    if match := _MINUTES.match(lowered):
        return int(match.group(1))
    if match := _HOURS.match(lowered):
        return int(match.group(1)) * 60
    return None


def parse(payload: str | bytes) -> list[Arrival]:
    """The arrivals in a panel response, in the order the panel lists them."""
    try:
        fragment = json.loads(payload)["html"]
    except (ValueError, KeyError, TypeError) as error:
        raise PanelError("the answer is not a Metrovalencia panel") from error

    arrivals = []
    for item in fragment.split(_ITEM_MARKER)[1:]:
        line = _LINE.search(item)
        destination = _DESTINATION.search(item)
        wait = _WAIT.search(item)
        if line and destination and wait:
            arrivals.append(
                Arrival(
                    line=line.group(1),
                    destination=html.unescape(destination.group(1)),
                    wait=html.unescape(wait.group(1)),
                )
            )
    return arrivals


def fetch(station_id: int, timeout: float = 8.0) -> list[Arrival]:
    """The arrivals at a station right now. Raises PanelError if the panel cannot be read."""
    inner = urllib.parse.urlencode({"action": "info-estacion", "id": station_id})
    body = urllib.parse.urlencode({"action": "formularios_ajax", "data": inner}).encode()
    request = urllib.request.Request(
        ENDPOINT,
        data=body,
        headers={
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "User-Agent": USER_AGENT,
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = response.read()
    except OSError as error:
        raise PanelError(f"could not reach metrovalencia.es: {error}") from error
    return parse(payload)
