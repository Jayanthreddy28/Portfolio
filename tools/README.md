# Portfolio development tools

The public site runs directly from the static files. These seven Python scripts are optional. They use the files at the repository root and save generated files under `tools/out/`, which Git ignores. They do not update GitHub Pages.

## Setup

Run these commands in the repository root. Python 3.12 and Chromium were used for testing. The layout, packaging and SVG tools need only the Python standard library.

```bash
python -m venv tools/.venv
source tools/.venv/bin/activate
python -m pip install -r tools/requirements.txt
python -m playwright install chromium
```

On Windows PowerShell, activate the environment with `tools\.venv\Scripts\Activate.ps1`. If a browser called `chromium` is already on your path, you can skip the last command.

## Commands

| Command | Result |
| --- | --- |
| `python tools/design.py` | Exports a copy of the site to `tools/out/site/`. Use `--first cars` or `--intro "New introduction"` to try a different layout or bio. |
| `python tools/vectors.py` | Builds the wireframe and project graphics under `tools/out/images/`. Uses the published car plot unless a CSV is provided. |
| `python tools/check.py` | Tests navigation, the résumé download, project dialogs, the standalone page and the fallback when JavaScript is disabled. |
| `python tools/review.py` | Checks six widths from 320px to 1440px and saves full-page screenshots. |
| `python tools/preview.py` | Renders `Preview.png` with desktop and mobile views and `Project.png` with the car project dialog. |
| `python tools/package.py` | Creates `Jayanth-Portfolio.html` with embedded assets and `Portfolio-site.zip` with the public files. |
| `python tools/privacy.py /path/to/Resume.pdf` | Creates a review copy of the original résumé with the phone number removed. Requires PyMuPDF. |

The browser tools use Playwright. They start a temporary server on a free loopback port and close it when finished. Run them with normal Python settings so the test assertions are active.

## Updating the site

Edit the root HTML, CSS and JavaScript files directly. The published HTML is the template for `design.py`. Each command reads the repository files independently. To keep a generated change, inspect the output and copy just the desired file back to the site. When adding a public asset, include its path in `FILES` in `design.py` for the exports and tests.

To regenerate the car chart, pass the original 205-row dataset with `enginesize` and `price` columns. The model score displayed on the cover comes from the original notebook.

```bash
python tools/vectors.py --cars /path/to/CarPrice_Assignment.csv
```

Keep the original résumé and project data outside the repository. The PDF tool expects the exact contact row, location and layout in the original single-page Canva résumé. It checks the page text and PDF objects and removes metadata. Review the resulting file before sharing it. A changed template needs a separate review.

GitHub Pages serves the root of the `gh-pages` branch. Keep the Python tools on `main` and publish only the static files when updating the site.
