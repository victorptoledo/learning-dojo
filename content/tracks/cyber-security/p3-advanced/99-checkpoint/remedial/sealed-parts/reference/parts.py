"""Checks packages against a lock file."""

import hashlib
import re
from collections.abc import Collection
from typing import NamedTuple

LINE = re.compile(r"([A-Za-z0-9][A-Za-z0-9._-]*)==([0-9]+(?:\.[0-9]+)*) +sha256:([0-9a-f]{64})")


class Part(NamedTuple):
    version: str
    digest: str


def _normal(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def read_lock(text: str) -> dict[str, Part]:
    lock: dict[str, Part] = {}
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        match = LINE.fullmatch(line)
        if match is None:
            raise ValueError(f"line {number}: expected name==1.2.3 sha256:...")
        name = _normal(match[1])
        if name in lock:
            raise ValueError(f"line {number}: {name} is there twice")
        lock[name] = Part(match[2], match[3])
    return lock


def verify(lock: dict[str, Part], files: dict[str, tuple[str, bytes]]) -> list[str]:
    found = {_normal(name): file for name, file in files.items()}
    problems = [f"{name}: missing" for name in lock.keys() - found.keys()]
    problems += [f"{name}: not in the lock file" for name in found.keys() - lock.keys()]
    for name in lock.keys() & found.keys():
        version, content = found[name]
        if version != lock[name].version:
            problems.append(f"{name}: version {version} instead of {lock[name].version}")
        elif hashlib.sha256(content).hexdigest() != lock[name].digest:
            problems.append(f"{name}: the content was changed")
    return sorted(problems)


def _almost(a: str, b: str) -> bool:
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) != len(b):
        long, short = sorted((a, b), key=len, reverse=True)
        return any(long[:i] + long[i + 1 :] == short for i in range(len(long)))
    different = [i for i, (x, y) in enumerate(zip(a, b, strict=True)) if x != y]
    if len(different) == 1:
        return True
    if len(different) != 2:
        return False
    i, j = different
    return j == i + 1 and a[i] == b[j] and a[j] == b[i]


def look_alikes(lock: Collection[str], famous: Collection[str]) -> list[tuple[str, str]]:
    good = {_normal(name) for name in famous}
    names = {_normal(name) for name in lock} - good
    return sorted((name, real) for name in names for real in good if _almost(name, real))
