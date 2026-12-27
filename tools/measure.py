"""Graba cada 30 segundos los paneles de Empalme y de las paradas que ayudan a entenderlo.

Sirve para comprobar con datos reales lo que la regla da por hecho: que la lanzadera de Lloma
Llarga sale de Empalme a la hora del horario (se ve pasar por La Granja), y qué destinos aparecen
en el panel de Empalme.

- Palau de Congressos, la parada anterior: cuándo llega de verdad cada tranvía a Empalme 1.
- Empalme: lo que ve quien espera allí.
- La Granja, la siguiente: por ahí pasan todos los que suben, también la lanzadera.
- Campus, el destino: qué andén deja antes allí.

Déjalo corriendo días o semanas: cada día va a su propio CSV en data/mediciones/, y si lo paras
y lo vuelves a lanzar, sigue añadiendo donde lo dejó. Ctrl+C para pararlo.

    python tools/measure.py
"""

from __future__ import annotations

import argparse
import csv
import sys
import time
from collections.abc import Iterable
from datetime import datetime
from pathlib import Path

from e1vse2 import metro
from e1vse2.metro import Arrival, PanelError

STATIONS = {
    metro.PALAU_DE_CONGRESSOS: "Palau de Congressos",
    metro.EMPALME: "Empalme",
    metro.LA_GRANJA: "La Granja",
    metro.CAMPUS: "Campus",
}
FIELDS = ["at", "station", "line", "destination", "wait", "minutes"]


def append_snapshot(path: Path, at: datetime, station: int, arrivals: Iterable[Arrival]) -> int:
    """Add one panel snapshot to a CSV file, creating it with a header if needed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    new = not path.exists()
    rows = 0
    with path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        if new:
            writer.writerow(FIELDS)
        for arrival in arrivals:
            minutes = "" if arrival.minutes is None else arrival.minutes
            stamp = at.isoformat(timespec="seconds")
            writer.writerow(
                [stamp, station, arrival.line, arrival.destination, arrival.wait, minutes]
            )
            rows += 1
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--cada", type=int, default=30, metavar="SEG", help="segundos entre consultas (mínimo 20)"
    )
    parser.add_argument(
        "--desde", type=int, default=5, metavar="H", help="hora a la que empieza a grabar"
    )
    parser.add_argument(
        "--hasta", type=int, default=23, metavar="H", help="hora a la que deja de grabar"
    )
    parser.add_argument("--carpeta", type=Path, default=Path("data/mediciones"))
    args = parser.parse_args()
    every = max(20, args.cada)  # como mucho, una petición por parada cada 20 s a Metrovalencia

    window = f"de {args.desde} a {args.hasta} h"
    print(f"Grabando {', '.join(STATIONS.values())} cada {every} s, {window}, en {args.carpeta}/")
    try:
        while True:
            started = time.monotonic()
            now = datetime.now().astimezone()
            if args.desde <= now.hour < args.hasta:
                counts = []
                for station, name in STATIONS.items():
                    at = datetime.now().astimezone()
                    try:
                        arrivals = metro.fetch(station)
                    except PanelError as error:
                        print(f"{at:%H:%M:%S}  {name}: {error}", file=sys.stderr)
                        continue
                    path = args.carpeta / f"{at:%Y-%m-%d}.csv"
                    counts.append(f"{name} {append_snapshot(path, at, station, arrivals)}")
                print(f"{now:%H:%M:%S}  " + " | ".join(counts), flush=True)
            time.sleep(max(0.0, every - (time.monotonic() - started)))
    except KeyboardInterrupt:
        print("\nParado.")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
