#!/usr/bin/env python3
"""One Image: a cat working the night shift at a convenience store.

Draws a 1024x1024 PNG to /output/entry.png (or $MAKEFUN_OUTPUT_DIR)
using only the Python standard library: a small scanline rasterizer,
a hand-drawn bitmap font for the three signs, and a hand-packed PNG
encoder. No external assets; everything is vector shapes drawn in code.
Rendered at 2x and box-downsampled for smooth edges.
"""
import math
import os
import stat
import struct
import zlib

SS = 2  # supersampling factor, downscaled at the end for smooth edges
W = H = 1024
SW = W * SS
SH = H * SS

# palette
CREAM = (252, 240, 205)
CREAM2 = (244, 228, 178)
TEAL = (0, 128, 128)
TEAL_D = (0, 105, 110)
TEAL_L = (64, 178, 175)
NAVY = (18, 38, 84)
INK = (38, 30, 28)
ORANGE = (245, 146, 32)
ORANGE_D = (214, 110, 18)
MUZZLE = (255, 236, 205)
WHITE = (255, 252, 244)
RED = (232, 64, 64)
YELLOW = (250, 190, 40)
PINK = (244, 130, 160)

# 6x8 bitmap glyphs for the only strings the picture needs.
GLYPHS = {
    "O": (".####.", "#....#", "#....#", "#....#",
          "#....#", "#....#", "#....#", ".####."),
    "P": ("#####.", "#....#", "#....#", "#####.",
          "#.....", "#.....", "#.....", "#....."),
    "E": ("######", "#.....", "#.....", "#####.",
          "#.....", "#.....", "#.....", "######"),
    "N": ("#....#", "##...#", "#.#..#", "#..#.#",
          "#...##", "#....#", "#....#", "#....#"),
    "2": (".####.", "#....#", ".....#", "....#.",
          "...#..", "..#...", ".#....", "######"),
    "4": ("....#.", "...##.", "..#.#.", ".#..#.",
          "######", "....#.", "....#.", "....#."),
    "h": ("#.....", "#.....", "#.....", "#####.",
          "#....#", "#....#", "#....#", "#....#"),
    "$": ("..#...", ".#####", "#.#...", ".###..",
          "..#.#.", "#####.", "..#...", "..#..."),
    ".": ("......", "......", "......", "......",
          "......", "......", ".##...", ".##..."),
    "0": (".####.", "#....#", "#....#", "#....#",
          "#....#", "#....#", "#....#", ".####."),
}
# advance per glyph, in glyph-cell units (the dot is narrow)
ADVANCE = {".": 3.5}


def _px(v):
    return int(round(v * SS))


