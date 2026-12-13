'''Three everyday rooms (shared by both channels): shop (convenience store / supermarket counter), restaurant (counter + tables, kitchen window) and station (ticket hall).

Plugs into sets.py after sets_more2.py. Each has a FRONT counter (stand behind it = staff), a sliding glass/wood door ("> the door opens")
and small animated pieces (kitchen steam in the restaurant).
'''
import math
import sets as S
import sets_more as M
import sets_more2 as M2
from sets import R, P, E, Ln, _png, _lin, W, H
from PIL import ImageDraw

SCENES = {
    "shop": dict(top=(244, 241, 234), bot=(226, 224, 216), floor=(214, 216, 220), table=(63, 111, 182), edge=(40, 70, 120)),
    "restaurant": dict(top=(214, 170, 120), bot=(190, 140, 96), floor=(140, 100, 66), table=(110, 70, 44), edge=(80, 50, 30)),
    "station": dict(top=(214, 222, 234), bot=(190, 200, 214), floor=(190, 194, 200), table=(40, 58, 96), edge=(30, 40, 70)),
}
KEYWORDS = {
    "shop": ["convenience store", "supermarket", "pharmacy", "clothes shop", "コンビニ", "スーパー", "épicerie", "supermarché"],
    "restaurant": ["ramen shop", "noodle shop", "bistro", "ラーメンや", "restaurant interior"],
    "station": ["ticket hall", "train station", "えき", "gare", "ticket office"],
}
ALIASES = {
    "shop": "shop", "convenience store": "shop", "supermarket": "shop", "pharmacy": "shop", "clothes shop": "shop", "grocery": "shop", "épicerie": "shop",
    "restaurant": "restaurant", "ramen shop": "restaurant", "noodle shop": "restaurant", "bistro": "restaurant", "restaurant interior": "restaurant",
    "station": "station", "train station": "station", "ticket hall": "station", "ticket office": "station", "gare": "station",
}
LANDMARKS = {
    "shop": {"entrance": 0.09, "aisle": 0.25, "counter left": 0.4, "counter": 0.5, "counter right": 0.58, "cooler": 0.8, "end": 0.93},
    "restaurant": {"entrance": 0.09, "table left": 0.25, "counter left": 0.4, "counter": 0.5, "counter right": 0.58, "table": 0.8, "corner": 0.93},
    "station": {"entrance": 0.09, "ticket machine": 0.25, "window left": 0.4, "window": 0.5, "window right": 0.58, "gate": 0.8, "bench": 0.93},
}
INDOOR_FRONT = {"shop": (740, 1240), "restaurant": (700, 1300), "station": (700, 1300)}
D = M2.DEFS + _lin("floorg", "#dfe1e5", "#c4c8ce") + _lin("navy", "#34508a", "#243a6a") + _lin("stone", "#d3d6dc", "#b3b8c1") + _lin("fridge", "#e9f4fa", "#c6dfec") + _lin("rwood", "#b57d4a", "#8a5a30") + _lin("rwall", "#e0b684", "#c99560")


def _door(fill_open, fill_panel_extra=""):
    return None


def _entrance(frame="#2b2b30"):
    '''Glass entrance door (closed) in the left corner, same spot as the other rooms.'''
    o = R(44, 112, 316, 668, frame) + R(60, 128, 284, 640, "url(#citysky)") + M._city(60, 360, 344, 700)
    o += Ln(202, 128, 202, 768, frame, 8) + "".join(Ln(60, y, 344, y, frame, 5) for y in (360, 560)) + R(60, 690, 284, 78, frame)
    o += R(40, 774, 330, 14, "#1b1b1f") + R(60, 802, 260, 56, "#5a6270", 8) + R(70, 810, 240, 40, "#6a7280", 6)
    return o


def _rows(x, y, w, n, colors, hmin=34, hmax=62, gap=4):
    '''A shelf row of products (bottles / boxes) standing on y.'''
    o = ""
    bw = (w - gap * (n - 1)) / n
    for k in range(n):
        h = hmin + (k * 17) % (hmax - hmin)
        o += R(x + k * (bw + gap), y - h, bw, h, colors[k % len(colors)], 4) + R(x + k * (bw + gap) + 4, y - h + 6, bw - 8, 8, "#ffffff55", 3)
    return o


COLS = ("#e0526a", "#f2c04a", "#3f6fb6", "#7bb36b", "#e0a24c", "#8a6aa8", "#f4f1ea", "#d9a572")


