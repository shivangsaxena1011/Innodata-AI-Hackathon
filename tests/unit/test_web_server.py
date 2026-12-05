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
    assert "env-notice" in res.text
    assert "data-preset-repo" in res.text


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


def test_start_run_returns_503_when_docker_unavailable(client, monkeypatch):
    from codeforge.environment.docker_builder import DockerSandbox

    monkeypatch.setattr(DockerSandbox, "version", lambda self: None)
    res = client.post("/api/runs", json={"repo": "sample", "tasks": 1})
    assert res.status_code == 503
    assert "Docker engine is not reachable" in res.json()["detail"]


def test_pipeline_run_writes_report_when_prepare_fails(tmp_path, monkeypatch):
    from codeforge.config import Settings
    from codeforge.environment.docker_builder import DockerSandbox, DockerUnavailable
    from codeforge.pipeline import Pipeline

    s = Settings(
        workspace_dir=tmp_path / "ws",
        output_dir=tmp_path / "out",
        reports_dir=tmp_path / "reports",
        cache_dir=tmp_path / "cache",
    )
    monkeypatch.setattr(
        DockerSandbox,
        "require",
        lambda self: (_ for _ in ()).throw(DockerUnavailable("Docker missing")),
    )
    pipe = Pipeline(s)
    summary = pipe.run("sample", n_tasks=1, run_id="failed-prepare-test")
    assert summary["status"] == "failed"
    assert "DockerUnavailable" in summary["error"]
    report_dir = s.reports_dir / "failed-prepare-test"
    assert (report_dir / "summary.json").exists()
    assert (report_dir / "report.html").exists()
    html_text = (report_dir / "report.html").read_text(encoding="utf-8")
    assert "Failure details" in html_text
    assert "DockerUnavailable" in html_text


def test_analyze_sample_endpoint(client):
    res = client.post("/api/analyze", json={"repo": "sample"})
    assert res.status_code == 200
    data = res.json()
    assert data["name"] == "shopcart"
    assert data["is_sample"] is True
    assert data["supported"] is True
    assert data["files"] > 0
    assert data["symbols"] > 0
