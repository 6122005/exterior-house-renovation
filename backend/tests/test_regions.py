from tests.conftest import headers, sharp_image, upload


def wall_points():
    return [
        {"x": 40, "y": 40},
        {"x": 500, "y": 40},
        {"x": 500, "y": 400},
        {"x": 40, "y": 400},
    ]


def setup_project(client):
    header = headers()
    created = client.post("/api/projects", headers=header, json={"name": "Regions"})
    project_id = created.json()["id"]
    uploaded = upload(client, project_id, header, sharp_image())
    assert uploaded.status_code == 200
    return header, project_id


def test_regions_survive_a_reload_and_count_pixels_once(client):
    header, project_id = setup_project(client)
    created = client.post(
        f"/api/projects/{project_id}/regions",
        headers=header,
        json={"region_type": "main_wall", "label": "", "points": wall_points()},
    )
    assert created.status_code == 201
    regions = created.json()
    assert len(regions) == 1
    wall = regions[0]
    assert wall["label"] == "Main wall 1"
    assert wall["kind"] == "polygon"
    assert wall["confirmed"] is False
    assert wall["points"][0] == {"x": 40.0, "y": 40.0}
    assert wall["net_pixels"] > 0

    window = client.post(
        f"/api/projects/{project_id}/regions",
        headers=header,
        json={
            "region_type": "window",
            "label": "Front window",
            "points": [
                {"x": 80, "y": 80},
                {"x": 180, "y": 80},
                {"x": 180, "y": 180},
                {"x": 80, "y": 180},
            ],
        },
    )
    assert window.status_code == 201
    after_window = {item["label"]: item for item in window.json()}
    assert after_window["Front window"]["opening"] is True
    assert after_window["Front window"]["net_pixels"] is None
    assert after_window["Main wall 1"]["net_pixels"] < wall["net_pixels"]

    railing = client.post(
        f"/api/projects/{project_id}/regions",
        headers=header,
        json={
            "region_type": "railing",
            "points": [{"x": 50, "y": 70}, {"x": 400, "y": 90}, {"x": 480, "y": 70}],
        },
    )
    assert railing.status_code == 201
    rail = [item for item in railing.json() if item["region_type"] == "railing"][0]
    assert rail["kind"] == "polyline"
    assert rail["net_pixels"] is None

    reloaded = client.get(f"/api/projects/{project_id}/regions", headers=header)
    assert reloaded.status_code == 200
    assert len(reloaded.json()) == 3
    assert reloaded.json()[0]["points"] == wall["points"]


def test_update_confirm_and_delete_region(client):
    header, project_id = setup_project(client)
    created = client.post(
        f"/api/projects/{project_id}/regions",
        headers=header,
        json={"region_type": "door", "label": "Front door", "points": wall_points()},
    )
    region_id = created.json()[0]["id"]

    moved = client.put(
        f"/api/projects/{project_id}/regions/{region_id}",
        headers=header,
        json={
            "points": [
                {"x": 60.25, "y": 50},
                {"x": 220, "y": 50},
                {"x": 220, "y": 360},
                {"x": 60.25, "y": 360},
            ]
        },
    )
    assert moved.status_code == 200
    assert moved.json()[0]["points"][0] == {"x": 60.25, "y": 50.0}
    assert moved.json()[0]["confirmed"] is False

    confirmed = client.put(
        f"/api/projects/{project_id}/regions/{region_id}",
        headers=header,
        json={"confirmed": True, "label": "Main door"},
    )
    assert confirmed.json()[0]["confirmed"] is True
    assert confirmed.json()[0]["label"] == "Main door"

    changed = client.put(
        f"/api/projects/{project_id}/regions/{region_id}",
        headers=header,
        json={"region_type": "railing"},
    )
    assert changed.status_code == 400

    deleted = client.delete(
        f"/api/projects/{project_id}/regions/{region_id}", headers=header
    )
    assert deleted.status_code == 204
    assert client.get(f"/api/projects/{project_id}/regions", headers=header).json() == []


def test_replace_photo_clears_regions(client):
    header, project_id = setup_project(client)
    client.post(
        f"/api/projects/{project_id}/regions",
        headers=header,
        json={"region_type": "main_wall", "points": wall_points()},
    )
    replaced = upload(client, project_id, header, sharp_image(width=900, height=700, seed=6))
    assert replaced.status_code == 200
    assert replaced.json()["regions_cleared"] == 1
    assert replaced.json()["project"]["image_width"] == 900
    assert client.get(f"/api/projects/{project_id}/regions", headers=header).json() == []


def test_bad_regions_and_other_clients_are_rejected(client):
    header, project_id = setup_project(client)
    stranger = headers()

    missing_photo = client.post("/api/projects", headers=header, json={"name": "Empty"})
    empty_id = missing_photo.json()["id"]
    no_photo = client.post(
        f"/api/projects/{empty_id}/regions",
        headers=header,
        json={"region_type": "main_wall", "points": wall_points()},
    )
    assert no_photo.status_code == 400

    outside = client.post(
        f"/api/projects/{project_id}/regions",
        headers=header,
        json={
            "region_type": "main_wall",
            "points": [{"x": 0, "y": 0}, {"x": 10, "y": 0}, {"x": 9000, "y": 10}],
        },
    )
    assert outside.status_code == 400
    assert "inside" in outside.json()["detail"]

    hidden = client.get(f"/api/projects/{project_id}/regions", headers=stranger)
    assert hidden.status_code == 404
    created = client.post(
        f"/api/projects/{project_id}/regions",
        headers=header,
        json={"region_type": "gate", "points": wall_points()},
    )
    region_id = created.json()[0]["id"]
    assert (
        client.delete(
            f"/api/projects/{project_id}/regions/{region_id}", headers=stranger
        ).status_code
        == 404
    )
