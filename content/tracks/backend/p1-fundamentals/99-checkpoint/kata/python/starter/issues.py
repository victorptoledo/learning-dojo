"""Projects, issues and what can go wrong with them. Written for you."""

from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

type Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]


class IssueStatus(StrEnum):
    OPEN = "OPEN"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"


class Project(BaseModel):
    """A project, and the body of POST /projects."""

    key: Annotated[str, StringConstraints(pattern="^[A-Z]{2,10}$")]
    name: Text


class NewIssue(BaseModel):
    """The body of POST /projects/{key}/issues."""

    title: Text
    assignee: str | None = None


class Issue(BaseModel):
    """An issue; `version` grows by one on every change."""

    model_config = ConfigDict(frozen=True)

    key: str
    number: int
    title: str
    status: IssueStatus = IssueStatus.OPEN
    assignee: str | None = None
    version: int = 0


class IssuePage(BaseModel):
    """One page of a list; `total` counts the issues of every page."""

    items: list[Issue]
    page: int
    size: int
    total: int


class TrackerError(Exception):
    """An error with the status of its answer."""

    status = 400


class BadRequest(TrackerError):
    pass


class ProjectNotFound(TrackerError):
    status = 404

    def __init__(self, key: str) -> None:
        super().__init__(f"project {key} not found")


class IssueNotFound(TrackerError):
    status = 404

    def __init__(self, key: str, number: int) -> None:
        super().__init__(f"issue {key}-{number} not found")


class DuplicateProject(TrackerError):
    status = 409

    def __init__(self, key: str) -> None:
        super().__init__(f"project {key} already exists")


class StaleIssue(TrackerError):
    status = 412

    def __init__(self, current: int) -> None:
        super().__init__(f"the issue changed; its version is now {current}")


class IfMatchRequired(TrackerError):
    status = 428

    def __init__(self) -> None:
        super().__init__("send If-Match with the issue's ETag")
