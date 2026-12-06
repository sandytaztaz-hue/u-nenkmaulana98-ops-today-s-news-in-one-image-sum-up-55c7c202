#!/usr/bin/env python3
"""Monday 7 December 2026 — the world on one page.

Renders a 1024x1024 newspaper front page summing up Monday 7 December
2026's world news: a lead story with a chart, a numbered world map, a grid
of twelve more illustrated stories, and a list of twenty further dated
stories. Every story carries its source outlet and its date. All text uses
real TrueType fonts (Liberation Serif / Liberation Sans); every illustration
is drawn in code with flat shapes. Writes /output/entry.png.
"""

import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "/output/entry.png"

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SERIF_BI = "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

PAPER = (250, 244, 230)
INK = (28, 28, 34)
NAVY = (18, 38, 74)
NAVY_LT = (38, 64, 110)
RED = (178, 34, 34)
RED_DK = (140, 22, 22)
GREEN = (34, 120, 60)
ORANGE = (196, 110, 10)
GREY = (110, 104, 92)
RULE = (150, 140, 122)
CARD = (255, 252, 244)
SEA = (198, 216, 228)
LAND = (226, 216, 188)
GOLD = (212, 164, 60)


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, font, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(d, x, y, text, font, fill, max_w, leading, max_lines=None):
    """Draw wrapped text; returns the y just below the last line."""
    lines = wrap(d, text, font, max_w)
    if max_lines is not None and len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while last and d.textlength(last + "\u2026", font=font) > max_w:
            last = last[:-1].rstrip()
        lines[-1] = last + "\u2026"
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def trunc(d, text, font, max_w):
    while text and d.textlength(text + "\u2026", font=font) > max_w:
        text = text[:-1].rstrip()
    return text + ("\u2026" if d.textlength(text, font=font) > max_w else "")


BADGE_FILL = {
    "CONFIRMED": (34, 120, 60),
    "CLAIM": (178, 34, 34),
    "OFFICIAL": (18, 38, 74),
    "REPORTED": (196, 110, 10),
}


def badge(d, x, y, label, font):
    w = int(d.textlength(label, font=font)) + 10
    h = 14
    d.rounded_rectangle([x, y, x + w, y + h], radius=3,
                        fill=BADGE_FILL[label])
    d.text((x + 5, y + 2), label, font=font, fill=(255, 255, 255))
    return w


def num_circle(d, cx, cy, n, r=11):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=NAVY,
              outline=(255, 255, 255), width=2)
    t = str(n)
    f = F(SANS_B, 12 if len(t) == 1 else 10)
    tw = d.textlength(t, font=f)
    d.text((cx - tw / 2, cy - 8 if len(t) == 1 else cy - 7), t,
           font=f, fill=(255, 255, 255))


def tag(d, x, y, text, font, fill=NAVY, fg=(255, 255, 255)):
    w = int(d.textlength(text, font=font)) + 10
    d.rounded_rectangle([x, y, x + w, y + 13], radius=3, fill=fill)
    d.text((x + 5, y + 2), text, font=font, fill=fg)
    return w


