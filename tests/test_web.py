import html
import json
import os
import re
from datetime import datetime, timedelta
from wsgiref.util import setup_testing_defaults

import pytest

from e1vse2.gtfs import Departure, TimetableError
from e1vse2.metro import EMPALME, LA_GRANJA, Arrival, PanelError
from e1vse2.web import (
    BUNDLED_TIMETABLE,
    PANEL_TTL,
    STALE_TTL,
    STRINGS,
    App,
    Panel,
    base_url,
    describe_first,
    describe_other,
    load_timetable,
    page,
    pick_language,
)

NOW = datetime(2026, 12, 17, 8, 0)


class FakeTimetable:
    def __init__(self, *minutes):
        self.minutes = minutes

    def upcoming(self, now):
        return [Departure(now + timedelta(minutes=m), True) for m in self.minutes]


def make_app(panel=(("Mas del Rosari", 9),), shuttle=(4,), fetch=None, timetable=None):
    def default_fetch(station_id):
        return [Arrival("4", d, f"{m} min") for d, m in panel] if station_id == EMPALME else []

    return App(
        panel=Panel(fetch or default_fetch),
        timetable=timetable or (lambda now: FakeTimetable(*shuttle)),
        clock=lambda: NOW,
    )


def get(app, path, **extra):
    environ = {"PATH_INFO": path, **extra}
    setup_testing_defaults(environ)
    seen = {}

    def start_response(status, headers):
        seen["status"], seen["headers"] = status, dict(headers)

    body = b"".join(app(environ, start_response))
    if not seen["headers"]["Content-Type"].startswith("image/"):
        body = body.decode()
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
    assert "Ll. Llarga - Terramelar, en 4 min · 08:04" in body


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


def test_each_panel_is_fetched_at_most_once_every_twenty_seconds():
    calls = []

    def fetch(station_id):
        calls.append(station_id)
        return []

    clock = iter([0.0, 10.0, 25.0, 25.0])  # first fetch, cached at 10 s, refetched at 25 s
    panel = Panel(fetch)
    for _ in range(3):
        panel.get(monotonic=lambda: next(clock))
    assert sorted(calls) == [EMPALME, EMPALME, LA_GRANJA, LA_GRANJA]


def test_the_bundled_timetable_is_there_and_readable():
    assert BUNDLED_TIMETABLE.exists()
    upcoming = load_timetable(datetime(2026, 12, 17, 8, 0)).upcoming(datetime(2026, 12, 17, 8, 0))
    assert any(d.starts_here for d in upcoming)


def test_the_icons_and_the_share_image_are_served():
    for name, kind in [
        ("favicon.ico", "image/x-icon"),
        ("favicon.svg", "image/svg+xml"),
        ("apple-touch-icon.png", "image/png"),
        ("icon-512.png", "image/png"),
        ("share.png", "image/png"),
    ]:
        status, headers, body = get(make_app(), "/" + name)
        assert status == "200 OK", name
        assert headers["Content-Type"] == kind
        assert len(body) == int(headers["Content-Length"]) > 100
        assert "max-age=86400" in headers["Cache-Control"]


def test_serving_a_file_never_asks_metrovalencia():
    def broken(station_id):
        raise AssertionError("the panel was fetched")

    status, _, _ = get(make_app(fetch=broken), "/favicon.ico")
    assert status == "200 OK"


def test_health_and_qr_answer_without_asking_anyone():
    def broken(*args):
        raise AssertionError("the panel or the timetable was asked")

    app = make_app(fetch=broken, timetable=broken)
    status, headers, body = get(app, "/health")
    assert status == "200 OK"
    assert headers["Content-Type"] == "application/json"
    assert headers["Cache-Control"] == "no-store"
    assert json.loads(body) == {"status": "ok"}

    status, headers, body = get(app, "/qr")
    assert status == "302 Found"
    assert headers["Location"] == "/"
    assert headers["Cache-Control"] == "no-store"
    assert body == ""


