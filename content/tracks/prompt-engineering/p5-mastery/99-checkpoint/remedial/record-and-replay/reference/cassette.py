import hashlib
import json
import os
from collections.abc import Callable
from pathlib import Path
from typing import Any

Request = dict[str, Any]
MODES = ("replay", "record", "refresh")
KEY_LENGTH = 16


class NotRecorded(Exception):
    pass


def _public(request: Request) -> Request:
    return {name: value for name, value in request.items() if name != "metadata"}


def request_key(request: Request) -> str:
    text = json.dumps(_public(request), sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode()).hexdigest()[:KEY_LENGTH]


def _differences(a: Request, b: Request) -> list[str]:
    missing = object()
    return sorted(name for name in a.keys() | b.keys() if a.get(name, missing) != b.get(name, missing))


class Cassette:
    def __init__(self, path: Path, mode: str, ask: Callable[[Request], str] | None = None) -> None:
        if mode not in MODES:
            raise ValueError(f"unknown mode {mode}")
        if mode != "replay" and ask is None:
            raise ValueError(f"{mode} needs a model")
        self._path = path
        self._mode = mode
        self._ask = ask
        self._used: set[str] = set()
        self._changed = False
        self._entries: dict[str, dict[str, Any]] = json.loads(path.read_text("utf-8")) if path.exists() else {}

    def answer(self, request: Request) -> str:
        key = request_key(request)
        again = self._mode == "refresh" and key not in self._used
        if key not in self._entries or again:
            if self._mode == "replay" or self._ask is None:
                raise NotRecorded(self._help(key, _public(request)))
            # A copy, because the caller may go on with the same list of messages.
            recorded = json.loads(json.dumps(_public(request)))
            self._entries[key] = {"request": recorded, "answer": self._ask(request)}
            self._changed = True
        self._used.add(key)
        return self._entries[key]["answer"]

    def _help(self, key: str, request: Request) -> str:
        text = f"no answer for {key} (model {request.get('model', '?')})."
        if not self._entries:
            return text
        differences = {other: _differences(request, entry["request"]) for other, entry in self._entries.items()}
        nearest = min(differences, key=lambda other: (len(differences[other]), other))
        return f"{text} Nearest: {nearest}, it differs in {', '.join(differences[nearest])}"

    def unused(self) -> list[str]:
        return sorted(self._entries.keys() - self._used)

    def save(self, *, prune: bool = False) -> None:
        if prune:
            for key in self.unused():
                del self._entries[key]
                self._changed = True
        if not self._changed:
            return
        ordered = dict(sorted(self._entries.items()))
        temporary = self._path.with_name(self._path.name + ".tmp")
        temporary.write_text(json.dumps(ordered, indent=2, ensure_ascii=False) + "\n", "utf-8", newline="\n")
        os.replace(temporary, self._path)
        self._changed = False