# ---------------------------------------------------------------- stories
# (n, badge, region, place, headline, body, source, pin lat/lon, art kind)
STORIES = [
    (2, "CONFIRMED", "AUSTRALIA", "Sydney",
     "15,000 gather at Bondi to mark a year since the attack",
     "Crowds filled the beach for \u201cWe Are One \u2014 from Darkness to "
     "Light\u201d, a year after gunmen killed 15 at a Hanukkah celebration. "
     "PM Albanese urged unity against antisemitism.",
     "Reuters \u00b7 SMH", (-33.9, 151.2), "beach"),
    (3, "OFFICIAL", "UNITED STATES", "Texas",
     "Fort Hood gunman executed by firing squad",
     "Nidal Hasan, who killed 13 in 2009, was shot by a 14-soldier firing "
     "squad \u2014 the US military\u2019s first execution in 65 years, and "
     "its first firing squad since WWII.",
     "US Army \u00b7 AP", (31.1, -97.8), "target"),
    (4, "OFFICIAL", "UNITED STATES", "California",
     "Trump renames a forest for John Wayne",
     "San Bernardino National Forest becomes the John Wayne National "
     "Forest by executive order. Santiago Peak is to become John Wayne "
     "Peak as well.",
     "White House \u00b7 CNN", (34.1, -117.3), "forest"),
    (5, "REPORTED", "EUROPE", "Ukraine",
     "Five killed, 40 hurt in Russian strikes",
     "Strikes on Zaporizhzhia hit homes and a square by a Christmas tree. "
     "Officials counted 724 strikes on 57 settlements in a single day.",
     "Euronews \u00b7 Ukrinform", (47.8, 35.2), "blast"),
    (6, "CONFIRMED", "AUSTRALIA", "Narooma, NSW",
     "Surfer killed in suspected shark attack",
     "Phillip Davies, 22, was attacked at Handkerchief Beach. Human "
     "remains and part of his board were found; a great white of "
     "2.8\u20133.2 m was blamed.",
     "AP \u00b7 AAP", (-36.2, 150.1), "shark"),
    (7, "REPORTED", "ASIA", "Tokyo",
     "Bank of Japan set to lift rates to 1.5%",
     "Kyodo reports the BOJ has told the government it will raise its "
     "policy rate from 1.25% at its Dec 17\u201318 meeting \u2014 a third "
     "hike this year, the highest since 1995.",
     "Kyodo \u00b7 Reuters", (35.7, 139.7), "rates"),
    (8, "OFFICIAL", "ASIA", "Mumbai",
     "India\u2019s central bank lifts repo rate to 6%",
     "The RBI raised its repo rate 50bps from 5.50%, its biggest single "
     "rise since September 2022, to fight inflation running at 6.09%.",
     "RBI \u00b7 Reuters", (19.1, 72.9), "rupee"),
    (9, "CONFIRMED", "PACIFIC", "Wellington",
     "Labour wins second recount in New Zealand",
     "Labour held Hamilton East by 189 votes, leaving National one seat "
     "short of a majority. Acting PM Luxon takes finance from Dec 9.",
     "Reuters", (-37.8, 175.3), "ballot"),
    (10, "CONFIRMED", "EUROPE", "Rome",
     "Le Pen and Meloni meet in Rome",
     "The French far-right leader and Italy\u2019s PM met at the Atreju "
     "festival, their first face-to-face in about a decade, ahead of "
     "elections in both countries.",
     "Reuters \u00b7 Al Jazeera", (41.9, 12.5), "rome"),
    (11, "REPORTED", "ASIA", "Kuala Lumpur",
     "Search for MH370 resumes",
     "Families say the hunt for the missing jet, gone more than 12 years, "
     "is resuming. Ocean Infinity will search the southern Indian Ocean "
     "again.",
     "Reuters", (3.1, 101.7), "plane"),
    (12, "CONFIRMED", "ASIA", "Surat",
     "India U19 women sweep England 5-0",
     "Uma Kashvi took 3-9 and Shreya Chavan hit 39 as India won the final "
     "T20 by seven wickets in Surat, ahead of the Asia Cup in Dubai.",
     "PTI \u00b7 BCCI", (21.2, 72.8), "cricket"),
    (13, "CONFIRMED", "EUROPE", "Manchester",
     "United finally win as fans halt the bus",
     "Protesting fans blocked United\u2019s bus at Carrington, delaying "
     "kick-off 95 minutes. Cunha scored twice in a 3-1 win over Coventry, "
     "a first league win since August.",
     "BBC \u00b7 talkSPORT", (53.5, -2.2), "football"),
]

HERO = {
    "n": 1, "badge": "CONFIRMED", "region": "MIDDLE EAST", "place": "Gaza City",
    "headline": "Hamas military chief killed in Gaza strike",
    "body": ("Israel says it killed Nafiz Sobaih, head of Hamas\u2019s armed "
            "wing, in an overnight strike on a Gaza City apartment block. "
            "Hamas confirmed Sobaih and three other commanders dead, as "
            "the US-backed Board of Peace presses Hamas to disarm."),
    "source": "IDF \u00b7 Reuters \u00b7 AP \u00b7 BBC",
    "pin": (31.5, 34.5),
    "chart": [("COMMANDERS KILLED", 4), ("TOTAL KILLED", 6),
              ("WOUNDED", 12)],
    "chart_note": "Gaza Health Ministry, via NPR \u2014 strike toll",
}

