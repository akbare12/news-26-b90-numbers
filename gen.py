#!/usr/bin/env python3
"""Render entry.png for make.fun news-image-20261126, account b90, layout V88.
Numbers-only front page: 3 heroes + 10 cards + 37 ALSO = 50 stories.
All facts from KANON-20261126.md. All strings measured with PIL metrics;
nothing is silently truncated - every fit is asserted.
"""
import hashlib
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
M = 16                      # outer margin
X0, X1 = M, W - M
CW = X1 - X0                # 992 content width

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
_cache = {}


def F(size, bold=False, italic=False):
    key = (size, bold, italic)
    if key not in _cache:
        if italic:
            path = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"
            _cache[key] = ImageFont.truetype(path, size)
            return _cache[key]
        name = "DejaVuSans"
        if bold:
            name += "-Bold"
        _cache[key] = ImageFont.truetype(os.path.join(FONT_DIR, name + ".ttf"), size)
    return _cache[key]


def tw(text, font):
    return font.getlength(text)


def wrap(text, font, width):
    """Greedy wrap; returns lines. Caller asserts len(lines) fits."""
    words = text.split(" ")
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if tw(trial, font) <= width:
            cur = trial
        else:
            assert cur, "single word too wide: %r" % w
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_lines(text, font, width, max_lines):
    lines = wrap(text, font, width)
    assert len(lines) <= max_lines, "TEXT OVERFLOW %d lines: %r" % (len(lines), text)
    return lines


# ---------------------------------------------------------------- text registry
# Every drawn text registers its bbox; dividers are asserted not to cut any.
BOXES = []


def reg_box(x0, y0, x1, y1, what):
    BOXES.append((x0, y0, x1, y1, what))


def draw_text(d, xy, text, font, fill, anchor="la"):
    d.text(xy, text, font=font, fill=fill, anchor=anchor)
    b = d.textbbox(xy, text, font=font, anchor=anchor)
    reg_box(b[0], b[1], b[2], b[3], text[:40])
    return b


def draw_wrapped(d, x, y, lines, font, fill, lh):
    boxes = []
    for ln in lines:
        boxes.append(draw_text(d, (x, y), ln, font, fill))
        y += lh
    return y, boxes


def hline(d, x0, x1, y, fill, width=1):
    for (bx0, by0, bx1, by1, what) in BOXES:
        assert not (by0 - 2 <= y <= by1 + 2), "divider cuts text %r" % what
    d.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- palette
INK = (18, 18, 18)
PAPER = (250, 248, 243)
RED = (178, 34, 34)
NAVY = (16, 42, 74)
BLUE = (28, 84, 150)
GOLD = (176, 128, 20)
GREY = (90, 90, 90)
LGREY = (210, 208, 200)
CARD_BG = (255, 255, 255)
SKY = (214, 232, 244)
SEA = (206, 226, 238)
LAND = (226, 222, 205)
DATE_BG = (16, 42, 74)
TAG_C = (16, 110, 40)
TAG_R = (176, 128, 20)
TAG_CL = (178, 34, 34)


def tag_fill(tag):
    return {"[C]": TAG_C, "[R]": TAG_R, "[CL]": TAG_CL}[tag]