def test_only_known_files_are_served():
    status, _, _ = get(make_app(), "/../pyproject.toml")
    assert status == "404 Not Found"


def test_the_page_carries_icons_and_a_share_preview_on_its_own_address():
    _, _, body = get(make_app(), "/", HTTP_HOST="e1vse2.com", HTTP_X_FORWARDED_PROTO="https")
    assert re.search(r'<link rel="icon" href="/favicon.svg\?v=[0-9a-f]{10}" type="image/svg', body)
    assert re.search(r'<meta property="og:image" content="https://e1vse2.com/share.png\?v=', body)
    assert '<meta property="og:title" content="Empalme 1 o 2">' in body
    assert '<meta name="twitter:card" content="summary_large_image">' in body


def test_the_page_can_be_installed_as_an_app():
    status, headers, body = get(make_app(), "/manifest.webmanifest")
    assert status == "200 OK"
    assert headers["Content-Type"] == "application/manifest+json; charset=utf-8"
    manifest = json.loads(body)
    assert manifest["name"] == manifest["short_name"] == "E1vsE2"
    assert manifest["display"] == "standalone"
    assert manifest["start_url"] == "/"
    for icon in manifest["icons"]:
        assert get(make_app(), icon["src"])[0] == "200 OK"
    link = r'<link rel="manifest" href="/manifest\.webmanifest\?v=[0-9a-f]{10}">'
    assert re.search(link, page(platform_payload()))


def test_icon_urls_change_when_the_drawing_changes(tmp_path, monkeypatch):
    from e1vse2 import web

    (tmp_path / "favicon.svg").write_text("<svg>a</svg>")
    monkeypatch.setattr(web, "STATIC", tmp_path)
    first = web.versioned("favicon.svg")
    assert first == web.versioned("favicon.svg")
    (tmp_path / "favicon.svg").write_text("<svg>b</svg>")
    assert web.versioned("favicon.svg") != first


def test_a_versioned_url_still_serves_the_file():
    status, headers, _ = get(make_app(), "/favicon.svg", QUERY_STRING="v=0123456789")
    assert status == "200 OK"
    assert headers["Content-Type"] == "image/svg+xml"


def test_the_page_follows_the_system_colour_scheme():
    _, _, body = get(make_app(), "/")
    assert "@media (prefers-color-scheme: light)" in body
    assert '<meta name="theme-color" content="#fff" media="(prefers-color-scheme: light)">' in body
    assert '<meta name="theme-color" content="#000" media="(prefers-color-scheme: dark)">' in body


def test_a_cached_panel_answers_from_when_it_was_read_not_from_now():
    seconds = [0.0]
    wall = [NOW]
    app = App(
        panel=Panel(
            lambda station_id: (
                [Arrival("4", "Mas del Rosari", "9 min")] if station_id == EMPALME else []
            ),
            monotonic=lambda: seconds[0],
        ),
        timetable=lambda now: FakeTimetable(),
        clock=lambda: wall[0],
    )
    _, first = app.answer()
    assert first["checked_at"] == "08:00:00"
    assert first["first"]["leaves"] == "08:09"

    seconds[0], wall[0] = 19.0, NOW + timedelta(seconds=59)
    _, cached = app.answer()
    assert cached["checked_at"] == "08:00:00"
    assert cached["first"] == first["first"]

    seconds[0], wall[0] = PANEL_TTL + 40, NOW + timedelta(seconds=60)
    _, fresh = app.answer()
    assert fresh["checked_at"] == "08:01:00"
    assert fresh["first"]["leaves"] == "08:10"


def test_a_tie_shows_both_platforms():
    _, _, body = get(make_app(panel=[("Mas del Rosari", 9)], shuttle=[9]), "/")
    assert '<span class="number number--tie">1 o 2</span>' in body
    assert "<title>Empalme 1 o 2 · E1vsE2</title>" in body
    assert "cualquiera de los dos te vale" in body
    assert "No lo sé" not in re.sub(r' data-i18n="[^"]*"', "", body)
    assert ">?</span" not in body


