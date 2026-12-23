"""Exercise navigation, project dialogs, downloads and the JavaScript fallback."""

from design import RESUME, ROOT
from package import standalone
from review import check_layout, local_browser


def interactions(page):
    check_layout(page)
    with page.expect_download() as download:
        page.locator(".resume").click()
    assert download.value.path().read_bytes() == (ROOT / RESUME).read_bytes()
    assert page.locator('a[href^="tel:"]').count() == 0
    assert page.locator('a[href^="mailto:"]').count() > 0
    page.locator(".button").click()
    assert page.evaluate("location.hash") == "#projects"
    cards = page.locator("article").all()
    assert cards, "No project cards"
    for i, card in enumerate(cards):
        card.locator("summary").click()
        modal = page.locator("dialog")
        assert modal.is_visible()
        assert (
            page.locator("#dialog-title").text_content()
            == card.locator("h3").text_content()
        )
        assert modal.evaluate("d => d.scrollWidth <= d.clientWidth")
        if i % 2:
            page.keyboard.press("Escape")
        else:
            modal.locator("button").click()
        assert modal.is_hidden()
    for link in page.locator("nav a").all():
        link.click()
        assert page.evaluate("location.hash") == link.get_attribute("href")
    page.locator("footer>a").click()
    assert page.evaluate("window.scrollY") == 0


if __name__ == "__main__":
    with local_browser() as (browser, url):
        for width in (1366, 375):
            page = browser.new_page(
                viewport={"width": width, "height": 740}, reduced_motion="reduce"
            )
            errors = []
            page.on("pageerror", lambda err, log=errors: log.append(str(err)))
            if width == 375:
                page.set_content(standalone())
            else:
                page.goto(url)
            interactions(page)
            assert not errors, errors
            print(f"Passed interactions at {width}px")
            page.close()
        page = browser.new_page(java_script_enabled=False)
        page.goto(url)
        page.locator("summary").first.click()
        assert page.locator("details .notes").first.is_visible()
        print("Passed without JavaScript")
