"""Create a simple house photo for manual testing. Run with the backend venv."""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

WIDTH = 1280
HEIGHT = 960


def main():
    image = Image.new("RGB", (WIDTH, HEIGHT), (135, 176, 214))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 620, WIDTH, HEIGHT), fill=(92, 122, 74))
    draw.polygon([(180, 280), (640, 80), (1100, 280)], fill=(122, 62, 42))
    draw.rectangle((220, 280, 1060, 700), fill=(214, 196, 164))
    for y in range(300, 680, 28):
        draw.line((220, y, 1060, y), fill=(196, 176, 146), width=2)
    draw.rectangle((560, 430, 720, 700), fill=(92, 54, 36))
    draw.rectangle((300, 360, 460, 500), fill=(70, 110, 150))
    draw.rectangle((820, 360, 980, 500), fill=(70, 110, 150))
    draw.rectangle((300, 360, 460, 500), outline=(40, 40, 40), width=4)
    draw.rectangle((820, 360, 980, 500), outline=(40, 40, 40), width=4)
    draw.line((300, 430, 460, 430), fill=(40, 40, 40), width=3)
    draw.line((820, 430, 980, 430), fill=(40, 40, 40), width=3)

    pixels = np.asarray(image).astype(np.int16)
    noise = np.random.default_rng(7).integers(-10, 11, size=pixels.shape)
    pixels = np.clip(pixels + noise, 0, 255).astype(np.uint8)
    output = Path(__file__).with_name("facade.jpg")
    Image.fromarray(pixels, "RGB").save(output, format="JPEG", quality=90)
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
