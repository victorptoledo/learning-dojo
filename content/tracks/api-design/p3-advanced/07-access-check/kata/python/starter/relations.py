"""Relationship-based access control, in the style of Google's Zanzibar."""


class RelationGraph:
    """Tuples "object#relation@subject", where a subject is a user ("user:ana") or a userset
    ("group:eng#member"), and a fixed schema: editor = direct editors + owners; viewer = direct
    viewers + editors + viewers of each parent."""

    def write(self, object: str, relation: str, subject: str) -> None:
        raise NotImplementedError("todo ")

    def delete(self, object: str, relation: str, subject: str) -> None:
        raise NotImplementedError("todo ")

    def check(self, object: str, relation: str, user: str) -> bool:
        """True if the user has the relation on the object."""
        raise NotImplementedError("todo ")
