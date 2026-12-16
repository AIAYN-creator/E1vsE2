"""Punto de entrada de la línea de comandos."""

from __future__ import annotations

import argparse
import sys

from e1vse2 import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="e1vse2",
        description="Te dice si el próximo tranvía hacia Campus sale de Empalme 1 o de Empalme 2.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    build_parser().parse_args(argv)
    print("e1vse2 todavía no consulta los tranvías: el motor está en camino.", file=sys.stderr)
    return 2
