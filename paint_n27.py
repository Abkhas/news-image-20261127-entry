#!/usr/bin/env python3
"""Paint the n27 one-day world news image: Friday 27 November 2026.

Fresh write for news-image-20261127 (47 stories, 11 regions). Renders a
deterministic 1024x1024 PNG with PIL + DejaVu fonts. Run:
    python3 paint_n27.py            # writes entry.png next to this file
    python3 paint_n27.py --check    # also prints the layout report
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

W, H = 1024, 1024
MARGIN = 14
CW = W - 2 * MARGIN  # 996 content width
PAPER = (247, 243, 232)
INK = (26, 26, 26)
RED = (163, 18, 26)
NAVY = (22, 35, 63)
GOLD = (255, 211, 77)
MUTED = (90, 84, 70)

# --- fonts -----------------------------------------------------------------
def _font(name, size):
    path = os.path.join(FONT_DIR, name)
    if not os.path.exists(path):
        path = os.path.join(FONT_DIR, "DejaVuSans.ttf")
    return ImageFont.truetype(path, size)

def serif_b(sz): return _font("DejaVuSerif-Bold.ttf", sz)
def serif(sz): return _font("DejaVuSerif.ttf", sz)
def serif_i(sz): return _font("DejaVuSerif-Italic.ttf", sz)
def sans_b(sz): return _font("DejaVuSans-Bold.ttf", sz)
def sans(sz): return _font("DejaVuSans.ttf", sz)

# --- text helpers ------------------------------------------------------------
def tw(text, font):
    return font.getlength(text)

def wrap(text, font, max_w):
    """Greedy word wrap; returns list of lines, each <= max_w."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if font.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

def fit_lines(text, font, max_w, max_lines):
    """Wrap and check the line budget; returns (lines, ok)."""
    lines = wrap(text, font, max_w)
    return lines, len(lines) <= max_lines

def rrect(d, box, rad, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=rad, fill=fill, outline=outline, width=width)

# --- story data ---------------------------------------------------------------
# Regions: EU EUROPE, ME MIDDLE EAST, EA EAST ASIA, SEA SE ASIA,
#          SA S. ASIA, AF AFRICA, OC OCEANIA, NA N. AMERICA,
#          LA LATIN AMERICA, SAM S. AMERICA, WO WORLD
REGION_NAMES = {
    "EU": "EUROPE", "ME": "MIDDLE EAST", "EA": "EAST ASIA", "SEA": "SE ASIA",
    "SA": "S. ASIA", "AF": "AFRICA", "OC": "OCEANIA", "NA": "N. AMERICA",
    "LA": "LATIN AMERICA", "SAM": "S. AMERICA", "WO": "WORLD",
}
REGION_COLORS = {
    "EU": (39, 64, 139), "ME": (156, 107, 0), "EA": (15, 107, 74),
    "SEA": (100, 140, 200), "SA": (122, 46, 143), "AF": (179, 84, 30),
    "OC": (14, 122, 134), "NA": (163, 18, 26), "LA": (74, 122, 31),
    "SAM": (200, 90, 60), "WO": (85, 85, 85),
}
CHIP_ORDER = ["NA", "EU", "ME", "EA", "SEA", "SA", "AF", "OC", "LA", "SAM", "WO"]

TAG_COLORS = {
    "CONFIRMED": (30, 122, 52),
    "REPORTED": (185, 126, 10),
    "OFFICIAL": (39, 64, 139),
    "CLAIM": (163, 18, 26),
}

HEROES = [
    dict(kicker="GULF OF OMAN \u00b7 ANNOUNCED FRI", region="ME", scene="runner",
         headline="US says it disabled blockade runner",
         body="US aircraft hit the Pacific Archer's stern off Bandar Abbas; propulsion disabled, crew safe.",
         tag="REPORTED", source="CENTCOM \u00b7 Reuters"),
    dict(kicker="BRUSSELS \u00b7 EU SUMMIT", region="EU", scene="summit",
         headline="EU summit ends with no deal",
         body="Leaders left Brussels in the early hours with no deal on the \u20ac1.78tn budget or \u20ac45bn Ukraine loan.",
         tag="OFFICIAL", source="Consilium \u00b7 Reuters"),
    dict(kicker="WELLINGTON \u00b7 FINAL COUNT", region="OC", scene="beehive",
         headline="NZ coalition one seat short",
         body="Final count: coalition 65 of 130, one short of a majority. The 7-seat Opportunity Party decides.",
         tag="CONFIRMED", source="Reuters"),
    dict(kicker="SHANGHAI \u00b7 MARKETS", region="EA", scene="stocks",
         headline="China stocks soar 4.2%",
         body="CSI 300 posts its best day in two years as Beijing pledges support; Shanghai +3.74%.",
         tag="CONFIRMED", source="Reuters"),
]

