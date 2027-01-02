"""The web: the same answer as the CLI, as a page and as JSON.

A plain WSGI app with nothing but the standard library, so the same code runs on a laptop
(`python -m e1vse2.web`), on Vercel (api/index.py) and on any server with a WSGI host.

    /            the page: the platform, big, and nothing else that matters
    /api/anden   the JSON the CLI prints with --json
    /health      whether this process is up, without asking Metrovalencia
    /qr          where printed QR codes point: a redirect that can change without reprinting

Metrovalencia is asked at most once every PANEL_TTL seconds per running instance, and responses
carry s-maxage so a CDN in front can serve everyone else from its cache.
"""

from __future__ import annotations

import hashlib
import html
import json
import math
import os
import tempfile
import time
from collections.abc import Callable
from datetime import datetime
from http.cookies import CookieError, SimpleCookie
from pathlib import Path
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server

from e1vse2 import gtfs, metro
from e1vse2.cli import as_json
from e1vse2.clock import spain_now
from e1vse2.gtfs import Timetable, TimetableError
from e1vse2.live import leaving_empalme
from e1vse2.metro import Arrival, PanelError
from e1vse2.rule import Outcome, decide

PANEL_TTL = 20.0
STALE_TTL = 120.0
CACHE_CONTROL = "public, max-age=0, s-maxage=20, stale-while-revalidate=10"
LANGUAGE_COOKIE = "lang"
LANGUAGE_COOKIE_AGE = 365 * 24 * 60 * 60
BUNDLED_TIMETABLE = Path(__file__).resolve().parent / "data" / "lloma-llarga.json"
STATIC = Path(__file__).resolve().parent / "static"
STATIC_TYPES = {
    "favicon.ico": "image/x-icon",
    "favicon.svg": "image/svg+xml",
    "apple-touch-icon.png": "image/png",
    "icon-512.png": "image/png",
    "share.png": "image/png",
    "refresh.js": "text/javascript; charset=utf-8",
    "manifest.webmanifest": "application/manifest+json; charset=utf-8",
}
STATIC_CACHE = "public, max-age=86400"
SECURITY_HEADERS = [
    ("X-Content-Type-Options", "nosniff"),
    ("Referrer-Policy", "no-referrer"),
    (
        "Content-Security-Policy",
        "default-src 'self'; style-src 'unsafe-inline'; base-uri 'none'; frame-ancestors 'none'",
    ),
]


def versioned(name: str) -> str:
    """The file's URL with a fingerprint of its contents, so a new drawing is a new URL.

    Browsers keep favicons long after they change; a different URL is the only reliable way
    to make them fetch the new one.
    """
    digest = hashlib.sha256((STATIC / name).read_bytes()).hexdigest()[:10]
    return f"/{name}?v={digest}"