# ---------------------------------------------------------------- content
HEROES = [
    {
        "kicker": "NEW YORK  ·  THANKSGIVING",
        "title": "MACY'S 100TH PARADE POSTPONED",
        "deck": "First weather delay in parade history; high winds force a move to Sat 28 Nov, 08:30 ET.",
        "why": "WHY IT MATTERS: A century-old Thanksgiving ritual bends to the storm — the first time weather, not war, has stopped it.",
        "stat": "100TH PARADE  ·  GUSTS 60 MPH  ·  SAT 28 NOV 08:30 ET",
        "tag": "[C]", "tag_note": "",
        "label": "100TH", "art": "macys",
    },
    {
        "kicker": "STRAIT OF HORMUZ  ·  IRAN WAR",
        "title": "IRGC CLAIMS 2 TANKERS HIT BY MINES",
        "deck": "A supertanker carrying 2M barrels is said ablaze off Khasab; the claim is unverified.",
        "why": "WHY IT MATTERS: If true, the sea war widens to the world's busiest oil chokepoint in a single day.",
        "stat": "2M BARRELS  ·  2 TANKERS CLAIMED  ·  BRENT $93.80",
        "tag": "[CL]", "tag_note": "",
        "label": "2M", "art": "tanker",
    },
    {
        "kicker": "TRADE  ·  MARKETS",
        "title": "TRUMP TARIFFS: MARKETS REBOUND",
        "deck": "Stocks rally as new tariffs on 14 partners look milder than feared; STOXX 600 up 1.6%.",
        "why": "WHY IT MATTERS: Investors read the salvo as negotiable, not a new trade war — for now.",
        "stat": "14 PARTNERS  ·  CHINA 20%  ·  STOXX +1.6%",
        "tag": "[C]", "tag_note": "",
        "label": "+1.6%", "art": "chart",
    },
]

CARDS = [
    ("GAZA", "[C]", "", "ISRAEL KILLS HAMAS EDUCATION DEPUTY",
     "Khaled Abu Nada and wife killed in Deir al-Balah; 9 dead overnight."),
    ("KYIV", "[C]", "", "MISSILES HIT KYIV MALL; 7 WOUNDED",
     "Ballistic missiles hit a mall; 2 seriously hurt, 113 drones launched."),
    ("BOGOR", "[C]", "", "BOGOR MINE FLOOD: 13 DEAD, 13 MISSING",
     "Illegal gold mine floods 100m underground after heavy rain in Bogor."),
    ("NETANYAHU", "[C]", "", "JUDGE: DROP NETANYAHU BRIBERY CHARGE",
     "Judge urges prosecutors to drop Case 4000, the only bribery charge."),
    ("KIM", "[C]", "", "KIM TOURS NUCLEAR PLANT, PUSHES TACTICAL NUKES",
     "Kim visits nuclear-material plant, urges wider tactical nuclear use."),
    ("BANGKOK", "[C]", "", "BANGKOK OIL DEPOT BLAST INJURES 7",
     "Blast injures 7 at Bangkok depot; evacuation alert, fire out in 30 min."),
    ("SYNAGOGUE PLOT", "[C]", "", "2 HELD OVER GERMAN SYNAGOGUE PLOT",
     "Two Iraqi suspects held in Cologne and Heidelberg over March plot."),
    ("MOSCOW BUDGET", "[C]", "", "RUSSIA PASSES RECORD MILITARY BUDGET",
     "Moscow approves its biggest post-Soviet military budget."),
    ("UK MIGRATION", "[C]", "", "UK NET MIGRATION FALLS TO 77,000",
     "Net migration falls to 77,000, lowest since 1997 outside Covid."),
    ("STARMIND", "[CL]", "25 NOV", "FCC CLEARS SPACEX 1M SATELLITES",
     "SpaceX cleared to launch 1M orbital data-centre satellites."),
]

