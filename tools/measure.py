"""Graba los paneles de Empalme y La Granja cada 30 segundos, para medir el trayecto real.

Déjalo corriendo días o semanas: cada día va a su propio CSV en data/mediciones/, y si lo paras
y lo vuelves a lanzar, sigue añadiendo donde lo dejó. Ctrl+C para pararlo.

    python tools/measure.py
"""

from __future__ import annotations

import argparse
import sys
import time
from datetime import datetime
from pathlib import Path

from e1vse2 import metro
from e1vse2.metro import PanelError
from e1vse2.travel import append_snapshot

STATIONS = {metro.EMPALME: "Empalme", metro.LA_GRANJA: "La Granja"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--cada", type=int, default=30, metavar="SEG", help="segundos entre consultas (mínimo 20)"
    )
    parser.add_argument(
        "--desde", type=int, default=6, metavar="H", help="hora a la que empieza a grabar"
    )
    parser.add_argument(
        "--hasta", type=int, default=23, metavar="H", help="hora a la que deja de grabar"
    )
    parser.add_argument("--carpeta", type=Path, default=Path("data/mediciones"))
    args = parser.parse_args()
    every = max(20, args.cada)  # no más de dos peticiones cada 20 s a Metrovalencia

    window = f"de {args.desde} a {args.hasta} h"
    print(f"Grabando Empalme y La Granja cada {every} s, {window}, en {args.carpeta}/")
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
