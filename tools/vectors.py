"""Render the portfolio wireframe and project graphics to tools/out/images."""

import argparse
import csv
import shutil
from math import cos, exp, pi, sin
from pathlib import Path

from design import OUT, ROOT

out = OUT / "images"


def save(file, w, h, svg):
    (out / (file + ".svg")).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">\n'
        + svg
        + "\n</svg>\n",
        encoding="utf-8",
    )


def fmt(x):
    return f"{x:.1f}".removesuffix(".0")


def xy(u, v):
    """Project a rippled surface with four Gaussian peaks into SVG coordinates."""
    x = u + (v - 0.5) * 232
    y = 252 + v * 242 + 16 * sin(u / 100 + v * 5)
    for a, b, w, h, z in [
        (526, 0.365, 142, 0.34, 256),
        (144, 0.81, 180, 0.37, 142),
        (775, 0.95, 140, 0.3, 122),
        (183, -0.01, 150, 0.29, 56),
    ]:
        y -= z * exp(-(((u - a) / w) ** 2) - ((v - b) / h) ** 2)
    return x, y


def pt(t):
    return " ".join(map(fmt, t))


def curve(pts):
    """Convert each Catmull-Rom segment to a cubic Bézier curve."""
    s = "M" + pt(pts[0]) + "C"
    for i in range(len(pts) - 1):
        a, b, c, d = (
            pts[max(i - 1, 0)],
            pts[i],
            pts[i + 1],
            pts[min(i + 2, len(pts) - 1)],
        )
        s += (
            " ".join(
                (
                    pt([b[j] + (c[j] - a[j]) / 6 for j in (0, 1)]),
                    pt([c[j] - (d[j] - b[j]) / 6 for j in (0, 1)]),
                    pt(c),
                )
            )
            + " "
        )
    return s.rstrip()


def landscape():
    mesh = """<defs>
  <linearGradient id="surface" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="60" y2="510">
    <stop stop-color="#98fced"/><stop offset=".35" stop-color="#46dac6"/><stop offset=".69" stop-color="#2b93aa"/><stop offset="1" stop-color="#274576"/>
  </linearGradient>
  <linearGradient id="edge"><stop stop-color="white" stop-opacity="0"/><stop offset=".3" stop-color="white"/><stop offset=".77" stop-color="white"/><stop offset="1" stop-color="white" stop-opacity="0"/></linearGradient>
  <mask id="fade"><rect width="900" height="600" fill="url(#edge)"/></mask>
  <radialGradient id="glow"><stop stop-color="#37b5aa" stop-opacity=".23"/><stop offset="1" stop-color="#1e92ac" stop-opacity="0"/></radialGradient>
  <pattern id="grid" width="62" height="62" patternUnits="userSpaceOnUse"><path d="M0 62V0H62" stroke="#84c3d4" stroke-opacity=".15"/><circle r="1.6" fill="#a9dfed" opacity=".38"/></pattern>
  <radialGradient id="vignette"><stop stop-color="white"/><stop offset="1" stop-opacity="0" stop-color="white"/></radialGradient>
  <mask id="v"><ellipse cx="470" cy="295" rx="430" ry="302" fill="url(#vignette)"/></mask>
</defs>
<rect width="900" height="600" fill="url(#grid)" mask="url(#v)"/>
<ellipse cx="487" cy="208" rx="290" ry="230" fill="url(#glow)"/>
<ellipse cx="301" cy="333" rx="255" ry="171" fill="url(#glow)" opacity=".55"/>
<g mask="url(#fade)" stroke="url(#surface)">\n"""
    for i in range(57):
        v = i / 56
        line = curve([xy(x, v) for x in range(-120, 1021, 30)])
        mesh += f'<path stroke-width="1.15" opacity="{(0.08 + 0.72 * sin(pi * v) ** 1.35):.2f}" d="{line}"/>\n'
    for i in range(-8, 70):
        u = i * 14
        line = curve([xy(u, v / 15) for v in range(16)])
        mesh += f'<path stroke-width=".85" opacity=".38" d="{line}"/>\n'
    mesh += "</g>\n"
    for u, v in [
        (518, 0.375),
        (588, 0.625),
        (350, 0.5),
        (196, 0.75),
        (630, 0.32),
        (476, 0.79),
        (294, 0.20),
        (728, 0.89),
    ]:
        x, y = xy(u, v)
        mesh += f'<g transform="translate({pt((x, y))})"><circle r="12" fill="#70e6dd" opacity=".11"/><circle r="5.5" fill="#6fded8" opacity=".25"/><circle r="2.8" fill="#aefff2"/></g>\n'
    save("landscape", 900, 600, mesh)