# 37 ALSO items: columns of 13 / 12 / 12. Tag per fact status, never defaulted.
ALSO_A = [
    ("[R]", "UK puts air bases on drone alert after incursions"),
    ("[R]", "Nvidia halts AI server shipments to four countries"),
    ("[R]", 'Kushner calls Putin a "grandmaster of politics"'),
    ("[R]", "Merz warns Russian ambitions reach beyond Ukraine"),
    ("[R]", "Eisenkot seals first coalition deal in Israel"),
    ("[R]", "OPEC+ to meet 29 Nov to set 2027 output"),
    ("[R]", "Cargo vessel off Odesa claimed hit in strike"),
    ("[CL]", "S&P 500 -0.25%, Nasdaq -0.62% on Wednesday - 25 NOV"),
    ("[CL]", "Brent crude settled Wed at $94.61 a barrel - 25 NOV"),
    ("[CL]", "Dow gained 0.33% in Wednesday trade - 25 NOV"),
    ("[CL]", "Nvidia fell 3.91% to $149.30 at Wed close - 25 NOV"),
    ("[CL]", "Saudi downs 2 ballistic missiles headed for Riyadh - 25 NOV"),
    ("[CL]", "Houthi strike causes minor damage at Jazan Port - 25 NOV"),
]
ALSO_B = [
    ("[CL]", "Myanmar rejects ICJ ruling in Rohingya case - 25 NOV"),
    ("[CL]", "UKMTO 223-26: tanker hit 18 nm east of Khasab - 25 NOV"),
    ("[CL]", "UN rights chief Turk warns of atrocity crimes risk - 25 NOV"),
    ("[CL]", "Eurostar services disrupted across the network - 25 NOV"),
    ("[CL]", "Syria seizes record Captagon haul at border - 25 NOV"),
    ("[CL]", "Hamas security chief Abuelouf killed in Gaza - 25 NOV"),
    ("[CL]", "Macy's balloons deflated after wind warning - 25 NOV"),
    ("[CL]", "Saudi downs 4 drones over Ras Tanura refinery - 25 NOV"),
    ("[C]", "UKMTO 222-26: blast near tanker 50 nm west of Dubai"),
    ("[C]", "Russia says Kyiv strike hit drone sites"),
    ("[C]", "Ukraine drones damage 5 jets at Savasleyka base"),
    ("[C]", "Couple aged 37 and 38 killed in Kharkiv flat strike"),
]
ALSO_C = [
    ("[C]", "18 wounded in Kryvyi Rih strike, officials say"),
    ("[C]", "Subkhankulovo pump station burns 1,300 km from border"),
    ("[C]", "Philadelphia Thanksgiving parade cancelled in storm"),
    ("[C]", "Gold holds at $3,572 an ounce, down 0.2% on day"),
    ("[C]", "Norse Atlantic halts all flights, warns of bankruptcy"),
    ("[C]", "Poundland enters administration; 11,000 jobs at risk"),
    ("[C]", "Malaysia sues Google for $146M over harmful content"),
    ("[C]", "Kenya court halts US-backed Ebola facility"),
    ("[C]", "Belarus offers to fly Zelensky to Moscow; he refuses"),
    ("[C]", "Estonia decides to close its border"),
    ("[C]", "Copernicus confirms longest stretch above 2°C warming"),
    ("[C]", "US Bitcoin funds hit record $4.94 billion"),
]
ALSO_COLS = [ALSO_A, ALSO_B, ALSO_C]

# 12 map pins: (number, lon, lat, index label). Nudges noted in code comments.
PINS = [
    (1, -74.00, 40.71, "NYC — Macy's parade"),
    (2, -121.95, 37.35, "SANTA CLARA — Nvidia HQ"),
    (3, 6.96, 50.94, "COLOGNE — synagogue plot"),
    (4, 10.75, 59.90, "OSLO — Norse Atlantic"),
    (5, 29.80, 49.90, "KYIV — mall strike"),
    (6, 37.60, 56.50, "MOSCOW — budget vote"),
    (7, 34.45, 31.42, "GAZA — Abu Nada killed"),
    (8, 46.70, 24.70, "RIYADH — missiles downed"),
    (9, 57.50, 27.00, "HORMUZ — mine claim"),
    (10, 100.50, 13.75, "BANGKOK — depot blast"),
    (11, 106.80, -6.60, "BOGOR — mine flood"),
    (12, 125.75, 39.03, "PYONGYANG — Kim tour"),
]

