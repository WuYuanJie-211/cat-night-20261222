#!/usr/bin/env python3
"""One Image: a cat working the night shift at a convenience store.

Draws a 1024x1024 PNG to /output/entry.png using only Pillow.
No external assets; everything is vector shapes drawn in code.
"""
import os
import stat

from PIL import Image, ImageDraw, ImageFont

SS = 2  # supersampling factor, downscaled at the end for smooth edges
W = H = 1024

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


def font(size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    ):
        if os.path.exists(path):
            return ImageFont.truetype(path, size * SS)
    return ImageFont.load_default()


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * SS, H * SS), CREAM)
        self.d = ImageDraw.Draw(self.img)

    def s(self, box):
        return [v * SS for v in box]

    def rr(self, box, radius, fill, outline=None, width=1):
        self.d.rounded_rectangle(
            self.s(box), radius=radius * SS, fill=fill,
            outline=outline, width=width * SS if outline else 1)

    def rect(self, box, fill, outline=None, width=1):
        self.d.rectangle(self.s(box), fill=fill, outline=outline,
                         width=width * SS if outline else 1)

    def ell(self, box, fill, outline=None, width=1):
        self.d.ellipse(self.s(box), fill=fill, outline=outline,
                       width=width * SS if outline else 1)

    def line(self, pts, fill, width=4):
        self.d.line([(x * SS, y * SS) for x, y in pts], fill=fill,
                    width=width * SS, joint="curve")

    def poly(self, pts, fill, outline=None, width=1):
        p = [(x * SS, y * SS) for x, y in pts]
        self.d.polygon(p, fill=fill)
        if outline:
            self.d.line(p + [p[0]], fill=outline, width=width * SS, joint="curve")

    def arc(self, box, start, end, fill, width=4):
        self.d.arc(self.s(box), start, end, fill=fill, width=width * SS)

    def text(self, cx, cy, s, size, fill):
        f = font(size)
        self.d.text((cx * SS, cy * SS), s, font=f, fill=fill, anchor="mm")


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
    d = c.d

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
        import math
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
    c.pieslice = None
    d.pieslice(c.s([356, 168, 668, 420]), 180, 360, fill=TEAL,
               outline=INK, width=6 * SS)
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

    return c.img.resize((W, H), Image.LANCZOS)


def main():
    img = draw()
    os.makedirs("/output", exist_ok=True)
    path = "/output/entry.png"
    img.save(path, format="PNG", optimize=True)
    os.chmod(path, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)


if __name__ == "__main__":
    main()