GRID = [
    dict(kicker="BERLIN \u00b7 BUDGET", region="EU", scene="bundestag",
         headline="German budget passes, \u20ac556bn",
         body="Backs it 317\u2013260; defence \u20ac109.7bn.",
         tag="OFFICIAL", source="Reuters"),
    dict(kicker="LONDON \u00b7 CYBER", region="EU", scene="cyber",
         headline="Benefits offline after cyber hit",
         body="DWP takes services offline; payments unaffected.",
         tag="REPORTED", source="gov.uk"),
    dict(kicker="MEXICO CITY \u00b7 DIPLOMACY", region="LA", scene="letter",
         headline="Mexico files DEA complaint",
         body="Protests US tip line on cartels; envoy to review.",
         tag="OFFICIAL", source="Reuters"),
    dict(kicker="OTTAWA \u00b7 COURT", region="NA", scene="court",
         headline="Court largely upholds Bill 21",
         body="Backs Quebec's symbols law; one part struck down.",
         tag="CONFIRMED", source="Reuters \u00b7 BBC"),
    dict(kicker="NEW DELHI \u00b7 PARLIAMENT", region="SA", scene="parliament",
         headline="India backs 50% bigger House",
         body="Cabinet clears plan; seats 543 to ~816.",
         tag="CONFIRMED", source="Reuters"),
    dict(kicker="ROME \u00b7 HUNGER", region="WO", scene="wheat",
         headline="16 hunger hotspots named",
         body="FAO\u2013WFP list grows 13 to 16; famine risk.",
         tag="OFFICIAL", source="FAO \u00b7 WFP"),
    dict(kicker="KYIV \u00b7 WAR", region="EU", scene="drones",
         headline="155 drones fired at Ukraine",
         body="83 jet Shaheds among them; defences down 110.",
         tag="REPORTED", source="Reuters"),
    dict(kicker="GAZA CITY \u00b7 WAR", region="ME", scene="gaza",
         headline="Strike kills 2 at MSF clinic",
         body="Israel says two were Hamas; MSF: direct hit.",
         tag="REPORTED", source="Reuters \u00b7 BBC"),
    dict(kicker="LONDON \u00b7 MARKETS", region="EU", scene="brent",
         headline="Brent settles $95.44",
         body="Settles down 1.2%; weekly gain +3.1%.",
         tag="CONFIRMED", source="Reuters \u00b7 WSJ"),
    dict(kicker="MOMBASA \u00b7 COURT", region="AF", scene="scales",
         headline="Cult chief guilty, 123 deaths",
         body="Paul Mackenzie convicted; 123 deaths.",
         tag="CONFIRMED", source="Reuters"),
]

# ALSO ON: (short line, region). 33 lines, each must fit its column.
ALSO_ON = [
    ("Storm: 500k still out", "NA"),
    ("Malinin 114.81", "EA"),
    ("Spain votes Sunday", "EU"),
    ("Karachi toll now 7", "SA"),
    ("Steelers 27\u20135", "NA"),
    ("Children return home", "EU"),
    ("Pakistan backs Saudi", "ME"),
    ("Gukesh 1.5\u20131.5", "EU"),
    ("Trade gap $149.5bn", "NA"),
    ("SAP security incident", "EU"),
    ("Zelensky: 'strange'", "EU"),
    ("Parade returns Sat", "NA"),
    ("USWNT 8\u20130", "NA"),
    ("6 N. Koreans return", "EA"),
    ("Tokyo inflation 2.9%", "EA"),
    ("Uganda mRNA plant", "AF"),
    ("M\u00e1rquez to retire", "EU"),
    ("Norway Atlantic folds", "EU"),
    ("Deepest eruption", "OC"),
    ("Brazil real +4%", "SAM"),
    ("Tanker capsizes, Ibiza", "EU"),
    ("Depardieu faces trial", "EU"),
    ("2 Iraqis arrested", "EU"),
    ("CPTPP opens talks", "SEA"),
    ("Marseille violence", "EU"),
    ("Madurai lamp ruling", "SA"),
    ("Miners search ends", "NA"),
    ("HK anniversary", "EA"),
    ("Black Friday sales", "NA"),
    ("UK migration 200k", "EU"),
    ("Kyiv warns grid cuts", "EU"),
    ("New sub for Putin", "EU"),
    ("Chief's son survives", "ME"),
]

TIMELINE = [
    ("01:00", "NZ count: coalition 65/130"),
    ("07:00", "Shanghai close: CSI 300 +4.2%"),
    ("08:11", "DWP takes benefits offline"),
    ("16:00", "German budget passes, \u20ac556bn"),
    ("17:00", "CENTCOM: blockade runner hit"),
    ("19:30", "Brent settles at $95.44"),
    ("20:00", "Brazil real closes +4%"),
    ("21:00", "Wall Street closes"),
]

