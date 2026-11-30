"""Finds secrets committed by mistake: cloud keys, tokens, private keys and passwords."""

import fnmatch
import json
import math
import os
import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

# Each rule: a name and a pattern whose group "secret" is the value that leaks.
RULES = (
    ("aws-access-key-id", re.compile(r"\b(?P<secret>(?:AKIA|ASIA)[0-9A-Z]{16})\b")),
    ("github-token", re.compile(r"\b(?P<secret>gh[pousr]_[A-Za-z0-9]{36})\b")),
    ("private-key", re.compile(r"(?P<secret>-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----)")),
    (
        "password-assignment",
        re.compile(r"""(?i)\b(?:password|passwd|pwd)\s*[:=]\s*["'](?P<secret>[^"'\s]{8,})["']"""),
    ),
    (
        "generic-secret",
        re.compile(
            r"""(?i)\b(?:api[_-]?key|secret|token|access[_-]?key)\w*\s*[:=]\s*"""
            r"""["'](?P<secret>[A-Za-z0-9+/=_\-]{20,})["']"""
        ),
    ),
)
PLACEHOLDERS = ("example", "changeme", "xxxx", "dummy")
ALLOW = "secretscan: allow"
MIN_ENTROPY = 3.5
IGNORE_FILE = ".secretscan-ignore"


@dataclass(frozen=True, order=True)
class Finding:
    path: str
    line: int
    rule: str
    secret: str


class UsageError(Exception):
    """Wrong arguments or a path that cannot be read (exit code 2)."""


def entropy(text: str) -> float:
    counts = Counter(text)
    return -sum(n / len(text) * math.log2(n / len(text)) for n in counts.values())


def scan_text(name: str, text: str) -> list[Finding]:
    found = []
    for number, line in enumerate(text.splitlines(), start=1):
        if ALLOW in line:
            continue
        for rule, pattern in RULES:
            for match in pattern.finditer(line):
                secret = match.group("secret")
                if any(word in secret.lower() for word in PLACEHOLDERS):
                    continue
                if rule == "generic-secret" and entropy(secret) < MIN_ENTROPY:
                    continue
                found.append(Finding(name, number, rule, secret[:4] + "***"))
    return found


def scan_bytes(name: str, data: bytes) -> list[Finding]:
    if b"\0" in data[:8192]:
        return []
    return scan_text(name, data.decode("utf-8", errors="replace"))


def ignored_patterns(folder: Path) -> list[str]:
    ignore = folder / IGNORE_FILE
    if not ignore.is_file():
        return []
    lines = ignore.read_text(encoding="utf-8").splitlines()
    return [line.strip() for line in lines if line.strip() and not line.lstrip().startswith("#")]


def is_ignored(relative: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatchcase(relative, pattern) for pattern in patterns)


def scan_path(given: str) -> list[Finding]:
    root = Path(given)
    if root.is_file():
        return scan_bytes(given, root.read_bytes())
    if not root.is_dir():
        raise UsageError(f"{given}: no such file or folder")
    patterns = ignored_patterns(root)
    found = []
    for folder, folders, files in os.walk(root):
        folders[:] = sorted(name for name in folders if name != ".git")
        for name in sorted(files):
            path = Path(folder) / name
            relative = path.relative_to(root).as_posix()
            if name == IGNORE_FILE or is_ignored(relative, patterns):
                continue
            shown = relative if given in (".", "./") else f"{given.rstrip('/')}/{relative}"
            found.extend(scan_bytes(shown, path.read_bytes()))
    return found


def parse(argv: list[str]) -> tuple[list[str], str | None, str]:
    if not argv or argv[0] != "scan":
        raise UsageError("usage: secretscan.py scan [--format text|json] (PATH... | --stdin-name NAME)")
    paths: list[str] = []
    stdin_name = None
    output = "text"
    rest = iter(argv[1:])
    for argument in rest:
        if argument in ("--stdin-name", "--format"):
            value = next(rest, None)
            if value is None:
                raise UsageError(f"{argument} needs a value")
            if argument == "--format":
                if value not in ("text", "json"):
                    raise UsageError("--format is text or json")
                output = value
            else:
                stdin_name = value
        else:
            paths.append(argument)
    if bool(paths) == (stdin_name is not None):
        raise UsageError("give either paths or --stdin-name NAME")
    return paths, stdin_name, output


def main(argv: list[str]) -> int:
    try:
        paths, stdin_name, output = parse(argv)
        found: list[Finding] = []
        if stdin_name is not None:
            if not is_ignored(stdin_name, ignored_patterns(Path("."))):
                found = scan_bytes(stdin_name, sys.stdin.buffer.read())
        for given in paths:
            found.extend(scan_path(given))
    except UsageError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    found.sort()
    if output == "json":
        print(json.dumps([finding.__dict__ for finding in found]))
    else:
        for finding in found:
            print(f"{finding.path}:{finding.line}:{finding.rule}:{finding.secret}")
    print(f"{len(found)} secrets found", file=sys.stderr)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