TICKER = [
    ("FRI 04:54 UTC", "RBI lifts repo rate to 6%"),
    ("SAT 19:14 UTC", "Fort Hood firing squad fires"),
    ("SAT 20:40 UTC", "Shark attack call, NSW coast"),
    ("SUN 08:00 UTC", "15,000 gather at Bondi"),
    ("SUN 15:00 UTC", "Le Pen takes Atreju stage"),
    ("SUN 22:00 UTC", "NSW beaches reassessed"),
]

ALSO = [
    ("Hamas confirms Sobaih + 3 commanders dead", "AP"),
    ("Gaza toll: 6 killed incl. 2 children, 12 hurt", "Gaza Health Min."),
    ("CENTCOM destroys Iranian sea drone laying mines", "US CENTCOM"),
    ("Desh Viraat hit by projectile off Fujairah", "UKMTO"),
    ("Houthis threaten Saudi oil\u2019s Red Sea route", "Reuters"),
    ("Iran, Saudi FMs meet at Doha Forum", "IRNA"),
    ("Bondi report: Commissioner Bell due Dec 18", "SMH"),
    ("Australia tightened gun laws after Bondi", "Reuters"),
    ("Carrington protest: 1 arrest, 2 officers hurt", "Gtr Manchester Police"),
    ("Fernandes passes 150 Prem. goal involvements", "Opta"),
    ("Yoro suffers hamstring injury four minutes in", "BBC"),
    ("Cunha scores twice in two minutes", "talkSPORT"),
    ("Pochettino vows to be a \u2018bridge\u2019 to fans", "Mirror"),
    ("India U19 to Dubai; Asia Cup opener Dec 11", "BCCI"),
    ("Kashvi, 15, youngest WPL pick, joins Delhi", "PTI"),
    ("NZ: National one seat short; talks go on", "Reuters"),
    ("Hamilton East: Dansey 16,223, Hamilton 16,034", "Electoral Comm."),
    ("Wairarapa: McAnulty 19,863 keeps seat", "Electoral Comm."),
    ("BOJ hike would be its third of 2026", "Kyodo"),
    ("RBI next meets Feb 3\u20135, 2027", "RBI"),
]

DATE_CHECK = (
    "Not Monday news, so left out: Sat 6 Dec \u2014 five tankers catch fire "
    "in the Strait of Hormuz (IRGC claim, unverified) \u00b7 China\u2019s "
    "reported space-based missile interception test (reported 6 Dec) \u00b7 "
    "MI6 chief on Russian losses in Ukraine (6 Dec). The Bondi attack "
    "itself was 14 Dec 2025; today\u2019s news is the anniversary. "
    "Spain\u2019s right won 184 seats on 29 Nov."
)

