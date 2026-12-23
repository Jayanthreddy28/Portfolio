"""Render a side-by-side preview and a project dialog screenshot."""

from design import OUT
from review import check_layout, local_browser

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with local_browser() as (browser, url):
        page = browser.new_page(
            viewport={"width": 1746, "height": 920}, reduced_motion="reduce"
        )
        page.set_content(f"""<!doctype html><html><head><style>
          body{{background:#202932;margin:0;display:flex;padding:30px;gap:16px}}
          iframe{{background:#0a0f15;border:1px solid #424b54;border-radius:14px;box-shadow:0 4px 16px #0004}}
          </style></head><body>
          <iframe width="1278" height="858" src="{url}"></iframe>
          <iframe width="388" height="858" src="{url}"></iframe>
          </body></html>""")
        assert len(page.frames) == 3
        for frame in page.frames[1:]:
            check_layout(frame)
        page.screenshot(path=OUT / "Preview.png")
        page.set_viewport_size({"width": 1280, "height": 780})
        page.goto(url)
        page.locator('article:has(img[src="images/cars.svg"]) summary').click()
        page.locator("dialog img").evaluate("img => img.decode()")
        page.screenshot(path=OUT / "Project.png")
        print(f"Saved previews in {OUT}")
