"""Who may do what with a document: roles, share links stored as hashes, and a guard."""

import hashlib
import hmac
import secrets
from dataclasses import dataclass, field
from datetime import datetime, timedelta

ACTIONS = ("read", "comment", "edit", "share", "delete")
ROLES = {
    "viewer": ("read",),
    "commenter": ("read", "comment"),
    "editor": ("read", "comment", "edit"),
}
ADMIN_ACTIONS = ("read", "delete")
LINK_ROLES = ("viewer", "commenter")
MAX_LINK_LIFE = timedelta(days=30)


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


@dataclass(frozen=True)
class Link:
    document_id: str
    role: str
    expires_at: datetime


def _digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


class ShareLinks:
    """Share links whose tokens are shown once and stored only as SHA-256 hashes."""

    def __init__(self) -> None:
        self._links: dict[str, Link] = {}

    def create(self, document_id: str, role: str, expires_at: datetime, now: datetime) -> str:
        if role not in LINK_ROLES:
            raise ValueError(f"a link cannot grant {role!r}")
        if not now < expires_at <= now + MAX_LINK_LIFE:
            raise ValueError("a link expires within 30 days")
        token = secrets.token_urlsafe(32)
        self._links[_digest(token)] = Link(document_id, role, expires_at)
        return token

    def stored_hashes(self) -> list[str]:
        return list(self._links)

    def resolve(self, token: str, now: datetime) -> Link | None:
        digest = _digest(token)
        for stored, link in self._links.items():
            if hmac.compare_digest(stored, digest):
                return link if now < link.expires_at else None
        return None

    def revoke(self, token: str) -> None:
        self._links.pop(_digest(token), None)

    def can(self, token: str, action: str, document: Document, now: datetime) -> Decision:
        if action not in ACTIONS:
            raise ValueError(f"unknown action {action!r}")
        link = self.resolve(token, now)
        if link is None:
            return Decision(False, "invalid or expired link")
        if link.document_id != document.id:
            return Decision(False, "link for another document")
        if document.deleted:
            return Decision(False, "document deleted")
        if action not in ROLES[link.role]:
            return Decision(False, f"role {link.role} cannot {action}")
        return Decision(True, f"link as {link.role}")


class NotFound(Exception):
    pass


class Forbidden(Exception):
    pass


class Guard:
    """Turns decisions into exceptions without leaking what a user may not even read."""

    def __init__(self) -> None:
        self.audit: list[tuple[str, str, str, str]] = []

    def require(self, user: User, action: str, document: Document) -> None:
        decision = can(user, action, document)
        if decision.allowed:
            return
        self.audit.append((user.id, action, document.id, decision.reason))
        if not can(user, "read", document).allowed:
            raise NotFound(f"document {document.id} not found")
        raise Forbidden(decision.reason)

    def visible(self, user: User, documents: list[Document]) -> list[str]:
        return [document.id for document in documents if can(user, "read", document).allowed]
