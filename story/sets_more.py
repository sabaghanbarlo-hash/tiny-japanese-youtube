'''More rich rooms (shared by both channels): apartment (kitchen island + living room) and coffee_shop.

Plugs into sets.py (install() at the bottom of sets.py): adds places, spots, front layers and per-frame set pieces
(a swinging apartment door, a sliding glass shop door, espresso steam) without touching the engine.
'''
import math
import sets as S
from sets import R, P, E, Ln, _png, _lin, _rad, W, H
from PIL import Image

SCENES = {
    "apartment": dict(top=(239, 233, 218), bot=(226, 218, 196), floor=(201, 162, 114), table=(138, 167, 154), edge=(100, 130, 118)),
    "coffee_shop": dict(top=(168, 90, 63), bot=(150, 80, 56), floor=(110, 80, 56), table=(181, 125, 74), edge=(90, 60, 40)),
}
KEYWORDS = {
    "apartment": ["apartment", "my flat", "living room", "アパート", "マンション", "appartement"],
    "coffee_shop": ["coffee shop", "coffeehouse", "cafe interior", "café interior", "espresso", "barista", "コーヒーショップ"],
}
ALIASES = {
    "apartment": "apartment", "flat": "apartment", "living room": "apartment", "apartment kitchen": "apartment", "appartement": "apartment",
    "coffee shop": "coffee_shop", "coffee_shop": "coffee_shop", "coffeehouse": "coffee_shop", "cafe interior": "coffee_shop", "café interior": "coffee_shop",
}
LANDMARKS = {
    "apartment": {"entrance": 0.09, "door": 0.09, "kitchen left": 0.4, "island": 0.5, "kitchen right": 0.6, "fridge": 0.68, "window": 0.8, "sofa": 0.9},
    "coffee_shop": {"entrance": 0.09, "door": 0.09, "window": 0.25, "counter left": 0.39, "counter": 0.48, "counter right": 0.57, "table": 0.8, "corner": 0.93},
}
INDOOR_FRONT = {"apartment": (720, 1310), "coffee_shop": (700, 1300)}

MORE_DEFS = (S.COMMON_DEFS + _lin("awall", "#f0eadc", "#e0d7bf") + _lin("floorlt", "#d2ac7c", "#b58a58") + _lin("sage", "#9db8aa", "#7c9a8c") +
             _lin("steel", "#e6e9ee", "#aeb4be") + _lin("night2", "#2a3358", "#6a7ab0") + _lin("citysky", "#bcd4ee", "#f6efe6") +
             _lin("darkfloor", "#6e5238", "#4e3826") + _lin("tilew", "#f4f1ea", "#e2ddd0") + _lin("cwood", "#c28a52", "#a46f3e"))


