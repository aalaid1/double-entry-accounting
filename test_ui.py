from http.server import ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright

from server import Handler
server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
Thread(target=server.serve_forever, daemon=True).start()

with sync_playwright() as runtime:
    browser = runtime.chromium.launch(executable_path=__import__("os").getenv("CHROMIUM", "/usr/bin/chromium"))
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(f"http://127.0.0.1:{server.server_port}/")
    page.wait_for_selector('strong')
    for width in [360, 1280]:
        page.set_viewport_size({"width": width, "height": 800})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    query = page.locator
    page.set_viewport_size({"width": 360, "height": 800})
    assert query("#table").evaluate("el => el.scrollWidth <= el.parentElement.clientWidth")
    query("[name=day]").fill("2025-07-01")
    query("[name=memo]").fill("Proof")
    query("[name=amount]").fill("0.10")
    query("#entry button").click()
    page.wait_for_function("document.querySelector('strong').textContent==='184.60'")
    query("#view").select_option("Ledger")
    query("#account").select_option("Service fees")
    assert "-0.10" in query("table").inner_text()
    query("#view").select_option("Trial balance")
    assert "2860.35" in query("table").inner_text()
    query("#view").select_option("Journal")
    page.get_by_role("button", name="Remove Proof on 2025-07-01").click()
    page.wait_for_function("document.querySelector('strong').textContent==='184.50'")
    assert "Proof" not in query("table").inner_text()
    assert not errors, errors
    browser.close()
    print('Browser scenario passed')
