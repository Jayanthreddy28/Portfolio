"""Export the public site, optionally changing the introduction or project order."""

import argparse
import html
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "tools" / "out"
RESUME = "Panta-Jayanth-Reddy-Resume.pdf"
# Never include unrelated local files, Python tools or private PDFs in an export.
FILES = (
    ".nojekyll",
    "index.html",
    "styles.css",
    "script.js",
    "icon.svg",
    RESUME,
    "fonts/dm-sans.woff2",
    "fonts/dm-sans-LICENSE.txt",
    "images/landscape.svg",
    "images/fraud.svg",
    "images/cars.svg",
    "images/meals.svg",
    "images/pizza.svg",
)


def render(intro=None, first=None):
    """Use the published page as the template so edits have one source of truth."""
    page = (ROOT / "index.html").read_text(encoding="utf-8")
    if intro is not None:
        start, marker, rest = page.partition('<p class="intro-copy">')
        if not marker or "</p>" not in rest:
            raise ValueError("Introduction not found")
        page = start + marker + html.escape(intro) + "</p>" + rest.split("</p>", 1)[1]
    if first:
        # Each card travels with its image, accessible label and detail text.
        pattern = re.compile(r"<article>.*?</article>", re.DOTALL)
        cards = pattern.findall(page)
        featured = [card for card in cards if f'src="images/{first}.svg"' in card]
        if len(featured) != 1:
            raise ValueError(f"Expected one project with cover {first}.svg")
        ordered = iter(featured + [card for card in cards if card not in featured])
        page = pattern.sub(lambda _: next(ordered), page)
    return page


def export(destination, intro=None, first=None):
    page = render(intro, first)
    for name in FILES:
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if name == "index.html":
            target.write_text(page, encoding="utf-8")
        else:
            shutil.copyfile(ROOT / name, target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--intro", help="Replace the introduction in the export")
    parser.add_argument("--first", choices=["fraud", "cars", "meals", "pizza"])
    args = parser.parse_args()
    export(OUT / "site", args.intro, args.first)
    print(OUT / "site" / "index.html")
