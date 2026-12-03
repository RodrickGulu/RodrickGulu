import io
import os
from playwright.sync_api import sync_playwright
from PIL import Image

URL = "https://gulu-portfolio.vercel.app"   # or http://localhost:3000
VIEW_W, VIEW_H = 1280, 720
OUT_W = 800
STEP = 80              # pixels per frame while scrolling down
UP_STEP = 320          # faster scroll back up
FRAME_MS = 70
UP_FRAME_MS = 40
PAUSE_MS = 1500
LIGHT_SCROLL = False   # True = also scroll down through the light version

os.makedirs("assets", exist_ok=True)
frames = []            # list of (image, duration_ms)


def snap(page, duration):
    img = Image.open(io.BytesIO(page.screenshot())).convert("RGB")
    img = img.resize((OUT_W, int(VIEW_H * OUT_W / VIEW_W)), Image.LANCZOS)
    frames.append((img, duration))


def scroll_to(page, y):
    page.evaluate(f"window.scrollTo(0, {y})")
    page.wait_for_timeout(150)


with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": VIEW_W, "height": VIEW_H}, color_scheme="dark")
    page.goto(URL, wait_until="networkidle")
    page.wait_for_timeout(2000)

    page.evaluate("document.querySelectorAll('.reveal').forEach(e => e.classList.add('visible'))")
    page.wait_for_timeout(800)

    page.screenshot(path="assets/portfolio-full.png", full_page=True)
    total = page.evaluate("document.documentElement.scrollHeight")
    max_y = max(total - VIEW_H, 0)

    # 1. Scroll down in dark mode
    y = 0
    scroll_to(page, y)
    snap(page, PAUSE_MS)
    while y < max_y:
        y = min(y + STEP, max_y)
        scroll_to(page, y)
        snap(page, FRAME_MS)
    snap(page, 800)

    # 2. Scroll back up to the top
    while y > 0:
        y = max(y - UP_STEP, 0)
        scroll_to(page, y)
        snap(page, UP_FRAME_MS)

    # 3. Click the theme toggle (dark -> light)
    page.get_by_role("button", name="Switch to light mode").click()
    page.wait_for_timeout(700)   # let the colour transition finish
    snap(page, 150)
    snap(page, 150)

    # 4. Optionally scroll through the light version
    if LIGHT_SCROLL:
        while y < max_y:
            y = min(y + STEP, max_y)
            scroll_to(page, y)
            snap(page, FRAME_MS)
    snap(page, PAUSE_MS)

    # Light-mode full-page screenshot (optional extra)
    page.evaluate("window.scrollTo(0, 0)")
    page.screenshot(path="assets/portfolio-full-light.png", full_page=True)

    browser.close()

imgs = [f[0] for f in frames]
durations = [f[1] for f in frames]
imgs[0].save(
    "assets/portfolio-scroll.gif",
    save_all=True,
    append_images=imgs[1:],
    duration=durations,
    loop=0,
    optimize=True,
)

size_mb = os.path.getsize("assets/portfolio-scroll.gif") / 1_000_000
print(f"{len(imgs)} frames, {size_mb:.1f} MB")