STATS = [
    ("65/130", "NZ COALITION"),
    ("+4.2%", "BEST DAY IN ~2 YRS"),
    ("\u20ac556BN", "GERMAN 2027 BUDGET"),
    ("155", "DRONES AT UKRAINE"),
    ("$95.44", "BRENT SETTLES"),
    ("500,000+", "STILL WITHOUT POWER"),
    ("16", "HUNGER HOTSPOTS"),
]

MAP_PINS = [
    ("1 New York", 28, 32), ("2 Wellington", 168, 86), ("3 Shanghai", 140, 38),
    ("4 Brussels", 92, 30), ("5 Berlin", 104, 20), ("6 London", 82, 16),
    ("7 Gulf of Oman", 121, 50), ("8 Tokyo", 157, 33), ("9 Gaza City", 107, 44),
]

DATE_CHECK = [
    ("EARLIER NEWS LEFT OUT", None),
    ("25 Nov \u2014 Egypt tanker fire, Cairo (31 dead)", None),
    ("25 Nov \u2014 US tariffs round; Bangladesh wage deal", None),
    ("26 Nov \u2014 Kuwait drone attack (2 killed)", None),
    ("26 Nov \u2014 Jazan refinery attack; Gukesh Game 3", None),
    ("26 Nov \u2014 Ebola cases pass 12,021", None),
    ("Not yet: Macy's parade Sat 28 Nov", None),
    ("Not yet: Gukesh Game 4 Sat 28 Nov", None),
    ("Not yet: Spain votes Sun 29 Nov", None),
]

FOOTER_SOURCES = ("Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 WSJ \u00b7 gov.uk \u00b7 CENTCOM \u00b7 "
                  "Consilium \u00b7 US Soccer \u00b7 CONCACAF \u00b7 NFL \u00b7 FIDE \u00b7 ChessBase \u00b7 "
                  "FAO/WFP \u00b7 US Census Bureau \u00b7 Computer Weekly \u00b7 The Times \u00b7 "
                  "Yonhap \u00b7 Steelers.com \u00b7 AAP. All times UTC. Illustrations are drawings.")

MASTHEAD = "FRIDAY 27 NOVEMBER 2026"
DEK = "US says it disabled a blockade runner, the EU summit ends with no deal \u2014 and China stocks soar."

# --- banner scenes -------------------------------------------------------------
def star(d, cx, cy, r, fill):
    pts = []
    import math
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=fill)

def scene_runner(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(14, 42, 74))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(18, 63, 99))
    d.ellipse([x + w - 52, y + 10, x + w - 22, y + 40], fill=(232, 220, 180))
    # tanker: hull + containers + funnel
    hx, hy = x + 18, y + h - 46
    d.polygon([(hx, hy), (hx + 150, hy), (hx + 138, hy + 22),
               (hx + 10, hy + 22)], fill=(32, 32, 38))
    for i, c in enumerate([(178, 62, 52), (214, 164, 60), (70, 130, 90)]):
        d.rectangle([hx + 16 + i * 34, hy - 26, hx + 44 + i * 34, hy - 2], fill=c)
    d.rectangle([hx + 124, hy - 34, hx + 138, hy - 2], fill=(220, 220, 210))
    # strike burst on the stern + smoke
    bx, by = hx + 8, hy - 6
    for ang in range(0, 360, 30):
        import math
        ex = bx + 26 * math.cos(math.radians(ang))
        ey = by + 26 * math.sin(math.radians(ang))
        d.line([(bx, by), (ex, ey)], fill=(255, 170, 40), width=3)
    d.ellipse([bx - 12, by - 12, bx + 12, by + 12], fill=(255, 120, 30))
    d.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=(255, 220, 120))
    for wy in (h - 16, h - 8):
        for wx in range(10, w - 10, 26):
            d.line([(x + wx, y + wy), (x + wx + 14, y + wy)], fill=(140, 190, 220), width=2)

def scene_summit(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(28, 47, 94))
    import math
    cx, cy, rr = x + w / 2, y + 42, 34
    for i in range(12):
        ang = -math.pi / 2 + i * math.pi / 6
        star(d, cx + rr * math.cos(ang), cy + rr * math.sin(ang), 7, (255, 211, 77))
    # council building: base + dome
    d.rectangle([x + 30, y + h - 34, x + w - 30, y + h], fill=(216, 201, 163))
    d.rectangle([x + 30, y + h - 44, x + w - 30, y + h - 34], fill=(190, 172, 128))
    d.pieslice([x + w / 2 - 34, y + h - 78, x + w / 2 + 34, y + h - 10],
               180, 360, fill=(232, 220, 188))
    for i in range(6):
        px = x + 48 + i * 28
        d.rectangle([px, y + h - 30, px + 10, y + h - 6], fill=(120, 100, 60))

