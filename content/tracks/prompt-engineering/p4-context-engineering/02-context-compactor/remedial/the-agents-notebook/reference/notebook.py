import html
import re
from typing import Any

FIELDS = {"list": (), "read": ("name",), "write": ("name", "text"), "replace": ("name", "old", "new"), "delete": ("name",)}
NAME = re.compile(r"[a-z0-9-]{1,40}")


class _Mistake(Exception):
    """Something that the model can repair. The text says how."""


class Notebook:
    def __init__(self, limit: int = 2000) -> None:
        self._limit = limit
        self._notes: dict[str, str] = {}

    def run(self, command: dict[str, Any]) -> str:
        action = command.get("action")
        if not isinstance(action, str) or action not in FIELDS:
            return f"error: unknown action {action}. Use list, read, write, replace or delete."
        for field in FIELDS[action]:
            if not isinstance(command.get(field), str):
                return f"error: {action} needs {field}"
        try:
            return getattr(self, f"_{action}")(*(command[field] for field in FIELDS[action]))
        except _Mistake as mistake:
            return f"error: {mistake}"

    def _get(self, name: str) -> str:
        if name not in self._notes:
            known = f"There are: {', '.join(sorted(self._notes))}" if self._notes else "There are none."
            raise _Mistake(f"no note {name}. {known}")
        return self._notes[name]

    def _save(self, name: str, text: str) -> str:
        size = sum(len(other) for key, other in self._notes.items() if key != name) + len(text)
        if size > self._limit:
            raise _Mistake(f"{size} of {self._limit} characters. Shorten or delete something first.")
        self._notes[name] = text
        return f"saved {name} ({len(text)} characters)"

    def _list(self) -> str:
        lines = [f"{name} ({len(text)} characters)" for name, text in sorted(self._notes.items())]
        return "\n".join(lines) or "the notebook is empty"

    def _read(self, name: str) -> str:
        return "\n".join(f"{i}: {line}" for i, line in enumerate(self._get(name).split("\n"), start=1))

    def _write(self, name: str, text: str) -> str:
        if not NAME.fullmatch(name):
            raise _Mistake("a name has only a-z, 0-9 and -, and at most 40 characters")
        return self._save(name, text)

    def _replace(self, name: str, old: str, new: str) -> str:
        text = self._get(name)
        # count("") would find an empty text everywhere, and it does not count overlapping places.
        places = len(re.findall(f"(?={re.escape(old)})", text)) if old else 0
        if places == 0:
            raise _Mistake(f"old is not in {name}. Read it first.")
        if places > 1:
            raise _Mistake(f"old is {places} times in {name}. Use a longer text.")
        return self._save(name, text.replace(old, new))

    def _delete(self, name: str) -> str:
        self._get(name)
        del self._notes[name]
        return f"deleted {name}"

    def for_prompt(self) -> str:
        if not self._notes:
            return ""
        notes = [
            f'<note name="{name}">\n{html.escape(text, quote=False)}\n</note>' for name, text in sorted(self._notes.items())
        ]
        return "\n".join(["<notebook>", *notes, "</notebook>"])