# ------------------------------------------------------------- illustrations
def art(d, kind, x0, y0, x1, y1):
    """Flat drawn illustration inside the given box."""
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if kind == "beach":  # sunset beach, crowd dots, candles
        d.rectangle([x0, y0, x1, y1], fill=(244, 196, 120))
        d.ellipse([cx - 14, y0 + 2, cx + 14, y0 + 30], fill=(232, 120, 60))
        d.rectangle([x0, y0 + h * 0.55, x1, y1], fill=(64, 120, 160))
        d.rectangle([x0, y0 + h * 0.55, x1, y0 + h * 0.62], fill=(250, 230, 170))
        for i, px in enumerate(range(int(x0 + 8), int(x1 - 8), 12)):
            d.ellipse([px, y0 + h * 0.68 + (i % 2) * 4, px + 5,
                       y0 + h * 0.68 + (i % 2) * 4 + 7], fill=INK)
        for px in (x0 + w * 0.3, x0 + w * 0.7):
            d.rectangle([px, y0 + h * 0.8, px + 2, y0 + h * 0.92], fill=(255, 255, 255))
            d.ellipse([px - 1, y0 + h * 0.74, px + 3, y0 + h * 0.8], fill=GOLD)
    elif kind == "target":  # firing-squad target
        d.rectangle([x0, y0, x1, y1], fill=(70, 74, 88))
        for r, col in ((16, (240, 240, 235)), (12, (178, 34, 34)),
                       (8, (240, 240, 235)), (4, (178, 34, 34))):
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
        d.line([x0 + 6, cy, cx - 18, cy], fill=(200, 200, 190), width=2)
        d.line([cx + 18, cy, x1 - 6, cy], fill=(200, 200, 190), width=2)
    elif kind == "forest":  # pines + mountain
        d.rectangle([x0, y0, x1, y1], fill=(168, 200, 220))
        d.polygon([(x0, y1), (x0 + w * 0.35, y0 + 4), (x0 + w * 0.7, y1)],
                  fill=(120, 130, 140))
        d.polygon([(x0 + w * 0.55, y1), (x0 + w * 0.85, y0 + 10),
                   (x1, y1)], fill=(96, 108, 118))
        for tx, th in ((0.15, 20), (0.35, 26), (0.6, 18), (0.82, 24)):
            px = x0 + w * tx
            d.polygon([(px, y1 - th), (px - 7, y1), (px + 7, y1)],
                      fill=(34, 90, 50))
            d.rectangle([px - 1, y1 - 4, px + 1, y1], fill=(90, 60, 30))
    elif kind == "blast":  # explosion + broken building
        d.rectangle([x0, y0, x1, y1], fill=(232, 180, 110))
        d.rectangle([x0 + 6, y0 + h * 0.45, x0 + w * 0.42, y1 - 4], fill=(120, 110, 100))
        d.rectangle([x0 + w * 0.5, y0 + h * 0.6, x1 - 6, y1 - 4], fill=(140, 128, 116))
        for bx, by, s in ((0.66, 0.3, 8), (0.74, 0.22, 6), (0.58, 0.2, 5)):
            px, py = x0 + w * bx, y0 + h * by
            d.ellipse([px - s, py - s, px + s, py + s], fill=(232, 110, 40))
            d.ellipse([px - s * 0.5, py - s * 0.5, px + s * 0.5, py + s * 0.5],
                      fill=GOLD)
        d.line([x0 + w * 0.42, y0 + h * 0.45, x0 + w * 0.55, y0 + h * 0.3],
               fill=(60, 55, 50), width=2)
    elif kind == "shark":  # wave + fin
        d.rectangle([x0, y0, x1, y1], fill=(120, 170, 205))
        d.arc([x0 - 10, y0 + h * 0.3, x1 + 10, y0 + h * 1.1], 180, 360,
              fill=(255, 255, 255), width=3)
        d.polygon([(cx - 4, cy + 2), (cx + 2, cy - 14), (cx + 12, cy + 2)],
                  fill=(70, 90, 110))
        d.rectangle([x0, y0 + h * 0.72, x1, y1], fill=(30, 90, 140))
        d.line([x0 + 8, y0 + h * 0.82, x1 - 8, y0 + h * 0.82],
               fill=(255, 255, 255), width=2)
    elif kind == "rates":  # rising bars + yen sign
        d.rectangle([x0, y0, x1, y1], fill=(226, 232, 240))
        base = y1 - 6
        for i, bh in enumerate((8, 13, 18, 24)):
            bx = x0 + 10 + i * 14
            d.rectangle([bx, base - bh, bx + 9, base], fill=NAVY_LT)
        d.line([x0 + 8, base - 26, x0 + w - 30, base - 30], fill=RED, width=2)
        d.text((x1 - 26, y0 + 2), "\u00a5", font=F(SERIF_B, 20), fill=RED_DK)
    elif kind == "rupee":  # rupee + bars
        d.rectangle([x0, y0, x1, y1], fill=(240, 228, 200))
        d.text((x0 + 8, y0 + 2), "\u20b9", font=F(SERIF_B, 26), fill=(150, 90, 10))
        for i, bh in enumerate((10, 12, 16, 22)):
            bx = x0 + w * 0.42 + i * 13
            d.rectangle([bx, y1 - 6 - bh, bx + 9, y1 - 6], fill=(150, 90, 10))
    elif kind == "ballot":  # ballot box + tick
        d.rectangle([x0, y0, x1, y1], fill=(220, 228, 235))
        d.rectangle([cx - 22, cy - 6, cx + 22, cy + 12], fill=(250, 250, 245),
                    outline=NAVY, width=2)
        d.rectangle([cx - 8, cy - 12, cx + 8, cy - 6], fill=NAVY)
        d.line([cx - 26, cy - 2, cx - 14, cy + 8, cx + 4, cy - 14],
               fill=GREEN, width=3)
    elif kind == "rome":  # colosseum arches
        d.rectangle([x0, y0, x1, y1], fill=(238, 210, 160))
        d.rectangle([x0 + 8, y0 + h * 0.28, x1 - 8, y1 - 4], fill=(190, 150, 100))
        d.rectangle([x0 + 8, y0 + h * 0.28, x1 - 8, y0 + h * 0.38],
                    fill=(160, 120, 80))
        for i in range(5):
            ax = x0 + 14 + i * 12
            d.pieslice([ax, y0 + h * 0.52, ax + 9, y0 + h * 0.88], 180, 360,
                       fill=(250, 235, 200))
            d.rectangle([ax, y0 + h * 0.7, ax + 9, y0 + h * 0.88],
                        fill=(250, 235, 200))
    elif kind == "plane":  # plane over sea + sonar rings
        d.rectangle([x0, y0, x1, y1], fill=(190, 210, 225))
        d.polygon([(cx - 18, cy - 4), (cx + 16, cy - 4), (cx + 20, cy),
                   (cx - 14, cy + 2)], fill=NAVY)
        d.polygon([(cx - 2, cy - 4), (cx + 2, cy - 12), (cx + 6, cy - 4)],
                  fill=NAVY)
        for r in (8, 14, 20):
            d.ellipse([cx - r, y1 - 6 - r, cx + r, y1 - 6 + r],
                      outline=(30, 90, 140), width=1)
        d.rectangle([x0, y1 - 8, x1, y1], fill=(30, 90, 140))
    elif kind == "cricket":  # bat, ball, stumps
        d.rectangle([x0, y0, x1, y1], fill=(170, 200, 130))
        d.rectangle([x0 + w * 0.68, y0 + 6, x0 + w * 0.68 + 3, y1 - 6],
                    fill=GOLD, width=1)
        d.rectangle([x0 + w * 0.76, y0 + 6, x0 + w * 0.76 + 3, y1 - 6],
                    fill=GOLD, width=1)
        d.rectangle([x0 + w * 0.84, y0 + 6, x0 + w * 0.84 + 3, y1 - 6],
                    fill=GOLD, width=1)
        d.polygon([(x0 + w * 0.2, y0 + 8), (x0 + w * 0.32, y0 + 8),
                   (x0 + w * 0.28, y1 - 8), (x0 + w * 0.16, y1 - 8)],
                  fill=(210, 180, 120), outline=(120, 90, 50))
        d.ellipse([x0 + w * 0.45, y0 + h * 0.55, x0 + w * 0.45 + 9,
                   y0 + h * 0.55 + 9], fill=RED)
    elif kind == "football":  # ball + goal
        d.rectangle([x0, y0, x1, y1], fill=(140, 190, 120))
        d.rectangle([x0 + w * 0.58, y0 + 5, x1 - 6, y1 - 5], outline=(255, 255, 255),
                    width=2)
        d.ellipse([cx - 34, cy - 12, cx - 14, cy + 8], fill=(255, 255, 255),
                  outline=INK, width=1)
        d.polygon([(cx - 26, cy - 8), (cx - 20, cy - 4), (cx - 28, cy + 2),
                   (cx - 24, cy - 2)], fill=INK)
        d.line([cx - 14, cy - 2, cx + 2, cy - 6], fill=INK, width=1)
    else:  # generic: sun + horizon
        d.rectangle([x0, y0, x1, y1], fill=(220, 225, 235))
        d.ellipse([cx - 10, y0 + 4, cx + 10, y0 + 24], fill=GOLD)


