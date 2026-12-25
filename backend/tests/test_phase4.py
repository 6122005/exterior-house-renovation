"""End-to-end flow and deployment helpers."""

from tests.conftest import headers, sharp_image, upload
from tests.test_phase2 import add_region, setup_project


def test_full_workflow_through_pdf_report(client):
    header, project_id = setup_project(client)
    wall = add_region(
        client,
        header,
        project_id,
        "main_wall",
        [{"x": 40, "y": 40}, {"x": 500, "y": 40}, {"x": 500, "y": 320}, {"x": 40, "y": 320}],
        "Wall",
    )
    wall_id = wall[0]["id"]

    scale = client.put(
        f"/api/projects/{project_id}/scale",
        headers=header,
        json={
            "method": "reference",
            "real_length_feet": 30,
            "points": [{"x": 40, "y": 40}, {"x": 500, "y": 40}],
        },
    )
    assert scale.status_code == 200

    paints = client.get("/api/materials", params={"category": "paint"})
    paint_id = paints.json()[0]["id"]
    design = client.post(
        f"/api/projects/{project_id}/designs",
        headers=header,
        json={"name": "E2E"},
    ).json()
    design_id = design["id"]

    saved = client.put(
        f"/api/projects/{project_id}/designs/{design_id}/assignments",
        headers=header,
        json={"assignments": [{"region_id": wall_id, "material_id": paint_id}]},
    )
    assert saved.status_code == 200

    preview = client.post(
        f"/api/projects/{project_id}/designs/{design_id}/redesign",
        headers=header,
    )
    assert preview.status_code == 200
    assert preview.json()["has_preview"] is True
    assert preview.json()["preview_engine"] == "opencv"

    estimate = client.post(
        f"/api/projects/{project_id}/designs/{design_id}/estimate",
        headers=header,
    )
    assert estimate.status_code == 200
    grand = estimate.json()["grand_total"]
    assert grand > 0

    report = client.get(
        f"/api/projects/{project_id}/designs/{design_id}/report",
        headers=header,
    )
    assert report.status_code == 200
    assert report.content[:4] == b"%PDF"
    reloaded = client.get(
        f"/api/projects/{project_id}/designs/{design_id}/estimate",
        headers=header,
    )
    assert reloaded.json()["grand_total"] == grand


def test_health_lists_sample_and_version(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["version"] == "1.0.0"
    assert body["sample_project"]["project_id"]
    assert body["ai_preview_configured"] is False


def test_sample_project_seeds_when_enabled(tmp_path):
    from fastapi.testclient import TestClient

    from app.config import Settings
    from app.main import create_app
    from app.services.sample_project_service import SAMPLE_CLIENT_ID, SAMPLE_PROJECT_ID

    settings = Settings(data_dir=tmp_path / "with_sample", seed_sample_project=True)
    app = create_app(settings)
    with TestClient(app) as test_client:
        listed = test_client.get(
            "/api/projects",
            headers={"X-Client-Id": SAMPLE_CLIENT_ID},
        )
        assert listed.status_code == 200
        ids = [item["id"] for item in listed.json()]
        assert SAMPLE_PROJECT_ID in ids