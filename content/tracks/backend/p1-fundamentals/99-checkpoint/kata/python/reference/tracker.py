"""The rules of the issue tracker, with everything in memory."""

import threading
from typing import Any

from issues import (
    BadRequest,
    DuplicateProject,
    IfMatchRequired,
    Issue,
    IssueNotFound,
    IssuePage,
    IssueStatus,
    NewIssue,
    Project,
    ProjectNotFound,
    StaleIssue,
)


class Tracker:
    def __init__(self) -> None:
        self._projects: dict[str, Project] = {}
        self._issues: dict[str, list[Issue]] = {}
        self._lock = threading.Lock()

    def create_project(self, project: Project) -> Project:
        with self._lock:
            if project.key in self._projects:
                raise DuplicateProject(project.key)
            self._issues[project.key] = []
            self._projects[project.key] = project
            return project

    def create_issue(self, project_key: str, request: NewIssue) -> Issue:
        with self._lock:
            issues = self._of(project_key)
            number = len(issues) + 1
            issue = Issue(
                key=f"{project_key}-{number}",
                number=number,
                title=request.title,
                assignee=_assignee(request.assignee),
            )
            issues.append(issue)
            return issue

    def get(self, project_key: str, number: int) -> Issue:
        issues = self._of(project_key)
        if not 1 <= number <= len(issues):
            raise IssueNotFound(project_key, number)
        return issues[number - 1]

    def search(
        self,
        project_key: str,
        status: IssueStatus | None,
        assignee: str | None,
        page: int,
        size: int,
    ) -> IssuePage:
        found = [
            issue
            for issue in self._of(project_key)
            if status in (None, issue.status) and assignee in (None, issue.assignee)
        ]
        items = found[page * size : (page + 1) * size]
        return IssuePage(items=items, page=page, size=size, total=len(found))

    def patch(
        self, project_key: str, number: int, expected_version: int | None, patch: dict[str, Any]
    ) -> Issue:
        """Applies a merge patch if `expected_version` is the issue's current version."""
        with self._lock:
            issue = self.get(project_key, number)
            if expected_version is None:
                raise IfMatchRequired
            if expected_version != issue.version:
                raise StaleIssue(issue.version)
            changes = _checked(patch) | {"version": issue.version + 1}
            changed = issue.model_copy(update=changes)
            self._of(project_key)[number - 1] = changed
            return changed

    def _of(self, project_key: str) -> list[Issue]:
        issues = self._issues.get(project_key)
        if issues is None:
            raise ProjectNotFound(project_key)
        return issues


def _assignee(text: str | None) -> str | None:
    return (text or "").strip() or None


def _checked(patch: dict[str, Any]) -> dict[str, Any]:
    """The new values of the fields in the patch, or BadRequest."""
    changes: dict[str, Any] = {}
    for name, value in patch.items():
        match name, value:
            case "title", str() if value.strip():
                changes[name] = value.strip()
            case "title", _:
                raise BadRequest("title must not be blank")
            case "status", str() if value in IssueStatus:
                changes[name] = IssueStatus(value)
            case "status", _:
                raise BadRequest(f"unknown status {value}")
            case "assignee", str() | None:
                changes[name] = _assignee(value)
            case _:
                raise BadRequest(f"cannot change {name}")
    return changes
