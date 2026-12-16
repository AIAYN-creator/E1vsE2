import json
from pathlib import Path

import pytest

from e1vse2 import __version__
from e1vse2.cli import main
from e1vse2.metro import LA_GRANJA, Arrival, PanelError, parse

FIXTURES = Path(__file__).parent / "fixtures"


def panel(*trams: tuple[str, int]):
    """A fetch that returns these trams, and checks it was asked for La Granja."""

    def fetch(station_id: int) -> list[Arrival]:
        assert station_id == LA_GRANJA
        return [Arrival(line="4", destination=d, wait=f"{m} min") for d, m in trams]

    return fetch


def broken(station_id: int) -> list[Arrival]:
    raise PanelError("timed out")


def test_version_flag_prints_the_package_version(capsys):
    with pytest.raises(SystemExit) as exit_info:
        main(["--version"])
    assert exit_info.value.code == 0
    assert __version__ in capsys.readouterr().out


def test_says_only_the_platform(capsys):
    fetch = panel(("Ll. Llarga - Terramelar", 4), ("Mas del Rosari", 9))
    assert main([], fetch=fetch) == 0
    assert capsys.readouterr().out == "EMPALME 2\n"


def test_json_carries_the_platform_and_the_tram(capsys):
    fetch = panel(("Mas del Rosari", 5), ("Ll. Llarga - Terramelar", 9))
    assert main(["--json"], fetch=fetch) == 0
    answer = json.loads(capsys.readouterr().out)
    assert answer["outcome"] == "platform"
    assert answer["platform"] == 1
    assert answer["tram"]["destination"] == "Mas del Rosari"
    assert answer["tram"]["minutes_to_la_granja"] == 5


def test_an_unknown_destination_says_it_does_not_know(capsys):
    assert main([], fetch=panel(("Nova Parada", 5))) == 1
    out = capsys.readouterr().out
    assert out.startswith("No lo sé")
    assert "Nova Parada" in out


def test_a_tie_says_either_platform_will_do(capsys):
    fetch = panel(("Mas del Rosari", 5), ("Ll. Llarga - Terramelar", 5))
    assert main([], fetch=fetch) == 1
    assert "cualquiera" in capsys.readouterr().out


def test_no_trams_says_it_does_not_know(capsys):
    assert main(["--json"], fetch=panel(("Dr. Lluch", 4))) == 1
    answer = json.loads(capsys.readouterr().out)
    assert answer["outcome"] == "no_trams"
    assert answer["platform"] is None
    assert answer["tram"] is None


def test_a_panel_it_cannot_read_is_an_error_not_an_answer(capsys):
    assert main([], fetch=broken) == 3
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "timed out" in captured.err


def test_a_panel_error_in_json(capsys):
    assert main(["--json"], fetch=broken) == 3
    assert json.loads(capsys.readouterr().out)["outcome"] == "error"


def test_the_real_la_granja_panel_end_to_end(capsys):
    payload = (FIXTURES / "la-granja.json").read_bytes()
    assert main([], fetch=lambda station_id: parse(payload)) == 1
    assert "a la vez" in capsys.readouterr().out


def test_json_is_plain_ascii_so_any_console_passes_it_on_intact(capsys):
    main(["--json"], fetch=panel(("Fira València", 5)))
    out = capsys.readouterr().out
    assert out.isascii()
    assert json.loads(out)["tram"]["destination"] == "Fira València"


def test_the_margin_flag_reaches_the_rule(capsys):
    fetch = panel(("Ll. Llarga - Terramelar", 4), ("Mas del Rosari", 8))
    assert main(["--margen", "4", "--json"], fetch=fetch) == 0
    answer = json.loads(capsys.readouterr().out)
    assert answer["platform"] == 1
    assert answer["margin_minutes"] == 4
