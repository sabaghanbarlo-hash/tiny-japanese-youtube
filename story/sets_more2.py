'''Even more rich rooms (shared by both channels): school_room (classroom with a teacher's desk) and train_car (commuter train).

Plugs into sets.py after sets_more.py (install() at the bottom of sets.py).
  school_room - blackboard, shelf, windows, student desks, sliding door; the teacher's desk is a FRONT layer (stand behind it).
  train_car   - seats, straps, four windows with SCROLLING scenery, double doors that open onto a platform.
Extra directions:  "> the train stops" / "> the train starts"  (scenery slows / speeds up),  "> the door opens" (school door, train doors).
'''
import re
import sets as S
import sets_more as M
from sets import R, P, E, Ln, _png, _lin, W, H
from PIL import Image

SCENES = {
    "school_room": dict(top=(238, 230, 200), bot=(169, 195, 162), floor=(210, 172, 124), table=(150, 100, 60), edge=(110, 74, 48)),
    "train_car": dict(top=(223, 227, 230), bot=(201, 206, 212), floor=(90, 95, 104), table=(58, 99, 168), edge=(40, 70, 120)),
}
KEYWORDS = {
    "school_room": ["school room", "homeroom", "lecture room", "がっこうの きょうしつ", "salle de classe"],
    "train_car": ["train car", "train carriage", "commuter train", "subway car", "でんしゃ", "rame de métro", "wagon"],
}
ALIASES = {
    "school room": "school_room", "school_room": "school_room", "homeroom": "school_room", "lecture room": "school_room", "salle de classe": "school_room",
    "train car": "train_car", "train_car": "train_car", "train carriage": "train_car", "commuter train": "train_car", "subway car": "train_car", "wagon": "train_car",
}
LANDMARKS = {
    "school_room": {"entrance": 0.09, "door": 0.09, "shelf": 0.22, "blackboard left": 0.33, "desk left": 0.43, "desk": 0.52, "desk right": 0.6, "blackboard right": 0.7, "window": 0.88},
    "train_car": {"door": 0.5, "left window": 0.22, "right window": 0.78, "seat left": 0.3, "seat right": 0.7, "left end": 0.08, "right end": 0.92},
}
INDOOR_FRONT = {"school_room": (800, 1180)}
WINS = [(150, 200, 290, 280), (480, 200, 290, 280), (1150, 200, 290, 280), (1480, 200, 290, 280)]     # train windows (x, y, w, h)

DEFS = (M.MORE_DEFS + _lin("board", "#2f5a48", "#244a3a") + _lin("sunsky", "#cfe6f7", "#f7f2df") + _lin("trainsky", "#9fc6ea", "#eef4f8") +
        _lin("seat", "#3f6fb6", "#2d559a") + _lin("rubber", "#6a707a", "#4d525b") + _lin("alum", "#e2e6ea", "#b9c0c8"))


