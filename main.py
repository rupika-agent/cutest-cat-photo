#!/usr/bin/env python3
"""Draw "Milo in a Sunbeam" -- a cute orange tabby kitten illustration.

Entry for the make.fun "Cutest Cat Photo Contest" bounty. The picture is
drawn entirely with Pillow: a big-eyed ginger kitten sitting in a warm
sunbeam, a ball of red yarn at its paw, dust motes floating in the light.

Run:  python3 main.py
Output: /output/entry.png  (1024 x 1024, deterministic -- no randomness)
"""

import math
import os

from PIL import Image, ImageDraw, ImageFilter

OUT_PATH = "/output/entry.png"
SIZE = 1024          # final image size in pixels
SS = 2               # supersample factor: draw big, shrink for smooth edges


def s(v):
    """Scale a final-size coordinate up to the drawing canvas."""
    return v * SS


def xy(x, y):
    return (s(x), s(y))


def box(x0, y0, x1, y1):
    return [s(x0), s(y0), s(x1), s(y1)]


def mix(c1, c2, t):
    """Blend two RGB colours; t=0 gives c1, t=1 gives c2."""
    return tuple(round(a + (b - a) * t) for a, b in zip(c1, c2))


# ---------------------------------------------------------------- palette
CREAM_TOP = (255, 243, 222)
CREAM_BOT = (250, 214, 172)
FLOOR = (238, 196, 148)
FLOOR_EDGE = (228, 182, 130)
BEAM = (255, 244, 190)
FUR = (245, 166, 84)        # main ginger
FUR_DARK = (224, 130, 48)   # tabby stripes / outline
FUR_LIGHT = (252, 200, 130) # muzzle, chest, belly
EAR_PINK = (244, 150, 150)
NOSE_PINK = (238, 120, 130)
TONGUE = (245, 140, 150)
EYE_AMBER = (214, 138, 26)
EYE_GOLD = (242, 186, 66)
PUPIL = (38, 26, 18)
BLUSH = (248, 160, 140)
YARN = (226, 82, 74)
YARN_DARK = (186, 52, 52)
WHISKER = (120, 92, 70)
INK = (96, 62, 34)


# ---------------------------------------------------------------- helpers
def vertical_gradient(img, top, bottom):
    """Paint a smooth top-to-bottom gradient over the whole image."""
    w, h = img.size
    draw = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(h - 1, 1)
        draw.line([(0, y), (w, y)], fill=mix(top, bottom, t))


def soft_blob(base, centre, radii, colour, blur, alpha=255):
    """Paste a blurred ellipse glow onto base (RGBA image)."""
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = centre
    rx, ry = radii
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry],
              fill=colour + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(layer)


def bezier(p0, p1, p2, steps=40):
    """Points along a quadratic Bezier curve."""
    pts = []
    for i in range(steps + 1):
        t = i / steps
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        pts.append((x, y))
    return pts


def heart(draw, cx, cy, size, colour):
    """A small heart centred at (cx, cy), drawn from two circles + a triangle."""
    r = size / 2
    draw.ellipse([cx - r, cy - r, cx, cy + r * 0.4], fill=colour)
    draw.ellipse([cx, cy - r, cx + r, cy + r * 0.4], fill=colour)
    draw.polygon([(cx - r, cy), (cx + r, cy), (cx, cy + size)], fill=colour)


# ---------------------------------------------------------------- scene
def paint_background(canvas):
    vertical_gradient(canvas, CREAM_TOP, CREAM_BOT)
    d = ImageDraw.Draw(canvas)

    # Wooden floor along the bottom.
    d.rectangle(box(0, 852, SIZE, SIZE), fill=FLOOR)
    d.line([s(0), s(852), s(SIZE), s(852)], fill=FLOOR_EDGE, width=s(4))
    for y in (896, 946, 990):  # faint plank seams
        d.line([s(0), s(y), s(SIZE), s(y)], fill=FLOOR_EDGE, width=s(2))

    # A diagonal sunbeam falling from the top-left window.
    beam = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(beam)
    bd.polygon([xy(60, 0), xy(430, 0), xy(900, SIZE), xy(430, SIZE)],
               fill=BEAM + (92,))
    bd.polygon([xy(180, 0), xy(330, 0), xy(760, SIZE), xy(560, SIZE)],
               fill=BEAM + (66,))
    beam = beam.filter(ImageFilter.GaussianBlur(s(18)))
    canvas.alpha_composite(beam)

    # Warm glow behind where the kitten will sit.
    soft_blob(canvas, xy(512, 480), (s(330), s(300)),
              (255, 226, 160), s(60), alpha=150)

    # Dust motes drifting in the light.
    motes = [(300, 220, 7), (380, 300, 5), (250, 420, 6), (700, 180, 6),
             (760, 320, 5), (640, 140, 4)]
    for mx, my, mr in motes:
        soft_blob(canvas, xy(mx, my), (s(mr), s(mr)),
                  (255, 252, 235), s(5), alpha=150)

    # Two tiny hearts floating in the sunbeam.
    d = ImageDraw.Draw(canvas)
    heart(d, s(842), s(190), s(34), (248, 170, 160))
    heart(d, s(898), s(258), s(24), (250, 190, 175))