def test_only_a_real_doubt_shows_a_question_mark():
    for payload in [
        {"outcome": "unknown_platform", "message": "No lo sé: el próximo va a «X»"},
        {"outcome": "no_trams", "message": "No lo sé: no veo ningún tranvía"},
        {"outcome": "error", "message": "No puedo leer el panel de Empalme"},
    ]:
        body = page(payload)
        assert '<span class="number">?</span>' in body, payload["outcome"]
        assert "<title>No lo sé · E1vsE2</title>" in body, payload["outcome"]


def platform_payload(empalme_1=None, empalme_2=None, platform=2):
    first = {"destination": "Ll. Llarga - Terramelar", "leaves": "08:04"}
    return {
        "outcome": "platform",
        "platform": platform,
        "message": f"EMPALME {platform}",
        "first": first,
        "empalme_1": empalme_1,
        "empalme_2": empalme_2,
        "checked_at": "08:00:00",
    }


def test_the_other_platform_is_shown_discreetly():
    payload = platform_payload(
        empalme_1={"destination": "Mas del Rosari", "leaves": "08:09"},
        empalme_2={"destination": "Ll. Llarga - Terramelar", "leaves": "08:04"},
    )
    assert describe_other(payload) == "El otro: Empalme 1, sale a las 08:09"
    assert '<p class="small other">El otro: Empalme 1, sale a las 08:09</p>' in page(payload)


def test_the_other_platform_is_left_out_when_nothing_leaves_from_it():
    payload = platform_payload(empalme_2={"destination": "X", "leaves": "08:04"})
    assert describe_other(payload) == ""
    assert 'class="small other"' not in page(payload)
    assert describe_other({"outcome": "tie", "empalme_1": {"leaves": "08:04"}}) == ""


@pytest.mark.parametrize(
    ("minutes", "when"),
    [
        ({"minutes": 4.0}, "en 4 min · 08:04"),
        ({"minutes": 4.9}, "en 4 min · 08:04"),
        ({"minutes": 1}, "en 1 min · 08:04"),
        ({"minutes": 0.5}, "ahora · 08:04"),
        ({"minutes": 0}, "ahora · 08:04"),
        ({"minutes": -0.5}, "ahora · 08:04"),
        ({"minutes": None}, "sale a las 08:04"),
        ({}, "sale a las 08:04"),
    ],
)
def test_the_wait_is_shown_next_to_the_time(minutes, when):
    tram = {"destination": "Mas del Rosari", "leaves": "08:04"} | minutes
    payload = platform_payload(empalme_1=tram) | {"first": tram}
    assert describe_first(payload) == f"Mas del Rosari, {when}"
    assert describe_other(payload) == f"El otro: Empalme 1, {when}"


@pytest.mark.parametrize(
    ("header", "lang"),
    [
        ("va", "va"),
        ("ca-ES", "va"),
        ("ca-ES-valencia,es;q=0.8", "va"),
        ("en-GB", "en"),
        ("es-ES", "es"),
        ("fr", "es"),
        ("", "es"),
        ("*", "es"),
        ("fr,en;q=0.5", "en"),
        ("es;q=0.5, en;q=0.9", "en"),
        ("en;q=0", "es"),
        ("en;q=oops, ca;q=0.3", "va"),
    ],
)
def test_the_language_is_the_best_one_the_browser_asks_for(header, lang):
    assert pick_language(header) == lang


