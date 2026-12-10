"""Astral Age Sprint: One Minute of Star Magic — make.fun entry (program/v1).

Writes one 1024x1024 PNG to /output/entry.png (falls back to ./output/
only if /output is not writable, e.g. local testing outside the sandbox).

The brief asks for an 80s New Age space-magic fantasy pilot clip; the
graded artifact per the resolution Gate is a single image (PNG/JPEG,
<=1 MiB, <=1024x1024), so the program paints the pilot's key frame:
nebula skies, a synth-wave sun, chrome geometry, glowing sigils, and the
hooded traveller who opens the story. Everything is drawn by code
(Pillow only, no assets, no network); the random seed is fixed, so two
runs produce byte-identical output.

Determinism note: fixed seed 20261211 — re-running main.py must reproduce
the exact bytes of OUTPUT.png (sha256 7e9277ce…).
"""

import math
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

W = H = 1024
SEED = 20261211

OUT_NAME = "entry.png"


def out_dir():
    try:
        os.makedirs("/output", exist_ok=True)
        return "/output"
    except OSError:
        local = os.path.join(os.getcwd(), "output")
        os.makedirs(local, exist_ok=True)
        return local


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def sky_gradient():
    """Deep-space vertical gradient: indigo -> violet -> magenta -> near-black."""
    stops = [
        (0.00, (10, 4, 34)),
        (0.38, (46, 12, 84)),
        (0.62, (110, 22, 104)),
        (0.82, (52, 14, 66)),
        (1.00, (6, 5, 22)),
    ]
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        t = y / (H - 1)
        for i in range(len(stops) - 1):
            t0, c0 = stops[i]
            t1, c1 = stops[i + 1]
            if t0 <= t <= t1:
                col = lerp(c0, c1, (t - t0) / (t1 - t0))
                break
        else:
            col = stops[-1][1]
        for x in range(W):
            px[x, y] = col
    return img


