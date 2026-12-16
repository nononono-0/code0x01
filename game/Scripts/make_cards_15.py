# Variant B cards for the ten ids added in slice 15. Does not redraw the nine from slice 08.
import math
import os

from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "SourceArt")
S = 4
W = 512 * S
BG = (62, 70, 68)
TABLE = (92, 72, 54)
TABLE_TOP = (122, 94, 66)
WALL = (74, 70, 66)


def px(v):
    return int(v * S)


def canvas(wall=False):
    img = Image.new("RGB", (W, W), WALL if wall else BG)
    d = ImageDraw.Draw(img)
    if not wall:
        d.rectangle([0, px(396), W, W], fill=TABLE)
        d.rectangle([0, px(396), W, px(404)], fill=TABLE_TOP)
    return img, d


def rect(d, x0, y0, x1, y1, fill, r=0):
    box = [px(x0), px(y0), px(x1), px(y1)]
    if r:
        d.rounded_rectangle(box, radius=px(r), fill=fill)
    else:
        d.rectangle(box, fill=fill)


def ell(d, cx, cy, rx, ry, fill):
    d.ellipse([px(cx - rx), px(cy - ry), px(cx + rx), px(cy + ry)], fill=fill)


def save(img, name):
    img = img.resize((512, 512), Image.LANCZOS)
    path = os.path.join(OUT, name)
    img.save(path)
    print("wrote", os.path.normpath(path))


def clock():
    img, d = canvas(wall=True)
    ell(d, 256, 250, 150, 150, (214, 206, 186))
    ell(d, 256, 250, 132, 132, (246, 242, 228))
    d.line([(px(256), px(250)), (px(256), px(150))], fill=(40, 36, 32), width=px(8))
    d.line([(px(256), px(250)), (px(340), px(280))], fill=(40, 36, 32), width=px(6))
    ell(d, 256, 250, 8, 8, (160, 40, 36))
    save(img, "T_ClockCard.png")


def calendar():
    img, d = canvas(wall=True)
    rect(d, 140, 70, 372, 430, (232, 226, 210), 6)
    rect(d, 140, 70, 372, 130, (176, 64, 58), 6)
    rect(d, 140, 110, 372, 130, (176, 64, 58))
    for row in range(5):
        for col in range(7):
            rect(d, 158 + col * 28, 150 + row * 48, 178 + col * 28, 186 + row * 48, (90, 96, 100))
    save(img, "T_CalendarCard.png")


def cds():
    img, d = canvas()
    colors = ((40, 90, 160), (180, 50, 70), (40, 140, 110))
    for index, color in enumerate(colors):
        y = 250 + index * 28
        ell(d, 256, y, 130, 36, color)
        ell(d, 256, y, 28, 10, (230, 226, 210))
        ell(d, 256, y, 8, 4, (30, 30, 34))
    save(img, "T_CdsCard.png")


def cactus():
    img, d = canvas()
    rect(d, 200, 300, 312, 396, (150, 86, 62), 8)
    ell(d, 256, 250, 46, 90, (70, 130, 72))
    ell(d, 190, 230, 28, 50, (62, 118, 64))
    ell(d, 322, 240, 28, 46, (62, 118, 64))
    for cx, cy in ((240, 190), (270, 210), (200, 220), (330, 230)):
        ell(d, cx, cy, 4, 4, (230, 230, 210))
    save(img, "T_CactusCard.png")


def panel():
    img, d = canvas(wall=True)
    rect(d, 150, 70, 362, 440, (138, 134, 128), 4)
    rect(d, 172, 96, 340, 414, (62, 52, 44), 2)
    d.polygon(
        [(px(x), px(y)) for x, y in ((280, 120), (190, 250), (250, 250), (210, 390), (310, 210), (250, 210))],
        fill=(240, 208, 96),
    )
    save(img, "T_PanelCard.png")


def alarm():
    img, d = canvas()
    ell(d, 180, 210, 70, 70, (190, 70, 60))
    ell(d, 332, 210, 70, 70, (190, 70, 60))
    ell(d, 256, 280, 90, 80, (210, 80, 68))
    ell(d, 256, 280, 60, 50, (240, 230, 210))
    d.line([(px(256), px(280)), (px(290), px(250))], fill=(40, 30, 28), width=px(6))
    rect(d, 210, 360, 302, 396, (90, 50, 46), 6)
    save(img, "T_AlarmCard.png")


def poster():
    img, d = canvas(wall=True)
    rows = (
        "BBBBBBBBBBBB",
        "BBBBBYYBBBBB",
        "BBBYYYYYBBBB",
        "BBBBBYYBBBBW",
        "BBBBBBBBBBBB",
        "BBBBBBBBBBBB",
        "BBBBBBGGGGBB",
        "BBBGGGGGGGGB",
        "BBGGGGGGGGGG",
        "BBBBBBGGGBBB",
        "BBKKKKKKKKBB",
        "BBKWWKKWWKBB",
        "BBKWWKKWWKBB",
        "BBKKKKKKKKBB",
        "BBKKKKKKKKBB",
        "GGGGGGGGGGGG",
    )
    color = {
        "B": (58, 110, 165),
        "Y": (240, 208, 96),
        "W": (228, 220, 200),
        "G": (62, 107, 58),
        "K": (62, 52, 44),
    }
    rect(d, 150, 60, 362, 452, (26, 28, 34))
    cell = 16
    left, top = 166, 78
    for row, line in enumerate(rows):
        for col, mark in enumerate(line):
            rect(d, left + col * cell, top + row * cell, left + (col + 1) * cell - 1, top + (row + 1) * cell - 1, color[mark])
    save(img, "T_PosterCard.png")


def books():
    img, d = canvas()
    spines = ((150, 70, 90), (50, 90, 140), (170, 140, 60), (90, 70, 120))
    x = 140
    for color in spines:
        rect(d, x, 160, x + 52, 396, color, 3)
        rect(d, x + 8, 180, x + 44, 190, (240, 230, 210))
        x += 60
    save(img, "T_BooksCard.png")


def ficus():
    img, d = canvas()
    rect(d, 210, 310, 302, 396, (140, 90, 60), 10)
    ell(d, 256, 250, 70, 50, (40, 110, 60))
    ell(d, 190, 220, 55, 36, (46, 120, 64))
    ell(d, 320, 210, 55, 36, (46, 120, 64))
    ell(d, 256, 180, 48, 34, (54, 130, 70))
    save(img, "T_FicusCard.png")


def meter():
    img, d = canvas(wall=True)
    rect(d, 170, 70, 342, 450, (138, 134, 128), 6)
    ell(d, 256, 200, 78, 78, (26, 28, 34))
    ell(d, 256, 200, 62, 62, (236, 230, 214))
    for index in range(8):
        angle = index * math.pi / 4.0
        x0 = 256 + int(46 * math.sin(angle))
        y0 = 200 - int(46 * math.cos(angle))
        x1 = 256 + int(58 * math.sin(angle))
        y1 = 200 - int(58 * math.cos(angle))
        d.line([(px(x0), px(y0)), (px(x1), px(y1))], fill=(26, 28, 34), width=px(4))
    d.line([(px(256), px(200)), (px(292), px(150))], fill=(26, 28, 34), width=px(6))
    ell(d, 256, 330, 28, 34, (46, 127, 191))
    rect(d, 244, 292, 268, 320, (46, 127, 191))
    save(img, "T_MeterCard.png")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for draw in (clock, calendar, cds, cactus, panel, alarm, poster, books, ficus, meter):
        draw()
