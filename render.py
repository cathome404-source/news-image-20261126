#!/usr/bin/env python3
"""Render entry.png (1024x1024) for news-image-20261126 from stories.json.

One-page newspaper: "The World in One Day" — Thursday 26 November 2026.
Deterministic: no network, no clock, no randomness. PIL + bundled DejaVu fonts.
Run: python3 render.py  ->  entry.png
"""
import json
import os
from collections import Counter

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (17, 17, 17)
RED = (185, 28, 28)
NAVY = (31, 56, 100)
GREY = (110, 108, 96)
LIGHT_LINE = (190, 185, 168)
MAP_FILL = (216, 213, 197)
MAP_EDGE = (138, 133, 120)

SERIF_B = os.path.join(HERE, "fonts", "DejaVuSerif-Bold.ttf")
SERIF = os.path.join(HERE, "fonts", "DejaVuSerif.ttf")
SANS = os.path.join(HERE, "fonts", "DejaVuSans.ttf")
SANS_B = os.path.join(HERE, "fonts", "DejaVuSans-Bold.ttf")

BADGE_FILL = {
    "CONFIRMED": (30, 122, 52),
    "OFFICIAL": (31, 56, 100),
    "REPORTED": (154, 107, 0),
    "CLAIM": (194, 65, 12),
    "ONGOING": (107, 33, 168),
}

# ---- fixed copy from the spec ----
KICKER = "THE WORLD IN ONE DAY"
DATE_LINE = "THURSDAY 26 NOVEMBER 2026"
SUBHEAD = ("A nor'easter grounds New York's 100th Thanksgiving parade, India marks 18 years "
           "since the 26/11 Mumbai attacks, and Gukesh meets Sindarov in Game 3 of the world "
           "title match in Geneva.")
NUMBERS = [
    ("100 years", "first weather delay"),
    ("60 mph", "nor'easter gusts"),
    ("\u20ac1.58T", "EU budget"),
    ("4.3%", "US Q3 growth"),
    ("36%", "garment wage rise"),
    ("18 years", "since 26/11"),
]
UTC_ITEMS = [
    "00:00 UTC \u2014 Thanksgiving Day begins in the US",
    "06:00 UTC \u2014 Delhi wakes to Constitution Day",
    "13:30 UTC \u2014 Macy's parade was due to step off",
    "14:00 UTC \u2014 Chess Game 3 begins in Geneva (15:00 CET)",
    "15:00 UTC \u2014 High-wind warning begins in New York",
    "23:00 UTC \u2014 The day's 39 stories filed",
]
DATE_CHECK = [
    "Ras Tanura refinery hit \u2014 25 Nov",
    "Shenzhou-24 docks with Tiangong \u2014 25 Nov",
    "Cairo tanker fire kills 31 \u2014 25 Nov",
    "US tariff proposal announced \u2014 25 Nov",
    "Rosstat leak: Russian war dead ~490,334 \u2014 BBC analysis 25 Nov",
    "Nvidia reinstates Jensen Huang \u2014 24 Nov",
    "COP31 ends without a pact \u2014 22 Nov",
    "Real Madrid 5-1 PSV \u2014 24 Nov",
]
REGION_ORDER = ["North America", "South Asia", "Europe", "Middle East",
                "Africa", "East Asia", "Oceania", "South America", "World"]
REGION_COLORS = [(178, 80, 70), (210, 140, 40), (70, 110, 170), (150, 110, 60),
                 (90, 140, 90), (170, 90, 140), (60, 150, 150), (120, 90, 170),
                 (140, 140, 140)]
FOOTER_L1 = ("Every story here happened or was first reported on Thursday 26 November 2026. "
             "Sources are named on each story.")
FOOTER_L2 = ("HOW SURE: OFFICIAL = government or institution \u00b7 CONFIRMED = 2+ outlets "
             "\u00b7 REPORTED = one named outlet \u00b7 CLAIM = one side's claim "
             "\u00b7 ONGOING = still unfolding.")
FOOTER_L3 = ("Scenes are drawn illustrations, not photographs. \u00b7 THE WORLD IN ONE DAY "
             "\u00b7 26 NOV 2026 \u00b7 39 STORIES \u00b7 9 REGIONS")