def scene_beehive(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(20, 82, 74))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(12, 60, 54))
    # beehive: stacked widening tiers
    tiers = [(86, 34), (104, 30), (122, 28), (140, 26)]
    yy = y + 14
    for tw_, th in tiers:
        d.rectangle([x + w / 2 - tw_ / 2, yy, x + w / 2 + tw_ / 2, yy + th],
                    fill=(232, 220, 188), outline=(150, 130, 90))
        yy += th
    d.rectangle([x + w / 2 - 14, y + 14 - 8, x + w / 2 + 14, y + 14],
                fill=(232, 220, 188))
    # ballot box + tick
    bx, by = x + w - 62, y + h - 44
    d.rectangle([bx, by, bx + 44, by + 30], fill=(245, 245, 240),
                outline=(163, 18, 26), width=2)
    d.line([(bx + 8, by + 16), (bx + 18, by + 25), (bx + 36, by + 6)],
           fill=(163, 18, 26), width=4)
    d.ellipse([x + 16, y + 16, x + 26, y + 26], fill=(255, 211, 77))
    d.ellipse([x + 34, y + 30, x + 42, y + 38], fill=(255, 211, 77))

def scene_stocks(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(11, 61, 46))
    # skyline silhouette
    for i, (bw, bh) in enumerate([(26, 34), (20, 52), (30, 42), (18, 60), (26, 38)]):
        bx = x + 12 + i * 44
        d.rectangle([bx, y + h - bh, bx + bw, y + h], fill=(6, 38, 28))
        for wy in range(y + h - bh + 6, y + h - 6, 10):
            d.rectangle([bx + 5, wy, bx + 9, wy + 4], fill=(255, 211, 77))
    # rising bars + arrow
    bars = [22, 34, 30, 48, 62, 82]
    for i, bh in enumerate(bars):
        bx = x + 14 + i * 36
        d.rectangle([bx, y + h - 18 - bh, bx + 22, y + h - 18], fill=(127, 208, 138))
    d.line([(x + 16, y + h - 100), (x + w - 20, y + h - 108 + 78)], fill=(0, 0, 0), width=0)
    import math
    pts = [(x + 20, y + 34), (x + 60, y + 52), (x + 100, y + 40),
           (x + 140, y + 24), (x + 180, y + 30), (x + 216, y + 10)]
    d.line(pts, fill=(255, 211, 77), width=4, joint="curve")
    d.polygon([(x + 216, y + 10), (x + 196, y + 12), (x + 210, y + 26)],
              fill=(255, 211, 77))

def scene_bundestag(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(28, 47, 94))
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(20, 34, 70))
    d.pieslice([x + w / 2 - 26, y + 2, x + w / 2 + 26, y + 30], 180, 360,
               fill=(216, 201, 163))
    for i in range(4):
        px = x + 18 + i * 44
        d.rectangle([px, y + 12, px + 12, y + h - 10], fill=(216, 201, 163))

def scene_cyber(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 24, 30))
    d.rectangle([x + 14, y + 5, x + w - 14, y + h - 9], fill=(40, 90, 140),
                outline=(200, 200, 200), width=1)
    d.polygon([(x + w / 2, y + 8), (x + w / 2 + 12, y + 28), (x + w / 2 - 12, y + 28)],
              fill=(255, 211, 77))
    d.rectangle([x + w / 2 - 1, y + 13, x + w / 2 + 1, y + 21], fill=(24, 24, 30))
    d.rectangle([x + w / 2 - 1, y + 23, x + w / 2 + 1, y + 25], fill=(24, 24, 30))

def scene_skater(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(168, 205, 225))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(225, 240, 248))
    d.arc([x + 20, y - 6, x + w - 20, y + h + 6], 200, 340, fill=(20, 60, 110), width=3)
    d.ellipse([x + w / 2 - 5, y + 10, x + w / 2 + 5, y + 20], fill=(20, 60, 110))
    d.line([(x + w / 2, y + 20), (x + w / 2 + 16, y + 30)], fill=(20, 60, 110), width=3)
    d.line([(x + w / 2, y + 20), (x + w / 2 - 14, y + 32)], fill=(20, 60, 110), width=3)
    star(d, x + 30, y + 12, 5, (255, 211, 77))
    star(d, x + w - 34, y + 20, 4, (255, 255, 255))

def scene_court(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(52, 52, 60))
    d.polygon([(x + 10, y + 12), (x + w - 10, y + 12), (x + w / 2, y + 2)],
              fill=(216, 201, 163))
    for i in range(4):
        px = x + 22 + i * 42
        d.rectangle([px, y + 12, px + 10, y + h - 8], fill=(216, 201, 163))
    d.polygon([(x + w / 2, y + h - 22), (x + w / 2 + 9, y + h - 8),
               (x + w / 2, y + h - 2), (x + w / 2 - 9, y + h - 8)],
              fill=(163, 18, 26))

