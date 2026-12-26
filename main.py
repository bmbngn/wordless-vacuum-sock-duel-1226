#!/usr/bin/env python3
"""Draw a wordless western standoff: robot vacuum versus one stubborn sock.

Pure-standard-library renderer (zlib/struct PNG writer, hand-rolled shape
rasteriser).  The staging sells the duel in two seconds: two oversized
rivals fill the frame on a patterned living-room rug, both wearing cowboy
hats, glaring at each other across a tumbleweed under a high-noon sunbeam.
No text, letters, or numbers appear anywhere in the picture.
"""

import math
import os
import struct
import sys
import zlib
from pathlib import Path

W = H = 1024

# Saturated western palette: terracotta wall, mustard rug, teal vacuum,
# cream-and-red sock.  Dark umber is used only as cartoon outline.
UMBER = (74, 38, 24)
WALL_TOP = (250, 199, 107)
WALL_LOW = (232, 122, 63)
FLOOR = (146, 84, 44)
FLOOR_DARK = (116, 62, 32)
RUG = (238, 169, 55)
RUG_RING = (196, 74, 43)
RUG_CREAM = (252, 231, 184)
TEAL = (18, 148, 152)
TEAL_DARK = (10, 94, 104)
TEAL_LIGHT = (86, 205, 199)
CREAM = (255, 243, 214)
RED = (214, 48, 49)
HAT = (176, 106, 44)
HAT_DARK = (128, 72, 28)
DUST = (244, 214, 160)


class Canvas:
    """A tiny RGB rasteriser with alpha-blended cartoon primitives."""

    def __init__(self, width=W, height=H):
        self.w, self.h = width, height
        self.px = bytearray(width * height * 3)

    def blend(self, x, y, colour, alpha=1.0):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            if alpha >= 1.0:
                self.px[i:i + 3] = bytes(colour)
            else:
                for k in range(3):
                    self.px[i + k] = int(self.px[i + k] * (1 - alpha)
                                         + colour[k] * alpha)

    def vertical_gradient(self, top, bottom, y0=0, y1=H):
        for y in range(y0, y1):
            t = (y - y0) / max(1, y1 - y0 - 1)
            colour = tuple(int(top[k] + (bottom[k] - top[k]) * t)
                           for k in range(3))
            row = bytes(colour) * self.w
            self.px[y * self.w * 3:(y + 1) * self.w * 3] = row

    def rect(self, x0, y0, x1, y1, colour, alpha=1.0):
        for y in range(max(0, y0), min(self.h, y1)):
            for x in range(max(0, x0), min(self.w, x1)):
                self.blend(x, y, colour, alpha)

    def ellipse(self, cx, cy, rx, ry, colour, alpha=1.0, rot=0.0):
        cos_r, sin_r = math.cos(rot), math.sin(rot)
        reach = int(math.hypot(rx, ry)) + 2
        for y in range(cy - reach, cy + reach + 1):
            for x in range(cx - reach, cx + reach + 1):
                dx, dy = x - cx, y - cy
                u = dx * cos_r + dy * sin_r
                v = -dx * sin_r + dy * cos_r
                if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                    self.blend(x, y, colour, alpha)

    def polygon(self, points, colour, alpha=1.0):
        ys = [p[1] for p in points]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            nodes = []
            for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
                if (y1 <= y < y2) or (y2 <= y < y1):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for a, b in zip(nodes[::2], nodes[1::2]):
                for x in range(int(math.ceil(a)), int(b) + 1):
                    self.blend(x, y, colour, alpha)

    def thick_line(self, x1, y1, x2, y2, width, colour, alpha=1.0):
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * 2))
        r = width / 2
        for i in range(steps + 1):
            t = i / steps
            self.ellipse(int(x1 + (x2 - x1) * t), int(y1 + (y2 - y1) * t),
                         r, r, colour, alpha)

    def polyline(self, points, width, colour, alpha=1.0):
        for a, b in zip(points, points[1:]):
            self.thick_line(a[0], a[1], b[0], b[1], width, colour, alpha)

    def arc(self, cx, cy, rx, ry, start, end, width, colour, alpha=1.0):
        steps = max(8, int(abs(end - start) * max(rx, ry)))
        pts = [(int(cx + rx * math.cos(start + (end - start) * i / steps)),
                int(cy + ry * math.sin(start + (end - start) * i / steps)))
               for i in range(steps + 1)]
        self.polyline(pts, width, colour, alpha)

    def bezier(self, p0, p1, p2, p3, width, colour, alpha=1.0):
        pts = []
        for i in range(61):
            t = i / 60
            mt = 1 - t
            x = (mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0]
                 + 3 * mt * t * t * p2[0] + t ** 3 * p3[0])
            y = (mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1]
                 + 3 * mt * t * t * p2[1] + t ** 3 * p3[1])
            pts.append((int(x), int(y)))
        self.polyline(pts, width, colour, alpha)

    def outlined_ellipse(self, cx, cy, rx, ry, fill, outline=UMBER, grow=7,
                         rot=0.0, alpha=1.0):
        self.ellipse(cx, cy, rx + grow, ry + grow, outline, alpha, rot)
        self.ellipse(cx, cy, rx, ry, fill, alpha, rot)


