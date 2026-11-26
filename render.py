#!/usr/bin/env python3
"""Render the 26 November 2026 world-news front page (1024x1024 PNG).

Drawn locally with Pillow from the verified news brief in NOTES.md.
Every story on the page happened or was first reported on Thursday
26 November 2026 (UTC); stories first reported earlier are named in
the DATE CHECK box instead. Wires read up to 11:45 UTC.
"""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")

W, H = 1024, 1024
PAPER = (246, 239, 219)
PANEL = (252, 248, 236)
INK = (26, 26, 26)
RED = (163, 22, 22)
BLUE = (28, 68, 128)
GREY = (110, 105, 90)
LIGHT = (232, 224, 200)
DARKBLUE = (16, 28, 52)
WHITE = (250, 248, 240)

REGION_COLORS = {
    "Europe": (28, 68, 128),
    "Americas": (163, 22, 22),
    "Asia": (176, 106, 0),
    "Middle East": (90, 60, 120),
    "Africa": (32, 120, 90),
    "Global": (90, 90, 90),
}

TAG_COLORS = {
    "CONFIRMED": (32, 110, 44),
    "OFFICIAL": (28, 68, 128),
    "REPORTED": (120, 84, 0),
    "CLAIM": (150, 60, 20),
    "FORECAST": (90, 90, 90),
}


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


SERIF_B = lambda s: font("LiberationSerif-Bold.ttf", s)
SERIF = lambda s: font("LiberationSerif-Regular.ttf", s)
SERIF_I = lambda s: font("LiberationSerif-Italic.ttf", s)
SANS_B = lambda s: font("LiberationSans-Bold.ttf", s)
SANS = lambda s: font("LiberationSans-Regular.ttf", s)
SANS_I = lambda s: font("LiberationSans-Italic.ttf", s)


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns list of lines fitting width pixels."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, fnt, width, fill=INK, leading=None, align="left"):
    """Draw wrapped text; returns y after the last line."""
    if leading is None:
        leading = int(fnt.size * 1.22)
    for line in wrap(draw, text, fnt, width):
        if align == "center":
            draw.text((x + width / 2, y), line, font=fnt, fill=fill, anchor="ma")
        else:
            draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def fit_one_line(draw, text, fnt, width):
    """Truncate with an ellipsis so the text fits one line."""
    if draw.textlength(text, font=fnt) <= width:
        return text
    while text and draw.textlength(text + "\u2026", font=fnt) > width:
        text = text[:-1].rstrip()
    return text + "\u2026"


def chip(draw, x, y, label, fill, size=8):
    """Small filled certainty tag; returns width used."""
    fnt = SANS_B(size)
    w = int(draw.textlength(label, font=fnt)) + 8
    h = size + 4
    draw.rounded_rectangle([x, y, x + w, y + h], radius=2, fill=fill)
    draw.text((x + 4, y + 1), label, font=fnt, fill=WHITE)
    return w


def region_label(draw, x, y, region, size=8):
    fnt = SANS_B(size)
    w = int(draw.textlength(region.upper(), font=fnt)) + 8
    h = size + 4
    draw.rounded_rectangle([x, y, x + w, y + h], radius=2,
                           fill=REGION_COLORS[region])
    draw.text((x + 4, y + 1), region.upper(), font=fnt, fill=WHITE)
    return w


def num_badge(draw, cx, cy, n, r=11):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=WHITE, width=2)
    fnt = SANS_B(12 if n < 10 else 10)
    draw.text((cx, cy - 1), str(n), font=fnt, fill=WHITE, anchor="mm")


# ---------------------------------------------------------------- stories
# n, region, field, tag, source, headline, body, [(annotation, detail), ...]
LEADS = [
    (1, "Europe", "War", "REPORTED", "Reuters / AP",
     "Ukraine hits Russian airbase \u2014 five jets damaged",
     "Kyiv says its drones struck Savasleyka airbase, damaging three "
     "MiG-31s and two Su-34s. Refineries in Samara ablaze.",
     [("5 JETS", "3 MiG-31 + 2 Su-34"), ("SAMARA ABLAZE", "refineries hit")]),
    (2, "Europe", "Politics", "OFFICIAL", "Reuters / AP",
     "EU leaders clash over \u20ac45bn loan for Ukraine",
     "27 leaders open a two-day Brussels summit split over a \u20ac45bn loan "
     "and a \u20ac1.58tn budget for 2028\u201334. A deal is aimed for 17\u201318 Dec.",
     [("\u20ac45BN LOAN", "\u20ac20bn + \u20ac25bn"), ("\u20ac1.58TN BUDGET", "2028\u201334")]),
    (3, "Asia", "Security", "OFFICIAL", "KCNA / BBC",
     "Kim orders wider nuclear deployment",
     "North Korea\u2019s leader says tactical nuclear weapons should be "
     "deployed across more domains. Pyongyang expels the Swiss envoy "
     "\u2014 48 hours to leave.",
     [("TACTICAL NUKES", "more domains"), ("48 HOURS", "Swiss envoy out")]),
]

