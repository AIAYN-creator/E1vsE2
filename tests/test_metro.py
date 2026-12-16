from pathlib import Path

import pytest

from e1vse2.metro import PanelError, parse, parse_wait

FIXTURES = Path(__file__).parent / "fixtures"


def load(name: str) -> bytes:
    return (FIXTURES / name).read_bytes()


def test_reads_every_tram_on_the_la_granja_panel_in_order():
    arrivals = parse(load("la-granja.json"))
    assert [(a.line, a.minutes) for a in arrivals] == [
        ("4", 2),
        ("4", 4),
        ("4", 7),
        ("4", 7),
        ("4", 9),
        ("4", 14),
        ("4", 19),
        ("4", 22),
    ]
    assert arrivals[3].destination == "Ll. Llarga - Terramelar"
    assert arrivals[1].destination == "Dr. Lluch"


def test_keeps_the_names_with_their_accents():
    arrivals = parse(load("la-granja.json"))
    assert arrivals[0].destination == "Fira València"
    assert arrivals[2].destination == "Vicent Andrés Estellés"


def test_reads_trams_of_every_line_at_empalme():
    lines = {a.line for a in parse(load("empalme.json"))}
    assert lines == {"1", "2", "4"}


def test_a_station_with_no_panel_has_no_arrivals():
    assert parse(load("unknown-station.json")) == []


@pytest.mark.parametrize("payload", [b"", b"<html>maintenance</html>", b'{"other": 1}', b"[]"])
def test_anything_that_is_not_the_panel_is_an_error(payload):
    with pytest.raises(PanelError):
        parse(payload)


@pytest.mark.parametrize(
    ("text", "minutes"),
    [
        ("0 min", 0),
        ("7 min", 7),
        ("1 h", 60),
        ("Próximo", 0),
        ("Llegando", 0),
        ("Pr�ximo", 0),
        ("", None),
        ("--", None),
    ],
)
def test_reads_the_wait(text, minutes):
    assert parse_wait(text) == minutes
