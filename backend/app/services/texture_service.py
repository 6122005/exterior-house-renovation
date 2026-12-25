from pathlib import Path

import numpy as np
from PIL import Image

from app.config import Settings


def texture_dir(settings: Settings) -> Path:
    folder = settings.data_dir / "textures"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _save(path: Path, pixels: np.ndarray) -> None:
    Image.fromarray(pixels.astype(np.uint8), "RGB").save(path, format="PNG")


def ensure_textures(settings: Settings) -> None:
    """Draw tileable textures in code so the preview does not need stock photos."""
    folder = texture_dir(settings)
    makers = {
        "stone": _stone,
        "tiles": _tiles,
        "stucco": _stucco,
        "panels": _panels,
    }
    for key, maker in makers.items():
        path = folder / f"{key}.png"
        if not path.exists():
            _save(path, maker())


def load_texture(settings: Settings, key: str) -> np.ndarray:
    ensure_textures(settings)
    path = texture_dir(settings) / f"{key}.png"
    image = Image.open(path).convert("RGB")
    return np.asarray(image)


def _stone() -> np.ndarray:
    rng = np.random.default_rng(11)
    pixels = np.zeros((128, 128, 3), dtype=np.uint8)
    pixels[:] = (150, 132, 110)
    for _ in range(40):
        x = int(rng.integers(0, 110))
        y = int(rng.integers(0, 110))
        w = int(rng.integers(12, 28))
        h = int(rng.integers(10, 22))
        shade = int(rng.integers(110, 180))
        pixels[y : y + h, x : x + w] = (shade, shade - 12, shade - 24)
    return pixels


def _tiles() -> np.ndarray:
    pixels = np.zeros((128, 128, 3), dtype=np.uint8)
    pixels[:] = (214, 206, 196)
    pixels[::32, :] = (120, 112, 104)
    pixels[:, ::32] = (120, 112, 104)
    pixels[1:31, 1:31] = (226, 218, 208)
    return pixels


def _stucco() -> np.ndarray:
    rng = np.random.default_rng(4)
    noise = rng.integers(150, 190, size=(128, 128, 1), dtype=np.uint8)
    return np.repeat(noise, 3, axis=2)


def _panels() -> np.ndarray:
    pixels = np.zeros((128, 128, 3), dtype=np.uint8)
    pixels[:] = (176, 122, 78)
    pixels[:, ::16] = (120, 78, 48)
    pixels[:, 1::16] = (196, 142, 92)
    return pixels