def _brick(x, y, w, h, c="#a85a3f", mortar="#d9c3a5", bw=64, bh=24):
    o = R(x, y, w, h, c)
    for r in range(int(h // bh) + 1):
        yy = y + r * bh
        o += R(x, yy, w, 3, mortar, 0, 'opacity="0.55"')
        off = (bw / 2) if r % 2 else 0
        for k in range(int(w // bw) + 2):
            xx = x + k * bw - off
            if x <= xx <= x + w:
                o += R(xx, yy, 3, bh, mortar, 0, 'opacity="0.55"')
    return o


def _city(x0, y0, x1, y1):
    o = R(x0, y0, x1 - x0, y1 - y0, "url(#citysky)")
    xs = x0
    for i, (bw, bh, c) in enumerate(((50, 110, "#9fb0c8"), (40, 160, "#8fa2bd"), (60, 90, "#a9b8cf"), (36, 140, "#8fa2bd"), (56, 120, "#9fb0c8"), (46, 170, "#93a5bf"), (54, 100, "#a9b8cf"))):
        if xs + bw > x1:
            break
        o += R(xs, y1 - bh, bw, bh, c) + "".join(R(xs + 8 + (j % 2) * 20, y1 - bh + 14 + (j // 2) * 22, 10, 12, "#f3e7b8", 0, 'opacity="0.7"') for j in range(6))
        xs += bw + 6
    return o


# ------------------------------------------------------------------ APARTMENT
def _apt_back():
    o = "<defs>" + MORE_DEFS + "</defs>"
    o += R(0, 0, W, 780, "url(#awall)") + R(0, 0, W, 40, "#f8f4ea") + R(0, 40, W, 6, "#00000014") + R(0, 764, W, 16, "#fbf9f3") + R(0, 780, W, 4, "#00000018")
    # entrance door (closed leaf drawn here; the opening is drawn when it swings)
    o += R(44, 112, 316, 668, "#d9d2c3") + R(60, 128, 284, 640, "#b98655") + R(78, 150, 118, 250, "#a4713f", 6) + R(208, 150, 118, 250, "#a4713f", 6)
    o += R(78, 420, 118, 320, "#a4713f", 6) + R(208, 420, 118, 320, "#a4713f", 6) + E(310, 470, 12, 12, "#d9b062") + R(300, 462, 22, 6, "#d9b062", 3) + E(202, 200, 8, 8, "#2e2420")
    o += R(40, 774, 330, 14, "#bdb5a4")
    # coat hooks, coat, console table with lamp
    o += R(400, 250, 90, 10, "#6b4630", 4) + "".join(E(412 + k * 28, 270, 6, 6, "#b8903a") for k in range(3))
    o += f'<path d="M418 276 L452 276 L462 470 L408 470z" fill="#c8423f"/><path d="M440 276 q22 -2 24 24 L458 470 L448 470z" fill="#a8322f"/>' + R(468, 276, 14, 110, "#2f3b55", 6)
    o += R(380, 610, 230, 22, "#8a5c3c", 5) + R(392, 632, 8, 150, "#6b4630") + R(590, 632, 8, 150, "#6b4630") + R(400, 700, 190, 12, "#6b4630")
    o += E(430, 604, 24, 8, "#d9d2c3") + P([(500, 604), (516, 604), (512, 540), (504, 540)], "#6b4630") + P([(480, 540), (536, 540), (524, 500), (492, 500)], "#f4e7c8") + E(508, 480, 90, 90, "url(#lampg)")
    # kitchen back wall (behind the island)
    o += R(600, 150, 640, 190, "#cfd6cf", 0) + "".join(R(612 + k * 126, 160, 118, 170, "url(#sage)", 6, 'stroke="#6f8a7c" stroke-width="3"') + R(612 + k * 126 + 94 - (0 if k % 2 else 78), 240, 8, 40, "#d9d2c3", 3) for k in range(5))
    o += R(600, 336, 640, 12, "#00000022") + R(600, 348, 640, 252, "url(#tilew)")
    for r in range(11):
        o += Ln(600, 348 + r * 24, 1240, 348 + r * 24, "#c9c2b0", 2) + "".join(Ln(600 + (36 if r % 2 else 0) + k * 72, 348 + r * 24, 600 + (36 if r % 2 else 0) + k * 72, 372 + r * 24, "#c9c2b0", 2) for k in range(9))
    o += P([(850, 336), (1030, 336), (1000, 440), (880, 440)], "url(#steel)") + R(880, 440, 120, 14, "#aeb4be", 3)                        # hood
    o += R(600, 600, 640, 36, "url(#cwood)") + R(600, 636, 640, 150, "#e4ded0") + "".join(R(612 + k * 105, 648, 96, 126, "url(#sage)", 6, 'stroke="#6f8a7c" stroke-width="3"') + R(612 + k * 105 + 40, 656, 16, 8, "#d9d2c3", 3) for k in range(6))
    o += R(880, 592, 128, 12, "#2f2f35", 3) + "".join(E(910 + k * 66, 590, 22, 6, "#1a1a1f") for k in range(2))                                    # hob
    o += R(660, 590, 120, 12, "#b8bdc6", 4) + R(704, 560, 8, 32, "#b8bdc6", 3) + f'<path d="M708 560 q0 -22 26 -22" stroke="#b8bdc6" stroke-width="8" fill="none"/>'     # sink + tap
    o += R(1100, 540, 30, 52, "#d9a35a", 4) + "".join(Ln(1106 + k * 8, 540, 1103 + k * 11, 500, "#6b4630", 4) for k in range(3)) + R(1150, 570, 70, 22, "#8a5c3c", 4)    # utensil jar + board
    # fridge
    o += R(1250, 190, 150, 594, "url(#steel)", 14) + Ln(1250, 450, 1400, 450, "#8f96a2", 5) + R(1264, 300, 10, 120, "#7d8491", 5) + R(1264, 470, 10, 120, "#7d8491", 5)
    o += R(1300, 330, 54, 40, "#f4e7c8", 3) + R(1306, 336, 42, 6, "#c8423f") + R(1340, 500, 46, 46, "#9fd0e8", 3)
    # window with curtains and plant, skyline
    o += R(1450, 170, 270, 400, "#d9d2c3") + R(1466, 186, 238, 368, "url(#citysky)") + _city(1466, 186, 1704, 554)
    o += Ln(1585, 186, 1585, 554, "#d9d2c3", 8) + R(1440, 558, 290, 18, "#bdb5a4", 5)
    o += f'<path d="M1430 160 L1500 160 Q1520 360 1470 590 L1430 590z" fill="#c9684c"/><path d="M1740 160 L1670 160 Q1650 360 1700 590 L1740 590z" fill="#c9684c"/>' + R(1420, 150, 330, 12, "#6b4630", 5)
    o += R(1480, 528, 50, 32, "#c8956a", 5) + "".join(Ln(1505, 528, 1490 + k * 14, 480 - (k % 2) * 20, "#5d8a4c", 5) for k in range(4)) + E(1494, 478, 14, 10, "#6aa05a") + E(1520, 470, 14, 10, "#5d8a4c")
    # sofa, frames, floor lamp
    o += R(1780, 200, 110, 140, "#6b4630", 4) + R(1790, 210, 90, 120, "#f1e4c4") + P([(1790, 330), (1830, 270), (1860, 300), (1880, 280), (1880, 330)], "#8fa6c0") + E(1850, 244, 14, 14, "#e0a24c")
    o += R(1760, 380, 70, 90, "#6b4630", 4) + R(1768, 388, 54, 74, "#d6e2d0")
    o += R(1740, 566, 180, 214, "#d19a3c", 28) + R(1760, 590, 140, 130, "#e0ae52", 20) + R(1740, 716, 180, 64, "#c28a30", 16) + R(1760, 706, 60, 40, "#a9322f", 12) + R(1840, 700, 56, 40, "#2f3b55", 12)
    o += P([(1800, 730), (1900, 730), (1900, 770), (1790, 770)], "#8fa6c0", 'opacity="0.85"')
    o += R(1716, 360, 10, 420, "#3a3434") + P([(1690, 360), (1752, 360), (1740, 300), (1702, 300)], "#f4e7c8") + E(1721, 320, 70, 70, "url(#lampg)") + R(1696, 776, 50, 8, "#3a3434", 4)
    # floor, rug, shadow
    o += S._floor_planks(778, base="url(#floorlt)", line="#8a6a45") + R(1380, 880, 520, 150, "#6f8aa8", 16) + R(1396, 894, 488, 122, "#8aa3be", 10)
    for k in range(9):
        o += R(1420 + k * 52, 910, 26, 70, "#dfe8f2", 4, 'opacity="0.6"')
    o += E(1000, 800, 520, 22, "#00000028")
    return _png(o)


def _apt_front():
    o = "<defs>" + MORE_DEFS + "</defs>"
    x0, x1 = INDOOR_FRONT["apartment"]
    top = 650
    o += E((x0 + x1) / 2, 914, (x1 - x0) / 2 + 40, 26, "#00000040")
    o += R(x0 - 24, top - 8, x1 - x0 + 48, 38, "url(#cwood)", 8) + R(x0 - 24, top - 8, x1 - x0 + 48, 8, "#e2b886", 6)
    o += R(x0, top + 30, x1 - x0, 232, "url(#sage)") + "".join(R(x0 + 18 + k * ((x1 - x0) / 5), top + 52, (x1 - x0) / 5 - 36, 176, "#00000012", 8, 'stroke="#6f8a7c" stroke-width="3"') for k in range(5))
    o += R(x0, top + 262, x1 - x0, 14, "#4f6458")
    # on the island: fruit bowl, laptop (back), mug, cutting board with veg, small plant
    o += E(790, 640, 62, 12, "#d9d2c3") + f'<path d="M730 636 q60 52 120 0z" fill="#d9d2c3" stroke="#bdb5a4" stroke-width="3"/>' + E(770, 626, 17, 17, "#e0526a") + E(800, 620, 17, 17, "#f2a04a") + E(826, 628, 16, 16, "#9ac46a") + E(792, 608, 15, 15, "#e0526a")
    o += P([(930, 646), (1090, 646), (1074, 560), (946, 560)], "#c9ced8") + R(940, 640, 160, 10, "#aab0bf", 3) + E(1010, 604, 10, 10, "#8f96a2")
    o += R(1130, 606, 40, 44, "#f4eedc", 8) + R(1166, 616, 16, 20, "none", 6, 'stroke="#f4eedc" stroke-width="6"') + Ln(1140, 596, 1136, 580, "#ffffff55", 4)
    o += R(1190, 628, 100, 20, "#c28a52", 5) + E(1220, 626, 16, 8, "#d94c4c") + E(1252, 626, 14, 8, "#7bb36b") + R(1268, 618, 18, 10, "#f2c04a", 3)
    return _png(o)


# ------------------------------------------------------------------ COFFEE SHOP
def _cafe_back():
    o = "<defs>" + MORE_DEFS + "</defs>"
    o += _brick(0, 0, W, 566) + R(0, 0, W, 60, "#3a2a22") + R(0, 60, W, 8, "#00000033")
    o += R(0, 560, W, 224, "#4a3326") + "".join(R(k, 590, 200, 150, "none", 6, 'stroke="#6b4a36" stroke-width="5"') for k in range(20, W, 240)) + R(0, 548, W, 16, "#6b4a36")
    # glass door (left)
    o += R(44, 112, 316, 668, "#2b2b30") + R(60, 128, 284, 640, "#cfe3f1") + R(60, 128, 284, 640, "url(#citysky)", 0, 'opacity="0.9"') + _city(60, 360, 344, 700)
    o += Ln(202, 128, 202, 768, "#2b2b30", 8) + "".join(Ln(60, y, 344, y, "#2b2b30", 5) for y in (360, 560)) + R(60, 690, 284, 78, "#2b2b30")
    o += R(130, 400, 144, 80, "#f1e0bd", 14, 'stroke="#b8903a" stroke-width="4"') + E(202, 440, 22, 22, "none", 'stroke="#a46f3e" stroke-width="6"') + R(190, 458, 24, 6, "#a46f3e", 3)
    o += R(40, 774, 330, 16, "#1b1b1f") + R(60, 802, 260, 56, "#5a3a22", 8) + R(70, 810, 240, 40, "#6b4630", 6)
    # window
    o += R(410, 170, 290, 350, "#2b2b30") + R(426, 186, 258, 318, "url(#citysky)") + _city(426, 300, 684, 504) + Ln(555, 186, 555, 504, "#2b2b30", 7) + Ln(426, 340, 684, 340, "#2b2b30", 7) + R(400, 516, 310, 18, "#6b4a36", 5)
    o += E(480, 500, 20, 16, "#c8956a") + "".join(Ln(480, 490, 470 + k * 10, 462, "#5d8a4c", 4) for k in range(4))
    # chalkboard menu + shelves behind the counter
    o += R(770, 90, 470, 150, "#6b4630", 8) + R(782, 102, 446, 126, "#26382f", 4)
    for yy, ww in ((130, 160), (160, 220), (190, 120)):
        o += Ln(800, yy, 800 + ww, yy, "#f1ece0", 6, 'opacity="0.85"') + Ln(1000, yy, 1000 + ww * 0.6, yy, "#f1ece0", 4, 'opacity="0.6"')
    o += R(1130, 114, 70, 56, "none", 14, 'stroke="#f1ece0" stroke-width="5" opacity="0.8"') + R(1200, 130, 14, 24, "none", 7, 'stroke="#f1ece0" stroke-width="4" opacity="0.8"')
    for y in (300, 400, 500):
        o += R(780, y, 450, 12, "#8a5c3c", 3) + R(780, y + 12, 450, 8, "#00000030")
        for k in range(7):
            cx = 810 + k * 62
            o += (R(cx - 18, y - 36, 36, 36, "#f4eedc", 8) + R(cx + 14, y - 28, 14, 18, "none", 7, 'stroke="#f4eedc" stroke-width="5"')) if (k + (y // 100)) % 2 else (R(cx - 20, y - 54, 40, 54, "#d9a572", 8, 'opacity="0.95"') + R(cx - 22, y - 60, 44, 10, "#3a2a22", 4) + E(cx, y - 24, 8, 8, "#6b4630"))
    # pendant lights
    for px in (800, 1010, 1220, 1620):
        o += Ln(px, 0, px, 150, "#2b2b30", 3) + P([(px - 44, 220), (px + 44, 220), (px + 20, 150), (px - 20, 150)], "#2b2b30") + R(px - 44, 218, 88, 8, "#f4e7c8") + E(px, 270, 100, 100, "url(#lampg)")
    # seating area (right)
    for tx in (1480, 1740):
        o += R(tx - 6, 740, 12, 44, "#2b2b30") + E(tx, 720, 76, 20, "#b57d4a") + R(tx - 76, 716, 152, 10, "#8a5c3c", 4) + E(tx, 788, 40, 8, "#2b2b30")
        o += R(tx - 20, 690, 40, 28, "#f4eedc", 6) + R(tx + 12, 698, 12, 14, "none", 6, 'stroke="#f4eedc" stroke-width="4"')
        for sx in (-110, 110):
            o += R(tx + sx - 28, 610, 56, 10, "#6b4630", 4) + Ln(tx + sx - 26, 620, tx + sx - 30, 786, "#6b4630", 7) + Ln(tx + sx + 26, 620, tx + sx + 30, 786, "#6b4630", 7) + R(tx + sx - 32, 716, 64, 12, "#8a5c3c", 5)
    o += R(1840, 640, 70, 110, "#c8956a", 8) + "".join(Ln(1875, 640, 1850 + k * 14, 560 - (k % 2) * 40, "#5d8a4c", 8) for k in range(5)) + E(1856, 556, 22, 16, "#6aa05a") + E(1892, 540, 22, 16, "#5d8a4c")
    o += R(1420, 220, 120, 150, "#2b2b30", 4) + R(1430, 230, 100, 130, "#f1e4c4") + E(1480, 280, 24, 24, "#e0a24c") + P([(1430, 360), (1470, 310), (1500, 340), (1530, 300), (1530, 360)], "#8fa6c0")
    o += R(1620, 250, 220, 120, "#2b2b30", 4) + R(1630, 260, 200, 100, "#d6e2d0") + E(1700, 310, 30, 30, "#c8423f") + R(1740, 290, 70, 12, "#6b4630", 3) + R(1740, 316, 50, 12, "#6b4630", 3)
    o += S._floor_planks(778, base="url(#darkfloor)", line="#2f2016")
    o += E(1000, 800, 520, 22, "#00000040")
    return _png(o)


def _cafe_front():
    o = "<defs>" + MORE_DEFS + "</defs>"
    x0, x1 = INDOOR_FRONT["coffee_shop"]
    top = 640
    o += E((x0 + x1) / 2, 914, (x1 - x0) / 2 + 40, 26, "#00000050")
    o += R(x0 - 22, top - 8, x1 - x0 + 44, 36, "url(#cwood)", 8) + R(x0 - 22, top - 8, x1 - x0 + 44, 8, "#e2b886", 6)
    o += R(x0, top + 28, x1 - x0, 234, "url(#tilew)")
    for r in range(10):
        o += Ln(x0, top + 28 + r * 24, x1, top + 28 + r * 24, "#c9c2b0", 2) + "".join(Ln(x0 + (30 if r % 2 else 0) + k * 60, top + 28 + r * 24, x0 + (30 if r % 2 else 0) + k * 60, top + 52 + r * 24, "#c9c2b0", 2) for k in range(11))
    o += R(x0, top + 262, x1 - x0, 14, "#3a2a22") + R(x0 + 40, top + 150, x1 - x0 - 80, 14, "#a46f3e", 4)
    # espresso machine (tall, overlaps the person behind), grinder, pastry case, register, cups, tip jar
    o += R(730, 500, 190, 138, "url(#steel)", 16) + R(730, 500, 190, 22, "#8f96a2", 10) + R(750, 538, 36, 44, "#3a3434", 6) + R(824, 538, 36, 44, "#3a3434", 6) + R(742, 608, 166, 10, "#6b6b74", 4)
    o += E(768, 588, 10, 10, "#c8423f") + E(842, 588, 10, 10, "#7bb36b") + R(878, 530, 10, 70, "#8f96a2", 4) + R(960, 560, 56, 78, "#2f2f35", 8) + R(970, 520, 36, 46, "#cfd5de", 8, 'opacity="0.85"')
    o += R(1060, 596, 150, 44, "#dff0f5", 8, 'opacity="0.55" stroke="#b8903a" stroke-width="3"') + f'<path d="M1070 596 Q1135 540 1200 596z" fill="#dff0f5" opacity="0.6" stroke="#b8903a" stroke-width="3"/>'
    o += E(1100, 626, 18, 10, "#e0a24c") + E(1136, 628, 18, 10, "#e0a24c") + E(1174, 626, 16, 10, "#d9a572") + R(1226, 556, 66, 84, "#d8d4cc", 8) + R(1234, 520, 50, 40, "#3a4a5a", 5) + R(1240, 526, 38, 24, "#9fd0e8", 3)
    o += "".join(R(930 + k * 3, 626 - k * 10, 30, 12, "#f4eedc", 4) for k in range(3)) + R(1010, 606, 34, 34, "#d9eef5", 6, 'opacity="0.8"') + R(1016, 626, 22, 10, "#6b4630", 3)
    return _png(o)


BUILD = {"apartment": lambda: (_apt_back(), _apt_front()), "coffee_shop": lambda: (_cafe_back(), _cafe_front())}
OUTDOOR_NEW = set()


# ------------------------------------------------------------------ set pieces
def _swing_door(Rr, fr, scene, tt, seg):
    k = S.door_k(Rr.B["stage"], tt)
    if k <= 0.001:
        return
    x, y, w, h = 60, 128, 284, 640
    opening = S._layer(("apt_open",), lambda: _png("<defs>" + MORE_DEFS + "</defs>" + R(0, 0, w, h, "#cfc8b8") + R(0, 0, w, 90, "#bdb5a4") + R(30, 120, w - 60, h - 120, "#a79f8d") + R(w / 2 - 40, 60, 80, 20, "#fff4c4", 6) + R(0, 560, w, 80, "#8a8272"), w, h))
    leaf = S._layer(("apt_leaf",), lambda: _png("<defs>" + MORE_DEFS + "</defs>" + R(0, 0, w, h, "#b98655") + R(18, 22, 118, 250, "#a4713f", 6) + R(148, 22, 118, 250, "#a4713f", 6) + R(18, 292, 118, 320, "#a4713f", 6) + R(148, 292, 118, 320, "#a4713f", 6) + E(250, 340, 12, 12, "#d9b062"), w, h))
    og = S._graded(scene, "apt_open", opening, seg, tt); lg = S._graded(scene, "apt_leaf", leaf, seg, tt)
    fr.paste(og, (x, y), og)
    lw = max(14, int(w * (1 - 0.86 * k)))
    sq = lg.resize((lw, h - int(60 * k)), Image.BILINEAR)
    fr.paste(sq, (x, y + int(30 * k)), sq)


def _slide_door(Rr, fr, scene, tt, seg):
    k = S.door_k(Rr.B["stage"], tt)
    if k <= 0.001:
        return
    x, y, w, h = 60, 128, 284, 640
    opening = S._layer(("cafe_open",), lambda: _png("<defs>" + MORE_DEFS + "</defs>" + R(0, 0, w, h, "url(#citysky)") + _city(0, 300, w, 600) + R(0, 560, w, 80, "#c9c2b0"), w, h))
    pw = 142
    panel = S._layer(("cafe_panel",), lambda: _png("<defs>" + MORE_DEFS + "</defs>" + R(0, 0, pw, h, "#cfe3f1", 0, 'opacity="0.55"') + R(0, 0, 8, h, "#2b2b30") + R(pw - 8, 0, 8, h, "#2b2b30") + "".join(Ln(0, yy, pw, yy, "#2b2b30", 5) for yy in (4, 232, 432, 636)) + R(0, 560, pw, 80, "#2b2b30"), pw, h))
    og = S._graded(scene, "cafe_open", opening, seg, tt); pg = S._graded(scene, "cafe_panel", panel, seg, tt)
    fr.paste(og, (x, y), og); fr.paste(pg, (x, y), pg); fr.paste(pg, (int(x + pw - k * pw), y), pg)


def _steam(fr, tt):
    from PIL import ImageDraw
    d = ImageDraw.Draw(fr, "RGBA")
    for i in range(7):
        ph = (tt * 0.55 + i / 7.0) % 1.0
        x = 876 + 12 * math.sin(tt * 2 + i * 1.7) + ph * 8
        y = 520 - ph * 130
        r = 8 + ph * 18
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, int(110 * (1 - ph))))


DYN = {
    "apartment": lambda Rr, fr, tt, seg: _swing_door(Rr, fr, "apartment", tt, seg),
    "coffee_shop": lambda Rr, fr, tt, seg: (_slide_door(Rr, fr, "coffee_shop", tt, seg), _steam(fr, tt)),
}


def install():
    S.SCENES.update(SCENES); S.KEYWORDS.update(KEYWORDS); S.ALIASES.update(ALIASES); S.LANDMARKS.update(LANDMARKS)
    S.INDOOR_FRONT.update(INDOOR_FRONT); S.BUILD.update(BUILD)
    old = S.dynamic

    def dynamic(Rr, fr, scene, tt, seg):
        if scene in DYN:
            DYN[scene](Rr, fr, tt, seg)
        else:
            old(Rr, fr, scene, tt, seg)
    S.dynamic = dynamic