def cowboy_hat(c, cx, cy, scale, tilt):
    """A tilted hat: wide brim, pinched crown, dark band."""
    c.ellipse(cx, cy, int(118 * scale), int(30 * scale), UMBER, rot=tilt)
    c.ellipse(cx, cy - 4, int(112 * scale), int(26 * scale), HAT, rot=tilt)
    crown = [(cx - int(62 * scale), cy - int(8 * scale)),
             (cx - int(48 * scale), cy - int(78 * scale)),
             (cx - int(14 * scale), cy - int(58 * scale)),
             (cx + int(18 * scale), cy - int(80 * scale)),
             (cx + int(54 * scale), cy - int(70 * scale)),
             (cx + int(64 * scale), cy - int(8 * scale))]
    c.polygon([(x, y + 5) for x, y in crown], UMBER)
    c.polygon(crown, HAT)
    c.thick_line(cx - int(60 * scale), cy - int(18 * scale),
                 cx + int(62 * scale), cy - int(18 * scale),
                 int(17 * scale), RED)


def angry_eye(c, cx, cy, r, look):
    """White eye, pupil shifted toward the rival, slanted brow."""
    c.outlined_ellipse(cx, cy, r, int(r * 1.15), (255, 255, 255), grow=5)
    c.ellipse(cx + int(look * r * 0.45), cy + 2, int(r * 0.42),
              int(r * 0.42), UMBER)
    c.ellipse(cx + int(look * r * 0.45) - 4, cy - 4, 5, 5, (255, 255, 255))
    brow_y = cy - int(r * 1.45)
    c.thick_line(cx - r, brow_y - int(look * 6), cx + r,
                 brow_y + int(look * 14), 13, UMBER)


def draw_room(c):
    c.vertical_gradient(WALL_TOP, WALL_LOW, 0, 712)
    c.rect(0, 712, W, H, FLOOR)
    for y in range(744, H, 64):                     # floorboards
        c.rect(0, y, W, y + 6, FLOOR_DARK)
    for x in range(90, W, 230):
        c.rect(x, 712, x + 6, H, FLOOR_DARK, 0.55)
    # High-noon sun disc high on the wall, rays fanning over the duel.
    for i in range(12):
        a = i * math.pi / 6
        c.thick_line(512 + int(96 * math.cos(a)), 168 + int(96 * math.sin(a)),
                     512 + int(138 * math.cos(a)), 168 + int(138 * math.sin(a)),
                     13, (255, 226, 130), 0.85)
    c.outlined_ellipse(512, 168, 88, 88, (255, 214, 84), grow=6)
    c.ellipse(484, 140, 30, 22, (255, 240, 170))
    # Sofa backs peeking in at both edges say "living room" at a glance.
    for x0 in (-70, 842):
        c.rect(x0, 520, x0 + 252, 740, (122, 62, 96))
        c.ellipse(x0 + 126, 528, 126, 58, (122, 62, 96))
        c.ellipse(x0 + 126, 540, 104, 42, (152, 84, 120))
    # Patterned rug: concentric rings plus a row of cream diamonds.
    c.ellipse(512, 812, 492, 196, UMBER)
    c.ellipse(512, 806, 484, 190, RUG_RING)
    c.ellipse(512, 806, 438, 166, RUG)
    c.ellipse(512, 806, 372, 134, RUG_CREAM)
    c.ellipse(512, 806, 330, 116, RUG)
    for i, x in enumerate(range(150, 900, 106)):
        y = 806 + (44 if i % 2 else -44)
        c.polygon([(x, y - 26), (x + 30, y), (x, y + 26), (x - 30, y)],
                  RUG_RING if i % 2 else TEAL_DARK)
    # Sunbeam cone spotlighting the two rivals.
    c.polygon([(420, 210), (604, 210), (880, 850), (150, 850)],
              (255, 238, 180), 0.20)


