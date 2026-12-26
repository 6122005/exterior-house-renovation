"""
Record a ~1–2 minute full product walkthrough using the seeded sample house.

Requires: pip install playwright && playwright install chromium
Backend :8001 + frontend :5174 running.

Output: documentation/demo-recording/full-project-demo.webm
"""

from __future__ import annotations

import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = Path(__file__).resolve().parent
OUT_VIDEO = OUT_DIR / "full-project-demo.webm"
BASE = "http://localhost:5174"

SAMPLE_CLIENT_ID = "00000000-0000-4000-8000-000000000001"
SAMPLE_PROJECT_ID = "11111111-1111-4111-8111-111111111111"


def pause(page, seconds: float = 1.2) -> None:
    page.wait_for_timeout(int(seconds * 1000))


def go_step(page, step_id: int) -> None:
    nav = page.locator('nav[aria-label="Project steps"]')
    nav.locator("button").nth(step_id - 1).click()
    pause(page, 0.8)


def continue_if_enabled(page) -> None:
    btn = page.get_by_role("button", name="Continue").first
    try:
        btn.wait_for(state="visible", timeout=5_000)
        if btn.is_enabled():
            btn.click()
            pause(page, 1.0)
    except Exception:
        pass


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 1400, "height": 900},
            record_video_dir=str(OUT_DIR),
            record_video_size={"width": 1400, "height": 900},
        )
        context.add_init_script(
            f"""
            localStorage.setItem("exteriorPlannerClientId", "{SAMPLE_CLIENT_ID}");
            localStorage.setItem("exteriorPlannerOwnClientId", "{SAMPLE_CLIENT_ID}");
            """
        )
        page = context.new_page()
        video = page.video

        page.goto(BASE)
        pause(page, 1.2)
        page.get_by_role("button", name="Open sample house").click()
        page.wait_for_timeout(800)
        if "/projects/" not in page.url:
            page.goto(f"{BASE}/projects/{SAMPLE_PROJECT_ID}")
        page.wait_for_selector("text=Exterior Planner", timeout=30_000)
        pause(page, 1.5)

        # Step 2 — regions (pre-marked sample)
        go_step(page, 2)
        pause(page, 2.5)

        go_step(page, 3)
        pause(page, 2.0)
        page.evaluate("window.scrollTo(0, 0)")
        pause(page, 1.0)

        continue_if_enabled(page)

        go_step(page, 4)
        pause(page, 2.5)
        continue_if_enabled(page)

        go_step(page, 5)
        pause(page, 1.0)
        slider = page.locator('input[type="range"]').first
        if slider.count():
            box = slider.bounding_box()
            if box:
                page.mouse.move(box["x"] + box["width"] * 0.2, box["y"] + box["height"] / 2)
                page.mouse.down()
                page.mouse.move(box["x"] + box["width"] * 0.8, box["y"] + box["height"] / 2)
                page.mouse.up()
        pause(page, 2.5)
        continue_if_enabled(page)

        # Step 6 — estimate
        go_step(page, 6)
        pause(page, 2.0)
        calc = page.get_by_role("button", name="Calculate estimate")
        if calc.count() and not calc.first.is_disabled():
            calc.first.click()
            page.wait_for_selector("text=₹", timeout=60_000)
        pause(page, 2.5)
        continue_if_enabled(page)

        go_step(page, 7)
        pause(page, 2.0)
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        pause(page, 2.0)

        page.screenshot(path=str(OUT_DIR / "full-demo-final.png"), full_page=True)

        if video:
            video.save_as(str(OUT_VIDEO))
            print("Video:", OUT_VIDEO)
        context.close()
        browser.close()


if __name__ == "__main__":
    main()