# Short display headlines for the ALSO ON list (data in stories.json stays full).
ALSO_SHORT = {
    14: "Hasina seeks return on 16 Dec",
    15: "IITs add 6,000 AI, robotics seats",
    16: "Nvidia sell-off hits S&P, Nasdaq",
    17: "Norse Atlantic halts all flights",
    18: "Colombia police free 20 hostages",
    19: "Sudan drone strikes kill 19",
    20: "West Kordofan air strike kills 25",
    21: "FCC clears SpaceX 1m satellites",
    22: "Plane crashes in Gulf, six aboard",
    23: "PIA shifts UK flights to 777 fleet",
    24: "Sooryavanshi, 15, smashes 204 off 53",
    25: "Tempus buys Personalis in $600m deal",
    26: "Nvidia halts AI chip shipments",
    27: "Hera reveals DART crater on Dimorphos",
    28: "Lula eyes Bradesco chief for finance",
    29: "Palm Beach ferries strike shuts services",
    30: "US chip curbs hit Chinese AI models",
    31: "Six killed, 12 hurt in Lagos bus fire",
    32: "Army blows up 5 tonnes of explosives",
    33: "Coalition hits Hodeidah after attacks",
    34: "UN: Gaza staff sacked, claims unproven",
    35: "NFL Thanksgiving games kick off",
    36: "AAA: 81.5m on the move for holiday",
    37: "Flipkart CEO Krishnamurthy to resign",
    38: "Zambia bans term-limit protests",
    39: "France probes Le Pen leaks",
}

# World map polygons (lon, lat), equirectangular lon -170..190, lat -55..83.
CONTINENTS = [
    [(-168, 66), (-165, 60), (-158, 58), (-152, 60), (-140, 60), (-135, 57), (-130, 54),
     (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24), (-105, 20), (-97, 16),
     (-94, 17), (-90, 14), (-86, 12), (-83, 9), (-80, 8), (-79, 9), (-82, 27), (-81, 30),
     (-80, 32), (-76, 35), (-74, 40), (-70, 42), (-68, 44), (-65, 44), (-60, 47),
     (-55, 52), (-60, 55), (-65, 58), (-68, 58), (-72, 62), (-78, 62), (-85, 66),
     (-92, 66), (-95, 69), (-110, 68), (-125, 70), (-140, 70), (-155, 71), (-165, 68)],
    [(-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68), (-22, 70), (-25, 76),
     (-35, 76), (-50, 74), (-58, 70)],
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18), (-70, -23),
     (-70, -30), (-72, -37), (-73, -44), (-74, -52), (-70, -55), (-66, -55), (-65, -45),
     (-62, -40), (-57, -38), (-52, -33), (-48, -28), (-41, -23), (-39, -17), (-35, -9),
     (-35, -6), (-40, -3), (-44, -2), (-50, 0), (-53, 4), (-58, 6), (-62, 9),
     (-68, 11), (-72, 12), (-77, 8)],
    [(-17, 15), (-17, 21), (-15, 27), (-10, 31), (-5, 35), (0, 36), (10, 37), (11, 34),
     (20, 32), (25, 32), (32, 31), (35, 28), (34, 27), (37, 22), (39, 21), (40, 15),
     (43, 12), (48, 11), (51, 12), (48, 5), (44, 0), (40, -4), (40, -10), (37, -15),
     (35, -20), (32, -26), (28, -33), (20, -35), (17, -32), (15, -27), (12, -18),
     (12, -10), (13, -5), (9, 0), (9, 4), (4, 6), (-3, 5), (-8, 5), (-13, 8), (-17, 12)],
    [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (0, 50), (3, 52),
     (5, 55), (8, 57), (10, 59), (13, 56), (18, 56), (21, 55), (24, 58), (28, 59),
     (30, 60), (25, 65), (20, 70), (30, 70), (40, 68), (50, 69), (60, 69), (70, 72),
     (80, 73), (90, 75), (100, 77), (110, 74), (120, 73), (130, 72), (140, 72),
     (150, 70), (160, 69), (170, 67), (178, 65), (178, 62), (170, 60), (162, 56),
     (158, 52), (150, 60), (142, 55), (140, 50), (135, 44), (130, 42), (127, 40),
     (122, 38), (120, 32), (122, 28), (118, 25), (110, 20), (108, 12), (105, 9),
     (103, 2), (100, 7), (98, 10), (97, 16), (94, 17), (92, 22), (88, 22), (86, 20),
     (80, 15), (77, 8), (75, 12), (72, 20), (68, 23), (66, 25), (62, 25), (58, 26),
     (56, 27), (52, 28), (50, 30), (48, 30), (50, 26), (54, 24), (56, 26), (58, 24),
     (55, 17), (52, 15), (48, 14), (44, 13), (43, 12), (40, 15), (39, 21), (35, 28),
     (33, 31), (30, 36), (27, 37), (23, 36), (22, 39), (19, 42), (15, 44), (12, 44),
     (8, 44), (3, 43), (-1, 38), (-6, 36), (-9, 37)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-1, 51), (-3, 50)],
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (141, 39), (141, 42),
     (142, 44), (144, 44), (141, 42), (139, 38), (137, 34), (133, 34), (130, 32)],
    [(113, -22), (114, -28), (115, -33), (118, -35), (124, -33), (129, -32), (132, -32),
     (135, -35), (138, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -23), (146, -19), (142, -15), (142, -11), (137, -12), (135, -15), (132, -12),
     (130, -13), (126, -14), (122, -17), (118, -20)],
    [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38), (174, -41), (171, -43),
     (168, -46)],
]


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(f, s):
    return f.getlength(s)