def test_the_page_speaks_the_language_of_the_browser():
    expected = {
        "es-ES": ('lang="es"', "en 4 min · 08:04", "El otro: Empalme 1,", "Comprobado a las 08:0"),
        "ca-ES": ('lang="ca-valencia"', "en 4 min · 08:04", "L'altre: Empalme 1,", "Comprovat a"),
        "en-GB": ('lang="en"', "in 4 min · 08:04", "Other: Empalme 1,", "Checked at 08:00:00"),
    }
    for header, texts in expected.items():
        _, headers, body = get(make_app(), "/", HTTP_ACCEPT_LANGUAGE=header)
        assert headers["Vary"] == "Accept-Language, Cookie"
        assert "Set-Cookie" not in headers
        assert "s-maxage=20" in headers["Cache-Control"]
        for text in texts:
            assert text in html.unescape(body), header


def test_choosing_a_language_beats_the_browser_and_is_remembered():
    _, headers, body = get(
        make_app(), "/", QUERY_STRING="lang=va", HTTP_ACCEPT_LANGUAGE="en-GB", HTTP_COOKIE="lang=es"
    )
    assert 'lang="ca-valencia"' in body
    assert "L'altre: Empalme 1," in html.unescape(body)
    assert headers["Set-Cookie"] == "lang=va; Path=/; Max-Age=31536000; SameSite=Lax"
    assert headers["Cache-Control"] == "private, no-store"
    assert headers["Vary"] == "Accept-Language, Cookie"


def test_the_choice_is_case_insensitive():
    _, headers, body = get(make_app(), "/", QUERY_STRING="lang=EN")
    assert 'lang="en"' in body
    assert headers["Set-Cookie"].startswith("lang=en;")


def test_an_unknown_language_is_ignored():
    for extra in [{}, {"HTTP_COOKIE": "lang=en"}, {"HTTP_ACCEPT_LANGUAGE": "en-GB"}]:
        _, headers, body = get(make_app(), "/", QUERY_STRING="lang=fr", **extra)
        expected = "en" if extra else "es"
        assert f'<html lang="{expected}">' in body, extra
        assert "Set-Cookie" not in headers
        assert "s-maxage=20" in headers["Cache-Control"]


def test_the_remembered_language_beats_the_browser_without_setting_the_cookie_again():
    _, headers, body = get(make_app(), "/", HTTP_COOKIE="a=b; lang=en", HTTP_ACCEPT_LANGUAGE="es")
    assert '<html lang="en">' in body
    assert "Checked at 08:00:00" in body
    assert "Set-Cookie" not in headers
    assert headers["Vary"] == "Accept-Language, Cookie"


@pytest.mark.parametrize(
    "cookie", ["lang", "lang=", "lang=fr", "=;;==", 'lang="en', "lang=en\x00", "\x00\xff"]
)
def test_a_cookie_it_cannot_use_falls_back_to_the_browser(cookie):
    _, headers, body = get(make_app(), "/", HTTP_COOKIE=cookie, HTTP_ACCEPT_LANGUAGE="ca")
    assert '<html lang="ca-valencia">' in body
    assert "Set-Cookie" not in headers


def test_the_page_offers_the_three_languages_quietly():
    for lang, label in [("es", "Idioma"), ("va", "Idioma"), ("en", "Language")]:
        body = page(platform_payload(), lang=lang)
        nav = re.search(r'<nav class="langs" aria-label="([^"]*)">(.*?)</nav>', body)
        assert nav.group(1) == label
        links = re.findall(r'<a href="(/\?lang=\w+)"([^>]*)>(\w+)</a>', nav.group(2))
        assert [(href, text) for href, _, text in links] == [
            ("/?lang=es", "ES"),
            ("/?lang=va", "VA"),
            ("/?lang=en", "EN"),
        ]
        current = [text for _, attributes, text in links if 'aria-current="true"' in attributes]
        assert current == [lang.upper()]
        assert nav.group(2).count(" · ") == 2
        assert nav.group(2).count('class="active"') == 1
    assert body.index('class="small checked"') < body.index('<nav class="langs"')
    assert re.findall(r"<script[^>]*>(.*?)</script>", body, re.DOTALL) == [""]