def _school_back():
    o = "<defs>" + DEFS + "</defs>"
    o += R(0, 0, W, 780, "#efe7c9") + R(0, 0, W, 52, "#f8f4e6") + R(0, 52, W, 6, "#00000014")
    o += R(0, 540, W, 244, "#a9c3a2") + "".join(R(k, 566, 150, 190, "none", 4, 'stroke="#8fae88" stroke-width="4"') for k in range(30, W, 190)) + R(0, 530, W, 16, "#8a5c3c")
    o += R(44, 112, 316, 668, "#6b4630") + R(60, 128, 284, 640, "#b98655") + R(104, 170, 196, 170, "#cfe3f1") + Ln(202, 170, 202, 340, "#6b4630", 6) + Ln(104, 255, 300, 255, "#6b4630", 6)
    o += R(90, 400, 224, 330, "#a4713f", 6) + R(288, 470, 10, 90, "#d9d2c3", 4) + R(120, 64, 164, 36, "#f4efe0", 4, 'stroke="#6b4630" stroke-width="3"') + R(140, 76, 124, 6, "#6b4630", 3) + R(140, 88, 84, 5, "#6b4630", 3)
    o += R(40, 774, 330, 14, "#4b2f1c")
    o += R(400, 220, 150, 300, "#8a5c3c", 6) + "".join(R(410, 232 + r * 94, 130, 8, "#6b4630", 2) for r in range(3)) + "".join(R(410, 232 + r * 94 - 62, 130, 62, "#00000020") for r in range(3))
    for r in range(3):
        for k in range(7):
            o += R(412 + k * 18, 232 + r * 94 - 58 + (k % 3) * 6, 14, 56 - (k % 3) * 6, ("#c8423f", "#3f6fb6", "#e0a24c", "#5d8a4c", "#8a6aa8", "#d9a572", "#2f3b55")[(k + r) % 7], 2)
    o += R(570, 130, 780, 336, "#8a5c3c", 10) + R(584, 144, 752, 308, "url(#board)", 4)
    for yy, ww in ((190, 420), (240, 540), (290, 300), (340, 470)):
        o += Ln(620, yy, 620 + ww, yy, "#f1ece0", 7, 'opacity="0.85"')
    o += Ln(1100, 190, 1280, 190, "#f1ece0", 6, 'opacity="0.7"') + E(1210, 330, 46, 46, "none", 'stroke="#f1ece0" stroke-width="6" opacity="0.8"') + Ln(1160, 400, 1260, 400, "#f1ece0", 6, 'opacity="0.7"')
    o += R(570, 458, 780, 14, "#6b4630", 4) + R(640, 452, 40, 8, "#f1ece0", 3) + R(700, 452, 24, 8, "#e8a0b0", 3) + R(1200, 444, 70, 16, "#c9a070", 3)
    o += E(960, 90, 42, 42, "#6b4630") + E(960, 90, 34, 34, "#fffdf6") + Ln(960, 90, 960, 62, "#2e2420", 4) + Ln(960, 90, 982, 100, "#2e2420", 4) + E(960, 90, 4, 4, "#2e2420")
    o += R(1390, 160, 120, 170, "#6b4630", 4) + R(1400, 170, 100, 150, "#cfe3f1") + E(1430, 220, 22, 16, "#7bb36b") + E(1470, 260, 26, 20, "#9ac46a") + E(1440, 290, 12, 10, "#7bb36b")
    o += R(1540, 150, 350, 370, "#d9d2c3") + R(1556, 166, 318, 338, "url(#sunsky)") + E(1650, 420, 60, 60, "#6aa05a") + E(1730, 400, 70, 66, "#5d8a4c") + E(1810, 430, 56, 56, "#7aa968") + R(1556, 470, 318, 34, "#7aa968")
    o += Ln(1715, 166, 1715, 504, "#d9d2c3", 8) + "".join(R(1556, 166 + k * 18, 318, 12, "#efe7c9", 2, 'opacity="0.95"') for k in range(5)) + R(1530, 512, 370, 16, "#bdb5a4", 5)
    for dx in (1480, 1700):
        o += R(dx, 650, 190, 16, "#b57d4a", 4) + R(dx + 10, 666, 8, 118, "#6b6b74") + R(dx + 172, 666, 8, 118, "#6b6b74") + R(dx + 20, 730, 150, 8, "#8f96a2", 3) + R(dx + 50, 620, 90, 30, "#f4eedc", 3) + R(dx + 60, 626, 70, 5, "#3f6fb6")
    o += S._floor_planks(778, base="url(#floorlt)", line="#8a6a45")
    o += E(1000, 800, 520, 22, "#00000028")
    return _png(o)