# ------------------------------------------------------------------ SHOP
def _shop_back():
    o = "<defs>" + D + "</defs>"
    o += R(0, 0, W, 780, "#f4f1ea") + R(0, 0, W, 70, "#ffffff") + "".join(R(k, 24, 300, 14, "#fffbe6") for k in (120, 560, 1000, 1440)) + R(0, 70, W, 8, "#00000014")
    o += R(0, 560, W, 224, "url(#navy)") + R(0, 552, W, 12, "#ffffff")
    o += _entrance()
    for sx in (410, 1260):                                     # shelving units
        w = 300 if sx == 410 else 320
        o += R(sx, 190, w, 470, "#aab0bf", 6) + R(sx + 8, 198, w - 16, 454, "#e7e9ee", 4)
        for lv in range(4):
            yy = 290 + lv * 108
            o += R(sx + 8, yy, w - 16, 8, "#8f96a2") + _rows(sx + 20, yy, w - 40, 6, COLS[lv:] + COLS[:lv])
    o += R(780, 190, 440, 330, "#d8dce3", 6) + "".join(R(792, 202 + r * 106, 416, 8, "#8f96a2") + _rows(802, 202 + r * 106 + 4, 396, 9, COLS[r * 2:] + COLS[:r * 2], 30, 52, 3) for r in range(3))
    for k, (x, c) in enumerate(((430, "#e0526a"), (760, "#f2c04a"), (1240, "#3f6fb6"), (1560, "#7bb36b"))):
        o += Ln(x + 60, 78, x + 60, 120, "#8f96a2", 3) + R(x, 120, 120, 56, c, 6) + R(x + 12, 134, 96, 10, "#ffffffcc", 4) + R(x + 12, 152, 60, 8, "#ffffffaa", 3)
    o += R(1640, 220, 250, 440, "#aab0bf", 8) + R(1650, 230, 230, 420, "url(#fridge)", 6) + "".join(Ln(1650 + k * 77, 230, 1650 + k * 77, 650, "#aab0bf", 5) for k in (1, 2))
    for lv in range(3):
        o += R(1654, 330 + lv * 104, 222, 6, "#aab0bf") + _rows(1662, 330 + lv * 104, 206, 6, ("#e0526a", "#f2c04a", "#3f6fb6", "#7bb36b", "#ffffff", "#e0a24c"), 48, 80, 4)
    o += R(1640, 660, 250, 24, "#6a7280", 4)
    o += S._floor_planks(778, base="url(#floorg)", line="#9aa1ab") + "".join(R(k, 790, 4, 290, "#ffffff55") for k in range(0, W, 240))
    o += E(1000, 800, 520, 22, "#00000030")
    return _png(o)


