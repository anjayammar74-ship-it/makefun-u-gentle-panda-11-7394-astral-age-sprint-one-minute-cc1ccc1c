#!/usr/bin/env python3
"""Astral Age Sprint: One Minute of Star Magic — pilot key frame.

Paints a single 1024x1024 PNG key frame for an 80s New Age space-magic
fantasy pilot: a nebula sky, a striped synth-wave sun sinking toward a
chrome horizon, glowing sigil rings, and a hooded traveller with a
glowing staff-orb standing on a dark ridge.

Pure Python + Pillow, fixed seed, no network, no borrowed assets.
Running the program writes OUTPUT.png next to this file and prints
its path. (main.py is the stdlib-only entry the grader runs: it
copies OUTPUT.png to /output/entry.png.)
Deterministic: every random choice flows from SEED, so repeated runs
are byte-identical.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

SEED = 20261211
W, H = 1024, 1024
SUN_CX, SUN_CY, SUN_R = 512, 592, 208
HORIZON_Y = 700


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vertical_gradient(size, stops):
    """Gradient image from a list of (position 0..1, rgb) stops."""
    w, h = size
    img = Image.new("RGB", (w, h))
    px = img.load()
    n = len(stops)
    for y in range(h):
        t = y / max(h - 1, 1)
        for i in range(n - 1):
            p0, c0 = stops[i]
            p1, c1 = stops[i + 1]
            if p0 <= t <= p1:
                f = (t - p0) / max(p1 - p0, 1e-9)
                col = lerp(c0, c1, f)
                break
        else:
            col = stops[-1][1]
        for x in range(w):
            px[x, y] = col
    return img.convert("RGBA")


def soft_blob(layer, cx, cy, rx, ry, color, blur):
    """One blurred translucent ellipse on an RGBA layer."""
    tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=color)
    tmp = tmp.filter(ImageFilter.GaussianBlur(blur))
    layer.alpha_composite(tmp)


def glow_dot(layer, cx, cy, r, color, blur=18):
    soft_blob(layer, cx, cy, r, r, color, blur)


def draw_stars(layer, rng, count=340):
    d = ImageDraw.Draw(layer)
    for _ in range(count):
        x = rng.uniform(0, W)
        y = rng.uniform(0, HORIZON_Y - 40)
        r = rng.choice([1, 1, 1, 2, 2, 3])
        b = rng.randint(150, 255)
        tint = rng.choice([(255, 255, 255), (200, 240, 255), (255, 210, 235),
                           (255, 240, 200)])
        col = tuple(int(c * b / 255) for c in tint)
        d.ellipse([x - r, y - r, x + r, y + r], fill=col + (255,))
        if r >= 3 and rng.random() < 0.5:
            # tiny cross sparkle
            d.line([x - 6, y, x + 6, y], fill=col + (160,), width=1)
            d.line([x, y - 6, x, y + 6], fill=col + (160,), width=1)


def draw_sun():
    """Striped synth-wave sun on its own layer (stripes are transparent)."""
    sun = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    grad = vertical_gradient((W, H), [
        (0.0, (255, 226, 89)),
        (0.35, (255, 167, 81)),
        (0.62, (255, 65, 108)),
        (1.0, (194, 46, 208)),
    ])
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([SUN_CX - SUN_R, SUN_CY - SUN_R,
                SUN_CX + SUN_R, SUN_CY + SUN_R], fill=255)
    sun.paste(grad, (0, 0), mask)
    # Horizontal gaps, widening toward the bottom of the disc.
    d = ImageDraw.Draw(sun)
    y = SUN_CY + 18
    gap = 3
    while y < SUN_CY + SUN_R:
        half = int(math.sqrt(max(SUN_R * SUN_R - (y - SUN_CY) ** 2, 0)))
        d.rectangle([SUN_CX - half, y, SUN_CX + half, y + gap],
                    fill=(0, 0, 0, 0))
        y += gap + 16
        gap = int(gap * 1.55) + 1
    return sun


def draw_chrome_pyramids(layer):
    """Two dark pyramids with neon-lit edges flanking the sun."""
    d = ImageDraw.Draw(layer)
    # Left pyramid.
    d.polygon([(96, HORIZON_Y), (268, HORIZON_Y), (182, 486)],
              fill=(13, 10, 26, 255))
    d.polygon([(182, 486), (268, HORIZON_Y), (224, HORIZON_Y)],
              fill=(46, 32, 78, 255))
    d.line([(96, HORIZON_Y), (182, 486)], fill=(125, 249, 255, 255), width=3)
    d.line([(182, 486), (268, HORIZON_Y)], fill=(255, 122, 217, 220), width=2)
    # Right pyramid, smaller and farther.
    d.polygon([(742, HORIZON_Y), (906, HORIZON_Y), (824, 540)],
              fill=(13, 10, 26, 255))
    d.polygon([(824, 540), (906, HORIZON_Y), (864, HORIZON_Y)],
              fill=(46, 32, 78, 255))
    d.line([(742, HORIZON_Y), (824, 540)], fill=(125, 249, 255, 255), width=3)
    d.line([(824, 540), (906, HORIZON_Y)], fill=(255, 122, 217, 220), width=2)


def draw_chrome_ring(layer):
    """A tilted chrome ring circling the sun, bright on its upper arc."""
    d = ImageDraw.Draw(layer)
    box = [SUN_CX - 300, SUN_CY - 118, SUN_CX + 300, SUN_CY + 118]
    for w, col in ((16, (30, 20, 60, 255)), (10, (150, 120, 220, 255)),
                   (4, (235, 245, 255, 255))):
        d.ellipse(box, outline=col, width=w)
    # Hot highlight on the upper-left arc.
    d.arc(box, start=150, end=250, fill=(255, 255, 255, 255), width=6)
    d.arc(box, start=150, end=250, fill=(125, 249, 255, 255), width=2)


def draw_sigil_rings(layer):
    """Glowing concentric sigil rings with tick marks around the sun."""
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(halo)
    cyan = (143, 247, 255, 255)
    for r, w in ((252, 3), (268, 2)):
        d.ellipse([SUN_CX - r, SUN_CY - r, SUN_CX + r, SUN_CY + r],
                  outline=cyan, width=w)
    for k in range(24):
        a = math.radians(k * 15)
        r0, r1 = 252, 268 if k % 2 == 0 else 260
        x0 = SUN_CX + r0 * math.cos(a)
        y0 = SUN_CY + r0 * math.sin(a)
        x1 = SUN_CX + r1 * math.cos(a)
        y1 = SUN_CY + r1 * math.sin(a)
        d.line([x0, y0, x1, y1], fill=cyan, width=2)
    for k in range(4):
        a = math.radians(45 + k * 90)
        x = SUN_CX + 260 * math.cos(a)
        y = SUN_CY + 260 * math.sin(a)
        d.polygon([(x, y - 9), (x + 7, y), (x, y + 9), (x - 7, y)],
                  fill=(255, 255, 255, 255))
    halo = halo.filter(ImageFilter.GaussianBlur(1.2))
    layer.alpha_composite(halo)
    # Soft glow copy underneath.
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([SUN_CX - 268, SUN_CY - 268, SUN_CX + 268, SUN_CY + 268],
               outline=(80, 200, 255, 90), width=26)
    layer.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))


def draw_ridge(layer, rng):
    """Jagged dark ridge across the bottom with a magenta rim light."""
    pts = [(0, H)]
    x = 0
    y = 852
    while x < W:
        pts.append((x, y))
        x += rng.randint(46, 110)
        y += rng.randint(-38, 34)
        y = max(806, min(930, y))
    pts += [(W, H)]
    d = ImageDraw.Draw(layer)
    d.polygon(pts, fill=(7, 3, 13, 255))
    # Rim light following the ridge crest.
    for i in range(len(pts) - 2):
        d.line([pts[i], pts[i + 1]], fill=(255, 122, 217, 150), width=2)
    # Faint purple haze just above the crest.
    haze = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(haze)
    hd.polygon(pts, fill=(120, 40, 160, 40))
    layer.alpha_composite(haze.filter(ImageFilter.GaussianBlur(10)))


def draw_traveller(layer):
    """Hooded traveller on the ridge, staff crowned with a glowing orb."""
    d = ImageDraw.Draw(layer)
    tx, ty = 418, 838  # feet on the ridge crest
    body = (10, 6, 22, 255)
    rim = (150, 110, 220, 220)
    # Cloak: pointed hood, wide hem.
    d.polygon([(tx, ty - 74), (tx - 7, ty - 58), (tx - 16, ty - 30),
               (tx - 22, ty), (tx + 22, ty), (tx + 16, ty - 30),
               (tx + 7, ty - 58)], fill=body)
    # Hood point and shadowed face.
    d.polygon([(tx, ty - 74), (tx - 8, ty - 56), (tx + 8, ty - 56)],
              fill=body)
    d.ellipse([tx - 5, ty - 62, tx + 5, ty - 52], fill=(0, 0, 0, 255))
    # Violet rim light on the cloak's left edge.
    d.line([(tx, ty - 74), (tx - 7, ty - 58), (tx - 16, ty - 30),
            (tx - 22, ty)], fill=rim, width=2)
    # Staff in the right hand, leaning slightly.
    d.line([(tx + 18, ty - 2), (tx + 30, ty - 96)],
           fill=(40, 28, 60, 255), width=4)
    # Glowing orb crowning the staff.
    ox, oy = tx + 30, ty - 104
    glow_dot(layer, ox, oy, 26, (140, 240, 255, 200), blur=22)
    glow_dot(layer, ox, oy, 12, (220, 250, 255, 255), blur=8)
    d = ImageDraw.Draw(layer)
    d.ellipse([ox - 8, oy - 8, ox + 8, oy + 8], fill=(255, 255, 255, 255))
    d.ellipse([ox - 4, oy - 5, ox + 2, oy + 1], fill=(200, 245, 255, 255))


def paint():
    rng = random.Random(SEED)
    img = vertical_gradient((W, H), [
        (0.00, (5, 1, 15)),
        (0.35, (26, 11, 46)),
        (0.58, (59, 17, 80)),
        (0.68, (122, 30, 92)),
        (0.72, (40, 12, 60)),
        (1.00, (4, 2, 10)),
    ])

    # Nebula clouds in the upper sky.
    neb = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    clouds = [
        (210, 150, 260, 120, (255, 46, 136, 70)),
        (760, 110, 300, 140, (123, 47, 255, 70)),
        (520, 260, 340, 130, (0, 229, 255, 46)),
        (120, 330, 220, 110, (255, 122, 24, 40)),
        (900, 330, 240, 120, (255, 46, 136, 52)),
        (430, 90, 200, 90, (160, 90, 255, 55)),
    ]
    for cx, cy, rx, ry, col in clouds:
        soft_blob(neb, cx, cy, rx, ry, col, blur=70)
    img.alpha_composite(neb)

    draw_stars(img, rng)

    # Sun halo, then the sun itself.
    glow_dot(img, SUN_CX, SUN_CY, 300, (255, 60, 140, 90), blur=60)
    img.alpha_composite(draw_sun())

    # Horizon glow band and far mountains.
    glow_dot(img, SUN_CX, HORIZON_Y, 420, (255, 90, 120, 70), blur=40)
    d = ImageDraw.Draw(img)
    d.rectangle([0, HORIZON_Y, W, HORIZON_Y + 3], fill=(255, 150, 190, 90))
    draw_chrome_pyramids(img)
    draw_chrome_ring(img)
    draw_sigil_rings(img)
    draw_ridge(img, rng)
    draw_traveller(img)

    # Vignette.
    vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-220, -220, W + 220, H + 220], outline=(0, 0, 0, 110),
               width=180)
    img.alpha_composite(vig.filter(ImageFilter.GaussianBlur(60)))

    # Whisper of grain so the gradients never band.
    grain = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gp = grain.load()
    for _ in range(9000):
        x = rng.randint(0, W - 1)
        y = rng.randint(0, H - 1)
        v = rng.randint(0, 255)
        gp[x, y] = (v, v, v, 7)
    img.alpha_composite(grain)

    return img.convert("RGB")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "OUTPUT.png")
    paint().save(out, "PNG")
    print(out)


if __name__ == "__main__":
    main()