def test_messages_are_translated_and_escaped():
    first = {"destination": "<b>Nova</b>", "leaves": "08:04"}
    doubt = {"outcome": "unknown_platform", "message": "No lo sé: el próximo va...", "first": first}
    for lang, title in [("va", "No ho sé"), ("en", "Not sure")]:
        body = page(doubt, lang=lang)
        assert f"<title>{title} · E1vsE2</title>" in body
        assert "«&lt;b&gt;Nova&lt;/b&gt;»" in body
        assert "No lo sé" not in body
    tie = page({"outcome": "tie", "message": "Salen casi a la vez"}, lang="en")
    assert '<span class="number number--tie">1 or 2</span>' in tie
    assert "Salen" not in tie


def test_the_script_gets_its_texts_from_the_page():
    for lang, strings in STRINGS.items():
        data = re.search(r'data-i18n="([^"]*)"', page(platform_payload(), lang=lang)).group(1)
        assert json.loads(html.unescape(data)) == strings
        assert strings.keys() == STRINGS["es"].keys()
    _, _, script = get(make_app(), "/refresh.js")
    assert "dataset.i18n" in script


def test_the_timetable_is_parsed_once_until_the_file_changes(tmp_path, monkeypatch):
    from e1vse2 import web

    timetable = tmp_path / "timetable.json"
    timetable.write_text(BUNDLED_TIMETABLE.read_text(encoding="utf-8"), encoding="utf-8")
    monkeypatch.setenv("E1VSE2_TIMETABLE", str(timetable))
    monkeypatch.setattr(web, "_timetable_cache", {})
    first = load_timetable(NOW)
    assert load_timetable(NOW) is first

    stat = timetable.stat()
    os.utime(timetable, ns=(stat.st_atime_ns, stat.st_mtime_ns + 1_000_000_000))
    assert load_timetable(NOW) is not first


def fake_fetch(fail):
    def fetch(station_id):
        if fail[0]:
            raise PanelError("timed out")
        return [Arrival("4", "Mas del Rosari", "9 min")] if station_id == EMPALME else []

    return fetch


def test_a_panel_that_stops_answering_keeps_its_last_reading_for_a_while():
    fail, seconds = [False], [0.0]
    panel = Panel(fake_fetch(fail), monotonic=lambda: seconds[0])
    arrivals, read_at = panel.read(lambda: NOW)

    fail[0], seconds[0] = True, STALE_TTL - 1
    assert panel.read(lambda: NOW + timedelta(minutes=2)) == (arrivals, read_at)

    seconds[0] = STALE_TTL
    with pytest.raises(PanelError):
        panel.read(lambda: NOW + timedelta(minutes=2))


def test_a_panel_never_read_has_nothing_stale_to_offer():
    with pytest.raises(PanelError):
        Panel(fake_fetch([True]), monotonic=lambda: 0.0).read(lambda: NOW)


def test_the_page_refreshes_itself_without_a_full_reload():
    body = page(platform_payload())
    assert '<noscript><meta http-equiv="refresh" content="30"></noscript>' in body
    assert re.search(r'<script src="/refresh\.js\?v=[0-9a-f]{10}" defer></script>', body)
    assert re.findall(r"<script[^>]*>(.*?)</script>", body, re.DOTALL) == [""]
    _, _, script = get(make_app(), "/refresh.js")
    assert 'fetch("/api/anden"' in script
    assert "textContent" in script
    assert "innerHTML" not in script


def test_the_refresh_script_is_served_as_javascript():
    status, headers, body = get(make_app(), "/refresh.js")
    assert status == "200 OK"
    assert headers["Content-Type"] == "text/javascript; charset=utf-8"
    assert headers["X-Content-Type-Options"] == "nosniff"
    assert "Content-Security-Policy" in headers
    assert len(body.encode()) == int(headers["Content-Length"])