def nebula(rng):
    """Soft coloured clouds on a transparent layer, heavily blurred."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    palette = [
        (255, 64, 170, 46),
        (64, 200, 255, 40),
        (170, 80, 255, 42),
        (255, 120, 80, 30),
    ]
    for _ in range(46):
        cx = rng.randint(-80, W + 80)
        cy = rng.randint(0, int(H * 0.75))
        rx = rng.randint(90, 260)
        ry = rng.randint(50, 150)
        col = palette[rng.randrange(len(palette))]
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col)
    return layer.filter(ImageFilter.GaussianBlur(55))


def stars(rng):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for _ in range(420):
        x = rng.randint(0, W - 1)
        y = rng.randint(0, int(H * 0.85))
        r = rng.choice([1, 1, 1, 2, 2, 3])
        a = rng.randint(120, 255)
        col = rng.choice(
            [(255, 255, 255, a), (190, 230, 255, a), (255, 220, 240, a)]
        )
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)
        if r == 3:  # sparkle cross
            d.line([x - 7, y, x + 7, y], fill=(255, 255, 255, 180), width=1)
            d.line([x, y - 7, x, y + 7], fill=(255, 255, 255, 180), width=1)
    return layer


def synthwave_sun(base):
    """Striped setting sun, orange -> pink, low on the horizon."""
    cx, cy, r = W // 2, 640, 200
    sun = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(sun)
    for i in range(r):
        t = i / r
        col = lerp((255, 214, 90), (255, 60, 140), t)
        d.ellipse(
            [cx - r + i, cy - r + i, cx + r - i, cy + r - i],
            outline=col + (255,),
            width=2,
        )
    # horizontal slits, widening toward the bottom (classic synthwave)
    y = cy + 10
    gap = 4
    while y < cy + r:
        d.rectangle([cx - r, y, cx + r, y + gap], fill=(0, 0, 0, 0))
        # punch slits by drawing sky-coloured bars: use the base sky colour
        # sampled at that row instead of transparency (sun is opaque)
        d.rectangle([cx - r, y, cx + r, y + gap], fill=(10, 4, 34, 255))
        y += gap + 16
        gap += 3
    glow = sun.filter(ImageFilter.GaussianBlur(18))
    base.alpha_composite(glow)
    base.alpha_composite(sun)
    return base


def chrome_ring(base):
    """A tilted chrome torus floating upper-right, with a bright rim."""
    cx, cy = 770, 250
    rx, ry = 190, 62
    ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ring)
    for i, col in enumerate(
        [(210, 220, 235), (160, 170, 195), (110, 120, 150), (70, 78, 105)]
    ):
        w = 26 - i * 6
        d.ellipse(
            [cx - rx, cy - ry, cx + rx, cy + ry],
            outline=col + (255,),
            width=w,
        )
    # bright highlight arc, upper-left of the ring
    d.arc(
        [cx - rx, cy - ry, cx + rx, cy + ry],
        start=150,
        end=300,
        fill=(255, 255, 255, 235),
        width=7,
    )
    glow = ring.filter(ImageFilter.GaussianBlur(6))
    base.alpha_composite(glow)
    base.alpha_composite(ring)
    return base


def chrome_pyramid(base, apex, size, tilt):
    """A floating chrome tetrahedron: three shaded facets."""
    ax, ay = apex
    p1 = (ax, ay)
    p2 = (ax - size, ay + int(size * 0.9))
    p3 = (ax + size, ay + int(size * 0.9))
    d = ImageDraw.Draw(base)
    mid = ((p2[0] + p3[0]) // 2, (p2[1] + p3[1]) // 2)
    d.polygon([p1, p2, mid], fill=(225, 232, 245, 255))  # lit facet
    d.polygon([p1, mid, p3], fill=(120, 130, 160, 255))  # shaded facet
    d.polygon([p2, p3, mid], fill=(70, 78, 105, 255))  # dark base facet
    d.line([p1, p2, p3, p1], fill=(255, 255, 255, 160), width=2)
    return base


def sigils(base):
    """Glowing concentric sigil rings + runes, centred above the traveller."""
    cx, cy = W // 2, 430
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cyan = (80, 240, 255, 255)
    pink = (255, 110, 210, 255)
    for r, col, w in [(150, cyan, 3), (118, pink, 2), (86, cyan, 2), (54, pink, 3)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=w)
    # rune ticks around the outer ring
    for k in range(24):
        a = math.radians(k * 15)
        x1 = cx + int(150 * math.cos(a))
        y1 = cy + int(150 * math.sin(a))
        x2 = cx + int(166 * math.cos(a))
        y2 = cy + int(166 * math.sin(a))
        d.line([x1, y1, x2, y2], fill=cyan, width=3)
    # inner star: two overlapping triangles
    for sgn in (1, -1):
        pts = []
        for k in range(3):
            a = math.radians(-90 + sgn * k * 120)
            pts.append((cx + int(54 * math.cos(a)), cy + int(54 * math.sin(a))))
        d.polygon(pts, outline=pink, width=2)
    glow = layer.filter(ImageFilter.GaussianBlur(7))
    base.alpha_composite(glow)
    base.alpha_composite(layer)
    return base


def traveller(base):
    """The hooded traveller, backlit silhouette on the ridge, staff in hand."""
    d = ImageDraw.Draw(base)
    cx = W // 2
    ground_y = 872
    black = (5, 4, 14, 255)
    # cloak: wide trapezoid with a curved hem
    cloak = [
        (cx - 26, 742),
        (cx + 26, 742),
        (cx + 78, ground_y),
        (cx - 78, ground_y),
    ]
    d.polygon(cloak, fill=black)
    # hood: circle + pointed tip
    d.ellipse([cx - 30, 700, cx + 30, 756], fill=black)
    d.polygon([(cx - 18, 706), (cx + 4, 668), (cx + 26, 710)], fill=black)
    # face shadow: a sliver of starlight inside the hood
    d.ellipse([cx - 12, 716, cx + 12, 740], fill=(30, 24, 60, 255))
    # staff, right hand, topped by a glowing orb
    d.line([(cx + 84, ground_y), (cx + 96, 660)], fill=black, width=7)
    orb = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(orb)
    od.ellipse([cx + 78, 636, cx + 114, 672], fill=(140, 250, 255, 255))
    glow = orb.filter(ImageFilter.GaussianBlur(14))
    base.alpha_composite(glow)
    base.alpha_composite(orb)
    # cyan rim light along the cloak's left edge
    d.line([(cx - 26, 742), (cx - 78, ground_y)], fill=(90, 230, 255, 255), width=3)
    d.arc(
        [cx - 30, 700, cx + 30, 756],
        start=110,
        end=250,
        fill=(90, 230, 255, 255),
        width=3,
    )
    return base


def ridge(base):
    """Dark foreground ridge + a thin reflective horizon strip."""
    d = ImageDraw.Draw(base)
    d.polygon(
        [(0, 900), (240, 852), (430, 884), (620, 856), (820, 890), (W, 868),
         (W, H), (0, H)],
        fill=(6, 5, 16, 255),
    )
    # horizon glow line
    d.line([(0, 868), (W, 868)], fill=(255, 90, 160, 120), width=2)
    return base


def main():
    rng = random.Random(SEED)
    img = sky_gradient().convert("RGBA")
    img.alpha_composite(nebula(rng))
    img.alpha_composite(stars(rng))
    img = synthwave_sun(img)
    img = chrome_ring(img)
    img = chrome_pyramid(img, (210, 330), 74, 0)
    img = chrome_pyramid(img, (880, 560), 46, 0)
    img = sigils(img)
    img = ridge(img)
    img = traveller(img)
    out = os.path.join(out_dir(), OUT_NAME)
    img.convert("RGB").save(out, format="PNG", optimize=True)
    print(out)


if __name__ == "__main__":
    main()