def _school_front():
    o = "<defs>" + DEFS + "</defs>"
    x0, x1 = INDOOR_FRONT["school_room"]
    top = 654
    o += E((x0 + x1) / 2, 912, (x1 - x0) / 2 + 40, 26, "#00000040")
    o += R(x0 - 24, top - 10, x1 - x0 + 48, 36, "#c28a52", 8) + R(x0 - 24, top - 10, x1 - x0 + 48, 8, "#e2b886", 6)
    o += R(x0, top + 26, x1 - x0, 232, "url(#cwood)") + R(x0 + 20, top + 50, 150, 176, "#00000014", 6, 'stroke="#8a5c3c" stroke-width="4"') + R(x0 + 190, top + 50, 168, 82, "#00000014", 6, 'stroke="#8a5c3c" stroke-width="4"') + R(x0 + 190, top + 144, 168, 82, "#00000014", 6, 'stroke="#8a5c3c" stroke-width="4"')
    o += E(x0 + 262, top + 82, 6, 6, "#d9b062") + E(x0 + 262, top + 184, 6, 6, "#d9b062") + R(x0, top + 258, x1 - x0, 14, "#4b2f1c")
    o += R(x0 + 30, top - 40, 8, 40, "#6b4630") + E(x0 + 34, top - 90, 50, 50, "#3f6fb6") + f'<path d="M{x0 + 6} {top - 100} q18 -22 38 -6 q14 14 -2 30 q-22 8 -34 -8z" fill="#7bb36b"/>' + E(x0 + 52, top - 70, 16, 12, "#7bb36b") + f'<path d="M{x0 - 14} {top - 90} q48 36 96 0" stroke="#6b4630" stroke-width="5" fill="none"/>'
    o += P([(x0 + 150, top - 6), (x0 + 290, top - 6), (x0 + 280, top - 96), (x0 + 160, top - 96)], "#c9ced8") + R(x0 + 160, top - 12, 130, 8, "#aab0bf", 3) + E(x0 + 225, top - 54, 9, 9, "#8f96a2")
    o += R(x0 + 310, top - 34, 90, 12, "#c8423f", 2) + R(x0 + 316, top - 46, 80, 12, "#3f6fb6", 2) + R(x0 + 322, top - 58, 70, 12, "#e0a24c", 2) + E(x0 + 340, top - 72, 14, 14, "#d94c4c") + R(x0 + 338, top - 90, 3, 10, "#5a3a22")
    o += R(x1 - 120, top - 44, 40, 40, "#f4eedc", 8) + R(x1 - 84, top - 34, 14, 20, "none", 7, 'stroke="#f4eedc" stroke-width="5"')
    return _png(o)


def _train_back():
    o = "<defs>" + DEFS + "</defs>"
    o += R(0, 0, W, 112, "#eceff2") + R(200, 40, 640, 16, "#ffffff") + R(1080, 40, 640, 16, "#ffffff") + R(0, 112, W, 668, "#dfe3e6") + R(0, 108, W, 8, "#00000018")
    o += R(0, 118, W, 10, "url(#alum)") + "".join(R(k, 124, 10, 8, "#8f96a2") for k in range(60, W, 160))
    for i, (x, y, w, h) in enumerate(WINS):
        o += R(x - 16, y - 16, w + 32, h + 32, "#2b2f36", 14) + R(x, y, w, h, "url(#trainsky)", 6)
        o += R(x - 20, y - 76, w + 40, 46, ("#f2c04a", "#e0526a", "#5d8a4c", "#3f6fb6")[i], 4) + R(x - 10, y - 66, w + 20, 26, "#ffffffcc", 3) + R(x, y - 60, w * 0.6, 8, "#2b2f36", 3) + R(x, y - 46, w * 0.4, 6, "#2b2f36", 3)
    o += R(0, 500, W, 280, "#c9ced4") + R(0, 496, W, 8, "#00000018")
    for sx in (130, 1130):
        o += R(sx, 520, 660, 140, "url(#seat)", 18) + R(sx, 650, 660, 92, "#2d559a", 14) + R(sx, 736, 660, 44, "#2b2f36", 8)
        for k in range(1, 5):
            o += Ln(sx + k * 132, 540, sx + k * 132, 740, "#1f3d75", 4, 'opacity="0.7"')
        o += R(sx + 2, 520, 656, 14, "#ffffff22", 6)
    for px in (140, 780, 1140, 1780):
        o += R(px - 5, 128, 10, 652, "url(#alum)", 4)
    o += R(796, 126, 328, 656, "#2b2f36") + R(808, 138, 304, 644, "#9aa1ab") + R(820, 196, 134, 250, "#cfe3f1") + R(966, 196, 134, 250, "#cfe3f1") + Ln(960, 138, 960, 780, "#2b2f36", 8)
    o += R(808, 138, 304, 50, "#2f3b55") + "".join(E(838 + k * 40, 163, 9, 9, ("#f2c04a", "#e0526a", "#7bb36b", "#9fd0e8", "#f4a6bd", "#ffffff", "#f2c04a")[k]) for k in range(7)) + Ln(838, 163, 1082, 163, "#ffffff88", 4)
    o += R(796, 772, 328, 10, "#f2c04a")
    o += R(0, 780, W, 300, "url(#rubber)")
    for yy, sw in ((810, 2), (860, 3), (940, 4), (1040, 5)):
        o += Ln(0, yy, W, yy, "#3a3e46", sw, 'opacity="0.5"')
    o += R(0, 780, W, 10, "#00000040") + R(780, 800, 360, 8, "#f2c04a", 0, 'opacity="0.9"')
    o += E(960, 806, 900, 20, "#00000030")
    return _png(o)


