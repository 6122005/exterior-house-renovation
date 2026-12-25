import numpy as np

from app.services.mask_service import net_pixel_counts, rasterize_polygon


def _points(pairs):
    return [{"x": x, "y": y} for x, y in pairs]


def test_later_surface_wins_and_openings_are_removed():
    width, height = 200, 200
    wall = [(10, 10), (190, 10), (190, 190), (10, 190)]
    balcony = [(20, 20), (80, 20), (80, 80), (20, 80)]
    window = [(120, 40), (160, 40), (160, 100), (120, 100)]
    regions = [
        {"id": "wall", "region_type": "main_wall", "points": _points(wall), "sort_order": 1},
        {"id": "balcony", "region_type": "balcony", "points": _points(balcony), "sort_order": 2},
        {"id": "window", "region_type": "window", "points": _points(window), "sort_order": 3},
        {
            "id": "rail",
            "region_type": "railing",
            "points": _points([(10, 10), (100, 12)]),
            "sort_order": 4,
        },
    ]

    counts = net_pixel_counts(width, height, regions)
    wall_mask = rasterize_polygon(width, height, wall) > 0
    balcony_mask = rasterize_polygon(width, height, balcony) > 0
    window_mask = rasterize_polygon(width, height, window) > 0

    assert counts["rail"] is None
    assert counts["window"] is None
    # The balcony was drawn later, so it keeps its own pixels.
    assert counts["balcony"] == int(np.count_nonzero(balcony_mask))
    expected_wall = wall_mask & ~balcony_mask & ~window_mask
    assert counts["wall"] == int(np.count_nonzero(expected_wall))
    # No pixel is counted twice, and the window is not counted at all.
    assert counts["wall"] + counts["balcony"] == int(
        np.count_nonzero((wall_mask | balcony_mask) & ~window_mask)
    )
    assert counts["wall"] < int(np.count_nonzero(wall_mask))


def test_a_later_wall_takes_overlap_from_an_earlier_wall():
    width, height = 120, 120
    first = [(0, 0), (100, 0), (100, 100), (0, 100)]
    second = [(50, 50), (110, 50), (110, 110), (50, 110)]
    counts = net_pixel_counts(
        width,
        height,
        [
            {"id": "first", "region_type": "main_wall", "points": _points(first), "sort_order": 1},
            {"id": "second", "region_type": "parapet", "points": _points(second), "sort_order": 2},
        ],
    )
    first_mask = rasterize_polygon(width, height, first) > 0
    second_mask = rasterize_polygon(width, height, second) > 0
    assert counts["second"] == int(np.count_nonzero(second_mask))
    assert counts["first"] == int(np.count_nonzero(first_mask & ~second_mask))
