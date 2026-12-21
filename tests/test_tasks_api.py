"""HTTP-level integration tests for the /tasks endpoints."""

from uuid import uuid4

from fastapi.testclient import TestClient


def create_task(client: TestClient, **overrides) -> dict:
    payload = {"title": "Write Dockerfile", "description": "Multi-stage build"}
    payload.update(overrides)
    response = client.post("/tasks", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def test_create_task_returns_201_and_pending_status(client: TestClient) -> None:
    body = create_task(client)

    assert body["id"]
    assert body["title"] == "Write Dockerfile"
    assert body["description"] == "Multi-stage build"
    assert body["status"] == "PENDING"


def test_create_task_description_is_optional(client: TestClient) -> None:
    response = client.post("/tasks", json={"title": "Only a title"})

    assert response.status_code == 201
    assert response.json()["description"] is None


def test_create_task_rejects_blank_or_missing_title(client: TestClient) -> None:
    assert client.post("/tasks", json={"title": "   "}).status_code == 422
    assert client.post("/tasks", json={}).status_code == 422


def test_list_tasks_returns_empty_list_initially(client: TestClient) -> None:
    response = client.get("/tasks")

    assert response.status_code == 200
    assert response.json() == []


def test_list_tasks_filters_by_status(client: TestClient) -> None:
    pending = create_task(client, title="Pending task")
    completed = create_task(client, title="Completed task")
    client.post(f"/tasks/{completed['id']}/complete")

    all_tasks = client.get("/tasks").json()
    assert {task["id"] for task in all_tasks} == {pending["id"], completed["id"]}

    pending_only = client.get("/tasks", params={"status": "PENDING"}).json()
    assert [task["id"] for task in pending_only] == [pending["id"]]

    completed_only = client.get("/tasks", params={"status": "COMPLETED"}).json()
    assert [task["id"] for task in completed_only] == [completed["id"]]


def test_list_tasks_rejects_unknown_status(client: TestClient) -> None:
    assert client.get("/tasks", params={"status": "DONE"}).status_code == 422


def test_get_task_by_id(client: TestClient) -> None:
    created = create_task(client)

    response = client.get(f"/tasks/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created


def test_get_and_delete_unknown_task_return_404(client: TestClient) -> None:
    missing_id = uuid4()

    assert client.get(f"/tasks/{missing_id}").status_code == 404
    assert client.delete(f"/tasks/{missing_id}").status_code == 404
    assert client.post(f"/tasks/{missing_id}/complete").status_code == 404


def test_malformed_task_id_returns_422(client: TestClient) -> None:
    assert client.get("/tasks/not-a-uuid").status_code == 422


def test_edit_task_fields(client: TestClient) -> None:
    created = create_task(client)

    response = client.patch(
        f"/tasks/{created['id']}",
        json={"title": "Write compose file", "description": "Local dev stack"},
    )

    assert response.status_code == 200
    assert response.json() == {
        **created,
        "title": "Write compose file",
        "description": "Local dev stack",
    }


def test_patch_can_clear_description_with_null(client: TestClient) -> None:
    created = create_task(client)

    response = client.patch(f"/tasks/{created['id']}", json={"description": None})

    assert response.status_code == 200
    assert response.json()["description"] is None
    assert response.json()["title"] == created["title"]


def test_patch_validates_payload(client: TestClient) -> None:
    created = create_task(client)
    url = f"/tasks/{created['id']}"

    assert client.patch(url, json={}).status_code == 422
    assert client.patch(url, json={"title": None}).status_code == 422
    assert client.patch(url, json={"status": "DONE"}).status_code == 422


def test_patch_moves_task_through_forward_workflow(client: TestClient) -> None:
    created = create_task(client)
    url = f"/tasks/{created['id']}"

    in_progress = client.patch(url, json={"status": "IN_PROGRESS"})
    assert in_progress.status_code == 200
    assert in_progress.json()["status"] == "IN_PROGRESS"

    completed = client.patch(url, json={"status": "COMPLETED"})
    assert completed.status_code == 200
    assert completed.json()["status"] == "COMPLETED"


def test_patch_rejects_backward_transition_with_409(client: TestClient) -> None:
    created = create_task(client)
    url = f"/tasks/{created['id']}"
    client.post(f"{url}/complete")

    response = client.patch(url, json={"status": "PENDING"})

    assert response.status_code == 409
    assert "COMPLETED" in response.json()["detail"]


def test_complete_task_is_idempotent(client: TestClient) -> None:
    created = create_task(client)
    url = f"/tasks/{created['id']}/complete"

    first = client.post(url)
    second = client.post(url)

    assert first.status_code == 200
    assert first.json()["status"] == "COMPLETED"
    assert second.status_code == 200
    assert second.json() == first.json()


def test_delete_task(client: TestClient) -> None:
    created = create_task(client)

    response = client.delete(f"/tasks/{created['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/tasks/{created['id']}").status_code == 404