# What the page says, also handed to refresh.js. "messages" replaces the API's own messages,
# which are in Spanish; an outcome missing from it shows the API's message as it is.
STRINGS = {
    "es": {
        "lang": "es",
        "locale": "es_ES",
        "share_text": "De qué andén de Empalme sale el próximo tranvía a Campus, al momento.",
        "tie": "1 o 2",
        "unknown": "No lo sé",
        "other": "El otro: Empalme {platform}, {when}",
        "leaves_at": "sale a las {leaves}",
        "leaves_in": "en {minutes} min · {leaves}",
        "leaves_now": "ahora · {leaves}",
        "checked": "Comprobado a las {time}. Se actualiza solo.",
        "language": "Idioma",
        "messages": {},
    },
    "va": {
        "lang": "ca-valencia",
        "locale": "ca_ES",
        "share_text": "De quina andana d'Empalme ix el pròxim tramvia a Campus, al moment.",
        "tie": "1 o 2",
        "unknown": "No ho sé",
        "other": "L'altre: Empalme {platform}, {when}",
        "leaves_at": "ix a les {leaves}",
        "leaves_in": "en {minutes} min · {leaves}",
        "leaves_now": "ara · {leaves}",
        "checked": "Comprovat a les {time}. S'actualitza sol.",
        "language": "Idioma",
        "messages": {
            "tie": "Ixen quasi alhora d'Empalme 1 i Empalme 2: qualsevol dels dos et val.",
            "unknown_platform": "El pròxim va a «{destination}» i encara no sé de quina andana ix.",
            "no_trams": "No veig cap tramvia cap a Campus en la pròxima hora.",
            "error": "Ara mateix no puc llegir les dades de Metrovalencia.",
        },
    },
    "en": {
        "lang": "en",
        "locale": "en_GB",
        "share_text": "Which Empalme platform the next tram to Campus leaves from, right now.",
        "tie": "1 or 2",
        "unknown": "Not sure",
        "other": "Other: Empalme {platform}, {when}",
        "leaves_at": "leaves at {leaves}",
        "leaves_in": "in {minutes} min · {leaves}",
        "leaves_now": "now · {leaves}",
        "checked": "Checked at {time}. Updates by itself.",
        "language": "Language",
        "messages": {
            "tie": "They leave Empalme 1 and Empalme 2 almost together: either one will do.",
            "unknown_platform": "The next goes to «{destination}»; its platform isn't known yet.",
            "no_trams": "No trams to Campus in sight for the next hour.",
            "error": "Metrovalencia's data can't be read right now.",
        },
    },
}
LANGUAGES = {"es": "es", "va": "va", "ca": "va", "en": "en"}


def pick_language(header: str) -> str:
    """The page's language for an Accept-Language header: the best one it speaks, or Spanish."""
    best, best_weight = "es", 0.0
    for item in header.split(","):
        tag, _, weight = item.partition(";")
        language = LANGUAGES.get(tag.strip().lower().split("-")[0])
        try:
            q = float(weight.strip().removeprefix("q=")) if weight.strip() else 1.0
        except ValueError:
            continue
        if language and q > best_weight:
            best, best_weight = language, q
    return best


def chosen_language(environ: dict) -> tuple[str, bool]:
    """The page's language for a request, and whether the visitor just picked it with ?lang=.

    What they picked wins (?lang=, then the cookie that remembers it), then what the browser
    asks for. Unknown values and unreadable cookies are ignored, never an error.
    """
    for value in parse_qs(environ.get("QUERY_STRING", "")).get(LANGUAGE_COOKIE, []):
        if value.lower() in STRINGS:
            return value.lower(), True
    try:
        remembered = SimpleCookie(environ.get("HTTP_COOKIE", ""))
    except CookieError:
        remembered = SimpleCookie()
    if LANGUAGE_COOKIE in remembered and remembered[LANGUAGE_COOKIE].value.lower() in STRINGS:
        return remembered[LANGUAGE_COOKIE].value.lower(), False
    return pick_language(environ.get("HTTP_ACCEPT_LANGUAGE", "")), False


class Panel:
    """What is about to leave Empalme, fetched at most once every PANEL_TTL seconds.

    It also remembers the wall-clock time the panel was actually read, so a cached answer
    says when it was really checked instead of pretending it was just now.

    If Metrovalencia stops answering, the last good reading is kept for up to STALE_TTL
    seconds after it was fetched, still saying when it was really read.
    """

    def __init__(
        self,
        fetch: Callable[[int], list[Arrival]] = metro.fetch,
        ttl: float = PANEL_TTL,
        monotonic: Callable[[], float] = time.monotonic,
        stale_ttl: float = STALE_TTL,
    ):
        self.fetch, self.ttl, self.monotonic = fetch, ttl, monotonic
        self.stale_ttl = stale_ttl
        self.value: list[Arrival] | None = None
        self.fetched_at = float("-inf")
        self.read_at: datetime | None = None

    def get(self, monotonic: Callable[[], float] | None = None) -> list[Arrival]:
        monotonic = monotonic or self.monotonic
        if self.value is None or monotonic() - self.fetched_at >= self.ttl:
            try:
                value = leaving_empalme(self.fetch)
            except PanelError:
                if self.read_at is None or monotonic() - self.fetched_at >= self.stale_ttl:
                    raise
                return self.value
            self.value = value
            self.fetched_at = monotonic()
            self.read_at = None
        return self.value

    def read(self, clock: Callable[[], datetime]) -> tuple[list[Arrival], datetime]:
        """The arrivals and the wall-clock time the panel was fetched (not the time of asking)."""
        arrivals = self.get()
        if self.read_at is None:
            self.read_at = clock()
        return arrivals, self.read_at