# ---------------------------------------------------------------- map land
LAND_POLYS = [
    [(-168, 66), (-140, 70), (-125, 71), (-120, 60), (-110, 58), (-95, 69),
     (-85, 66), (-80, 73), (-65, 60), (-55, 52), (-60, 47), (-70, 42),
     (-75, 35), (-80, 32), (-85, 30), (-90, 29), (-97, 26), (-105, 22),
     (-110, 23), (-115, 30), (-125, 40), (-124, 48), (-130, 55), (-145, 60),
     (-160, 58)],
    [(-58, 64), (-45, 60), (-40, 64), (-30, 68), (-25, 70), (-35, 74),
     (-55, 76), (-60, 74)],
    [(-80, 10), (-75, 10), (-62, 10), (-55, 5), (-50, 0), (-44, -3),
     (-35, -8), (-38, -15), (-40, -22), (-48, -28), (-55, -35), (-65, -40),
     (-70, -50), (-73, -53), (-70, -45), (-73, -35), (-72, -20), (-78, -10)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (25, 65), (20, 70),
     (15, 70), (10, 68), (5, 62), (5, 58), (0, 52), (-5, 50), (-10, 48)],
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (35, -18), (32, -26),
     (28, -33), (20, -35), (15, -30), (12, -18), (9, -1), (9, 4), (-8, 5)],
    [(30, 62), (40, 68), (55, 70), (70, 72), (90, 75), (110, 74), (130, 72),
     (150, 70), (170, 66), (178, 65), (170, 60), (160, 55), (155, 50),
     (145, 45), (140, 40), (135, 35), (127, 35), (122, 30), (115, 23),
     (108, 18), (105, 10), (100, 8), (95, 15), (92, 21), (88, 22), (80, 15),
     (77, 8), (75, 12), (70, 20), (66, 25), (60, 25), (55, 26), (50, 29),
     (48, 30), (43, 35), (38, 36), (35, 36), (30, 36), (30, 42)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (135, -35),
     (140, -38), (145, -38), (150, -37), (153, -32), (153, -27), (150, -22),
     (146, -19), (142, -15), (142, -11), (136, -12), (132, -11), (126, -14),
     (122, -17), (118, -20)],
    [(109, 1), (113, 4), (117, 6), (119, 2), (117, -2), (113, -3), (110, -1)],
    [(95, 5), (98, 3), (101, 0), (104, -3), (106, -6), (104, -5), (100, 0)],
    [(105, -6), (110, -7), (114, -8), (114, -7), (108, -6)],
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -9), (146, -8),
     (141, -8), (136, -7), (131, -4)],
]


def project(lon, lat, mx0, my0, mw, mh):
    """Equirectangular: lon -130..140, lat -25..65 over the map box."""
    x = mx0 + (lon + 130.0) / 270.0 * mw
    y = my0 + (65.0 - lat) / 90.0 * mh
    return x, y