def test_the_script_rests_while_hidden_and_refreshes_on_return():
    _, _, script = get(make_app(), "/refresh.js")
    assert "if (document.hidden) return;" in script
    assert 'addEventListener("visibilitychange"' in script
    assert "if (!document.hidden) refresh();" in script


def test_new_answers_are_announced_politely_but_not_every_check():
    body = page(platform_payload())
    assert '<main aria-live="polite"' in body
    assert '<p class="small checked" aria-live="off">' in body


def test_the_content_security_policy_forbids_inline_scripts():
    _, headers, _ = get(make_app(), "/")
    policy = dict(d.strip().split(" ", 1) for d in headers["Content-Security-Policy"].split(";"))
    assert policy["default-src"] == "'self'"
    assert "'unsafe-inline'" not in policy.get("script-src", policy["default-src"])
    assert policy["base-uri"] == policy["frame-ancestors"] == "'none'"


def test_public_base_url_overrides_forwarded_headers(monkeypatch):
    monkeypatch.setenv("PUBLIC_BASE_URL", "  https://e1vse2.com/  ")
    environ = {"HTTP_HOST": "evil.example", "HTTP_X_FORWARDED_PROTO": "http"}
    assert base_url(environ) == "https://e1vse2.com"


def test_an_empty_public_base_url_is_ignored(monkeypatch):
    monkeypatch.setenv("PUBLIC_BASE_URL", "   ")
    assert base_url({"HTTP_HOST": "e1vse2.com", "HTTP_X_FORWARDED_PROTO": "https"}) == (
        "https://e1vse2.com"
    )


def test_an_invalid_forwarded_proto_falls_back_to_https(monkeypatch):
    monkeypatch.delenv("PUBLIC_BASE_URL", raising=False)
    environ = {"HTTP_HOST": "e1vse2.com", "HTTP_X_FORWARDED_PROTO": "javascript"}
    assert base_url(environ) == "https://e1vse2.com"


def test_valid_forwarded_protos_are_used(monkeypatch):
    monkeypatch.delenv("PUBLIC_BASE_URL", raising=False)
    http = {"HTTP_HOST": "e1vse2.com", "HTTP_X_FORWARDED_PROTO": " HTTP , https"}
    https = {"HTTP_HOST": "e1vse2.com", "HTTP_X_FORWARDED_PROTO": "https"}
    assert base_url(http) == "http://e1vse2.com"
    assert base_url(https) == "https://e1vse2.com"


def test_the_first_forwarded_host_is_used(monkeypatch):
    monkeypatch.delenv("PUBLIC_BASE_URL", raising=False)
    environ = {
        "HTTP_X_FORWARDED_PROTO": "https",
        "HTTP_X_FORWARDED_HOST": " e1vse2.com , proxy.internal",
        "HTTP_HOST": "x",
    }
    assert base_url(environ) == "https://e1vse2.com"


def test_security_headers_are_on_every_kind_of_response(monkeypatch):
    monkeypatch.delenv("PUBLIC_BASE_URL", raising=False)

    def broken(station_id):
        raise PanelError("timed out")

    responses = [
        get(make_app(), "/"),
        get(make_app(), "/api/anden"),
        get(make_app(), "/favicon.ico"),
        get(make_app(), "/health"),
        get(make_app(), "/qr"),
        get(make_app(), "/admin"),
        get(make_app(fetch=broken), "/api/anden"),
    ]
    statuses = [status for status, _, _ in responses]
    assert statuses == [
        "200 OK",
        "200 OK",
        "200 OK",
        "200 OK",
        "302 Found",
        "404 Not Found",
        "503 Service Unavailable",
    ]
    for status, headers, _ in responses:
        assert headers["X-Content-Type-Options"] == "nosniff", status
        assert headers["Referrer-Policy"] == "no-referrer", status
        assert "default-src 'self'" in headers["Content-Security-Policy"], status