def scene_football(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 94, 52))
    for wy in range(y + 6, y + h, 12):
        d.line([(x, wy), (x + w, wy)], fill=(255, 255, 255), width=1)
    d.ellipse([x + w / 2 - 34, y + h / 2 - 11, x + w / 2 + 34, y + h / 2 + 11],
              fill=(122, 74, 34), outline=(240, 220, 190), width=2)
    d.line([(x + w / 2 - 18, y + h / 2), (x + w / 2 + 18, y + h / 2)],
           fill=(240, 220, 190), width=2)
    for lx in (-12, -4, 4, 12):
        d.line([(x + w / 2 + lx, y + h / 2 - 5), (x + w / 2 + lx, y + h / 2 + 5)],
               fill=(240, 220, 190), width=2)

def scene_soccer(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 110, 60))
    d.ellipse([x + 8, y + 4, x + w - 8, y + h - 4], outline=(255, 255, 255), width=2)
    d.line([(x + w / 2, y + 4), (x + w / 2, y + h - 4)], fill=(255, 255, 255), width=2)
    cx, cy = x + w / 2, y + h / 2
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(255, 255, 255),
              outline=(30, 30, 30), width=1)
    d.polygon([(cx, cy - 6), (cx + 6, cy - 2), (cx + 4, cy + 5),
               (cx - 4, cy + 5), (cx - 6, cy - 2)], fill=(30, 30, 30))

def scene_drones(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 24, 44))
    star(d, x + 20, y + 10, 4, (255, 211, 77))
    star(d, x + w - 24, y + 14, 3, (255, 255, 255))
    for i, (dx, dy) in enumerate([(40, 22), (90, 12), (140, 26), (70, 30)]):
        d.line([(x + dx - 22, y + dy + 4), (x + dx, y + dy)], fill=(180, 180, 180), width=1)
        d.ellipse([x + dx - 3, y + dy - 3, x + dx + 3, y + dy + 3], fill=(220, 220, 220))
        d.line([(x + dx - 7, y + dy), (x + dx + 7, y + dy)], fill=(220, 220, 220), width=2)
    d.polygon([(x + w / 2, y + h - 4), (x + w / 2 + 14, y + h - 22),
               (x + w / 2 - 14, y + h - 22)], fill=(255, 170, 40))

def scene_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 138, 74))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(74, 56, 48))
    for i, (bw, bh) in enumerate([(22, 16), (16, 24), (26, 14), (18, 20)]):
        bx = x + 10 + i * 46
        d.rectangle([bx, y + h - bh - 6, bx + bw, y + h - 6], fill=(40, 30, 26))
    d.ellipse([x + w - 44, y + 6, x + w - 20, y + 22], fill=(245, 230, 200))
    for i in range(3):
        d.ellipse([x + 30 + i * 12, y + 2 + i * 4, x + 52 + i * 12, y + 16 + i * 4],
                  fill=(120, 110, 105))

def scene_brent(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 36, 56))
    for gy in range(y + 8, y + h - 4, 9):
        d.line([(x + 6, gy), (x + w - 6, gy)], fill=(40, 70, 100), width=1)
    pts = [(x + 10, y + 26), (x + 46, y + 18), (x + 82, y + 22),
           (x + 118, y + 8), (x + 154, y + 14), (x + w - 10, y + 20)]
    d.line(pts, fill=(127, 208, 138), width=3, joint="curve")
    d.ellipse([x + 112, y + 2, x + 124, y + 14], fill=(255, 211, 77))

def scene_scales(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(60, 52, 44))
    cx = x + w / 2
    d.line([(cx, y + 6), (cx, y + h - 8)], fill=(216, 201, 163), width=3)
    d.line([(cx - 34, y + 12), (cx + 34, y + 12)], fill=(216, 201, 163), width=3)
    for sx in (cx - 34, cx + 34):
        d.line([(sx, y + 12), (sx, y + 24)], fill=(216, 201, 163), width=2)
        d.polygon([(sx - 12, y + 24), (sx + 12, y + 24), (sx, y + 34)],
                  outline=(216, 201, 163), width=2)
    d.ellipse([cx - 5, y + 2, cx + 5, y + 12], fill=(255, 211, 77))

def scene_letter(d, x, y, w, h):
    # formal complaint: sealed envelope on navy
    d.rectangle([x, y, x + w, y + h], fill=(28, 47, 94))
    d.rectangle([x + 62, y + 5, x + w - 62, y + h - 5], fill=(245, 245, 240))
    d.line([(x + 62, y + 5), (x + w / 2, y + 19)], fill=(140, 140, 140), width=1)
    d.line([(x + w - 62, y + 5), (x + w / 2, y + 19)], fill=(140, 140, 140), width=1)
    d.ellipse([x + w / 2 - 5, y + 22, x + w / 2 + 5, y + 32], fill=(163, 18, 26))

def scene_parliament(d, x, y, w, h):
    # parliament house: saffron sky, sandstone dome + columns
    d.rectangle([x, y, x + w, y + h], fill=(176, 84, 30))
    d.pieslice([x + w / 2 - 20, y + 2, x + w / 2 + 20, y + 22], 180, 360,
               fill=(232, 220, 188))
    for i in range(5):
        px = x + 30 + i * 28
        d.rectangle([px, y + 14, px + 9, y + h - 6], fill=(232, 220, 188))
    d.rectangle([x + 20, y + h - 8, x + w - 20, y + h], fill=(232, 220, 188))

