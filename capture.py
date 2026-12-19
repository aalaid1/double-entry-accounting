import os
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright

if Path("server.py").exists():
    from server import Handler
else:
    Handler = SimpleHTTPRequestHandler

with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server, sync_playwright() as runtime:
    Thread(target=server.serve_forever, daemon=True).start()
    browser = runtime.chromium.launch(executable_path=os.getenv("CHROMIUM", "/usr/bin/chromium"))
    page = browser.new_page()
    page.goto(f"http://127.0.0.1:{server.server_port}/", wait_until="networkidle")
    assert page.locator("h1").count() == 1
    assert page.evaluate("""[...document.querySelectorAll('input,select,textarea,progress')].every(
        el => el.labels?.length || el.hasAttribute('aria-label'))""")
    assert page.evaluate("[...document.images].every(img => img.alt && img.naturalWidth)")
    page.keyboard.press("Tab")
    assert page.evaluate("document.activeElement !== document.body")
    Path("docs").mkdir(exist_ok=True)
    for name, width, height in [("desktop", 1360, 960), ("mobile", 390, 844)]:
        page.set_viewport_size({"width": width, "height": height})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.screenshot(path=f"docs/{name}.png", full_page=True)
    browser.close()
    server.shutdown()