def draw_vacuum(c):
    """Round robot vacuum, left rival, brush hovering like a gun hand."""
    c.ellipse(322, 842, 262, 52, (90, 40, 26), 0.45)          # shadow
    # Main disc body with a darker bumper band along the front.
    c.outlined_ellipse(322, 662, 258, 162, TEAL, grow=9)
    c.arc(322, 662, 240, 146, math.radians(18), math.radians(162),
          44, TEAL_DARK)
    c.ellipse(322, 612, 218, 116, TEAL_LIGHT)
    c.ellipse(322, 600, 196, 100, TEAL)
    c.arc(322, 600, 196, 100, math.radians(200), math.radians(340),
          10, TEAL_DARK)
    # Sensor turret with a glowing red eye, cowboy hat tipped over it.
    c.outlined_ellipse(262, 512, 74, 52, TEAL_DARK, grow=7)
    c.ellipse(262, 500, 52, 34, (32, 54, 66))
    c.ellipse(262, 500, 17, 17, RED)
    c.ellipse(256, 494, 6, 6, (255, 255, 255))
    cowboy_hat(c, 252, 462, 1.05, -0.10)
    # Face on the front panel: both eyes locked on the sock (to the right).
    angry_eye(c, 392, 622, 34, look=1)
    angry_eye(c, 472, 622, 34, look=1)
    # Gritted vent grille for a mouth.
    c.rect(398, 688, 492, 724, UMBER)
    c.rect(404, 694, 486, 718, (255, 255, 255))
    for x in range(424, 486, 20):
        c.rect(x, 694, x + 6, 718, UMBER)
    c.rect(404, 703, 486, 709, UMBER)
    # Side brush spun out toward the sock like a drawn six-shooter hand.
    hub = (556, 742)
    for angle in (-0.9, -0.35, 0.25, 0.85):
        tip = (hub[0] + int(104 * math.cos(angle)),
               hub[1] + int(104 * math.sin(angle)))
        c.thick_line(hub[0], hub[1], tip[0], tip[1], 15, UMBER)
        c.thick_line(hub[0], hub[1], tip[0], tip[1], 9, (250, 196, 60))
        c.ellipse(tip[0], tip[1], 13, 13, RED)
    c.outlined_ellipse(hub[0], hub[1], 30, 30, TEAL_DARK, grow=6)
    # Top-deck controls (power button and dust-bin seam) instead of
    # wheels, so the disc reads as a robot vacuum and never as a car.
    c.arc(322, 600, 150, 74, math.radians(205), math.radians(335),
          8, TEAL_DARK)
    c.outlined_ellipse(150, 612, 24, 24, (250, 196, 60), grow=5)
    c.thick_line(150, 598, 150, 614, 7, UMBER)
    c.arc(150, 612, 13, 13, math.radians(-50), math.radians(230), 6, UMBER)
    for x in (196, 232):
        c.ellipse(x, 566, 11, 11, (250, 196, 60))
    c.arc(322, 662, 246, 154, math.radians(24), math.radians(156),
          10, UMBER)
    # Dust puffs kicked up behind it.
    for x, y, r in ((66, 742, 34), (104, 700, 26), (52, 676, 20)):
        c.ellipse(x, y, r, int(r * 0.72), DUST, 0.85)