_timetable_cache: dict[Path, tuple[int, Timetable]] = {}


def load_timetable(now: datetime) -> Timetable:
    """The timetable shipped inside the package, or a downloaded one if it is missing.

    The file is parsed once and kept in memory until it changes on disk.
    """
    path = Path(os.environ.get("E1VSE2_TIMETABLE", BUNDLED_TIMETABLE)).resolve()
    if path.exists():
        mtime = path.stat().st_mtime_ns
        cached = _timetable_cache.get(path)
        if cached is None or cached[0] != mtime:
            timetable = Timetable(json.loads(path.read_text(encoding="utf-8")))
            cached = _timetable_cache[path] = (mtime, timetable)
        return cached[1]
    return gtfs.load(now, folder=Path(tempfile.gettempdir()) / "e1vse2")


class App:
    def __init__(
        self,
        panel: Panel | None = None,
        timetable: Callable[[datetime], Timetable] = load_timetable,
        clock: Callable[[], datetime] = spain_now,
    ):
        self.panel = panel or Panel()
        self.timetable = timetable
        self.clock = clock

    def answer(self) -> tuple[int, dict]:
        try:
            empalme, now = self.panel.read(self.clock)
        except PanelError as error:
            return 503, {
                "outcome": "error",
                "message": f"No puedo leer el panel de Empalme: {error}",
            }
        # Everything is judged at the moment the panel was read, so a cached panel does not
        # make its trams look later than they are, nor claim it was checked just now.
        try:
            shuttle = self.timetable(now).upcoming(now)
        except TimetableError as error:
            text = f"No tengo el horario de la lanzadera de Lloma Llarga: {error}"
            return 503, {"outcome": "error", "message": text}
        verdict = decide(empalme, shuttle, now)
        return 200, as_json(verdict, now) | {"checked_at": now.strftime("%H:%M:%S")}

    def __call__(self, environ, start_response):
        path = environ.get("PATH_INFO", "/").rstrip("/") or "/"
        name = path.lstrip("/")
        if name in STATIC_TYPES:
            body = (STATIC / name).read_bytes()
            headers = [
                ("Content-Type", STATIC_TYPES[name]),
                ("Content-Length", str(len(body))),
                ("Cache-Control", STATIC_CACHE),
                *SECURITY_HEADERS,
            ]
            start_response("200 OK", headers)
            return [body]
        picked = False
        if path == "/health":
            status, body, content_type = 200, b'{"status": "ok"}', "application/json"
        elif path == "/qr":
            status, body, content_type = 302, b"", "text/plain; charset=utf-8"
        elif path == "/api/anden":
            status, payload = self.answer()
            body = json.dumps(payload).encode()
            content_type = "application/json"
        elif path == "/":
            status, payload = self.answer()
            lang, picked = chosen_language(environ)
            body = page(payload, base_url(environ), lang).encode()
            content_type = "text/html; charset=utf-8"
        else:
            status, body, content_type = 404, b"No existe.", "text/plain; charset=utf-8"

        reason = {
            200: "OK",
            302: "Found",
            404: "Not Found",
            503: "Service Unavailable",
        }[status]
        headers = [("Content-Type", content_type), ("Content-Length", str(len(body)))]
        if picked:
            # A response that sets a cookie must never sit in a shared cache for someone else.
            headers.append(("Cache-Control", "private, no-store"))
            cookie = (
                f"{LANGUAGE_COOKIE}={lang}; Path=/; Max-Age={LANGUAGE_COOKIE_AGE}; SameSite=Lax"
            )
            headers.append(("Set-Cookie", cookie))
        elif status == 200 and path != "/health":
            headers.append(("Cache-Control", CACHE_CONTROL))
        else:
            headers.append(("Cache-Control", "no-store"))
        if path == "/":
            headers.append(("Vary", "Accept-Language, Cookie"))
        if path == "/qr":
            headers.append(("Location", "/"))
        headers.extend(SECURITY_HEADERS)
        start_response(f"{status} {reason}", headers)
        return [body]


