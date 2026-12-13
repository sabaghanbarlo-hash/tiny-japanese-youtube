'''Four more rooms (shared by both channels): japan_street (town street, bus stop, cars), market (a stall to stand behind), city_park, clinic (reception hall).

Plugs into sets.py after sets_more3.py. Outdoors (japan_street, market, city_park) there is no door; the clinic has a sliding door.
Animated pieces: a car driving past (japan_street: "> a car arrives" / "> the car leaves"), drifting clouds and bobbing ducks (city_park), bunting that sways (market).
'''
import math
import sets as S
import sets_more as M
import sets_more2 as M2
import sets_more3 as M3
from sets import R, P, E, Ln, _png, _lin, W, H
from PIL import Image, ImageDraw

SCENES = {
    "japan_street": dict(top=(188, 211, 238), bot=(238, 241, 246), floor=(207, 198, 184), table=(190, 180, 166), edge=(150, 140, 128)),
    "market": dict(top=(190, 214, 238), bot=(236, 232, 220), floor=(196, 186, 168), table=(190, 150, 100), edge=(150, 110, 70)),
    "city_park": dict(top=(176, 214, 244), bot=(150, 200, 120), floor=(110, 168, 84), table=(150, 110, 70), edge=(100, 70, 40)),
    "clinic": dict(top=(236, 246, 246), bot=(214, 232, 232), floor=(222, 232, 234), table=(70, 150, 150), edge=(40, 100, 100)),
}
KEYWORDS = {
    "japan_street": ["japanese street", "town street", "まち", "machi", "bus stop shelter"],
    "market": ["market stall", "farmers market", "いちば", "marché"],
    "city_park": ["city park", "こうえん", "parc"],
    "clinic": ["clinic", "doctor's office", "waiting room", "びょういん", "cabinet médical"],
}
ALIASES = {
    "japan_street": "japan_street", "japanese street": "japan_street", "town street": "japan_street", "japan town": "japan_street",
    "market": "market", "market stall": "market", "farmers market": "market", "marché": "market",
    "city_park": "city_park", "city park": "city_park", "park view": "city_park", "parc": "city_park",
    "clinic": "clinic", "doctor's office": "clinic", "waiting room": "clinic", "reception hall": "clinic",
}
LANDMARKS = {
    "japan_street": {"shop": 0.2, "vending machine": 0.2, "road": 0.5, "crosswalk": 0.3, "bus stop": 0.85, "tree": 0.07},
    "market": {"left": 0.15, "stall left": 0.4, "stall": 0.5, "stall right": 0.58, "right": 0.85},
    "city_park": {"bench": 0.22, "path": 0.5, "pond": 0.75, "tree": 0.9, "flowers": 0.1},
    "clinic": {"entrance": 0.09, "reception left": 0.4, "reception": 0.5, "reception right": 0.58, "chairs": 0.82, "plant": 0.94},
}
INDOOR_FRONT = {"market": (650, 1270), "clinic": (700, 1300)}
OUTDOOR_NEW = {"japan_street", "market", "city_park"}
D = M3.D + _lin("lawn", "#8fcf6a", "#5aa24a") + _lin("pondw", "#8fd0e8", "#4a9ac0") + _lin("teal", "#3a9a9a", "#2a7a7a") + _lin("tiles", "#e6eef0", "#d0dde0") + _lin("cobble", "#cfc7b6", "#b3aa96") + _lin("tile_roof", "#5a6579", "#3f4859")


def _cities(y0, y1):
    return "".join(M._city(x, y0, x + 420, y1) for x in range(-40, W, 400))