def draw_sock(c):
    """One lone sock standing its ground, right rival, toe planted."""
    c.ellipse(800, 852, 168, 40, (90, 40, 26), 0.45)          # shadow
    # Body: tall leg flowing into a heel and a long defiant toe.
    body = [(706, 318), (842, 318), (842, 612), (852, 676), (916, 700),
            (946, 744), (930, 796), (856, 812), (742, 812), (700, 768),
            (706, 640)]
    c.polygon([(x + (7 if x > 780 else -7), y + 6) for x, y in body], UMBER)
    c.polygon(body, CREAM)
    # Striped cuff at the top of the leg.
    c.rect(706, 318, 842, 362, RED)
    c.rect(706, 374, 842, 404, TEAL)
    c.rect(706, 416, 842, 440, RED)
    for x in range(722, 842, 24):                    # ribbed knit lines
        c.thick_line(x, 452, x, 640, 5, (226, 205, 168))
    # Red heel and toe cap, outlined where they meet the cream knit.
    c.ellipse(726, 716, 36, 56, RED, rot=0.35)
    c.ellipse(902, 750, 44, 54, RED, rot=-0.25)
    c.arc(864, 748, 40, 54, math.radians(-72), math.radians(78), 8, UMBER)
    # A stitched patch low on the leg says this sock has survived many
    # wash cycles; it sits clear of the mouth so the glare stays readable.
    c.rect(724, 606, 786, 664, (120, 178, 92))
    for i in range(4):
        c.thick_line(724 + i * 18, 606, 732 + i * 18, 618, 5, UMBER)
        c.thick_line(724 + i * 18, 664, 732 + i * 18, 652, 5, UMBER)
    # Face glaring back at the vacuum (to the left), mouth set in a line.
    angry_eye(c, 752, 486, 27, look=-1)
    angry_eye(c, 816, 486, 27, look=-1)
    c.polyline([(748, 556), (772, 544), (796, 556), (820, 544)], 10, UMBER)
    cowboy_hat(c, 776, 306, 0.92, 0.12)
    # Dust ring where the toe digs into the rug.
    for x, y, r in ((916, 826, 30), (856, 844, 24), (962, 800, 20)):
        c.ellipse(x, y, r, int(r * 0.66), DUST, 0.9)


def draw_tumbleweed(c):
    """The classic duel prop, rolling through the gap between rivals."""
    cx, cy, r = 612, 818, 52
    c.ellipse(cx, cy + 44, 62, 14, (90, 40, 26), 0.4)
    for i in range(9):
        a = i * math.pi / 4.5
        c.arc(cx + int(16 * math.cos(a * 2)), cy + int(12 * math.sin(a * 2)),
              r - (i % 3) * 12, r - (i % 4) * 10,
              a, a + 4.4, 7, (172, 118, 58))
    for x, y in ((540, 852), (500, 872), (690, 860)):
        c.ellipse(x, y, 26, 12, DUST, 0.8)


def render():
    c = Canvas()
    draw_room(c)
    draw_vacuum(c)
    draw_sock(c)
    draw_tumbleweed(c)
    return c


def encode_png(c):
    raw = bytearray()
    stride = c.w * 3
    for y in range(c.h):
        raw.append(0)                                # filter: none
        raw.extend(c.px[y * stride:(y + 1) * stride])

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def write_entry(data):
    candidates = []
    if os.environ.get("OUTPUT_PATH"):
        candidates.append(Path(os.environ["OUTPUT_PATH"]))
    candidates.append(Path("/output/entry.png"))
    candidates.append(Path.cwd() / "entry.png")
    last_error = None
    for destination in candidates:
        try:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(data)
            return destination
        except OSError as error:
            last_error = error
    raise RuntimeError(f"could not write entry anywhere: {last_error}")


def main():
    data = encode_png(render())
    if len(data) > 1_048_576:
        raise ValueError(f"PNG is {len(data)} bytes, gate allows 1048576")
    destination = write_entry(data)
    print(f"wrote {W}x{H} PNG, {len(data)} bytes, to {destination}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