def wrap_text(f, text, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(f, trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_font(path, size, text, max_w, min_size=8):
    """Largest font size <= size whose text fits max_w (never below min_size)."""
    s = size
    while s > min_size and text_w(font(path, s), text) > max_w:
        s -= 1
    return font(path, s)


def fit_text(d, x, y, text, path, size, max_w, fill, min_size=8):
    """Draw text shrunk to fit max_w; truncate with ellipsis if still too wide."""
    f = fit_font(path, size, text, max_w, min_size)
    if text_w(f, text) > max_w:
        ell = "\u2026"
        t = text
        while t and text_w(f, t + ell) > max_w:
            t = t[:-1]
        text = t + ell
    d.text((x, y), text, font=f, fill=fill)
    return f


def field_of(story):
    t = (story["headline"] + " " + story.get("deck", "")).lower()
    if any(k in t for k in ("chess", "nfl", "cricket", "smashes", "afcon", "games kick")):
        return "Sport"
    if any(k in t for k in ("satellite", "ai ", "chip", "robotics", "server shipments", "spacex")):
        return "Tech"
    if any(k in t for k in ("crater", "asteroid", "mosquito", "hera", "dengue")):
        return "Science"
    if any(k in t for k in ("missile", "drone", "strike", "protest", "killed", "hostage",
                            "blows up", "hodeidah", "war dead", "kidnap")):
        return "Conflict"
    if any(k in t for k in ("tariff", "economy", "grew", "wage", "ceo", "buys", "deal",
                            "sues", "budget", "finance minister", "bankruptcy", "flights")):
        return "Business"
    if any(k in t for k in ("parade", "thanksgiving", "26/11", "constitution", "marks 18")):
        return "Culture"
    return "Politics"


def badge(d, x, y, label, size=10):
    f = font(SANS_B, size)
    w = int(text_w(f, label)) + 10
    h = size + 7
    d.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=BADGE_FILL[label])
    d.text((x + 5, y + 2), label, font=f, fill=(255, 255, 255))
    return w


def num_badge(d, x, y, n, r=11):
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=RED, outline=(255, 255, 255), width=1)
    f = font(SANS_B, 13 if n < 10 else 11)
    t = str(n)
    d.text((x + r - text_w(f, t) / 2, y + r - 7), t, font=f, fill=(255, 255, 255))


