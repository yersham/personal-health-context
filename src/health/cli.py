from __future__ import annotations

import argparse

from .validation import validate_vault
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

    validate_parser = subparsers.add_parser("validate", help="Validate a local health vault.")
    validate_parser.add_argument("vault_path", help="Path to the health vault directory.")
    validate_parser.set_defaults(handler=handle_validate)

    return parser


def handle_init(args: argparse.Namespace) -> int:
    result = init_vault(args.vault_path)
    status = "already initialized" if result.already_initialized else "initialized"
    print(f"Health vault {status}: {result.vault_path}")
    return 0


def handle_validate(args: argparse.Namespace) -> int:
    result = validate_vault(args.vault_path)
    if result.is_valid:
        print(f"Health vault valid: {result.vault_path} ({result.record_count} records)")
        return 0

    print(f"Health vault invalid: {result.vault_path} ({len(result.issues)} issues)")
    for issue in result.issues:
        print(f"- {issue.path}: {issue.message}")
    return 1


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.handler(args)