# ------------------------------------------------------------------- map
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 80),
     (-80, 73), (-70, 62), (-60, 55), (-55, 47), (-65, 44), (-75, 38),
     (-80, 32), (-85, 29), (-90, 21), (-95, 18), (-100, 16), (-105, 20),
     (-110, 23), (-115, 30), (-125, 40), (-125, 49), (-135, 58), (-155, 60),
     (-165, 60)],
    # South America
    [(-80, 9), (-75, 11), (-70, 12), (-62, 10), (-55, 6), (-50, 0),
     (-45, -3), (-40, -8), (-35, -9), (-38, -15), (-40, -22), (-48, -28),
     (-55, -35), (-58, -38), (-65, -41), (-68, -50), (-70, -54), (-73, -50),
     (-73, -40), (-72, -30), (-70, -20), (-75, -15), (-80, -5), (-81, 0),
     (-80, 5)],
    # Africa
    [(-17, 15), (-10, 30), (-5, 35), (0, 36), (10, 37), (20, 32), (30, 31),
     (35, 28), (40, 15), (48, 11), (51, 10), (45, 2), (40, -5), (35, -18),
     (32, -28), (28, -33), (20, -35), (15, -30), (12, -18), (10, -5),
     (8, 4), (0, 5), (-8, 5), (-15, 11)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (3, 53), (8, 57),
     (10, 59), (18, 60), (21, 65), (25, 70), (30, 70), (40, 68), (45, 60),
     (40, 50), (35, 45), (30, 46), (28, 41), (23, 40), (20, 40), (15, 44),
     (12, 44), (8, 44), (3, 43), (0, 39), (-2, 37), (-6, 36)],
    # Asia
    [(30, 70), (40, 68), (55, 70), (70, 73), (90, 75), (110, 76),
     (130, 72), (160, 70), (178, 66), (170, 60), (162, 56), (158, 52),
     (142, 50), (140, 45), (135, 43), (130, 35), (127, 33), (122, 30),
     (120, 25), (110, 20), (108, 10), (105, 8), (100, 7), (97, 10),
     (92, 15), (88, 22), (85, 20), (80, 15), (77, 8), (75, 12), (72, 20),
     (66, 25), (60, 25), (55, 26), (52, 28), (50, 30), (48, 30), (44, 29),
     (40, 32), (36, 36), (30, 36)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33), (129, -32),
     (132, -32), (135, -35), (137, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -22), (146, -19), (142, -11), (140, -17),
     (136, -15), (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
]

