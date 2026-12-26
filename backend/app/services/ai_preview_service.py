"""Optional AI preview enhancement. Falls back to the OpenCV overlay when not configured."""

import base64
import logging
from io import BytesIO
from pathlib import Path

import httpx2 as httpx
from PIL import Image

from app.config import Settings

logger = logging.getLogger(__name__)


def maybe_enhance_preview(
    settings: Settings,
    original_path: str,
    overlay_path: str,
    output_path: str,
) -> bool:
    """Return True when an AI provider wrote a new image to output_path."""
    if not settings.ai_preview_configured:
        return False
    try:
        return _http_provider(settings, original_path, overlay_path, output_path)
    except Exception as exc:
        logger.warning("AI preview failed, using OpenCV overlay: %s", exc)
        return False


def _http_provider(
    settings: Settings,
    original_path: str,
    overlay_path: str,
    output_path: str,
) -> bool:
    """POST original + overlay to AI_PREVIEW_URL. Expect JSON {\"image_base64\": \"...\"}."""
    original_b64 = base64.b64encode(Path(original_path).read_bytes()).decode("ascii")
    overlay_b64 = base64.b64encode(Path(overlay_path).read_bytes()).decode("ascii")
    headers = {}
    if settings.ai_preview_api_key:
        headers["Authorization"] = f"Bearer {settings.ai_preview_api_key}"
    payload = {
        "prompt": settings.ai_preview_prompt,
        "original_image_base64": original_b64,
        "overlay_image_base64": overlay_b64,
    }
    with httpx.Client(timeout=settings.ai_preview_timeout_seconds) as client:
        response = client.post(settings.ai_preview_url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()
    raw = data.get("image_base64") or data.get("image")
    if not raw:
        raise ValueError("AI response did not include image_base64.")
    image_bytes = base64.b64decode(raw)
    image = Image.open(BytesIO(image_bytes)).convert("RGB")
    image.save(output_path, format="PNG")
    return True