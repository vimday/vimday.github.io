"""Optional. Render the two link previews from the built homepage with Chrome."""

from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
STYLE = """
body { padding: 0 63px; }
.wrap { margin: 0; }
.bar { height: 160px; }
.bar .brand { width: 258px; }
.bar nav, .bar button, .hero-actions, .film, main > :not(.home-hero), footer { display: none; }
.home-intro { padding: 16px 0 0; grid-template-columns: 1fr 1.1fr; gap: 26px; }
.home-intro h1 { font-size: 77px; }
.hero-copy p { font-size: 23px; max-width: 35ch; margin-top: 32px; }
.hero-copy p:lang(zh-Hans) { max-width: 19em; }
"""

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel="chrome", args=["--allow-file-access-from-files"])
    for locale, folder in (("en", ""), ("zh", "zh")):
        page = browser.new_page(viewport={"width": 1200, "height": 630}, reduced_motion="reduce")
        page.goto((ROOT / folder / "index.html").as_uri())
        page.add_style_tag(content=STYLE)
        page.evaluate("document.fonts.ready")
        page.locator(".engraving img").evaluate("img => img.decode()")
        page.screenshot(path=ROOT / "assets" / f"share-{locale}.png")
        page.close()
    browser.close()
