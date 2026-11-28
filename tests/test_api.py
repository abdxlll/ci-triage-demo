"""End-to-end tests for the HTTP endpoints."""

from datetime import date, timedelta


def create(client, **fields):
    """POST a task and return the response body, failing the test if creation fails."""
    body = {"title": "Task"} | fields
    resp = client.post("/tasks", json=body)
    assert resp.status_code == 201, resp.text
    return resp.json()


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_create_task_with_defaults(client):
    task = create(client, title="Buy milk")
    assert task["title"] == "Buy milk"
    assert task["priority"] == 3
    assert task["status"] == "todo"
    assert task["due_date"] is None


def test_create_requires_title(client):
    assert client.post("/tasks", json={"priority": 2}).status_code == 422


def test_create_rejects_blank_title(client):
    assert client.post("/tasks", json={"title": "   "}).status_code == 422


def test_create_rejects_priority_out_of_range(client):
    assert client.post("/tasks", json={"title": "x", "priority": 6}).status_code == 422
    assert client.post("/tasks", json={"title": "x", "priority": 0}).status_code == 422


def test_create_parses_relative_due_date(client):
    task = create(client, due_date="tomorrow")
    assert task["due_date"] == (date.today() + timedelta(days=1)).isoformat()


def test_create_rejects_bad_due_date(client):
    assert client.post("/tasks", json={"title": "x", "due_date": "someday"}).status_code == 422


def test_get_missing_task_is_404(client):
    assert client.get("/tasks/999").status_code == 404


def test_list_filters_by_status(client):
    create(client, title="a", status="todo")
    create(client, title="b", status="done")
    titles = [t["title"] for t in client.get("/tasks", params={"status": "done"}).json()]
    assert titles == ["b"]


def test_list_sorts_by_priority(client):
    create(client, title="low", priority=5)
    create(client, title="urgent", priority=1)
    create(client, title="mid", priority=3)
    titles = [t["title"] for t in client.get("/tasks", params={"sort": "priority"}).json()]
    assert titles == ["urgent", "mid", "low"]


def test_list_keyword_search(client):
    create(client, title="Buy milk")
    create(client, title="Call mom")
    titles = [t["title"] for t in client.get("/tasks", params={"q": "MILK"}).json()]
    assert titles == ["Buy milk"]


def test_update_task(client):
    task = create(client, title="Draft", priority=3)
    resp = client.patch(f"/tasks/{task['id']}", json={"status": "done", "priority": 1})
    assert resp.status_code == 200
    assert resp.json()["status"] == "done"
    assert resp.json()["priority"] == 1
    assert resp.json()["title"] == "Draft"


def test_update_rejects_invalid_priority(client):
    task = create(client)
    assert client.patch(f"/tasks/{task['id']}", json={"priority": 9}).status_code == 422


def test_delete_task(client):
    task = create(client)
    assert client.delete(f"/tasks/{task['id']}").status_code == 204
    assert client.get(f"/tasks/{task['id']}").status_code == 404
    assert client.delete(f"/tasks/{task['id']}").status_code == 404
