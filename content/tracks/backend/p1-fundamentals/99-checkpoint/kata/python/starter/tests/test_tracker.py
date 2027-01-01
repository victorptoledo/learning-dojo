from api import create_app
from fastapi.testclient import TestClient
from tracker import Tracker


def test_an_issue_is_created_in_a_project():
    client = TestClient(create_app(Tracker()))
    project = client.post("/projects", json={"key": "VIS", "name": "Visible"})
    assert project.status_code == 201
    issue = client.post("/projects/VIS/issues", json={"title": "hello"})
    assert (issue.status_code, issue.json()["key"]) == (201, "VIS-1")
