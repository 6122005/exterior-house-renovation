import io
from uuid import uuid4

import numpy as np
import pytest
from PIL import Image
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


@pytest.fixture()
def client(tmp_path):
    settings = Settings(data_dir=tmp_path, seed_sample_project=False)
    application = create_app(settings)
    with TestClient(application) as test_client:
        yield test_client


def headers(client_id=None):
    return {"X-Client-Id": client_id or str(uuid4())}


def sharp_image(width=800, height=600, seed=1):
    rng = np.random.default_rng(seed)
    pixels = rng.integers(50, 190, size=(height, width, 3), dtype=np.uint8)
    pixels[80:400, 80:500] = (170, 150, 120)
    pixels[140:300, 160:280] = (30, 70, 130)
    return pixels


def encode_image(pixels, fmt="JPEG", exif=None):
    image = Image.fromarray(pixels, "RGB")
    buffer = io.BytesIO()
    save_kwargs = {"format": fmt}
    if fmt == "JPEG":
        save_kwargs["quality"] = 95
    if exif is not None:
        save_kwargs["exif"] = exif
    image.save(buffer, **save_kwargs)
    return buffer.getvalue()


def upload(client, project_id, header, pixels, name="house.jpg", fmt="JPEG", exif=None):
    payload = encode_image(pixels, fmt=fmt, exif=exif)
    return client.post(
        f"/api/projects/{project_id}/image",
        headers=header,
        files={"file": (name, payload, "image/jpeg" if fmt == "JPEG" else "image/png")},
    )