# ------------------------------------------------------------------ JAPAN STREET
def _shop_building(x0, x1, y_top, wall, roof, sign, i):
    o = R(x0, y_top, x1 - x0, 650 - y_top, wall) + R(x0, 650 - 6, x1 - x0, 6, "#00000022")
    o += P([(x0 - 24, y_top + 10), (x1 + 24, y_top + 10), (x1 - 6, y_top - 64), (x0 + 6, y_top - 64)], "url(#tile_roof)") + R(x0 - 24, y_top + 6, x1 - x0 + 48, 10, "#2f3646") + R(x0 - 24, y_top + 16, x1 - x0 + 48, 6, "#00000022")
    for k in range(int((x1 - x0) // 96)):
        wx = x0 + 28 + k * 96
        if wx + 64 < x1 - 10:
            o += R(wx, y_top + 50, 64, 70, "#4b3a2e") + R(wx + 6, y_top + 56, 52, 58, "#8fa6c0") + Ln(wx + 32, y_top + 56, wx + 32, y_top + 114, "#4b3a2e", 4) + R(wx - 6, y_top + 118, 76, 8, "#6b5a4a", 3)
    o += R(x0 + 16, 520, x1 - x0 - 32, 130, "#3b2f26") + R(x0 + 26, 530, x1 - x0 - 52, 110, "#ffe6a8") + "".join(Ln(x0 + 26 + k * ((x1 - x0 - 52) / 3), 530, x0 + 26 + k * ((x1 - x0 - 52) / 3), 640, "#3b2f26", 5) for k in (1, 2))
    o += R(x0 + 30, 470, x1 - x0 - 60, 44, sign, 6) + R(x0 + 44, 484, (x1 - x0 - 88) * 0.55, 10, "#ffffffcc", 4) + R(x0 + 44, 500, (x1 - x0 - 88) * 0.3, 8, "#ffffffaa", 3)
    if i % 2 == 0:
        o += "".join(R(x0 + 50 + k * 40, 530, 32, 74, ("#1f2f5a", "#c8423f")[k % 2], 3) for k in range(3))
    o += E(x0 + 40, 600, 12, 16, "#c8423f") + E(x1 - 40, 600, 12, 16, "#c8423f")
    return o


def _japan_street():
    o = "<defs>" + D + "</defs>"
    o += R(0, 0, W, 560, "url(#citysky)") + P([(0, 420), (260, 300), (520, 400), (900, 280), (1300, 410), (1620, 310), (1920, 420), (1920, 560), (0, 560)], "#b5c4d8", 'opacity="0.75"')
    o += _cities(400, 560)
    for i, (x0, x1, yt, wall, sign) in enumerate(((-20, 350, 330, "#efe4cc", "#3f6fb6"), (350, 740, 300, "#e6d9bd", "#c8423f"), (740, 1120, 340, "#f1e8d4", "#5d8a4c"), (1120, 1520, 310, "#e9dcc3", "#e0a24c"), (1520, 1940, 350, "#efe4cc", "#8a6aa8"))):
        o += _shop_building(x0, x1, yt, wall, "url(#tile_roof)", sign, i)
    o += R(360, 560, 70, 100, "#c8423f", 6) + R(368, 568, 54, 40, "#f4f1ea", 3) + "".join(E(376 + (k % 3) * 18, 628 + (k // 3) * 0, 6, 6, ("#f2c04a", "#3f6fb6", "#7bb36b")[k % 3]) for k in range(3))
    for px in (700, 1500):                                                              # utility poles with wires
        o += R(px - 7, 200, 14, 520, "#6b5a4a") + R(px - 70, 240, 140, 8, "#6b5a4a") + R(px - 50, 280, 100, 6, "#6b5a4a") + "".join(E(px + k, 240, 6, 6, "#e8e4d8") for k in (-60, -20, 20, 60))
    for k in (-60, -20, 20, 60):
        o += f'<path d="M{700 + k} 240 Q{1100 + k} 300 {1500 + k} 240" fill="none" stroke="#2b2b30" stroke-width="3"/>'
    o += R(0, 650, W, 54, "url(#pave)") + R(0, 700, W, 8, "#9a927f") + R(0, 708, W, 82, "url(#road)") + "".join(R(60 + k * 260, 744, 130, 8, "#e8e4d8", 2) for k in range(8)) + R(0, 790, W, 12, "#9a927f")
    o += R(0, 802, W, 278, "url(#pave)") + "".join(Ln(0, yy, W, yy, "#8f8776", 2, 'opacity="0.45"') for yy in (840, 890, 960, 1050)) + "".join(Ln(960 + (x - 960) * 0.1, 802, x, 1080, "#8f8776", 2, 'opacity="0.35"') for x in range(-1600, 3600, 150))
    for k in range(9):
        o += P([(520 + k * 40, 708), (550 + k * 40, 708), (542 + k * 46, 790), (506 + k * 46, 790)], "#efeae0")
    # bus stop shelter at the right
    o += R(1600, 440, 300, 14, "#6a707a", 4) + R(1600, 454, 8, 250, "#6a707a") + R(1892, 454, 8, 250, "#6a707a") + R(1608, 454, 284, 190, "#cfe3f1", 0, 'opacity="0.45"') + R(1640, 620, 220, 14, "#8a5c3c", 4) + R(1650, 634, 8, 66, "#6a707a") + R(1842, 634, 8, 66, "#6a707a")
    o += R(1520, 330, 10, 380, "#6a707a") + E(1525, 330, 46, 46, "#3f6fb6") + E(1525, 330, 36, 36, "#ffffff") + R(1509, 318, 32, 8, "#3f6fb6", 3) + R(1509, 334, 32, 8, "#3f6fb6", 3)
    o += E(1000, 690, 30, 30, "none", 'stroke="#2b2b30" stroke-width="5"') + E(1070, 690, 30, 30, "none", 'stroke="#2b2b30" stroke-width="5"') + P([(1000, 690), (1030, 650), (1070, 690)], "none", 'stroke="#c8423f" stroke-width="5"') + Ln(1030, 650, 1040, 640, "#2b2b30", 5)
    o += R(80, 440, 28, 360, "#6b4630") + E(60, 380, 130, 100, "#f4a6bd") + E(150, 360, 110, 90, "#f8c4d4") + E(100, 310, 100, 70, "#f4a6bd") + E(40, 450, 70, 50, "#f8c4d4")
    return _png(o)


def _side_car():
    o = ("<defs>" + _lin("bd", "#e0526a", "#b83a52") + "</defs>" + f'<path d="M20 120 Q20 92 56 88 L100 40 Q112 24 140 24 L270 24 Q298 24 318 52 L360 90 Q404 96 404 124 L404 146 L20 146z" fill="url(#bd)"/>' +
         f'<path d="M112 46 L134 40 L206 40 L206 88 L88 88z" fill="#a9c4dc"/><path d="M222 40 L270 40 Q290 42 304 66 L316 88 L222 88z" fill="#a9c4dc"/>' + R(212, 40, 8, 48, "#b83a52") + E(380, 112, 14, 11, "#fff4c4") + R(18, 104, 12, 16, "#f2c04a", 3) +
         E(100, 148, 34, 34, "#1b1f2c") + E(100, 148, 16, 16, "#cfd5de") + E(322, 148, 34, 34, "#1b1f2c") + E(322, 148, 16, 16, "#cfd5de"))
    return _png(o, 420, 190)


def _japan_dyn(Rr, fr, tt, seg):
    vis, kind, u = S.car_pose(Rr.B["stage"], tt)
    if vis:
        x = -260 + u * 1360 if kind == "arrive" else 1100 + u * 1400
        img = S._layer("jcar", _side_car); g = S._graded("japan_street", "jcar", img, seg, tt)
        sh = Image.new("RGBA", (440, 30), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((0, 4, 440, 26), fill=(30, 30, 40, 90))
        fr.paste(sh, (int(x - 220), 758), sh); fr.paste(g, (int(x - 210), 786), g)


# ------------------------------------------------------------------ MARKET
def _crate(x, y, w, fill, items):
    o = R(x, y, w, 46, "#b57d4a", 4) + R(x, y + 14, w, 6, "#8a5c3c") + R(x, y + 32, w, 6, "#8a5c3c")
    n = int(w // 26)
    for k in range(n):
        o += E(x + 16 + k * 26, y - 4 - (k % 2) * 8, 14, 14, items[k % len(items)])
    return o


def _market_back():
    o = "<defs>" + D + "</defs>"
    o += R(0, 0, W, 600, "url(#citysky)") + _cities(380, 600) + "".join(S.pine(x, 640, 0.9, "#4f7a48", "#6aa05a")[:0] for x in (100,))
    for tx in (140, 1790):
        o += R(tx - 16, 380, 32, 300, "#6b4630") + E(tx, 330, 130, 110, "#6aa05a") + E(tx - 70, 390, 90, 70, "#5d8a4c") + E(tx + 80, 370, 90, 70, "#7aa968")
    o += R(0, 640, W, 440, "url(#cobble)") + "".join(Ln(0, y, W, y, "#9a927f", 2, 'opacity="0.5"') for y in (700, 770, 850, 950, 1060))
    for x in range(-1600, 3600, 120):
        o += Ln(960 + (x - 960) * 0.1, 640, x, 1080, "#9a927f", 2, 'opacity="0.35"')
    for sx, c1 in ((220, "#3f6fb6"), (1560, "#5d8a4c")):                                  # far stalls
        o += R(sx, 470, 260, 150, "#efe4cc") + "".join(P([(sx + k * 52, 470), (sx + 52 + k * 52, 470), (sx + 52 + k * 52, 510), (sx + k * 52, 510)], c1 if k % 2 == 0 else "#f8ecd2") for k in range(5)) + R(sx + 10, 560, 240, 60, "#b57d4a") + "".join(E(sx + 30 + k * 30, 556, 12, 12, ("#e0526a", "#f2c04a", "#7bb36b")[k % 3]) for k in range(8))
    # main stall: posts, back cloth, awning, shelves, bunting
    o += R(620, 250, 22, 560, "#6b4630") + R(1278, 250, 22, 560, "#6b4630") + R(650, 330, 620, 380, "#f4ecd6") + R(650, 330, 620, 14, "#00000018")
    for r in range(3):
        o += R(670, 400 + r * 92, 580, 10, "#8a5c3c", 3) + "".join(R(680 + k * 66, 400 + r * 92 - 52, 50, 52, ("#c8423f", "#f2c04a", "#7bb36b", "#e0a24c", "#8a6aa8", "#3f6fb6", "#d9a572", "#e0526a")[(k + r) % 8], 8) + R(684 + k * 66, 400 + r * 92 - 42, 42, 8, "#ffffff66", 3) for k in range(8))
    for k in range(13):
        c = "#c8423f" if k % 2 == 0 else "#f8ecd2"
        o += P([(610 + k * 53, 230), (663 + k * 53, 230), (663 + k * 53, 330), (610 + k * 53, 330)], c) + f'<path d="M{610 + k * 53} 330 q26.5 34 53 0z" fill="{c}"/>'
    o += R(600, 214, 720, 24, "#6b4630", 6) + R(900, 360, 120, 70, "#26382f", 4) + R(906, 366, 108, 58, "#26382f") + Ln(918, 386, 990, 386, "#f1ece0", 5) + Ln(918, 406, 970, 406, "#f1ece0", 5)
    o += E(960, 790, 560, 26, "#00000030")
    return _png(o)


def _market_front():
    o = "<defs>" + D + "</defs>"
    x0, x1 = INDOOR_FRONT["market"]
    top = 660
    o += E((x0 + x1) / 2, 920, (x1 - x0) / 2 + 40, 28, "#00000040")
    o += R(x0 - 10, top - 8, x1 - x0 + 20, 34, "#c28a52", 8) + R(x0 - 10, top - 8, x1 - x0 + 20, 8, "#e2b886", 6)
    for k in range(int((x1 - x0) // 62) + 1):
        c = "#c8423f" if k % 2 == 0 else "#f8ecd2"
        o += P([(x0 + k * 62, top + 24), (x0 + 62 + k * 62, top + 24), (x0 + 62 + k * 62, top + 230), (x0 + k * 62, top + 230)], c, 'opacity="0.98"')
    o += R(x0, top + 24, x1 - x0, 8, "#00000030") + R(x0, top + 228, x1 - x0, 12, "#00000030")
    fruit = (("#e0526a", "#e0526a", "#9ac46a"), ("#f2a04a", "#f2c04a"), ("#c8423f", "#e0526a"), ("#7bb36b", "#5d8a4c"))
    for k, xx in enumerate((x0 + 20, x0 + 175, x0 + 330, x0 + 485)):
        o += _crate(xx, top - 38, 130, "#b57d4a", fruit[k])
    o += R(x1 - 150, top - 110, 8, 100, "#8f96a2") + R(x1 - 190, top - 120, 90, 8, "#8f96a2", 3) + E(x1 - 190, top - 70, 28, 8, "#d8d4cc") + E(x1 - 100, top - 70, 28, 8, "#d8d4cc")
    o += R(x0 + 270, top - 100, 56, 62, "#f4e7c8", 4) + R(x0 + 276, top - 90, 44, 8, "#c8423f") + R(x0 + 390, top - 90, 50, 52, "#d9a572", 4)
    return _png(o)


def _market_dyn(Rr, fr, tt, seg):
    d = ImageDraw.Draw(fr, "RGBA")
    for k in range(14):                                                                                   # bunting flags sway
        x = 610 + k * 50 + 4 * math.sin(tt * 2.2 + k)
        y = 196 + 10 * math.sin(k * 0.9) + 2 * math.sin(tt * 3 + k)
        d.polygon([(x, y), (x + 34, y), (x + 17, y + 38)], fill=(("#e0526a", "#f2c04a", "#3f6fb6", "#7bb36b")[k % 4]))


# ------------------------------------------------------------------ CITY PARK
def _bush(x, y, s=1.0):
    return E(x, y, 60 * s, 40 * s, "#4f9a48") + E(x - 40 * s, y + 8 * s, 40 * s, 30 * s, "#5aa84e") + E(x + 44 * s, y + 6 * s, 42 * s, 30 * s, "#4a8a42") + "".join(E(x - 30 * s + k * 22 * s, y - 8 * s + (k % 2) * 14 * s, 6 * s, 6 * s, ("#e0526a", "#f2c04a", "#ffffff")[k % 3]) for k in range(4))


def _park_back():
    o = "<defs>" + D + "</defs>"
    o += R(0, 0, W, 640, "url(#citysky)") + P([(0, 420), (300, 330), (640, 410), (1000, 320), (1400, 400), (1700, 340), (1920, 410), (1920, 640), (0, 640)], "#b5c4d8", 'opacity="0.6"')
    o += P([(0, 500), (400, 420), (900, 500), (1500, 430), (1920, 500), (1920, 640), (0, 640)], "#8fc07a")
    o += R(0, 560, W, 520, "url(#lawn)") + "".join(R(0, 600 + k * 60, W, 30, "#ffffff10") for k in range(9))
    o += E(1380, 690, 380, 70, "url(#pondw)") + E(1380, 686, 360, 58, "#a9dcee", 'opacity="0.6"') + "".join(E(1250 + k * 70, 700 + (k % 2) * 14, 18, 7, "#4f9a48") for k in range(4)) + "".join(Ln(1030 + k * 14, 700, 1034 + k * 14, 650 - (k % 3) * 8, "#4f8a3c", 4) for k in range(5))
    o += P([(860, 560), (1000, 560), (1200, 1080), (300, 1080)], "#e6d3a8") + P([(900, 560), (960, 560), (1010, 1080), (700, 1080)], "#efe0b8", 'opacity="0.5"')
    for tx, s in ((150, 1.0), (1790, 1.05)):
        o += R(tx - 28, 330, 56, 480, "#6b4630") + E(tx, 270, 190 * s, 150 * s, "#4f9a48") + E(tx - 110, 340, 120 * s, 90 * s, "#5aa84e") + E(tx + 120, 330, 130 * s, 100 * s, "#4a8a42") + E(tx - 30, 230, 130 * s, 90 * s, "#6ab85a")
    for tx in (520, 660, 1150):
        o += R(tx - 10, 520, 20, 120, "#6b4630") + E(tx, 480, 70, 80, "#5aa84e") + E(tx - 30, 520, 40, 40, "#4a8a42")
    o += R(250, 680, 280, 14, "#8a5c3c", 4) + R(250, 650, 280, 10, "#8a5c3c", 4) + R(250, 620, 280, 10, "#8a5c3c", 4) + R(262, 694, 12, 80, "#4a4f58") + R(506, 694, 12, 80, "#4a4f58") + R(250, 650, 8, 50, "#4a4f58") + R(522, 650, 8, 50, "#4a4f58")
    o += R(580, 420, 10, 350, "#3a3434") + E(585, 410, 24, 30, "#fff0c0", 'stroke="#3a3434" stroke-width="5"')
    o += R(60, 740, 130, 10, "#8a5c3c", 3) + "".join(R(70 + k * 24, 700, 10, 56, "#8a5c3c", 2) for k in range(5))
    o += "".join(_bush(x, 790, 0.9) for x in (700, 1000, 1700)) + "".join(E(40 + k * 90, 840 + (k % 3) * 30, 9, 9, ("#e0526a", "#f2c04a", "#ffffff", "#8a6aa8")[k % 4]) for k in range(20))
    return _png(o)


def _park_front():
    o = "<defs>" + D + "</defs>"
    o += R(0, 990, 360, 90, "#4a8a42", 30) + _bush(100, 1010, 1.4) + _bush(300, 1040, 1.1) + R(1560, 990, 360, 90, "#4a8a42", 30) + _bush(1700, 1015, 1.4) + _bush(1860, 1040, 1.1)
    return _png(o)


def _park_dyn(Rr, fr, tt, seg):
    d = ImageDraw.Draw(fr, "RGBA")
    for k, (y, s) in enumerate(((120, 1.0), (220, 0.7), (90, 0.8))):                                      # drifting clouds
        x = (tt * (10 + 4 * k) + k * 700) % 2500 - 300
        for dx, dy, rx in ((0, 0, 90), (70, -26, 70), (-70, -10, 60), (140, 8, 60)):
            d.ellipse((x + dx * s - rx * s, y + dy * s - 34 * s, x + dx * s + rx * s, y + dy * s + 34 * s), fill=(255, 255, 255, 215))
    for k, bx in enumerate((1240, 1420)):                                                                 # ducks
        x = bx + 40 * math.sin(tt * 0.5 + k * 2); y = 694 + 4 * math.sin(tt * 3 + k)
        d.ellipse((x - 26, y - 12, x + 26, y + 12), fill=(250, 250, 250, 255)); d.ellipse((x + 14, y - 28, x + 34, y - 8), fill=(250, 250, 250, 255)); d.polygon([(x + 32, y - 20), (x + 46, y - 16), (x + 32, y - 13)], fill=(242, 160, 40, 255))


# ------------------------------------------------------------------ CLINIC
def _clinic_back():
    o = "<defs>" + D + "</defs>"
    o += R(0, 0, W, 780, "#eef6f6") + R(0, 0, W, 64, "#ffffff") + "".join(R(k, 24, 320, 14, "#fffbe6") for k in (140, 600, 1060, 1500)) + R(0, 540, W, 244, "url(#teal)") + R(0, 532, W, 12, "#ffffff")
    o += M3._entrance("#2b2f36")
    o += R(790, 150, 360, 70, "url(#teal)", 8) + R(940, 160, 60, 50, "#ffffff", 6) + R(962, 164, 16, 42, "#3a9a9a") + R(948, 178, 44, 16, "#3a9a9a")
    o += R(420, 200, 220, 280, "#f4fbfb", 6, 'stroke="#3a9a9a" stroke-width="6"') + E(530, 290, 36, 36, "#f4c8b8") + R(500, 326, 60, 100, "#cfe3f1", 8) + "".join(Ln(440, 440 + k * 10, 620, 440 + k * 10, "#3a9a9a", 3) for k in range(3))
    o += E(780, 120, 44, 44, "#3a9a9a") + E(780, 120, 36, 36, "#fffdf6") + Ln(780, 120, 780, 94, "#2e2420", 4) + Ln(780, 120, 800, 130, "#2e2420", 4)
    o += R(740, 260, 480, 300, "#dfe9ee", 6) + "".join(R(754, 276 + r * 90, 452, 8, "#8f96a2") + "".join(R(760 + k * 30, 276 + r * 90 - 70, 22, 70, ("#3f6fb6", "#e0526a", "#f2c04a", "#7bb36b", "#8a6aa8")[(k + r) % 5], 3) for k in range(15)) for r in range(3))
    for k in range(5):
        o += R(1400 + k * 100, 600, 80, 60, "#3f6fb6", 14) + R(1400 + k * 100, 650, 80, 90, "#2d559a", 12) + R(1408 + k * 100, 744, 8, 40, "#6a707a") + R(1464 + k * 100, 744, 8, 40, "#6a707a")
    o += R(1410, 480, 440, 14, "#8a5c3c", 4) + R(1440, 494, 8, 80, "#6a707a") + R(1810, 494, 8, 80, "#6a707a") + R(1470, 466, 70, 14, "#c8423f", 3) + R(1560, 468, 60, 12, "#3f6fb6", 3)
    o += R(1430, 180, 120, 160, "#6b4630", 4) + R(1440, 190, 100, 140, "#d6e2d0") + E(1490, 240, 20, 20, "#e0a24c") + R(1640, 200, 200, 120, "#6b4630", 4) + R(1650, 210, 180, 100, "#f1e4c4") + "".join(Ln(1664, 232 + r * 24, 1664 + (130, 100, 150)[r], 232 + r * 24, "#3a9a9a", 6) for r in range(3))
    o += R(1880, 560, 60, 220, "#e0f0f7", 8) + R(1888, 520, 44, 44, "#9fd0e8", 20, 'opacity="0.7"')
    o += R(1300, 640, 90, 150, "#c8956a", 10) + "".join(Ln(1345, 640, 1318 + k * 18, 520 - (k % 2) * 50, "#5d8a4c", 8) for k in range(5)) + E(1330, 520, 30, 20, "#6aa05a") + E(1380, 500, 30, 22, "#5d8a4c")
    o += S._floor_planks(778, base="url(#tiles)", line="#a9bfc4") + E(1000, 800, 520, 22, "#00000028")
    return _png(o)


def _clinic_front():
    o = "<defs>" + D + "</defs>"
    x0, x1 = INDOOR_FRONT["clinic"]
    top = 650
    o += E((x0 + x1) / 2, 914, (x1 - x0) / 2 + 40, 26, "#00000040")
    o += R(x0 - 22, top - 10, x1 - x0 + 44, 36, "#ffffff", 8) + R(x0 - 22, top + 14, x1 - x0 + 44, 8, "url(#teal)", 4)
    o += R(x0, top + 26, x1 - x0, 236, "url(#teal)") + R(x0 + 24, top + 54, x1 - x0 - 48, 10, "#ffffff", 3) + R(x0 + 60, top + 96, 130, 110, "#ffffff22", 10, 'stroke="#ffffff66" stroke-width="3"') + R(x0 + 112, top + 120, 26, 62, "#ffffffaa", 3) + R(x0 + 94, top + 138, 62, 26, "#ffffffaa", 3)
    o += R(x0, top + 262, x1 - x0, 14, "#1f5a5a")
    o += R(x0 + 40, top - 150, 190, 130, "#d9dde6", 10) + R(x0 + 48, top - 142, 174, 114, "#c5cad6", 6) + R(x0 + 112, top - 22, 40, 12, "#aab0bf") + R(x0 + 86, top - 14, 94, 8, "#9aa1b2", 3)
    o += R(x0 + 300, top - 44, 80, 36, "#272326", 6) + R(x0 + 308, top - 56, 64, 14, "#3a3438", 6) + R(x0 + 420, top - 66, 28, 56, "#9fd0e8", 8) + R(x0 + 426, top - 80, 16, 16, "#3a9a9a", 4) + R(x0 + 480, top - 30, 70, 22, "#f4e7c8", 3) + R(x1 - 120, top - 50, 60, 42, "#ffffff", 6) + R(x1 - 112, top - 42, 44, 8, "#9fd0e8", 3)
    return _png(o)


def _clinic_dyn(Rr, fr, tt, seg):
    M3._glass_door(Rr, fr, "clinic", tt, seg)


BUILD = {"japan_street": lambda: (_japan_street(), _png("")), "market": lambda: (_market_back(), _market_front()),
         "city_park": lambda: (_park_back(), _park_front()), "clinic": lambda: (_clinic_back(), _clinic_front())}
DYN = {"japan_street": _japan_dyn, "market": _market_dyn, "city_park": _park_dyn, "clinic": _clinic_dyn}


def install():
    S.SCENES.update(SCENES); S.KEYWORDS.update(KEYWORDS); S.ALIASES.update(ALIASES); S.LANDMARKS.update(LANDMARKS)
    S.INDOOR_FRONT.update(INDOOR_FRONT); S.BUILD.update(BUILD); S.OUTDOOR_NEW.update(OUTDOOR_NEW)
    old = S.dynamic

    def dynamic(Rr, fr, scene, tt, seg):
        if scene in DYN:
            DYN[scene](Rr, fr, tt, seg)
        else:
            old(Rr, fr, scene, tt, seg)
    S.dynamic = dynamic
