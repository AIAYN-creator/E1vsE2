"""The web: the same answer as the CLI, as a page and as JSON.

A plain WSGI app with nothing but the standard library, so the same code runs on a laptop
(`python -m e1vse2.web`), on Vercel (api/index.py) and on any server with a WSGI host.

    /            the page: the platform, big, and nothing else that matters
    /api/anden   the JSON the CLI prints with --json

Metrovalencia is asked at most once every PANEL_TTL seconds per running instance, and responses
carry s-maxage so a CDN in front can serve everyone else from its cache.
"""

from __future__ import annotations

import hashlib
import html
import json
import os
import tempfile
import time
from collections.abc import Callable
from datetime import datetime
from pathlib import Path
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
BUNDLED_TIMETABLE = Path(__file__).resolve().parent / "data" / "lloma-llarga.json"
STATIC = Path(__file__).resolve().parent / "static"
STATIC_TYPES = {
    "favicon.ico": "image/x-icon",
    "favicon.svg": "image/svg+xml",
    "apple-touch-icon.png": "image/png",
    "icon-512.png": "image/png",
    "share.png": "image/png",
}
STATIC_CACHE = "public, max-age=86400"
SECURITY_HEADERS = [
    ("X-Content-Type-Options", "nosniff"),
    ("Referrer-Policy", "no-referrer"),
]


def versioned(name: str) -> str:
    """The file's URL with a fingerprint of its contents, so a new drawing is a new URL.

    Browsers keep favicons long after they change; a different URL is the only reliable way
    to make them fetch the new one.
    """
    digest = hashlib.sha256((STATIC / name).read_bytes()).hexdigest()[:10]
    return f"/{name}?v={digest}"


SHARE_TITLE = "Empalme 1 o 2"
SHARE_TEXT = "De qué andén de Empalme sale el próximo tranvía a Campus, al momento."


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
        if path == "/api/anden":
            status, payload = self.answer()
            body = json.dumps(payload).encode()
            content_type = "application/json"
        elif path == "/":
            status, payload = self.answer()
            body = page(payload, base_url(environ)).encode()
            content_type = "text/html; charset=utf-8"
        else:
            status, body, content_type = 404, b"No existe.", "text/plain; charset=utf-8"

        reason = {200: "OK", 404: "Not Found", 503: "Service Unavailable"}[status]
        headers = [("Content-Type", content_type), ("Content-Length", str(len(body)))]
        if status == 200:
            headers.append(("Cache-Control", CACHE_CONTROL))
        else:
            headers.append(("Cache-Control", "no-store"))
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


# Without JavaScript the <noscript> refresh reloads the page; with it, only the answer is
# fetched, and a failed fetch keeps the last good screen instead of flashing an error page.
REFRESH_SCRIPT = """
(() => {
  const $ = (selector) => document.querySelector(selector);
  const leaves = (tram) => (tram ? tram.leaves : "");
  async function refresh() {
    let data;
    try {
      const res = await fetch("/api/anden", { cache: "no-store" });
      if (!res.ok) return;
      data = await res.json();
    } catch {
      return;
    }
    let number, headline, detail, other = "";
    if (data.outcome === "platform") {
      number = String(data.platform);
      headline = "Empalme " + number;
      detail = data.first ? data.first.destination + ", sale a las " + leaves(data.first) : "";
      const otherPlatform = data.platform === 1 ? 2 : 1;
      const tram = data["empalme_" + otherPlatform];
      if (tram) other = "El otro: Empalme " + otherPlatform + ", sale a las " + leaves(tram);
    } else if (data.outcome === "tie") {
      number = "1 o 2";
      headline = "Empalme 1 o 2";
      detail = data.message || "";
    } else {
      number = "?";
      headline = "No lo s\\u00e9";
      detail = data.message || "";
    }
    document.title = headline + " · E1vsE2";
    $("h1.platform").setAttribute("aria-label", headline);
    const big = $(".number");
    big.textContent = number;
    big.classList.toggle("number--tie", number.includes(" "));
    $(".detail").textContent = detail;
    let line = $(".other");
    if (other && !line) {
      line = document.createElement("p");
      line.className = "small other";
      $(".detail").after(line);
    }
    if (other) line.textContent = other;
    else if (line) line.remove();
    $(".checked").textContent =
      "Comprobado a las " + (data.checked_at || "") + ". Se actualiza solo.";
  }
  setInterval(refresh, 30000);
})();
"""


def page(payload: dict, base: str = "") -> str:
    """The page: the platform as big as the screen allows, and one line of detail."""
    other = ""
    if payload.get("outcome") == Outcome.PLATFORM.value:
        number = str(payload["platform"])
        headline = f"Empalme {number}"
        detail = describe_first(payload)
        other = describe_other(payload)
    elif payload.get("outcome") == Outcome.TIE.value:
        number = "1 o 2"
        headline = "Empalme 1 o 2"
        detail = payload.get("message", "")
    else:
        number = "?"
        headline = "No lo sé"
        detail = payload.get("message", "")
    checked = payload.get("checked_at", "")
    other_line = f'  <p class="small other">{html.escape(other)}</p>\n' if other else ""
    number_class = "number number--tie" if " " in number else "number"
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<noscript><meta http-equiv="refresh" content="30"></noscript>
<meta name="color-scheme" content="dark light">
<meta name="theme-color" content="#000" media="(prefers-color-scheme: dark)">
<meta name="theme-color" content="#fff" media="(prefers-color-scheme: light)">
<title>{html.escape(headline)} · E1vsE2</title>
<meta name="description" content="{SHARE_TEXT}">
<link rel="icon" href="{versioned("favicon.ico")}" sizes="48x48">
<link rel="icon" href="{versioned("favicon.svg")}" type="image/svg+xml">
<link rel="apple-touch-icon" href="{versioned("apple-touch-icon.png")}">
<meta property="og:type" content="website">
<meta property="og:title" content="{SHARE_TITLE}">
<meta property="og:description" content="{SHARE_TEXT}">
<meta property="og:url" content="{html.escape(base)}/">
<meta property="og:image" content="{html.escape(base)}{versioned("share.png")}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="EMPALME 1 o 2">
<meta property="og:locale" content="es_ES">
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
</style>
</head>
<body>
<main>
  <h1 class="platform" aria-label="{html.escape(headline)}">
    <span class="word">Empalme</span><span class="{number_class}">{html.escape(number)}</span>
  </h1>
  <p class="detail">{html.escape(detail)}</p>
{other_line}  <p class="small checked">\
Comprobado a las {html.escape(checked)}. Se actualiza solo.</p>
</main>
<script>{REFRESH_SCRIPT}</script>
</body>
</html>
"""


def describe_first(payload: dict) -> str:
    first = payload.get("first") or {}
    if not first:
        return ""
    return f"{first['destination']}, sale a las {first['leaves']}"


def describe_other(payload: dict) -> str:
    """The tram from the platform that was not chosen, for whoever would rather wait for it."""
    if payload.get("outcome") != Outcome.PLATFORM.value:
        return ""
    other_platform = 2 if payload.get("platform") == 1 else 1
    other = payload.get(f"empalme_{other_platform}") or {}
    if not other:
        return ""
    return f"El otro: Empalme {other_platform}, sale a las {other['leaves']}"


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
