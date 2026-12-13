# Draws the eight item cards for slice 08 (variant B of D7). Run with system Python + Pillow.
# Output: game/SourceArt/T_<Name>Card.png, 512x512, flat colors, same palette family as T_RadioCard.
import os

from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "SourceArt")
S = 4  # supersampling
W = 512 * S

BG = (62, 70, 68)
TABLE = (92, 72, 54)
TABLE_TOP = (122, 94, 66)
DARK = (28, 24, 22)


def px(v):
    return int(v * S)


def canvas(bg=BG, table=True):
    img = Image.new("RGB", (W, W), bg)
    d = ImageDraw.Draw(img)
    if table:
        d.rectangle([0, px(396), W, W], fill=TABLE)
        d.rectangle([0, px(396), W, px(404)], fill=TABLE_TOP)
    return img, d


def rect(d, x0, y0, x1, y1, fill, r=0, outline=None, width=0):
    box = [px(x0), px(y0), px(x1), px(y1)]
    if r:
        d.rounded_rectangle(box, radius=px(r), fill=fill, outline=outline, width=px(width) if width else 0)
    else:
        d.rectangle(box, fill=fill, outline=outline, width=px(width) if width else 0)


def ell(d, cx, cy, rx, ry, fill, outline=None, width=0):
    d.ellipse([px(cx - rx), px(cy - ry), px(cx + rx), px(cy + ry)], fill=fill, outline=outline,
              width=px(width) if width else 0)


def line(d, pts, fill, width):
    d.line([(px(x), px(y)) for x, y in pts], fill=fill, width=px(width), joint="curve")


def save(img, name):
    img = img.resize((512, 512), Image.LANCZOS)
    path = os.path.join(OUT, name)
    img.save(path)
    print("wrote", os.path.normpath(path))


def vhs():
    img, d = canvas()
    # wide cassette, big window, wide tape
    rect(d, 40, 190, 472, 392, (34, 34, 38), r=10)
    rect(d, 40, 190, 472, 392, None, r=10, outline=(70, 70, 76), width=3)
    rect(d, 70, 215, 442, 330, (22, 22, 26), r=8)
    rect(d, 92, 232, 420, 312, (70, 56, 40), r=6)  # wide brown tape inside window
    for cx in (170, 342):
        ell(d, cx, 272, 40, 40, (214, 208, 190))
        ell(d, cx, 272, 22, 22, (34, 34, 38))
        for k in range(6):
            import math
            a = k * math.pi / 3
            line(d, [(cx, 272), (cx + 22 * math.cos(a), 272 + 22 * math.sin(a))], (214, 208, 190), 4)
    rect(d, 120, 340, 392, 380, (200, 188, 150), r=4)  # label
    rect(d, 132, 352, 300, 358, (80, 60, 40))
    rect(d, 132, 364, 240, 368, (120, 100, 70))
    rect(d, 170, 392, 342, 396, (20, 20, 22))
    save(img, "T_VhsCard.png")


def tape():
    img, d = canvas()
    # narrow audio cassette, small window
    rect(d, 120, 215, 392, 392, (190, 186, 172), r=10)
    rect(d, 120, 215, 392, 392, None, r=10, outline=(110, 106, 94), width=3)
    rect(d, 150, 235, 362, 290, (58, 58, 62), r=6)
    rect(d, 214, 248, 298, 278, (30, 30, 34), r=4)  # small window
    ell(d, 234, 263, 9, 9, (200, 196, 180))
    ell(d, 278, 263, 9, 9, (200, 196, 180))
    rect(d, 150, 305, 362, 350, (214, 80, 60), r=4)
    rect(d, 165, 318, 300, 323, (250, 240, 220))
    rect(d, 165, 330, 250, 334, (250, 240, 220))
    rect(d, 190, 360, 322, 392, (150, 146, 134), r=4)
    for x in (214, 244, 268, 298):
        ell(d, x, 376, 5, 5, (60, 58, 52))
    save(img, "T_TapeCard.png")


def frame():
    img, d = canvas(table=False)
    # shelf
    rect(d, 0, 396, 512, 412, (92, 72, 54))
    rect(d, 0, 396, 512, 402, TABLE_TOP)
    # stand behind the frame
    d.polygon([(px(256), px(396)), (px(330), px(396)), (px(256), px(300))], fill=(60, 44, 30))
    # frame with photo of a person
    rect(d, 150, 110, 362, 396, (120, 86, 52), r=6)
    rect(d, 164, 124, 348, 382, (86, 60, 38), r=3)
    rect(d, 178, 138, 334, 368, (184, 196, 190))
    ell(d, 256, 220, 30, 34, (70, 74, 80))
    d.pieslice([px(206), px(250), px(306), px(380)], 180, 360, fill=(70, 74, 80))
    rect(d, 206, 315, 306, 368, (70, 74, 80))
    save(img, "T_FrameCard.png")


