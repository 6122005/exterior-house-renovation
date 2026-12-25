from uuid import uuid4

from tests.conftest import headers


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_project_crud_and_reload(client):
    header = headers()
    created = client.post("/api/projects", headers=header, json={"name": "  Front wall  "})
    assert created.status_code == 201
    project = created.json()
    assert project["name"] == "Front wall"
    assert project["has_image"] is False

    listed = client.get("/api/projects", headers=header)
    assert listed.status_code == 200
    assert [item["id"] for item in listed.json()] == [project["id"]]

    fetched = client.get(f"/api/projects/{project['id']}", headers=header)
    assert fetched.status_code == 200
    assert fetched.json()["name"] == "Front wall"

    renamed = client.put(
        f"/api/projects/{project['id']}",
        headers=header,
        json={"name": "Side of the house"},
    )
    assert renamed.status_code == 200
    assert renamed.json()["name"] == "Side of the house"

    # A new request, like reloading the page, still finds the new name.
    again = client.get(f"/api/projects/{project['id']}", headers=header)
    assert again.json()["name"] == "Side of the house"

    deleted = client.delete(f"/api/projects/{project['id']}", headers=header)
    assert deleted.status_code == 204
    missing = client.get(f"/api/projects/{project['id']}", headers=header)
    assert missing.status_code == 404


def test_other_client_cannot_open_project(client):
    owner = headers()
    stranger = headers()
    created = client.post("/api/projects", headers=owner, json={"name": "Private"})
    project_id = created.json()["id"]

    assert client.get(f"/api/projects/{project_id}", headers=stranger).status_code == 404
    assert client.put(
        f"/api/projects/{project_id}", headers=stranger, json={"name": "Stolen"}
    ).status_code == 404
    assert client.delete(f"/api/projects/{project_id}", headers=stranger).status_code == 404
    listed = client.get("/api/projects", headers=stranger)
    assert listed.json() == []
    # The owner still has it.
    assert client.get(f"/api/projects/{project_id}", headers=owner).status_code == 200


def test_missing_and_bad_client_id(client):
    assert client.get("/api/projects").status_code == 400
    assert client.get("/api/projects", headers={"X-Client-Id": "not-a-uuid"}).status_code == 400
    assert client.post("/api/projects", headers=headers(), json={"name": "   "}).status_code == 422


def test_unknown_project_id(client):
    response = client.get(f"/api/projects/{uuid4()}", headers=headers())
    assert response.status_code == 404
    assert response.json()["detail"] == "Project not found."