def cover(key, label, metric, color, drawing, size=58):
    save(
        key,
        560,
        180,
        f'''<defs>
 <radialGradient id="light" cx="73%" cy="52%" r="55%"><stop stop-color="{color}" stop-opacity=".115"/><stop offset="1" stop-color="{color}" stop-opacity=".01"/></radialGradient>
 <pattern id="grid" width="25" height="25" patternUnits="userSpaceOnUse"><path d="M0 25V0H25" stroke="{color}" stroke-opacity=".15"/></pattern>
 <linearGradient id="fade"><stop stop-color="#000"/><stop offset=".57" stop-color="white"/><stop offset="1" stop-color="#777"/></linearGradient>
 <mask id="mask"><rect width="560" height="180" fill="url(#fade)"/></mask>
 </defs>
 <rect width="560" height="180" fill="#111921"/>
 <rect width="560" height="180" fill="url(#light)"/>
 <rect width="560" height="180" fill="url(#grid)" mask="url(#mask)"/>
 <g font-family="Arial, sans-serif">
 <text x="31" y="65" font-size="14" font-weight="500" letter-spacing="1.7" fill="{color}">{label}</text>
 <text x="28" y="126" font-size="{size}" letter-spacing="-2" fill="#f2f6fa">{metric}</text>
 </g>
 <g color="{color}">{drawing}</g>''',
    )


def fraud():
    ticks = ""
    for i in range(100):
        x = sin(pi * i / 50)
        y = -cos(pi * i / 50)
        ticks += f'<path d="M{pt((x * 54, y * 54))}L{pt((x * 66, y * 66))}" stroke-width="2.25" stroke="currentColor" opacity="{1 if i < 94 else 0.12}"/>'
    cover(
        "fraud",
        "FRAUD RECALL",
        "94%",
        "#6ae1c9",
        f"""
 <g transform="translate(406 90)">
 {ticks}
 <circle r="46" stroke="currentColor" stroke-opacity=".2"/>
 <g stroke="currentColor" stroke-linejoin="round" stroke-linecap="round" stroke-width="2.5">
 <path d="M0-24Q10-17 20-16V-3Q20 13 0 24Q-20 13-20-3V-16Q-10-17 0-24Z" fill="currentColor" fill-opacity=".08"/>
 <path d="m-9-1 6 6L9-7"/>
 </g></g>""",
    )


def cars(source):
    # Keep the original project dataset outside the public repository.
    if source is None:
        shutil.copyfile(ROOT / "images/cars.svg", out / "cars.svg")
        return
    with source.open(encoding="utf-8-sig", newline="") as f:
        records = list(csv.DictReader(f))
    if len(records) != 205:
        raise ValueError("Expected the original 205 car records")
    dots = "".join(
        f'<circle cx="{fmt(251 + int(r["enginesize"]) * 0.739)}" cy="{fmt(151 - float(r["price"]) * 0.0026)}" r="2.8"/>'
        for r in records
    )

    cover(
        "cars",
        "TEST R²",
        "0.862",
        "#8cb9ff",
        f"""
 <path d="M275 24V151H515" stroke="currentColor" stroke-opacity=".45"/>
 <g fill="currentColor" font-family="Arial,sans-serif" font-size="12" text-anchor="end"><text x="268" y="51">$40k</text><text x="268" y="103">$20k</text><text x="268" y="152">$0</text><text x="334" y="168">100</text><text x="408" y="168">200</text><text x="482" y="168">300</text></g><g fill="currentColor" fill-opacity=".68">{dots}</g>""",
    )


def meals():
    cover(
        "meals",
        "RESQMEALS",
        "Food rescue",
        "#9fd3b2",
        """
 <g stroke="currentColor" stroke-width="2" stroke-linecap="round">
 <path d="M311 124H384Q406 124 406 102V81Q406 64 422 64H481" stroke-dasharray="4 6"/>
 <circle cx="311" cy="124" r="9" fill="currentColor" fill-opacity=".2"/>
 <circle cx="311" cy="124" r="3" fill="currentColor"/>
 <circle cx="481" cy="64" r="31" opacity=".24"/><circle cx="481" cy="64" r="46" opacity=".12"/>
 <path d="M481 84Q464 67 464 58a17 17 0 0 1 34 0Q498 67 481 84Z" fill="currentColor" fill-opacity=".2"/><circle cx="481" cy="58" r="6"/>
 </g>""",
        size=46,
    )


def pizza():
    tiles = ""
    for j in range(10):
        for i in range(20):
            tiles += f'<rect x="{298 + i * 11}" y="{36 + j * 11}" width="8" height="8" rx="1.25" fill="currentColor" opacity="{(0.13 + 0.8 * ((21 * i + 17 * j) % 23) / 23):.2f}"/>'
    cover("pizza", "SALES RECORDS", "50,000+", "#b7aff9", tiles)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cars",
        type=Path,
        help="Original CarPrice_Assignment.csv to regenerate the scatter plot",
    )
    args = parser.parse_args()
    out.mkdir(parents=True, exist_ok=True)
    landscape()
    fraud()
    cars(args.cars)
    meals()
    pizza()
    print(f"Saved graphics in {out}")
