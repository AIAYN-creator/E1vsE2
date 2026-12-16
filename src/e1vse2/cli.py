"""Punto de entrada de la línea de comandos.

Códigos de salida: 0 con un andén, 1 cuando no hay respuesta clara, 3 si faltan datos (el panel
de Empalme o el horario de la lanzadera).
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Callable
from datetime import datetime

from e1vse2 import __version__, gtfs, metro
from e1vse2.gtfs import Timetable, TimetableError
from e1vse2.metro import Arrival, PanelError
from e1vse2.rule import WALK, Candidate, Outcome, Verdict, decide

EXIT_PLATFORM = 0
EXIT_NO_ANSWER = 1
EXIT_NO_DATA = 3

Fetch = Callable[[int], list[Arrival]]
LoadTimetable = Callable[[datetime], Timetable]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="e1vse2",
        description="Te dice si el próximo tranvía hacia Campus sale de Empalme 1 o de Empalme 2.",
    )
    parser.add_argument(
        "--json", action="store_true", help="responde en JSON, para scripts y agentes"
    )
    parser.add_argument(
        "--andando",
        type=int,
        default=WALK,
        metavar="MIN",
        help="minutos que tardas hasta el andén del tranvía; los que salen antes ya no cuentan "
        f"(por defecto, {WALK})",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def message(verdict: Verdict) -> str:
    if verdict.outcome is Outcome.PLATFORM:
        return f"EMPALME {verdict.platform}"
    if verdict.outcome is Outcome.TIE:
        return "Salen casi a la vez de Empalme 1 y Empalme 2: cualquiera de los dos te vale."
    if verdict.outcome is Outcome.UNKNOWN_PLATFORM:
        return (
            f"No lo sé: el próximo va a «{verdict.first.destination}» "
            "y todavía no sé de qué andén sale."
        )
    return "No lo sé: no veo ningún tranvía hacia Campus en los próximos minutos."


def describe(candidate: Candidate | None, now: datetime) -> dict | None:
    if candidate is None:
        return None
    return {
        "destination": candidate.destination,
        "leaves": candidate.leaves.strftime("%H:%M"),
        "minutes": round((candidate.leaves - now).total_seconds() / 60, 1),
        "source": candidate.source,
    }


def as_json(verdict: Verdict, now: datetime, walk: int) -> dict:
    return {
        "outcome": verdict.outcome.value,
        "platform": verdict.platform,
        "message": message(verdict),
        "walk_minutes": walk,
        "first": describe(verdict.first, now),
        "empalme_1": describe(verdict.empalme_1, now),
        "empalme_2": describe(verdict.empalme_2, now),
    }


def fail(args: argparse.Namespace, text: str) -> int:
    if args.json:
        print(json.dumps({"outcome": "error", "message": text}))
    else:
        print(text, file=sys.stderr)
    return EXIT_NO_DATA


def main(
    argv: list[str] | None = None,
    fetch: Fetch = metro.fetch,
    timetable: LoadTimetable = gtfs.load,
    clock: Callable[[], datetime] = datetime.now,
) -> int:
    args = build_parser().parse_args(argv)
    now = clock()

    try:
        empalme = fetch(metro.EMPALME)
    except PanelError as error:
        return fail(args, f"No he podido leer el panel de Empalme: {error}")
    try:
        shuttle = timetable(now).upcoming(now)
    except TimetableError as error:
        return fail(args, f"No tengo el horario de la lanzadera de Lloma Llarga: {error}")

    verdict = decide(empalme, shuttle, now, walk=args.andando)
    if args.json:
        print(json.dumps(as_json(verdict, now, args.andando)))
    else:
        print(message(verdict))
    return EXIT_PLATFORM if verdict.outcome is Outcome.PLATFORM else EXIT_NO_ANSWER
