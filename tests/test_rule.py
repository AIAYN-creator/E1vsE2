from pathlib import Path

import pytest

from e1vse2.metro import Arrival, parse
from e1vse2.rule import Outcome, decide, name_key

FIXTURES = Path(__file__).parent / "fixtures"


def tram(destination: str, minutes: int, line: str = "4") -> Arrival:
    return Arrival(line=line, destination=destination, wait=f"{minutes} min")


def test_lloma_llarga_first_means_empalme_2():
    verdict = decide([tram("Ll. Llarga - Terramelar", 4), tram("Mas del Rosari", 9)])
    assert verdict.outcome is Outcome.PLATFORM
    assert verdict.platform == 2
    assert verdict.tram.destination == "Ll. Llarga - Terramelar"


@pytest.mark.parametrize(
    "destination", ["Mas del Rosari", "Fira València", "Vicent Andrés Estellés"]
)
def test_anything_else_first_means_empalme_1(destination):
    verdict = decide([tram(destination, 4), tram("Ll. Llarga - Terramelar", 9)])
    assert verdict.platform == 1


def test_the_order_comes_from_the_minutes_not_the_panel_listing():
    verdict = decide([tram("Mas del Rosari", 9), tram("Ll. Llarga - Terramelar", 4)])
    assert verdict.platform == 2


def test_trams_heading_down_are_ignored():
    verdict = decide([tram("Dr. Lluch", 3), tram("Empalme", 4), tram("Fira València", 6)])
    assert verdict.platform == 1


def test_other_lines_are_ignored():
    verdict = decide([tram("Ll. Llarga - Terramelar", 3, line="2"), tram("Mas del Rosari", 6)])
    assert verdict.platform == 1


@pytest.mark.parametrize("minutes", [0, 1, 2, 3])
def test_a_tram_about_to_reach_la_granja_has_already_left_empalme(minutes):
    verdict = decide([tram("Ll. Llarga - Terramelar", minutes), tram("Mas del Rosari", 8)])
    assert verdict.platform == 1


def test_the_margin_can_be_changed():
    trams = [tram("Ll. Llarga - Terramelar", 4), tram("Mas del Rosari", 8)]
    assert decide(trams).platform == 2
    assert decide(trams, margin=4).platform == 1
    assert decide(trams, margin=0).platform == 2


def test_an_unknown_destination_is_not_a_guess():
    verdict = decide([tram("Nova Parada", 4), tram("Mas del Rosari", 9)])
    assert verdict.outcome is Outcome.UNKNOWN_DESTINATION
    assert verdict.platform is None


def test_two_platforms_at_the_same_minute_is_a_tie():
    verdict = decide([tram("Mas del Rosari", 5), tram("Ll. Llarga - Terramelar", 5)])
    assert verdict.outcome is Outcome.TIE
    assert verdict.platform is None


def test_two_trams_from_the_same_platform_at_the_same_minute_is_no_tie():
    verdict = decide([tram("Mas del Rosari", 5), tram("Fira València", 5)])
    assert verdict.platform == 1


def test_nothing_catchable_heading_up():
    assert decide([tram("Dr. Lluch", 4), tram("Fira València", 1)]).outcome is Outcome.NO_TRAMS
    assert decide([]).outcome is Outcome.NO_TRAMS


def test_unreadable_waits_are_skipped():
    unreadable = Arrival(line="4", destination="Ll. Llarga - Terramelar", wait="--")
    assert decide([unreadable, tram("Fira València", 6)]).platform == 1


def test_names_match_without_accents_or_punctuation():
    assert name_key("Fira València") == name_key("FIRA VALENCIA") == name_key("fira valència")
    assert name_key("Ll. Llarga - Terramelar") == name_key("Ll Llarga Terramelar")


def test_the_real_la_granja_panel():
    # 19:42: Fira València at 2 min has gone; Vicent Andrés Estellés and Lloma Llarga are both
    # due at 7. They leave from different platforms, so the honest answer is that it is too close.
    verdict = decide(parse((FIXTURES / "la-granja.json").read_bytes()))
    assert verdict.outcome is Outcome.TIE
