"""The HTTP side of the issue tracker."""

from typing import Annotated, Any

from fastapi import FastAPI, Header, Query, Response
from issues import Issue, IssuePage, IssueStatus, NewIssue, Project
from problems import add_problem_handlers
from tracker import Tracker


def create_app(tracker: Tracker) -> FastAPI:
    app = FastAPI()
    add_problem_handlers(app)

    @app.post("/projects", status_code=201)
    def create_project(project: Project) -> Project:
        return tracker.create_project(project)

    @app.post("/projects/{key}/issues", status_code=201)
    def create_issue(key: str, body: NewIssue, response: Response) -> Issue:
        issue = tracker.create_issue(key, body)
        response.headers["Location"] = f"/projects/{key}/issues/{issue.number}"
        return _with_etag(response, issue)

    @app.get("/projects/{key}/issues")
    def search(
        key: str,
        status: IssueStatus | None = None,
        assignee: str | None = None,
        page: Annotated[int, Query(ge=0)] = 0,
        size: Annotated[int, Query(ge=1, le=50)] = 20,
    ) -> IssuePage:
        return tracker.search(key, status, assignee, page, size)

    @app.get("/projects/{key}/issues/{number}")
    def read(key: str, number: int, response: Response) -> Issue:
        return _with_etag(response, tracker.get(key, number))

    @app.patch("/projects/{key}/issues/{number}")
    def patch(
        key: str,
        number: int,
        patch: dict[str, Any],
        response: Response,
        if_match: Annotated[str | None, Header()] = None,
    ) -> Issue:
        return _with_etag(response, tracker.patch(key, number, _version(if_match), patch))

    return app


def _with_etag(response: Response, issue: Issue) -> Issue:
    response.headers["ETag"] = f'"{issue.version}"'
    return issue


def _version(if_match: str | None) -> int | None:
    """'"3"' is 3, and a text that is not a number is a version that never matches."""
    if if_match is None:
        return None
    version = if_match.strip().strip('"')
    return int(version) if version.isdecimal() else -1