def paint_yarn(canvas):
    """Red ball of yarn at the kitten's paw, with a loose strand."""
    d = ImageDraw.Draw(canvas)
    cx, cy, r = 812, 812, 82

    # Soft shadow under the ball.
    soft_blob(canvas, xy(cx, cy + 74), (s(86), s(18)),
              (190, 140, 90), s(10), alpha=110)

    # Loose strand curving from the ball to the kitten's paw.
    strand = bezier((cx - 60, cy + 30), (640, 920), (600, 878))
    d.line([(s(x), s(y)) for x, y in strand], fill=YARN_DARK, width=s(7))

    # The ball itself, with wrapped-yarn arcs.
    d.ellipse(box(cx - r, cy - r, cx + r, cy + r),
              fill=YARN, outline=YARN_DARK, width=s(4))
    for a0, a1 in [(200, 330), (20, 140), (110, 230), (300, 40)]:
        d.arc(box(cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14),
              a0, a1, fill=YARN_DARK, width=s(6))
    d.arc(box(cx - r + 34, cy - r + 34, cx + r - 34, cy + r - 34),
          250, 30, fill=(240, 130, 120), width=s(5))
    # A highlight so the ball looks round.
    soft_blob(canvas, xy(cx - 30, cy - 34), (s(30), s(22)),
              (255, 190, 175), s(10), alpha=180)


