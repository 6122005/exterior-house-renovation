from decimal import Decimal

from app.models import Assignment, Design, Project, Region
from app.services.estimation_service import (
    build_estimate,
    labour_cost,
    material_cost,
    paint_litres,
    tile_count,
)
from app.services.measurement_service import apply_reference_scale, measure_regions


def test_paint_quantity_matches_spec():
    litres = paint_litres(Decimal("200"), 2, Decimal("100"), Decimal("0.10"))
    assert litres == Decimal("4.40")


def test_tile_quantity_matches_spec():
    assert tile_count(Decimal("100"), Decimal("4"), Decimal("0.10")) == 28


def test_simple_cost_example():
    assignment = Assignment(
        material_rate=200,
        labour_rate=30,
        coverage=1,
        wastage=0,
        coats=1,
        category="cladding",
        unit="sq ft",
        tile_area=None,
    )
    quantity = Decimal("10")
    net_area = Decimal("100")
    assert material_cost(assignment, quantity, net_area) == Decimal("2000.00")
    assert labour_cost(assignment, net_area, None) == Decimal("3000.00")
    assert material_cost(assignment, quantity, net_area) + labour_cost(assignment, net_area, None) == Decimal(
        "5000.00"
    )


def test_net_wall_area_openings_subtracted():
    project = Project(
        id="p",
        client_id="c",
        name="Wall math",
        image_width=30,
        image_height=15,
        scale_feet_per_pixel=1.0,
        scale_method="reference",
    )
    regions = [
        Region(
            id="wall",
            project_id="p",
            region_type="main_wall",
            label="Wall",
            # Corners chosen so rasterized pixels match 20×10 − 20 − 21 sq ft at scale 1.
            points=[
                {"x": 0, "y": 0},
                {"x": 19, "y": 0},
                {"x": 19, "y": 9},
                {"x": 0, "y": 9},
            ],
            sort_order=1,
            confirmed=True,
        ),
        Region(
            id="window",
            project_id="p",
            region_type="window",
            label="Window",
            points=[
                {"x": 2, "y": 2},
                {"x": 5, "y": 2},
                {"x": 5, "y": 6},
                {"x": 2, "y": 6},
            ],
            sort_order=2,
            confirmed=True,
        ),
        Region(
            id="door",
            project_id="p",
            region_type="door",
            label="Door",
            points=[
                {"x": 8, "y": 1},
                {"x": 10, "y": 1},
                {"x": 10, "y": 7},
                {"x": 8, "y": 7},
            ],
            sort_order=3,
            confirmed=True,
        ),
    ]
    apply_reference_scale(
        project,
        [{"x": 0, "y": 0}, {"x": 20, "y": 0}],
        20,
    )
    measured = [item for item in measure_regions(project, regions) if item["region_id"] == "wall"][0]
    assert measured["value"] == 159.0


def test_build_estimate_uses_assignment_snapshots():
    project = Project(
        id="p2",
        client_id="c",
        name="Estimate",
        image_width=30,
        image_height=15,
        scale_feet_per_pixel=1.0,
        scale_method="reference",
    )
    design = Design(id="d1", project_id="p2", name="A")
    regions = [
        Region(
            id="wall",
            project_id="p2",
            region_type="main_wall",
            label="Front wall",
            points=[{"x": 0, "y": 0}, {"x": 10, "y": 0}, {"x": 10, "y": 10}, {"x": 0, "y": 10}],
            sort_order=1,
            manual_value=200,
        )
    ]
    design.assignments = [
        Assignment(
            region_id="wall",
            material_id="m1",
            material_name="Paint",
            category="paint",
            unit="litre",
            material_rate=350,
            labour_rate=20,
            coverage=100,
            wastage=0.10,
            coats=2,
            tile_area=None,
            preview_kind="color",
            color_hex="#000000",
            texture_key=None,
        )
    ]
    result = build_estimate(project, design, regions)
    line = result["lines"][0]
    assert line["quantity"] == 4.4
    assert line["material_cost"] == 1540.0
    assert line["labour_cost"] == 4000.0