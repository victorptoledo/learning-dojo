"""Who may do what with a document. See README.md."""

from dataclasses import dataclass, field

ACTIONS = ("read", "comment", "edit", "share", "delete")
ROLES = {
    "viewer": ("read",),
    "commenter": ("read", "comment"),
    "editor": ("read", "comment", "edit"),
}
ADMIN_ACTIONS = ("read", "delete")


@dataclass(frozen=True)
class User:
    id: str
    org: str
    admin: bool = False


@dataclass
class Document:
    id: str
    org: str
    owner: str
    shares: dict[str, str] = field(default_factory=dict)
    deleted: bool = False


@dataclass(frozen=True)
class Decision:
    allowed: bool
    reason: str


def can(user: User, action: str, document: Document) -> Decision:
    raise NotImplementedError("todo: write can")
