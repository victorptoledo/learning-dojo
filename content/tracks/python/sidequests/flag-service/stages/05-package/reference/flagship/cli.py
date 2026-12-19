"""The ``flags`` command."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from flagship import __version__
from flagship.config import ConfigError, load_flags
from flagship.rules import Context, Flag, evaluate


class _Usage(Exception):
    pass


class _Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:  # type: ignore[override]
        raise _Usage(message)


def _parser() -> argparse.ArgumentParser:
    parser = _Parser(prog="flags", description="Check and evaluate feature flags.")
    parser.add_argument("--version", action="version", version=f"flags {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="check a flags file")
    check.add_argument("file", type=Path)
    run = commands.add_parser("eval", help="evaluate one flag")
    run.add_argument("file", type=Path)
    run.add_argument("key")
    run.add_argument("--user")
    run.add_argument("--attr", action="append", default=[], metavar="NAME=VALUE")
    run.add_argument("--json", action="store_true")
    return parser


def _attribute(text: str) -> tuple[str, str | int]:
    name, sep, value = text.partition("=")
    if not sep or not name:
        raise _Usage(f"bad --attr {text!r}: use NAME=VALUE")
    if value.lstrip("-").isdigit() and value.lstrip("-").isascii():
        return name, int(value)
    return name, value


def _load(file: Path) -> dict[str, Flag]:
    try:
        text = file.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise _Failure(f"cannot read {file}") from error
    return load_flags(text)


class _Failure(Exception):
    pass


def main(argv: list[str] | None = None) -> int:
    try:
        args = _parser().parse_args(argv)
        if args.command == "check":
            try:
                flags = _load(args.file)
            except ConfigError as error:
                for problem in error.problems:
                    print(f"{args.file}: {problem}", file=sys.stderr)
                return 1
            print(f"ok: {len(flags)} flag{'' if len(flags) == 1 else 's'}")
            return 0
        context: Context = dict(_attribute(text) for text in args.attr)
        if args.user is not None:
            context["user"] = args.user
        try:
            flags = _load(args.file)
        except ConfigError as error:
            print(f"error: {args.file} has {len(error.problems)} problem(s); run flags check",
                  file=sys.stderr)
            return 2
        if args.key not in flags:
            print(f"error: no flag {args.key!r}", file=sys.stderr)
            return 2
        decision = evaluate(flags[args.key], context)
        if args.json:
            print(json.dumps({"key": decision.key, "variant": decision.variant,
                              "value": decision.value, "reason": decision.reason}))
        else:
            print(f"{decision.variant} ({decision.reason})")
        return 0
    except _Usage as error:
        print(f"flags: {error}", file=sys.stderr)
        return 2
    except _Failure as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    except SystemExit as done:  # --help and --version
        return done.code if isinstance(done.code, int) else 0