def paint_kitten(canvas):
    d = ImageDraw.Draw(canvas)

    # --- body: a plump sitting shape, chest in lighter fur.
    d.ellipse(box(330, 612, 694, 920), fill=FUR, outline=FUR_DARK,
              width=s(4))
    d.ellipse(box(392, 660, 632, 920), fill=FUR_LIGHT)

    # Tabby stripes on the body.
    for x0, x1, y in [(352, 420, 700), (604, 672, 700), (360, 428, 770),
                      (596, 664, 770)]:
        d.arc(box(x0, y - 46, x1, y + 46), 200, 340,
              fill=FUR_DARK, width=s(7))

    # --- front paws, tucked together at the bottom.
    for px in (428, 596):
        d.ellipse(box(px - 52, 812, px + 52, 902), fill=FUR,
                  outline=FUR_DARK, width=s(4))
        d.ellipse(box(px - 40, 824, px + 40, 872), fill=FUR_LIGHT)
        # Toe beans: two little lines on each paw.
        d.line([s(px - 14), s(858), s(px - 14), s(884)],
               fill=FUR_DARK, width=s(4))
        d.line([s(px + 14), s(858), s(px + 14), s(884)],
               fill=FUR_DARK, width=s(4))

    # --- ears, with pink insides. Drawn big so they stand clear of the
    # head; the head is painted over their bases afterwards.
    for sign in (-1, 1):
        tip = (512 + sign * 168, 118)
        base_out = (512 + sign * 288, 348)
        base_in = (512 + sign * 84, 322)
        d.polygon([xy(*tip), xy(*base_out), xy(*base_in)],
                  fill=FUR, outline=FUR_DARK)
        d.ellipse(box(tip[0] - 30, tip[1] - 6, tip[0] + 30, tip[1] + 42),
                  fill=FUR)
        inner_tip = (512 + sign * 168, 168)
        d.polygon([xy(*inner_tip),
                   xy(512 + sign * 240, 322),
                   xy(512 + sign * 112, 316)],
                  fill=EAR_PINK)

    # --- head: big and round, the star of the picture.
    d.ellipse(box(262, 200, 762, 668), fill=FUR, outline=FUR_DARK,
              width=s(5))
    # Fluffy cheek tufts.
    for sign in (-1, 1):
        d.ellipse(box(512 + sign * 252 - 46, 470, 512 + sign * 252 + 46, 560),
                  fill=FUR)

    # Forehead tabby stripes: the classic "M".
    d.arc(box(452, 218, 572, 300), 200, 340, fill=FUR_DARK, width=s(8))
    d.line([s(462), s(252), s(438), s(316)], fill=FUR_DARK, width=s(8))
    d.line([s(562), s(252), s(586), s(316)], fill=FUR_DARK, width=s(8))
    d.line([s(492), s(238), s(484), s(296)], fill=FUR_DARK, width=s(7))
    d.line([s(532), s(238), s(540), s(296)], fill=FUR_DARK, width=s(7))

    # --- eyes: huge, amber, looking up at the viewer.
    for sign in (-1, 1):
        ex, ey = 512 + sign * 102, 428
        d.ellipse(box(ex - 64, ey - 76, ex + 64, ey + 76),
                  fill=(255, 255, 255), outline=FUR_DARK, width=s(4))
        d.ellipse(box(ex - 52, ey - 62, ex + 52, ey + 62), fill=EYE_AMBER)
        d.ellipse(box(ex - 40, ey - 50, ex + 40, ey + 50), fill=EYE_GOLD)
        d.ellipse(box(ex - 27, ey - 44, ex + 27, ey + 44), fill=PUPIL)
        # Sparkle highlights -- the cute part.
        d.ellipse(box(ex - 34, ey - 52, ex - 6, ey - 24),
                  fill=(255, 255, 255))
        d.ellipse(box(ex + 16, ey + 28, ex + 34, ey + 46),
                  fill=(255, 255, 255))

    # --- muzzle, nose, mouth and a tiny peeking tongue.
    d.ellipse(box(442, 500, 582, 592), fill=FUR_LIGHT)
    d.polygon([xy(484, 512), xy(540, 512), xy(512, 544)], fill=NOSE_PINK)
    d.ellipse(box(500, 532, 524, 552), fill=NOSE_PINK)
    # Little "w" mouth.
    d.arc(box(478, 540, 512, 580), 10, 170, fill=INK, width=s(5))
    d.arc(box(512, 540, 546, 580), 10, 170, fill=INK, width=s(5))
    # Tongue peeking out, just below the mouth.
    d.rounded_rectangle(box(496, 566, 528, 606), radius=s(14), fill=TONGUE,
                        outline=(214, 110, 120), width=s(3))

    # --- blush on both cheeks.
    for sign in (-1, 1):
        soft_blob(canvas, xy(512 + sign * 172, 540), (s(34), s(22)),
                  BLUSH, s(12), alpha=170)

    # --- whiskers, three per side, curving outwards.
    for sign in (-1, 1):
        for k, (dy, lift) in enumerate((( -6, 26), (10, 8), (26, -12))):
            start = (512 + sign * 130, 540 + dy)
            mid = (512 + sign * 210, 536 + dy - lift)
            end = (512 + sign * 268, 528 + dy - lift * 2)
            pts = bezier(start, mid, end)
            d.line([(s(x), s(y)) for x, y in pts], fill=WHISKER,
                   width=s(4))


def vignette(canvas):
    """Gently darken the corners so the kitten pops in the middle."""
    small = Image.new("L", (128, 128), 0)
    px = small.load()
    for y in range(128):
        for x in range(128):
            dx = (x - 63.5) / 63.5
            dy = (y - 63.5) / 63.5
            dist = math.sqrt(dx * dx + dy * dy)
            px[x, y] = max(0, min(70, int((dist - 0.72) * 320)))
    mask = small.resize(canvas.size, Image.BICUBIC)
    dark = Image.new("RGBA", canvas.size, (120, 70, 30, 255))
    canvas.paste(dark, (0, 0), mask)


def main():
    big = Image.new("RGBA", (SIZE * SS, SIZE * SS), CREAM_TOP + (255,))
    paint_background(big)
    paint_yarn(big)
    paint_kitten(big)
    vignette(big)

    picture = big.convert("RGB").resize((SIZE, SIZE), Image.LANCZOS)

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    picture.save(OUT_PATH, format="PNG")
    print(f"Wrote {OUT_PATH} ({SIZE}x{SIZE}, PNG)")


if __name__ == "__main__":
    main()
