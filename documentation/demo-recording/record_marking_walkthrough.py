"""
Record a full Step 2 marking demo (main wall + 2 windows + door) on facade.jpg.

Requires: pip install playwright && playwright install chromium
Backend on :8001 and frontend on :5174 must be running.

Output: documentation/demo-recording/marking-demo.webm
"""

from __future__ import annotations

import json
import time
import uuid
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
FACADE = ROOT / "sample_data" / "facade.jpg"
OUT_DIR = Path(__file__).resolve().parent
OUT_VIDEO = OUT_DIR / "marking-demo.webm"

CLIENT_ID = str(uuid.uuid4())
BASE = "http://localhost:5174"
API = "http://127.0.0.1:8001"

WALL = [(220, 280), (1060, 280), (1060, 700), (220, 700)]
WIN_L = [(300, 360), (460, 360), (460, 500), (300, 500)]
WIN_R = [(820, 360), (980, 360), (980, 500), (820, 500)]
DOOR = [(560, 430), (720, 430), (720, 700), (560, 700)]


def click_image_points(
    page,
    image_points: list[tuple[int, int]],
    image_width: int,
    image_height: int,
) -> None:
    """Click inside .canvas-frame using fit-to-frame offsets (avoids sticky bar mis-clicks)."""
    frame = page.locator(".canvas-frame")
    box = frame.bounding_box()
    if not box:
        raise RuntimeError("canvas-frame not visible")
    scale = min(box["width"] / image_width, box["height"] / image_height)
    ox = (box["width"] - image_width * scale) / 2
    oy = (box["height"] - image_height * scale) / 2
    for ix, iy in image_points:
        frame.click(position={"x": ox + ix * scale, "y": oy + iy * scale}, timeout=10_000)
        time.sleep(0.25)


def main() -> None:
    if not FACADE.is_file():
        raise SystemExit(f"Missing {FACADE}")

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, slow_mo=80)
        context = browser.new_context(
            viewport={"width": 1400, "height": 900},
            record_video_dir=str(OUT_DIR),
            record_video_size={"width": 1400, "height": 900},
        )
        context.add_init_script(
            f"""
            localStorage.setItem("exteriorPlannerClientId", "{CLIENT_ID}");
            localStorage.setItem("exteriorPlannerOwnClientId", "{CLIENT_ID}");
            """
        )
        page = context.new_page()
        video = page.video

        import urllib.request

        page.goto(BASE)
        page.get_by_placeholder("e.g. Front facade renovation").fill("Marking demo (recorded)")
        page.get_by_role("button", name="Create project").click()
        page.wait_for_url("**/projects/**")
        project_id = page.url.rstrip("/").split("/")[-1]

        with open(FACADE, "rb") as fh:
            body = fh.read()
        boundary = f"----demo{uuid.uuid4().hex}"
        payload = (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="file"; filename="facade.jpg"\r\n'
            f"Content-Type: image/jpeg\r\n\r\n"
        ).encode() + body + f"\r\n--{boundary}--\r\n".encode()
        upload_req = urllib.request.Request(
            f"{API}/api/projects/{project_id}/image",
            data=payload,
            headers={
                "X-Client-Id": CLIENT_ID,
                "Content-Type": f"multipart/form-data; boundary={boundary}",
            },
            method="POST",
        )
        with urllib.request.urlopen(upload_req) as resp:
            upload_info = json.loads(resp.read().decode())
        image_width = upload_info["project"]["image_width"]
        image_height = upload_info["project"]["image_height"]

        page.goto(f"{BASE}/projects/{project_id}")
        # App auto-opens the furthest step (step 2 once a photo exists).
        page.wait_for_selector("text=2. Mark regions", timeout=60_000)
        page.locator(".canvas-frame").wait_for(state="visible", timeout=30_000)
        time.sleep(0.5)

        def mark_polygon(region_label: str, points: list[tuple[int, int]]) -> None:
            page.locator("#region-type").select_option(region_label)
            page.get_by_role("button", name="Start marking").click()
            click_image_points(page, points, image_width, image_height)
            page.get_by_role("button", name="Finish region").click()
            page.locator("h3", has_text="Selected region").wait_for(timeout=20_000)
            page.get_by_role("button", name="Confirm outline").click()
            page.locator("text=Confirmed").first.wait_for(timeout=20_000)
            page.get_by_role("button", name="Start marking").wait_for(state="visible", timeout=10_000)
            time.sleep(0.35)

        mark_polygon("main_wall", WALL)
        mark_polygon("window", WIN_L)
        mark_polygon("window", WIN_R)
        mark_polygon("door", DOOR)

        page.wait_for_timeout(800)
        regions = page.locator(".rounded-xl.border").filter(has_text="Main wall")
        page.screenshot(path=str(OUT_DIR / "after-marking.png"), full_page=True)

        req = urllib.request.Request(
            f"{API}/api/projects/{project_id}/regions",
            headers={"X-Client-Id": CLIENT_ID},
        )
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
        summary_path = OUT_DIR / "regions-after-demo.json"
        summary_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
        print("Regions saved to", summary_path)

        if video:
            video.save_as(str(OUT_VIDEO))
            print("Video:", OUT_VIDEO)
        context.close()
        browser.close()


if __name__ == "__main__":
    main()