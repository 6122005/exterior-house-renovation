"""Quantity and cost calculations for a design. All money uses Decimal."""

import math
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from app.constants import REGION_TYPES
from app.errors import AppError
from app.models import Assignment, Design, Project, Region
from app.services.measurement_service import measure_regions, polyline_pixel_length

TWO = Decimal("0.01")
SIX = Decimal("0.000001")
MONEY = Decimal("0.01")


def _d(value: float | int | Decimal | None) -> Decimal:
    if value is None:
        return Decimal("0")
    return Decimal(str(value))


def validate_rates(
    *,
    material_rate: float | None = None,
    labour_rate: float | None = None,
    coverage: float | None = None,
    wastage: float | None = None,
    coats: int | None = None,
) -> None:
    if material_rate is not None and material_rate < 0:
        raise AppError("Material rate cannot be negative.")
    if labour_rate is not None and labour_rate < 0:
        raise AppError("Labour rate cannot be negative.")
    if coverage is not None and coverage <= 0:
        raise AppError("Coverage must be greater than zero.")
    if wastage is not None and wastage < 0:
        raise AppError("Wastage cannot be negative.")
    if coats is not None and coats <= 0:
        raise AppError("Coats must be greater than zero.")


def paint_litres(area: Decimal, coats: int, coverage: Decimal, wastage: Decimal) -> Decimal:
    if area <= 0 or coverage <= 0:
        return Decimal("0.00")
    litres = area * _d(coats) / coverage * (Decimal("1") + wastage)
    return litres.quantize(TWO, rounding=ROUND_HALF_UP)


def tile_count(area: Decimal, tile_area: Decimal, wastage: Decimal) -> int:
    if area <= 0 or tile_area <= 0:
        return 0
    raw = (area / tile_area * (Decimal("1") + wastage)).quantize(SIX, rounding=ROUND_HALF_UP)
    return int(math.ceil(float(raw)))


def area_with_wastage(area: Decimal, wastage: Decimal) -> Decimal:
    return (area * (Decimal("1") + wastage)).quantize(TWO, rounding=ROUND_HALF_UP)


def length_with_wastage(length: Decimal, wastage: Decimal) -> Decimal:
    return (length * (Decimal("1") + wastage)).quantize(TWO, rounding=ROUND_HALF_UP)


def quantity_for_assignment(
    assignment: Assignment,
    net_area: Decimal | None,
    net_length: Decimal | None,
) -> tuple[Decimal, str]:
    """Return purchase quantity and its unit label."""
    wastage = _d(assignment.wastage)
    category = assignment.category
    unit = assignment.unit

    if category == "paint":
        area = net_area or Decimal("0")
        return paint_litres(area, assignment.coats, _d(assignment.coverage), wastage), "litre"

    if category == "tiles":
        area = net_area or Decimal("0")
        tile_area = _d(assignment.tile_area) or Decimal("1")
        return _d(tile_count(area, tile_area, wastage)), "tile"

    if category in {"cladding", "texture", "panels"}:
        return area_with_wastage(net_area or Decimal("0"), wastage), unit

    if category == "railing":
        return length_with_wastage(net_length or Decimal("0"), wastage), unit

    area = net_area or Decimal("0")
    return area_with_wastage(area, wastage), unit


def material_cost(assignment: Assignment, quantity: Decimal, net_area: Decimal | None) -> Decimal:
    rate = _d(assignment.material_rate)
    if assignment.category == "tiles":
        tile_area = _d(assignment.tile_area) or Decimal("1")
        cost = quantity * tile_area * rate
    else:
        cost = quantity * rate
    return cost.quantize(MONEY, rounding=ROUND_HALF_UP)


def labour_cost(assignment: Assignment, net_area: Decimal | None, net_length: Decimal | None) -> Decimal:
    rate = _d(assignment.labour_rate)
    if assignment.unit == "running ft" or assignment.category == "railing":
        base = net_length or Decimal("0")
    else:
        base = net_area or Decimal("0")
    return (base * rate).quantize(MONEY, rounding=ROUND_HALF_UP)


def _measurement_map(project: Project, regions: list[Region]) -> dict[str, dict]:
    measured = measure_regions(project, regions)
    return {item["region_id"]: item for item in measured}


def build_estimate(project: Project, design: Design, regions: list[Region]) -> dict[str, Any]:
    if not design.assignments:
        raise AppError("Assign at least one material before estimating cost.")
    if not project.scale_feet_per_pixel and not any(region.manual_value for region in regions):
        raise AppError("Set a scale or enter manual measurements before estimating cost.")

    measurements = _measurement_map(project, regions)
    region_by_id = {region.id: region for region in regions}
    lines = []
    category_totals: dict[str, Decimal] = {
        "paint": Decimal("0"),
        "cladding": Decimal("0"),
        "tiles": Decimal("0"),
        "texture": Decimal("0"),
        "panels": Decimal("0"),
        "railing": Decimal("0"),
    }
    grand_material = Decimal("0")
    grand_labour = Decimal("0")

    for assignment in design.assignments:
        region = region_by_id.get(assignment.region_id)
        if region is None:
            continue
        info = REGION_TYPES[region.region_type]
        measure = measurements.get(region.id, {})
        net_area = _d(measure.get("value")) if info["kind"] == "polygon" and measure.get("value") else None
        net_length = None
        if info["kind"] == "polyline":
            if measure.get("value") is not None:
                net_length = _d(measure["value"])
            elif project.scale_feet_per_pixel:
                pixels = polyline_pixel_length(region.points)
                net_length = _d(pixels * float(project.scale_feet_per_pixel)).quantize(TWO)

        if info["kind"] == "polygon" and (net_area is None or net_area <= 0):
            continue
        if info["kind"] == "polyline" and (net_length is None or net_length <= 0):
            continue

        quantity, quantity_unit = quantity_for_assignment(assignment, net_area, net_length)
        mat = material_cost(assignment, quantity, net_area)
        lab = labour_cost(assignment, net_area, net_length)
        line_total = (mat + lab).quantize(MONEY)

        lines.append(
            {
                "region_id": region.id,
                "region_label": region.label,
                "region_type": region.region_type,
                "material_name": assignment.material_name,
                "category": assignment.category,
                "measurement_value": float(net_area or net_length or 0),
                "measurement_unit": measure.get("unit") or ("sq ft" if info["kind"] == "polygon" else "running ft"),
                "measurement_source": measure.get("source"),
                "quantity": float(quantity),
                "quantity_unit": quantity_unit,
                "material_rate": assignment.material_rate,
                "labour_rate": assignment.labour_rate,
                "coverage": assignment.coverage,
                "wastage": assignment.wastage,
                "coats": assignment.coats,
                "tile_area": assignment.tile_area,
                "material_cost": float(mat),
                "labour_cost": float(lab),
                "line_total": float(line_total),
            }
        )
        if assignment.category in category_totals:
            category_totals[assignment.category] += line_total
        grand_material += mat
        grand_labour += lab

    if not lines:
        raise AppError("No measurable regions have materials assigned.")

    grand_total = (grand_material + grand_labour).quantize(MONEY)
    return {
        "design_id": design.id,
        "design_name": design.name,
        "rate_note": "Demo rates in INR, not market quotations.",
        "currency": "INR",
        "lines": lines,
        "by_category": [
            {
                "category": key,
                "total": float(category_totals[key]),
            }
            for key in sorted(category_totals)
            if category_totals[key] > 0
        ],
        "material_total": float(grand_material.quantize(MONEY)),
        "labour_total": float(grand_labour.quantize(MONEY)),
        "grand_total": float(grand_total),
    }