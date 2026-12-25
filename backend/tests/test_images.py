import io

import cv2
import numpy as np
from PIL import Image

from tests.conftest import encode_image, headers, sharp_image, upload


def create_project(client, header):
    response = client.post("/api/projects", headers=header, json={"name": "Photo test"})
    assert response.status_code == 201
    return response.json()["id"]


def test_valid_jpeg_and_png_are_saved(client):
    header = headers()
    project_id = create_project(client, header)
    jpeg = upload(client, project_id, header, sharp_image())
    assert jpeg.status_code == 200
    body = jpeg.json()
    assert body["project"]["has_image"] is True
    assert body["project"]["image_width"] == 800
    assert body["project"]["image_height"] == 600
    assert body["resized"] is False

    processed = client.get(f"/api/projects/{project_id}/image", headers=header)
    assert processed.status_code == 200
    assert processed.content.startswith(b"\x89PNG")
    with Image.open(io.BytesIO(processed.content)) as image:
        assert image.size == (800, 600)

    original_bytes = encode_image(sharp_image(seed=2), fmt="PNG")
    replaced = client.post(
        f"/api/projects/{project_id}/image",
        headers=header,
        files={"file": ("house.png", original_bytes, "image/png")},
    )
    assert replaced.status_code == 200
    original = client.get(
        f"/api/projects/{project_id}/image?kind=original", headers=header
    )
    assert original.content == original_bytes


def test_large_photo_is_resized_and_original_is_kept(client):
    header = headers()
    project_id = create_project(client, header)
    pixels = sharp_image(width=3000, height=1800, seed=3)
    payload = encode_image(pixels, fmt="JPEG")
    response = client.post(
        f"/api/projects/{project_id}/image",
        headers=header,
        files={"file": ("wide.jpg", payload, "image/jpeg")},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["resized"] is True
    assert body["project"]["image_width"] == 2000
    assert body["project"]["image_height"] == 1200
    original = client.get(
        f"/api/projects/{project_id}/image?kind=original", headers=header
    )
    assert original.content == payload


def test_exif_rotation_is_applied_to_the_working_copy(client):
    header = headers()
    project_id = create_project(client, header)
    pixels = sharp_image(width=900, height=1400, seed=4)
    image = Image.fromarray(pixels, "RGB")
    exif = Image.Exif()
    exif[274] = 6
    response = upload(client, project_id, header, pixels, exif=exif)
    assert response.status_code == 200, response.text
    project = response.json()["project"]
    # Orientation 6 swaps the stored 900×1400 picture when it is shown upright.
    assert (project["image_width"], project["image_height"]) != (900, 1400)
    assert sorted((project["image_width"], project["image_height"])) == [900, 1400]


def test_invalid_uploads_are_rejected(client):
    header = headers()
    project_id = create_project(client, header)

    def post_file(name, content, content_type="application/octet-stream"):
        return client.post(
            f"/api/projects/{project_id}/image",
            headers=header,
            files={"file": (name, content, content_type)},
        )

    too_small = post_file("tiny.jpg", encode_image(sharp_image(320, 240)), "image/jpeg")
    assert too_small.status_code == 400
    assert "too small" in too_small.json()["detail"]

    dark = post_file("dark.jpg", encode_image(np.full((600, 800, 3), 8, dtype=np.uint8)), "image/jpeg")
    assert dark.status_code == 400
    assert "too dark" in dark.json()["detail"]

    bright = post_file(
        "bright.jpg",
        encode_image(np.full((600, 800, 3), 250, dtype=np.uint8)),
        "image/jpeg",
    )
    assert bright.status_code == 400
    assert "too bright" in bright.json()["detail"]

    gradient = np.linspace(80, 140, 600 * 800, dtype=np.float32).reshape(600, 800)
    blurry_pixels = np.dstack([gradient, gradient, gradient]).astype(np.uint8)
    blurry = post_file("blur.jpg", encode_image(blurry_pixels), "image/jpeg")
    assert blurry.status_code == 400
    assert "too blurry" in blurry.json()["detail"]

    smeared = sharp_image()
    smeared = cv2.GaussianBlur(smeared, (0, 0), 30)
    smeared_response = post_file("smeared.jpg", encode_image(smeared), "image/jpeg")
    assert smeared_response.status_code == 400
    assert "too blurry" in smeared_response.json()["detail"]

    not_image = post_file("notes.jpg", b"this is not a photo", "image/jpeg")
    assert not_image.status_code == 400
    assert "not a valid" in not_image.json()["detail"]

    wrong_type = post_file("house.gif", encode_image(sharp_image(), fmt="PNG"), "image/gif")
    assert wrong_type.status_code == 400
    assert "JPG or PNG" in wrong_type.json()["detail"]

    empty = post_file("house.jpg", b"", "image/jpeg")
    assert empty.status_code == 400

    too_big = post_file("huge.jpg", b"x" * (10 * 1024 * 1024 + 1), "image/jpeg")
    assert too_big.status_code == 400
    assert "10 MB" in too_big.json()["detail"]

    # The failed uploads must not replace a missing photo or clear a later success.
    assert client.get(f"/api/projects/{project_id}/image", headers=header).status_code == 404


def test_other_client_cannot_read_or_replace_the_photo(client):
    owner = headers()
    stranger = headers()
    project_id = create_project(client, owner)
    assert upload(client, project_id, owner, sharp_image()).status_code == 200
    assert client.get(f"/api/projects/{project_id}/image", headers=stranger).status_code == 404
    stolen = upload(client, project_id, stranger, sharp_image(seed=9))
    assert stolen.status_code == 404
    # Owner's photo is unchanged.
    assert client.get(f"/api/projects/{project_id}", headers=owner).json()["image_width"] == 800
