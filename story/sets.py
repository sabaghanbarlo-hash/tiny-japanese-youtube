'''Rich layered sets for the story engine (vector, drawn in code, free).

A set is built as two layers:
  back  - the room / place behind the characters (RGB)
  front - things the characters stand BEHIND (desk, low table...), full-frame RGBA, pasted after the characters
plus animated set pieces drawn per frame (sliding doors, a car, stove glow, snow behind a window) that scripts
trigger with directions such as  "> the door opens"  /  "> a car arrives"  (see parse_event below).

Sets: inn (ryokan lobby with a front desk), inn_exterior (snowy inn with a road), inn_room (tatami guest room).
Everything is drawn with SVG (resvg), so edges are anti-aliased.
'''
import io, math, random
from PIL import Image, ImageDraw
try:
    import resvg_py
except Exception:                      # pragma: no cover
    resvg_py = None

L = None
W, H = 1920, 1080


def bind(mod):
    global L
    L = mod


# ------------------------------------------------------------------ registry (merged into scenery.py)
SCENES = {
    "inn": dict(top=(241, 223, 184), bot=(226, 198, 144), floor=(185, 134, 82), table=(150, 100, 60), edge=(120, 80, 48)),
    "inn_exterior": dict(top=(200, 214, 230), bot=(238, 244, 250), floor=(236, 242, 248), table=(220, 230, 240), edge=(190, 204, 220)),
    "inn_room": dict(top=(238, 224, 190), bot=(224, 206, 160), floor=(200, 186, 120), table=(140, 96, 64), edge=(110, 74, 48)),
}
KEYWORDS = {
    "inn": ["りょかん", "旅館", "ロビー", "フロント", "ryokan", "inn lobby", "front desk", "reception", "check in", "check-in"],
    "inn_exterior": ["りょかんの そと", "outside the inn", "inn exterior", "snowy road"],
    "inn_room": ["きゃくしつ", "客室", "おへや", "guest room", "tatami room", "inn room"],
}
ALIASES = {
    "inn": "inn", "ryokan": "inn", "lobby": "inn", "inn lobby": "inn", "ryokan lobby": "inn", "reception": "inn", "front desk": "inn",
    "inn exterior": "inn_exterior", "outside the inn": "inn_exterior", "inn outside": "inn_exterior", "ryokan exterior": "inn_exterior",
    "inn road": "inn_exterior", "snowy road": "inn_exterior",
    "inn room": "inn_room", "guest room": "inn_room", "tatami room": "inn_room", "ryokan room": "inn_room",
}
# named spots as a fraction of the screen width. Anything standing inside INDOOR_FRONT is hidden below the desk / table top.
LANDMARKS = {
    "inn": {"entrance": 0.09, "door": 0.09, "window": 0.25, "desk left": 0.39, "desk": 0.47, "desk right": 0.55, "stove": 0.75, "corridor": 0.92},
    "inn_exterior": {"inn": 0.5, "entrance": 0.5, "road": 0.62, "sign": 0.2, "tree": 0.88},
    "inn_room": {"door": 0.1, "alcove": 0.3, "table": 0.5, "window": 0.8},
}
OUTDOOR_NEW = {"inn_exterior"}
INDOOR_FRONT = {"inn": (700, 1270), "inn_room": (760, 1160)}


# ------------------------------------------------------------------ svg helpers
def _png(inner, w=W, h=H):
    s = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{inner}</svg>'
    if resvg_py is None:
        return Image.new("RGBA", (w, h), (0, 0, 0, 0))
    return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=s, width=w, height=h)))).convert("RGBA")


def _lin(i, c0, c1, vertical=True):
    d = 'x1="0" y1="0" x2="0" y2="1"' if vertical else 'x1="0" y1="0" x2="1" y2="0"'
    return f'<linearGradient id="{i}" {d}><stop offset="0" stop-color="{c0}"/><stop offset="1" stop-color="{c1}"/></linearGradient>'


def _rad(i, c, o0=0.95):
    return f'<radialGradient id="{i}"><stop offset="0" stop-color="{c}" stop-opacity="{o0}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'


