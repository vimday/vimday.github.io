"""Draw the home page's line engraving as a resolution-independent SVG."""

from math import cos, sin, tau


def contour(layer, segments=16):
    # Each ring shares two harmonics. Their relative phase creates the folds.
    step = tau / segments

    def sample(t):
        x = 350 + 245 * cos(t) + layer * 64 * cos(2 * t + 0.5)
        y = 230 + 103 * sin(t) + layer * 84 * sin(2 * t + 0.4) + 24 * sin(2 * t)
        dx = -245 * sin(t) - layer * 128 * sin(2 * t + 0.5)
        dy = 103 * cos(t) + layer * 168 * cos(2 * t + 0.4) + 48 * cos(2 * t)
        return x, y, dx * step / 3, dy * step / 3

    # Mirror each incoming tangent with SVG's smooth cubic command.
    x, y, dx, dy = sample(0)
    path = f"M{x:.1f} {y:.1f}C{x + dx:.1f} {y + dy:.1f}"
    for i in range(1, segments + 1):
        x, y, dx, dy = sample(i * step)
        path += (" " if i == 1 else "S") + f"{x - dx:.1f} {y - dy:.1f} {x:.1f} {y:.1f}"
    return path + "Z"


def engraving():
    paths = "\n".join(f'    <path d="{contour(i / 16)}"/>' for i in range(-16, 17))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="40 -15 620 455">
  <g transform="rotate(-19 350 230)" stroke="#15304a" stroke-width="1.7" fill="none">
{paths}
  </g>
</svg>
"""