# ---------------------------------------------------------------- hero art
# Each art is drawn on its own layer sized exactly to its box, then pasted.
# The number label sits on a solid chip at the bottom of the box; every other
# art element is asserted to stay >=8px clear of the chip rect and inside
# the box. Chip text is asserted fully inside the chip.
def draw_art(kind, bw, bh):
    layer = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    elems = []          # element bboxes in layer coords (must avoid chip)
    chip_h = 30
    chip = (6, bh - chip_h - 6, bw - 6, bh - 6)
    d.rectangle([0, 0, bw - 1, bh - 1], fill=SKY + (255,))
    if kind == "macys":
        # skyline bars, lower half
        for i, (bx, bw2, bh2) in enumerate([(8, 16, 26), (30, 12, 36),
                                            (48, 18, 22), (72, 12, 32),
                                            (90, 16, 26), (112, 14, 38),
                                            (132, 16, 24)]):
            d.rectangle([bx, bh - chip_h - 16 - bh2, bx + bw2,
                         bh - chip_h - 16], fill=NAVY + (255,))
            elems.append((bx, bh - chip_h - 16 - bh2, bx + bw2,
                          bh - chip_h - 16))
        # three balloons, top zone only
        for cx, cy, rx, ry, col in [(38, 22, 15, 12, RED),
                                    (82, 16, 13, 11, GOLD),
                                    (122, 24, 14, 11, BLUE)]:
            d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col + (255,))
            d.line([(cx, cy + ry), (cx, cy + ry + 12)], fill=INK + (255,),
                   width=1)
            elems.append((cx - rx, cy - ry, cx + rx, cy + ry + 12))
    elif kind == "tanker":
        # sea
        d.rectangle([0, bh - chip_h - 36, bw - 1, bh - chip_h - 16],
                    fill=(46, 110, 160, 255))
        elems.append((0, bh - chip_h - 36, bw - 1, bh - chip_h - 16))
        # tanker hull + deck
        d.rectangle([18, bh - chip_h - 54, bw - 18, bh - chip_h - 28],
                    fill=(40, 40, 40, 255))
        d.rectangle([bw - 52, bh - chip_h - 68, bw - 30, bh - chip_h - 54],
                    fill=(40, 40, 40, 255))
        elems.append((18, bh - chip_h - 68, bw - 18, bh - chip_h - 28))
        # flame above deck
        fx, fy = 44, bh - chip_h - 52
        d.polygon([(fx, fy), (fx + 8, fy - 14), (fx + 16, fy),
                   (fx + 11, fy - 6), (fx + 5, fy - 6)], fill=(230, 120, 20, 255))
        elems.append((fx, fy - 14, fx + 16, fy))
        # mine: spiked circle, upper right
        mx, my, mr = bw - 34, 22, 10
        d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=INK + (255,))
        for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0),
                       (-0.7, -0.7), (0.7, -0.7), (-0.7, 0.7), (0.7, 0.7)]:
            d.line([(mx, my), (mx + dx * (mr + 6), my + dy * (mr + 6))],
                   fill=INK + (255,), width=2)
        elems.append((mx - mr - 6, my - mr - 6, mx + mr + 6, my + mr + 6))
    else:  # chart
        base = bh - chip_h - 18
        bars = [(14, 14, BLUE), (38, 20, BLUE), (62, 18, BLUE),
                (86, 26, (16, 110, 40)), (110, 34, (16, 110, 40)),
                (134, 44, (16, 110, 40))]
        for bx, bh2, col in bars:
            d.rectangle([bx, base - bh2, bx + 16, base], fill=col + (255,))
            elems.append((bx, base - bh2, bx + 16, base))
        d.line([(8, base - 46), (bw - 8, base - 46)], fill=RED + (255,),
               width=2)
        elems.append((8, base - 46, bw - 8, base - 46))
    # chip + label clearance: no element may come within 8px of the chip.
    for (ex0, ey0, ex1, ey1) in elems:
        assert not (ex0 < chip[2] + 8 and ex1 > chip[0] - 8
                    and ey0 < chip[3] + 8 and ey1 > chip[1] - 8), \
            "art element too close to label chip: %s" % (elems,)
        assert 0 <= ex0 and 0 <= ey0 and ex1 < bw and ey1 < bh, \
            "art element outside art box: %s" % ((ex0, ey0, ex1, ey1),)
    d.rectangle(chip, fill=NAVY + (255,))
    return layer, chip

# ---------------------------------------------------------------- render
def dup_check():
    """No story may share a 3-word sequence with another story."""
    import re
    stories = []
    for h in HEROES:
        why = h["why"].replace("WHY IT MATTERS:", "")
        stories.append(("hero " + h["title"], " ".join(
            [h["title"], h["deck"], why, h["stat"]])))
    for (kick, tag, note, title, deck) in CARDS:
        stories.append(("card " + title, title + " " + deck))
    for col in ALSO_COLS:
        for (tag, txt) in col:
            stories.append(("also " + txt[:30], txt))
    assert len(stories) == 50, "story count %d != 50" % len(stories)
    seen = {}
    for name, txt in stories:
        toks = re.findall(r"[a-z0-9]+", txt.lower())
        for i in range(len(toks) - 2):
            gram = " ".join(toks[i:i + 3])
            if gram in seen and seen[gram] != name:
                raise AssertionError(
                    "DUPLICATE 3-gram %r in %r and %r" % (gram, seen[gram], name))
            seen[gram] = name