class Canvas:
    """Tiny RGB rasterizer over a bytearray, coordinates in 1024 space."""

    def __init__(self):
        self.pix = bytearray(bytes(CREAM) * (SW * SH))
        self._cache = {}

    # -- low level -----------------------------------------------------
    def _span(self, y, x0, x1, color):
        if y < 0 or y >= SH:
            return
        if x0 < 0:
            x0 = 0
        if x1 > SW:
            x1 = SW
        if x1 <= x0:
            return
        pat = self._cache.get(color)
        if pat is None:
            pat = self._cache[color] = bytes(color)
        base = (y * SW + x0) * 3
        self.pix[base:base + (x1 - x0) * 3] = pat * (x1 - x0)

    def _fill_spans(self, spans, color):
        for y, x0, x1 in spans:
            self._span(y, x0, x1, color)

    def _ring(self, outer, inner, color):
        """Paint outer spans minus inner spans, row by row."""
        inner_by_y = {y: (x0, x1) for y, x0, x1 in inner}
        for y, x0, x1 in outer:
            hole = inner_by_y.get(y)
            if hole is None:
                self._span(y, x0, x1, color)
            else:
                self._span(y, x0, hole[0], color)
                self._span(y, hole[1], x1, color)

    # -- span generators (supersampled pixel coords) -------------------
    @staticmethod
    def _rect_spans(x0, y0, x1, y1):
        return [(y, x0, x1) for y in range(y0, y1)]

    @staticmethod
    def _ell_spans(x0, y0, x1, y1):
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        rx, ry = (x1 - x0) / 2.0, (y1 - y0) / 2.0
        if rx <= 0 or ry <= 0:
            return []
        spans = []
        for y in range(y0, y1):
            dy = (y + 0.5 - cy) / ry
            if -1.0 < dy < 1.0:
                dx = rx * math.sqrt(1.0 - dy * dy)
                spans.append((y, int(math.floor(cx - dx)),
                              int(math.ceil(cx + dx))))
        return spans

    @staticmethod
    def _rr_spans(x0, y0, x1, y1, r):
        r = max(0.0, min(r, (x1 - x0) / 2.0, (y1 - y0) / 2.0))
        spans = []
        for y in range(y0, y1):
            if y < y0 + r:
                dy = (y0 + r) - (y + 0.5)
            elif y >= y1 - r:
                dy = (y + 0.5) - (y1 - r)
            else:
                dy = 0.0
            inset = r - math.sqrt(max(0.0, r * r - dy * dy)) if dy else 0.0
            spans.append((y, int(math.floor(x0 + inset)),
                          int(math.ceil(x1 - inset))))
        return spans

    def _shape(self, spans_fn, box, fill, outline, width, shrink):
        x0, y0, x1, y1 = (_px(box[0]), _px(box[1]),
                          _px(box[2]), _px(box[3]))
        outer = spans_fn(x0, y0, x1, y1)
        if fill is not None:
            self._fill_spans(outer, fill)
        if outline is not None:
            wpx = max(1, _px(width))
            inner = shrink(x0, y0, x1, y1, wpx)
            self._ring(outer, inner, outline)

    # -- public drawing API (1024-space coords) ------------------------
    def rect(self, box, fill, outline=None, width=1):
        self._shape(self._rect_spans, box, fill, outline, width,
                    lambda x0, y0, x1, y1, w: self._rect_spans(
                        x0 + w, y0 + w, x1 - w, y1 - w))

    def ell(self, box, fill, outline=None, width=1):
        self._shape(self._ell_spans, box, fill, outline, width,
                    lambda x0, y0, x1, y1, w: self._ell_spans(
                        x0 + w, y0 + w, x1 - w, y1 - w))

    def rr(self, box, radius, fill, outline=None, width=1):
        r = radius * SS
        self._shape(lambda x0, y0, x1, y1: self._rr_spans(x0, y0, x1, y1, r),
                    box, fill, outline, width,
                    lambda x0, y0, x1, y1, w: self._rr_spans(
                        x0 + w, y0 + w, x1 - w, y1 - w, max(0.0, r - w)))

    def line(self, pts, fill, width=4):
        """Thick polyline: each segment painted as a capsule."""
        r = width * SS / 2.0
        r2 = r * r
        sp = [(x * SS, y * SS) for x, y in pts]
        for (ax, ay), (bx, by) in zip(sp, sp[1:]):
            dx, dy = bx - ax, by - ay
            len2 = dx * dx + dy * dy
            x_lo = max(0, int(math.floor(min(ax, bx) - r)))
            x_hi = min(SW - 1, int(math.ceil(max(ax, bx) + r)))
            y_lo = max(0, int(math.floor(min(ay, by) - r)))
            y_hi = min(SH - 1, int(math.ceil(max(ay, by) + r)))
            for y in range(y_lo, y_hi + 1):
                py = y + 0.5
                run_start = None
                for x in range(x_lo, x_hi + 2):
                    inside = False
                    if x <= x_hi:
                        px = x + 0.5
                        if len2 == 0:
                            qx, qy = ax, ay
                        else:
                            t = ((px - ax) * dx + (py - ay) * dy) / len2
                            t = 0.0 if t < 0.0 else (1.0 if t > 1.0 else t)
                            qx, qy = ax + t * dx, ay + t * dy
                        ex, ey = px - qx, py - qy
                        inside = ex * ex + ey * ey <= r2
                    if inside and run_start is None:
                        run_start = x
                    elif not inside and run_start is not None:
                        self._span(y, run_start, x, fill)
                        run_start = None

    def poly(self, pts, fill, outline=None, width=1):
        if fill is not None:
            sp = [(x * SS, y * SS) for x, y in pts]
            ys = [p[1] for p in sp]
            for y in range(max(0, int(math.floor(min(ys)))),
                           min(SH, int(math.ceil(max(ys))))):
                py = y + 0.5
                hits = []
                for (ax, ay), (bx, by) in zip(sp, sp[1:] + sp[:1]):
                    if (ay <= py < by) or (by <= py < ay):
                        hits.append(ax + (py - ay) * (bx - ax) / (by - ay))
                hits.sort()
                for i in range(0, len(hits) - 1, 2):
                    self._span(y, int(math.floor(hits[i])),
                               int(math.ceil(hits[i + 1])), fill)
        if outline is not None:
            self.line(list(pts) + [pts[0]], outline, width)

    def _arc_pts(self, box, start, end):
        cx, cy = (box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0
        rx, ry = (box[2] - box[0]) / 2.0, (box[3] - box[1]) / 2.0
        steps = max(4, int(abs(end - start) / 3.0))
        return [(cx + rx * math.cos(math.radians(start +
                                                  (end - start) * i / steps)),
                 cy + ry * math.sin(math.radians(start +
                                                  (end - start) * i / steps)))
                for i in range(steps + 1)]

    def arc(self, box, start, end, fill, width=4):
        self.line(self._arc_pts(box, start, end), fill, width)

    def pieslice(self, box, start, end, fill, outline=None, width=1):
        cx, cy = (box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0
        pts = self._arc_pts(box, start, end)
        if fill is not None:
            self.poly([(cx, cy)] + pts, fill)
        if outline is not None:
            self.line(pts, outline, width)
            self.line([(cx, cy), pts[0]], outline, width)
            self.line([(cx, cy), pts[-1]], outline, width)

    def text(self, cx, cy, s, size, fill):
        unit = size / 11.5
        total = sum(ADVANCE.get(ch, 7.0) for ch in s) - 1.0
        x = cx - total * unit / 2.0
        y = cy - 4.0 * unit
        cell = unit * 1.25  # overlap cells a little for a bold stroke
        for ch in s:
            glyph = GLYPHS[ch]
            for row, line in enumerate(glyph):
                for col, mark in enumerate(line):
                    if mark == "#":
                        gx = x + col * unit
                        gy = y + row * unit
                        self.rect([gx, gy, gx + cell, gy + cell], fill)
            x += ADVANCE.get(ch, 7.0) * unit

    # byte offsets of the left pixel of each horizontal pair, per channel
    _PAIR_IDX = [6 * x + ch for x in range(W) for ch in range(3)]

    def finish(self):
        """Box-downsample the supersampled buffer to 1024x1024 RGB bytes.

        Each output byte averages the 2x2 block of supersampled bytes at
        (2x, 2y), (2x+1, 2y), (2x, 2y+1), (2x+1, 2y+1) for its channel.
        """
        stride = SW * 3
        mv = memoryview(self.pix)
        out = bytearray(W * H * 3)
        idx = self._PAIR_IDX
        for oy in range(H):
            r0 = mv[oy * 2 * stride:(oy * 2 + 1) * stride]
            r1 = mv[(oy * 2 + 1) * stride:(oy * 2 + 2) * stride]
            row = bytes((r0[i] + r0[i + 3] + r1[i] + r1[i + 3] + 2) // 4
                        for i in idx)
            out[oy * W * 3:(oy + 1) * W * 3] = row
        return bytes(out)


def draw_shelf(c, x0, seed):
    """One shelving unit packed with colourful packets and bottles."""
    x1 = x0 + 238
    c.rr([x0, 150, x1, 862], 16, WHITE, TEAL_D, 6)
    colors = [(96, 140, 220), (240, 150, 90), (110, 200, 130), (232, 110, 110),
              (244, 150, 190), (250, 200, 80), (90, 200, 200), (170, 130, 220)]
    rows = [292, 458, 624, 790]
    for ri, shelf_y in enumerate(rows):
        c.rect([x0 + 4, shelf_y, x1 - 4, shelf_y + 14], TEAL)
        xs = [x0 + 26, x0 + 96, x0 + 166]
        for ci, px in enumerate(xs):
            col = colors[(seed + ri * 3 + ci * 2) % len(colors)]
            top = shelf_y - 108 - ((ri + ci) % 3) * 12
            if (ri + ci + seed) % 2 == 0:  # bottle
                c.rr([px + 14, top + 22, px + 48, shelf_y], 12, col, INK, 3)
                c.rect([px + 24, top, px + 38, top + 26], col, INK, 3)
                c.ell([px + 20, top + 48, px + 42, top + 78], WHITE)
            else:  # packet / box
                c.rr([px, top + 10, px + 60, shelf_y], 6, col, INK, 3)
                c.ell([px + 14, top + 28, px + 46, top + 62], WHITE)
                c.rect([px + 14, shelf_y - 26, px + 46, shelf_y - 14], WHITE)


def draw():
    c = Canvas()

    # wall + floor
    c.rect([0, 0, W, 862], CREAM)
    c.rect([0, 700, W, 862], (226, 238, 205))
    c.rect([0, 862, W, H], TEAL_D)
    for i in range(-2, 12):
        x = i * 110
        c.poly([(x, H), (x + 60, 862), (x + 115, 862), (x + 55, H)], TEAL)

    # arched night window behind the cat
    c.rr([322, 78, 702, 640], 190, NAVY, TEAL_D, 7)
    c.rect([322, 300, 702, 640], NAVY)
    c.line([(322, 300), (322, 640)], TEAL_D, 7)
    c.line([(702, 300), (702, 640)], TEAL_D, 7)
    c.line([(512, 84), (512, 640)], TEAL_D, 5)
    c.line([(330, 250), (694, 250)], TEAL_D, 5)
    # stars + crescent moon
    stars = [(380, 150), (430, 120), (470, 175), (545, 130), (575, 180),
             (640, 205), (405, 215), (555, 225), (660, 150), (360, 255)]
    for sx, sy in stars:
        c.ell([sx - 5, sy - 5, sx + 5, sy + 5], (255, 240, 180))
    c.ell([572, 122, 628, 186], (255, 232, 150))
    c.ell([590, 114, 640, 178], NAVY)

    # hanging lamps
    for lx in (148, 876):
        c.line([(lx, 0), (lx, 74)], INK, 4)
        c.poly([(lx - 54, 122), (lx + 54, 122), (lx + 30, 72), (lx - 30, 72)],
               YELLOW, INK, 4)
        c.ell([lx - 20, 118, lx + 20, 146], None, INK, 4)

    # OPEN sign
    c.rr([422, 44, 602, 112], 34, RED, WHITE, 6)
    c.text(512, 79, "OPEN", 46, WHITE)

    # shelves both sides
    draw_shelf(c, 26, 0)
    draw_shelf(c, 760, 3)

    # wall clock showing 3:00
    c.ell([296, 96, 392, 192], WHITE, TEAL_D, 7)
    for ang in range(0, 360, 30):
        r1, r2 = 36, 42
        cx, cy = 344, 144
        c.line([(cx + r1 * math.cos(math.radians(ang)),
                 cy + r1 * math.sin(math.radians(ang))),
                (cx + r2 * math.cos(math.radians(ang)),
                 cy + r2 * math.sin(math.radians(ang)))], INK, 3)
    c.line([(344, 144), (344, 112)], INK, 6)          # minute hand up
    c.line([(344, 144), (372, 144)], RED, 7)          # hour hand at 3
    c.ell([337, 137, 351, 151], INK)

    # ---- cat body / apron (behind counter) ----
    c.poly([(372, 720), (404, 532), (620, 532), (652, 720)], TEAL, INK, 5)
    c.poly([(456, 720), (512, 572), (568, 720)], TEAL_L)
    c.line([(446, 548), (478, 640)], TEAL_D, 10)     # apron straps
    c.line([(578, 548), (546, 640)], TEAL_D, 10)
    # name badge
    c.rr([500, 618, 574, 652], 8, WHITE, INK, 3)
    c.ell([510, 624, 532, 646], ORANGE)
    c.rect([538, 628, 566, 636], TEAL)
    c.rect([538, 640, 558, 646], (170, 170, 170))

    # ---- cat head: big, instantly readable ----
    # ears: tall triangles peeking well clear of the cap
    c.poly([(362, 316), (388, 150), (486, 248)], ORANGE, INK, 7)
    c.poly([(662, 316), (636, 150), (538, 248)], ORANGE, INK, 7)
    c.poly([(392, 276), (406, 196), (454, 250)], PINK)
    c.poly([(632, 276), (618, 196), (570, 250)], PINK)
    # face
    c.ell([338, 238, 686, 580], ORANGE, INK, 7)
    # cheek stripes
    for sx, sy, ex in ((356, 402, 392), (352, 440, 390), (668, 402, 632),
                       (672, 440, 634)):
        c.line([(sx, sy), (ex, sy + 8)], ORANGE_D, 7)
    # muzzle
    c.ell([424, 428, 600, 562], MUZZLE)
    # teal cap
    c.pieslice([356, 168, 668, 420], 180, 360, TEAL, INK, 6)
    c.rr([452, 282, 572, 318], 18, TEAL_D, INK, 5)   # cap brim
    c.ell([492, 210, 532, 250], YELLOW, INK, 4)      # cap badge
    # price sticker stuck unnoticed on left ear
    c.poly([(368, 216), (430, 196), (446, 250), (384, 272)], YELLOW, INK, 4)
    c.ell([398, 222, 418, 242], WHITE, INK, 3)
    # sleepy brows
    c.arc([392, 330, 486, 386], 200, 340, INK, 8)
    c.arc([538, 330, 632, 386], 200, 340, INK, 8)
    # half-lidded eyes: white, dark pupil low, heavy lid line
    for ex0 in (394, 540):
        c.ell([ex0, 392, ex0 + 92, 458], WHITE, INK, 6)
        c.ell([ex0 + 24, 402, ex0 + 68, 456], INK)
        c.ell([ex0 + 32, 408, ex0 + 46, 424], WHITE)
        c.rect([ex0 - 4, 388, ex0 + 96, 410], ORANGE)       # drooping lid
        c.line([(ex0 - 4, 410), (ex0 + 96, 410)], INK, 7)   # lid edge
    # nose + tired little mouth
    c.poly([(494, 478), (530, 478), (512, 498)], (240, 90, 110), INK, 3)
    c.line([(512, 498), (512, 512)], INK, 4)
    c.arc([478, 496, 546, 540], 15, 165, INK, 5)
    # whiskers
    for wy, tilt in ((478, -8), (502, 0), (526, 10)):
        c.line([(318, wy + tilt), (446, wy)], (110, 95, 85), 4)
        c.line([(706, wy + tilt), (578, wy)], (110, 95, 85), 4)

    # ---- counter ----
    c.rr([238, 712, 786, 972], 18, TEAL, TEAL_D, 7)
    for px in (300, 392, 484, 576, 668):
        c.rr([px, 758, px + 62, 928], 6, None, TEAL_L, 5)
    c.rr([228, 692, 796, 726], 14, WHITE, INK, 5)    # counter top
    c.rr([440, 800, 584, 880], 16, TEAL_D, TEAL_L, 5)
    c.text(512, 842, "24h", 52, (255, 232, 150))

    # ---- scanner + fish snack (left of counter) ----
    c.rr([308, 656, 466, 706], 12, (52, 48, 60), INK, 5)
    c.rr([326, 672, 448, 694], 8, RED)               # scanner glow
    # tail curls round the counter, tip gripping the fish fin:
    # ink underlay first so the whole tail carries a clean outline
    tail = [(306, 596), (262, 622), (232, 672), (226, 742), (244, 810),
            (282, 852)]
    c.line(tail, INK, 54)
    c.line(tail, ORANGE, 42)
    for tx, ty in ((244, 664), (232, 736), (252, 800)):
        c.line([(tx - 15, ty - 13), (tx + 15, ty + 13)], ORANGE_D, 9)
    c.ell([258, 828, 312, 882], ORANGE, INK, 5)      # tail tip
    c.line([(274, 842), (296, 868)], ORANGE_D, 8)
    # fish-shaped snack, barcode down over the scanner
    c.poly([(324, 566), (272, 540), (288, 594), (272, 648), (324, 624)],
           TEAL_L, INK, 5)                            # fin / tail of fish
    c.ell([282, 576, 322, 616], ORANGE, INK, 5)      # tail tip grips fin
    c.ell([308, 536, 492, 660], YELLOW, INK, 6)      # fish body
    c.ell([438, 572, 472, 606], WHITE, INK, 4)       # fish eye
    c.ell([448, 582, 464, 598], INK)
    c.arc([414, 560, 462, 640], 100, 260, INK, 4)    # gill
    c.rr([352, 600, 448, 650], 4, WHITE, INK, 3)     # barcode label
    bx = 360
    widths = [5, 2, 3, 6, 2, 4, 2, 5, 3, 2, 6, 3]
    for bw in widths:
        c.rect([bx, 606, bx + bw, 644], INK)
        bx += bw + 4
    # paw sliding the snack across
    c.ell([306, 500, 428, 578], ORANGE, INK, 6)
    for tx in (340, 372, 404):
        c.line([(tx, 522), (tx, 552)], ORANGE_D, 6)

    # ---- till with $4.20 + receipt (right of counter) ----
    c.poly([(700, 520), (754, 528), (748, 620), (694, 612)], WHITE, INK, 4)
    for ry in (548, 570, 592):
        c.line([(708, ry), (740, ry + 3)], (170, 170, 170), 4)
    c.rr([596, 580, 744, 710], 14, (52, 48, 60), INK, 5)
    c.rr([610, 594, 730, 646], 8, (24, 40, 40))
    c.text(670, 621, "$4.20", 40, (150, 255, 190))
    for r in range(2):
        for col in range(4):
            c.rr([614 + col * 30, 658 + r * 24, 636 + col * 30,
                  674 + r * 24], 3, WHITE)
    c.rr([704, 682, 726, 698], 3, YELLOW)

    # coffee cup + other paw resting beside it
    c.poly([(748, 618), (812, 618), (804, 706), (756, 706)], WHITE, INK, 5)
    c.rr([742, 600, 818, 626], 8, (120, 80, 50), INK, 4)
    c.rect([752, 644, 808, 682], (150, 100, 62))
    for sx in (772, 796):                            # wavy steam
        c.line([(sx, 592), (sx - 7, 578), (sx + 7, 564), (sx, 550)],
               (150, 175, 175), 5)
    c.ell([712, 668, 776, 716], ORANGE, INK, 6)
    for tx in (732, 752):
        c.line([(tx, 684), (tx, 704)], ORANGE_D, 5)

    return c.finish()


def _chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data +
            struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def encode_png(rgb):
    stride = W * 3
    raw = b"".join(b"\x00" + rgb[y * stride:(y + 1) * stride]
                   for y in range(H))
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) +
            _chunk(b"IDAT", zlib.compress(raw, 9)) + _chunk(b"IEND", b""))


def main():
    png = encode_png(draw())
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(png)
    os.chmod(path, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)


if __name__ == "__main__":
    main()