def base_url(environ: dict) -> str:
    """Where the page is served from, so links shared elsewhere can point back to it.

    PUBLIC_BASE_URL, when set, wins over anything the request claims. Otherwise the scheme
    must be http or https (anything else, such as a forged "javascript", becomes https) and
    the host is taken from the first forwarded value.
    """
    configured = os.environ.get("PUBLIC_BASE_URL", "").strip()
    if configured:
        return configured.rstrip("/")
    proto = environ.get("HTTP_X_FORWARDED_PROTO") or environ.get("wsgi.url_scheme", "http")
    scheme = proto.split(",")[0].strip().lower()
    if scheme not in ("http", "https"):
        scheme = "https"
    host = environ.get("HTTP_X_FORWARDED_HOST") or environ.get("HTTP_HOST", "")
    host = host.split(",")[0].strip() or "localhost"
    return f"{scheme}://{host}"


def page(payload: dict, base: str = "", lang: str = "es") -> str:
    """The page: the platform as big as the screen allows, and one line of detail."""
    strings = STRINGS[lang]
    other = ""
    if payload.get("outcome") == Outcome.PLATFORM.value:
        number = str(payload["platform"])
        headline = f"Empalme {number}"
        detail = describe_first(payload, lang)
        other = describe_other(payload, lang)
    elif payload.get("outcome") == Outcome.TIE.value:
        number = strings["tie"]
        headline = f"Empalme {number}"
        detail = describe_message(payload, lang)
    else:
        number = "?"
        headline = strings["unknown"]
        detail = describe_message(payload, lang)
    checked = strings["checked"].format(time=payload.get("checked_at", ""))
    share_title = html.escape(f"Empalme {strings['tie']}")
    share_text = html.escape(strings["share_text"])
    i18n = html.escape(json.dumps(strings, ensure_ascii=False))
    other_line = f'  <p class="small other">{html.escape(other)}</p>\n' if other else ""
    number_class = "number number--tie" if " " in number else "number"
    current = ' class="active" aria-current="true"'
    links = " · ".join(
        f'<a href="/?lang={code}"{current if code == lang else ""}>{code.upper()}</a>'
        for code in STRINGS
    )
    return f"""<!doctype html>
<html lang="{strings["lang"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<noscript><meta http-equiv="refresh" content="30"></noscript>
<meta name="color-scheme" content="dark light">
<meta name="theme-color" content="#000" media="(prefers-color-scheme: dark)">
<meta name="theme-color" content="#fff" media="(prefers-color-scheme: light)">
<title>{html.escape(headline)} · E1vsE2</title>
<meta name="description" content="{share_text}">
<link rel="icon" href="{versioned("favicon.ico")}" sizes="48x48">
<link rel="icon" href="{versioned("favicon.svg")}" type="image/svg+xml">
<link rel="apple-touch-icon" href="{versioned("apple-touch-icon.png")}">
<link rel="manifest" href="{versioned("manifest.webmanifest")}">
<meta property="og:type" content="website">
<meta property="og:title" content="{share_title}">
<meta property="og:description" content="{share_text}">
<meta property="og:url" content="{html.escape(base)}/">
<meta property="og:image" content="{html.escape(base)}{versioned("share.png")}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="EMPALME 1 o 2">
<meta property="og:locale" content="{strings["locale"]}">
<meta name="twitter:card" content="summary_large_image">
<style>
  :root {{ --bg: #000; --fg: #fff; }}
  @media (prefers-color-scheme: light) {{ :root {{ --bg: #fff; --fg: #000; }} }}
  body {{ margin: 0; min-height: 100svh; display: grid; place-items: center;
         background: var(--bg); color: var(--fg);
         font-family: system-ui, sans-serif; text-align: center; }}
  .platform {{ margin: 0 0 1rem; font-weight: 800; line-height: .9; text-transform: uppercase; }}
  .word {{ display: block; font-size: min(17vw, 6rem); letter-spacing: .02em; }}
  .number {{ display: block; font-size: min(62vw, 20rem); }}
  .number--tie {{ font-size: min(24vw, 9rem); white-space: nowrap; }}
  p {{ margin: .5rem 1.5rem; }}
  .small {{ opacity: .6; font-size: .9rem; }}
  .langs {{ font-size: .75rem; }}
  .langs a {{ color: inherit; text-decoration: none; opacity: .45; padding: .5rem .25rem; }}
  .langs a:hover, .langs a:focus-visible, .langs a.active {{ opacity: .9; }}
  .langs a.active {{ font-weight: 700; }}
</style>
</head>
<body>
<main aria-live="polite" data-i18n="{i18n}">
  <h1 class="platform" aria-label="{html.escape(headline)}">
    <span class="word">Empalme</span><span class="{number_class}">{html.escape(number)}</span>
  </h1>
  <p class="detail">{html.escape(detail)}</p>
{other_line}  <p class="small checked" aria-live="off">{html.escape(checked)}</p>
  <nav class="langs" aria-label="{html.escape(strings["language"])}">{links}</nav>
</main>
<script src="{versioned("refresh.js")}" defer></script>
</body>
</html>
"""


