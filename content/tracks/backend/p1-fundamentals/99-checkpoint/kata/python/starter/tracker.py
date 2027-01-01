"""The rules of the issue tracker, with everything in memory."""

from typing import Any

from issues import Issue, IssuePage, IssueStatus, NewIssue, Project


class Tracker:
    def create_project(self, project: Project) -> Project:
        raise NotImplementedError("todo store the project, unless its key is taken")

    def create_issue(self, project_key: str, request: NewIssue) -> Issue:
        raise NotImplementedError("todo store an issue with the next number")

    def get(self, project_key: str, number: int) -> Issue:
        raise NotImplementedError("todo find the issue")

    def search(
        self,
        project_key: str,
        status: IssueStatus | None,
        assignee: str | None,
        page: int,
        size: int,
    ) -> IssuePage:
        raise NotImplementedError("todo filter the issues and cut one page")

    def patch(
        self, project_key: str, number: int, expected_version: int | None, patch: dict[str, Any]
    ) -> Issue:
        """Applies a merge patch if `expected_version` is the issue's current version."""
        raise NotImplementedError("todo check the version, then the fields, then store")
