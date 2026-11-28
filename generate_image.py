#!/usr/bin/env python3
"""World News in One Image - 27 November 2026 (make.fun entry).

A dotted world map on a deep-navy starfield. Six story cards ring the
map; a gold leader line runs from every card to a numbered pin placed
at the story's longitude and latitude. Each card header carries the
story's number badge with a Noto Color Emoji beside it.
Deterministic: the same bytes come out on every run.
"""

import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
CANVAS = 1024

# --- palette -------------------------------------------------------------
TOP = (7, 13, 33)
BOTTOM = (13, 26, 56)
CARD = (17, 32, 64)
CARD_EDGE = (52, 78, 128)
INK = (237, 242, 250)
SOFT = (168, 184, 214)
GOLD = (244, 183, 49)
DOT_SEA = (31, 52, 96)
DOT_LAND = (126, 178, 245)
WHITE = (255, 255, 255)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
EMOJI_FONT = Path("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")


def bold(size):
    return ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), size)


def plain(size):
    return ImageFont.truetype(str(FONT_DIR / "DejaVuSans.ttf"), size)


# --- the dotted map -------------------------------------------------------
# Land as column spans on a 96 x 40 grid (lon -180..180, lat 82..-58).
LAND = {
    0: [(10, 12), (34, 37), (58, 61), (76, 80)],
    1: [(8, 14), (30, 40), (54, 62), (70, 84)],
    2: [(5, 16), (27, 44), (50, 64), (66, 90)],
    3: [(4, 17), (25, 47), (49, 65), (65, 92)],
    4: [(3, 18), (23, 27), (29, 49), (50, 94)],
    5: [(3, 19), (24, 28), (31, 50), (52, 92)],
    6: [(4, 20), (26, 29), (33, 51), (55, 89)],
    7: [(5, 21), (35, 50), (56, 85)],
    8: [(6, 22), (36, 49), (57, 81), (84, 86)],
    9: [(7, 23), (37, 48), (58, 77), (84, 86)],
    10: [(8, 24), (38, 47), (57, 75), (84, 86)],
    11: [(8, 24), (39, 47), (57, 74), (85, 87)],
    12: [(9, 24), (40, 46), (56, 73), (85, 86)],
    13: [(10, 23), (44, 57), (59, 72)],
    14: [(11, 23), (44, 58), (61, 71)],
    15: [(12, 22), (45, 59), (63, 70), (74, 78)],
    16: [(13, 22), (45, 60), (64, 69), (74, 79)],
    17: [(15, 21), (46, 60), (65, 69), (75, 80)],
    18: [(17, 21), (46, 61), (66, 68), (76, 80)],
    19: [(19, 22), (47, 61), (77, 81)],
    20: [(21, 24), (47, 61), (78, 82)],
    21: [(22, 26), (48, 61), (79, 83)],
    22: [(22, 27), (48, 60), (76, 86)],
    23: [(23, 28), (49, 60), (78, 87)],
    24: [(23, 29), (49, 59)],
    25: [(24, 30), (50, 59), (77, 87)],
    26: [(24, 31), (50, 58), (78, 88)],
    27: [(25, 31), (51, 58), (79, 88)],
    28: [(25, 32), (51, 57), (80, 87)],
    29: [(26, 32), (52, 57), (81, 86)],
    30: [(26, 32), (52, 56)],
    31: [(27, 32), (53, 56)],
    32: [(27, 31)],
    33: [(28, 31), (92, 93)],
    34: [(28, 30), (92, 94)],
    35: [(28, 30), (93, 94)],
    36: [(29, 30)],
    37: [(29, 30)],
}

MAP_X, MAP_Y, MAP_W, MAP_H = 40, 348, 944, 456
LAT_TOP, LAT_BOT = 82.0, -58.0


def pin_xy(lon, lat):
    px = MAP_X + (lon + 180.0) / 360.0 * MAP_W
    py = MAP_Y + (LAT_TOP - lat) / (LAT_TOP - LAT_BOT) * MAP_H
    return px, py


