from datetime import datetime, timedelta
from pathlib import Path

import pytest

from e1vse2.gtfs import Departure
from e1vse2.metro import Arrival, parse
from e1vse2.rule import Outcome, decide, name_key

FIXTURES = Path(__file__).parent / "fixtures"
NOW = datetime(2026, 12, 17, 8, 0)


def tram(destination: str, minutes: int, line: str = "4") -> Arrival:
    """A tram on the Empalme panel."""
    return Arrival(line=line, destination=destination, wait=f"{minutes} min")


def shuttle(minutes: float, starts_here: bool = True) -> Departure:
    """A Lloma Llarga departure from the timetable, minutes from NOW."""
    return Departure(NOW + timedelta(minutes=minutes), starts_here)


def test_the_shuttle_leaving_first_means_empalme_2():
    verdict = decide([tram("Mas del Rosari", 9)], [shuttle(4)], NOW)
    assert verdict.outcome is Outcome.PLATFORM
    assert verdict.platform == 2
    assert verdict.first.source == "timetable"


@pytest.mark.parametrize(
    "destination", ["Mas del Rosari", "Fira València", "Vicent Andrés Estellés"]
)
def test_an_empalme_1_tram_leaving_first_means_empalme_1(destination):
    verdict = decide([tram(destination, 3)], [shuttle(8)], NOW)
    assert verdict.platform == 1
    assert verdict.first.destination == destination


def test_both_platforms_are_reported():
    verdict = decide([tram("Mas del Rosari", 3)], [shuttle(8)], NOW)
    assert verdict.empalme_1.leaves == NOW + timedelta(minutes=3)
    assert verdict.empalme_2.leaves == NOW + timedelta(minutes=8)


def test_trams_heading_down_and_other_lines_are_ignored():
    panel = [tram("Dr. Lluch", 2), tram("Torrent", 2, line="1"), tram("Fira València", 9)]
    assert decide(panel, [shuttle(5)], NOW).platform == 2


def test_a_tram_leaving_before_you_can_walk_there_is_gone():
    assert decide([tram("Mas del Rosari", 0)], [shuttle(5)], NOW).platform == 2
    assert decide([tram("Mas del Rosari", 1)], [shuttle(5)], NOW).platform == 1
    assert decide([tram("Mas del Rosari", 1)], [shuttle(5)], NOW, walk=2).platform == 2


def test_a_shuttle_that_has_left_is_gone():
    assert decide([tram("Mas del Rosari", 6)], [shuttle(0.5)], NOW).platform == 1


def test_too_close_to_call_is_a_tie():
    verdict = decide([tram("Mas del Rosari", 4)], [shuttle(4.5)], NOW)
    assert verdict.outcome is Outcome.TIE
    assert verdict.platform is None


def test_a_minute_apart_is_not_a_tie():
    assert decide([tram("Mas del Rosari", 4)], [shuttle(5)], NOW).platform == 1


def test_two_trams_from_the_same_platform_together_are_no_tie():
    panel = [tram("Mas del Rosari", 4), tram("Fira València", 4)]
    assert decide(panel, [shuttle(9)], NOW).platform == 1


def test_a_tram_passing_through_to_lloma_llarga_is_not_a_guess():
    verdict = decide([tram("Mas del Rosari", 9)], [shuttle(4, starts_here=False)], NOW)
    assert verdict.outcome is Outcome.UNKNOWN_PLATFORM
    assert verdict.first.source == "timetable"


def test_the_shuttle_on_its_way_back_shows_on_the_panel_and_is_empalme_2():
    # Recorded 16/12: the 20:28 shuttle showed on the Empalme panel at 20:12 as "14 min".
    verdict = decide(
        [tram("Ll. Llarga - Terramelar", 8), tram("Fira València", 12)], [shuttle(10)], NOW
    )
    assert verdict.outcome is Outcome.PLATFORM
    assert verdict.platform == 2


def test_a_lloma_llarga_tram_on_the_panel_that_is_not_the_shuttle_is_not_a_guess():
    verdict = decide([tram("Ll. Llarga - Terramelar", 4), tram("Fira València", 9)], [], NOW)
    assert verdict.outcome is Outcome.UNKNOWN_PLATFORM


def test_an_unknown_destination_on_the_panel_is_not_a_guess():
    verdict = decide([tram("Nova Parada", 3)], [shuttle(8)], NOW)
    assert verdict.outcome is Outcome.UNKNOWN_PLATFORM
    assert verdict.first.destination == "Nova Parada"


def test_beyond_the_horizon_there_is_no_answer():
    assert decide([], [shuttle(16)], NOW).outcome is Outcome.NO_TRAMS
    assert decide([], [], NOW).outcome is Outcome.NO_TRAMS


def test_with_the_panel_empty_the_shuttle_can_still_decide():
    assert decide([], [shuttle(6)], NOW).platform == 2


def test_the_real_empalme_panel_against_a_shuttle():
    # 19:42: on the panel, Vicent Andrés Estellés leaves in 5 min.
    panel = parse((FIXTURES / "empalme.json").read_bytes())
    assert decide(panel, [shuttle(9)], NOW).platform == 1
    assert decide(panel, [shuttle(3)], NOW).platform == 2


def test_names_match_without_accents_or_punctuation():
    assert name_key("Fira València") == name_key("FIRA VALENCIA") == name_key("fira valència")
    assert name_key("Ll. Llarga - Terramelar") == name_key("Ll Llarga Terramelar")
