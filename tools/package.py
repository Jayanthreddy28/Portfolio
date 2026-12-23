"""Create a standalone HTML page and a ZIP of the static website."""

import base64
from zipfile import ZIP_DEFLATED, ZipFile

from design import FILES, OUT, ROOT, render

MIME = {".svg": "image/svg+xml", ".pdf": "application/pdf", ".woff2": "font/woff2"}


def standalone():
    page = render()
    css = (ROOT / "styles.css").read_text(encoding="utf-8")
    js = (ROOT / "script.js").read_text(encoding="utf-8")
    for name in FILES:
        path = ROOT / name
        if path.suffix in MIME:
            encoded = base64.b64encode(path.read_bytes()).decode("ascii")
            url = f"data:{MIME[path.suffix]};base64,{encoded}"
            page = (
                page.replace(f'"{name}"', f'"{url}"')
                if path.suffix != ".pdf"
                else page.replace(f'href="{name}"', f'href="{url}"')
            )
            css = css.replace(f'url("{name}")', f'url("{url}")')
        elif name.endswith("-LICENSE.txt"):
            css += "\n/* " + path.read_text(encoding="utf-8") + " */"
    page = page.replace(
        '<link rel="stylesheet" href="styles.css">', f"<style>\n{css}\n</style>"
    )
    page = page.replace('<script src="script.js" defer></script>', "")
    return page.replace("</body>", f"<script>\n{js}\n</script>\n</body>")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "Jayanth-Portfolio.html").write_text(standalone(), encoding="utf-8")
    archive = OUT / "Portfolio-site.zip"
    with ZipFile(archive, "w", ZIP_DEFLATED) as bundle:
        for name in FILES:
            bundle.write(ROOT / name, name)
    with ZipFile(archive) as bundle:
        if bundle.testzip() is not None:
            raise ValueError("Invalid ZIP")
    print(f"Exported HTML and ZIP to {OUT}")
