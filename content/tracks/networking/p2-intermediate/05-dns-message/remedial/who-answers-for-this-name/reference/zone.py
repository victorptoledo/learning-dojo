from collections import defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Record:
    name: str
    type: str
    value: str


@dataclass(frozen=True)
class Answer:
    status: str
    records: tuple[Record, ...] = ()


class Zone:
    def __init__(self, origin: str, records: Iterable[Record]) -> None:
        self._origin = origin.lower()
        self._records: defaultdict[str, list[Record]] = defaultdict(list)
        # A name exists when it has records, or when something below it has.
        self._names = {self._origin}
        for record in records:
            name = record.name.lower()
            if not self._is_inside(name):
                raise ValueError(f"{record.name} is not in {origin}")
            self._records[name].append(record)
            self._names.update(self._way_up(name))
        for name, found in self._records.items():
            if len(found) > 1 and any(record.type.upper() == "CNAME" for record in found):
                raise ValueError(f"{name} has a CNAME and something else")

    def _is_inside(self, name: str) -> bool:
        return name == self._origin or name.endswith(f".{self._origin}")

    def _way_up(self, name: str) -> Iterator[str]:
        """The name, and all names above it, but not the origin."""
        while name != self._origin:
            yield name
            name = name.partition(".")[2]

    def _of_type(self, name: str, type: str) -> list[Record]:
        return [record for record in self._records.get(name, []) if record.type.upper() == type]

    def _find(self, name: str) -> list[Record] | None:
        """All records of a name, maybe from a wildcard. None: it does not exist."""
        if name in self._names:
            return self._records.get(name, [])
        above = next((up for up in self._way_up(name) if up in self._names), self._origin)
        wild = self._records.get(f"*.{above}")
        return None if wild is None else [replace(record, name=name) for record in wild]

    def answer(self, name: str, type: str) -> Answer:
        name, type = name.lower(), type.upper()
        if not self._is_inside(name):
            return Answer("REFUSED")
        for up in reversed(list(self._way_up(name))):
            if servers := self._of_type(up, "NS"):
                return Answer("REFERRAL", tuple(servers))
        found = self._find(name)
        if found is None:
            return Answer("NXDOMAIN")
        return Answer("NOERROR", tuple(self._follow(found, type)))

    def _follow(self, found: list[Record], type: str) -> list[Record]:
        result: list[Record] = []
        while alias := next((r for r in found if r.type.upper() == "CNAME" and type != "CNAME"), None):
            if alias in result:
                return result
            result.append(alias)
            target = alias.value.lower()
            delegated = self._is_inside(target) and any(self._of_type(up, "NS") for up in self._way_up(target))
            if delegated or not self._is_inside(target):
                return result
            found = self._find(target) or []
        return result + [record for record in found if record.type.upper() == type]