def _shop_front():
    o = "<defs>" + D + "</defs>"
    x0, x1 = INDOOR_FRONT["shop"]
    top = 654
    o += E((x0 + x1) / 2, 912, (x1 - x0) / 2 + 40, 26, "#00000040")
    o += R(x0 - 20, top - 10, x1 - x0 + 40, 34, "#f4f1ea", 8) + R(x0 - 20, top + 16, x1 - x0 + 40, 8, "#3f6fb6", 4)
    o += R(x0, top + 24, x1 - x0, 238, "url(#navy)") + R(x0 + 14, top + 46, x1 - x0 - 28, 8, "#ffffff", 3) + "".join(R(x0 + 24 + k * 56, top + 150, 44, 54, COLS[k % 8], 8) for k in range(int((x1 - x0 - 40) // 56)))
    o += R(x0, top + 262, x1 - x0, 14, "#1f2f55")
    o += R(x0 + 330, top - 120, 130, 110, "#d8d4cc", 8) + R(x0 + 340, top - 170, 110, 56, "#3a4a5a", 6) + R(x0 + 348, top - 162, 94, 40, "#9fd0e8", 4) + R(x0 + 346, top - 60, 98, 10, "#aaa59a", 3) + "".join(R(x0 + 352 + k * 30, top - 44, 24, 22, ("#e0526a", "#7bb36b", "#f2c04a")[k], 3) for k in range(3))
    o += R(x0 + 30, top - 50, 100, 46, "#c8423f", 6) + "".join(E(x0 + 52 + k * 24, top - 54, 12, 12, ("#f2c04a", "#7bb36b", "#e0526a", "#f4f1ea")[k]) for k in range(4))
    o += R(x0 + 160, top - 90, 20, 82, "#e0f0f7", 8, 'opacity="0.9"') + R(x0 + 166, top - 100, 8, 14, "#3f6fb6", 3) + R(x0 + 200, top - 54, 80, 46, "#e0a24c", 6) + R(x0 + 206, top - 62, 68, 12, "#f4f1ea", 4)
    return _png(o)


# ------------------------------------------------------------------ RESTAURANT
def _rest_back():
    o = "<defs>" + D + "</defs>"
    o += R(0, 0, W, 780, "url(#rwall)") + R(0, 0, W, 64, "#4b2f1c") + R(0, 64, W, 8, "#00000030")
    o += "".join(R(k, 72, 4, 480, "#00000012") for k in range(0, W, 96)) + R(0, 540, W, 244, "#6b4630") + "".join(R(k, 560, 4, 200, "#00000020") for k in range(0, W, 64)) + R(0, 530, W, 14, "#4b2f1c")
    o += R(44, 112, 316, 668, "#4b2f1c") + R(60, 128, 284, 640, "#b98655") + R(84, 160, 236, 260, "#e8dcc0") + "".join(Ln(84 + k * 59, 160, 84 + k * 59, 420, "#b98655", 5) for k in (1, 2, 3)) + Ln(84, 290, 320, 290, "#b98655", 5)
    o += R(84, 450, 236, 290, "#a4713f", 6) + R(290, 520, 10, 90, "#d9d2c3", 4) + R(40, 774, 330, 14, "#3b2314")
    o += R(400, 190, 270, 190, "#3b2a20", 8) + R(412, 202, 246, 166, "#26382f", 4) + "".join(Ln(430, 232 + r * 36, 430 + (170, 120, 200, 90)[r], 232 + r * 36, "#f1ece0", 6, 'opacity="0.85"') for r in range(4))
    o += R(420, 400, 230, 90, "#f4e7c8", 6, 'stroke="#6b4630" stroke-width="4"') + "".join(Ln(436, 420 + r * 22, 436 + (150, 190, 110)[r], 420 + r * 22, "#6b4630", 5) for r in range(3))
    o += R(740, 170, 520, 340, "#2b2420", 10) + R(756, 186, 488, 308, "#f0c070", 6) + R(756, 186, 488, 308, "url(#stoveg)")
    o += R(770, 330, 460, 10, "#8f96a2") + R(770, 420, 460, 10, "#8f96a2") + "".join(R(790 + k * 110, 250, 70, 80, ("#b8bdc6", "#6a707a", "#c28a52", "#b8bdc6")[k % 4], 8) + R(784 + k * 110, 246, 82, 10, "#4a4f58", 4) for k in range(4))
    o += "".join(Ln(800 + k * 100, 190, 800 + k * 100, 230, "#6a707a", 4) + R(790 + k * 100, 230, 20, 36, "#b8bdc6", 8) for k in range(5)) + R(790, 360, 440, 60, "#d9d2c3", 6) + "".join(E(830 + k * 54, 400, 22, 8, "#f4f1ea") for k in range(8))
    for lx in (560, 1000, 1500, 1740):
        o += Ln(lx, 72, lx, 130, "#2e2420", 3) + f'<path d="M{lx - 46} 190 Q{lx} 100 {lx + 46} 190z" fill="#d9a35a"/>' + E(lx, 200, 110, 90, "url(#lampg)") + E(lx, 190, 26, 10, "#fff4cf")
    for tx in (1480, 1740):
        o += R(tx - 6, 700, 12, 84, "#4b2f1c") + R(tx - 80, 690, 160, 16, "#b57d4a", 6) + R(tx - 50, 780, 100, 8, "#4b2f1c", 3) + R(tx - 22, 656, 44, 34, "#f4eedc", 6) + E(tx + 40, 676, 10, 12, "#c8423f")
        for sx in (-120, 120):
            o += R(tx + sx - 26, 620, 52, 12, "#6b4630", 4) + Ln(tx + sx - 22, 632, tx + sx - 26, 786, "#4b2f1c", 8) + Ln(tx + sx + 22, 632, tx + sx + 26, 786, "#4b2f1c", 8) + R(tx + sx - 30, 722, 60, 12, "#8a5c3c", 5)
    o += S._floor_planks(778, base="url(#darkfloor)", line="#2f2016") + E(1000, 800, 520, 22, "#00000040")
    return _png(o)


def _rest_front():
    o = "<defs>" + D + "</defs>"
    x0, x1 = INDOOR_FRONT["restaurant"]
    top = 648
    o += E((x0 + x1) / 2, 914, (x1 - x0) / 2 + 40, 26, "#00000050")
    o += R(x0 - 22, top - 10, x1 - x0 + 44, 38, "url(#rwood)", 10) + R(x0 - 22, top - 10, x1 - x0 + 44, 8, "#d19463", 6)
    o += R(x0, top + 28, x1 - x0, 234, "#4b2f1c") + "".join(R(x0 + 12 + k * 74, top + 40, 62, 210, "#5a3a22", 6, 'stroke="#2e1c10" stroke-width="3"') for k in range(int((x1 - x0 - 12) // 74)))
    o += R(x0, top + 262, x1 - x0, 14, "#2e1c10")
    o += E(790, 640, 56, 14, "#f4f1ea") + f'<path d="M740 636 q50 40 100 0z" fill="#f4f1ea"/>' + E(790, 626, 46, 12, "#e0a24c") + E(776, 620, 12, 6, "#7bb36b") + Ln(770, 596, 830, 560, "#6b4630", 4) + Ln(782, 600, 842, 566, "#6b4630", 4)
    o += R(900, 580, 56, 64, "#d9eef5", 8, 'opacity="0.85"') + R(1010, 596, 70, 48, "#f4e7c8", 4) + Ln(1020, 612, 1070, 612, "#6b4630", 4) + Ln(1020, 626, 1060, 626, "#6b4630", 4) + R(1130, 580, 18, 64, "#e0f0f7", 6, 'opacity="0.9"') + R(1160, 610, 70, 34, "#e0526a", 8)
    return _png(o)


# ------------------------------------------------------------------ STATION
def _station_back():
    o = "<defs>" + D + "</defs>"
    o += R(0, 0, W, 780, "#dfe5ee") + R(0, 0, W, 90, "#2f3b55") + "".join(f'<path d="M{k} 90 Q{k + 160} 20 {k + 320} 90" fill="none" stroke="#475a82" stroke-width="8"/>' for k in range(-80, W, 320))
    o += R(0, 560, W, 224, "url(#navy)") + R(0, 552, W, 12, "#f2c04a")
    o += _entrance()
    o += E(960, 150, 52, 52, "#2b2f36") + E(960, 150, 44, 44, "#fffdf6") + "".join(Ln(960 + 34 * math.cos(math.radians(a)), 150 + 34 * math.sin(math.radians(a)), 960 + 40 * math.cos(math.radians(a)), 150 + 40 * math.sin(math.radians(a)), "#2e2420", 3) for a in range(0, 360, 30)) + Ln(960, 150, 960, 120, "#2e2420", 4) + Ln(960, 150, 982, 160, "#2e2420", 4)
    o += R(740, 220, 440, 130, "#14181f", 8) + "".join(R(760, 238 + r * 34, 70, 14, "#f2c04a", 3) + R(850, 238 + r * 34, 180, 14, "#9fd0e8", 3) + R(1060, 238 + r * 34, 90, 14, ("#7bb36b", "#e0526a", "#f2c04a")[r], 3) for r in range(3))
    for k, (x, c) in enumerate(((430, "#3f6fb6"), (1300, "#5d8a4c"))):
        o += Ln(x + 90, 90, x + 90, 170, "#8f96a2", 3) + R(x, 170, 180, 50, c, 6) + P([(x + 18, 195), (x + 52, 195), (x + 52, 183), (x + 76, 203), (x + 52, 223), (x + 52, 211), (x + 18, 211)], "#ffffff") + R(x + 90, 186, 76, 8, "#ffffffcc", 3) + R(x + 90, 202, 50, 8, "#ffffffaa", 3)
    for mx in (410, 530, 650):                                   # ticket machines
        o += R(mx, 330, 100, 330, "url(#navy)", 10) + R(mx + 12, 346, 76, 80, "#9fe0b8", 6) + R(mx + 12, 346, 76, 80, "#ffffff22", 6) + "".join(R(mx + 14 + (k % 3) * 24, 446 + (k // 3) * 24, 18, 16, "#e8ecf2", 3) for k in range(9)) + R(mx + 20, 540, 60, 14, "#14181f", 4) + R(mx + 30, 580, 40, 36, "#14181f", 4)
    o += R(780, 380, 400, 190, "#9fb3c8", 8, 'opacity="0.55"') + R(790, 390, 380, 170, "#c9d6e4", 6, 'opacity="0.6"') + Ln(980, 390, 980, 560, "#6a7280", 6)
    for gx in (1340, 1480, 1620):                                # gates
        o += R(gx, 560, 90, 150, "#b8bdc6", 8) + R(gx + 10, 540, 70, 24, "#2b2f36", 6) + E(gx + 45, 552, 8, 8, "#7bb36b") + R(gx + 30, 600, 30, 70, "#6a707a", 4) + R(gx - 70, 640, 70, 12, "#e0526a", 4)
    o += R(1300, 150, 440, 380, "#cdd8e6", 6, 'opacity="0.45"') + "".join(Ln(1300 + k * 110, 150, 1300 + k * 110, 530, "#7a8aa5", 4) for k in range(1, 4))
    o += R(1760, 640, 150, 18, "#6a707a", 4) + R(1770, 660, 8, 120, "#4a4f58") + R(1890, 660, 8, 120, "#4a4f58") + R(1760, 590, 150, 50, "#8f96a2", 6)
    o += S._floor_planks(778, base="url(#stone)", line="#8a93a3") + "".join(R(k, 790, 4, 290, "#ffffff44") for k in range(0, W, 240)) + E(1000, 800, 520, 22, "#00000030")
    return _png(o)


def _station_front():
    o = "<defs>" + D + "</defs>"
    x0, x1 = INDOOR_FRONT["station"]
    top = 654
    o += E((x0 + x1) / 2, 914, (x1 - x0) / 2 + 40, 26, "#00000040")
    o += R(x0 - 22, top - 10, x1 - x0 + 44, 36, "url(#stone)", 8) + R(x0 - 22, top + 14, x1 - x0 + 44, 8, "#f2c04a", 4)
    o += R(x0, top + 26, x1 - x0, 236, "url(#navy)") + R(x0 + 20, top + 52, x1 - x0 - 40, 10, "#ffffff", 3) + R(x0 + 40, top + 90, 150, 100, "#ffffff22", 8, 'stroke="#ffffff55" stroke-width="3"') + E(x0 + 115, top + 140, 28, 28, "#ffffff55")
    o += R(x0, top + 262, x1 - x0, 14, "#14214a")
    o += R(x0 + 60, top - 80, 120, 70, "#d8d4cc", 8) + R(x0 + 72, top - 130, 96, 56, "#3a4a5a", 6) + R(x0 + 80, top - 122, 80, 40, "#9fe0b8", 4) + R(x0 + 320, top - 44, 90, 38, "#e8ecf2", 4) + R(x0 + 330, top - 36, 70, 6, "#f2c04a", 2)
    o += R(x0 + 440, top - 70, 80, 60, "#f4e7c8", 4) + "".join(R(x0 + 448 + k * 22, top - 62, 16, 44, ("#e0526a", "#3f6fb6", "#7bb36b")[k], 2) for k in range(3)) + R(x1 - 120, top - 30, 70, 20, "#c9ced8", 5) + E(x1 - 85, top - 36, 10, 8, "#d6c15a")
    return _png(o)


BUILD = {"shop": lambda: (_shop_back(), _shop_front()), "restaurant": lambda: (_rest_back(), _rest_front()), "station": lambda: (_station_back(), _station_front())}


def _glass_door(Rr, fr, scene, tt, seg, wood=False):
    pane = "#b98655" if wood else "#cfe3f1"
    fr_c = "#4b2f1c" if wood else "#2b2f36"
    M2._slide(Rr, fr, scene, tt, seg, f"{scene}_door", (60, 128, 284, 640), 142,
              R(0, 0, 284, 640, "url(#citysky)") + M._city(0, 300, 284, 600) + R(0, 560, 284, 80, "#c9c2b0"),
              R(0, 0, 142, 640, pane, 0, 'opacity="0.55"' if not wood else "") + R(0, 0, 8, 640, fr_c) + R(134, 0, 8, 640, fr_c) +
              "".join(Ln(0, y, 142, y, fr_c, 5) for y in (4, 232, 432, 636)) + R(0, 560, 142, 80, fr_c))


def _steam(fr, tt):
    d = ImageDraw.Draw(fr, "RGBA")
    for i in range(8):
        ph = (tt * 0.5 + i / 8.0) % 1.0
        x = 1000 + 14 * math.sin(tt * 2 + i * 1.9) + ph * 12
        y = 330 - ph * 140
        r = 10 + ph * 22
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, int(120 * (1 - ph))))


DYN = {"shop": lambda Rr, fr, tt, seg: _glass_door(Rr, fr, "shop", tt, seg),
       "restaurant": lambda Rr, fr, tt, seg: (_glass_door(Rr, fr, "restaurant", tt, seg, True), _steam(fr, tt)),
       "station": lambda Rr, fr, tt, seg: _glass_door(Rr, fr, "station", tt, seg)}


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