# --- stories ---------------------------------------------------------------
STORIES = [
    {
        "num": 2, "slot": "top", "city": "OTTAWA, CANADA",
        "head": "Top court largely upholds Quebec's symbols ban",
        "sub": "Judges back most of the law barring religious symbols for public servants",
        "lon": -75.7, "lat": 45.4,
    },
    {
        "num": 3, "slot": "top", "city": "CARACAS, VENEZUELA",
        "head": "Venezuela to repeal ban on opposition figures",
        "sub": "The law that barred rivals from office is being scrapped, a month after Machado's return",
        "lon": -66.9, "lat": 10.5,
    },
    {
        "num": 1, "slot": "top", "city": "MADRID, SPAIN",
        "head": "Leaders make final pitches before Sunday's vote",
        "sub": "Prime Minister Pedro Sánchez is bidding to defy the polls",
        "lon": -3.7, "lat": 40.4,
    },
    {
        "num": 5, "slot": "top", "city": "TAIPEI, TAIWAN",
        "head": "China's threat looms over local elections",
        "sub": "Voters go to the polls today amid warnings of Beijing interference",
        "lon": 121.6, "lat": 25.0,
    },
    {
        "num": 4, "slot": "bottom", "city": "MALINDI, KENYA",
        "head": "Cult leader guilty over 123 more deaths",
        "sub": "Paul Mackenzie was jailed weeks ago for the mass murder of children",
        "lon": 40.0, "lat": -3.0,
    },
    {
        "num": 6, "slot": "bottom", "city": "WELLINGTON, NEW ZEALAND",
        "head": "Ruling coalition loses its majority",
        "sub": "PM Luxon now needs the Opportunity party's support to stay in power",
        "lon": 174.8, "lat": -41.3,
    },
]

# One Noto Color Emoji per story, keyed by story number.
EMOJI = {
    1: chr(0x1F5F3) + chr(0xFE0F),  # ballot box for the Spanish election
    2: chr(0x2696) + chr(0xFE0F),  # scales for the court ruling
    3: chr(0x1F4DC),  # scroll for the repealed law
    4: chr(0x1F56F) + chr(0xFE0F),  # candle for the cult victims
    5: chr(0x1F6E1) + chr(0xFE0F),  # shield for the China threat
    6: chr(0x1F3DB) + chr(0xFE0F),  # parliament building for the NZ result
}

TICKER = (
    "Tanker with 7,000t of diesel capsizes off Ibiza  ·  "
    "Kyiv offers Black Sea ceasefire  ·  "
    "Putin unveils hypersonic-armed nuclear sub"
)


def emoji_tile(text, px):
    font = ImageFont.truetype(str(EMOJI_FONT), 109)
    tile = Image.new("RGBA", (144, 144), (0, 0, 0, 0))
    ImageDraw.Draw(tile).text((8, 8), text, font=font, embedded_color=True)
    return tile.resize((px, px), Image.LANCZOS)


def wrap(draw, text, font, width):
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


TOP_Y, TOP_H = 132, 176
BOT_Y, BOT_H = 848, 112


def slot_x(num):
    tops = [s for s in STORIES if s["slot"] == "top"]
    bots = [s for s in STORIES if s["slot"] == "bottom"]
    order = tops if num in [s["num"] for s in tops] else bots
    idx = [s["num"] for s in order].index(num)
    if len(order) == 4:
        return 24 + idx * 247
    return 24 + idx * 494


def draw_card(draw, story, x, y, w, h):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=CARD, outline=CARD_EDGE, width=2)
    # number badge
    cx, cy = x + 24, y + 24
    draw.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=GOLD)
    label = str(story["num"])
    f = bold(14)
    tw = draw.textlength(label, font=f)
    draw.text((cx - tw / 2, cy - 8), label, font=f, fill=(16, 24, 48))
    # city, shrunk to fit beside badge and emoji
    city_size = 14
    while city_size > 10 and draw.textlength(story["city"], font=bold(city_size)) > w - 92:
        city_size -= 1
    draw.text((x + 82, y + 13), story["city"], font=bold(city_size), fill=GOLD)
    # headline
    head_font = bold(20)
    lines = wrap(draw, story["head"], head_font, w - 24)
    ly = y + 46
    for line in lines[:3]:
        draw.text((x + 12, ly), line, font=head_font, fill=INK)
        ly += 25
    # sub-line
    sub_font = plain(13)
    for line in wrap(draw, story["sub"], sub_font, w - 24)[:3]:
        draw.text((x + 12, ly + 2), line, font=sub_font, fill=SOFT)
        ly += 17


