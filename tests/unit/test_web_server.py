from __future__ import annotations

import pytest
from starlette.testclient import TestClient

from codeforge.web.server import app


@pytest.fixture
def client():
    return TestClient(app)


def test_index_page(client):
    res = client.get("/")
    assert res.status_code == 200
    assert "CodeForge AI" in res.text
    assert "styles.css" in res.text
    assert "app.js" in res.text


def test_status_endpoint(client):
    res = client.get("/api/status")
    assert res.status_code == 200
    data = res.json()
    assert "version" in data
    assert "team" in data
    assert "developers" in data
    assert "docker" in data
    assert "harbor" in data
    assert "llm" in data
    assert isinstance(data["running"], list)


def test_list_runs(client):
    res = client.get("/api/runs")
    assert res.status_code == 200
    runs = res.json()
    assert isinstance(runs, list)


def test_list_tasks(client):
    res = client.get("/api/tasks")
    assert res.status_code == 200
    tasks = res.json()
    assert isinstance(tasks, list)
    if tasks:
        task = tasks[0]
        assert "repo" in task
        assert "task_id" in task
        assert "title" in task
        assert "archetype" in task


def test_get_and_download_task(client):
    res = client.get("/api/tasks")
    tasks = res.json()
    if not tasks:
        pytest.skip("no generated tasks available")

    task = tasks[0]
    repo, task_id = task["repo"], task["task_id"]

    # Test get individual task
    detail_res = client.get(f"/api/tasks/{repo}/{task_id}")
    assert detail_res.status_code == 200
    payload = detail_res.json()
    assert "manifest" in payload
    assert "instruction" in payload
    assert "task_toml" in payload

    # Test download task zip
    dl_res = client.get(f"/api/tasks/{repo}/{task_id}/download")
    assert dl_res.status_code == 200
    assert dl_res.headers.get("content-type") == "application/zip"
    assert len(dl_res.content) > 0


def test_task_not_found(client):
    res = client.get("/api/tasks/nonexistent-repo/nonexistent-task")
    assert res.status_code == 404


def test_run_not_found(client):
    res = client.get("/api/runs/nonexistent-run")
    assert res.status_code == 404


def test_invalid_identifier(client):
    res = client.get("/api/runs/../../etc/passwd")
    assert res.status_code in (400, 404)
