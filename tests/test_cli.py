import json
from datetime import datetime, timedelta

import pytest

from e1vse2 import __version__
from e1vse2.cli import main
from e1vse2.gtfs import Departure, TimetableError
from e1vse2.metro import EMPALME, LA_GRANJA, Arrival, PanelError

NOW = datetime(2026, 12, 17, 8, 0)


class FakeTimetable:
    def __init__(self, *minutes: float):
        self.minutes = minutes

    def upcoming(self, now):
        return [Departure(now + timedelta(minutes=m), True) for m in self.minutes]


def run(argv, panel=(), shuttle=(), la_granja=(), **overrides):
    panels = {EMPALME: panel, LA_GRANJA: la_granja}

    def fetch(station_id):
        return [Arrival("4", d, f"{m} min") for d, m in panels[station_id]]

    options = {
        "fetch": fetch,
        "timetable": lambda now: FakeTimetable(*shuttle),
        "clock": lambda: NOW,
    }
    options.update(overrides)
    return main(argv, **options)


def broken_panel(station_id):
    raise PanelError("timed out")


def no_timetable(now):
    raise TimetableError("offline")


def test_version_flag_prints_the_package_version(capsys):
    with pytest.raises(SystemExit) as exit_info:
        main(["--version"])
    assert exit_info.value.code == 0
    assert __version__ in capsys.readouterr().out


def test_says_only_the_platform(capsys):
    assert run([], panel=[("Mas del Rosari", 9)], shuttle=[4]) == 0
    assert capsys.readouterr().out == "EMPALME 2\n"


def test_a_late_tram_empalme_no_longer_lists_still_counts(capsys):
    late = [("Vicent Andrés Estellés", 6), ("Mas del Rosari", 12)]
    assert run([], panel=[("Mas del Rosari", 9)], la_granja=late, shuttle=[5]) == 0
    assert capsys.readouterr().out == "EMPALME 1\n"


def test_json_carries_both_platforms(capsys):
    assert run(["--json"], panel=[("Mas del Rosari", 3)], shuttle=[8]) == 0
    answer = json.loads(capsys.readouterr().out)
    assert answer["outcome"] == "platform"
    assert answer["platform"] == 1
    assert answer["first"]["destination"] == "Mas del Rosari"
    assert answer["empalme_1"] == {
        "destination": "Mas del Rosari",
        "leaves": "08:03",
        "minutes": 3.0,
        "source": "panel",
    }
    assert answer["empalme_2"]["leaves"] == "08:08"
    assert answer["empalme_2"]["source"] == "timetable"


def test_a_tram_already_pulling_out_does_not_count(capsys):
    assert run([], panel=[("Mas del Rosari", 0)], shuttle=[5]) == 0
    assert capsys.readouterr().out == "EMPALME 2\n"


def test_an_unknown_platform_says_it_does_not_know(capsys):
    assert run([], panel=[("Nova Parada", 3)], shuttle=[8]) == 1
    out = capsys.readouterr().out
    assert out.startswith("No lo sé")
    assert "Nova Parada" in out


def test_a_tie_says_either_platform_will_do(capsys):
    assert run([], panel=[("Mas del Rosari", 4)], shuttle=[4.5]) == 1
    assert "cualquiera" in capsys.readouterr().out


def test_no_trams_says_it_does_not_know(capsys):
    assert run(["--json"], panel=[("Dr. Lluch", 4)]) == 1
    answer = json.loads(capsys.readouterr().out)
    assert answer["outcome"] == "no_trams"
    assert answer["platform"] is None
    assert answer["first"] is None


def test_a_panel_it_cannot_read_is_an_error_not_an_answer(capsys):
    assert run([], fetch=broken_panel) == 3
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "Empalme" in captured.err


def test_no_timetable_is_an_error_not_an_answer(capsys):
    assert run(["--json"], timetable=no_timetable) == 3
    answer = json.loads(capsys.readouterr().out)
    assert answer["outcome"] == "error"
    assert "Lloma Llarga" in answer["message"]


def test_json_is_plain_ascii_so_any_console_passes_it_on_intact(capsys):
    run(["--json"], panel=[("Fira València", 5)], shuttle=[9])
    out = capsys.readouterr().out
    assert out.isascii()
    assert json.loads(out)["first"]["destination"] == "Fira València"
