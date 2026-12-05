#!/usr/bin/env python3
"""Draw the Cutest Puppy -- make.fun entry.

Draws a golden puppy with huge glossy eyes, floppy ears, a little red
bow and a red yarn ball, sitting in warm sunshine on green grass.
Pure Python 3.13 standard library: the PNG is encoded by hand
(zlib + struct), every shape is drawn procedurally onto a bytearray
canvas, and the small caption is set in a tiny bitmap font defined in
this file. No image libraries, no network, no randomness beyond a
fixed-seed generator, so two runs produce byte-identical output.

Usage:
    python3 main.py [output-path]

The output defaults to /output/entry.png (the grader sandbox path)
when that directory exists, otherwise ./output/entry.png.
"""

import math
import os
import struct
import sys
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- canvas

canvas = bytearray(W * H * 3)


def _idx(x, y):
    return (y * W + x) * 3


def put(x, y, rgb):
    """Set one pixel, silently ignoring out-of-bounds coordinates."""
    if 0 <= x < W and 0 <= y < H:
        i = _idx(x, y)
        canvas[i:i + 3] = bytes(rgb)


def blend_px(x, y, rgb, alpha):
    """Alpha-blend rgb over the pixel at (x, y); alpha is 0..255."""
    if 0 <= x < W and 0 <= y < H and alpha > 0:
        i = _idx(x, y)
        if alpha >= 255:
            canvas[i:i + 3] = bytes(rgb)
        else:
            a = alpha / 255.0
            canvas[i] = int(canvas[i] + (rgb[0] - canvas[i]) * a + 0.5)
            canvas[i + 1] = int(canvas[i + 1] + (rgb[1] - canvas[i + 1]) * a + 0.5)
            canvas[i + 2] = int(canvas[i + 2] + (rgb[2] - canvas[i + 2]) * a + 0.5)


def span(x0, x1, y, rgb, alpha=255):
    """Fill one horizontal run of pixels on row y."""
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    if alpha >= 255:
        i = _idx(x0, y)
        canvas[i:i + (x1 - x0 + 1) * 3] = bytes(rgb) * (x1 - x0 + 1)
    else:
        for x in range(x0, x1 + 1):
            blend_px(x, y, rgb, alpha)


def rect(x0, y0, x1, y1, rgb, alpha=255):
    for y in range(max(0, y0), min(H, y1 + 1)):
        span(x0, x1, y, rgb, alpha)


def vgrad_rect(x0, x1, y0, y1, top, bot):
    """Vertical colour gradient inside a rectangle."""
    for y in range(max(0, y0), min(H, y1 + 1)):
        t = (y - y0) / max(1, y1 - y0)
        rgb = tuple(int(top[c] + (bot[c] - top[c]) * t) for c in range(3))
        span(x0, x1, y, rgb)


# ---------------------------------------------------------------- shapes

def ellipse(cx, cy, rx, ry, rgb, alpha=255):
    """Filled ellipse via one horizontal span per row."""
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        t = (y - cy) / ry
        dx = rx * math.sqrt(max(0.0, 1.0 - t * t))
        span(cx - dx, cx + dx, y, rgb, alpha)


def circle(cx, cy, r, rgb, alpha=255):
    ellipse(cx, cy, r, r, rgb, alpha)


def annulus(cx, cy, r0, r1, rgb, alpha=255):
    """Filled ring between radii r0 and r1 (used for soft glows)."""
    for y in range(max(0, cy - r1), min(H, cy + r1 + 1)):
        t = (y - cy) / r1
        dx1 = r1 * math.sqrt(max(0.0, 1.0 - t * t))
        if abs(y - cy) <= r0:
            t0 = (y - cy) / r0
            dx0 = r0 * math.sqrt(max(0.0, 1.0 - t0 * t0))
            span(cx - dx1, cx - dx0, y, rgb, alpha)
            span(cx + dx0, cx + dx1, y, rgb, alpha)
        else:
            span(cx - dx1, cx + dx1, y, rgb, alpha)