# n, region, field, tag, source, headline, body
MIDS = [
    (4, "Asia", "Remembrance", "OFFICIAL", "AP",
     "Mumbai marks 18 years since 26/11",
     "Commemorations for the 166 killed in the 2008 attacks."),
    (5, "Americas", "Tech", "OFFICIAL", "BBC",
     "FCC clears 1m Starlink satellites",
     "The US regulator approves up to a million satellites for orbital data centres."),
    (6, "Middle East", "Markets", "REPORTED", "Reuters",
     "Brent holds near $95; Gulf stocks muted",
     "Oil stays high and Gulf markets slide after strikes on Saudi energy sites."),
    (7, "Europe", "Politics", "REPORTED", "BBC",
     "New UK\u2013EU treaty has 10-year exit clause",
     "The treaty can be ended after a decade, the BBC understands."),
    (8, "Middle East", "Politics", "REPORTED", "BBC",
     "Judges doubt Netanyahu bribery charge",
     "Israeli judges urge prosecutors to rethink the Case 4000 bribery charge."),
    (9, "Europe", "Security", "REPORTED", "BBC",
     "Poland plans no-fly zone on eastern border",
     "Warsaw eyes a late-December zone; NATO approves AWACS patrols."),
    (10, "Asia", "Disaster", "REPORTED", "AP",
     "13 miners trapped in flooded Bogor mine",
     "Rescuers race to reach 13 men in a shaft about 100 metres deep."),
    (11, "Asia", "Remembrance", "OFFICIAL", "AP / BBC",
     "Hong Kong mourns 168 fire victims, one year on",
     "Mourners lay flowers at Wang Fuk Court; an inquiry blames safety failures."),
    (12, "Europe", "Transport", "OFFICIAL", "TfL",
     "London Tube strike brings severe disruption",
     "Underground services badly hit on Thursday and Friday as staff walk out."),
    (13, "Americas", "Weather", "OFFICIAL", "NWS",
     "Nor\u2019easter slams New York",
     "Gusts to 60 mph and flood warnings; the governor declares an emergency."),
]

# n, region, tag, source, one-line brief
ALSO = [
    (14, "Europe", "REPORTED", "Reuters",
     "Kyiv hit by ballistic missiles as the war grinds on"),
    (15, "Global", "REPORTED", "IBC",
     "NATO vows to defend space after reports of a Russian nuclear-armed satellite"),
    (16, "Africa", "REPORTED", "AP",
     "Zambia bans protest against push to scrap presidential term limits"),
    (17, "Africa", "REPORTED", "AP",
     "DR Congo demands answers over Ugandan general\u2019s threats"),
    (18, "Europe", "REPORTED", "BBC",
     "German boat dealer suspected of supplying Channel smuggling gangs"),
    (19, "Middle East", "REPORTED", "BBC",
     "Desperate appeals from women on death row in Iran after protests"),
    (20, "Global", "CONFIRMED", "AP",
     "Duran Duran guitarist Andy Taylor dies aged 65"),
    (21, "Americas", "REPORTED", "AP",
     "Kilmar Abrego Garcia to leave the US voluntarily"),
    (22, "Americas", "REPORTED", "AP",
     "New York jury convicts Huawei of stealing trade secrets"),
    (23, "Europe", "REPORTED", "Wire",
     "Russian governor arrested over alleged 1bn-rouble embezzlement"),
    (24, "Africa", "REPORTED", "Wire",
     "Kenya court: US-backed Ebola quarantine site unconstitutional"),
    (25, "Asia", "REPORTED", "Wire",
     "Two screenings of a Pakistani TV show cancelled in India after backlash"),
    (26, "Europe", "CLAIM", "Wire",
     "Lukashenko offers to escort Zelensky to Moscow with guarantees"),
    (27, "Americas", "REPORTED", "Wire",
     "Kushner: Putin not interested in a ceasefire"),
    (28, "Europe", "REPORTED", "Wire",
     "Finland gives $59m to Ukraine\u2019s energy grid"),
    (29, "Americas", "OFFICIAL", "AP",
     "Puerto Rico court cancels Luma power contract, 5\u20134"),
    (30, "Middle East", "REPORTED", "Wire",
     "ISIL suicide attack kills two security staff in Hasakah, Syria"),
    (31, "Global", "FORECAST", "FIDE",
     "Gukesh\u2013Sindarov, Game 3 today, 15:00 CET; match level 1\u20131"),
    (32, "Asia", "REPORTED", "Wire",
     "Taiwan shares rebound after Asia\u2019s rout"),
    (33, "Europe", "REPORTED", "Wire",
     "Germany\u2019s Left removes Berlin lawmaker over Israel stance"),
    (34, "Middle East", "CLAIM", "Wire",
     "Tehran: Israel trying to drag the US into a new war"),
    (35, "Americas", "REPORTED", "Wire",
     "Pennsylvania\u2019s Shapiro: Biden and Trump both failed to restrain Netanyahu"),
]