def phone():
    img, d = canvas()
    # push button phone with short antenna, no tuning scale
    rect(d, 150, 130, 362, 392, (46, 48, 56), r=22)
    rect(d, 238, 70, 258, 140, (30, 30, 34), r=6)  # short antenna
    ell(d, 248, 70, 12, 12, (30, 30, 34))
    rect(d, 178, 156, 334, 224, (150, 190, 160), r=6)  # small screen
    rect(d, 190, 170, 270, 178, (70, 100, 78))
    rect(d, 190, 188, 240, 194, (70, 100, 78))
    for row in range(4):
        for col in range(3):
            cx = 200 + col * 56
            cy = 252 + row * 34
            rect(d, cx - 20, cy - 12, cx + 20, cy + 12, (206, 206, 200), r=5)
            rect(d, cx - 8, cy - 2, cx + 8, cy + 2, (60, 60, 64))
    save(img, "T_PhoneCard.png")


def kettle():
    img, d = canvas()
    # body
    d.polygon([(px(150), px(392)), (px(362), px(392)), (px(340), px(210)), (px(172), px(210))], fill=(188, 190, 194))
    rect(d, 150, 376, 362, 396, (120, 122, 128), r=6)
    # lid with knob
    rect(d, 168, 190, 344, 218, (140, 142, 148), r=8)
    ell(d, 256, 180, 16, 14, (60, 60, 64))
    # spout
    d.polygon([(px(346), px(240)), (px(430), px(190)), (px(440), px(206)), (px(350), px(290))], fill=(168, 170, 176))
    # handle
    d.arc([px(100), px(210), px(190), px(360)], 90, 270, fill=(40, 40, 44), width=px(18))
    # power cord
    line(d, [(165, 380), (110, 400), (70, 430), (30, 440)], (30, 30, 34), 6)
    # highlight
    rect(d, 196, 240, 212, 360, (226, 228, 232), r=6)
    save(img, "T_KettleCard.png")


def mug():
    img, d = canvas()
    # no lid, no cord, open top
    rect(d, 160, 220, 340, 392, (200, 72, 60), r=18)
    ell(d, 250, 222, 90, 20, (60, 30, 24))
    ell(d, 250, 222, 82, 15, (92, 56, 36))
    d.arc([px(310), px(250), px(400), px(350)], 270, 90, fill=(200, 72, 60), width=px(20))
    rect(d, 190, 270, 204, 370, (232, 120, 104), r=6)
    save(img, "T_MugCard.png")


def mirror():
    img, d = canvas(table=False)
    rect(d, 0, 420, 512, 512, (60, 52, 46))
    rect(d, 0, 420, 512, 428, (90, 78, 66))
    # full-length empty mirror
    rect(d, 170, 20, 342, 420, (92, 64, 40), r=10)
    rect(d, 186, 36, 326, 404, (158, 180, 188))
    d.polygon([(px(186), px(36)), (px(250), px(36)), (px(186), px(180))], fill=(190, 208, 214))
    d.polygon([(px(326), px(404)), (px(326), px(300)), (px(240), px(404))], fill=(136, 158, 168))
    save(img, "T_MirrorCard.png")


def silhouette():
    img, d = canvas(bg=(30, 38, 52), table=False)
    # ground
    rect(d, 0, 400, 512, 512, (200, 210, 220))
    # lamp post and head, light cone
    rect(d, 380, 70, 392, 410, (70, 78, 84))
    rect(d, 330, 56, 400, 76, (240, 214, 120), r=6)
    d.polygon([(px(332), px(76)), (px(398), px(76)), (px(460), px(400)), (px(270), px(400))], fill=(54, 62, 78))
    # figure: head, torso, legs
    ell(d, 256, 190, 26, 30, (12, 12, 12))
    rect(d, 226, 216, 286, 320, (12, 12, 12), r=14)
    rect(d, 232, 310, 252, 410, (12, 12, 12))
    rect(d, 260, 310, 280, 410, (12, 12, 12))
    rect(d, 208, 224, 228, 310, (12, 12, 12), r=8)
    rect(d, 284, 224, 304, 310, (12, 12, 12), r=8)
    save(img, "T_SilhouetteCard.png")


if __name__ == "__main__":
    for fn in (vhs, tape, frame, phone, kettle, mug, mirror, silhouette):
        fn()
