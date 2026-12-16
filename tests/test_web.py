import json
from datetime import datetime, timedelta
from wsgiref.util import setup_testing_defaults

from e1vse2.gtfs import Departure, TimetableError
from e1vse2.metro import Arrival, PanelError
from e1vse2.web import BUNDLED_TIMETABLE, App, Panel, load_timetable

NOW = datetime(2026, 12, 17, 8, 0)


class FakeTimetable:
    def __init__(self, *minutes):
        self.minutes = minutes

    def upcoming(self, now):
        return [Departure(now + timedelta(minutes=m), True) for m in self.minutes]


def make_app(panel=(("Mas del Rosari", 9),), shuttle=(4,), fetch=None, timetable=None):
    def default_fetch(station_id):
        return [Arrival("4", d, f"{m} min") for d, m in panel]

    return App(
        panel=Panel(fetch or default_fetch),
        timetable=timetable or (lambda now: FakeTimetable(*shuttle)),
        clock=lambda: NOW,
    )


def get(app, path):
    environ = {"PATH_INFO": path}
    setup_testing_defaults(environ)
    seen = {}

    def start_response(status, headers):
        seen["status"], seen["headers"] = status, dict(headers)

    body = b"".join(app(environ, start_response)).decode()
    return seen["status"], seen["headers"], body


def test_the_api_answers_like_the_cli():
    status, headers, body = get(make_app(), "/api/anden")
    assert status == "200 OK"
    assert headers["Content-Type"] == "application/json"
    answer = json.loads(body)
    assert answer["platform"] == 2
    assert answer["message"] == "EMPALME 2"
    assert answer["checked_at"] == "08:00:00"


def test_the_page_shows_the_platform_big():
    status, headers, body = get(make_app(), "/")
    assert status == "200 OK"
    assert headers["Content-Type"].startswith("text/html")
    assert '<span class="word">Empalme</span><span class="number">2</span>' in body
    assert "<title>Empalme 2 · E1vsE2</title>" in body
    assert "Ll. Llarga - Terramelar, sale a las 08:04" in body


def test_answers_can_be_cached_for_twenty_seconds():
    _, headers, _ = get(make_app(), "/api/anden")
    assert "s-maxage=20" in headers["Cache-Control"]


def test_no_clear_answer_shows_a_question_mark_and_why():
    _, _, body = get(make_app(panel=[("Nova Parada", 3)], shuttle=[8]), "/")
    assert '<span class="number">?</span>' in body
    assert "Nova Parada" in body


def test_text_from_the_panel_is_escaped():
    _, _, body = get(make_app(panel=[("<script>x</script>", 3)], shuttle=[]), "/")
    assert "<script>x" not in body
    assert "&lt;script&gt;" in body


def test_a_panel_it_cannot_read_is_a_503_that_is_not_cached():
    def broken(station_id):
        raise PanelError("timed out")

    status, headers, body = get(make_app(fetch=broken), "/api/anden")
    assert status == "503 Service Unavailable"
    assert headers["Cache-Control"] == "no-store"
    assert json.loads(body)["outcome"] == "error"


def test_no_timetable_is_a_503():
    def missing(now):
        raise TimetableError("offline")

    status, _, body = get(make_app(timetable=missing), "/")
    assert status == "503 Service Unavailable"
    assert "Lloma Llarga" in body


def test_unknown_paths_are_404():
    status, _, _ = get(make_app(), "/admin")
    assert status == "404 Not Found"


def test_trailing_slashes_are_forgiven():
    status, _, _ = get(make_app(), "/api/anden/")
    assert status == "200 OK"


def test_the_panel_is_fetched_at_most_once_every_twenty_seconds():
    calls = []

    def fetch(station_id):
        calls.append(station_id)
        return []

    clock = iter([0.0, 10.0, 25.0, 25.0])  # first fetch, cached at 10 s, refetched at 25 s
    panel = Panel(fetch)
    for _ in range(3):
        panel.get(monotonic=lambda: next(clock))
    assert len(calls) == 2


def test_the_bundled_timetable_is_there_and_readable():
    assert BUNDLED_TIMETABLE.exists()
    upcoming = load_timetable(datetime(2026, 12, 17, 8, 0)).upcoming(datetime(2026, 12, 17, 8, 0))
    assert any(d.starts_here for d in upcoming)
