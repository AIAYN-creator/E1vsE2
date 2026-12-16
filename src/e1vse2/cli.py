"""Punto de entrada de la línea de comandos.

Códigos de salida: 0 con un andén, 1 cuando no hay respuesta clara, 3 si no se pudo leer el panel.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Callable

from e1vse2 import __version__, metro
from e1vse2.metro import Arrival, PanelError
from e1vse2.rule import MISSED_WITHIN, Outcome, Verdict, decide

EXIT_PLATFORM = 0
EXIT_NO_ANSWER = 1
EXIT_PANEL_ERROR = 3

Fetch = Callable[[int], list[Arrival]]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="e1vse2",
        description="Te dice si el próximo tranvía hacia Campus sale de Empalme 1 o de Empalme 2.",
    )
    parser.add_argument(
        "--json", action="store_true", help="responde en JSON, para scripts y agentes"
    )
    parser.add_argument(
        "--margen",
        type=int,
        default=MISSED_WITHIN,
        metavar="MIN",
        help="da por perdidos los tranvías que llegan a La Granja en MIN minutos o menos "
        f"(por defecto, {MISSED_WITHIN})",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def message(verdict: Verdict) -> str:
    if verdict.outcome is Outcome.PLATFORM:
        return f"EMPALME {verdict.platform}"
    if verdict.outcome is Outcome.TIE:
        return "Salen a la vez de Empalme 1 y Empalme 2: cualquiera de los dos te vale."
    if verdict.outcome is Outcome.UNKNOWN_DESTINATION:
        return (
            f"No lo sé: el próximo va a «{verdict.tram.destination}», "
            "un destino que todavía no conozco."
        )
    return "No lo sé: el panel no muestra ningún tranvía hacia Campus que te dé tiempo a coger."


def as_json(verdict: Verdict, margin: int) -> dict:
    tram = verdict.tram
    return {
        "outcome": verdict.outcome.value,
        "platform": verdict.platform,
        "message": message(verdict),
        "source": "La Granja",
        "margin_minutes": margin,
        "tram": None
        if tram is None
        else {
            "line": tram.line,
            "destination": tram.destination,
            "wait": tram.wait,
            "minutes_to_la_granja": tram.minutes,
        },
    }


def main(argv: list[str] | None = None, fetch: Fetch = metro.fetch) -> int:
    args = build_parser().parse_args(argv)

    try:
        arrivals = fetch(metro.LA_GRANJA)
    except PanelError as error:
        if args.json:
            print(json.dumps({"outcome": "error", "message": str(error)}))
        else:
            print(f"No he podido leer el panel de Metrovalencia: {error}", file=sys.stderr)
        return EXIT_PANEL_ERROR

    verdict = decide(arrivals, margin=args.margen)
    if args.json:
        print(json.dumps(as_json(verdict, args.margen)))
    else:
        print(message(verdict))
    return EXIT_PLATFORM if verdict.outcome is Outcome.PLATFORM else EXIT_NO_ANSWER