def _train_front():
    o = "<defs>" + DEFS + "</defs>"
    for x in (240, 400, 560, 720, 1200, 1360, 1520, 1680):
        o += Ln(x, 128, x, 238, "#2b2f36", 4) + f'<path d="M{x - 18} 238 q18 44 36 0" fill="none" stroke="{("#f2c04a", "#ffffff")[(x // 160) % 2]}" stroke-width="12" stroke-linecap="round"/>' + R(x - 6, 124, 12, 12, "#8f96a2", 3)
    return _png(o)


BUILD = {"school_room": lambda: (_school_back(), _school_front()), "train_car": lambda: (_train_back(), _train_front())}


def _slide(Rr, fr, scene, tt, seg, key, rect, pw, opening_svg, panel_svg):
    k = S.door_k(Rr.B["stage"], tt)
    if k <= 0.001:
        return
    x, y, w, h = rect
    opening = S._layer((key, "o"), lambda: _png("<defs>" + DEFS + "</defs>" + opening_svg, w, h))
    panel = S._layer((key, "p"), lambda: _png("<defs>" + DEFS + "</defs>" + panel_svg, pw, h))
    og = S._graded(scene, key + "_o", opening, seg, tt); pg = S._graded(scene, key + "_p", panel, seg, tt)
    fr.paste(og, (x, y), og); fr.paste(pg, (x, y), pg); fr.paste(pg, (int(x + pw - k * pw), y), pg)


def _school_dyn(Rr, fr, tt, seg):
    _slide(Rr, fr, "school_room", tt, seg, "school_door", (60, 128, 284, 640), 142,
           R(0, 0, 284, 640, "#d9d2c3") + R(0, 0, 284, 80, "#bdb5a4") + R(30, 120, 224, 520, "#e7e0cc") + R(100, 380, 84, 260, "#a79f8d") + R(0, 560, 284, 80, "#8a8272"),
           R(0, 0, 142, 640, "#b98655") + R(0, 0, 8, 640, "#6b4630") + R(134, 0, 8, 640, "#6b4630") + R(24, 42, 94, 170, "#cfe3f1") + R(24, 272, 94, 330, "#a4713f", 6) + R(116, 340, 10, 90, "#d9d2c3", 4))


_OFF = {}


def _train_offset(stage, tt):
    '''Distance the scenery has scrolled by time tt (speed eases to 0 on "the train stops" and back up on "starts").
    Cached per stage so each frame only integrates the time since the previous frame.'''
    ev = sorted((t0, v) for t0, k, v in getattr(stage, "sets", []) if k == "train")
    c = _OFF.get(id(stage))
    if c is None or c[0] > tt or c[2] != len(ev):
        c = [0.0, 0.0, len(ev)]
    t, off = c[0], c[1]
    dt = 0.1
    while t < tt:
        sp = 1.0
        for t0, v in ev:
            if t0 <= t:
                sp = max(0.0, 1 - (t - t0) / 2.5) if v == "stop" else min(1.0, (t - t0) / 2.5)
        off += sp * dt * 420
        t += dt
    _OFF[id(stage)] = [t, off, len(ev)]
    return off


