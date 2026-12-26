"""Draw how to mark wall, then windows, then door on the sample facade."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FACADE = ROOT / "facade.jpg"
OUT = Path(__file__).resolve().parents[1] / "documentation" / "images"
OUT.mkdir(parents=True, exist_ok=True)

WALL = [(220, 280), (1060, 280), (1060, 700), (220, 700)]
WIN_L = [(300, 360), (460, 360), (460, 500), (300, 500)]
WIN_R = [(820, 360), (980, 360), (980, 500), (820, 500)]
DOOR = [(560, 430), (720, 430), (720, 700), (560, 700)]


def polygon(draw, points, outline, width=4, fill=None):
    draw.polygon(points, outline=outline, fill=fill, width=width)


def save_step(name, title, draws):
    img = Image.open(FACADE).convert("RGB")
    layer = ImageDraw.Draw(img)
    for fn in draws:
        fn(layer)
    banner_h = 56
    banner = Image.new("RGB", (img.width, banner_h), (26, 26, 26))
    bdraw = ImageDraw.Draw(banner)
    try:
        font = ImageFont.truetype("arial.ttf", 28)
    except OSError:
        font = ImageFont.load_default()
    bdraw.text((16, 14), title, fill=(255, 255, 255), font=font)
    combined = Image.new("RGB", (img.width, img.height + banner_h))
    combined.paste(banner, (0, 0))
    combined.paste(img, (0, banner_h))
    path = OUT / name
    combined.save(path, quality=92)
    print("Wrote", path)


def main():
    def wall(d):
        polygon(d, WALL, outline=(34, 197, 94), width=5)

    def windows(d):
        wall(d)
        for pts in (WIN_L, WIN_R):
            polygon(d, pts, outline=(59, 130, 246), width=4)

    def all_regions(d):
        windows(d)
        polygon(d, DOOR, outline=(239, 68, 68), width=4)

    save_step(
        "marking-01-main-wall-only.png",
        "Step A: Main wall only (confirm this first)",
        [wall],
    )
    save_step(
        "marking-02-add-windows.png",
        "Step B: Add Window regions on the photo (openings)",
        [windows],
    )
    save_step(
        "marking-03-add-door.png",
        "Step C: Add Door region — net wall = green minus blue & red",
        [all_regions],
    )

    # One combined legend image
    img = Image.open(FACADE).convert("RGB")
    d = ImageDraw.Draw(img)
    all_regions(d)
    legend = [
        ("Green = Main wall (gets paint & cost)", (34, 197, 94)),
        ("Blue = Windows (holes, no paint)", (59, 130, 246)),
        ("Red = Door (hole, no paint)", (239, 68, 68)),
    ]
    y = 20
    for text, color in legend:
        d.rectangle((20, y, 44, y + 24), fill=color)
        d.text((52, y + 2), text, fill=(255, 255, 255))
        d.rectangle((18, y - 2, 400, y + 28), outline=(0, 0, 0), width=1)
        y += 36
    img.save(OUT / "marking-04-legend-all.png", quality=92)
    print("Wrote", OUT / "marking-04-legend-all.png")


if __name__ == "__main__":
    main()