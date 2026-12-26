"""
Polished ~90s product demo: one screen at a time, visible mouse, real UI moments.

Backend :8001 + frontend :5174 must be running.
Output: documentation/demo-recording/full-project-demo.webm
"""

from __future__ import annotations

from pathlib import Path

from playwright.sync_api import sync_playwright

OUT_DIR = Path(__file__).resolve().parent
OUT_VIDEO = OUT_DIR / "full-project-demo.webm"
# Use API+static on 8001 when Vite is not running; else http://localhost:5174
BASE = "http://127.0.0.1:8001"
SAMPLE_CLIENT_ID = "00000000-0000-4000-8000-000000000001"
SAMPLE_PROJECT_ID = "11111111-1111-4111-8111-111111111111"

STEP_TITLE = {
    1: "1. Upload a photo",
    2: "2. Mark regions",
    3: "3. Set the scale",
    4: "4. Choose materials",
    5: "5. Preview the redesign",
    6: "6. Cost estimate",
}


def wait(page, sec: float) -> None:
    page.wait_for_timeout(int(sec * 1000))


def smooth_drag(page, x0: float, y0: float, x1: float, y1: float, steps: int = 30) -> None:
    page.mouse.move(x0, y0)
    page.mouse.down()
    for i in range(1, steps + 1):
        t = i / steps
        page.mouse.move(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
        page.wait_for_timeout(25)
    page.mouse.up()


def go_step(page, step: int) -> None:
    page.locator('nav[aria-label="Project steps"]').locator("button").nth(step - 1).click()
    page.locator("h2.panel-title", has_text=STEP_TITLE[step]).wait_for(state="visible", timeout=20_000)
    wait(page, 0.6)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, slow_mo=40)
        context = browser.new_context(
            viewport={"width": 1536, "height": 900},
            record_video_dir=str(OUT_DIR),
            record_video_size={"width": 1536, "height": 900},
        )
        context.add_init_script(
            f"""
            localStorage.setItem("exteriorPlannerClientId", "{SAMPLE_CLIENT_ID}");
            localStorage.setItem("exteriorPlannerOwnClientId", "{SAMPLE_CLIENT_ID}");
            """
        )
        page = context.new_page()
        video = page.video
        page.on("dialog", lambda dialog: dialog.accept())

        page.goto(BASE)
        page.wait_for_selector("text=Your projects", timeout=30_000)
        wait(page, 2.0)
        page.get_by_role("button", name="Open sample house").click()
        page.wait_for_url(f"**/projects/{SAMPLE_PROJECT_ID}", timeout=45_000)
        page.wait_for_selector('nav[aria-label="Project steps"]', timeout=45_000)
        wait(page, 1.0)

        go_step(page, 1)
        wait(page, 2.5)

        # —— Regions: outlines + list ——
        go_step(page, 2)
        page.get_by_role("button", name="Fit photo").click()
        wait(page, 1.0)
        for label in ("Front wall", "Left window", "Right window", "Front door"):
            page.locator("button", has_text=label).first.click()
            wait(page, 1.2)
        wait(page, 1.5)

        # —— Scale ——
        go_step(page, 3)
        wait(page, 3.0)

        # —— Materials ——
        go_step(page, 4)
        page.get_by_text("Assign materials to your regions").scroll_into_view_if_needed()
        wait(page, 1.5)
        page.evaluate("window.scrollBy(0, 280)")
        wait(page, 2.5)

        # —— Preview slider (hero) ——
        go_step(page, 5)
        slider = page.locator('input[type="range"]').first
        slider.wait_for(state="visible", timeout=15_000)
        sbox = slider.bounding_box()
        if sbox:
            mid_y = sbox["y"] + sbox["height"] / 2
            left_x = sbox["x"] + sbox["width"] * 0.15
            right_x = sbox["x"] + sbox["width"] * 0.85
            smooth_drag(page, right_x, mid_y, left_x, mid_y, 40)
            wait(page, 1.2)
            smooth_drag(page, left_x, mid_y, right_x, mid_y, 40)
            wait(page, 1.2)
            smooth_drag(page, right_x, mid_y, left_x, mid_y, 35)
        wait(page, 2.5)

        # —— Estimate ——
        go_step(page, 6)
        page.wait_for_selector("text=₹", timeout=30_000)
        page.get_by_text("Grand total", exact=False).first.scroll_into_view_if_needed()
        wait(page, 3.5)
        page.get_by_role("button", name="Download PDF").hover()
        wait(page, 2.0)

        page.screenshot(path=str(OUT_DIR / "full-demo-final.png"), full_page=False)

        page.close()
        if video:
            video.save_as(str(OUT_VIDEO))
        context.close()
        browser.close()
        print("Saved", OUT_VIDEO)


if __name__ == "__main__":
    main()