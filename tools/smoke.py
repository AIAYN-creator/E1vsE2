"""Comprueba que la web publicada responde como debe.

GitHub Actions lo lanza después de cada despliegue a producción (.github/workflows/deploy.yml),
y se puede lanzar a mano contra cualquier dirección:

    python tools/smoke.py https://e1vse2.vercel.app

Si Metrovalencia no responde, la web da un 503 honesto: eso no es un fallo del despliegue, así
que aquí cuenta como bueno. Lo que falla es que la web no arranque, no encuentre el horario o
sirva algo que no es la página.
"""

from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.request

ATTEMPTS = 5
WAIT = 15  # seconds between attempts, while a fresh deploy settles in


def get(url: str) -> tuple[int, str, bytes]:
    request = urllib.request.Request(url, headers={"User-Agent": "e1vse2-smoke"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return response.status, response.headers.get("Content-Type", ""), response.read()
    except urllib.error.HTTPError as error:
        return error.code, error.headers.get("Content-Type", ""), error.read()
    except (urllib.error.URLError, TimeoutError) as error:
        return 0, f"sin respuesta ({error})", b""


def check(base: str) -> list[str]:
    problems = []

    status, kind, body = get(f"{base}/api/anden")
    if status not in (200, 503) or not kind.startswith("application/json"):
        problems.append(f"/api/anden: {status} {kind}")
    else:
        answer = json.loads(body)
        if status == 503 and "horario" in answer.get("message", ""):
            problems.append(f"/api/anden sin horario: {answer['message']}")
        elif "outcome" not in answer:
            problems.append(f"/api/anden sin outcome: {answer}")

    status, kind, body = get(f"{base}/")
    if status not in (200, 503) or not kind.startswith("text/html"):
        problems.append(f"/: {status} {kind}")
    elif b'<span class="word">Empalme</span>' not in body and b"Lloma Llarga" not in body:
        problems.append("/: no es la página de E1vsE2")

    for name, expected in [("favicon.svg", "image/svg+xml"), ("share.png", "image/png")]:
        status, kind, _ = get(f"{base}/{name}")
        if status != 200 or kind != expected:
            problems.append(f"/{name}: {status} {kind}")
    return problems


def main(argv: list[str]) -> int:
    base = (argv[1] if len(argv) > 1 else "https://e1vse2.vercel.app").rstrip("/")
    for attempt in range(1, ATTEMPTS + 1):
        problems = check(base)
        if not problems:
            print(f"{base}: todo en orden")
            return 0
        print(f"Intento {attempt}: " + "; ".join(problems))
        if attempt < ATTEMPTS:
            time.sleep(WAIT)
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
