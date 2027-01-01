"""Relationship-based access control, in the style of Google's Zanzibar."""

from collections import defaultdict


class RelationGraph:
    """Tuples "object#relation@subject", where a subject is a user ("user:ana") or a userset
    ("group:eng#member"), and a fixed schema: editor = direct editors + owners; viewer = direct
    viewers + editors + viewers of each parent."""

    def __init__(self) -> None:
        self._subjects: defaultdict[tuple[str, str], set[str]] = defaultdict(set)

    def write(self, object: str, relation: str, subject: str) -> None:
        self._subjects[object, relation].add(subject)

    def delete(self, object: str, relation: str, subject: str) -> None:
        self._subjects[object, relation].discard(subject)

    def check(self, object: str, relation: str, user: str) -> bool:
        """True if the user has the relation on the object."""
        return self._check(object, relation, user, set())

    def _check(self, object: str, relation: str, user: str, visited: set[tuple[str, str]]) -> bool:
        if (object, relation) in visited:
            return False
        visited.add((object, relation))
        subjects = self._subjects.get((object, relation), set())
        if user in subjects:
            return True
        # (object, relation) pairs whose users have this relation too.
        sources = [tuple(subject.split("#", 1)) for subject in subjects if "#" in subject]
        if relation == "editor":
            sources.append((object, "owner"))
        elif relation == "viewer":
            sources.append((object, "editor"))
            sources += [(parent, "viewer") for parent in self._subjects.get((object, "parent"), ())]
        return any(self._check(*source, user, visited) for source in sources)
