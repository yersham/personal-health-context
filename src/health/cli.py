from __future__ import annotations

import argparse

from .vault import init_vault


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="health",
        description="Local-first personal health context CLI.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init", help="Initialize a local health vault.")
    init_parser.add_argument("vault_path", help="Path to the health vault directory.")
    init_parser.set_defaults(handler=handle_init)

    return parser


def handle_init(args: argparse.Namespace) -> int:
    result = init_vault(args.vault_path)
    status = "already initialized" if result.already_initialized else "initialized"
    print(f"Health vault {status}: {result.vault_path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.handler(args)
