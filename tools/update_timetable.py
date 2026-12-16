"""Descarga el GTFS de Metrovalencia y guarda el horario de la lanzadera en el paquete.

La web lee ese archivo en vez de descargar el GTFS en cada arranque. GitHub Actions lo lanza
cada semana (.github/workflows/timetable.yml) y sube el cambio si lo hay.

    python tools/update_timetable.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from e1vse2.clock import spain_now
from e1vse2.gtfs import TimetableError, download, extract

TARGET = Path(__file__).resolve().parent.parent / "src" / "e1vse2" / "data" / "lloma-llarga.json"


def main() -> int:
    try:
        data = extract(download())
    except TimetableError as error:
        print(f"No he podido actualizar el horario: {error}", file=sys.stderr)
        return 1
    departures = sum(len(times) for times in data["departures"].values())
    if not departures:
        print("El GTFS no trae ninguna salida hacia Lloma Llarga: no lo guardo.", file=sys.stderr)
        return 1
    if TARGET.exists():
        saved = json.loads(TARGET.read_text(encoding="utf-8"))
        saved.pop("fetched", None)
        if saved == data:
            print("Sin cambios: el horario guardado ya es el del GTFS.")
            return 0
    data["fetched"] = spain_now().isoformat(timespec="seconds")
    TARGET.parent.mkdir(exist_ok=True)
    TARGET.write_text(
        json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n"
    )
    print(f"{departures} salidas en {len(data['departures'])} calendarios -> {TARGET.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
