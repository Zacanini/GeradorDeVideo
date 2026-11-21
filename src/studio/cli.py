"""Ponto de entrada da CLI `studio`. Subcomandos são registrados aqui."""

from __future__ import annotations

import argparse
import json

from studio import __version__, doctor


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="studio", description="Estúdio de vídeo local operado por agentes.")
    parser.add_argument("--version", action="version", version=f"studio {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_doctor = sub.add_parser("doctor", help="Verifica ferramentas, versões, modelos e recursos.")
    p_doctor.add_argument("--json", action="store_true", help="Saída JSON (para agentes).")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "doctor":
        report = doctor.run()
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            print(doctor.format_text(report))
        return 0 if report["ok"] else 1

    return 2