def render():
    img = Image.new("RGB", (CANVAS, CANVAS), TOP)
    draw = ImageDraw.Draw(img)
    # vertical gradient backdrop
    for yy in range(CANVAS):
        t = yy / CANVAS
        draw.line(
            [(0, yy), (CANVAS, yy)],
            fill=tuple(int(TOP[i] + (BOTTOM[i] - TOP[i]) * t) for i in range(3)),
        )
    # sparse deterministic stars
    rng = random.Random(20261127)
    for _ in range(130):
        sx, sy = rng.randrange(CANVAS), rng.randrange(CANVAS)
        r = rng.choice([1, 1, 1, 2])
        shade = rng.choice([(70, 92, 140), (96, 122, 178), (130, 156, 205)])
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=shade)
    draw = ImageDraw.Draw(img)

    # header
    kick = "FRIDAY · 27 NOVEMBER 2026"
    kf = bold(19)
    draw.text(((CANVAS - draw.textlength(kick, font=kf)) / 2, 26), kick, font=kf, fill=GOLD)
    title = "WORLD NEWS IN ONE IMAGE"
    tf = bold(47)
    draw.text(((CANVAS - draw.textlength(title, font=tf)) / 2, 52), title, font=tf, fill=WHITE)
    draw.rectangle([412, 112, 612, 115], fill=GOLD)
    draw.line([(24, 124), (1000, 124)], fill=CARD_EDGE, width=1)

    # dotted map inside a faint frame
    draw.rounded_rectangle([24, 326, 1000, 830], radius=12, outline=CARD_EDGE, width=2)
    cell_w, cell_h = MAP_W / 96, MAP_H / 40
    for row in range(40):
        spans = LAND.get(row, [])
        for col in range(96):
            cx = MAP_X + (col + 0.5) * cell_w
            cy = MAP_Y + (row + 0.5) * cell_h
            land = any(a <= col <= b for a, b in spans)
            r = 2.6 if land else 1.4
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=DOT_LAND if land else DOT_SEA)

    # cards, leader lines, pins
    for story in STORIES:
        w = 235 if story["slot"] == "top" else 482
        x = slot_x(story["num"])
        y = TOP_Y if story["slot"] == "top" else BOT_Y
        h = TOP_H if story["slot"] == "top" else BOT_H
        draw_card(draw, story, x, y, w, h)
        tile = emoji_tile(EMOJI[story["num"]], 36)
        img.paste(tile, (int(x + 38), int(y + 6)), tile)
        px, py = pin_xy(story["lon"], story["lat"])
        if story["slot"] == "top":
            ax, ay = x + w / 2, y + h
        else:
            ax, ay = x + w / 2, y
        draw.line([(ax, ay), (px, py)], fill=GOLD, width=2)
        draw.ellipse([px - 13, py - 13, px + 13, py + 13], fill=GOLD, outline=WHITE, width=2)
        f = bold(15)
        label = str(story["num"])
        tw = draw.textlength(label, font=f)
        draw.text((px - tw / 2, py - 9), label, font=f, fill=(16, 24, 48))

    # ticker + sources
    draw.text((24, 976), "ALSO TODAY", font=bold(17), fill=GOLD)
    draw.text((150, 977), TICKER, font=plain(13), fill=SOFT)
    src = "Sources: Reuters · AP · BBC · The Guardian · Al Jazeera"
    sf = plain(13)
    draw.text(((CANVAS - draw.textlength(src, font=sf)) / 2, 1002), src, font=sf, fill=(110, 130, 168))
    return img


def main():
    out = HERE / "image.png"
    render().save(out, optimize=True)
    print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
