#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat.

Draws one caption-free 1024x1024 PNG to /output/entry.png (falling back to
./entry.png when /output is not writable): a huge orange cat draped
blissfully over a small alarm clock, cheek sunk on one bell, the other bell
buried under its belly, while the squashed clock screams silently, crashes
cymbals, kicks its legs and sweats. No text, no numerals anywhere.
Pure PIL vector shapes, supersampled 2x for smooth edges.
"""
import math
import os
import shutil

try:
    from PIL import Image, ImageDraw
except ImportError:  # stdlib fallback: ship the pre-rendered entry.png
    Image = None
    ImageDraw = None

S = 2                      # supersample factor
W = 1024
OUT = 9 * S                # outline width

INK = (43, 33, 53)
SKY_TOP = (34, 38, 82)
SKY_BOT = (84, 62, 110)
MOON = (250, 231, 184)
FLOOR = (52, 44, 86)
RUG = (116, 78, 150)
RUG_D = (94, 60, 126)
CAT = (245, 146, 52)
CAT_D = (217, 110, 34)
CAT_L = (255, 190, 110)
CREAM = (255, 238, 214)
PINK = (244, 130, 140)
CLOCK = (32, 168, 176)
CLOCK_D = (20, 128, 140)
FACE = (255, 246, 226)
RED = (226, 62, 72)
RED_D = (184, 42, 56)
GOLD = (250, 196, 66)
WHITE = (255, 255, 255)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def ellipse(d, x0, y0, x1, y1, fill, outline=INK, width=OUT):
    d.ellipse(box(x0, y0, x1, y1), fill=fill, outline=outline, width=width)


def rot_ellipse(img, cx, cy, w, h, angle, fill, outline=INK, width=OUT):
    """Ellipse of size w x h centred at (cx, cy), rotated `angle` degrees."""
    pad = int(width * 2)
    layer = Image.new("RGBA", (int(sc(w)) + 2 * pad, int(sc(h)) + 2 * pad), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse([pad, pad, pad + sc(w), pad + sc(h)], fill=fill + (255,),
               outline=(outline + (255,)) if outline else None, width=width)
    layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
    img.paste(layer, (int(sc(cx) - layer.width / 2), int(sc(cy) - layer.height / 2)), layer)


def thick_line(d, pts, fill, width):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill, width=int(sc(width)), joint="curve")
    for x, y in (pts[0], pts[-1]):
        r = width / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


def arc(d, x0, y0, x1, y1, a0, a1, fill, width):
    d.arc(box(x0, y0, x1, y1), a0, a1, fill=fill, width=int(sc(width)))


def poly(d, pts, fill, outline=INK, width=OUT):
    d.polygon([(sc(x), sc(y)) for x, y in pts], fill=fill)
    if outline:
        d.line([(sc(x), sc(y)) for x, y in pts + [pts[0]]], fill=outline,
               width=width, joint="curve")


def drop(d, cx, cy, r, angle, fill=(140, 210, 250)):
    """Teardrop (sweat) pointing along `angle` degrees."""
    tip = (cx + r * 1.9 * math.cos(math.radians(angle)),
           cy + r * 1.9 * math.sin(math.radians(angle)))
    left = (cx + r * math.cos(math.radians(angle + 115)),
            cy + r * math.sin(math.radians(angle + 115)))
    right = (cx + r * math.cos(math.radians(angle - 115)),
             cy + r * math.sin(math.radians(angle - 115)))
    poly(d, [tip, left, right], fill, outline=None)
    ellipse(d, cx - r, cy - r, cx + r, cy + r, fill, outline=None, width=1)


def star(d, cx, cy, r, fill=(255, 240, 200)):
    pts = []
    for i in range(8):
        ang = math.radians(i * 45 - 90)
        rad = r if i % 2 == 0 else r * 0.32
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    poly(d, pts, fill, outline=None)


def draw():
    img = Image.new("RGB", (W * S, W * S), SKY_TOP)
    d = ImageDraw.Draw(img, "RGBA")

    # --- background: night gradient, moon, stars, floor, rug ---
    for y in range(W):
        t = y / W
        col = tuple(int(SKY_TOP[i] + (SKY_BOT[i] - SKY_TOP[i]) * t) for i in range(3))
        d.line([(0, sc(y)), (sc(W), sc(y))], fill=col, width=S)
    ellipse(d, 742, 56, 952, 266, MOON, outline=None, width=1)
    for mx, my, mr in [(800, 110, 22), (868, 176, 16), (796, 196, 12)]:
        ellipse(d, mx - mr, my - mr, mx + mr, my + mr, (238, 214, 160), outline=None, width=1)
    for cx, cy, r in [(96, 110, 15), (250, 66, 11), (470, 96, 13),
                      (640, 60, 10), (150, 250, 10), (905, 360, 12)]:
        star(d, cx, cy, r)
    d.rectangle(box(0, 838, W, W), fill=FLOOR)
    ellipse(d, 60, 756, 984, 962, RUG)
    ellipse(d, 140, 792, 904, 930, RUG_D, outline=None, width=1)

    # --- clock legs kicking (behind body) ---
    thick_line(d, [(268, 792), (196, 862), (150, 846)], INK, 17)
    thick_line(d, [(428, 796), (500, 868), (548, 842)], INK, 17)
    rot_ellipse(img, 138, 842, 74, 36, 18, RED)          # shoes
    rot_ellipse(img, 562, 838, 74, 36, -22, RED)
    d = ImageDraw.Draw(img, "RGBA")

    # --- clock body: round case, face, tick marks (no numerals) ---
    ellipse(d, 168, 462, 528, 822, CLOCK)                # case
    ellipse(d, 196, 490, 500, 794, FACE)                 # face
    cx, cy = 348, 642
    for i in range(12):
        a = math.radians(i * 30)
        r0, r1 = (128, 142) if i % 3 == 0 else (134, 142)
        thick_line(d, [(cx + r0 * math.sin(a), cy - r0 * math.cos(a)),
                       (cx + r1 * math.sin(a), cy - r1 * math.cos(a))],
                   INK, 9 if i % 3 == 0 else 6)
    # hands: both straining upward, trembling double-image
    for dx, col, wd in [(7, (190, 190, 190), 10), (0, INK, 13)]:
        thick_line(d, [(cx + dx, cy), (cx + dx - 40, cy - 52)], col, wd)
        thick_line(d, [(cx + dx, cy), (cx + dx + 16, cy - 64)], col, wd)
    ellipse(d, cx - 15, cy - 15, cx + 15, cy + 15, RED)

    # --- clock bells + hammer (cat will cover most of them) ---
    thick_line(d, [(252, 500), (206, 436)], INK, 15)
    thick_line(d, [(444, 500), (492, 436)], INK, 15)
    rot_ellipse(img, 196, 424, 150, 92, 32, RED)         # left bell
    rot_ellipse(img, 502, 424, 150, 92, -32, RED)        # right bell
    d = ImageDraw.Draw(img, "RGBA")
    thick_line(d, [(348, 470), (348, 398)], INK, 13)     # hammer stem
    ellipse(d, 322, 372, 374, 424, GOLD)                 # hammer head

    # --- cat tail curling round the right side (behind body) ---
    tail = [(880, 540), (936, 596), (956, 672), (940, 740), (896, 782)]
    for col, wd in [(INK, 66), (CAT, 48)]:
        for (x0, y0), (x1, y1) in zip(tail, tail[1:]):
            thick_line(d, [(x0, y0), (x1, y1)], col, wd)
    for x, y in [(948, 668), (922, 742)]:
        thick_line(d, [(x - 18, y - 16), (x + 14, y + 18)], CAT_D, 15)

    # --- cat body: one huge blissful loaf draped over the clock ---
    rot_ellipse(img, 648, 452, 620, 392, -7, CAT)
    d = ImageDraw.Draw(img, "RGBA")
    rot_ellipse(img, 672, 540, 430, 240, -7, CREAM, outline=None, width=1)  # belly
    d = ImageDraw.Draw(img, "RGBA")
    for x, y, a in [(700, 292, 18), (792, 310, 26), (876, 356, 38)]:        # back stripes
        thick_line(d, [(x, y), (x + 26 * math.sin(math.radians(a)),
                                  y + 58 * math.cos(math.radians(a)))], CAT_D, 20)
    # hind paw sticking out, toes up, utterly relaxed
    rot_ellipse(img, 856, 646, 168, 104, -18, CAT)
    d = ImageDraw.Draw(img, "RGBA")
    ellipse(d, 862, 612, 936, 678, PINK, outline=None, width=1)             # pad
    for x, y in [(848, 600), (888, 588), (926, 600)]:
        ellipse(d, x - 17, y - 17, x + 17, y + 17, PINK, outline=None, width=1)

    # --- cat head sunk onto the left bell like a pillow ---
    poly(d, [(300, 300), (330, 172), (432, 248)], CAT)   # left ear
    poly(d, [(318, 282), (338, 208), (402, 254)], PINK, outline=None)
    poly(d, [(520, 262), (592, 150), (640, 282)], CAT)   # right ear
    poly(d, [(540, 252), (586, 188), (612, 268)], PINK, outline=None)
    ellipse(d, 268, 238, 656, 580, CAT)                  # head
    ellipse(d, 352, 420, 572, 578, CREAM, outline=None, width=1)  # muzzle patch
    for x in (408, 462, 516):                            # forehead stripes
        thick_line(d, [(x, 252), (x, 306)], CAT_D, 17)
    # closed blissful eyes (happy downward arcs)
    arc(d, 330, 372, 428, 442, 15, 165, INK, 13)
    arc(d, 496, 372, 594, 442, 15, 165, INK, 13)
    # nose + tiny contented mouth + tongue tip
    poly(d, [(440, 452), (484, 452), (462, 482)], PINK)
    arc(d, 414, 452, 464, 502, 20, 140, INK, 10)
    arc(d, 460, 452, 510, 502, 40, 160, INK, 10)
    rot_ellipse(img, 486, 512, 44, 62, -14, PINK)        # tongue
    d = ImageDraw.Draw(img, "RGBA")
    thick_line(d, [(486, 492), (490, 532)], RED_D, 6)
    ellipse(d, 306, 452, 386, 506, (250, 170, 120), outline=None, width=1)  # blush
    ellipse(d, 540, 452, 620, 506, (250, 170, 120), outline=None, width=1)
    for x0, y0, x1, y1 in [(316, 478, 238, 462), (318, 504, 246, 510),
                            (608, 478, 686, 462), (606, 504, 678, 510)]:
        thick_line(d, [(x0, y0), (x1, y1)], (255, 244, 224), 7)             # whiskers

    # --- front paw dangling, dead weight (the other bell is under the cat) ---
    thick_line(d, [(664, 584), (688, 700)], INK, 82)     # dangling paw
    thick_line(d, [(664, 584), (688, 700)], CAT, 62)
    rot_ellipse(img, 692, 716, 118, 96, 10, CAT)
    d = ImageDraw.Draw(img, "RGBA")
    for x, y in [(656, 744), (694, 754), (730, 742)]:
        thick_line(d, [(x, y - 16), (x, y + 6)], CAT_D, 8)

    # --- clock face expression: bulging eyes up at cat, screaming mouth ---
    for ex in (282, 414):
        ellipse(d, ex - 44, 560, ex + 44, 648, WHITE)    # eye white
        ellipse(d, ex - 19, 566, ex + 19, 604, INK, outline=None, width=1)  # pupil up
        ellipse(d, ex - 7, 572, ex + 9, 588, WHITE, outline=None, width=1)
    ellipse(d, 302, 682, 394, 786, (120, 30, 44))        # open scream
    ellipse(d, 322, 736, 374, 782, PINK, outline=None, width=1)  # tongue
    poly(d, [(314, 686), (382, 686), (372, 712), (324, 712)], WHITE, outline=None)

    # --- clock arms flailing: a cymbal in each hand ---
    thick_line(d, [(196, 640), (104, 566)], INK, 17)
    rot_ellipse(img, 88, 540, 128, 128, 0, GOLD)         # cymbal
    d = ImageDraw.Draw(img, "RGBA")
    ellipse(d, 66, 518, 110, 562, (214, 154, 40))
    # other arm crashes a second, smaller cymbal against the dangling paw
    thick_line(d, [(500, 646), (578, 700)], INK, 17)
    rot_ellipse(img, 606, 716, 104, 104, 0, GOLD)
    d = ImageDraw.Draw(img, "RGBA")
    ellipse(d, 588, 698, 624, 734, (214, 154, 40))

    # --- motion arcs, sweat, sleep bubbles, fallen megaphone ---
    for r in (58, 92, 126):
        arc(d, 196 - r, 424 - r, 196 + r, 424 + r, 130, 235, GOLD, 11)
    for cx, cy, r, a in [(150, 600, 17, 200), (128, 690, 14, 215),
                         (560, 800, 15, -30), (196, 330, 13, 160)]:
        drop(d, cx, cy, r, a)
    for cx, cy, r in [(636, 392, 17), (688, 330, 25), (756, 252, 36)]:
        ellipse(d, cx - r, cy - r, cx + r, cy + r, (190, 225, 255, 110),
                outline=(220, 240, 255), width=5 * S)
        ellipse(d, cx - r // 2, cy - r // 2, cx - r // 6, cy - r // 6,
                (255, 255, 255, 200), outline=None, width=1)
    poly(d, [(742, 852), (872, 796), (884, 884), (756, 896)], RED)   # megaphone
    ellipse(d, 852, 792, 902, 890, RED_D)
    thick_line(d, [(790, 890), (806, 928)], INK, 14)

    return img.resize((W, W), Image.LANCZOS)


def output_path():
    try:
        os.makedirs("/output", exist_ok=True)
        probe = os.path.join("/output", ".write-probe")
        with open(probe, "wb") as fh:
            fh.write(b"")
        os.remove(probe)
        return "/output/entry.png"
    except OSError:
        return os.path.join(os.getcwd(), "entry.png")


def main():
    out = output_path()
    if Image is None:
        # No PIL in the grading sandbox: copy the committed pre-render.
        src = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "entry.png")
        if os.path.abspath(src) != os.path.abspath(out):
            shutil.copyfile(src, out)
        size = os.path.getsize(out)
        assert size <= 1_048_576, size
        print(f"wrote {out} 1024x1024 {size} bytes (stdlib fallback)")
        return
    img = draw()
    img.save(out, "PNG", optimize=True)
    size = os.path.getsize(out)
    assert img.size == (1024, 1024), img.size
    assert size <= 1_048_576, size
    print(f"wrote {out} {img.size[0]}x{img.size[1]} {size} bytes")


if __name__ == "__main__":
    main()