def render():
    dup_check()
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead
    draw_text(d, (X0, 10), "THE WORLD IN ONE IMAGE", F(30, True), INK)
    draw_text(d, (X1, 14), "THURSDAY 26 NOVEMBER 2026", F(14, True), NAVY,
              anchor="ra")
    draw_text(d, (X1, 36), "$100  ·  TOP 50", F(10, True), RED, anchor="ra")
    hline(d, X0, X1, 56, RED, 2)

    # ---- DATE CHECK band (2 lines)
    d.rectangle([X0, 60, X1, 94], fill=DATE_BG)
    l1 = "DATE CHECK — THURSDAY 26 NOV 2026  |  [CL] ITEMS HAPPENED 25 NOV — ALL OTHERS 26 NOV"
    l2 = "LEFT OUT ON PURPOSE: COP31 FAILURE (22 NOV) · SHENZHOU-24 LAUNCH (25 NOV) · CAIRO TANKER BLAST (25 NOV) · CARTAGENA HOSTAGES FREED (25 NOV)"
    assert tw(l1, F(11, True)) <= CW - 12, "date line 1 too wide"
    assert tw(l2, F(11)) <= CW - 12, "date line 2 too wide"
    draw_text(d, (X0 + 6, 63), l1, F(11, True), (255, 255, 255))
    draw_text(d, (X0 + 6, 78), l2, F(11), (200, 220, 240))

    # ---- ALSO section (37 items, 3 columns)
    draw_text(d, (X0, 98), "ALSO TODAY — 37 MORE STORIES", F(13, True), NAVY)
    draw_text(d, (X1, 100), "TAGS: [C] CONFIRMED · [R] REPORTED · [CL] CLAIM / 25 NOV",
              F(9, True), GREY, anchor="ra")
    col_w = (CW - 24) // 3
    col_x = [X0, X0 + col_w + 12, X0 + 2 * (col_w + 12)]
    f_tag, f_also = F(10, True), F(10)
    for ci, col in enumerate(ALSO_COLS):
        x = col_x[ci]
        for ri, (tag, txt) in enumerate(col):
            y = 118 + ri * 24
            draw_text(d, (x, y), tag, f_tag, tag_fill(tag))
            tx = x + tw(tag, f_tag) + 5
            lines = fit_lines(txt, f_also, x + col_w - tx, 2)
            draw_wrapped(d, tx, y, lines, f_also, INK, 12)

    # ---- MIDDLE: heroes left (55%), map right (45%)
    left_w = 544
    band_h, gap = 100, 4
    for bi, h in enumerate(HEROES):
        y = 434 + bi * (band_h + gap)
        d.rectangle([X0, y, X0 + left_w - 1, y + band_h - 1], fill=CARD_BG,
                    outline=LGREY)
        art_w = int(left_w * 0.30)
        layer, chip = draw_art(h["art"], art_w, band_h)
        img.paste(layer, (X0, y), layer)
        # label fully inside chip, >=8px from chip edges is built into chip
        lf = F(16, True)
        lw = tw(h["label"], lf)
        assert lw <= chip[2] - chip[0] - 16, "hero label too wide"
        lx = X0 + chip[0] + (chip[2] - chip[0] - lw) / 2
        ly = y + chip[1] + (chip[3] - chip[1] - 16) / 2 - 2
        draw_text(d, (lx, ly), h["label"], lf, (255, 255, 255))
        tx = X0 + art_w + 10
        twd = X0 + left_w - 6 - tx
        draw_text(d, (tx, y + 4), h["kicker"], F(9, True), GREY)
        ttag = h["tag"] + (" " + h["tag_note"] if h["tag_note"] else "")
        draw_text(d, (X0 + left_w - 6, y + 4), ttag, F(9, True),
                  tag_fill(h["tag"]), anchor="ra")
        assert tw(h["title"], F(15, True)) <= twd, "hero title too wide"
        draw_text(d, (tx, y + 16), h["title"], F(15, True), INK)
        deck_lines = fit_lines(h["deck"], F(11), twd, 2)
        draw_wrapped(d, tx, y + 34, deck_lines, F(11), INK, 12)
        why_lines = fit_lines(h["why"], F(10, False, True), twd, 2)
        draw_wrapped(d, tx, y + 60, why_lines, F(10, False, True), (60, 60, 60), 11)
        assert tw(h["stat"], F(11, True)) <= twd, "hero stat too wide"
        draw_text(d, (tx, y + 85), h["stat"], F(11, True), NAVY)

    # ---- map right column
    mx0, mx1 = X0 + left_w + 8, X1
    my0, my1 = 452, 634
    # NOTE (b90 rev): the map header is drawn AFTER the land polygons, not
    # before. Land with lat > 65 projects above my0 (up to y~430) and used
    # to spill over the header text at y 434-447, hiding its middle.
    # Drawing the header last keeps it fully on top and readable.
    d.rectangle([mx0, my0, mx1, my1], fill=SEA, outline=LGREY)
    mw, mh = mx1 - mx0, my1 - my0
    for lon in range(-120, 141, 30):
        gx, _ = project(lon, 65, mx0, my0, mw, mh)
        d.line([(gx, my0), (gx, my1)], fill=(255, 255, 255), width=1)
    for lat in (-20, 0, 20, 40, 60):
        _, gy = project(0, lat, mx0, my0, mw, mh)
        d.line([(mx0, gy), (mx1, gy)], fill=(255, 255, 255), width=1)
    for poly in LAND_POLYS:
        pts = [project(lon, lat, mx0, my0, mw, mh) for (lon, lat) in poly]
        d.polygon(pts, fill=LAND, outline=(160, 155, 135))
    # Map header AFTER all land polygons (see NOTE above): land spills
    # above the box top, so the header must be painted last to stay legible.
    draw_text(d, (mx0, 434), "WORLD MAP — EVERY PIN IS A STORY IN THIS IMAGE",
              F(11, True), NAVY)
    dots = []
    for (num, lon, lat, label) in PINS:
        px, py = project(lon, lat, mx0, my0, mw, mh)
        assert mx0 + 9 <= px <= mx1 - 9 and my0 + 9 <= py <= my1 - 9, \
            "pin %d outside map box" % num
        dots.append((num, px, py))
    for i in range(len(dots)):
        for j in range(i + 1, len(dots)):
            dx = dots[i][1] - dots[j][1]
            dy = dots[i][2] - dots[j][2]
            dist = (dx * dx + dy * dy) ** 0.5
            assert dist >= 18, "pins %d and %d only %.1f px apart" % (
                dots[i][0], dots[j][0], dist)
    for (num, px, py) in dots:
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                  outline=(255, 255, 255), width=1)
        nf = F(8, True)
        ntxt = str(num)
        draw_text(d, (px - tw(ntxt, nf) / 2, py - 6), ntxt, nf,
                  (255, 255, 255))
    # pin index below map: dots must sit >=9px above the index text
    idx_top = 638
    assert max(py for (_, _, py) in dots) + 7 + 9 <= idx_top, \
        "dot too close to pin index"
    draw_text(d, (mx0, idx_top), "PIN INDEX", F(9, True), NAVY)
    f_idx = F(9)
    for i, (num, lon, lat, label) in enumerate(PINS):
        ix = mx0 + (i % 2) * 220
        iy = idx_top + 13 + (i // 2) * 13
        entry = "%d  %s" % (num, label)
        assert tw(entry, f_idx) <= 218, "pin index entry too wide: %r" % entry
        draw_text(d, (ix, iy), entry, f_idx, INK)
    hline(d, X0, X1, 746 - 2, LGREY, 1)

    # ---- cards 2x5
    draw_text(d, (X0, 748), "10 STORIES IN DEPTH", F(13, True), NAVY)
    card_w = (CW - 4 * 8) // 5
    for ci, (kick, tag, note, title, deck) in enumerate(CARDS):
        cx = X0 + (ci % 5) * (card_w + 8)
        cy = 766 + (ci // 5) * 84
        d.rectangle([cx, cy, cx + card_w - 1, cy + 82 - 1], fill=CARD_BG,
                    outline=LGREY)
        kx = cx + 6
        draw_text(d, (kx, cy + 4), kick, F(9, True), GREY)
        ttag = tag + (" " + note if note else "")
        draw_text(d, (cx + card_w - 6, cy + 4), ttag, F(9, True),
                  tag_fill(tag), anchor="ra")
        tlines = fit_lines(title, F(11, True), card_w - 12, 2)
        draw_wrapped(d, kx, cy + 17, tlines, F(11, True), INK, 13)
        dlines = fit_lines(deck, F(9), card_w - 12, 2)
        draw_wrapped(d, kx, cy + 17 + len(tlines) * 13 + 2, dlines, F(9),
                     (50, 50, 50), 11)

    # ---- timeline strip (times only, not stories)
    draw_text(d, (X0, 936), "TIMELINE — THURSDAY", F(10, True), NAVY)
    tl = ("MIDNIGHT  Saudi downs 2 missiles for Riyadh   ·   MORNING  UK migration 77,000"
          "   ·   10:00  NYC wind warning begins   ·   MIDDAY  STOXX +1.6% rebound")
    tl2 = "EVENING  IRGC mine claim spreads   ·   NIGHT  Macy's balloons deflated   ·   SAT 08:30  Parade rescheduled"
    assert tw(tl, F(10)) <= CW, "timeline line 1 too wide"
    assert tw(tl2, F(10)) <= CW, "timeline line 2 too wide"
    draw_text(d, (X0, 950), tl, F(10), INK)
    draw_text(d, (X0, 962), tl2, F(10), INK)
    hline(d, X0, X1, 980, LGREY, 1)

    # ---- footer: legend + sources + id
    fl1 = "[C] CONFIRMED  ·  [R] REPORTED  ·  [CL] CLAIM / 25 NOV EVENT — 50 STORIES: 3 HEROES + 10 IN DEPTH + 37 ALSO"
    fl2 = "SOURCES: REUTERS · AP · BBC · CNN · KCNA · ONS · UKMTO · FCC — ALL TIMES LOCAL UNLESS NOTED"
    fl3 = "NEWS-IMAGE-20261126 · THURSDAY 26 NOVEMBER 2026 · ENTRY B90"
    assert tw(fl1, F(9, True)) <= CW, "footer line 1 too wide"
    assert tw(fl2, F(9)) <= CW, "footer line 2 too wide"
    assert tw(fl3, F(9)) <= CW, "footer line 3 too wide"
    draw_text(d, (X0, 986), fl1, F(9, True), INK)
    draw_text(d, (X0, 999), fl2, F(9), GREY)
    draw_text(d, (X0, 1011), fl3, F(9), GREY)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, optimize=True)
    data = open(out, "rb").read()
    print("entry.png %dx%d %d bytes sha256=%s" % (
        W, H, len(data), hashlib.sha256(data).hexdigest()))
    assert len(data) <= 1024 * 1024, "entry.png over 1 MiB"
    return out


if __name__ == "__main__":
    render()