def scene(d, n, x, y, w, h):
    """Flat-vector scene per story number; one accent colour, simple shapes."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 228, 214))
    d.rectangle([x, y, x + w, y + 4], fill=RED)  # red topic bar
    if n == 1:  # balloon over NYC skyline, rain
        d.rectangle([x, y + 4, x + w, y + h], fill=(38, 52, 96))
        for i, bh in enumerate((46, 62, 40, 58, 48)):
            bx = x + 6 + i * (w - 12) // 5
            d.rectangle([bx, y + h - bh, bx + (w - 12) // 5 - 4, y + h], fill=(20, 30, 62))
        d.ellipse([x + w // 2 - 30, y + 14, x + w // 2 + 30, y + 62], fill=(245, 245, 240))
        d.ellipse([x + w // 2 + 16, y + 32, x + w // 2 + 30, y + 46], fill=RED)
        for i in range(7):
            rx = x + 12 + i * 16
            d.line([rx, y + 66, rx - 6, y + 82], fill=(150, 170, 210), width=1)
        f = font(SANS_B, 15)
        d.text((x + 8, y + 8), "100", font=f, fill=(212, 175, 55))
    elif n == 2:  # candles + arch + flag
        d.rectangle([x, y + 4, x + w, y + h], fill=(58, 40, 66))
        d.pieslice([x + w // 2 - 42, y + 22, x + w // 2 + 42, y + h], 180, 360, fill=(140, 110, 90))
        d.rectangle([x + w // 2 - 42, y + 58, x + w // 2 + 42, y + h], fill=(140, 110, 90))
        d.pieslice([x + w // 2 - 24, y + 40, x + w // 2 + 24, y + h], 180, 360, fill=(58, 40, 66))
        for i in range(5):
            cx = x + 14 + i * (w - 28) // 4
            d.rectangle([cx - 3, y + h - 26, cx + 3, y + h - 8], fill=(240, 230, 210))
            d.ellipse([cx - 4, y + h - 36, cx + 4, y + h - 26], fill=(255, 150, 40))
        d.rectangle([x + w - 26, y + 10, x + w - 8, y + 16], fill=(255, 153, 51))
        d.rectangle([x + w - 26, y + 16, x + w - 8, y + 22], fill=(245, 245, 240))
        d.rectangle([x + w - 26, y + 22, x + w - 8, y + 28], fill=(19, 136, 8))
    elif n == 3:  # chessboard + knight + clocks
        d.rectangle([x, y + 4, x + w, y + h], fill=(226, 222, 200))
        sq = 14
        ox, oy = x + 10, y + 12
        for r in range(4):
            for c in range(4):
                col = (60, 130, 80) if (r + c) % 2 == 0 else (245, 245, 240)
                d.rectangle([ox + c * sq, oy + r * sq, ox + (c + 1) * sq, oy + (r + 1) * sq], fill=col)
        d.ellipse([x + w - 62, y + 16, x + w - 34, y + 44], fill=(30, 30, 30))
        d.polygon([(x + w - 58, y + 44), (x + w - 38, y + 44), (x + w - 48, y + 22)], fill=(30, 30, 30))
        for cx in (x + w - 84, x + w - 52):
            d.ellipse([cx - 11, y + h - 34, cx + 11, y + h - 12], fill=(255, 255, 255),
                      outline=INK, width=1)
            d.line([cx, y + h - 23, cx, y + h - 30], fill=INK, width=1)
            d.line([cx, y + h - 23, cx + 5, y + h - 20], fill=INK, width=1)
        f = font(SANS_B, 11)
        d.text((ox, y + h - 22), "GAME 3", font=f, fill=RED)
    elif n == 4:  # Riyadh night skyline + interceptors
        d.rectangle([x, y + 4, x + w, y + h], fill=(16, 20, 44))
        for i, bh in enumerate((52, 70, 44, 62, 50)):
            bx = x + 8 + i * (w - 16) // 5
            d.rectangle([bx, y + h - bh, bx + (w - 16) // 5 - 5, y + h], fill=(60, 80, 130))
            for wy in range(3):
                d.rectangle([bx + 3, y + h - bh + 8 + wy * 12, bx + 8, y + h - bh + 13 + wy * 12],
                            fill=(255, 220, 120))
        d.line([x + 10, y + 26, x + w - 20, y + 12], fill=(255, 255, 255), width=2)
        d.line([x + 20, y + 40, x + w - 40, y + 22], fill=(255, 200, 80), width=2)
        cx, cy = x + w - 30, y + 30
        for a in range(8):
            import math
            dx, dy = math.cos(a * 0.785) * 8, math.sin(a * 0.785) * 8
            d.line([cx, cy, cx + dx, cy + dy], fill=(255, 220, 100), width=1)
    elif n == 5:  # circle of stars + summit table
        d.rectangle([x, y + 4, x + w, y + h], fill=NAVY)
        import math
        cx, cy = x + w // 2, y + 38
        for i in range(12):
            a = i * 0.5236 - 1.5708
            sx, sy = cx + math.cos(a) * 26, cy + math.sin(a) * 26
            d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=(255, 215, 0))
        d.rectangle([x + 16, y + h - 30, x + w - 16, y + h - 18], fill=(120, 90, 60))
        for i in range(6):
            fx = x + 24 + i * (w - 48) // 5
            d.rectangle([fx, y + h - 16, fx + 10, y + h - 8], fill=(200, 60, 60) if i % 2 else (60, 120, 200))
    elif n == 6:  # mall + smoke + missile streaks
        d.rectangle([x, y + 4, x + w, y + h], fill=(150, 160, 175))
        d.rectangle([x + 12, y + h - 52, x + w - 12, y + h - 8], fill=(90, 100, 120))
        for i in range(4):
            d.rectangle([x + 20 + i * 18, y + h - 44, x + 32 + i * 18, y + h - 32],
                        fill=(255, 220, 120))
        d.ellipse([x + w - 44, y + 12, x + w - 24, y + 32], fill=(220, 220, 220))
        d.ellipse([x + w - 54, y + 24, x + w - 30, y + 46], fill=(200, 200, 200))
        d.line([x + 8, y + 18, x + w - 50, y + 44], fill=(255, 80, 40), width=2)
        d.line([x + 30, y + 10, x + w - 70, y + 40], fill=(255, 140, 60), width=2)
    elif n == 7:  # containers + bar chart + 14 tag
        d.rectangle([x, y + 4, x + w, y + h], fill=(225, 220, 205))
        for r, col in enumerate(((185, 40, 40), (40, 90, 170), (200, 120, 30))):
            d.rectangle([x + 10, y + 18 + r * 16, x + 78, y + 32 + r * 16], fill=col)
            d.line([x + 10, y + 18 + r * 16, x + 78, y + 18 + r * 16], fill=(255, 255, 255), width=1)
        for i, bh in enumerate((14, 22, 30, 40)):
            bx = x + 92 + i * 16
            d.rectangle([bx, y + h - 14 - bh, bx + 10, y + h - 14], fill=(30, 130, 70))
        f = font(SANS_B, 16)
        d.text((x + w - 34, y + 10), "14", font=f, fill=RED)
    elif n == 8:  # rising chart + 4.3%
        d.rectangle([x, y + 4, x + w, y + h], fill=(255, 255, 255))
        for gy in range(4):
            yy = y + 18 + gy * 18
            d.line([x + 8, yy, x + w - 8, yy], fill=(220, 220, 220), width=1)
        pts = [(x + 10, y + h - 24), (x + w // 3, y + h - 44), (x + 2 * w // 3, y + h - 52),
               (x + w - 12, y + h - 74)]
        d.line(pts, fill=(20, 140, 60), width=3, joint="curve")
        f = font(SANS_B, 20)
        d.text((x + 10, y + 8), "4.3%", font=f, fill=(20, 140, 60))
    elif n == 9:  # garment factory + shirts + tag
        d.rectangle([x, y + 4, x + w, y + h], fill=(210, 235, 230))
        d.rectangle([x + 10, y + h - 34, x + w - 10, y + h - 10], fill=(120, 90, 60))
        d.rectangle([x + w // 2 - 26, y + h - 52, x + w // 2 + 26, y + h - 34], fill=(60, 60, 60))
        d.ellipse([x + w // 2 - 8, y + h - 50, x + w // 2 + 8, y + h - 38], fill=(180, 180, 180))
        for i, col in enumerate(((220, 80, 80), (80, 160, 220), (255, 220, 100))):
            d.rectangle([x + 14 + i * 26, y + 16, x + 34 + i * 26, y + 34], fill=col)
        f = font(SANS_B, 12)
        d.text((x + w - 74, y + 12), "Tk17,000", font=f, fill=(0, 120, 110))
    elif n == 10:  # airplane at gate + picket sign
        d.rectangle([x, y + 4, x + w, y + h], fill=(200, 225, 245))
        d.ellipse([x + 14, y + 26, x + w - 30, y + 52], fill=(255, 255, 255))
        d.polygon([(x + w - 34, y + 30), (x + w - 12, y + 18), (x + w - 12, y + 44)], fill=(255, 255, 255))
        d.rectangle([x + 20, y + 52, x + w - 40, y + 56], fill=(180, 40, 40))
        d.line([x + w - 52, y + 58, x + w - 52, y + h - 10], fill=(90, 60, 30), width=2)
        d.rectangle([x + w - 66, y + 58, x + w - 38, y + 72], fill=(255, 255, 255),
                    outline=INK, width=1)
        f = font(SANS_B, 10)
        d.text((x + 10, y + h - 22), "4 AIRPORTS", font=f, fill=RED)
    elif n == 11:  # handshake + Himalaya triangles
        d.rectangle([x, y + 4, x + w, y + h], fill=(250, 235, 210))
        d.polygon([(x + 6, y + h), (x + 34, y + 22), (x + 62, y + h)], fill=(150, 140, 160))
        d.polygon([(x + 40, y + h), (x + 78, y + 14), (x + 116, y + h)], fill=(120, 110, 140))
        d.polygon([(x + 66, y + 22), (x + 78, y + 14), (x + 90, y + 22)], fill=(255, 255, 255))
        d.ellipse([x + w // 2 - 22, y + h - 34, x + w // 2 - 6, y + h - 18], fill=(240, 200, 160))
        d.ellipse([x + w // 2 + 6, y + h - 34, x + w // 2 + 22, y + h - 18], fill=(220, 180, 140))
        d.line([x + w // 2 - 22, y + h - 26, x + w // 2 + 22, y + h - 26], fill=(200, 120, 40), width=3)
    elif n == 12:  # refinery towers + drone + flame
        d.rectangle([x, y + 4, x + w, y + h], fill=(60, 45, 35))
        for i, th in enumerate((56, 44, 62)):
            bx = x + 14 + i * 26
            d.rectangle([bx, y + h - th, bx + 14, y + h - 8], fill=(150, 130, 110))
            d.line([bx + 7, y + h - th, bx + 7, y + h - th - 12], fill=(150, 130, 110), width=2)
        d.ellipse([x + w - 34, y + 16, x + w - 18, y + 32], fill=(255, 140, 30))
        d.polygon([(x + w - 26, y + 32), (x + w - 20, y + 44), (x + w - 14, y + 32)], fill=(255, 180, 40))
        d.ellipse([x + w // 2 - 4, y + 14, x + w // 2 + 4, y + 20], fill=(220, 220, 220))
        d.line([x + w // 2 - 12, y + 17, x + w // 2 + 12, y + 17], fill=(220, 220, 220), width=2)
    elif n == 13:  # courthouse columns + gavel + scales
        d.rectangle([x, y + 4, x + w, y + h], fill=(225, 222, 212))
        d.polygon([(x + 10, y + 26), (x + w // 2, y + 10), (x + w - 10, y + 26)], fill=(150, 145, 130))
        for i in range(4):
            cx = x + 22 + i * (w - 44) // 3
            d.rectangle([cx - 4, y + 28, cx + 4, y + h - 14], fill=(180, 175, 160))
        d.rectangle([x + 10, y + h - 14, x + w - 10, y + h - 8], fill=(150, 145, 130))
        d.line([x + w - 40, y + h - 40, x + w - 16, y + h - 40], fill=(120, 90, 50), width=3)
        d.rectangle([x + w - 30, y + h - 48, x + w - 26, y + h - 40], fill=(120, 90, 50))
        d.rectangle([x + w - 44, y + h - 38, x + w - 20, y + h - 34], fill=(120, 90, 50))


def main():
    with open(os.path.join(HERE, "stories.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    stories = sorted(data["stories"], key=lambda s: s["number"])
    by_num = {s["number"]: s for s in stories}
    counts = Counter(s["region"] for s in stories)
    n_sources = len({s["source"] for s in stories})
    fields = sorted({field_of(s) for s in stories})

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 24
    CW = W - 2 * MX
    y = 8

    # 1. Masthead (118 px)
    f = font(SERIF_B, 46)
    d.text(((W - text_w(f, KICKER)) / 2, y), KICKER, font=f, fill=INK)
    y += 52
    f = font(SANS_B, 20)
    d.text(((W - text_w(f, DATE_LINE)) / 2, y), DATE_LINE, font=f, fill=RED)
    y += 26
    d.rectangle([MX, y, W - MX, y + 2], fill=RED)
    y += 8
    f = font(SERIF, 15)
    for line in wrap_text(f, SUBHEAD, CW - 40):
        d.text(((W - text_w(f, line)) / 2, y), line, font=f, fill=INK)
        y += 17
    y = 8 + 120

    # 2. KPI strip (34 px)
    y += 4
    kpi = [("39", "STORIES"), ("9", "REGIONS"),
           (str(n_sources), "SOURCES \u00b7 %d FIELDS" % len(fields))]
    box_w = CW // 3
    for i, (num, lab) in enumerate(kpi):
        bx = MX + i * box_w
        d.rectangle([bx, y, bx + box_w - 2, y + 30], outline=LIGHT_LINE, width=1)
        fn = font(SANS_B, 20)
        fl = font(SANS_B, 11)
        tw = text_w(fn, num) + 6 + text_w(fl, lab)
        tx = bx + (box_w - tw) / 2
        d.text((tx, y + 4), num, font=fn, fill=RED)
        d.text((tx + text_w(fn, num) + 6, y + 9), lab, font=fl, fill=INK)
    y += 30

    # 3. Region bar (18 px): colour segments + one line
    y += 5
    total = sum(counts[r] for r in REGION_ORDER)
    rx = MX
    for r, col in zip(REGION_ORDER, REGION_COLORS):
        seg = CW * counts[r] / total
        d.rectangle([rx, y, rx + seg, y + 5], fill=col)
        rx += seg
    y += 6
    reg_text = "  \u00b7  ".join("%s %d" % (r, counts[r]) for r in REGION_ORDER)
    f = fit_font(SANS_B, 11, reg_text, CW, min_size=10)
    d.text((MX, y), reg_text, font=f, fill=INK)
    y += 11

    # 4. Numbers strip (42 px)
    y += 5
    f = font(SANS_B, 11)
    d.text((MX, y + 14), "THE DAY IN", font=f, fill=NAVY)
    d.text((MX, y + 26), "NUMBERS", font=f, fill=NAVY)
    cell_w = (CW - 120) // 6
    for i, (num, cap) in enumerate(NUMBERS):
        cx = MX + 120 + i * cell_w
        fn = font(SANS_B, 21)
        fc = font(SANS, 10)
        d.text((cx, y + 2), num, font=fn, fill=RED)
        d.text((cx, y + 25), cap, font=fc, fill=GREY)
        if i:
            d.line([cx - 6, y + 4, cx - 6, y + 34], fill=LIGHT_LINE, width=1)
    y += 38

    # 5. Big 3 (184 px)
    y += 6
    big = [by_num[i] for i in (1, 2, 3)]
    col_w = (CW - 24) // 3
    for i, s in enumerate(big):
        bx = MX + i * (col_w + 12)
        scene(d, s["number"], bx, y, col_w, 92)
        num_badge(d, bx + 6, y + 10, s["number"])
        ty = y + 98
        f = font(SANS_B, 18)
        for line in wrap_text(f, s["headline"], col_w)[:3]:
            d.text((bx, ty), line, font=f, fill=INK)
            ty += 20
        f = font(SANS, 12)
        for line in wrap_text(f, s["deck"], col_w)[:2]:
            d.text((bx, ty), line, font=f, fill=(60, 60, 60))
            ty += 14
        bw = badge(d, bx, ty + 2, s["badge"], 10)
        fs = font(SANS, 11)
        d.text((bx + bw + 5, ty + 3), "\u2014 " + s["source"], font=fs, fill=GREY)
    y += 182

    # 6. Medium 10 (236 px, 2 rows x 5 cols)
    y += 6
    med = [by_num[i] for i in range(4, 14)]
    mcol = (CW - 40) // 5
    for row in range(2):
        for col in range(5):
            s = med[row * 5 + col]
            bx = MX + col * (mcol + 10)
            by = y + row * 116
            scene(d, s["number"], bx, by, mcol, 52)
            num_badge(d, bx + 4, by + 8, s["number"], r=9)
            ty = by + 56
            f = font(SANS_B, 12)
            for line in wrap_text(f, s["headline"], mcol)[:2]:
                d.text((bx, ty), line, font=f, fill=INK)
                ty += 13
            f = font(SANS, 10)
            for line in wrap_text(f, s["deck"], mcol)[:2]:
                d.text((bx, ty), line, font=f, fill=(60, 60, 60))
                ty += 11
            bw = badge(d, bx, ty + 1, s["badge"], 9)
            fs = font(SANS, 9)
            d.text((bx + bw + 4, ty + 2), "\u2014 " + s["source"], font=fs, fill=GREY)
    y += 232

    # 7. UTC block (54 px)
    y += 6
    d.rectangle([MX, y, W - MX, y + 52], outline=LIGHT_LINE, width=1)
    f = font(SANS_B, 12)
    d.text((MX + 8, y + 3), "THE DAY IN UTC", font=f, fill=NAVY)
    f = font(SANS, 12)
    col_w2 = (CW - 16) // 2
    for i, item in enumerate(UTC_ITEMS):
        ix = MX + 8 + (i // 3) * col_w2
        iy = y + 20 + (i % 3) * 10
        fit_text(d, ix, iy, item, SANS, 12, col_w2 - 8, INK, min_size=10)
    y += 52

    # 8. DATE CHECK (48 px)
    y += 6
    d.rectangle([MX, y, W - MX, y + 56], outline=(220, 150, 150), width=1)
    f = font(SANS_B, 12)
    d.text((MX + 8, y + 3), "DATE CHECK \u2014 THESE ARE NOT 26 NOVEMBER", font=f, fill=RED)
    f = font(SANS, 10)
    for i, item in enumerate(DATE_CHECK):
        ix = MX + 8 + (i // 4) * col_w2
        iy = y + 17 + (i % 4) * 9
        fit_text(d, ix, iy, "\u00d7 " + item, SANS, 10, col_w2 - 8, INK, min_size=9)
    y += 56

    # 9. Map + ALSO ON (204 px)
    y += 6
    map_w, map_h = 490, 188
    map_x, map_y = MX, y + 16
    f = font(SANS_B, 12)
    d.text((MX, y), "WHERE IT HAPPENED \u2014 PINS 1\u201313", font=f, fill=NAVY)
    d.rectangle([map_x, map_y, map_x + map_w, map_y + map_h], outline=LIGHT_LINE, width=1)
    for poly in CONTINENTS:
        pts = [(map_x + (lon + 170) / 360 * map_w,
                map_y + (83 - lat) / 138 * map_h) for lon, lat in poly]
        d.polygon(pts, fill=MAP_FILL, outline=MAP_EDGE)
    for i in range(1, 14):
        s = by_num[i]
        px = map_x + (s["pin"]["lon"] + 170) / 360 * map_w
        py = map_y + (83 - s["pin"]["lat"]) / 138 * map_h
        num_badge(d, px - 8, py - 8, i, r=8)
    ax = MX + map_w + 12
    aw = W - MX - ax
    d.text((ax, y), "AND ALSO \u2014 STORIES 14\u201339", font=f, fill=NAVY)
    acol = (aw - 12) // 2
    for i in range(14, 40):
        s = by_num[i]
        head = ALSO_SHORT.get(i, s["headline"])
        line = "%d \u00b7 %s \u2014 %s" % (i, head, s["source"])
        ix = ax + ((i - 14) // 13) * (acol + 12)
        iy = y + 16 + ((i - 14) % 13) * 13
        fn = font(SANS_B, 9)
        d.text((ix, iy), "%d" % i, font=fn, fill=RED)
        rest = " \u00b7 %s \u2014 %s" % (head, s["source"])
        fit_text(d, ix + text_w(fn, "%d" % i) + 2, iy, rest, SANS, 9, acol - text_w(fn, "%d" % i) - 2,
                 INK, min_size=8)
    y += 202

    # 10. Footer (36 px, 3 lines)
    y += 4
    d.rectangle([MX, y, W - MX, y + 1], fill=RED)
    y += 4
    f = font(SANS, 10)
    for line in (FOOTER_L1, FOOTER_L2, FOOTER_L3):
        ff = fit_font(SANS, 10, line, CW, min_size=9)
        d.text(((W - text_w(ff, line)) / 2, y), line, font=ff, fill=(70, 70, 70))
        y += 11
    print("rendered; final y =", y, "fields:", len(fields), fields, "sources:", n_sources)
    img.save(os.path.join(HERE, "entry.png"), "PNG", optimize=True)


if __name__ == "__main__":
    main()