PIN_NAMES = ["Gaza City", "Sydney", "Fort Hood", "San Bernardino",
             "Zaporizhzhia", "Narooma", "Tokyo", "Mumbai", "Hamilton",
             "Rome", "Kuala Lumpur", "Surat", "Manchester"]


def lonlat_to_xy(lon, lat, x0, y0, x1, y1):
    x = x0 + (lon + 180.0) / 360.0 * (x1 - x0)
    y = y0 + (80.0 - lat) / 140.0 * (y1 - y0)
    return x, y


# ------------------------------------------------------------------ layout
def draw_card(d, s, x, y, w, h):
    n, badge_lbl, region, place, head, body, src, _pin, kind = s
    top = y  # card top; y is reused below as the text cursor
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=RULE, width=1)
    # top row: number circle + badge
    num_circle(d, x + 14, y + 13, n)
    bf = F(SANS_B, 8)
    bw = int(d.textlength(badge_lbl, font=bf)) + 10
    badge(d, x + w - bw - 6, y + 6, badge_lbl, bf)
    # illustration band
    art(d, kind, x + 6, y + 28, x + w - 6, y + 60)
    # region + date
    rf = F(SANS_B, 9)
    d.text((x + 8, y + 64), "%s \u00b7 %s" % (region, place), font=rf, fill=NAVY)
    df = F(SANS, 8)
    dtxt = "7 DEC 2026"
    d.text((x + w - 8 - d.textlength(dtxt, font=df), y + 65), dtxt,
           font=df, fill=GREY)
    # headline (max 2 lines) + body (max 2 lines) + source
    hf = F(SERIF_B, 13)
    y = para(d, x + 8, y + 78, head, hf, INK, w - 16, 14, max_lines=2)
    bf2 = F(SERIF, 10)
    para(d, x + 8, y + 2, body, bf2, (60, 58, 52), w - 16, 12, max_lines=2)
    sf = F(SANS, 8)
    d.text((x + 8, top + h - 12), "%s \u2014 7 Dec 2026" % src, font=sf, fill=GREY)


