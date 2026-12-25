from tests.conftest import headers, sharp_image, upload


def setup_estimable_project(client):
    header = headers()
    created = client.post("/api/projects", headers=header, json={"name": "Phase 3"})
    project_id = created.json()["id"]
    assert upload(client, project_id, header, sharp_image()).status_code == 200
    client.post(
        f"/api/projects/{project_id}/regions",
        headers=header,
        json={
            "region_type": "main_wall",
            "label": "Wall",
            "points": [
                {"x": 40, "y": 40},
                {"x": 240, "y": 40},
                {"x": 240, "y": 140},
                {"x": 40, "y": 140},
            ],
        },
    )
    client.put(
        f"/api/projects/{project_id}/scale",
        headers=header,
        json={
            "method": "reference",
            "real_length_feet": 10,
            "points": [{"x": 10, "y": 10}, {"x": 110, "y": 10}],
        },
    )
    return header, project_id


def test_estimate_pdf_and_client_isolation(client):
    header, project_id = setup_estimable_project(client)
    regions = client.get(f"/api/projects/{project_id}/regions", headers=header).json()
    wall_id = regions[0]["id"]
    paint = client.get("/api/materials", params={"category": "paint"}).json()[0]
    created = client.post(
        f"/api/projects/{project_id}/designs",
        headers=header,
        json={"name": "Paint option"},
    )
    design_id = created.json()["id"]
    client.put(
        f"/api/projects/{project_id}/designs/{design_id}/assignments",
        headers=header,
        json={"assignments": [{"region_id": wall_id, "material_id": paint["id"]}]},
    )
    estimate = client.post(
        f"/api/projects/{project_id}/designs/{design_id}/estimate",
        headers=header,
    )
    assert estimate.status_code == 200
    body = estimate.json()
    assert body["grand_total"] > 0
    assert body["lines"]
    assert "Demo rates" in body["rate_note"]

    rerate = client.put(
        f"/api/projects/{project_id}/designs/{design_id}/assignment-rates",
        headers=header,
        json={"updates": [{"region_id": wall_id, "material_rate": 360}]},
    )
    assert rerate.status_code == 200
    assert rerate.json()["lines"][0]["material_rate"] == 360

    reloaded = client.get(
        f"/api/projects/{project_id}/designs/{design_id}/estimate",
        headers=header,
    )
    assert reloaded.status_code == 200
    assert reloaded.json()["grand_total"] == rerate.json()["grand_total"]

    report = client.get(
        f"/api/projects/{project_id}/designs/{design_id}/report",
        headers=header,
    )
    assert report.status_code == 200
    assert report.headers["content-type"] == "application/pdf"
    assert report.content[:4] == b"%PDF"
    assert len(report.content) > 1500

    stranger = headers()
    assert client.post(
        f"/api/projects/{project_id}/designs/{design_id}/estimate", headers=stranger
    ).status_code == 404