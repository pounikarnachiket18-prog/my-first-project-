"""Generate livery and prop textures with PIL (original designs)."""
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
from spec import (AC_WIN, CHARCOAL, COACH, CREAM, DOOR, GEN_GREEN, GEN_WIN, GOLD, LOCO,  # noqa
                  LOCO_DOOR, LOCO_WIN, SAFFRON)

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "fonts")
OUT = os.path.join(HERE, "..", "build", "tex")
os.makedirs(OUT, exist_ok=True)


def font(name, size, weight=None):
    f = ImageFont.truetype(os.path.join(FONTS, name), size, layout_engine=ImageFont.Layout.RAQM)
    if weight:
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
    return f


def deva(size):
    return font("Baloo2.ttf", size, 800)


def latin(size):
    return font("Poppins-ExtraBold.ttf", size)


class Side:
    def __init__(self, spec, base):
        self.s = spec
        self.W, self.H = spec["tex_w"], spec["tex_h"]
        self.im = Image.new("RGB", (self.W, self.H), base)
        self.d = ImageDraw.Draw(self.im)

    def px(self, x):
        return int((x + self.s["L"] / 2) / self.s["L"] * self.W)

    def pz(self, z):
        return int((self.s["ze"] - z) / (self.s["ze"] - self.s["zb"]) * self.H)

    def band(self, z0, z1, col, x0=None, x1=None):
        x0 = -self.s["L"] / 2 if x0 is None else x0
        x1 = self.s["L"] / 2 if x1 is None else x1
        self.d.rectangle([self.px(x0), self.pz(z1), self.px(x1), self.pz(z0)], fill=col)

    def text(self, x, z, s, f, col, anchor="mm", stroke=0, stroke_col=None):
        self.d.text((self.px(x), self.pz(z)), s, font=f, fill=col, anchor=anchor,
                    stroke_width=stroke, stroke_fill=stroke_col)

    def rrect(self, x0, z0, x1, z1, col, r=10, outline=None, w=0):
        self.d.rounded_rectangle([self.px(x0), self.pz(z1), self.px(x1), self.pz(z0)], r,
                                 fill=col, outline=outline, width=w)

    def panel_lines(self, xs, col=(0, 0, 0)):
        for x in xs:
            self.d.line([self.px(x), 0, self.px(x), self.H], fill=col, width=2)

    def save(self, name):
        self.im.save(os.path.join(OUT, name))