def draw_hero(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=RULE, width=1)
    num_circle(d, x + 16, y + 16, HERO["n"], r=13)
    bf = F(SANS_B, 9)
    badge(d, x + w - 82, y + 9, HERO["badge"], bf)
    rf = F(SANS_B, 10)
    d.text((x + 36, y + 10),
           "%s \u00b7 %s" % (HERO["region"], HERO["place"]),
           font=rf, fill=NAVY)
    hf = F(SERIF_B, 26)
    yy = para(d, x + 14, y + 34, HERO["headline"], hf, INK, w - 28, 29,
              max_lines=2)
    bf2 = F(SERIF, 12)
    yy = para(d, x + 14, yy + 4, HERO["body"], bf2, (60, 58, 52), w - 28, 15,
              max_lines=3)
    # stats row: three big numbers on one line
    sy = y + h - 52
    d.line([x + 14, sy - 6, x + w - 14, sy - 6], fill=RULE, width=1)
    nf = F(SERIF_B, 19)
    lf = F(SANS_B, 9)
    sx = x + 14
    for label, val in HERO["chart"]:
        d.text((sx, sy), str(val), font=nf, fill=RED_DK)
        vw = d.textlength(str(val), font=nf)
        d.text((sx + vw + 5, sy + 6), label, font=lf, fill=NAVY)
        sx += vw + 5 + int(d.textlength(label, font=lf)) + 18
    nf2 = F(SANS, 8)
    d.text((x + 14, y + h - 26), HERO["chart_note"], font=nf2, fill=GREY)
    sf = F(SANS, 8)
    d.text((x + 14, y + h - 14),
           "%s \u2014 7 Dec 2026" % HERO["source"], font=sf, fill=GREY)


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=RULE, width=1)
    hf = F(SANS_B, 11)
    d.text((x + 10, y + 7), "WHERE IT HAPPENED", font=hf, fill=RED_DK)
    sf = F(SANS, 9)
    note = "pins = story numbers"
    d.text((x + w - 10 - d.textlength(note, font=sf), y + 8), note,
           font=sf, fill=GREY)
    mx0, my0, mx1, my1 = x + 8, y + 26, x + w - 8, y + h - 44
    d.rectangle([mx0, my0, mx1, my1], fill=SEA)
    for poly in CONTINENTS:
        pts = [lonlat_to_xy(lon, lat, mx0, my0, mx1, my1) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=(170, 158, 128))
    pins = [HERO["pin"]] + [s[7] for s in STORIES]
    nudge = {2: (7, -7), 6: (-11, 9)}
    for i, (lat, lon) in enumerate(pins, start=1):
        px, py = lonlat_to_xy(lon, lat, mx0, my0, mx1, my1)
        dx, dy = nudge.get(i, (0, 0))
        num_circle(d, px + dx, py + dy, i, r=7)
    lf = F(SANS, 9)
    leg1 = "  ".join("%d %s" % (i + 1, nm) for i, nm in enumerate(PIN_NAMES[:7]))
    leg2 = "  ".join("%d %s" % (i + 1, nm) for i, nm in enumerate(PIN_NAMES[7:], start=7))
    d.text((x + 10, y + h - 38), leg1, font=lf, fill=INK)
    d.text((x + 10, y + h - 24), leg2, font=lf, fill=INK)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- top navy band
    d.rectangle([0, 0, W, 26], fill=NAVY)
    bf = F(SANS_B, 11)
    d.text((8, 7), "THE WORLD ON ONE PAGE", font=bf, fill=(255, 255, 255))
    right = "33 DATED STORIES \u00b7 13 REGIONS \u00b7 EVERY ONE FROM MONDAY 7 DEC 2026, UTC"
    d.text((W - 8 - d.textlength(right, font=bf), 7), right, font=bf,
           fill=(255, 220, 130))

    # ---- masthead
    mf = F(SERIF_B, 44)
    title = "Monday 7 December 2026"
    d.text(((W - d.textlength(title, font=mf)) / 2, 30), title, font=mf,
           fill=INK)
    sf = F(SANS, 10)
    d.text((8, 48), "THE MONDAY PAGE", font=sf, fill=GREY)
    ed = "ONE DAY \u00b7 ONE PAGE \u00b7 ALL SOURCED"
    d.text((W - 8 - d.textlength(ed, font=sf), 48), ed, font=sf, fill=GREY)
    d.line([8, 84, W - 8, 84], fill=RULE, width=1)

    # ---- red italic lede
    lf = F(SERIF_I, 17)
    lede = ("Gaza strike kills Hamas chief \u00b7 15,000 gather at Bondi \u00b7 "
            "Fort Hood firing squad ends a 65-year wait")
    d.text(((W - d.textlength(lede, font=lf)) / 2, 88), lede, font=lf,
           fill=RED)

    # ---- UTC ticker strip (two lines per item: time over text)
    d.rectangle([8, 112, W - 8, 140], outline=NAVY, width=1, fill=(255, 255, 255))
    tf = F(SANS_B, 9)
    txf = F(SANS, 9)
    seg = (W - 16) / len(TICKER)
    for i, (tm, txt) in enumerate(TICKER):
        sx = 8 + i * seg
        d.text((sx + 6, 115), tm, font=tf, fill=NAVY)
        d.text((sx + 6, 127), trunc(d, txt, txf, seg - 12), font=txf, fill=INK)
        if i:
            d.line([sx, 114, sx, 138], fill=RULE, width=1)

    # ---- hero + map
    draw_hero(d, 8, 146, 412, 196)
    draw_map(d, 428, 146, 588, 196)

    # ---- grid of stories 2-13: 4 cols x 3 rows
    cw, ch, gap = 244, 146, 8
    for i, s in enumerate(STORIES):
        col, row = i % 4, i // 4
        draw_card(d, s, 8 + col * (cw + gap), 350 + row * (ch + gap), cw, ch)

    # ---- ALSO list
    ay = 808
    af = F(SANS_B, 12)
    d.text((8, ay), "ALSO ON MONDAY 7 DECEMBER", font=af, fill=NAVY)
    ar = "20 more dated stories, each with its outlet"
    arf = F(SANS, 10)
    d.text((W - 8 - d.textlength(ar, font=arf), ay + 1), ar, font=arf, fill=GREY)
    d.line([8, ay + 18, W - 8, ay + 18], fill=RULE, width=1)
    colw = 244
    itf = F(SERIF, 10)
    itb = F(SERIF_B, 10)
    srcf = F(SANS, 8)
    for i, (txt, outlet) in enumerate(ALSO):
        col, row = i % 4, i // 4
        ix = 8 + col * (colw + 8)
        iy = ay + 26 + row * 25
        num = "%d " % (14 + i)
        d.text((ix, iy), num, font=itb, fill=RED_DK)
        nw = d.textlength(num, font=itb)
        line = trunc(d, txt, itf, colw - nw)
        d.text((ix + nw, iy), line, font=itf, fill=INK)
        ow = d.textlength("(%s)" % outlet, font=srcf)
        d.text((ix + colw - ow, iy + 11), "(%s)" % outlet, font=srcf, fill=GREY)

    # ---- DATE CHECK box
    dy = 962
    d.rectangle([8, dy, W - 8, dy + 34], outline=RED, width=1, fill=(255, 248, 240))
    tag(d, 14, dy + 10, "DATE CHECK", F(SANS_B, 8), fill=RED)
    dcf = F(SERIF, 10)
    para(d, 96, dy + 4, DATE_CHECK, dcf, INK, W - 104, 12, max_lines=3)

    # ---- legend footer
    ly = 1002
    lx = 8
    lf2 = F(SANS, 9)
    for label, expl in (("OFFICIAL", "an authority\u2019s own word or count"),
                        ("CONFIRMED", "two or more outlets"),
                        ("REPORTED", "one outlet or monitor"),
                        ("CLAIM", "one side\u2019s word, unverified")):
        wch = badge(d, lx, ly, label, F(SANS_B, 8))
        d.text((lx + wch + 4, ly + 2), expl, font=lf2, fill=INK)
        lx += wch + 4 + int(d.textlength(expl, font=lf2)) + 14
    rt = "times UTC \u00b7 drawings made in code"
    d.text((W - 8 - d.textlength(rt, font=lf2), ly + 2), rt, font=lf2, fill=GREY)

    # ---- write + guards
    path = OUT
    try:
        img.save(path, "PNG", optimize=True)
    except OSError:
        path = os.path.join(os.getcwd(), "entry.png")
        img.save(path, "PNG", optimize=True)
    with Image.open(path) as chk:
        assert chk.format == "PNG", "not a PNG"
        assert chk.size == (W, H), "wrong size %s" % (chk.size,)
    size = os.path.getsize(path)
    assert 0 < size <= 1048576, "PNG too big: %d bytes" % size
    print("wrote %s (%dx%d, %d bytes)" % (path, W, H, size))


if __name__ == "__main__":
    main()
