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
    cols = [(235,70,80),(250,180,40),(60,170,90),(70,130,230),(170,90,210),
            (245,110,160),(40,190,190),(250,120,60)]
    for row in range(4):
        yb = 300 + row * 165          # shelf board y
        x = x0 + 18
        while x < x1 - 42:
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
    d.ellipse([596, 118, 662, 184], fill=(255, 238, 170))          # moon
    d.ellipse([620, 108, 676, 172], fill=NAVY)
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
    rr(d, [548, 618, 622, 656], 8, fill=WHITE, outline=INK, width=4)  # name tag
    d.ellipse([564, 630, 584, 650], fill=ORANGE)
    d.rectangle([590, 634, 614, 640], fill=TEAL_D)
    d.rectangle([590, 644, 608, 650], fill=(160, 160, 160))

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
    # brows, flat / unimpressed
    d.line([392, 350, 484, 360], fill=INK, width=9)
    d.line([632, 350, 540, 360], fill=INK, width=9)

    # nose + flat tired mouth
    d.polygon([(492, 482), (532, 482), (512, 506)], fill=(230, 90, 110), outline=INK)
    d.line([512, 506, 512, 522], fill=INK, width=6)
    d.line([476, 534, 548, 534], fill=INK, width=8)
    # whiskers
    for s in (-1, 1):
        for dy, tilt in ((-18, -22), (6, 0), (30, 22)):
            d.line([512+s*70, 500+dy, 512+s*196, 500+dy+tilt], fill=(120, 100, 90), width=5)

    # ---- counter ----
    rr(d, [238, 716, 786, 742], 12, fill=(255, 250, 235), outline=INK, width=6)
    rr(d, [258, 742, 766, 972], 16, fill=TEAL, outline=TEAL_D, width=8)
    for x in range(300, 740, 88):
        d.rectangle([x, 770, x+52, 940], outline=TEAL_L, width=6)
    rr(d, [438, 806, 586, 884], 14, fill=TEAL_D, outline=TEAL_L, width=5)
    d.text((512, 845), "24h", font=font(52), fill=(255, 230, 150), anchor="mm")

    # left paw on scanner + snack being scanned
    rr(d, [292, 648, 420, 722], 14, fill=(52, 58, 72), outline=INK, width=6)
    rr(d, [312, 664, 400, 700], 8, fill=(255, 70, 70))
    for i in range(3):
        d.arc([330-i*16, 612-i*16, 382+i*16, 664+i*16], 200, 340, fill=(255, 90, 90), width=6)
    d.ellipse([338, 612, 430, 684], fill=ORANGE, outline=INK, width=7)  # paw
    for dx in (-26, 0, 26):
        d.line([384+dx, 622, 384+dx, 646], fill=ORANGE_D, width=7)
    rr(d, [252, 640, 316, 716], 8, fill=(250, 180, 40), outline=INK, width=5)  # crisp packet
    d.ellipse([266, 656, 302, 692], fill=WHITE)

    # till with glowing screen (right)
    rr(d, [618, 600, 756, 722], 14, fill=(52, 58, 72), outline=INK, width=6)
    rr(d, [636, 618, 738, 682], 10, fill=(150, 255, 190), outline=INK, width=4)
    d.text((687, 650), "3:00", font=font(40), fill=TEAL_D, anchor="mm")
    for i in range(4):
        rr(d, [640+i*28, 692, 660+i*28, 710], 4, fill=WHITE)

    # right paw holding coffee cup, in front of counter edge
    rr(d, [640, 700, 716, 812], 12, fill=WHITE, outline=INK, width=6)
    d.rectangle([640, 742, 716, 786], fill=(180, 110, 60))
    rr(d, [632, 684, 724, 710], 10, fill=(120, 80, 50), outline=INK, width=5)
    d.ellipse([596, 724, 676, 792], fill=ORANGE, outline=INK, width=7)  # paw gripping
    for dy in (-18, 4, 26):
        d.line([612, 758+dy, 640, 758+dy], fill=ORANGE_D, width=7)
    for sx in (648, 710):  # steam curls at the screen edges, 3:00 stays readable
        d.arc([sx-12, 626, sx+12, 660], 270, 90, fill=(130, 170, 185), width=6)
        d.arc([sx-12, 598, sx+12, 632], 90, 270, fill=(130, 170, 185), width=6)

    # comic detail: price sticker stuck on the left ear, unnoticed
    d.polygon([(372, 238), (428, 218), (442, 262), (386, 282)],
              fill=(255, 220, 70), outline=INK)
    d.ellipse([398, 240, 414, 256], fill=WHITE, outline=INK, width=3)
    # sleepy Zzz drifting from the cap
    d.text((658, 302), "z", font=font(44), fill=(255, 255, 255), anchor="mm")
    d.text((686, 258), "Z", font=font(58), fill=(255, 255, 255), anchor="mm")
    # striped tail curling round the left end of the counter
    d.arc([196, 640, 330, 880], 90, 300, fill=ORANGE, width=42)
    d.arc([196, 640, 330, 880], 90, 300, fill=INK, width=3)
    for a in (150, 200, 250):
        x = 263 + 67 * math.cos(math.radians(a)); y = 760 + 120 * math.sin(math.radians(a))
        d.line([x-14, y, x+14, y], fill=ORANGE_D, width=9)
    d.ellipse([238, 624, 292, 678], fill=ORANGE_L, outline=INK, width=5)  # tail tip
    # warm hanging lamps over the shelves
    for lx in (147, 877):
        d.line([lx, 0, lx, 74], fill=INK, width=5)
        d.polygon([(lx-52, 118), (lx+52, 118), (lx+26, 74), (lx-26, 74)],
                  fill=(255, 190, 60), outline=INK)
        d.ellipse([lx-20, 112, lx+20, 142], fill=(255, 240, 180), outline=INK, width=4)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, "PNG")
    print(OUT, img.size, os.path.getsize(OUT))

if __name__ == "__main__":
    main()