def scene_wheat(d, x, y, w, h):
    # hunger hotspots: wheat stalks on a green field
    d.rectangle([x, y, x + w, y + h], fill=(46, 110, 52))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(30, 80, 38))
    for sx in (40, 80, 120, 160):
        cx = x + sx
        d.line([(cx, y + h - 8), (cx, y + 8)], fill=(232, 200, 90), width=2)
        for gy in (10, 16, 22):
            d.ellipse([cx - 5, y + gy, cx + 5, y + gy + 6], fill=(255, 211, 77))

SCENES = {
    "runner": scene_runner, "summit": scene_summit, "beehive": scene_beehive,
    "stocks": scene_stocks, "bundestag": scene_bundestag, "cyber": scene_cyber,
    "skater": scene_skater, "court": scene_court, "football": scene_football,
    "soccer": scene_soccer, "drones": scene_drones, "gaza": scene_gaza,
    "brent": scene_brent, "scales": scene_scales,
    "letter": scene_letter, "parliament": scene_parliament, "wheat": scene_wheat,
}

# --- layout ----------------------------------------------------------------------
def tag_chip(d, x, y, tag, source):
    """Colored tag pill + source text. Returns total width used."""
    f_tag, f_src = sans_b(10), sans(10)
    tw_ = f_tag.getlength(tag)
    pw = int(tw_) + 12
    d.rounded_rectangle([x, y, x + pw, y + 15], radius=3, fill=TAG_COLORS[tag])
    d.text((x + 6, y + 2), tag, font=f_tag, fill=(255, 255, 255))
    d.text((x + pw + 5, y + 2), source, font=f_src, fill=MUTED)
    return pw + 5 + int(f_src.getlength(source))

def draw_hero(d, x, y, w, hero):
    SCENES[hero["scene"]](d, x, y, w, 104)
    yy = y + 104 + 6
    d.text((x, yy), hero["kicker"], font=sans_b(12), fill=RED)
    yy += 16
    lines, _ = fit_lines(hero["headline"], serif_b(22), w, 2)
    for ln in lines:
        d.text((x, yy), ln, font=serif_b(22), fill=INK)
        yy += 25
    blines, _ = fit_lines(hero["body"], sans(14), w, 3)
    for ln in blines:
        d.text((x, yy), ln, font=sans(14), fill=(48, 48, 48))
        yy += 17
    yy += 2
    tag_chip(d, x, yy, hero["tag"], hero["source"])

def draw_grid_card(d, x, y, w, card):
    SCENES[card["scene"]](d, x, y, w, 38)
    yy = y + 38 + 4
    d.text((x, yy), card["kicker"], font=sans_b(11), fill=RED)
    yy += 14
    lines, _ = fit_lines(card["headline"], serif_b(20), w, 2)
    for ln in lines:
        d.text((x, yy), ln, font=serif_b(20), fill=INK)
        yy += 21
    blines, _ = fit_lines(card["body"], sans(14), w, 2)
    for ln in blines:
        d.text((x, yy), ln, font=sans(14), fill=(48, 48, 48))
        yy += 16
    yy += 1
    tag_chip(d, x, yy, card["tag"], card["source"])

def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(242, 236, 220),
                outline=(185, 172, 134))
    land = (227, 217, 189)
    edge = (185, 172, 134)
    polys = [
        [(8, 18), (30, 8), (52, 14), (48, 30), (36, 44), (22, 40), (10, 30)],
        [(34, 52), (48, 50), (52, 66), (42, 80), (34, 66)],
        [(88, 12), (102, 10), (106, 20), (96, 26), (88, 20)],
        [(92, 32), (108, 30), (114, 44), (104, 60), (94, 52)],
        [(108, 10), (150, 6), (168, 16), (160, 34), (138, 44), (120, 36), (110, 22)],
        [(148, 64), (168, 62), (172, 72), (154, 76)],
    ]
    for poly in polys:
        pts = [(x + px, y + py) for px, py in poly]
        d.polygon(pts, fill=land, outline=edge)
    for i, (label, px, py) in enumerate(MAP_PINS, start=1):
        cx, cy = x + px, y + py
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=RED,
                  outline=(255, 255, 255), width=1)
        nf = sans_b(9)
        num = str(i)
        d.text((cx - nf.getlength(num) / 2, cy - 6), num, font=nf,
               fill=(255, 255, 255))

def region_counts():
    counts = {r: 0 for r in REGION_NAMES}
    for s in HEROES + GRID:
        counts[s["region"]] += 1
    for _, r in ALSO_ON:
        counts[r] += 1
    return counts