REGION_COUNTS = [("Europe", 11), ("Americas", 7), ("Asia", 6),
                 ("Middle East", 5), ("Africa", 3), ("Global", 3)]

UTC_EVENTS = [
    ("01:39", "Ukraine says it hit Savasleyka airbase"),
    ("02:03", "KCNA: Kim orders wider tactical-nuke deployment"),
    ("05:14", "Rescue race for 13 miners trapped in Bogor"),
    ("08:27", "Hong Kong marks one year since the Wang Fuk Court fire"),
    ("10:58", "Pakistan\u2019s PM hails first astronaut aboard Tiangong"),
]

DATE_CHECK_LEFT = [
    ("US tariffs on 14 economies", "announced Wed 25 Nov (USTR)"),
    ("Cairo tanker fire, 31 dead", "Wed 25 Nov evening"),
    ("Houthi claim, Ras Tanura refinery", "Wed 25 Nov; Riyadh tower strike Tue 24 Nov, 11 hurt"),
    ("Shenzhou-24 launch + docking", "Wed 25 Nov"),
    ("Macy\u2019s parade postponed to Sat 28 Nov", "decided Wed 25 Nov"),
    ("US Q3 GDP revised to 4.3%", "reported Wed 25 Nov (BEA)"),
    ("Dow\u2019s first close above 50,000", "Tue 24 Nov"),
]
DATE_CHECK_RIGHT = [
    ("Miss Universe: Barreto crowned", "Tue 24 Nov, San Juan"),
    ("Liverpool 3\u20130 Club Brugge; Lille 2\u20131 Bayern", "Wed 25 Nov"),
    ("Australia\u2013Solomon Islands treaty", "Wed 25 Nov"),
    ("Spain votes", "Sun 29 Nov (called 5 Oct)"),
    ("EU budget deal", "aimed for 17\u201318 Dec"),
    ("Gukesh\u2013Sindarov Game 3", "15:00 CET today"),
    ("Macy\u2019s rescheduled parade", "Sat 28 Nov, 08:30 ET"),
]


# ---------------------------------------------------------------- scenes
def _burst(d, cx, cy, r, core=(255, 190, 60), mid=(240, 110, 30), edge=(200, 40, 20)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=edge)
    d.ellipse([cx - r * 0.65, cy - r * 0.65, cx + r * 0.65, cy + r * 0.65], fill=mid)
    d.ellipse([cx - r * 0.35, cy - r * 0.35, cx + r * 0.35, cy + r * 0.35], fill=core)
    for k in range(8):
        a = k * math.pi / 4
        d.line([cx, cy, cx + r * 1.5 * math.cos(a), cy + r * 1.5 * math.sin(a)],
               fill=mid, width=2)


def _jet(d, x, y, s, fill=(20, 20, 26)):
    # simple fighter silhouette, nose to the right
    d.polygon([(x, y), (x + 26 * s, y - 4 * s), (x + 34 * s, y),
               (x + 26 * s, y + 4 * s), (x + 8 * s, y + 3 * s),
               (x + 2 * s, y + 10 * s), (x - 2 * s, y + 2 * s)], fill=fill)
    d.polygon([(x + 14 * s, y - 3 * s), (x + 20 * s, y - 12 * s),
               (x + 23 * s, y - 3 * s)], fill=fill)