def R(x, y, w, h, fill, rx=0, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" {extra}/>'


def P(pts, fill, extra=""):
    return '<polygon points="' + " ".join(f"{x},{y}" for x, y in pts) + f'" fill="{fill}" {extra}/>'


def E(cx, cy, rx, ry, fill, extra=""):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" {extra}/>'


def Ln(x1, y1, x2, y2, c, w=3, extra=""):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" {extra}/>'


def pine(x, y, s=1.0, dark="#2c5844", light="#3d7058"):
    '''A snow-covered pine whose trunk base sits at y.'''
    o = R(x - 7 * s, y - 34 * s, 14 * s, 34 * s, "#5a3c2a")
    for i in range(5):
        by = y - 24 * s - i * 54 * s
        hw = (78 - i * 13) * s
        ap = by - 92 * s
        o += P([(x - hw, by), (x + hw, by), (x, ap)], dark if i % 2 else light)
        o += P([(x - hw * 0.62, by - 38 * s), (x + hw * 0.62, by - 38 * s), (x, ap)], "#f4f9fd")
        o += f'<path d="M{x - hw * 0.62:.1f} {by - 38 * s:.1f} q{hw * 0.2:.1f} {16 * s:.1f} {hw * 0.4:.1f} 0 q{hw * 0.2:.1f} {16 * s:.1f} {hw * 0.42:.1f} 0 q{hw * 0.2:.1f} {16 * s:.1f} {hw * 0.4:.1f} 0z" fill="#f4f9fd"/>'
    return o


def wood_lines(x, y, w, h, n, c="#00000022", sw=2):
    return "".join(Ln(x + w * (k + 1) / (n + 1), y, x + w * (k + 1) / (n + 1), y + h, c, sw) for k in range(n))


def lantern(cx, cy, s=1.0, glow=True):
    o = ""
    if glow:
        o += E(cx, cy + 6 * s, 120 * s, 120 * s, "url(#lampg)")
    o += Ln(cx, cy - 90 * s, cx, cy - 34 * s, "#3a2a22", 3)
    o += R(cx - 30 * s, cy - 40 * s, 60 * s, 10 * s, "#3a2a22", 3)
    o += R(cx - 36 * s, cy - 32 * s, 72 * s, 78 * s, "#ffe9a8", int(24 * s), 'stroke="#c8873a" stroke-width="3"')
    for k in (-18, 0, 18):
        o += Ln(cx + k * s, cy - 30 * s, cx + k * s * 0.95, cy + 44 * s, "#d9a35a", 2)
    o += R(cx - 30 * s, cy + 44 * s, 60 * s, 9 * s, "#3a2a22", 3)
    return o


COMMON_DEFS = (_rad("lampg", "#ffe7a0", 0.55) + _rad("stoveg", "#ff9a3c", 0.9) +
               _lin("wall", "#f3e2bb", "#e3c791") + _lin("wood", "#9c6b43", "#7a4f2f") + _lin("woodd", "#7a4f2f", "#5a3a22") +
               _lin("floor", "#bd8a55", "#92613a") + _lin("snowsky", "#cfe0f0", "#f4f8fc") + _lin("night", "#1c2a4e", "#46568a") +
               _lin("tatami", "#cdbd7e", "#b3a362") + _lin("snowg", "#f8fbfe", "#dbe7f2") + _lin("dusk", "#aab9d4", "#eef2f8") +
               _lin("corr", "#3a2418", "#6b4528") + _lin("paper", "#fffdf4", "#f1ead6"))


def _floor_planks(y0, base="url(#floor)", line="#6e4626", vp=(960, 300)):
    o = R(0, y0, W, H - y0, base)
    for yy, sw in ((y0 + 30, 2), (y0 + 78, 3), (y0 + 150, 4), (y0 + 250, 5)):
        if yy < H:
            o += Ln(0, yy, W, yy, line, sw, 'opacity="0.35"')
    for x in range(-1400, 3400, 150):
        t = (y0 - vp[1]) / (H - vp[1])
        x0 = vp[0] + (x - vp[0]) * t
        o += Ln(x0, y0, x, H, line, 2, 'opacity="0.28"')
    o += R(0, y0, W, 10, "#00000030")
    return o


# ------------------------------------------------------------------ INN (ryokan lobby)
def _inn_back():
    o = "<defs>" + COMMON_DEFS + "</defs>"
    o += R(0, 0, W, 780, "url(#wall)")
    for k in range(0, W, 220):
        o += R(k, 90, 2, 520, "#ffffff10")
    o += R(0, 560, W, 224, "url(#wood)")
    o += wood_lines(0, 560, W, 224, 38, "#00000026", 3)
    o += R(0, 548, W, 16, "#5a3a22")
    o += R(0, 0, W, 78, "url(#woodd)") + R(0, 78, W, 8, "#00000033")
    for px in (0, 590, 1290, 1620, 1890):
        o += R(px, 0, 34 if px else 40, 790, "url(#woodd)") + R(px + 6, 0, 3, 790, "#ffffff18")
    o += R(44, 112, 316, 668, "#4b2f1c") + R(60, 128, 284, 640, "#cfe3f1")
    o += R(60, 128, 284, 640, "url(#snowsky)", extra='opacity="0.9"')
    o += pine(130, 700, 0.7) + pine(280, 720, 0.55) + R(60, 690, 284, 78, "url(#snowg)")
    o += Ln(202, 128, 202, 768, "#4b2f1c", 8)
    for yy in (260, 400, 540, 660):
        o += Ln(60, yy, 344, yy, "#4b2f1c88", 4)
    for xx in (131, 273):
        o += Ln(xx, 128, xx, 768, "#4b2f1c88", 4)
    o += R(40, 774, 330, 16, "#3b2314")
    o += R(60, 800, 260, 60, "#6b3a3a", 8) + R(70, 808, 240, 44, "#8a4a4a", 6)
    o += R(410, 700, 150, 70, "#6b4630", 6) + R(418, 708, 134, 24, "#8a5c3c", 4) + R(418, 738, 134, 24, "#8a5c3c", 4)
    for sx, c in ((432, "#c04a4a"), (480, "#2f3b55"), (524, "#d9d2c0")):
        o += R(sx, 690, 36, 14, c, 7)
    o += R(430, 176, 260, 330, "#4b2f1c") + R(446, 192, 228, 298, "url(#snowsky)")
    o += pine(520, 470, 0.5) + pine(620, 470, 0.38) + R(446, 440, 228, 50, "url(#snowg)")
    o += Ln(560, 192, 560, 490, "#4b2f1c", 7) + Ln(446, 340, 674, 340, "#4b2f1c", 7)
    o += R(420, 502, 280, 18, "#6b4630", 5)
    o += E(800, 250, 70, 70, "#5a3a22") + E(800, 250, 60, 60, "#fffdf6")
    for a in range(0, 360, 30):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        o += Ln(800 + 50 * ca, 250 + 50 * sa, 800 + 57 * ca, 250 + 57 * sa, "#3a2a22", 4)
    o += Ln(800, 250, 800, 208, "#2e2420", 5) + Ln(800, 250, 828, 262, "#2e2420", 5) + E(800, 250, 5, 5, "#2e2420")
    o += R(870, 170, 150, 190, "#7a4f2f", 6) + R(882, 182, 126, 166, "#e8d5a8")
    for i, (cx_, cy_, c) in enumerate(((900, 200, "#fffdf4"), (950, 210, "#ffe38a"), (906, 270, "#cfe8ff"), (958, 290, "#fffdf4"))):
        o += R(cx_, cy_, 44, 56, c, 3, 'transform="rotate(%d %d %d)"' % ((-4, 3, 2, -3)[i], cx_ + 22, cy_ + 28))
        o += E(cx_ + 22, cy_ + 4, 4, 4, "#d94c4c")
    o += R(1090, 118, 200, 246, "#3a2418", 6) + R(1102, 130, 176, 222, "#f1e4c4") + R(1114, 142, 152, 198, "url(#night)")
    o += E(1226, 190, 22, 22, "#fff6cf") + P([(1114, 340), (1170, 250), (1210, 296), (1240, 262), (1266, 340)], "#e9eef8") + R(1114, 320, 152, 20, "#f4f8fc")
    o += R(1496, 78, 20, 470, "#2a2626") + R(1488, 548, 36, 14, "#2a2626")
    o += R(1380, 600, 250, 24, "#3a3434", 8) + R(1400, 560, 210, 50, "#403a3a", 12) + E(1505, 640, 108, 96, "#2f2a2a") + R(1400, 630, 210, 140, "#2f2a2a", 20)
    o += R(1440, 650, 130, 80, "#1a1514", 12) + R(1448, 658, 114, 64, "#e8761f", 8) + R(1448, 658, 114, 64, "url(#stoveg)")
    o += Ln(1505, 658, 1505, 722, "#1a1514", 5) + Ln(1448, 690, 1562, 690, "#1a1514", 4)
    o += R(1410, 770, 190, 14, "#1d1919", 6) + R(1380, 784, 250, 10, "#00000040", 5)
    o += R(1620, 700, 70, 80, "#8a6a45", 6) + R(1632, 690, 46, 14, "#6b4630", 4)
    for lx in (1634, 1654, 1672):
        o += R(lx, 676, 12, 28, "#a67a4c", 5)
    o += R(1700, 130, 200, 650, "url(#corr)") + R(1696, 126, 8, 660, "#4b2f1c") + R(1700, 114, 200, 20, "#4b2f1c")
    o += R(1730, 330, 140, 330, "#2a1810", 4) + Ln(1800, 330, 1800, 660, "#00000066", 3)
    o += E(1800, 280, 70, 40, "url(#lampg)")
    for k in range(3):
        px = 1706 + k * 64
        o += R(px, 134, 60, 190, "#1f2f5a", 6) + R(px + 4, 134, 3, 190, "#ffffff22") + E(px + 30, 214, 17, 17, "#f1f4fb", 'opacity="0.9"')
    o += Ln(1700, 138, 1900, 138, "#3a2418", 6)
    for lx, ly in ((320, 200), (780, 168), (1380, 196), (1620, 176)):
        o += lantern(lx, ly, 0.9)
    o += _floor_planks(778)
    o += R(720, 880, 560, 170, "#7a2e32", 14) + R(738, 896, 524, 138, "#9a3c40", 10)
    for k in range(7):
        o += R(756 + k * 70, 910, 36, 108, "#c88a4a", 6)
    o += E(1000, 800, 520, 22, "#00000030")
    return _png(o)


def _inn_front():
    o = "<defs>" + COMMON_DEFS + "</defs>"
    dx0, dx1 = INDOOR_FRONT["inn"]
    top = 636
    o += E((dx0 + dx1) / 2, 910, (dx1 - dx0) / 2 + 40, 26, "#00000040")
    o += R(dx0 - 22, top - 10, dx1 - dx0 + 44, 38, "#b3794a", 10) + R(dx0 - 22, top - 10, dx1 - dx0 + 44, 8, "#d9a572", 6)
    o += R(dx0, top + 28, dx1 - dx0, 226, "url(#wood)") + R(dx0, top + 28, dx1 - dx0, 14, "#00000033")
    pw = (dx1 - dx0) / 4
    for k in range(4):
        o += R(dx0 + 22 + k * pw, top + 64, pw - 44, 150, "#8b5b38", 8, 'stroke="#5a3a22" stroke-width="4"')
        o += R(dx0 + 36 + k * pw, top + 78, pw - 72, 122, "#966440", 6)
    o += R(dx0, top + 254, dx1 - dx0, 16, "#4a2f1c")
    o += R(760, 520, 190, 118, "#d9dde6", 10) + R(768, 528, 174, 102, "#c5cad6", 6) + R(840, 636, 36, 8, "#aab0bf") + R(812, 630, 92, 8, "#9aa1b2", 3)
    o += E(851, 580, 12, 12, "#9aa1b2")
    o += R(1000, 612, 64, 14, "#e8e0cc", 3) + R(1008, 598, 50, 14, "#dad2bc", 3)
    o += R(1110, 612, 50, 16, "#2f3b55", 5) + P([(1135, 612), (1135, 560), (1118, 520), (1160, 520), (1160, 560)], "#6aa07a")
    o += Ln(1140, 560, 1140, 612, "#2f3b55", 5)
    o += E(1200, 628, 30, 8, "#6b6b74") + P([(1186, 626), (1214, 626), (1208, 606), (1192, 606)], "#d6c15a") + E(1200, 604, 7, 4, "#8a7a2a")
    o += R(1002, 580, 84, 34, "#272326", 6) + R(1008, 570, 72, 14, "#3a3438", 6) + E(1044, 598, 16, 12, "#4a4248")
    o += R(930, 598, 36, 36, "#f7f3ea", 6) + E(962, 616, 10, 12, "none", 'stroke="#f7f3ea" stroke-width="7"') + R(934, 604, 28, 6, "#7a4f2f")
    return _png(o)


# ------------------------------------------------------------------ INN EXTERIOR
def _inn_exterior():
    o = "<defs>" + COMMON_DEFS + _lin("hill", "#b9c8da", "#dde7f1") + _lin("roof", "#59606f", "#434856") + _lin("bwall", "#7a5236", "#5a3a26") + "</defs>"
    o += R(0, 0, W, 560, "url(#dusk)")
    o += P([(0, 430), (180, 300), (330, 380), (520, 250), (760, 400), (900, 320), (1240, 410), (1480, 270), (1700, 380), (1920, 300), (1920, 560), (0, 560)], "url(#hill)")
    o += P([(520, 250), (470, 300), (505, 296), (520, 322), (545, 290), (580, 296)], "#ffffff")
    o += P([(1480, 270), (1430, 322), (1470, 316), (1486, 342), (1512, 308), (1546, 318)], "#ffffff")
    for x in range(-40, 1960, 90):
        o += pine(x, 520 + (x * 7) % 26, 0.42, "#3c5a52", "#4d6e64")
    o += R(0, 520, W, 560, "url(#snowg)")
    bx0, bx1, by = 560, 1360, 650
    o += E(960, by + 14, 470, 26, "#9fb2c8", 'opacity="0.5"')
    o += R(bx0, 460, bx1 - bx0, by - 460, "url(#bwall)")
    o += R(bx0 + 60, 460, bx1 - bx0 - 120, 190, "#efe4cc")
    for k in range(5):
        o += R(bx0 + 60 + k * 136, 460, 10, 190, "#4b2f1c")
    for k in range(4):
        x = bx0 + 100 + k * 190
        o += R(x, 482, 100, 90, "#4b2f1c") + R(x + 8, 490, 84, 74, "#ffd98a") + Ln(x + 50, 490, x + 50, 564, "#4b2f1c", 5) + Ln(x + 8, 527, x + 92, 527, "#4b2f1c", 4)
    o += R(bx0 + 60, 590, bx1 - bx0 - 120, 14, "#4b2f1c")
    for k in range(5):
        o += R(bx0 + 70 + k * 150, 560, 6, 34, "#4b2f1c")
    o += P([(bx0 - 70, 470), (bx1 + 70, 470), (bx1 - 30, 360), (bx0 + 30, 360)], "url(#roof)")
    o += P([(bx0 + 20, 372), (bx1 - 20, 372), (bx1 - 50, 330), (bx0 + 50, 330)], "#f6fafd")
    o += P([(bx0 - 70, 470), (bx1 + 70, 470), (bx1 + 60, 484), (bx0 - 60, 484)], "#f6fafd")
    for k in range(10):
        o += P([(bx0 - 50 + k * 124, 484), (bx0 - 10 + k * 124, 484), (bx0 - 30 + k * 124, 504)], "#f6fafd")
    o += P([(bx0 + 140, 360), (bx1 - 140, 360), (bx1 - 220, 296), (bx0 + 220, 296)], "#4a4f5e") + P([(bx0 + 240, 304), (bx1 - 240, 304), (bx1 - 262, 282), (bx0 + 262, 282)], "#f6fafd")
    o += R(bx0 + 20, 590, bx1 - bx0 - 40, by - 590, "#6b4630")
    for k in range(8):
        x = bx0 + 56 + k * 92
        if 3 <= k <= 4:
            continue
        o += R(x, 604, 70, 40, "#4b2f1c") + R(x + 6, 610, 58, 28, "#ffd98a")
    o += R(850, 596, 220, 56, "#3b2314", 4) + R(858, 604, 204, 48, "#2a1810")
    o += P([(836, 596), (1084, 596), (1070, 574), (850, 574)], "#f6fafd") + R(836, 596, 248, 10, "#4b2f1c")
    for k in range(3):
        o += R(862 + k * 70, 606, 64, 70, "#1f2f5a", 6) + E(894 + k * 70, 646, 13, 13, "#f1f4fb", 'opacity="0.9"')
    o += lantern(820, 640, 0.42) + lantern(1100, 640, 0.42)
    o += R(930, 524, 100, 40, "#2a1a10", 5) + R(936, 530, 88, 28, "#e8d9b0", 3)
    o += R(960, 538, 12, 12, "#c04a4a", 6) + R(980, 538, 12, 12, "#2f3b55", 3) + R(1000, 538, 12, 12, "#c04a4a", 6)
    o += "".join(R(x, 650, 16, 30, "#4b2f1c") for x in (580, 1330))
    o += P([(930, 660), (990, 660), (1480, 1080), (400, 1080)], "#e9f0f7")
    for dx, c in ((-1, "#c4d3e3"), (1, "#c4d3e3")):
        o += f'<path d="M{960 + dx * 14} 664 L{960 + dx * 330} 1080" stroke="{c}" stroke-width="22" fill="none" opacity="0.85"/>'
        o += f'<path d="M{960 + dx * 36} 664 L{960 + dx * 470} 1080" stroke="{c}" stroke-width="30" fill="none" opacity="0.85"/>'
    for k, (px, py) in enumerate(((560, 720), (1370, 720), (330, 880), (1580, 880), (150, 1040), (1790, 1040))):
        s = 0.5 + (py - 720) / 700
        o += R(px - 8 * s, py - 46 * s, 16 * s, 56 * s, "#6b4630", 2) + R(px - 11 * s, py - 52 * s, 22 * s, 12 * s, "#f6fafd", 4)
    o += pine(220, 700, 1.1) + pine(1700, 690, 1.2) + pine(110, 640, 0.8) + pine(1840, 630, 0.85) + pine(420, 660, 0.7) + pine(1480, 650, 0.72)
    o += pine(1560, 700, 0.9, "#2c5844", "#3d7058")
    o += P([(0, 800), (260, 770), (560, 800), (900, 780), (1300, 800), (1700, 770), (1920, 790), (1920, 1080), (0, 1080)], "url(#snowg)", 'opacity="0.55"')
    return _png(o)


def _inn_exterior_front():
    o = "<defs>" + COMMON_DEFS + "</defs>"
    o += P([(0, 1000), (240, 960), (520, 990), (760, 1010), (760, 1080), (0, 1080)], "#f8fbfe")
    o += P([(1180, 1010), (1500, 980), (1760, 1000), (1920, 970), (1920, 1080), (1180, 1080)], "#f8fbfe")
    return _png(o)


# ------------------------------------------------------------------ INN ROOM (tatami)
def _room_back():
    o = "<defs>" + COMMON_DEFS + "</defs>"
    o += R(0, 0, W, 790, "#e6d3a2") + R(0, 0, W, 72, "url(#woodd)") + R(0, 72, W, 8, "#00000030")
    for k in range(0, W, 120):
        o += R(k, 80, 3, 560, "#ffffff10")
    o += R(0, 620, W, 170, "#cdb67e") + Ln(0, 620, W, 620, "#8a6a3a", 5)
    o += R(380, 120, 330, 560, "#4b2f1c") + R(396, 136, 298, 520, "#efe0b4") + R(396, 636, 298, 24, "#6b4630")
    o += R(480, 170, 130, 330, "#f7f1e0", 4, 'stroke="#7a5a3a" stroke-width="6"') + Ln(500, 200, 590, 200, "#d94c4c", 6)
    o += Ln(545, 235, 545, 460, "#2e2420", 8) + Ln(520, 300, 575, 290, "#2e2420", 6) + Ln(515, 380, 580, 392, "#2e2420", 6)
    o += R(450, 600, 60, 36, "#3a5f8a", 8) + Ln(480, 600, 470, 520, "#5a8a4a", 5) + Ln(480, 600, 500, 500, "#5a8a4a", 5)
    o += E(470, 512, 14, 14, "#e46a8a") + E(500, 494, 12, 12, "#f4a6bd") + E(452, 540, 10, 10, "#f4a6bd")
    o += R(1380, 150, 420, 400, "#4b2f1c") + R(1398, 168, 384, 364, "url(#snowsky)")
    o += pine(1520, 520, 0.7) + pine(1680, 520, 0.55) + R(1398, 480, 384, 52, "url(#snowg)")
    o += Ln(1590, 168, 1590, 532, "#4b2f1c", 8) + Ln(1398, 350, 1782, 350, "#4b2f1c", 8)
    o += R(1370, 546, 440, 20, "#6b4630", 5)
    for k in range(2):
        o += R(850 + k * 230, 140, 226, 480, "#efe4c8", 3, 'stroke="#5a3a22" stroke-width="8"')
        o += R(870 + k * 230, 170, 186, 130, "#e0cf9f") + P([(870 + k * 230, 300), (950 + k * 230, 230), (1010 + k * 230, 280), (1056 + k * 230, 240), (1056 + k * 230, 300)], "#a9c0a0")
        o += R(1020 if k == 0 else 1030, 360, 14, 60, "#6b4630", 3)
    o += R(40, 110, 300, 680, "#4b2f1c") + R(56, 126, 268, 650, "url(#corr)")
    o += E(190, 380, 100, 120, "url(#lampg)") + R(110, 560, 160, 200, "#5a3a22", 4)
    o += R(0, 790, W, 290, "url(#tatami)")
    for k in range(0, W + 400, 480):
        o += R(k - 200, 790, 480, 290, "none", 0, 'stroke="#6f6a38" stroke-width="6" opacity="0.7"')
    for yy in range(800, 1080, 14):
        o += Ln(0, yy, W, yy, "#00000008", 2)
    o += Ln(0, 940, W, 940, "#6f6a38", 6, 'opacity="0.7"')
    o += R(740, 826, 440, 150, "#8a4a4a", 14, 'opacity="0.9"')
    o += E(960, 810, 480, 20, "#00000022")
    o += lantern(960, 250, 1.0)
    return _png(o)


def _room_front():
    o = "<defs>" + COMMON_DEFS + "</defs>"
    x0, x1 = INDOOR_FRONT["inn_room"]
    o += E(960, 880, 340, 26, "#00000038")
    o += R(x0 - 20, 742, x1 - x0 + 40, 36, "#a8693f", 10) + R(x0 - 20, 742, x1 - x0 + 40, 8, "#d19463", 6)
    o += R(x0 + 30, 778, 36, 110, "#7a4a2a", 4) + R(x1 - 66, 778, 36, 110, "#7a4a2a", 4)
    o += R(x0 + 110, 704, 70, 40, "#f4eedc", 8) + R(x0 + 98, 700, 94, 10, "#2f3b55", 5)
    o += E(x0 + 260, 730, 36, 14, "#2f3b55") + R(x0 + 224, 684, 72, 46, "#3a5f8a", 12) + R(x0 + 292, 696, 26, 10, "#3a5f8a", 5)
    o += R(x0 + 330, 712, 80, 32, "#d9a572", 6) + E(x0 + 350, 704, 14, 8, "#f7efe0") + E(x0 + 384, 704, 14, 8, "#f7efe0")
    return _png(o)


BUILD = {"inn": lambda: (_inn_back(), _inn_front()),
         "inn_exterior": lambda: (_inn_exterior(), _inn_exterior_front()),
         "inn_room": lambda: (_room_back(), _room_front())}


def build(scene):
    '''(background RGB, front layer RGBA full frame) for a rich set.'''
    bg, fg = BUILD[scene]()
    return bg.convert("RGB"), fg


# ------------------------------------------------------------------ events (doors, cars) - written by Stage._one
def parse_event(text):
    '''"the door opens" / "a car arrives" ...  ->  (kind, value, seconds) or None.'''
    import re
    t = text.strip().rstrip(".").lower()
    m = re.match(r"^(?:the\s+)?(?:front\s+|sliding\s+|glass\s+|entrance\s+|shoji\s+)?door\s+(opens|closes|slides open|slides shut)$", t)
    if m:
        return "door", ("open" if "open" in m[1] else "close"), 0.9
    m = re.match(r"^(?:a|the)\s+(?:taxi|car|van)\s+(arrives|pulls up|leaves|drives away|drives off)$", t)
    if m:
        return "car", ("arrive" if m[1] in ("arrives", "pulls up") else "leave"), 4.0
    return None


def state_of(stage, key, tt):
    last = (None, None)
    for t0, k, v in getattr(stage, "sets", []):
        if k == key and t0 <= tt:
            last = (v, t0)
    return last


def door_k(stage, tt):
    v, t0 = state_of(stage, "door", tt)
    if v is None:
        return 0.0
    u = min(1.0, (tt - t0) / 0.8)
    u = u * u * (3 - 2 * u)
    return u if v == "open" else 1.0 - u


# ------------------------------------------------------------------ per-frame set pieces
_CACHE = {}


def _layer(key, fn):
    if key not in _CACHE:
        _CACHE[key] = fn()
    return _CACHE[key]


def _graded(scene, name, img, seg, tt):
    '''Grade a small RGBA layer like the background (time of day / weather) so it blends in.'''
    import atmos as AT
    tod = seg.get("tod")
    kind, k = AT.weather_state(seg, tt)
    kd = kind if (kind and scene in AT.OUTDOOR and k > 0.5) else None
    if tod in (None, "day") and not kd:
        return img
    key = ("g", scene, name, tod, kd)
    if key not in _CACHE:
        rgb = AT.grade(img.convert("RGB"), scene, tod, kd)
        out = rgb.convert("RGBA"); out.putalpha(img.getchannel("A"))
        _CACHE[key] = out
    return _CACHE[key]


def _door_layers(scene):
    if scene == "inn":
        rect = (60, 128, 284, 640)
        opening = _png('<defs>' + COMMON_DEFS + '</defs>' + R(0, 0, 284, 640, "url(#snowsky)") + pine(70, 560, 0.9) + pine(210, 590, 0.7) + R(0, 540, 284, 100, "url(#snowg)"), 284, 640)
        panel = _png('<defs>' + COMMON_DEFS + '</defs>' + R(0, 0, 142, 640, "#cfe3f1", 0, 'opacity="0.96"') +
                     R(0, 0, 8, 640, "#4b2f1c") + R(134, 0, 8, 640, "#4b2f1c") + "".join(Ln(0, y, 142, y, "#4b2f1c", 5) for y in (4, 132, 272, 412, 532, 636)) + Ln(71, 0, 71, 640, "#4b2f1c88", 4), 142, 640)
        return rect, opening, panel
    rect = (56, 126, 268, 650)
    opening = _png('<defs>' + COMMON_DEFS + '</defs>' + R(0, 0, 268, 650, "url(#corr)") + E(134, 300, 100, 130, "url(#lampg)") + R(54, 440, 160, 210, "#5a3a22", 4), 268, 650)
    pw = 134
    panel = _png('<defs>' + COMMON_DEFS + '</defs>' + R(0, 0, pw, 650, "url(#paper)") + R(0, 0, 8, 650, "#5a3a22") + R(pw - 8, 0, 8, 650, "#5a3a22") +
                 "".join(Ln(0, y, pw, y, "#5a3a22", 5) for y in (4, 110, 220, 330, 440, 550, 646)) + Ln(pw / 2, 0, pw / 2, 650, "#5a3a2288", 4) + R(0, 330, pw, 6, "#5a3a22"), pw, 650)
    return rect, opening, panel


def _car(kind="rear"):
    '''A little hatchback (rear or front view), about 520 px wide.'''
    base = ("<defs>" + _lin("bd", "#3b4a63", "#27324a") + "</defs>" +
            R(60, 150, 400, 52, "#1b1f2c", 18) + R(40, 60, 440, 128, "url(#bd)", 36) + R(96, 12, 328, 92, "url(#bd)", 30) + R(120, 24, 280, 64, "#a9c4dc", 20))
    if kind == "rear":
        o = (base + R(120, 24, 280, 64, "#ffffff22", 20) + R(46, 112, 70, 30, "#d94c4c", 12) + R(404, 112, 70, 30, "#d94c4c", 12) + R(200, 120, 120, 40, "#cfd5de", 8) +
             R(212, 130, 96, 18, "#ffffff", 4) + R(60, 176, 56, 40, "#101319", 14) + R(404, 176, 56, 40, "#101319", 14) + R(100, 180, 320, 10, "#1b1f2c", 5) + R(230, 96, 60, 8, "#1b1f2c", 4))
    else:
        o = (base + E(100, 126, 34, 18, "#fff4c4") + E(420, 126, 34, 18, "#fff4c4") + R(190, 132, 140, 34, "#1b1f2c", 8) + R(60, 176, 56, 40, "#101319", 14) + R(404, 176, 56, 40, "#101319", 14))
    return _png(o, 520, 230)


def car_pose(stage, tt):
    v, t0 = state_of(stage, "car", tt)
    if v is None:
        return False, None, 0
    u = min(1.0, (tt - t0) / 4.0)
    u = 1 - (1 - u) ** 2
    return True, v, u


def dynamic(Rr, fr, scene, tt, seg):
    stage = Rr.B["stage"]
    if scene in ("inn", "inn_room"):
        k = door_k(stage, tt)
        if k > 0.001:
            rect, opening, panel = _layer(("door", scene), lambda: _door_layers(scene))
            x, y, w, h = rect
            og = _graded(scene, "open_" + scene, opening, seg, tt)
            pg = _graded(scene, "panel_" + scene, panel, seg, tt)
            pw = panel.width
            fr.paste(og, (x, y), og)
            fr.paste(pg, (x, y), pg)                                   # fixed panel (left half)
            fr.paste(pg, (int(x + pw - k * pw), y), pg)                # sliding panel glides left over it, uncovering the right half
    if scene == "inn":
        _stove_glow(fr, tt)
    if scene == "inn_exterior":
        vis, kind, u = car_pose(stage, tt)
        if vis:
            if kind == "arrive":
                y = 1010 - u * 330; sc = 1.15 - u * 0.78; x = 1120 - u * 120; img = _layer("car_rear", lambda: _car("rear"))
            else:
                y = 690 + u * 330; sc = 0.37 + u * 0.78; x = 1000 + u * 120; img = _layer("car_front", lambda: _car("front"))
            w, h = int(520 * sc), int(230 * sc)
            if w > 8:
                g = _graded(scene, "car_" + str(kind), img, seg, tt)
                c = g.resize((w, h), Image.LANCZOS)
                sh = Image.new("RGBA", (w + 40, 30), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((0, 4, w + 40, 26), fill=(40, 50, 70, 90))
                fr.paste(sh, (int(x - w / 2 - 20), int(y - 14)), sh)
                fr.paste(c, (int(x - w / 2), int(y - h)), c)
    if scene in ("inn", "inn_room"):
        _window_snow(fr, scene, tt, seg)


def _stove_glow(fr, tt):
    a = 0.55 + 0.25 * math.sin(tt * 7.3) + 0.12 * math.sin(tt * 13.1 + 1)
    g = _layer("stove_glow", lambda: _png("<defs>" + _rad("g", "#ff8a2a", 1) + "</defs>" + E(150, 150, 150, 150, "url(#g)"), 300, 300))
    g2 = g.copy(); g2.putalpha(g.getchannel("A").point(lambda v: int(v * max(0, min(1, a)) * 0.55)))
    fr.paste(g2, (1505 - 150, 690 - 150), g2)


def _window_snow(fr, scene, tt, seg):
    x0, y0, x1, y1 = (446, 192, 674, 490) if scene == "inn" else (1398, 168, 1782, 532)
    if seg.get("tod") == "night":
        return
    d = ImageDraw.Draw(fr, "RGBA")
    rnd = random.Random(11)
    for i in range(26):
        fx = x0 + rnd.random() * (x1 - x0)
        sp = 40 + rnd.random() * 50
        fy = y0 + (rnd.random() * (y1 - y0) + tt * sp) % (y1 - y0)
        fx += 10 * math.sin(tt * 1.5 + i)
        if x0 < fx < x1:
            r = 2 + (i % 3)
            d.ellipse((fx - r, fy - r, fx + r, fy + r), fill=(255, 255, 255, 220))


# ---- more rooms (apartment, coffee_shop): story/sets_more.py
import sets_more as _sets_more
_sets_more.install()

# ---- school room + train car: story/sets_more2.py
import sets_more2 as _sets_more2
_sets_more2.install()

# ---- shop, restaurant, station: story/sets_more3.py
import sets_more3 as _sets_more3
_sets_more3.install()

# ---- japan_street, market, city_park, clinic: story/sets_more4.py
import sets_more4 as _sets_more4
_sets_more4.install()

# ---- shrine, sushi bar, aquarium, zoo, museum, salon: story/sets_more5.py
import sets_more5 as _sets_more5
_sets_more5.install()

# ---- front door + genkan: story/sets_entry.py
import sets_entry as _sets_entry
_sets_entry.install()

# ---- dining tables (coffee shop, restaurant, sushi bar): story/sets_tables.py
import sets_tables as _sets_tables
_sets_tables.install()