def describe_when(tram: dict, lang: str = "es") -> str:
    """How long until it leaves, and the time. Minutes round down: better early than late.

    refresh.js words it the same way.
    """
    strings = STRINGS[lang]
    if tram.get("minutes") is None:
        return strings["leaves_at"].format(leaves=tram["leaves"])
    minutes = math.floor(tram["minutes"])
    text = strings["leaves_in"] if minutes > 0 else strings["leaves_now"]
    return text.format(minutes=minutes, leaves=tram["leaves"])


def describe_message(payload: dict, lang: str = "es") -> str:
    """Why there is no single platform to name, in the page's language."""
    text = STRINGS[lang]["messages"].get(payload.get("outcome"))
    if text is None:
        return payload.get("message", "")
    return text.format(destination=(payload.get("first") or {}).get("destination", ""))


def describe_first(payload: dict, lang: str = "es") -> str:
    first = payload.get("first") or {}
    if not first:
        return ""
    return f"{first['destination']}, {describe_when(first, lang)}"


def describe_other(payload: dict, lang: str = "es") -> str:
    """The tram from the platform that was not chosen, for whoever would rather wait for it."""
    if payload.get("outcome") != Outcome.PLATFORM.value:
        return ""
    other_platform = 2 if payload.get("platform") == 1 else 1
    other = payload.get(f"empalme_{other_platform}") or {}
    if not other:
        return ""
    when = describe_when(other, lang)
    return STRINGS[lang]["other"].format(platform=other_platform, when=when)


app = App()


def main() -> None:
    port = int(os.environ.get("PORT", "8000"))
    print(f"E1vsE2 en http://localhost:{port}  (Ctrl+C para parar)")
    with make_server("", port, app) as server:
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
