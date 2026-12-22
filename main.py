#!/usr/bin/env python3
"""Cat Night Shift - one image entry. Draws /output/entry.png (1024x1024)."""
import os, math, random
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
OUT = "/output/entry.png"

# palette
CREAM = (255, 243, 214)
WALL = (255, 236, 195)
TEAL = (0, 150, 150)
TEAL_D = (0, 105, 115)
TEAL_L = (120, 220, 205)
NAVY = (24, 42, 92)
ORANGE = (245, 145, 45)
ORANGE_D = (205, 105, 25)
ORANGE_L = (255, 190, 110)
CREAM_FUR = (255, 230, 195)
PINK = (245, 140, 150)
INK = (45, 38, 35)
WHITE = (255, 255, 255)

def font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size=size)

def rr(d, box, r, **kw):
    d.rounded_rectangle(box, radius=r, **kw)

def shelf(d, x0, x1, seed):
    rng = random.Random(seed)
    # upright
    rr(d, [x0, 150, x1, 880], 18, fill=(255, 250, 235), outline=TEAL_D, width=8)
    cols = [(215,110,115),(235,185,95),(110,185,135),(115,155,215),
            (185,135,205),(230,150,180),(95,195,190),(235,155,105)]
    for row in range(4):
        yb = 300 + row * 165          # shelf board y
        x = x0 + 18
        while x < x1 - 42:
            if rng.random() < 0.14:   # occasional sold-out gap, breaks the grid
                x += rng.choice([38, 52])
                continue
            w = rng.choice([34, 40, 46, 52])
            h = rng.choice([82, 96, 110, 122])
            c = rng.choice(cols)
            if rng.random() < 0.35:   # bottle
                rr(d, [x+6, yb-h, x+w-6, yb-6], 12, fill=c, outline=INK, width=3)
                d.rectangle([x+w//2-7, yb-h-16, x+w//2+7, yb-h+4], fill=c, outline=INK, width=3)
                d.ellipse([x+12, yb-h+22, x+w-12, yb-h+52], fill=WHITE)
            else:                     # snack box
                rr(d, [x, yb-h, x+w, yb-6], 6, fill=c, outline=INK, width=3)
                d.ellipse([x+8, yb-h+14, x+w-8, yb-h+48], fill=WHITE)
                d.rectangle([x+8, yb-42, x+w-8, yb-30], fill=WHITE)
            x += w + 10
        d.rectangle([x0+8, yb-8, x1-8, yb+8], fill=TEAL, outline=TEAL_D, width=3)

def main():
    img = Image.new("RGB", (W, H), WALL)
    d = ImageDraw.Draw(img, "RGBA")

    # wall gradient bands + floor
    for i in range(24):
        t = i / 23
        col = tuple(int(WALL[k] + (TEAL_L[k]-WALL[k]) * t * 0.45) for k in range(3))
        d.rectangle([0, i*32, W, i*32+32], fill=col)
    d.rectangle([0, 880, W, H], fill=(0, 125, 130))
    for x in range(0, W, 128):
        d.polygon([(x, H), (x+64, 880), (x+128, 880), (x+64, H)], fill=(0, 140, 145))

    # night window behind cat (arch)
    d.pieslice([322, 60, 702, 440], 180, 360, fill=NAVY, outline=TEAL_D, width=10)
    d.rectangle([322, 250, 702, 560], fill=NAVY)
    d.rectangle([322, 250, 702, 560], outline=TEAL_D, width=10)
    rng = random.Random(7)
    for _ in range(46):
        x, y = rng.randint(345, 680), rng.randint(95, 520)
        r = rng.choice([3, 4, 5])
        d.ellipse([x-r, y-r, x+r, y+r], fill=(255, 240, 170))
    # crescent moon as one polygon, so no mask spills past the arch
    moon = [(620 + 34 * math.cos(math.radians(t)), 152 + 34 * math.sin(math.radians(t)))
            for t in range(-82, -326, -6)]
    moon += [(638 + 30 * math.cos(math.radians(t)), 144 + 30 * math.sin(math.radians(t)))
             for t in range(68, 246, 6)]
    d.polygon(moon, fill=(255, 238, 170))
    d.line([512, 70, 512, 560], fill=TEAL_D, width=8)
    d.line([322, 330, 702, 330], fill=TEAL_D, width=8)

    # shelves both sides
    shelf(d, 26, 268, 11)
    shelf(d, 756, 998, 23)

    # hanging OPEN sign
    d.line([512, 0, 512, 46], fill=INK, width=5)
    rr(d, [422, 46, 602, 112], 30, fill=(255, 90, 90), outline=WHITE, width=6)
    d.text((512, 79), "OPEN", font=font(42), fill=WHITE, anchor="mm")

    # clock showing 3 (top-left of window)
    cx, cy, r = 352, 150, 52
    d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=WHITE, outline=TEAL_D, width=8)
    for a in range(0, 360, 30):
        x1 = cx + (r-14) * math.sin(math.radians(a)); y1 = cy - (r-14) * math.cos(math.radians(a))
        x2 = cx + (r-6) * math.sin(math.radians(a));  y2 = cy - (r-6) * math.cos(math.radians(a))
        d.line([x1, y1, x2, y2], fill=INK, width=4)
    d.line([cx, cy, cx, cy-34], fill=INK, width=7)        # minute up
    d.line([cx, cy, cx+34, cy], fill=(230, 60, 60), width=9)  # hour at 3
    d.ellipse([cx-7, cy-7, cx+7, cy+7], fill=INK)

    # ---- CAT (dominant centre) ----
    # torso / apron behind counter
    rr(d, [372, 540, 652, 760], 70, fill=ORANGE, outline=INK, width=7)
    d.polygon([(430, 560), (594, 560), (630, 760), (394, 760)], fill=TEAL, outline=INK)
    d.line([430, 560, 512, 650], fill=TEAL_D, width=10)
    d.line([594, 560, 512, 650], fill=TEAL_D, width=10)
    rr(d, [500, 618, 574, 656], 8, fill=WHITE, outline=INK, width=4)  # name tag
    d.ellipse([516, 630, 536, 650], fill=ORANGE)
    d.rectangle([542, 634, 566, 640], fill=TEAL_D)
    d.rectangle([542, 644, 560, 650], fill=(160, 160, 160))

    # ears
    d.polygon([(382, 330), (408, 178), (500, 268)], fill=ORANGE, outline=INK)
    d.polygon([(642, 330), (616, 178), (524, 268)], fill=ORANGE, outline=INK)
    d.polygon([(404, 300), (418, 222), (464, 272)], fill=PINK)
    d.polygon([(620, 300), (606, 222), (560, 272)], fill=PINK)

    # head
    d.ellipse([342, 240, 682, 580], fill=ORANGE, outline=INK, width=8)
    # cheeks / muzzle
    d.ellipse([422, 440, 602, 572], fill=CREAM_FUR)
    # forehead stripes
    for dx in (-64, -22, 22, 64):
        d.line([512+dx, 262, 512+dx, 312], fill=ORANGE_D, width=13)
    for s in (-1, 1):  # cheek stripes
        for i, yy in enumerate((400, 440, 480)):
            d.line([512+s*150, yy, 512+s*112, yy+10], fill=ORANGE_D, width=10)

    # teal cap
    d.pieslice([392, 196, 632, 380], 180, 360, fill=TEAL, outline=INK, width=6)
    d.rectangle([392, 282, 632, 300], fill=TEAL)
    rr(d, [452, 288, 572, 322], 16, fill=TEAL_D, outline=INK, width=5)  # brim
    d.ellipse([492, 218, 532, 258], fill=(255, 205, 60), outline=INK, width=4)

    # half-lidded tired eyes (big, thumbnail-readable)
    for ex in (438, 586):
        d.ellipse([ex-46, 368, ex+46, 452], fill=WHITE, outline=INK, width=6)
        d.ellipse([ex-20, 392, ex+20, 448], fill=INK)
        d.ellipse([ex-8, 398, ex+8, 414], fill=WHITE)
        d.rectangle([ex-50, 362, ex+50, 404], fill=ORANGE)       # heavy lid
        d.line([ex-48, 404, ex+48, 404], fill=INK, width=8)
        d.arc([ex-40, 440, ex+40, 478], 20, 160, fill=ORANGE_D, width=5)  # eye bag
    # brows: soft raised arcs over the heavy lids, tired not angry
    d.arc([398, 330, 482, 380], 195, 345, fill=INK, width=9)
    d.arc([542, 330, 626, 380], 195, 345, fill=INK, width=9)

    # nose + strained polite small smile
    d.polygon([(492, 482), (532, 482), (512, 506)], fill=(230, 90, 110), outline=INK)
    d.line([512, 506, 512, 518], fill=INK, width=6)
    d.arc([484, 508, 540, 550], 20, 160, fill=INK, width=7)
    d.line([466, 526, 480, 534], fill=INK, width=6)
    d.line([558, 526, 544, 534], fill=INK, width=6)
    # whiskers
    for s in (-1, 1):
        for dy, tilt in ((-18, -22), (6, 0), (30, 22)):
            d.line([512+s*70, 500+dy, 512+s*196, 500+dy+tilt], fill=(120, 100, 90), width=5)

    # ---- counter ----
    rr(d, [218, 716, 822, 742], 12, fill=(255, 250, 235), outline=INK, width=6)
    rr(d, [238, 742, 802, 972], 16, fill=TEAL, outline=TEAL_D, width=8)
    for x in range(280, 760, 88):
        d.rectangle([x, 770, x+52, 940], outline=TEAL_L, width=6)
    rr(d, [438, 806, 586, 884], 14, fill=TEAL_D, outline=TEAL_L, width=5)
    d.text((512, 845), "24h", font=font(52), fill=(255, 230, 150), anchor="mm")

    # tail curls round the counter end and grips the fish snack's fin
    tail = [(302, 834), (240, 792), (212, 714), (226, 650), (262, 620)]
    d.line(tail, fill=INK, width=48, joint="curve")
    d.line(tail, fill=ORANGE, width=38, joint="curve")
    d.ellipse([238, 596, 286, 644], fill=INK)      # rounded tail tip
    d.ellipse([243, 601, 281, 639], fill=ORANGE)
    d.ellipse([278, 810, 326, 858], fill=INK)      # rounded hanging end
    d.ellipse([283, 815, 321, 853], fill=ORANGE)
    for tx, ty in ((232, 752), (222, 694)):
        d.line([tx-16, ty+8, tx+16, ty-8], fill=ORANGE_D, width=10)

    # big scanner with red glass, left of the till
    rr(d, [285, 668, 465, 724], 14, fill=(52, 58, 72), outline=INK, width=6)
    rr(d, [312, 680, 440, 710], 8, fill=(255, 60, 60), outline=INK, width=4)
    d.line([328, 695, 424, 695], fill=(255, 190, 190), width=6)
    # scan beam rising from the glass to the barcode
    d.polygon([(360, 672), (442, 672), (452, 694), (350, 694)], fill=(255, 60, 60, 90))

    # forearm reaching in from the torso, behind the snack
    d.line([392, 668, 360, 580], fill=INK, width=60)
    d.line([392, 668, 360, 580], fill=ORANGE, width=50)

    # oversized fish-shaped snack held barcode-down over the scanner
    d.polygon([(322, 630), (256, 570), (274, 630), (256, 690)], fill=TEAL, outline=INK)
    d.polygon([(398, 584), (438, 548), (452, 592)], fill=TEAL, outline=INK)  # top fin
    d.ellipse([302, 572, 488, 688], fill=(250, 190, 60), outline=INK, width=7)
    d.arc([398, 592, 452, 668], 100, 260, fill=ORANGE_D, width=6)            # gill
    d.ellipse([438, 598, 470, 630], fill=WHITE, outline=INK, width=4)        # eye
    d.ellipse([450, 607, 464, 621], fill=INK)
    d.arc([452, 626, 486, 656], 300, 80, fill=INK, width=5)                  # fish mouth
    # barcode patch on the belly, stripes facing the red glass
    rr(d, [350, 628, 440, 674], 6, fill=WHITE, outline=INK, width=4)
    bx = 360
    for bw in (6, 3, 9, 3, 5, 10, 3, 6, 4, 8):
        d.rectangle([bx, 636, bx+bw, 666], fill=INK)
        bx += bw + 5

    # enlarged paw on the fish's back, sliding it across the glass
    d.ellipse([296, 518, 408, 596], fill=ORANGE, outline=INK, width=7)
    for dx in (-34, 0, 34):
        d.line([352+dx, 532, 352+dx, 566], fill=ORANGE_D, width=8)

    # receipt paper poking out of the till top, behind the body
    d.polygon([(692, 612), (700, 524), (752, 532), (748, 612)],
              fill=WHITE, outline=INK)
    for i, ly in enumerate((552, 572, 592)):
        d.line([706, ly, 740 - (i % 2) * 12, ly + 2], fill=(150, 150, 150), width=5)

    # right arm from the shoulder, passing behind the till to the coffee paw
    arm = [(608, 568), (688, 668), (740, 708)]
    d.line(arm, fill=INK, width=46, joint="curve")
    d.line(arm, fill=ORANGE, width=37, joint="curve")

    # till: dark screen, pale price readout, keypad grid below
    rr(d, [596, 592, 736, 724], 14, fill=(52, 58, 72), outline=INK, width=6)
    rr(d, [612, 606, 720, 664], 10, fill=(16, 30, 36), outline=INK, width=4)
    d.text((666, 636), "$4.20", font=font(40), fill=(190, 255, 210), anchor="mm")
    for row in range(2):
        for col in range(4):
            bx0, by0 = 614 + col * 27, 674 + row * 22
            key = (255, 205, 60) if (row, col) == (1, 3) else (235, 240, 240)
            rr(d, [bx0, by0, bx0 + 21, by0 + 16], 4, fill=key, outline=INK, width=3)

    # coffee resting on the counter beside the till, steam clear of the screen
    for sx in (766, 792):
        d.arc([sx-11, 592, sx+11, 624], 270, 90, fill=(130, 170, 185), width=6)
        d.arc([sx-11, 564, sx+11, 596], 90, 270, fill=(130, 170, 185), width=6)
    rr(d, [742, 632, 806, 718], 10, fill=WHITE, outline=INK, width=6)
    d.rectangle([742, 664, 806, 696], fill=(180, 110, 60))
    rr(d, [736, 616, 812, 640], 9, fill=(120, 80, 50), outline=INK, width=5)
    # wrist emerging from behind the till to a paw resting against the cup
    d.line([728, 712, 748, 706], fill=INK, width=40)
    d.line([728, 712, 748, 706], fill=ORANGE, width=31)
    d.ellipse([718, 682, 774, 730], fill=ORANGE, outline=INK, width=7)
    for dy in (-14, 4, 20):
        d.line([732, 706+dy, 756, 706+dy], fill=ORANGE_D, width=7)

    # comic detail: price sticker stuck on the left ear, unnoticed
    d.polygon([(372, 238), (428, 218), (442, 262), (386, 282)],
              fill=(255, 220, 70), outline=INK)
    d.ellipse([398, 240, 414, 256], fill=WHITE, outline=INK, width=3)
    # warm hanging lamps over the shelves
    for lx in (147, 877):
        d.line([lx, 0, lx, 74], fill=INK, width=5)
        d.polygon([(lx-52, 118), (lx+52, 118), (lx+26, 74), (lx-26, 74)],
                  fill=(255, 190, 60), outline=INK)
        d.ellipse([lx-20, 112, lx+20, 142], fill=(255, 240, 180), outline=INK, width=4)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, "PNG")
    os.chmod(OUT, 0o644)
    print(OUT, img.size, os.path.getsize(OUT))

if __name__ == "__main__":
    main()