def scene_lead(d, n, x, y, w, h):
    """Drawn scene for lead n inside box (x, y, w, h)."""
    if n == 1:
        # night airbase: dark sky, runway, jets, explosions
        d.rectangle([x, y, x + w, y + h], fill=DARKBLUE)
        for i in range(40):
            random.seed(100 + i)
            d.point((x + random.randint(0, w), y + random.randint(0, h // 2)),
                    fill=(200, 200, 220))
        d.polygon([(x, y + h), (x + w * 0.55, y + h * 0.62), (x + w, y + h * 0.78),
                   (x + w, y + h)], fill=(52, 52, 58))
        d.line([x, y + h * 0.98, x + w, y + h * 0.80], fill=(200, 200, 200), width=2)
        _jet(d, x + w * 0.18, y + h * 0.60, 1.0)
        _jet(d, x + w * 0.55, y + h * 0.70, 0.8)
        _burst(d, x + w * 0.78, y + h * 0.42, 20)
        _burst(d, x + w * 0.38, y + h * 0.30, 12)
        d.arc([x + w * 0.55, y + h * 0.02, x + w * 1.05, y + h * 0.55],
              start=200, end=340, fill=(255, 210, 90), width=3)
        d.arc([x + w * 0.30, y + h * 0.02, x + w * 0.80, y + h * 0.45],
              start=210, end=330, fill=(255, 210, 90), width=2)
    elif n == 2:
        # Brussels summit table: blue hall, round table, 27 seats, euro banner
        d.rectangle([x, y, x + w, y + h], fill=(24, 52, 96))
        d.rectangle([x, y, x + w, y + 16], fill=(18, 40, 76))
        for i in range(12):
            d.ellipse([x + 14 + i * 26, y + 6, x + 20 + i * 26, y + 12],
                      fill=(255, 215, 0))
        d.ellipse([x + w * 0.18, y + h * 0.42, x + w * 0.82, y + h * 0.92],
                  fill=(120, 90, 50), outline=(220, 190, 120), width=2)
        d.ellipse([x + w * 0.30, y + h * 0.52, x + w * 0.70, y + h * 0.82],
                  fill=(70, 50, 28))
        for i in range(9):
            a = math.pi * (0.15 + 0.85 * i / 8)
            px = x + w * 0.5 + w * 0.36 * math.cos(a)
            py = y + h * 0.67 - h * 0.26 * math.sin(a)
            d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(240, 240, 240))
        d.rectangle([x + w * 0.06, y + h * 0.06, x + w * 0.52, y + h * 0.26],
                    fill=RED)
        d.text((x + w * 0.08, y + h * 0.09), "\u20ac45BN", font=SANS_B(17), fill=WHITE)
        d.text((x + w * 0.56, y + h * 0.10), "LOAN", font=SANS_B(13), fill=(255, 215, 0))
    else:
        # Korea: dark sky, missile, peninsula map, red star
        d.rectangle([x, y, x + w, y + h], fill=(24, 16, 16))
        for i in range(30):
            random.seed(300 + i)
            d.point((x + random.randint(0, w), y + random.randint(0, h // 2)),
                    fill=(200, 200, 200))
        d.line([x + w * 0.08, y + h * 0.85, x + w * 0.55, y + h * 0.18],
               fill=(255, 210, 90), width=3)
        d.polygon([(x + w * 0.55, y + h * 0.18), (x + w * 0.62, y + h * 0.30),
                   (x + w * 0.56, y + h * 0.32)], fill=(220, 220, 220))
        d.polygon([(x + w * 0.72, y + h * 0.30), (x + w * 0.80, y + h * 0.34),
                   (x + w * 0.86, y + h * 0.55), (x + w * 0.78, y + h * 0.78),
                   (x + w * 0.70, y + h * 0.62), (x + w * 0.66, y + h * 0.45)],
                  fill=(120, 140, 160), outline=(240, 240, 240))
        d.ellipse([x + w * 0.74, y + h * 0.36, x + w * 0.78, y + h * 0.40], fill=RED)
        d.text((x + w * 0.06, y + h * 0.30), "PYONGYANG", font=SANS_B(11), fill=WHITE)
        d.text((x + w * 0.06, y + h * 0.40), "TACTICAL NUKES", font=SANS_B(11),
               fill=(255, 120, 100))


def scene_mid(d, n, x, y, w, h):
    """Small iconic scene strip for mid tile n."""
    pal = {
        4: (196, 120, 40), 5: (16, 28, 52), 6: (60, 40, 20), 7: (28, 68, 128),
        8: (90, 70, 50), 9: (40, 60, 90), 10: (70, 50, 30), 11: (60, 30, 40),
        12: (140, 20, 30), 13: (30, 50, 80),
    }[n]
    d.rectangle([x, y, x + w, y + h], fill=pal)
    if n == 4:  # Gateway of India arch + candles
        d.rectangle([x + w * 0.10, y + h * 0.25, x + w * 0.34, y + h], fill=(240, 220, 180))
        d.pieslice([x + w * 0.14, y + h * 0.35, x + w * 0.30, y + h * 0.95],
                   start=180, end=360, fill=pal)
        d.rectangle([x + w * 0.55, y + h * 0.60, x + w * 0.60, y + h * 0.85], fill=(255, 200, 80))
        d.ellipse([x + w * 0.565, y + h * 0.50, x + w * 0.585, y + h * 0.60], fill=(255, 220, 120))
        d.rectangle([x + w * 0.70, y + h * 0.60, x + w * 0.75, y + h * 0.85], fill=(255, 200, 80))
        d.ellipse([x + w * 0.715, y + h * 0.50, x + w * 0.735, y + h * 0.60], fill=(255, 220, 120))
    elif n == 5:  # rocket + orbit
        d.ellipse([x + w * 0.55, y + h * 0.10, x + w * 0.98, y + h * 0.90],
                  outline=(255, 215, 0), width=2)
        d.polygon([(x + w * 0.30, y + h * 0.10), (x + w * 0.36, y + h * 0.10),
                   (x + w * 0.38, y + h * 0.55), (x + w * 0.28, y + h * 0.55)],
                  fill=(240, 240, 240))
        d.polygon([(x + w * 0.30, y + h * 0.10), (x + w * 0.33, y - h * 0.12),
                   (x + w * 0.36, y + h * 0.10)], fill=(255, 80, 60))
        d.ellipse([x + w * 0.60, y + h * 0.25, x + w * 0.66, y + h * 0.32], fill=(255, 215, 0))
        d.ellipse([x + w * 0.80, y + h * 0.55, x + w * 0.85, y + h * 0.61], fill=(200, 220, 255))
    elif n == 6:  # pumpjack + rising chart
        d.line([x + w * 0.08, y + h * 0.75, x + w * 0.92, y + h * 0.20], fill=(255, 190, 60), width=3)
        d.polygon([(x + w * 0.86, y + h * 0.20), (x + w * 0.92, y + h * 0.20),
                   (x + w * 0.88, y + h * 0.32)], fill=(255, 190, 60))
        d.line([x + w * 0.15, y + h * 0.85, x + w * 0.15, y + h * 0.35], fill=(220, 220, 220), width=3)
        d.line([x + w * 0.15, y + h * 0.35, x + w * 0.30, y + h * 0.50], fill=(220, 220, 220), width=3)
        d.line([x + w * 0.30, y + h * 0.50, x + w * 0.38, y + h * 0.45], fill=(220, 220, 220), width=2)
    elif n == 7:  # UK + EU flags
        d.rectangle([x + w * 0.08, y + h * 0.20, x + w * 0.42, y + h * 0.80], fill=(200, 30, 40))
        d.line([x + w * 0.08, y + h * 0.50, x + w * 0.42, y + h * 0.50], fill=WHITE, width=4)
        d.line([x + w * 0.25, y + h * 0.20, x + w * 0.25, y + h * 0.80], fill=WHITE, width=4)
        d.rectangle([x + w * 0.56, y + h * 0.20, x + w * 0.90, y + h * 0.80], fill=(20, 50, 130))
        for k in range(8):
            a = k * math.pi / 4
            d.ellipse([x + w * 0.73 + 9 * math.cos(a) - 1.5, y + h * 0.50 + 9 * math.sin(a) - 1.5,
                       x + w * 0.73 + 9 * math.cos(a) + 1.5, y + h * 0.50 + 9 * math.sin(a) + 1.5],
                      fill=(255, 215, 0))
    elif n == 8:  # courthouse columns + gavel
        for i in range(3):
            d.rectangle([x + w * (0.15 + i * 0.24), y + h * 0.25, x + w * (0.21 + i * 0.24), y + h * 0.85],
                        fill=(230, 220, 200))
        d.rectangle([x + w * 0.08, y + h * 0.12, x + w * 0.92, y + h * 0.25], fill=(230, 220, 200))
        d.rectangle([x + w * 0.08, y + h * 0.85, x + w * 0.92, y + h * 0.95], fill=(230, 220, 200))
    elif n == 9:  # no-fly circle + plane
        d.ellipse([x + w * 0.30, y + h * 0.10, x + w * 0.70, y + h * 0.90],
                  outline=(255, 80, 60), width=4)
        d.line([x + w * 0.34, y + h * 0.82, x + w * 0.66, y + h * 0.18], fill=(255, 80, 60), width=4)
        d.polygon([(x + w * 0.10, y + h * 0.45), (x + w * 0.22, y + h * 0.40),
                   (x + w * 0.26, y + h * 0.48), (x + w * 0.14, y + h * 0.52)], fill=(220, 220, 220))
    elif n == 10:  # mine shaft + lamp
        d.rectangle([x + w * 0.42, y, x + w * 0.58, y + h], fill=(20, 16, 12))
        d.line([x + w * 0.42, y + h * 0.30, x + w * 0.58, y + h * 0.30], fill=(120, 90, 60), width=2)
        d.line([x + w * 0.42, y + h * 0.60, x + w * 0.58, y + h * 0.60], fill=(120, 90, 60), width=2)
        d.ellipse([x + w * 0.44, y + h * 0.65, x + w * 0.56, y + h * 0.80], fill=(255, 220, 120))
        d.polygon([(x + w * 0.80, y + h * 0.30), (x + w * 0.86, y + h * 0.18),
                   (x + w * 0.92, y + h * 0.30)], fill=(255, 200, 80))
    elif n == 11:  # tower blocks + flowers
        for i, hh in enumerate((0.55, 0.75, 0.65)):
            d.rectangle([x + w * (0.10 + i * 0.22), y + h * (1 - hh), x + w * (0.28 + i * 0.22), y + h],
                        fill=(70, 70, 78))
            for r in range(3):
                d.rectangle([x + w * (0.13 + i * 0.22), y + h * (1 - hh + 0.08 + r * 0.18),
                             x + w * (0.19 + i * 0.22), y + h * (1 - hh + 0.16 + r * 0.18)],
                            fill=(255, 200, 90))
        for i in range(4):
            d.ellipse([x + w * (0.78 + i * 0.04), y + h * 0.72, x + w * (0.82 + i * 0.04), y + h * 0.80],
                      fill=(255, 255, 255) if i % 2 else (255, 220, 100))
    elif n == 12:  # tube roundel + train
        d.ellipse([x + w * 0.38, y + h * 0.15, x + w * 0.62, y + h * 0.85],
                  outline=(200, 30, 40), width=5)
        d.rectangle([x + w * 0.30, y + h * 0.42, x + w * 0.70, y + h * 0.58], fill=(20, 60, 140))
        d.rectangle([x + w * 0.08, y + h * 0.55, x + w * 0.30, y + h * 0.85], fill=(200, 30, 40))
        d.rectangle([x + w * 0.12, y + h * 0.62, x + w * 0.18, y + h * 0.72], fill=(200, 220, 255))
        d.rectangle([x + w * 0.21, y + h * 0.62, x + w * 0.27, y + h * 0.72], fill=(200, 220, 255))
    else:  # 13 storm cloud + rain + wind
        d.ellipse([x + w * 0.15, y + h * 0.10, x + w * 0.45, y + h * 0.55], fill=(90, 95, 105))
        d.ellipse([x + w * 0.35, y + h * 0.05, x + w * 0.65, y + h * 0.55], fill=(110, 115, 125))
        d.ellipse([x + w * 0.55, y + h * 0.15, x + w * 0.80, y + h * 0.55], fill=(90, 95, 105))
        for i in range(5):
            d.line([x + w * (0.20 + i * 0.12), y + h * 0.62, x + w * (0.16 + i * 0.12), y + h * 0.90],
                   fill=(140, 180, 230), width=2)
        d.arc([x + w * 0.78, y + h * 0.60, x + w * 0.98, y + h * 0.95], start=90, end=270,
              fill=(255, 200, 80), width=3)


# ---------------------------------------------------------------- layout
def draw_masthead(d):
    d.text((16, 10), "THE WORLD IN ONE DAY", font=SANS_B(13), fill=INK)
    right = "35 STORIES \u00b7 6 REGIONS \u00b7 14 FIELDS"
    d.text((1008, 11), right, font=SANS_B(11), fill=GREY, anchor="ra")
    d.text((512, 28), "Thursday 26 November 2026", font=SERIF_B(46), fill=INK, anchor="ma")
    d.text((512, 80),
           "Ukraine hits a Russian airbase \u00b7 EU deadlocked over a \u20ac45bn loan "
           "\u00b7 Kim orders wider nuclear deployment",
           font=SERIF_I(15), fill=INK, anchor="ma")
    d.line([16, 102, 1008, 102], fill=INK, width=2)
    d.line([16, 105, 1008, 105], fill=INK, width=1)


def draw_stats(d):
    stats = [
        ("5", "JETS DAMAGED AT SAVASLEYKA"),
        ("\u20ac45BN", "UKRAINE LOAN ON THE TABLE"),
        ("\u20ac1.58TN", "EU BUDGET, 2028\u201334"),
        ("1,000,000", "SATELLITES CLEARED"),
        ("13", "MINERS TRAPPED IN BOGOR"),
        ("60 MPH", "NEW YORK WIND GUSTS"),
    ]
    y0, y1 = 112, 156
    cw = 992 / 6
    for i, (num, label) in enumerate(stats):
        cx = 16 + cw * (i + 0.5)
        d.text((cx, y0 + 2), num, font=SERIF_B(23), fill=INK, anchor="ma")
        text_block(d, 16 + cw * i + 6, y0 + 30, label, SANS_B(8),
                   int(cw) - 12, fill=GREY, leading=10, align="center")
        if i:
            d.line([16 + cw * i, y0 + 4, 16 + cw * i, y1 - 4], fill=(200, 192, 170))


def draw_lead(d, story, x, y, w, h):
    n, region, field, tag, source, headline, body, notes = story
    d.rectangle([x, y, x + w, y + h], fill=PANEL, outline=INK, width=1)
    scene_h = 128
    scene_lead(d, n, x + 1, y + 1, w - 2, scene_h)
    num_badge(d, x + 16, y + 16, n)
    # annotation bars at the bottom of the scene
    bar_y = y + scene_h - 17
    bw = (w - 6) // 2
    for j, (a, b) in enumerate(notes):
        bx = x + 3 + j * (bw + 2)
        d.rectangle([bx, bar_y, bx + bw, bar_y + 14], fill=(20, 20, 20))
        label = "%s \u00b7 %s" % (a, b)
        d.text((bx + bw / 2, bar_y + 2), fit_one_line(d, label, SANS_B(8), bw - 6),
               font=SANS_B(8), fill=WHITE, anchor="ma")
    text_block(d, x + 8, y + scene_h + 8, headline, SERIF_B(16), w - 16, leading=19)
    text_block(d, x + 8, y + scene_h + 50, body, SANS(10), w - 16, leading=12)
    fy = y + h - 18
    w1 = region_label(d, x + 8, fy, region)
    chip(d, x + 8 + w1 + 4, fy, tag, TAG_COLORS[tag])
    d.text((x + w - 8, fy + 1), source, font=SANS_I(8), fill=GREY, anchor="ra")


def draw_mid(d, story, x, y, w, h):
    n, region, field, tag, source, headline, body = story
    d.rectangle([x, y, x + w, y + h], fill=PANEL, outline=INK, width=1)
    scene_mid(d, n, x + 1, y + 1, w - 2, 34)
    num_badge(d, x + 13, y + 17, n, r=9)
    text_block(d, x + 6, y + 39, headline, SERIF_B(11), w - 12, leading=12)
    lines = wrap(d, body, SANS(8), w - 12)[:2]
    yy = y + 65
    for line in lines:
        d.text((x + 6, yy), line, font=SANS(8), fill=INK)
        yy += 10
    fy = y + h - 13
    chip(d, x + 6, fy, tag, TAG_COLORS[tag], size=7)
    d.text((x + w - 6, fy), source, font=SANS_I(7), fill=GREY, anchor="ra")


def draw_regions(d):
    y0 = 404
    d.text((16, y0 + 2), "REGIONS", font=SANS_B(10), fill=INK)
    bx, bw, bh = 92, 916, 15
    cx = bx
    for region, count in REGION_COUNTS:
        seg = bw * count / 35
        d.rectangle([cx, y0, cx + seg, y0 + bh], fill=REGION_COLORS[region])
        d.text((cx + seg / 2, y0 + 2), str(count), font=SANS_B(9), fill=WHITE, anchor="ma")
        cx += seg
    d.text((512, y0 + 20),
           "Europe 11 \u00b7 Americas 7 \u00b7 Asia 6 \u00b7 Middle East 5 \u00b7 Africa 3 "
           "\u00b7 Global 3 \u2014 no region above a third of the page",
           font=SANS(9), fill=GREY, anchor="ma")


def draw_utc(d):
    y0 = 648
    d.rectangle([16, y0, 1008, y0 + 42], fill=LIGHT, outline=INK, width=1)
    d.rectangle([16, y0, 22, y0 + 42], fill=RED)
    d.text((30, y0 + 6), "THE DAY", font=SANS_B(10), fill=INK)
    d.text((30, y0 + 20), "IN UTC", font=SANS_B(10), fill=INK)
    cw = (1008 - 150) / 5
    for i, (t, text) in enumerate(UTC_EVENTS):
        ex = 150 + cw * i
        d.text((ex, y0 + 5), t, font=SANS_B(10), fill=RED)
        text_block(d, ex, y0 + 19, text, SANS(9), int(cw) - 8, leading=11)


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=PANEL, outline=INK, width=1)
    d.text((x + 8, y + 5), "WHERE IT HAPPENED", font=SANS_B(10), fill=INK)
    mx, my, mw, mh = x + 8, y + 24, w - 16, h - 32
    d.rectangle([mx, my, mx + mw, my + mh], fill=(208, 224, 236))
    continents = [
        [(0.03, 0.12), (0.10, 0.05), (0.22, 0.08), (0.28, 0.16), (0.24, 0.28),
         (0.16, 0.34), (0.10, 0.28), (0.04, 0.22)],
        [(0.26, 0.42), (0.32, 0.40), (0.36, 0.48), (0.32, 0.62), (0.28, 0.58)],
        [(0.46, 0.08), (0.52, 0.05), (0.56, 0.12), (0.53, 0.20), (0.48, 0.18)],
        [(0.46, 0.28), (0.54, 0.26), (0.58, 0.34), (0.55, 0.48), (0.50, 0.52),
         (0.47, 0.40)],
        [(0.56, 0.06), (0.72, 0.04), (0.92, 0.10), (0.96, 0.22), (0.88, 0.34),
         (0.78, 0.30), (0.70, 0.22), (0.60, 0.18)],
        [(0.82, 0.62), (0.92, 0.60), (0.94, 0.68), (0.86, 0.72)],
    ]
    for poly in continents:
        pts = [(mx + fx * mw, my + fy * mh) for fx, fy in poly]
        d.polygon(pts, fill=(168, 178, 140), outline=(120, 130, 100))
    pins = {1: (0.60, 0.10), 2: (0.505, 0.155), 3: (0.88, 0.20), 4: (0.72, 0.32),
            5: (0.20, 0.28), 6: (0.60, 0.30), 7: (0.475, 0.105), 8: (0.57, 0.28),
            9: (0.545, 0.115), 10: (0.84, 0.52), 11: (0.88, 0.30),
            12: (0.485, 0.155), 13: (0.24, 0.24)}
    for n, (fx, fy) in pins.items():
        num_badge(d, mx + fx * mw, my + fy * mh, n, r=7)


def draw_also(d, x, y, w, h):
    d.text((x, y), "ALSO ON THURSDAY \u2014 14 TO 35", font=SANS_B(10), fill=INK)
    col_w = (w - 16) // 2
    fnt = SANS(9)
    for i, (n, region, tag, source, text) in enumerate(ALSO):
        col = i // 11
        row = i % 11
        ix = x + col * (col_w + 16)
        iy = y + 18 + row * 14
        d.text((ix, iy), str(n), font=SANS_B(9), fill=RED)
        avail = col_w - 22
        line = fit_one_line(d, text, fnt, avail - 62)
        d.text((ix + 20, iy), line, font=fnt, fill=INK)
        d.text((ix + col_w, iy), "[%s]" % tag, font=SANS_B(7), fill=TAG_COLORS[tag],
               anchor="ra")


def draw_date_check(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(253, 238, 232), outline=RED, width=2)
    d.text((x + 8, y + 6), "DATE CHECK \u2014 LEFT OUT ON PURPOSE", font=SANS_B(11), fill=RED)
    d.text((x + w - 8, y + 7),
           "EVERY STORY ABOVE HAPPENED OR WAS FIRST REPORTED ON THURSDAY 26 NOVEMBER 2026",
           font=SANS_B(8), fill=GREY, anchor="ra")
    col_w = (w - 24) // 2
    d.text((x + 8, y + 24), "FIRST REPORTED BEFORE THURSDAY:", font=SANS_B(8), fill=RED)
    d.text((x + 16 + col_w, y + 24), "NOT YET / EARLIER:", font=SANS_B(8), fill=RED)
    fnt = SANS(8)
    for i, (head, when) in enumerate(DATE_CHECK_LEFT):
        iy = y + 38 + i * 10
        d.text((x + 8, iy), "\u2022 %s \u2014 %s" % (head, when), font=fnt, fill=INK)
    for i, (head, when) in enumerate(DATE_CHECK_RIGHT):
        iy = y + 38 + i * 10
        d.text((x + 16 + col_w, iy), "\u2022 %s \u2014 %s" % (head, when), font=fnt, fill=INK)


def draw_footer(d):
    y = 984
    d.text((512, y),
           "HOW SURE \u2014 CONFIRMED = 2+ major outlets \u00b7 OFFICIAL = on the record "
           "\u00b7 REPORTED = one outlet \u00b7 CLAIM = one party\u2019s claim, unconfirmed "
           "\u00b7 FORECAST = scheduled",
           font=SANS(9), fill=INK, anchor="ma")
    d.text((512, y + 13),
           "Sources: AP, Reuters, BBC, CNN, AFP, KCNA, Xinhua, FIDE, NWS \u00b7 "
           "Wires read up to 11:45 UTC 26 Nov 2026 \u00b7 Drawn in code; no photograph.",
           font=SANS(9), fill=GREY, anchor="ma")


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_stats(d)
    for i, story in enumerate(LEADS):
        draw_lead(d, story, 16 + i * 336, 164, 320, 232)
    draw_regions(d)
    for i, story in enumerate(MIDS):
        row, col = divmod(i, 5)
        draw_mid(d, story, 16 + col * 200, 442 + row * 104, 192, 98)
    draw_utc(d)
    draw_map(d, 16, 700, 296, 164)
    draw_also(d, 328, 700, 680, 164)
    draw_date_check(d, 16, 872, 992, 106)
    draw_footer(d)
    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    size = os.path.getsize(out)
    print("wrote", out, img.size, size, "bytes")
    assert img.size == (1024, 1024)
    assert size <= 1048576, "entry.png over 1 MiB"


if __name__ == "__main__":
    main()
