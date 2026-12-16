"""Build the compact AlphaWink mark and its browser fallbacks with ImageMagick 7."""

import re
import struct
import subprocess
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
BRAND = ElementTree.parse(ROOT / "assets/brand.svg")
CSS = (ROOT / "assets/site.css").read_text(encoding="utf-8")


def color(name):
    return re.search(rf"--{name}:\s*(#[0-9a-fA-F]{{6}});", CSS)[1]


def icon_svg(touch=False):
    # The retained strokes already share a 64-unit origin before the W's translation.
    a, slash = (
        group[0].get("d")
        for group in BRAND.getroot()
        if "brand-retained" in group.get("class", "").split()
    )
    # iOS applies its own mask. Give the opaque square extra space around the mark.
    inset = 6 if touch else 0
    size = 64 + inset * 2
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}">
  <rect width="{size}" height="{size}" rx="{0 if touch else 7}" fill="{color("paper")}"/>
  <g transform="translate({inset} {inset})">
    <path fill="{color("ink")}" fill-rule="evenodd" d="{a}"/>
    <path fill="{color("spark")}" d="{slash}"/>
  </g>
</svg>
"""


def render(svg, size):
    return subprocess.check_output(
        [
            "magick",
            "-background",
            "none",
            "-size",
            "1152x1152",
            "svg:-",
            "-resize",
            f"{size}x{size}",
            "-strip",
            "PNG32:-",
        ],
        input=svg.encode(),
    )


def ico(images):
    # Keep the PNG data intact for each embedded resolution.
    directory = struct.pack("<HHH", 0, 1, len(images))
    offset = 6 + 16 * len(images)
    for size, data in images.items():
        directory += struct.pack("<BBBBHHII", size, size, 0, 0, 1, 32, len(data), offset)
        offset += len(data)
    return directory + b"".join(images.values())


if __name__ == "__main__":
    svg = icon_svg()
    sizes = {size: render(svg, size) for size in (16, 32, 48, 96)}
    touch = render(icon_svg(touch=True), 180)
    (ROOT / "favicon.svg").write_text(svg, encoding="utf-8")
    for size in (32, 96):
        (ROOT / f"favicon-{size}x{size}.png").write_bytes(sizes[size])
    (ROOT / "favicon.ico").write_bytes(ico({size: sizes[size] for size in (16, 32, 48)}))
    (ROOT / "apple-touch-icon.png").write_bytes(touch)
