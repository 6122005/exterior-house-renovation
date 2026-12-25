import cv2
import numpy as np
from PIL import Image

from app.config import Settings
from app.constants import REGION_TYPES
from app.services.mask_service import opening_mask, surface_masks
from app.services.texture_service import load_texture


def _hex_to_bgr(color_hex: str) -> tuple[int, int, int]:
    value = color_hex.lstrip("#")
    red = int(value[0:2], 16)
    green = int(value[2:4], 16)
    blue = int(value[4:6], 16)
    return blue, green, red


def _tile(texture: np.ndarray, height: int, width: int) -> np.ndarray:
    tile_h, tile_w = texture.shape[:2]
    repeats_y = height // tile_h + 1
    repeats_x = width // tile_w + 1
    tiled = np.tile(texture, (repeats_y, repeats_x, 1))
    return tiled[:height, :width]


def _luminance_blend(original: np.ndarray, painted: np.ndarray) -> np.ndarray:
    """Keep the photo's light and shadow, and take colour from the material."""
    original_y = cv2.cvtColor(original, cv2.COLOR_BGR2GRAY).astype(np.float32)
    painted_y = cv2.cvtColor(painted, cv2.COLOR_BGR2GRAY).astype(np.float32)
    ratio = original_y / np.maximum(painted_y, 1.0)
    blended = painted.astype(np.float32) * ratio[:, :, None]
    return np.clip(blended, 0, 255).astype(np.uint8)


def _feather(mask: np.ndarray) -> np.ndarray:
    soft = cv2.GaussianBlur(mask, (5, 5), 0)
    return soft.astype(np.float32) / 255.0


def _paint_mask(canvas: np.ndarray, original: np.ndarray, painted: np.ndarray, mask: np.ndarray) -> None:
    blended = _luminance_blend(original, painted)
    alpha = _feather(mask)[:, :, None]
    canvas[:] = (blended.astype(np.float32) * alpha + canvas.astype(np.float32) * (1 - alpha)).astype(np.uint8)


def render_preview(
    settings: Settings,
    processed_path: str,
    width: int,
    height: int,
    regions: list[dict],
    assignments: dict[str, dict],
    output_path: str,
) -> None:
    original_rgb = np.asarray(Image.open(processed_path).convert("RGB"))
    original = cv2.cvtColor(original_rgb, cv2.COLOR_RGB2BGR)
    canvas = original.copy()
    masks = surface_masks(width, height, regions)
    holes = opening_mask(width, height, regions)

    for region in sorted(regions, key=lambda item: (item["sort_order"], item["id"])):
        assignment = assignments.get(region["id"])
        if assignment is None:
            continue
        info = REGION_TYPES[region["region_type"]]
        if info["opening"]:
            continue

        if assignment["preview_kind"] == "texture" and assignment.get("texture_key"):
            texture = load_texture(settings, assignment["texture_key"])
            texture_bgr = cv2.cvtColor(_tile(texture, height, width), cv2.COLOR_RGB2BGR)
            painted = texture_bgr
        else:
            painted = np.zeros_like(original)
            painted[:] = _hex_to_bgr(assignment["color_hex"])

        if info["kind"] == "polygon":
            mask = masks.get(region["id"])
            if mask is None:
                continue
        else:
            mask = np.zeros((height, width), dtype=np.uint8)
            points = np.round(
                np.array([[point["x"], point["y"]] for point in region["points"]], dtype=np.float32)
            ).astype(np.int32)
            thickness = 10 if region["region_type"] == "railing" else 6
            cv2.polylines(mask, [points], False, 255, thickness)
            mask[holes > 0] = 0

        _paint_mask(canvas, original, painted, mask)

    preview = cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB)
    Image.fromarray(preview, "RGB").save(output_path, format="PNG")
