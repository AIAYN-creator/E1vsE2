"""The live panels, read together: what is about to leave Empalme.

Empalme's own panel is not enough. Since 21 December 2026 it has given Empalme 1 trams their
timetabled time instead of the real one, and dropped late ones before they came. La Granja, the
next stop up, still follows them, so it is read too (see rule.time_from_la_granja).
"""

from __future__ import annotations

from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor

from e1vse2.metro import EMPALME, LA_GRANJA, Arrival, PanelError
from e1vse2.rule import time_from_la_granja


def leaving_empalme(fetch: Callable[[int], list[Arrival]]) -> list[Arrival]:
    """Empalme's panel, with Empalme 1 trams timed from La Granja's.

    Both are asked at once, so it takes no longer than one. Raises PanelError if Empalme's cannot
    be read; without La Granja's, Empalme's is used as it is.
    """
    with ThreadPoolExecutor(max_workers=2) as pool:
        empalme, la_granja = pool.submit(fetch, EMPALME), pool.submit(fetch, LA_GRANJA)
        panel = empalme.result()
        try:
            return time_from_la_granja(panel, la_granja.result())
        except PanelError:
            return panel
