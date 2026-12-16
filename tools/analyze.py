"""Analiza todo lo grabado por measure.py: cuánto tarda de verdad Empalme -> La Granja.

Cuantos más días haya grabados, más fiable sale. Lee todos los CSV de la carpeta cada vez.

    python tools/analyze.py --andando 1.5
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path

from e1vse2.rule import MISSED_WITHIN
from e1vse2.travel import follow, percentile, read_sightings, suggested_margin, trips

BANDS = [(6, 10, "06-10 h"), (10, 14, "10-14 h"), (14, 18, "14-18 h"), (18, 23, "18-23 h")]


def line(label: str, values: list[float]) -> str:
    if not values:
        return f"  {label:<10} sin datos"
    p50, p90, top = percentile(values, 0.5), percentile(values, 0.9), max(values)
    return f"  {label:<10} {len(values):>5}   mediana {p50:4.1f}   p90 {p90:4.1f}   máx {top:4.1f}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--carpeta", type=Path, default=Path("data/mediciones"))
    parser.add_argument(
        "--andando",
        type=float,
        default=0.0,
        metavar="MIN",
        help="minutos que tardas en bajar del metro y llegar al andén del tranvía",
    )
    args = parser.parse_args()

    files = sorted(args.carpeta.glob("*.csv"))
    if not files:
        print(f"No hay mediciones en {args.carpeta}/. Lanza antes: python tools/measure.py")
        return 1

    found = trips(follow(read_sightings(files)))
    print(
        f"{len(files)} día(s) grabados, {len(found)} viajes medidos (solo tranvías de Empalme 1).\n"
    )
    if not found:
        return 1

    print("Trayecto real Empalme -> La Granja, en minutos (±0,5 por la frecuencia de consulta):")
    print(line("todo", [t.travel_minutes for t in found]))
    by_band = defaultdict(list)
    for trip in found:
        for start, end, label in BANDS:
            if start <= trip.left_empalme.hour < end:
                by_band[label].append(trip.travel_minutes)
    for _, _, label in BANDS:
        print(line(label, by_band[label]))

    leads = [lead for trip in found for lead in trip.leads]
    print("\nCuánto se adelanta el panel de La Granja a la salida real de Empalme, en minutos:")
    print(line("todo", leads))
    if leads:
        margin = suggested_margin(leads, args.andando)
        print(
            f"\nMargen sugerido con {args.andando:g} min andando: {margin} "
            f"(ahora la regla usa {MISSED_WITHIN}). Pruébalo con: e1vse2 --margen {margin}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