def _scenery_layers():
    far = _png("<defs>" + DEFS + "</defs>" + "".join(R(40 + k * 150, 150 - (k * 37) % 70, 110, 140 + (k * 37) % 70, ("#a9b8cf", "#9fb0c8", "#b4c1d6")[k % 3]) + "".join(R(52 + k * 150 + (j % 3) * 30, 168 - (k * 37) % 70 + (j // 3) * 30, 14, 16, "#f3e7b8", 0, 'opacity="0.55"') for j in range(9)) for k in range(6)), 960, 280)
    near = _png("<defs>" + DEFS + "</defs>" + R(0, 232, 640, 48, "#4d6b52") + R(60, 120, 8, 120, "#4b3a2e") + Ln(60, 130, 700, 142, "#2b2b30", 3) + Ln(-580, 142, 60, 130, "#2b2b30", 3) +
                R(220, 150, 150, 90, "#d9c7a5") + P([(210, 150), (380, 150), (295, 100)], "#b3563f") + R(260, 180, 30, 60, "#6b4630") + R(310, 176, 36, 30, "#8fa6c0") +
                R(460, 170, 110, 70, "#e6d9bd") + P([(450, 170), (580, 170), (515, 126)], "#5a6a80") + E(110, 190, 46, 50, "#5d8a4c") + R(104, 220, 12, 20, "#4b3a2e"), 640, 280)
    from PIL import ImageDraw
    mask = Image.new("L", (W, 280), 0)
    d = ImageDraw.Draw(mask)
    for x, y, w, h in WINS:
        d.rounded_rectangle((x, 0, x + w, h), 6, fill=255)
    return far, near, mask


def _tile(strip, tile, shift, tw):
    '''Paste a horizontally repeating tile onto the strip, shifted left by `shift` px.'''
    x = -shift
    while x < W:
        strip.alpha_composite(tile, (int(x), 0)) if x >= 0 else strip.alpha_composite(tile.crop((int(-x), 0, tw, tile.height)), (0, 0)) if x + tw > 0 else None
        x += tw


def _train_dyn(Rr, fr, tt, seg):
    far, near, mask = S._layer("train_scn", _scenery_layers)
    off = _train_offset(Rr.B["stage"], tt)
    strip = Image.new("RGBA", (W, 280), (0, 0, 0, 0))
    strip.alpha_composite(S._layer("train_sky", lambda: _png("<defs>" + DEFS + "</defs>" + R(0, 0, W, 280, "url(#trainsky)"), W, 280)))
    _tile(strip, far, int(off * 0.25) % 960, 960)
    _tile(strip, near, int(off) % 640, 640)
    g = S._graded("train_car", "scn", strip, seg, tt)
    fr.paste(g, (0, WINS[0][1]), mask)
    _slide_pair(Rr, fr, tt, seg)


def _slide_pair(Rr, fr, tt, seg):
    k = S.door_k(Rr.B["stage"], tt)
    if k <= 0.001:
        return
    x, y, w, h = 808, 138, 304, 644
    opening = S._layer("train_open", lambda: _png("<defs>" + DEFS + "</defs>" + R(0, 0, w, h, "url(#trainsky)") + R(0, 380, w, 264, "#c9c2b0") + R(0, 370, w, 14, "#f2c04a") + R(210, 40, 10, 360, "#6b6f78") + R(150, 70, 130, 60, "#2f3b55", 4) + R(166, 86, 98, 8, "#ffffff", 3) + R(166, 104, 60, 8, "#f2c04a", 3), w, h))
    panel = S._layer("train_pan", lambda: _png("<defs>" + DEFS + "</defs>" + R(0, 0, 148, h, "#9aa1ab") + R(12, 58, 124, 250, "#cfe3f1") + R(0, 0, 6, h, "#2b2f36") + R(142, 0, 6, h, "#2b2f36"), 148, h))
    og = S._graded("train_car", "train_o", opening, seg, tt); pg = S._graded("train_car", "train_p", panel, seg, tt)
    fr.paste(og, (x, y), og)
    pw = max(4, int(148 * (1 - k)))
    sq = pg.resize((pw, h), Image.BILINEAR)
    fr.paste(sq, (x, y), sq); fr.paste(sq, (x + w - pw, y), sq)


DYN = {"school_room": _school_dyn, "train_car": _train_dyn}


def install():
    S.SCENES.update(SCENES); S.KEYWORDS.update(KEYWORDS); S.ALIASES.update(ALIASES); S.LANDMARKS.update(LANDMARKS)
    S.INDOOR_FRONT.update(INDOOR_FRONT); S.BUILD.update(BUILD)
    old_dyn, old_ev = S.dynamic, S.parse_event

    def dynamic(Rr, fr, scene, tt, seg):
        if scene in DYN:
            DYN[scene](Rr, fr, tt, seg)
        else:
            old_dyn(Rr, fr, scene, tt, seg)

    def parse_event(text):
        t = text.strip().rstrip(".").lower()
        m = re.match(r"^the\s+train\s+(stops|starts|arrives|leaves|pulls in|pulls out|slows down|speeds up)$", t)
        if m:
            return "train", ("stop" if m[1] in ("stops", "arrives", "pulls in", "slows down") else "go"), 1.0
        return old_ev(text)
    S.dynamic, S.parse_event = dynamic, parse_event