def layout_problems():
    """Measure every text block against its box; return a list of problems."""
    probs = []
    # masthead + dek
    size = 60
    while serif_b(size).getlength(MASTHEAD) > CW and size > 30:
        size -= 1
    if serif_b(size).getlength(MASTHEAD) > CW:
        probs.append("masthead does not fit")
    if serif_i(19).getlength(DEK) > CW:
        probs.append("dek too wide: %.0f" % serif_i(19).getlength(DEK))
    # region chips
    counts = region_counts()
    total = sum(counts.values())
    if total != 47:
        probs.append("story total %d != 47" % total)
    chip_w = 0
    for r in CHIP_ORDER:
        label = "%s %d" % (REGION_NAMES[r], counts[r])
        chip_w += int(sans_b(10).getlength(label)) + 14 + 6
    if chip_w > CW:
        probs.append("region chips too wide: %d" % chip_w)
    # stats labels must fit one line (a wrapped 2nd line collides with TAGS)
    for num, label in STATS:
        if sans_b(9).getlength(label) > CW / 7 - 6:
            probs.append("stat label too wide for one line: %r" % label)
    for t, txt in TIMELINE:
        if sans(12).getlength(txt) > 200:
            probs.append("timeline text too wide: %r" % txt)
    # heroes
    for hero in HEROES:
        _, ok = fit_lines(hero["headline"], serif_b(22), 241, 2)
        if not ok:
            probs.append("hero headline >2 lines: %r" % hero["headline"])
        _, ok = fit_lines(hero["body"], sans(14), 241, 3)
        if not ok:
            probs.append("hero body >3 lines: %r" % hero["body"])
    # grid
    for card in GRID:
        _, ok = fit_lines(card["headline"], serif_b(20), 192, 2)
        if not ok:
            probs.append("grid headline >2 lines: %r" % card["headline"])
        _, ok = fit_lines(card["body"], sans(14), 192, 2)
        if not ok:
            probs.append("grid body >2 lines: %r" % card["body"])
    # ALSO ON
    for txt, _ in ALSO_ON:
        if sans(13).getlength(txt) > 141:
            probs.append("ALSO ON too wide (%.0f): %r"
                         % (sans(13).getlength(txt), txt))
    # DATE CHECK
    for txt, _ in DATE_CHECK:
        if sans(12).getlength(txt) > 309:
            probs.append("DATE CHECK too wide: %r" % txt)
    if serif_b(12).getlength("Every story on this page is 27 Nov 2026.") > 309:
        probs.append("DATE CHECK footer too wide")
    # footer
    flines = wrap(FOOTER_SOURCES, sans(10), CW)
    if len(flines) > 2:
        probs.append("footer wraps to %d lines" % len(flines))
    return probs

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    counts = region_counts()

    # topline
    top = "THE WORLD IN ONE DAY  \u00b7  47 STORIES  \u00b7  11 REGIONS"
    tf = sans_b(14)
    d.text(((W - tf.getlength(top)) / 2, 8), top, font=tf, fill=RED)

    # masthead (shrink to fit)
    size = 60
    while serif_b(size).getlength(MASTHEAD) > CW and size > 30:
        size -= 1
    mf = serif_b(size)
    d.text(((W - mf.getlength(MASTHEAD)) / 2, 26), MASTHEAD, font=mf, fill=INK)
    d.rectangle([MARGIN, 90, W - MARGIN, 93], fill=RED)

    # dek
    df = serif_i(19)
    d.text(((W - df.getlength(DEK)) / 2, 98), DEK, font=df, fill=INK)

    # region chips
    chips = []
    for r in CHIP_ORDER:
        label = "%s %d" % (REGION_NAMES[r], counts[r])
        chips.append((label, int(sans_b(10).getlength(label)) + 14,
                      REGION_COLORS[r]))
    total_w = sum(w for _, w, _ in chips) + 6 * (len(chips) - 1)
    cx = (W - total_w) / 2
    for label, w, color in chips:
        d.rounded_rectangle([cx, 122, cx + w, 144], radius=11, fill=color)
        lf = sans_b(10)
        d.text((cx + (w - lf.getlength(label)) / 2, 130), label, font=lf,
               fill=(255, 255, 255))
        cx += w + 6

    # timeline band
    d.rectangle([MARGIN, 150, W - MARGIN, 198], fill=NAVY)
    d.text((MARGIN + 10, 155), "FRI 27 NOV \u2014 THE DAY IN UTC",
           font=sans_b(12), fill=GOLD)
    for i, (t, txt) in enumerate(TIMELINE):
        col, row = i % 4, i // 4
        tx = MARGIN + 10 + col * 249
        ty = 172 + row * 14
        d.text((tx, ty), t, font=sans_b(12), fill=GOLD)
        d.text((tx + 42, ty), txt, font=sans(12), fill=(255, 255, 255))

    # heroes
    hw = 241
    for i, hero in enumerate(HEROES):
        draw_hero(d, MARGIN + i * (hw + 10), 206, hw, hero)

    # stats strip
    d.line([(MARGIN, 460), (W - MARGIN, 460)], fill=INK, width=1)
    for i, (num, label) in enumerate(STATS):
        colx = MARGIN + i * (CW / 7)
        colw = CW / 7
        nf = serif_b(27)
        d.text((colx + (colw - nf.getlength(num)) / 2, 464), num, font=nf, fill=RED)
        llines = wrap(label, sans_b(9), colw - 6)
        ly = 492
        for ln in llines[:2]:
            lf = sans_b(9)
            d.text((colx + (colw - lf.getlength(ln)) / 2, ly), ln, font=lf, fill=INK)
            ly += 10
    d.line([(MARGIN, 506), (W - MARGIN, 506)], fill=INK, width=1)

    # tags legend
    tx = MARGIN
    d.text((tx, 512), "TAGS", font=sans_b(11), fill=INK)
    tx += 44
    tag_defs = [("CLAIM", "one party asserts it"),
                ("OFFICIAL", "an official source"),
                ("REPORTED", "outlets report it"),
                ("CONFIRMED", "verified")]
    for tag, expl in tag_defs:
        f_tag = sans_b(10)
        pw = int(f_tag.getlength(tag)) + 10
        d.rounded_rectangle([tx, 512, tx + pw, 526], radius=3, fill=TAG_COLORS[tag])
        d.text((tx + 5, 514), tag, font=f_tag, fill=(255, 255, 255))
        tx += pw + 4
        d.text((tx, 514), expl, font=sans(11), fill=MUTED)
        tx += int(sans(11).getlength(expl)) + 14

    # grid: 2 rows x 5
    gw = 192
    for row in range(2):
        for col in range(5):
            card = GRID[row * 5 + col]
            draw_grid_card(d, MARGIN + col * (gw + 8), 530 + row * 146, gw, card)

    # bottom band: map | ALSO ON | DATE CHECK
    by = 822
    # map
    d.text((MARGIN, by), "WHERE IT HAPPENED", font=sans_b(13), fill=INK)
    draw_map(d, MARGIN, by + 18, 185, 90)
    for i, (label, _, _) in enumerate(MAP_PINS):
        col, r = i % 2, i // 2
        lx = MARGIN + col * 96
        ly = by + 112 + r * 12.5
        d.text((lx, ly), label, font=sans(11), fill=INK)
    # ALSO ON
    ax = MARGIN + 185 + 8
    d.text((ax, by), "ALSO ON \u2014 FRIDAY 27 NOVEMBER 2026", font=sans_b(13), fill=INK)
    for ci in range(3):
        colx = ax + ci * 159
        for ri in range(11):
            txt, reg = ALSO_ON[ci * 11 + ri]
            ly = by + 18 + ri * 14.2
            d.rectangle([colx, ly + 4, colx + 6, ly + 10], fill=REGION_COLORS[reg])
            d.text((colx + 10, ly), txt, font=sans(13), fill=INK)
    # DATE CHECK
    dx = MARGIN + 185 + 8 + 470 + 8
    d.rounded_rectangle([dx, by, dx + 325, by + 174], radius=6,
                        outline=RED, width=2)
    d.text((dx + 10, by + 8), "NOT ON THIS PAGE", font=sans_b(13), fill=RED)
    ly = by + 26
    for txt, _ in DATE_CHECK:
        bold = txt.startswith("Not yet")
        f = sans_b(12) if bold else sans(12)
        d.text((dx + 10, ly), txt, font=f, fill=INK if not bold else RED)
        ly += 13.5
    d.text((dx + 10, by + 174 - 22),
           "Every story on this page is 27 Nov 2026.",
           font=serif_b(12), fill=RED)

    # footer
    flines = wrap(FOOTER_SOURCES, sans(10), CW)
    fy = 998
    for ln in flines:
        d.text((MARGIN, fy), ln, font=sans(10), fill=MUTED)
        fy += 11
    return img

def main():
    check = "--check" in sys.argv
    probs = layout_problems()
    img = build()
    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG")
    data = open(out, "rb").read()
    sha = hashlib.sha256(data).hexdigest()
    print("entry.png: %d bytes sha256=%s" % (len(data), sha))
    print("stories: 47  regions: %d  counts: %s"
          % (len([r for r, c in region_counts().items() if c]), region_counts()))
    if probs:
        print("LAYOUT PROBLEMS (%d):" % len(probs))
        for p in probs:
            print("  - " + p)
        if check:
            sys.exit(1)
    else:
        print("LAYOUT OK: 0 problems")
    if check:
        img2 = build()
        img2.save("/tmp/entry-check2.png", "PNG")
        sha2 = hashlib.sha256(open("/tmp/entry-check2.png", "rb").read()).hexdigest()
        print("determinism: %s (second render sha %s)"
              % ("MATCH" if sha2 == sha else "MISMATCH", sha2))
        if sha2 != sha:
            sys.exit(1)

if __name__ == "__main__":
    main()
