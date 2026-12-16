"""Comprueba con lo grabado por measure.py lo que la regla da por hecho.

1. Que todos los tranvías a Vicent Andrés Estellés salen de Empalme 1.
2. Qué tranvías a Lloma Llarga salen en el panel de Empalme: la lanzadera o uno de paso.
3. Que la lanzadera de Lloma Llarga cumple su horario.

Lee todos los días grabados, así que cuantos más haya, más fiable es la respuesta.

    python tools/check.py
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime
from pathlib import Path

from e1vse2 import gtfs
from e1vse2.evidence import (
    VICENT_ANDRES_ESTELLES,
    events,
    left_from,
    lloma_llarga_on_empalme,
    read,
    shuttle_runs,
)


def percentile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    return ordered[max(0, round(q * len(ordered)) - 1)]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--carpeta", type=Path, default=Path("data/mediciones"))
    args = parser.parse_args()

    files = sorted(args.carpeta.glob("*.csv"))
    if not files:
        print(f"No hay grabaciones en {args.carpeta}/. Lanza antes: python tools/measure.py")
        return 1
    sightings = read(files)
    found = events(sightings)
    timetable = gtfs.load(datetime.now())
    print(f"{len(files)} día(s) grabados, {len(sightings)} avistamientos.\n")

    print("1. Vicent Andrés Estellés: ¿de qué andén sale?")
    estelles = left_from(found, sightings, VICENT_ANDRES_ESTELLES)
    counts = Counter(f.verdict for f in estelles)
    print(f"   {counts['empalme_1']} tranvías salieron en el panel de Empalme  -> Empalme 1")
    print(f"   {counts['empalme_2']} nunca salieron en él               -> Empalme 2")
    print(f"   {counts['unknown']} sin datos suficientes (grabador apagado)")
    for finding in estelles:
        if finding.verdict == "empalme_2":
            print(f"     · Empalme 2: llegó a La Granja a las {finding.at:%d/%m %H:%M}")

    print("\n2. Tranvías a Lloma Llarga en el panel de Empalme:")
    on_panel = lloma_llarga_on_empalme(found, timetable)
    shuttles = [when for when, is_shuttle in on_panel if is_shuttle]
    others = [when for when, is_shuttle in on_panel if not is_shuttle]
    print(f"   {len(shuttles)} eran la lanzadera, de vuelta de Lloma Llarga (Empalme 2)")
    print(f"   {len(others)} no cuadran con ninguna lanzadera (¿de paso, desde Empalme 1?):")
    for when in others:
        print(f"     · {when:%d/%m %H:%M}")
    if not others:
        print("     Ninguno todavía. Los de paso salen a las 05:50 y 07:09 en días laborables.")

    print("\n3. Lanzadera: de su salida programada a su llegada a La Granja, en minutos")
    runs = shuttle_runs(found, timetable)
    if not runs:
        print("   Sin datos todavía.")
        return 0
    minutes = [r.minutes for r in runs]
    usual = percentile(minutes, 0.5)
    p90 = percentile(minutes, 0.9)
    print(f"   {len(runs)} viajes. Lo normal: {usual:.1f}. Percentil 90: {p90:.1f}.")
    late = [r for r in runs if r.minutes - usual >= 3]
    print(f"   {len(late)} con 3 minutos o más de retraso sobre lo normal:")
    for run in late:
        print(f"     · la de las {run.scheduled:%d/%m %H:%M}: +{run.minutes - usual:.0f} min")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
