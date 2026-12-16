"""The web: the same answer as the CLI, as a page and as JSON.

A plain WSGI app with nothing but the standard library, so the same code runs on a laptop
(`python -m e1vse2.web`), on Vercel (api/index.py) and on any server with a WSGI host.

    /            the page: the platform, big, and nothing else that matters
    /api/anden   the JSON the CLI prints with --json

Metrovalencia is asked at most once every PANEL_TTL seconds per running instance, and responses
carry s-maxage so a CDN in front can serve everyone else from its cache.
"""

from __future__ import annotations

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
from e1vse2.metro import Arrival, PanelError
from e1vse2.rule import Outcome, decide

PANEL_TTL = 20.0
CACHE_CONTROL = "public, max-age=0, s-maxage=20, stale-while-revalidate=10"
BUNDLED_TIMETABLE = Path(__file__).resolve().parent / "data" / "lloma-llarga.json"


class Panel:
    """The Empalme panel, fetched at most once every PANEL_TTL seconds."""

    def __init__(self, fetch: Callable[[int], list[Arrival]] = metro.fetch, ttl: float = PANEL_TTL):
        self.fetch, self.ttl = fetch, ttl
        self.value: list[Arrival] | None = None
        self.fetched_at = float("-inf")

    def get(self, monotonic: Callable[[], float] = time.monotonic) -> list[Arrival]:
        if self.value is None or monotonic() - self.fetched_at >= self.ttl:
            self.value = self.fetch(metro.EMPALME)
            self.fetched_at = monotonic()
        return self.value


def load_timetable(now: datetime) -> Timetable:
    """The timetable shipped inside the package, or a downloaded one if it is missing."""
    path = Path(os.environ.get("E1VSE2_TIMETABLE", BUNDLED_TIMETABLE))
    if path.exists():
        return Timetable(json.loads(path.read_text(encoding="utf-8")))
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
        now = self.clock()
        try:
            empalme = self.panel.get()
        except PanelError as error:
            return 503, {
                "outcome": "error",
                "message": f"No puedo leer el panel de Empalme: {error}",
            }
        try:
            shuttle = self.timetable(now).upcoming(now)
        except TimetableError as error:
            text = f"No tengo el horario de la lanzadera de Lloma Llarga: {error}"
            return 503, {"outcome": "error", "message": text}
        verdict = decide(empalme, shuttle, now)
        return 200, as_json(verdict, now) | {"checked_at": now.strftime("%H:%M:%S")}

    def __call__(self, environ, start_response):
        path = environ.get("PATH_INFO", "/").rstrip("/") or "/"
        if path == "/api/anden":
            status, payload = self.answer()
            body = json.dumps(payload).encode()
            content_type = "application/json"
        elif path == "/":
            status, payload = self.answer()
            body = page(payload).encode()
            content_type = "text/html; charset=utf-8"
        else:
            status, body, content_type = 404, b"No existe.", "text/plain; charset=utf-8"

        reason = {200: "OK", 404: "Not Found", 503: "Service Unavailable"}[status]
        headers = [("Content-Type", content_type), ("Content-Length", str(len(body)))]
        if status == 200:
            headers.append(("Cache-Control", CACHE_CONTROL))
        else:
            headers.append(("Cache-Control", "no-store"))
        start_response(f"{status} {reason}", headers)
        return [body]


def page(payload: dict) -> str:
    """Provisional page: plain on purpose until the design is settled."""
    if payload.get("outcome") == Outcome.PLATFORM.value:
        number = str(payload["platform"])
        headline = f"Empalme {number}"
        detail = describe_first(payload)
    else:
        number = "?"
        headline = "No lo sé"
        detail = payload.get("message", "")
    checked = payload.get("checked_at", "")
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="30">
<meta name="theme-color" content="#000">
<title>{html.escape(headline)} · E1vsE2</title>
<style>
  body {{ margin: 0; min-height: 100svh; display: grid; place-items: center;
         background: #000; color: #fff; font-family: system-ui, sans-serif; text-align: center; }}
  .platform {{ margin: 0 0 1rem; font-weight: 800; line-height: .9; text-transform: uppercase; }}
  .word {{ display: block; font-size: min(17vw, 6rem); letter-spacing: .02em; }}
  .number {{ display: block; font-size: min(62vw, 20rem); }}
  p {{ margin: .5rem 1.5rem; }}
  .small {{ opacity: .6; font-size: .9rem; }}
</style>
</head>
<body>
<main>
  <h1 class="platform" aria-label="{html.escape(headline)}">
    <span class="word">Empalme</span><span class="number">{html.escape(number)}</span>
  </h1>
  <p>{html.escape(detail)}</p>
  <p class="small">Comprobado a las {html.escape(checked)}. Se actualiza solo.</p>
</main>
</body>
</html>
"""


def describe_first(payload: dict) -> str:
    first = payload.get("first") or {}
    if not first:
        return ""
    return f"{first['destination']}, sale a las {first['leaves']}"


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
