import pytest

from e1vse2.live import leaving_empalme
from e1vse2.metro import EMPALME, LA_GRANJA, Arrival, PanelError


def tram(destination: str, minutes: int, line: str = "4") -> Arrival:
    return Arrival(line, destination, f"{minutes} min")


def leaving(empalme, la_granja):
    """What is about to leave Empalme, as (destination, minutes); a panel can be an error."""

    def fetch(station_id):
        panel = {EMPALME: empalme, LA_GRANJA: la_granja}[station_id]
        if isinstance(panel, Exception):
            raise panel
        return panel

    return [(t.destination, t.minutes) for t in leaving_empalme(fetch)]


def test_empalme_1_trams_are_timed_from_la_granja():
    # 22 December, 11:16: Empalme gave the timetabled time; the tram was running late.
    empalme = [tram("Vicent Andrés Estellés", 6)]
    la_granja = [tram("Vicent Andrés Estellés", 14)]
    assert leaving(empalme, la_granja) == [("Vicent Andrés Estellés", 11)]


def test_a_late_tram_empalme_has_dropped_is_still_coming():
    # 22 December, 11:24: Empalme had already taken it for gone.
    empalme = [tram("Mas del Rosari", 8)]
    la_granja = [tram("Vicent Andrés Estellés", 6), tram("Mas del Rosari", 11)]
    assert leaving(empalme, la_granja) == [("Vicent Andrés Estellés", 3), ("Mas del Rosari", 8)]


def test_a_tram_already_past_empalme_is_left_out():
    la_granja = [tram("Mas del Rosari", 2), tram("Vicent Andrés Estellés", 12)]
    assert leaving([], la_granja) == [("Vicent Andrés Estellés", 9)]


def test_everything_else_stays_as_empalme_shows_it():
    empalme = [tram("Ll. Llarga - Terramelar", 5), tram("Torrent", 2, line="1")]
    la_granja = [
        tram("Ll. Llarga - Terramelar", 8),
        tram("Dr. Lluch", 4),
        tram("Mas del Rosari", 10),
    ]
    assert leaving(empalme, la_granja) == [
        ("Ll. Llarga - Terramelar", 5),
        ("Torrent", 2),
        ("Mas del Rosari", 7),
    ]


@pytest.mark.parametrize("la_granja", [PanelError("timed out"), [], [tram("Dr. Lluch", 4)]])
def test_without_empalme_1_trams_from_la_granja_empalme_is_used(la_granja):
    assert leaving([tram("Mas del Rosari", 9)], la_granja) == [("Mas del Rosari", 9)]


def test_empalme_is_still_needed():
    with pytest.raises(PanelError):
        leaving(PanelError("timed out"), [tram("Mas del Rosari", 9)])