def emblem(side, x, z, r_m, col_ring, col_fill):
    """Generic round railway-style emblem (original design: wheel + star)."""
    cx, cy = side.px(x), side.pz(z)
    r = int(r_m / side.s["L"] * side.W)
    d = side.d
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col_fill, outline=col_ring, width=max(3, r // 8))
    rr = int(r * 0.55)
    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=col_ring, width=max(2, r // 10))
    import math
    for k in range(8):
        a = k * math.pi / 4
        d.line([cx, cy, cx + int(rr * math.cos(a)), cy + int(rr * math.sin(a))], fill=col_ring,
               width=max(2, r // 14))
    d.ellipse([cx - r // 7, cy - r // 7, cx + r // 7, cy + r // 7], fill=col_ring)


MAROON = (110, 30, 26)
ICF_BLUE = (30, 56, 112)
LOCO_RED = (128, 36, 28)
YELLOW = (236, 186, 40)


def weather(s, amount=1.0, seed=1, streak_wins=None):
    """Old-rake weathering: grime toward the bottom, blotches, faded patches, rust streaks."""
    rnd = random.Random(seed)
    W, H = s.W, s.H
    base = s.im
    # vertical grime gradient (bottom third dirtier)
    grad = Image.new("L", (1, H))
    for y in range(H):
        t = y / H
        grad.putpixel((0, y), int(255 * amount * (0.12 + 0.55 * max(0, t - 0.45) ** 1.3)))
    grad = grad.resize((W, H))
    dirt = Image.new("RGB", (W, H), (58, 46, 34))
    base = Image.composite(dirt, base, grad)
    # blotches / faded paint
    blot = Image.new("L", (W, H), 0)
    bd = ImageDraw.Draw(blot)
    for _ in range(int(160 * amount)):
        x, y = rnd.randint(0, W), rnd.randint(0, H)
        r = rnd.randint(8, 60)
        bd.ellipse([x - r * 2, y - r, x + r * 2, y + r], fill=rnd.randint(15, 60))
    blot = blot.filter(ImageFilter.GaussianBlur(14))
    fade = Image.new("RGB", (W, H), (150, 140, 120))
    base = Image.composite(fade, base, blot)
    # rust / water streaks
    st = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(st)
    xs = []
    if streak_wins:
        for x, w in streak_wins:
            xs += [x + rnd.uniform(-w / 2, w / 2) for _ in range(3)]
    xs += [rnd.uniform(-s.s["L"] / 2, s.s["L"] / 2) for _ in range(int(40 * amount))]
    for x in xs:
        xx = s.px(x)
        y0 = rnd.randint(0, H // 2)
        sd.line([xx, y0, xx + rnd.randint(-5, 5), y0 + rnd.randint(40, H // 2)],
                fill=rnd.randint(40, 110), width=rnd.randint(3, 8))
    st = st.filter(ImageFilter.GaussianBlur(4))
    rust = Image.new("RGB", (W, H), (70, 40, 22))
    base = Image.composite(rust, base, st)
    s.im = base
    s.d = ImageDraw.Draw(s.im)


def coach_ac():
    """Classic blue/cream AC coach (the 'comfortable' middle of the rake)."""
    s = Side(COACH, ICF_BLUE)
    s.band(0.95, 1.12, (24, 24, 26))
    s.band(1.86, 2.90, CREAM)            # window band
    s.band(1.80, 1.86, YELLOW)
    s.band(2.90, 2.96, YELLOW)
    s.text(-4.4, 3.25, "भारतीय रेल", deva(46), CREAM)
    s.text(4.4, 3.25, "INDIAN RAILWAYS", latin(30), CREAM)
    emblem(s, 0.0, 1.42, 0.15, YELLOW, ICF_BLUE)
    for x in (-8.8, 8.8):
        s.text(x, 3.25, "B2", latin(40), CREAM)
        s.text(x, 1.42, "AC 3 TIER", latin(26), CREAM)
    s.text(-3.0, 1.42, "05213", latin(28), CREAM)
    weather(s, 0.45, seed=7)
    for x in DOOR["xs"]:
        s.d.rectangle([s.px(x - 0.44), s.pz(3.08), s.px(x + 0.44), s.pz(0.97)], outline=(15, 25, 50),
                      width=3)
    s.save("coach_ac.png")


def coach_gen():
    """Old maroon general (unreserved) coach, well used."""
    s = Side(COACH, MAROON)
    s.band(0.95, 1.12, (22, 20, 20))
    s.band(1.80, 1.85, YELLOW)
    s.band(2.94, 2.99, YELLOW)
    s.text(-4.6, 1.44, "सामान्य", deva(150), YELLOW, stroke=3, stroke_col=(50, 14, 12))
    s.text(3.9, 1.44, "GENERAL", latin(118), YELLOW, stroke=3, stroke_col=(50, 14, 12))
    s.text(0, 3.30, "भारतीय रेल  •  INDIAN RAILWAYS", latin(30), CREAM)
    for x in (-8.9, 8.9):
        s.text(x, 3.30, "GS", latin(44), CREAM)
        s.text(x, 1.30, "UR", latin(30), CREAM)
    s.text(-0.4, 1.10, "GS 98417", latin(26), CREAM)
    emblem(s, 0.25, 1.44, 0.13, YELLOW, MAROON)
    weather(s, 1.0, seed=4, streak_wins=GEN_WIN["items"])
    for x in DOOR["xs"]:
        s.d.rectangle([s.px(x - 0.44), s.pz(3.08), s.px(x + 0.44), s.pz(0.97)], outline=(40, 12, 10),
                      width=3)
    s.save("coach_gen.png")


def loco():
    """Classic box-cab electric: maroon with cream bands, louvres, number plates."""
    s = Side(LOCO, LOCO_RED)
    s.band(1.25, 1.55, (30, 28, 28))
    s.band(2.15, 2.35, CREAM)
    s.band(3.40, 3.48, CREAM)
    for gx0, gx1 in ((-6.2, -1.4), (1.4, 6.2)):
        s.rrect(gx0, 2.5, gx1, 3.3, (70, 26, 22), r=4)
        y = s.pz(3.25)
        while y < s.pz(2.55):
            s.d.line([s.px(gx0 + 0.06), y, s.px(gx1 - 0.06), y], fill=(28, 14, 12), width=5)
            y += 12
    for gx in (-1.0, 0.0, 1.0):
        s.rrect(gx - 0.35, 2.55, gx + 0.35, 3.25, (100, 32, 26), r=4, outline=(60, 18, 14), w=3)
    s.text(0, 1.85, "भारतीय रेल", deva(60), CREAM)
    s.text(-4.2, 1.85, "22614", latin(56), CREAM)
    s.text(4.4, 1.85, "WAP  •  RAMPUR", latin(28), (215, 205, 190))
    for xe in (-10.0, 9.55):
        for k in range(5):
            x = xe + k * 0.09
            s.d.polygon([(s.px(x), s.pz(1.25)), (s.px(x + 0.05), s.pz(1.25)),
                         (s.px(x + 0.2), s.pz(1.9)), (s.px(x + 0.15), s.pz(1.9))], fill=YELLOW)
    weather(s, 0.7, seed=9)
    s.save("loco.png")


def ticket():
    W, H = 900, 520
    im = Image.new("RGB", (W, H), (244, 226, 214))
    d = ImageDraw.Draw(im)
    rnd = random.Random(2)
    # security pattern
    for y in range(0, H, 8):
        d.line([0, y, W, y + 20], fill=(236, 212, 200), width=2)
    d.rectangle([14, 14, W - 14, H - 14], outline=(150, 60, 70), width=4)
    d.text((W // 2, 70), "अनारक्षित टिकट", font=deva(66), fill=(120, 30, 50), anchor="mm")
    d.text((W // 2, 132), "UNRESERVED TICKET", font=latin(44), fill=(60, 30, 40), anchor="mm")
    d.line([40, 170, W - 40, 170], fill=(150, 60, 70), width=3)
    d.text((60, 215), "SITAPUR  -  RAMPUR", font=latin(40), fill=(40, 30, 30), anchor="lm")
    d.text((60, 275), "CLASS:  GENERAL  (सामान्य)", font=latin(34), fill=(40, 30, 30), anchor="lm")
    d.text((60, 325), "ADULT: 01   CHILD: 00", font=latin(30), fill=(70, 50, 50), anchor="lm")
    d.text((W - 60, 410), "₹ 85/-", font=latin(110), fill=(170, 20, 40), anchor="rm")
    d.text((60, 420), "SAFAR SHUBH HO", font=latin(28), fill=(120, 80, 80), anchor="lm")
    d.text((60, 465), "UTS 0049 2 7731 • 21-12-26", font=latin(22), fill=(110, 90, 90), anchor="lm")
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    im.save(os.path.join(OUT, "ticket.png"))


def planboard():
    W, H = 1400, 900
    im = Image.new("RGB", (W, H), (245, 245, 240))
    d = ImageDraw.Draw(im)
    d.text((W // 2, 80), "TRAIN FORMATION PLAN", font=latin(64), fill=(30, 60, 140), anchor="mm")
    d.text((W // 2, 150), "(top secret)", font=latin(34), fill=(180, 40, 40), anchor="mm")
    blocks = [("ENGINE", LOCO_RED), ("GEN", MAROON), ("AC", ICF_BLUE), ("AC", ICF_BLUE), ("GEN", MAROON)]
    x = 70
    y0, y1 = 330, 460
    for i, (lab, col) in enumerate(blocks):
        w = 260 if i == 0 else 230
        d.rounded_rectangle([x, y0, x + w, y1], 16, fill=col, outline=(30, 30, 30), width=5)
        d.text((x + w // 2, (y0 + y1) // 2), lab, font=latin(46),
               fill=(255, 255, 255) if col != CREAM else (30, 30, 30), anchor="mm")
        if lab == "GEN":
            d.ellipse([x - 18, y0 - 40, x + w + 18, y1 + 40], outline=(210, 30, 30), width=7)
        x += w + 14
    d.text((W // 2, 610), "sasta ticket  =  aage / peeche", font=latin(60), fill=(200, 30, 30),
           anchor="mm")
    d.text((W // 2, 700), "mehnga ticket  =  beech mein", font=latin(48), fill=(30, 120, 60),
           anchor="mm")
    d.text((W - 60, H - 60), "– Planning Dept.", font=latin(34), fill=(60, 60, 60), anchor="rm")
    im.save(os.path.join(OUT, "planboard.png"))


def nameplate():
    W, H = 800, 200
    im = Image.new("RGB", (W, H), (70, 40, 20))
    d = ImageDraw.Draw(im)
    d.rectangle([8, 8, W - 8, H - 8], outline=(220, 180, 90), width=6)
    d.text((W // 2, 75), "PLANNING OFFICER", font=latin(56), fill=(240, 200, 110), anchor="mm")
    d.text((W // 2, 145), "योजना अधिकारी", font=deva(56), fill=(240, 200, 110), anchor="mm")
    im.save(os.path.join(OUT, "nameplate.png"))


def calendar():
    W, H = 500, 700
    im = Image.new("RGB", (W, H), (250, 250, 250))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 300], fill=(220, 120, 40))
    d.text((W // 2, 150), "2026", font=latin(110), fill=(255, 255, 255), anchor="mm")
    d.text((W // 2, 350), "DECEMBER", font=latin(50), fill=(40, 40, 40), anchor="mm")
    for r in range(5):
        for c in range(7):
            d.text((50 + c * 66, 430 + r * 55), str(r * 7 + c + 1) if r * 7 + c < 31 else "",
                   font=latin(30), fill=(80, 80, 80), anchor="mm")
    im.save(os.path.join(OUT, "calendar.png"))


def sticker_case():
    """Pink kid's suitcase print (the 'wrong suitcase')."""
    W, H = 512, 512
    im = Image.new("RGB", (W, H), (240, 120, 175))
    d = ImageDraw.Draw(im)
    rnd = random.Random(9)
    for _ in range(26):
        x, y, r = rnd.randint(0, W), rnd.randint(0, H), rnd.randint(14, 34)
        col = rnd.choice([(255, 255, 255), (255, 220, 90), (160, 220, 255), (190, 140, 255)])
        for k in range(5):
            import math
            a = k * 2 * math.pi / 5
            d.ellipse([x + r * 0.6 * math.cos(a) - r * 0.45, y + r * 0.6 * math.sin(a) - r * 0.45,
                       x + r * 0.6 * math.cos(a) + r * 0.45, y + r * 0.6 * math.sin(a) + r * 0.45],
                      fill=col)
        d.ellipse([x - r * 0.35, y - r * 0.35, x + r * 0.35, y + r * 0.35], fill=(255, 200, 60))
    im.save(os.path.join(OUT, "pinkcase.png"))


if __name__ == "__main__":
    coach_ac()
    coach_gen()
    loco()
    ticket()
    planboard()
    nameplate()
    calendar()
    sticker_case()
    print("textures ->", OUT)
