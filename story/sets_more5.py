'''Six more places (shared by both channels; the stories pick the ones they need):
  Japanese: shrine_grounds (torii, lanterns, offering box), sushi_bar (counter with chef), aquarium_hall (big tank with swimming fish)
  French:   zoo_park (animal enclosures), museum (ticket desk, paintings), salon (hair salon)
Plugs into sets.py after sets_more4.py.
'''
import math
import sets as S
import sets_more as M
import sets_more3 as M3
import sets_more4 as M4
from sets import R, P, E, Ln, _png, _lin, _rad, W, H
from PIL import ImageDraw

SCENES = {
    "shrine_grounds": dict(top=(206, 228, 246), bot=(246, 240, 226), floor=(190, 180, 166), table=(176, 150, 120), edge=(130, 106, 84)),
    "sushi_bar": dict(top=(214, 170, 120), bot=(190, 140, 96), floor=(140, 100, 66), table=(110, 70, 44), edge=(80, 50, 30)),
    "aquarium_hall": dict(top=(20, 40, 80), bot=(30, 60, 100), floor=(40, 60, 90), table=(30, 50, 80), edge=(20, 30, 60)),
    "zoo_park": dict(top=(190, 228, 250), bot=(238, 248, 230), floor=(170, 204, 132), table=(150, 110, 76), edge=(112, 80, 56)),
    "museum": dict(top=(240, 234, 220), bot=(222, 214, 196), floor=(226, 222, 214), table=(120, 90, 60), edge=(90, 66, 44)),
    "salon": dict(top=(246, 236, 236), bot=(232, 214, 214), floor=(230, 230, 232), table=(176, 60, 70), edge=(120, 30, 40)),
}
KEYWORDS = {"shrine_grounds": ["shrine grounds", "torii gate", "じんじゃ"], "sushi_bar": ["sushi bar", "conveyor sushi", "すしや"],
            "aquarium_hall": ["aquarium hall", "すいぞくかん"], "zoo_park": ["zoo park", "zoo path", "zoo enclosure"],
            "museum": ["museum", "musée", "art gallery"], "salon": ["hair salon", "salon de coiffure", "barbershop"]}
ALIASES = {"shrine_grounds": "shrine_grounds", "shrine grounds": "shrine_grounds", "sushi_bar": "sushi_bar", "sushi bar": "sushi_bar", "conveyor sushi": "sushi_bar",
           "aquarium_hall": "aquarium_hall", "aquarium hall": "aquarium_hall", "zoo_park": "zoo_park", "zoo park": "zoo_park", "zoo path": "zoo_park",
           "museum": "museum", "musée": "museum", "art gallery": "museum", "salon": "salon", "hair salon": "salon", "salon de coiffure": "salon"}
LANDMARKS = {
    "shrine_grounds": {"torii gate": 0.2, "offering box": 0.55, "lantern": 0.85, "steps": 0.7},
    "sushi_bar": {"entrance": 0.09, "table left": 0.25, "counter left": 0.4, "counter": 0.5, "counter right": 0.58, "table": 0.8, "corner": 0.93},
    "aquarium_hall": {"entrance": 0.09, "jellyfish": 0.3, "big tank": 0.5, "shark": 0.7, "bench": 0.9},
    "zoo_park": {"entrance": 0.09, "elephant": 0.25, "giraffe": 0.75, "fence": 0.5},
    "museum": {"entrance": 0.09, "painting left": 0.25, "desk left": 0.4, "desk": 0.5, "desk right": 0.58, "bench": 0.8, "statue": 0.93},
    "salon": {"entrance": 0.09, "chair left": 0.25, "counter left": 0.4, "counter": 0.5, "counter right": 0.58, "chair right": 0.8, "basin": 0.93},
}
INDOOR_FRONT = {"sushi_bar": (700, 1300), "museum": (700, 1300), "salon": (700, 1300)}
OUTDOOR_NEW = {"shrine_grounds", "zoo_park"}
D = M4.D + _lin("deep", "#14346a", "#0a1c44") + _lin("water", "#3a8ac0", "#134a86") + _lin("marble", "#f1ede4", "#d9d3c4") + _lin("redwood", "#a8423a", "#7a2a28")


