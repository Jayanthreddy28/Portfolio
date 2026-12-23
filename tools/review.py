"""Test responsive layouts and capture full-page screenshots with Chromium."""

import shutil
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from design import OUT, export
from playwright.sync_api import sync_playwright

SIZES = [(1440, 950), (1280, 800), (1024, 768), (768, 1024), (390, 844), (320, 700)]


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@contextmanager
def local_browser():
    """Serve only the exported site on a free loopback port for this run."""
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        export(Path(tmp))
        handler = partial(Handler, directory=tmp)
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
                try:
                    yield browser, f"http://127.0.0.1:{server.server_port}/"
                finally:
                    browser.close()
            finally:
                server.shutdown()
                thread.join()


def check_layout(page):
    page.evaluate("document.fonts.ready")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (
        "Page overflows"
    )
    assert page.locator("h1").count() == 1
    assert page.evaluate(
        """[...document.querySelectorAll('a[href^="#"]')].every(a=>a.hash && document.getElementById(a.hash.slice(1)))"""
    ), "Broken section link"
    assert page.evaluate(
        "[...document.images].every(i=>i.complete && i.naturalWidth>0)"
    ), "Broken image"
    assert page.evaluate(
        """[...document.fonts].some(f => f.family.includes('DM Sans') && f.status === 'loaded')"""
    ), "Font did not load"


def capture(browser, url, width, height):
    page = browser.new_page(
        viewport={"width": width, "height": height}, reduced_motion="reduce"
    )
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("requestfailed", lambda req: errors.append(req.url))
    page.goto(url)
    check_layout(page)
    assert not errors, errors
    OUT.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=OUT / f"portfolio-{width}.png", full_page=True)
    page.close()
    print(f"Passed layout at {width} × {height}")


if __name__ == "__main__":
    with local_browser() as (browser, url):
        for width, height in SIZES:
            capture(browser, url, width, height)
