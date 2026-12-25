import io

from PIL import Image

from tests.conftest import headers, sharp_image, upload


def setup_project(client):
    header = headers()
    created = client.post("/api/projects", headers=header, json={"name": "Phase 2"})
    project_id = created.json()["id"]
    assert upload(client, project_id, header, sharp_image()).status_code == 200
    return header, project_id


def add_region(client, header, project_id, region_type, points, label=""):
    response = client.post(
        f"/api/projects/{project_id}/regions",
        headers=header,
        json={"region_type": region_type, "label": label, "points": points},
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_materials_are_seeded_and_can_be_filtered(client):
    all_materials = client.get("/api/materials")
    assert all_materials.status_code == 200
    assert len(all_materials.json()) >= 7
    paints = client.get("/api/materials", params={"category": "paint"})
    assert paints.status_code == 200
    assert paints.json()
    assert all(item["category"] == "paint" for item in paints.json())
    assert all("Demo rate" in item["rate_note"] for item in paints.json())

    material_id = paints.json()[0]["id"]
    updated = client.put(f"/api/materials/{material_id}", json={"material_rate": 360})
    assert updated.status_code == 200
    assert updated.json()["material_rate"] == 360
    rejected = client.put(f"/api/materials/{material_id}", json={"coverage": 0})
    assert rejected.status_code == 400


def test_reference_scale_door_assumption_and_manual_override(client):
    header, project_id = setup_project(client)
    wall = add_region(
        client,
        header,
        project_id,
        "main_wall",
        [
            {"x": 40, "y": 40},
            {"x": 240, "y": 40},
            {"x": 240, "y": 140},
            {"x": 40, "y": 140},
        ],
        "Front wall",
    )
    wall_region = wall[0]
    door = add_region(
        client,
        header,
        project_id,
        "door",
        [
            {"x": 300, "y": 80},
            {"x": 360, "y": 80},
            {"x": 360, "y": 200},
            {"x": 300, "y": 200},
        ],
        "Front door",
    )
    door_id = [item for item in door if item["region_type"] == "door"][0]["id"]

    bad = client.put(
        f"/api/projects/{project_id}/scale",
        headers=header,
        json={
            "method": "reference",
            "real_length_feet": 0,
            "points": [{"x": 10, "y": 10}, {"x": 110, "y": 10}],
        },
    )
    assert bad.status_code == 400

    scaled = client.put(
        f"/api/projects/{project_id}/scale",
        headers=header,
        json={
            "method": "reference",
            "real_length_feet": 10,
            "points": [{"x": 10, "y": 10}, {"x": 110, "y": 10}],
        },
    )
    assert scaled.status_code == 200
    body = scaled.json()
    assert body["scale_method"] == "reference"
    assert abs(body["scale_feet_per_pixel"] - 0.1) < 1e-9
    wall_measure = [item for item in body["regions"] if item["region_id"] == wall_region["id"]][0]
    assert wall_measure["source"] == "Reference-based estimate"
    expected = round(wall_region["net_pixels"] * 0.1 * 0.1, 2)
    assert wall_measure["value"] == expected

    assumed = client.put(
        f"/api/projects/{project_id}/scale",
        headers=header,
        json={"method": "door_assumption", "door_region_id": door_id},
    )
    assert assumed.status_code == 200
    assert assumed.json()["scale_label"] == "Assumption-based estimate"
    assert assumed.json()["scale_reference_feet"] == 3

    manual = client.put(
        f"/api/projects/{project_id}/regions/{wall_region['id']}",
        headers=header,
        json={"manual_value": 88.5},
    )
    assert manual.status_code == 200
    updated_wall = [item for item in manual.json() if item["id"] == wall_region["id"]][0]
    assert updated_wall["measured_value"] == 88.5
    assert updated_wall["measure_source"] == "Manual"

    reloaded = client.get(f"/api/projects/{project_id}", headers=header)
    assert reloaded.json()["scale_method"] == "door_assumption"


def test_design_snapshot_preview_and_client_isolation(client):
    header, project_id = setup_project(client)
    regions = add_region(
        client,
        header,
        project_id,
        "main_wall",
        [
            {"x": 50, "y": 50},
            {"x": 300, "y": 50},
            {"x": 300, "y": 250},
            {"x": 50, "y": 250},
        ],
        "Wall",
    )
    wall_id = regions[0]["id"]
    regions = add_region(
        client,
        header,
        project_id,
        "window",
        [
            {"x": 80, "y": 80},
            {"x": 140, "y": 80},
            {"x": 140, "y": 140},
            {"x": 80, "y": 140},
        ],
        "Window",
    )
    paint = client.get("/api/materials", params={"category": "paint"}).json()[0]

    created = client.post(
        f"/api/projects/{project_id}/designs",
        headers=header,
        json={"name": "Warm walls"},
    )
    assert created.status_code == 201
    design_id = created.json()["id"]

    saved = client.put(
        f"/api/projects/{project_id}/designs/{design_id}/assignments",
        headers=header,
        json={"assignments": [{"region_id": wall_id, "material_id": paint["id"]}]},
    )
    assert saved.status_code == 200
    snapshot_rate = saved.json()["assignments"][0]["material_rate"]

    client.put(f"/api/materials/{paint['id']}", json={"material_rate": snapshot_rate + 25})
    again = client.get(f"/api/projects/{project_id}/designs", headers=header)
    assert again.json()[0]["assignments"][0]["material_rate"] == snapshot_rate

    preview = client.post(
        f"/api/projects/{project_id}/designs/{design_id}/redesign",
        headers=header,
    )
    assert preview.status_code == 200
    assert preview.json()["has_preview"] is True

    before = client.get(f"/api/projects/{project_id}/image", headers=header)
    after = client.get(
        f"/api/projects/{project_id}/designs/{design_id}/preview",
        headers=header,
    )
    assert after.status_code == 200
    before_image = Image.open(io.BytesIO(before.content)).convert("RGB")
    after_image = Image.open(io.BytesIO(after.content)).convert("RGB")
    assert before_image.size == after_image.size
    # A pixel inside the wall should change. A pixel outside, and the window, should not.
    assert before_image.getpixel((200, 180)) != after_image.getpixel((200, 180))
    assert before_image.getpixel((10, 10)) == after_image.getpixel((10, 10))
    assert before_image.getpixel((100, 100)) == after_image.getpixel((100, 100))

    copied = client.post(
        f"/api/projects/{project_id}/designs",
        headers=header,
        json={"name": "Copy", "copy_from_id": design_id},
    )
    assert copied.status_code == 201
    assert copied.json()["assignments"][0]["material_id"] == paint["id"]

    switched = client.put(
        f"/api/projects/{project_id}/designs/{design_id}/activate",
        headers=header,
    )
    assert switched.status_code == 200
    reopened = client.get(f"/api/projects/{project_id}", headers=header)
    assert reopened.json()["active_design_id"] == design_id

    stranger = headers()
    assert client.get(f"/api/projects/{project_id}/designs", headers=stranger).status_code == 404
    assert client.get(f"/api/projects/{project_id}/measurements", headers=stranger).status_code == 404
