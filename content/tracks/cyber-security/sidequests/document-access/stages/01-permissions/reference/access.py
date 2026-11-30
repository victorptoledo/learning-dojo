"""Who may do what with a document: roles, organisations and reasons."""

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
    if action not in ACTIONS:
        raise ValueError(f"unknown action {action!r}")
    if user.org != document.org:
        return Decision(False, "other organisation")
    if document.deleted:
        if user.id == document.owner and action == "read":
            return Decision(True, "owner")
        return Decision(False, "document deleted")
    if user.id == document.owner:
        return Decision(True, "owner")
    role = document.shares.get(user.id)
    if role is not None and action in ROLES[role]:
        return Decision(True, f"shared as {role}")
    if user.admin and action in ADMIN_ACTIONS:
        return Decision(True, "org admin")
    if role is not None:
        return Decision(False, f"role {role} cannot {action}")
    if user.admin:
        return Decision(False, f"admins cannot {action}")
    return Decision(False, "not shared")