def _cedars(y):
    return "".join(S.pine(x, y, 1.3 if k % 2 else 1.7, "#2f5a3a", "#3f7048")[:0] + "".join(P([(x - 70 + t * 14, y - t * 62), (x + 70 - t * 14, y - t * 62), (x, y - 120 - t * 62)], ("#2f5a3a", "#3a6a44")[t % 2]) for t in range(5)) + R(x - 8, y, 16, 60, "#4b3a2e") for k, x in enumerate((60, 190, 1700, 1840, 1560)))


# ------------------------------------------------------------------ SHRINE
def _shrine_back():
    o = "<defs>" + D + "</defs>"
    o += R(0, 0, W, 560, "url(#citysky)") + P([(0, 440), (300, 300), (620, 420), (980, 280), (1400, 420), (1700, 320), (1920, 430), (1920, 560), (0, 560)], "#a9bbd2", 'opacity="0.8"')
    o += "".join(P([(x - 80, 640), (x + 80, 640), (x, 260 - (x % 3) * 20)], ("#2f5a3a", "#3a6a44")[x // 90 % 2]) + R(x - 8, 630, 16, 40, "#4b3a2e") for x in range(40, W, 150))
    o += R(0, 640, W, 440, "#d6cdb8") + "".join(Ln(0, y, W, y, "#bdb29a", 2, 'opacity="0.5"') for y in (700, 770, 850, 960)) + P([(900, 640), (1020, 640), (1180, 1080), (700, 1080)], "#c9bfa8") + "".join(P([(920 + k * 8, 660 + k * 60), (1000 - k * 8, 660 + k * 60), (1030 - k * 10, 700 + k * 60), (890 + k * 10, 700 + k * 60)], "#b3a88f", 'opacity="0.55"') for k in range(6))
    # torii gate
    o += R(240, 330, 28, 400, "#c8423f") + R(560, 330, 28, 400, "#c8423f") + R(210, 296, 410, 34, "#2b2420", 4) + R(230, 340, 370, 22, "#c8423f") + R(250, 470, 330, 18, "#2b2420") + R(238, 720, 52, 22, "#2b2420", 4) + R(538, 720, 52, 22, "#2b2420", 4)
    # shrine hall with steps
    o += R(1240, 380, 560, 300, "#7a4f2f") + "".join(R(1260 + k * 90, 400, 12, 270, "#5a3a22") for k in range(6)) + R(1280, 470, 500, 140, "#2b2420", 4) + P([(1180, 390), (1860, 390), (1780, 300), (1260, 300)], "#3f4859") + P([(1220, 300), (1820, 300), (1700, 210), (1340, 210)], "#4a5568") + R(1180, 384, 680, 12, "#2f3646")
    o += "".join(R(1190 + k * 56, 676 - k * 0, 460 - k * 0, 14, "#bdb29a") for k in range(0)) + "".join(R(1290 - k * 20, 676 + k * 22, 480 + k * 40, 22, ("#c9bfa8", "#bdb29a")[k % 2]) for k in range(4))
    o += R(1460, 560, 200, 60, "#8a5c3c", 4) + "".join(R(1468 + k * 22, 566, 8, 48, "#5a3a22") for k in range(8))
    o += Ln(1300, 440, 1760, 440, "#f4efe0", 6) + "".join(P([(1330 + k * 120, 440), (1350 + k * 120, 440), (1340 + k * 120, 480), (1356 + k * 120, 486), (1340 + k * 120, 520)], "#ffffff") for k in range(4))
    for lx in (790, 1200):                                          # stone lanterns
        o += R(lx - 14, 690, 28, 70, "#9a9890") + R(lx - 30, 650, 60, 46, "#b3b1a8") + R(lx - 18, 662, 36, 24, "#ffe6a8") + P([(lx - 46, 650), (lx + 46, 650), (lx, 616)], "#8a8880") + R(lx - 34, 756, 68, 14, "#8a8880", 3)
    o += R(60, 580, 30, 260, "#9a9890") + R(30, 540, 90, 56, "#b3b1a8") + R(52, 556, 46, 26, "#ffe6a8") + P([(20, 540), (130, 540), (75, 500)], "#8a8880")
    o += E(1000, 800, 540, 22, "#00000022")
    return _png(o)


def _shrine_front():
    return _png("<defs>" + D + "</defs>" + M4._bush(120, 1040, 1.5) + M4._bush(1800, 1040, 1.5) + R(0, 1040, 280, 40, "#4a8a42", 14) + R(1640, 1040, 280, 40, "#4a8a42", 14))


def _shrine_dyn(Rr, fr, tt, seg):
    d = ImageDraw.Draw(fr, "RGBA")
    for k in range(18):                                                              # drifting leaves / petals
        x = (k * 131 + tt * (20 + k % 5 * 6) + 30 * math.sin(tt + k)) % 2100 - 100
        y = (k * 97 + tt * (40 + k % 4 * 12)) % 1100
        d.ellipse((x - 6, y - 3, x + 6, y + 3), fill=((244, 166, 189, 220) if k % 2 else (230, 160, 70, 220)))


# ------------------------------------------------------------------ SUSHI BAR
def _sushi_back():
    o = "<defs>" + D + "</defs>"
    o += R(0, 0, W, 780, "url(#rwall)") + R(0, 0, W, 64, "#4b2f1c") + "".join(R(k, 72, 4, 480, "#00000012") for k in range(0, W, 96)) + R(0, 540, W, 244, "#4b2f1c") + R(0, 530, W, 14, "#2e1c10")
    o += R(44, 112, 316, 668, "#4b2f1c") + R(60, 128, 284, 640, "#b98655") + R(84, 160, 236, 260, "#e8dcc0") + "".join(Ln(84 + k * 59, 160, 84 + k * 59, 420, "#b98655", 5) for k in (1, 2, 3)) + Ln(84, 290, 320, 290, "#b98655", 5) + R(84, 450, 236, 290, "#a4713f", 6) + R(40, 774, 330, 14, "#3b2314")
    o += "".join(R(70 + k * 56, 80, 52, 120, "#1f2f5a", 4) + E(96 + k * 56, 140, 14, 14, "#f1f4fb", 'opacity="0.9"') for k in range(5))
    for k in range(5):
        o += R(430 + k * 60, 200 + (k % 2) * 30, 44, 200, "#f4e7c8", 3, 'stroke="#6b4630" stroke-width="3"') + Ln(452 + k * 60, 220 + (k % 2) * 30, 452 + k * 60, 380 + (k % 2) * 30, "#6b4630", 5)
    o += R(740, 170, 520, 340, "#2b2420", 10) + R(756, 186, 488, 308, "#f0c070", 6) + R(756, 186, 488, 308, "url(#stoveg)") + R(770, 330, 460, 10, "#8f96a2") + "".join(R(800 + k * 100, 250, 60, 70, ("#f4f1ea", "#e0526a", "#f4f1ea", "#f2a04a", "#f4f1ea")[k], 10) for k in range(5)) + R(790, 360, 440, 56, "#d9d2c3", 6) + "".join(E(830 + k * 54, 398, 22, 8, "#f4f1ea") for k in range(8))
    for lx in (560, 1000, 1500, 1740):
        o += Ln(lx, 72, lx, 130, "#2e2420", 3) + f'<path d="M{lx - 46} 190 Q{lx} 100 {lx + 46} 190z" fill="#c8423f"/>' + E(lx, 200, 110, 90, "url(#lampg)")
    for tx in (1480, 1740):
        o += R(tx - 6, 700, 12, 84, "#4b2f1c") + R(tx - 80, 690, 160, 16, "#b57d4a", 6) + R(tx - 22, 656, 44, 34, "#f4eedc", 6) + E(tx + 36, 676, 10, 12, "#c8423f") + R(tx - 130, 722, 52, 12, "#6b4630", 5) + R(tx + 80, 722, 52, 12, "#6b4630", 5)
    o += S._floor_planks(778, base="url(#darkfloor)", line="#2f2016") + E(1000, 800, 520, 22, "#00000040")
    return _png(o)


def _sushi_front():
    o = "<defs>" + D + "</defs>"
    x0, x1 = INDOOR_FRONT["sushi_bar"]
    top = 650
    o += E((x0 + x1) / 2, 914, (x1 - x0) / 2 + 40, 26, "#00000050") + R(x0 - 22, top - 10, x1 - x0 + 44, 38, "url(#rwood)", 10) + R(x0 - 22, top - 10, x1 - x0 + 44, 8, "#d19463", 6)
    o += R(x0 + 10, top - 18, x1 - x0 - 20, 22, "#2b2f36", 8) + "".join(E(x0 + 40 + k * 76, top - 24, 30, 10, ("#f4f1ea", "#e0526a", "#f2a04a", "#7bb36b", "#c8423f")[k % 5]) + E(x0 + 40 + k * 76, top - 32, 22, 8, ("#e0526a", "#f4f1ea", "#7bb36b", "#f2c04a", "#f4f1ea")[k % 5]) for k in range(int((x1 - x0 - 60) // 76)))
    o += R(x0, top + 28, x1 - x0, 234, "#4b2f1c") + "".join(R(x0 + 12 + k * 74, top + 40, 62, 210, "#5a3a22", 6, 'stroke="#2e1c10" stroke-width="3"') for k in range(int((x1 - x0 - 12) // 74))) + R(x0, top + 262, x1 - x0, 14, "#2e1c10")
    o += R(x0 + 40, top - 62, 70, 34, "#f4f1ea", 6) + Ln(x0 + 130, top - 40, x0 + 190, top - 78, "#6b4630", 4) + Ln(x0 + 142, top - 38, x0 + 202, top - 74, "#6b4630", 4) + R(x1 - 140, top - 70, 30, 52, "#3a2a22", 6) + R(x1 - 90, top - 56, 50, 34, "#d9eef5", 6, 'opacity="0.9"')
    return _png(o)


def _sushi_dyn(Rr, fr, tt, seg):
    M3._glass_door(Rr, fr, "sushi_bar", tt, seg, True)
    d = ImageDraw.Draw(fr, "RGBA")
    for i in range(6):
        ph = (tt * 0.4 + i / 6.0) % 1.0
        x = 1000 + 12 * math.sin(tt * 2 + i * 1.9) + ph * 12; y = 330 - ph * 130; r = 10 + ph * 22
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, int(120 * (1 - ph))))


# ------------------------------------------------------------------ AQUARIUM
def _aqua_back():
    o = "<defs>" + D + "</defs>"
    o += R(0, 0, W, 780, "url(#deep)") + R(0, 0, W, 60, "#0a1c44") + "".join(P([(x, 0), (x + 90, 0), (x + 330, 700), (x + 160, 700)], "#9fd0ff", 'opacity="0.07"') for x in range(300, 1500, 260))
    o += R(480, 150, 960, 470, "#0a2a5a", 14) + R(504, 174, 912, 422, "url(#water)", 8) + R(504, 174, 912, 60, "#bfe6ff", 8, 'opacity="0.25"')
    o += P([(504, 596), (700, 520), (900, 570), (1100, 500), (1300, 560), (1416, 520), (1416, 596)], "#c9b68a") + "".join(Ln(560 + k * 70, 596, 560 + k * 70 + 10 * (k % 3 - 1), 480 - (k * 37) % 70, "#2f8a5a", 8) for k in range(12)) + "".join(E(620 + k * 160, 580, 40, 24, ("#e0526a", "#f2a04a", "#8a6aa8")[k % 3]) for k in range(6))
    o += "".join(E(1000 + k * 42, 220 + (k % 3) * 8, 5 + k % 3, 5 + k % 3, "#ffffff", 'opacity="0.35"') for k in range(5))
    o += R(470, 618, 980, 24, "#16264a", 6) + R(40, 112, 360, 668, "#0d1f48") + R(60, 128, 320, 640, "#16306a") + "".join(E(150 + k * 80, 200 + (k * 53) % 300, 16, 10, "#ffffff", 'opacity="0.25"') for k in range(3))
    o += R(1480, 200, 380, 330, "#0a2a5a", 12) + R(1498, 218, 344, 294, "url(#water)", 8) + R(1520, 470, 300, 42, "#c9b68a") + "".join(Ln(1540 + k * 52, 512, 1546 + k * 52, 420, "#2f8a5a", 7) for k in range(6))
    o += R(0, 780, W, 300, "#14264a") + "".join(Ln(0, y, W, y, "#1f3a6a", 3, 'opacity="0.8"') for y in (820, 880, 960, 1060)) + E(960, 900, 800, 60, "#2a6ac0", 'opacity="0.12"')
    return _png(o)


def _aqua_front():
    o = "<defs>" + D + "</defs>"
    o += R(1700, 730, 220, 18, "#4a5568", 5) + R(1710, 748, 14, 70, "#4a5568") + R(1890, 748, 14, 70, "#4a5568") + R(1700, 680, 220, 50, "#1f3a6a", 8, 'opacity="0.85"')
    return _png(o)


def _aqua_dyn(Rr, fr, tt, seg):
    d = ImageDraw.Draw(fr, "RGBA")
    cols = ((250, 160, 60, 235), (240, 90, 110, 235), (120, 200, 250, 235), (250, 220, 90, 235))
    for k in range(10):
        sp = 40 + (k * 17) % 50
        x = 504 + (k * 217 + tt * sp * (1 if k % 2 == 0 else -1)) % 912
        y = 230 + (k * 61) % 280 + 14 * math.sin(tt * 1.4 + k)
        dirn = 1 if k % 2 == 0 else -1
        c = cols[k % 4]; s = 1.0 + (k % 3) * 0.35
        d.ellipse((x - 26 * s, y - 12 * s, x + 26 * s, y + 12 * s), fill=c)
        d.polygon([(x - dirn * 24 * s, y), (x - dirn * 44 * s, y - 14 * s), (x - dirn * 44 * s, y + 14 * s)], fill=c)
        ex0, ex1 = sorted((x + dirn * 12 * s, x + dirn * 18 * s)); d.ellipse((ex0, y - 4 * s, ex1, y + 2 * s), fill=(255, 255, 255, 255))
    jx = 700; pulse = 1 + 0.12 * math.sin(tt * 3)                                     # jellyfish
    for k, jx in enumerate((690, 1230)):
        jy = 340 + 40 * math.sin(tt * 0.8 + k * 2)
        d.pieslice((jx - 44 * pulse, jy - 40, jx + 44 * pulse, jy + 40), 180, 360, fill=(250, 190, 230, 200))
        for t in range(5):
            d.line((jx - 34 + t * 17, jy, jx - 34 + t * 17 + 6 * math.sin(tt * 3 + t), jy + 54), fill=(250, 190, 230, 170), width=4)
    sx = (tt * 60) % 1500 - 200                                                          # shark
    d.polygon([(sx, 330), (sx + 150, 316), (sx + 230, 330), (sx + 150, 346)], fill=(110, 130, 160, 235)); d.polygon([(sx + 90, 318), (sx + 112, 286), (sx + 124, 318)], fill=(110, 130, 160, 235)); d.polygon([(sx, 330), (sx - 40, 306), (sx - 40, 354)], fill=(110, 130, 160, 235))


# ------------------------------------------------------------------ ZOO
def _zoo_back():
    o = "<defs>" + D + "</defs>"
    o += R(0, 0, W, 560, "url(#citysky)") + P([(0, 440), (300, 340), (700, 430), (1100, 330), (1500, 420), (1920, 350), (1920, 560), (0, 560)], "#b5c4d8", 'opacity="0.6"') + R(0, 540, W, 540, "url(#lawn)")
    for tx, s in ((120, 1.0), (1800, 1.1), (900, 0.7)):
        o += R(tx - 20, 330, 40, 330, "#6b4630") + E(tx, 280, 150 * s, 110 * s, "#4f9a48") + E(tx - 80, 340, 90 * s, 70 * s, "#5aa84e") + E(tx + 90, 330, 100 * s, 75 * s, "#4a8a42")
    o += P([(880, 560), (1000, 560), (1180, 1080), (700, 1080)], "#e6d3a8")
    # elephant (left enclosure)
    o += E(430, 560, 150, 90, "#9aa0ab") + E(330, 500, 64, 64, "#9aa0ab") + E(290, 510, 50, 70, "#8a909b") + f'<path d="M290 520 q-40 60 -10 110 q10 16 22 4 q-18 -44 8 -84z" fill="#9aa0ab"/>' + "".join(R(340 + k * 70, 620, 36, 100, "#8a909b", 14) for k in range(4)) + E(310, 488, 8, 8, "#2b2b30") + P([(300, 560), (270, 600), (310, 590)], "#f4f1ea")
    # giraffe (right enclosure)
    o += R(1450, 280, 40, 340, "#e0b060", 18) + E(1470, 270, 56, 36, "#e0b060") + P([(1520, 258), (1566, 280), (1520, 296)], "#e0b060") + R(1440, 232, 14, 26, "#8a5a30", 5) + R(1478, 232, 14, 26, "#8a5a30", 5) + E(1470, 268, 6, 6, "#2b2b30") + E(1380, 620, 130, 70, "#e0b060") + "".join(R(1300 + k * 62, 660, 22, 110, "#e0b060", 8) for k in range(4)) + "".join(E(1468 + (k % 2) * 12 - 6, 320 + k * 36, 10, 10, "#8a5a30") for k in range(8)) + "".join(E(1340 + (k % 4) * 40, 600 + (k // 4) * 40, 12, 12, "#8a5a30") for k in range(8))
    # wooden fence
    o += R(0, 700, W, 10, "#8a5c3c") + R(0, 740, W, 10, "#8a5c3c") + "".join(R(k, 680, 14, 120, "#6b4630", 3) for k in range(0, W, 120)) + R(0, 760, W, 4, "#00000020")
    o += R(1060, 560, 10, 220, "#6b4630") + R(1000, 540, 130, 70, "#e8d5a8", 6, 'stroke="#6b4630" stroke-width="4"') + Ln(1016, 566, 1100, 566, "#6b4630", 5) + Ln(1016, 586, 1080, 586, "#6b4630", 5)
    o += E(1000, 820, 560, 24, "#00000022")
    return _png(o)


def _zoo_front():
    return _png("<defs>" + D + "</defs>" + M4._bush(150, 1040, 1.3) + M4._bush(1780, 1040, 1.3))


def _zoo_dyn(Rr, fr, tt, seg):
    M4._park_dyn(Rr, fr, tt, seg) if False else None
    d = ImageDraw.Draw(fr, "RGBA")
    for k, (y, s) in enumerate(((110, 1.0), (200, 0.7))):
        x = (tt * (10 + 5 * k) + k * 900) % 2500 - 300
        for dx, dy, rx in ((0, 0, 90), (70, -26, 70), (-70, -10, 60)):
            d.ellipse((x + dx * s - rx * s, y + dy * s - 34 * s, x + dx * s + rx * s, y + dy * s + 34 * s), fill=(255, 255, 255, 215))
    ex = 330 + 6 * math.sin(tt * 2)                                                # elephant ear flaps
    d.ellipse((ex - 56, 480, ex - 6, 560), outline=(110, 116, 128, 255), width=3)


# ------------------------------------------------------------------ MUSEUM
def _museum_back():
    o = "<defs>" + D + "</defs>"
    o += R(0, 0, W, 780, "#efe6d2") + R(0, 0, W, 70, "#d9ccb0") + R(0, 70, W, 10, "url(#gold)") + R(0, 520, W, 264, "#7a2e32") + R(0, 510, W, 14, "url(#gold)") + "".join(R(k, 550, 200, 190, "none", 6, 'stroke="#c9a05a" stroke-width="5"') for k in range(30, W, 240))
    o += M3._entrance("#2b2f36")
    for cx in (500, 1420):
        o += R(cx - 36, 90, 72, 640, "url(#marble)") + R(cx - 52, 80, 104, 24, "#d9d3c4", 4) + R(cx - 52, 716, 104, 24, "#d9d3c4", 4) + "".join(Ln(cx - 20 + k * 20, 104, cx - 20 + k * 20, 716, "#c9c2b0", 3) for k in range(3))
    for px, py, w, h, c in ((560, 150, 220, 160, "#3f6fb6"), (1020, 150, 260, 190, "#c8423f"), (1330, 140, 180, 240, "#e0a24c")):
        o += R(px - 14, py - 14, w + 28, h + 28, "url(#gold)", 6) + R(px, py, w, h, c) + E(px + w * 0.35, py + h * 0.4, w * 0.18, w * 0.18, "#f4efe0") + P([(px, py + h), (px + w * 0.45, py + h * 0.5), (px + w, py + h)], "#2f5a3a", 'opacity="0.75"')
    o += R(740, 260, 440, 120, "#2b2f36", 6) + R(756, 276, 408, 88, "#14181f") + "".join(R(780 + k * 70, 296 + (k % 2) * 24, 40, 14, ("#f2c04a", "#9fd0e8", "#e0526a")[k % 3], 3) for k in range(5))
    o += Ln(960, 0, 960, 170, "#6a707a", 4) + E(960, 200, 90, 30, "url(#gold)") + "".join(E(900 + k * 30, 232, 10, 22, "#fff4cf") for k in range(5)) + E(960, 230, 160, 120, "url(#lampg)")
    for bx in (1560, 1780):
        o += R(bx - 70, 690, 140, 14, "#6b4630", 4) + R(bx - 60, 704, 10, 70, "#4a4f58") + R(bx + 50, 704, 10, 70, "#4a4f58")
    o += R(1700, 300, 90, 400, "url(#marble)", 6) + E(1745, 250, 38, 44, "#e8e2d4") + R(1722, 290, 46, 40, "#e8e2d4", 8)
    for k in range(5):
        o += R(1390 + k * 44, 740, 8, 46, "#c9a05a") + E(1394 + k * 44, 738, 10, 8, "#c9a05a")
    o += Ln(1394, 748, 1566, 748, "#a8423a", 8)
    o += _marble_floor(778) + E(1000, 800, 520, 22, "#00000030")
    return _png(o)


def _marble_floor(y0, vp=(960, 260)):
    ys = [y0, y0 + 26, y0 + 62, y0 + 110, y0 + 175, y0 + 262, H]
    o = R(0, y0, W, H - y0, "#d6d0c2")
    xs = lambda xb, y: vp[0] + (xb - vp[0]) * (y - vp[1]) / (H - vp[1])
    cols = list(range(-1600, 3600, 160))
    for r in range(len(ys) - 1):
        for c in range(len(cols) - 1):
            if (r + c) % 2:
                continue
            ya, yb = ys[r], ys[r + 1]
            o += P([(xs(cols[c], ya), ya), (xs(cols[c + 1], ya), ya), (xs(cols[c + 1], yb), yb), (xs(cols[c], yb), yb)], "#efe9dc")
    return o + R(0, y0, W, 8, "#00000030")


def _museum_front():
    o = "<defs>" + D + "</defs>"
    x0, x1 = INDOOR_FRONT["museum"]
    top = 652
    o += E((x0 + x1) / 2, 914, (x1 - x0) / 2 + 40, 26, "#00000040") + R(x0 - 22, top - 10, x1 - x0 + 44, 36, "url(#marble)", 8) + R(x0 - 22, top + 14, x1 - x0 + 44, 8, "url(#gold)", 4)
    o += R(x0, top + 26, x1 - x0, 236, "#5a3a22") + "".join(R(x0 + 18 + k * 98, top + 44, 80, 200, "#6b4630", 6, 'stroke="#c9a05a" stroke-width="3"') for k in range(6)) + R(x0, top + 262, x1 - x0, 14, "#2e1c10")
    o += R(x0 + 40, top - 140, 150, 120, "#d9dde6", 10) + R(x0 + 48, top - 132, 134, 104, "#c5cad6", 6) + R(x0 + 240, top - 60, 80, 40, "#f4e7c8", 4) + "".join(R(x0 + 250 + k * 22, top - 52, 14, 28, ("#e0526a", "#3f6fb6", "#f2c04a")[k], 2) for k in range(3)) + R(x1 - 150, top - 70, 50, 56, "#3a2a22", 6) + E(x1 - 125, top - 78, 26, 12, "#e8e2d4")
    return _png(o)


# ------------------------------------------------------------------ HAIR SALON
def _salon_back():
    o = "<defs>" + D + "</defs>"
    o += R(0, 0, W, 780, "#f6ecec") + R(0, 0, W, 64, "#ffffff") + R(0, 540, W, 244, "url(#redwood)") + R(0, 532, W, 12, "#ffffff")
    o += M3._entrance("#2b2f36")
    o += R(560, 130, 800, 400, "#2b2f36", 10) + R(578, 148, 764, 364, "#dfeaf0", 6) + R(578, 148, 764, 364, "#ffffff", 6, 'opacity="0.25"') + P([(640, 148), (700, 148), (580, 400), (580, 340)], "#ffffff", 'opacity="0.35"') + "".join(E(600 + k * 52, 128, 12, 12, "#fff4cf") + E(600 + k * 52, 128, 30, 30, "url(#lampg)") for k in range(15))
    for sx in (150, 1520):                                                          # styling chairs
        o += R(sx, 560, 220, 20, "#2b2f36", 6) + R(sx + 20, 340, 180, 230, "#c8423f", 24) + R(sx + 40, 470, 140, 90, "#a8322f", 18) + R(sx + 96, 560, 28, 120, "#6a707a") + E(sx + 110, 690, 80, 14, "#6a707a") + R(sx - 30, 500, 40, 14, "#c8423f", 6)
        o += R(sx + 10, 120, 200, 220, "#2b2f36", 8) + R(sx + 20, 130, 180, 200, "#dfeaf0", 4) + "".join(E(sx + 36 + k * 36, 108, 10, 10, "#fff4cf") for k in range(5))
    o += R(1700, 300, 90, 260, "#e8e2d4", 8) + R(1710, 320, 70, 14, "#e0526a", 4) + R(1710, 350, 70, 14, "#3f6fb6", 4) + R(1710, 380, 70, 14, "#f2c04a", 4)
    o += S._floor_planks(778, base="url(#floorg)", line="#9aa1ab") + "".join(R(k, 790, 4, 290, "#ffffff55") for k in range(0, W, 240)) + E(1000, 800, 520, 22, "#00000030")
    return _png(o)


def _salon_front():
    o = "<defs>" + D + "</defs>"
    x0, x1 = INDOOR_FRONT["salon"]
    top = 650
    o += E((x0 + x1) / 2, 914, (x1 - x0) / 2 + 40, 26, "#00000040") + R(x0 - 22, top - 10, x1 - x0 + 44, 36, "#ffffff", 8) + R(x0 - 22, top + 14, x1 - x0 + 44, 8, "#c8423f", 4)
    o += R(x0, top + 26, x1 - x0, 236, "url(#redwood)") + "".join(R(x0 + 18 + k * 98, top + 44, 80, 200, "#00000018", 6, 'stroke="#ffffff55" stroke-width="3"') for k in range(6)) + R(x0, top + 262, x1 - x0, 14, "#4a1a1a")
    o += R(x0 + 40, top - 150, 150, 120, "#d9dde6", 10) + R(x0 + 48, top - 142, 134, 104, "#c5cad6", 6) + "".join(R(x0 + 260 + k * 30, top - 74 - (k % 2) * 16, 18, 66 + (k % 2) * 16, ("#e0526a", "#3f6fb6", "#ffffff", "#f2c04a")[k], 6) for k in range(4)) + R(x0 + 400, top - 40, 80, 30, "#f4e7c8", 4) + E(x1 - 120, top - 50, 22, 40, "#9fd0e8")
    return _png(o)


BUILD = {"shrine_grounds": lambda: (_shrine_back(), _shrine_front()), "sushi_bar": lambda: (_sushi_back(), _sushi_front()),
         "aquarium_hall": lambda: (_aqua_back(), _aqua_front()), "zoo_park": lambda: (_zoo_back(), _zoo_front()),
         "museum": lambda: (_museum_back(), _museum_front()), "salon": lambda: (_salon_back(), _salon_front())}
DYN = {"shrine_grounds": _shrine_dyn, "sushi_bar": _sushi_dyn, "aquarium_hall": _aqua_dyn, "zoo_park": _zoo_dyn,
       "museum": lambda Rr, fr, tt, seg: M3._glass_door(Rr, fr, "museum", tt, seg),
       "salon": lambda Rr, fr, tt, seg: M3._glass_door(Rr, fr, "salon", tt, seg)}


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