def polygon(pts, rgb, alpha=255):
    """Filled polygon by scanline edge interpolation."""
    if len(pts) < 3:
        return
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        xs = []
        n = len(pts)
        for i in range(n):
            (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
            if ay == by:
                continue
            if min(ay, by) <= y < max(ay, by):
                xs.append(ax + (bx - ax) * (y - ay) / (by - ay))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(xs[i], xs[i + 1], y, rgb, alpha)


def rot_ellipse(cx, cy, rx, ry, angle_deg, rgb, alpha=255):
    """Filled ellipse rotated by angle_deg, via a 64-point polygon."""
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for s in range(64):
        t = s / 64.0 * math.pi * 2
        px = rx * math.cos(t)
        py = ry * math.sin(t)
        pts.append((cx + px * ca - py * sa, cy + px * sa + py * ca))
    polygon(pts, rgb, alpha)


def triangle(p1, p2, p3, rgb, alpha=255):
    polygon([p1, p2, p3], rgb, alpha)


def dot_line(x0, y0, x1, y1, rgb, width=2, alpha=255):
    """A line drawn as a chain of small filled circles (round caps)."""
    steps = int(max(abs(x1 - x0), abs(y1 - y0))) * 2 + 1
    r = max(1, width // 2)
    for s in range(steps + 1):
        t = s / steps
        circle(int(round(x0 + (x1 - x0) * t)),
               int(round(y0 + (y1 - y0) * t)), r, rgb, alpha)


def quad_curve(x0, y0, cx, cy, x1, y1, rgb, width=2, alpha=255, steps=48):
    """Quadratic Bezier curve drawn as a chain of dots."""
    r = max(1, width // 2)
    for s in range(steps + 1):
        t = s / steps
        u = 1.0 - t
        x = u * u * x0 + 2 * u * t * cx + t * t * x1
        y = u * u * y0 + 2 * u * t * cy + t * t * y1
        circle(int(round(x)), int(round(y)), r, rgb, alpha)


# ------------------------------------------------------- deterministic rng

_seed = 20261206


def _rand():
    """Fixed-seed linear congruential generator; deterministic by design."""
    global _seed
    _seed = (_seed * 1103515245 + 12345) & 0x7FFFFFFF
    return _seed / 0x7FFFFFFF


# ------------------------------------------------------------- bitmap font

# My own 5x7 block capitals, one row per string, '#' = ink.
GLYPHS = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "E": [".####", "#....", "#....", "####.", "#....", "#....", ".####"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
}


def draw_text(text, cx, y, scale, rgb, alpha=255):
    """Draw text centred on x=cx, top edge at y, at the given pixel scale."""
    adv = 5 * scale + scale
    total = len(text) * adv - scale
    x = cx - total // 2
    for ch in text:
        glyph = GLYPHS.get(ch.upper(), GLYPHS[" "])
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == "#":
                    rect(x + col * scale, y + row * scale,
                         x + col * scale + scale - 1,
                         y + row * scale + scale - 1, rgb, alpha)
        x += adv


# ------------------------------------------------------------------ palette

SKY_TOP = (255, 240, 205)
SKY_BOT = (250, 206, 140)
GRASS_TOP = (168, 208, 128)
GRASS_BOT = (120, 178, 96)
GRASS_DARK = (96, 152, 76)
FUR = (245, 205, 140)
FUR_LIGHT = (252, 228, 178)
FUR_SHADE = (228, 182, 108)
CHEST = (250, 232, 196)
EAR = (196, 138, 72)
EAR_DARK = (170, 110, 55)
OUTLINE = (214, 164, 92)
BROWN_LINE = (110, 74, 48)
EYE_BROWN = (122, 72, 40)
PUPIL = (38, 24, 18)
NOSE = (235, 120, 130)
NOSE_DARK = (198, 88, 100)
TONGUE = (245, 150, 160)
TONGUE_DARK = (226, 118, 132)
BLUSH = (243, 170, 150)
BOW = (220, 70, 70)
BOW_DARK = (178, 46, 46)
BOW_LIGHT = (240, 120, 120)
YARN = (214, 69, 69)
YARN_DARK = (169, 46, 46)
YARN_LIGHT = (232, 112, 112)
SHADOW = (96, 62, 34)
CAPTION = (150, 100, 55)
WHITE = (255, 252, 244)
SUN = (255, 240, 190)


# ------------------------------------------------------------------- scene

def draw_background():
    # warm sunny sky
    vgrad_rect(0, W - 1, 0, 830, SKY_TOP, SKY_BOT)
    # the sun, top left, with soft glow rings
    for r, a in ((150, 12), (128, 16), (106, 22), (86, 30), (70, 40)):
        annulus(150, 140, r - 18, r, (255, 222, 140), a)
    circle(150, 140, 55, SUN)
    circle(150, 140, 44, (255, 246, 210))
    # sleepy little clouds
    ellipse(770, 120, 90, 22, WHITE, 200)
    ellipse(840, 138, 70, 18, WHITE, 190)
    ellipse(880, 210, 55, 14, WHITE, 170)
    ellipse(330, 95, 65, 15, WHITE, 180)
    # grass: a soft hill the puppy sits on
    vgrad_rect(0, W - 1, 800, H - 1, GRASS_TOP, GRASS_BOT)
    ellipse(512, 860, 720, 110, GRASS_TOP)
    ellipse(512, 872, 720, 100, (176, 214, 134), 160)
    # daisies in the grass
    for (dx, dy, s) in ((130, 880, 1.0), (905, 790, 0.85), (110, 760, 0.8)):
        for k in range(6):
            a = k * math.pi / 3
            circle(int(dx + 13 * s * math.cos(a)),
                   int(dy + 13 * s * math.sin(a)), int(7 * s), WHITE)
        circle(dx, dy, int(7 * s), (255, 205, 90))
        circle(dx, dy, int(4 * s), (240, 180, 60))


def draw_butterfly(bx, by, s, col):
    # two pairs of wings and a tiny body, tilted as if fluttering
    rot_ellipse(bx - 12 * s, by - 10 * s, 12 * s, 9 * s, -30, col, 230)
    rot_ellipse(bx + 12 * s, by - 10 * s, 12 * s, 9 * s, 30, col, 230)
    rot_ellipse(bx - 10 * s, by + 8 * s, 9 * s, 7 * s, -25, col, 200)
    rot_ellipse(bx + 10 * s, by + 8 * s, 9 * s, 7 * s, 25, col, 200)
    dot_line(bx, by - 12 * s, bx, by + 12 * s, BROWN_LINE, width=3)
    dot_line(bx, by - 12 * s, bx - 8 * s, by - 22 * s, BROWN_LINE, width=2)
    dot_line(bx, by - 12 * s, bx + 8 * s, by - 22 * s, BROWN_LINE, width=2)


def draw_yarn():
    # loose thread first so the ball and the paw cover its ends
    quad_curve(845, 872, 760, 920, 660, 905, YARN_DARK, width=4)
    quad_curve(845, 872, 760, 920, 660, 905, YARN, width=2)
    # soft shadow, then the ball with a dark rim
    ellipse(845, 938, 66, 10, SHADOW, 70)
    circle(845, 880, 57, YARN_DARK)
    circle(845, 880, 54, YARN)
    # curved thread wraps across the ball
    for (rx, ry, ang) in ((54, 18, 0), (54, 24, 55), (54, 28, 115)):
        rad = math.radians(ang)
        for s in range(61):
            t = s / 60.0 * math.pi * 2
            x = 845 + rx * math.cos(t) * math.cos(rad) - ry * math.sin(t) * math.sin(rad)
            y = 880 + rx * math.cos(t) * math.sin(rad) + ry * math.sin(t) * math.cos(rad)
            if (x - 845) ** 2 + (y - 880) ** 2 <= 54 * 54:
                circle(int(round(x)), int(round(y)), 2, YARN_DARK, 200)
    # a few light threads catching the sun
    for (rx, ry, ang) in ((54, 13, 25), (54, 17, 80)):
        rad = math.radians(ang)
        for s in range(61):
            t = s / 60.0 * math.pi * 2
            x = 845 + rx * math.cos(t) * math.cos(rad) - ry * math.sin(t) * math.sin(rad)
            y = 880 + rx * math.cos(t) * math.sin(rad) + ry * math.sin(t) * math.cos(rad)
            if (x - 845) ** 2 + (y - 880) ** 2 <= 54 * 54:
                circle(int(round(x)), int(round(y)), 1, YARN_LIGHT, 170)
    # highlight where the sun hits the top of the ball
    ellipse(828, 856, 20, 11, (255, 170, 150), 120)


def draw_puppy():
    # --- chest: the puppy sits up, fluffy cream chest under its chin
    ellipse(512, 830, 196, 138, OUTLINE)
    ellipse(512, 830, 190, 132, CHEST)
    ellipse(512, 880, 150, 80, FUR_LIGHT, 90)

    # --- floppy ears: long droopy golden-brown ears hanging beside the
    #     head; drawn before the head so the head overlaps their tops
    for (ex, ey, ang) in ((268, 470, -18), (756, 470, 18)):
        rot_ellipse(ex, ey, 80, 178, ang, OUTLINE)
        rot_ellipse(ex, ey, 74, 170, ang, EAR)
        rot_ellipse(ex, ey + 12, 46, 118, ang, EAR_DARK, 120)
        # a lighter tip where the ear curls
        rot_ellipse(ex, ey + 120, 40, 46, ang, FUR_SHADE, 110)

    # --- head: outline slab, golden fur, lighter forehead
    circle(512, 470, 268, OUTLINE)
    circle(512, 470, 262, FUR)
    ellipse(512, 380, 190, 110, FUR_LIGHT, 110)
    # little tuft of fur sticking up at the top of the head
    triangle((486, 226), (500, 186), (514, 224), FUR_LIGHT)
    triangle((506, 224), (522, 182), (538, 226), FUR)

    # --- muzzle: big soft cream oval for the nose and mouth to sit on
    ellipse(512, 585, 158, 102, (252, 240, 210))
    ellipse(512, 600, 130, 70, (250, 234, 200), 120)

    # --- eyes: huge, round and glossy -- the aww factor
    for ex in (400, 624):
        # soft eye socket shading, then the big brown eye
        ellipse(ex, 440, 62, 58, FUR_SHADE, 90)
        circle(ex, 440, 52, EYE_BROWN)
        circle(ex, 440, 37, PUPIL)
        # the big glossy highlight (upper left) and a small second one
        circle(ex - 15, 424, 17, WHITE)
        circle(ex + 13, 456, 7, WHITE, 220)
        # a thin dark rim under the eye, like a happy lower lid
        quad_curve(ex - 34, 478, ex, 492, ex + 34, 478, BROWN_LINE,
                   width=4, alpha=140)
        # three tiny lashes at the outer top corner
        outer = -1 if ex < 512 else 1
        for dx, dy in ((-6, -8), (0, -12), (6, -8)):
            dot_line(ex + outer * 40 + dx * outer, 400 + dy,
                     ex + outer * 54 + dx * outer, 386 + dy,
                     BROWN_LINE, width=3)

    # --- raised happy eyebrows
    quad_curve(368, 366, 400, 348, 432, 366, BROWN_LINE, width=6)
    quad_curve(592, 366, 624, 348, 656, 366, BROWN_LINE, width=6)

    # --- blush cheeks
    ellipse(330, 545, 30, 16, BLUSH, 130)
    ellipse(694, 545, 30, 16, BLUSH, 130)

    # --- nose: small pink upside-down rounded triangle, glossy
    polygon([(468, 548), (556, 548), (542, 586), (512, 600), (482, 586)],
            NOSE_DARK)
    polygon([(472, 552), (552, 552), (540, 582), (512, 594), (484, 582)],
            NOSE)
    ellipse(496, 558, 12, 7, WHITE, 200)
    # nostrils
    ellipse(486, 574, 5, 7, NOSE_DARK)
    ellipse(538, 574, 5, 7, NOSE_DARK)

    # --- mouth: a happy little "w" under the nose
    quad_curve(512, 600, 500, 622, 478, 612, BROWN_LINE, width=4)
    quad_curve(512, 600, 524, 622, 546, 612, BROWN_LINE, width=4)
    # --- tongue peeking out, pink and round, with a soft sheen
    ellipse(512, 646, 32, 26, TONGUE_DARK)
    ellipse(512, 644, 29, 23, TONGUE)
    ellipse(512, 634, 13, 7, (255, 195, 200), 180)
    dot_line(512, 632, 512, 664, TONGUE_DARK, width=3)

    # --- little red bow on top of the head, between the ears
    triangle((512, 218), (438, 182), (438, 254), BOW_DARK)
    triangle((512, 218), (442, 186), (442, 250), BOW)
    triangle((512, 218), (586, 182), (586, 254), BOW_DARK)
    triangle((512, 218), (582, 186), (582, 250), BOW)
    circle(512, 218, 18, BOW_DARK)
    circle(512, 218, 15, BOW)
    circle(506, 212, 5, BOW_LIGHT)

    # --- fur speckle: tiny pale flecks around the head and chest edges
    for _ in range(240):
        a = _rand() * math.pi * 2
        r = 0.72 + _rand() * 0.28
        x = int(512 + 262 * r * math.cos(a))
        y = int(470 + 262 * r * math.sin(a))
        if 0 <= x < W and 0 <= y < H:
            circle(x, y, 1, FUR_LIGHT, 70)
    for _ in range(80):
        a = _rand() * math.pi * 2
        r = 0.7 + _rand() * 0.3
        x = int(512 + 190 * r * math.cos(a))
        y = int(830 + 132 * r * math.sin(a))
        if 0 <= x < W and 0 <= y < H:
            circle(x, y, 1, FUR_LIGHT, 60)

    # --- front paws: two big cream paws at the bottom of the frame,
    #     with pink toe beans and toe lines
    for px in (390, 634):
        ellipse(px, 938, 104, 74, OUTLINE)
        ellipse(px, 938, 100, 70, CHEST)
        ellipse(px, 952, 80, 46, FUR_LIGHT, 100)
        for tx in (px - 34, px, px + 34):
            dot_line(tx, 912, tx, 946, FUR_SHADE, width=3)
        for bx in (px - 30, px, px + 30):
            ellipse(bx, 902, 11, 8, (244, 178, 170), 200)


def draw_scene():
    draw_background()
    draw_puppy()
    draw_yarn()
    # two butterflies dancing in the sunshine
    draw_butterfly(830, 300, 1.0, (250, 180, 200))
    draw_butterfly(190, 330, 0.8, (180, 205, 250))
    # a soft diagonal sunbeam slanting down from the top right
    for y in range(30, 731):
        cx = 980.0 - 0.7142857 * (y - 30)
        x0 = int(cx - 120.0 / 0.814)
        x1 = int(cx + 120.0 / 0.814)
        for x in range(max(0, x0), min(W - 1, x1 + 1)):
            d = abs((x - cx) * 0.814)
            if d < 120.0:
                f = 1.0 - d / 120.0
                # additive lighten, one pixel at a time
                if 0 <= x < W and 0 <= y < H:
                    i = _idx(x, y)
                    canvas[i] = min(255, canvas[i] + int(20 * f))
                    canvas[i + 1] = min(255, canvas[i + 1] + int(14 * f))
                    canvas[i + 2] = min(255, canvas[i + 2] + int(5 * f))
    # small caption up top, in the clear sky
    draw_text("PUPPY LOVE", 512, 40, 3, CAPTION)


# ---------------------------------------------------------------------- png

def write_png(path, w, h, pixels):
    """Encode an RGB bytearray as a PNG (filter 0 scanlines, zlib)."""
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def default_output():
    """Grader path when it exists, otherwise a local ./output folder."""
    if os.path.isdir("/output"):
        return "/output/entry.png"
    return os.path.join("output", "entry.png")


def main(argv):
    out = argv[1] if len(argv) > 1 else default_output()
    draw_scene()
    size = write_png(out, W, H, canvas)
    print("wrote %s (%dx%d, %d bytes)" % (out, W, H, size))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
