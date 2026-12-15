'''Staging logic for the story engine (shared by both channels): nobody stands on anybody, and activities happen at real fixtures.

  * free_x / mark_lane / lane_at : a walk never ends within GAP pixels of another person (it stops on the side the mover came from),
    and a walk that crosses someone runs in a "front lane" (a little closer to the camera) instead of through them.
  * spread_extras                : extras that start on stage without entering are spread out (they all used to start at the same x).
  * station                      : chopping, stirring, frying, eating, wiping, pouring, typing are done at a fixture of the room
    (the island, a counter, a table). The character first walks there; the fake counter that the character drawing adds is switched off.
'''
GAP = 340            # px between character centres (a character is about 380 px wide, 230 of it body)
LO, HI_PAD = 170, 170
LANE_PX = 34

# activity -> spots of the room where it happens (first free one is used). Spots must exist in the room's LANDMARKS and sit behind its front layer.
_ISL = ["kitchen left", "kitchen right"]
_BAR = ["counter", "counter left", "counter right"]
_TBL = ["table", "table right"]
STATIONS = {
    "apartment":   {"cook": _ISL, "eat": _ISL, "work": _ISL},
    "coffee_shop": {"cook": _BAR, "eat": _TBL, "work": _BAR},
    "restaurant":  {"cook": _BAR, "eat": _TBL, "work": _BAR},
    "sushi_bar":   {"cook": _BAR, "eat": _TBL, "work": _BAR},
    "inn_room":    {"eat": ["table"], "work": ["table"]},
    "inn":         {"work": ["desk"]},
    "boulangerie": {"cook": ["counter"], "work": ["counter"]},
    "shop":        {"work": ["counter"]},
    "station":     {"work": ["window"]},
    "clinic":      {"work": ["reception"]},
    "museum":      {"work": ["desk"]},
    "salon":       {"work": ["counter"]},
    "school_room": {"work": ["desk"]},
    "market":      {"work": ["stall"]},
}
ACT_CLASS = {"chop": "cook", "stir": "cook", "fry": "cook", "meal": "eat", "wipe": "work", "pour": "work", "type": "work"}


def _finals(stage, nm, t):
    '''{name: where it will be standing} for the others who are on stage at time t.'''
    out = {}
    for o in stage.start_x:
        if o == nm or not stage.vis_at(o, t):
            continue
        fx = stage.moves[o][-1][3] if stage.moves[o] else stage.start_x[o]
        if -50 <= fx <= stage.W + 50:
            out[o] = fx
    return out


def solve(pref, W, g=GAP):
    '''Positions for people in order, as close as possible to where they want to be, at least g apart, inside the screen.
    pref: list of (key, x). Returns {key: x}. (Pool-adjacent-violators on x_i - i*g; shrinks g if the room is too small.)'''
    pref = sorted(pref, key=lambda p: p[1]); n = len(pref)
    if n == 0:
        return {}
    lo, hi = LO, W - HI_PAD
    if n > 1:
        g = min(g, (hi - lo) / (n - 1))
    y = [p[1] - i * g for i, p in enumerate(pref)]
    blocks = []                                            # [sum, count]
    for v in y:
        blocks.append([v, 1])
        while len(blocks) > 1 and blocks[-2][0] / blocks[-2][1] > blocks[-1][0] / blocks[-1][1]:
            s2, c2 = blocks.pop(); blocks[-1][0] += s2; blocks[-1][1] += c2
    ys = []
    for sm, c in blocks:
        ys += [sm / c] * c
    xs = [v + i * g for i, v in enumerate(ys)]
    if xs[0] < lo:
        d = lo - xs[0]; xs = [x + d for x in xs]
    if xs[-1] > hi:
        d = xs[-1] - hi; xs = [x - d for x in xs]
    return {pref[i][0]: xs[i] for i in range(n)}


def free_x(stage, nm, t, x1):
    '''Where `nm` should end a walk that was aimed at x1, and which of the others have to step aside to make room: (x, {other: new_x}).'''
    W = stage.W
    if x1 < LO - 1 or x1 > W - HI_PAD + 1:          # walking off screen: leave alone
        return x1, {}
    others = _finals(stage, nm, t)
    if not others:
        return x1, {}
    if all(abs(x1 - fx) >= GAP - 1 for fx in others.values()):
        return x1, {}
    cur = stage.x_at(nm, t)
    x = x1                                            # first try: slide along to a free slot, on the side we came from
    for _ in range(8):
        near = [fx for fx in others.values() if abs(x - fx) < GAP - 1]
        if not near:
            return max(LO, min(W - HI_PAD, x)), {}
        fx = min(near, key=lambda f: abs(x - f))
        side = 1 if (cur > fx or (cur == fx and x >= fx)) else -1
        x = fx + side * GAP
        if x < LO or x > W - HI_PAD:
            x = fx - side * GAP
        x = max(LO, min(W - HI_PAD, x))
    pos = solve([(nm, x1)] + list(others.items()), W)   # no free slot: everybody shuffles aside a little
    shifts = {o: v for o, v in pos.items() if o != nm and abs(v - others[o]) > 25}
    return pos[nm], shifts


def mark_lane(stage, nm, t0, t1, x0, x1):
    '''If this walk passes through someone, mark it: the walker uses the front lane while crossing.'''
    if abs(x1 - x0) < 30 or t1 <= t0:
        return
    steps = 10
    for o in stage.start_x:
        if o == nm or not (stage.vis_at(o, t0) or (stage.vis[o] and stage.vis[o][-1][1])):
            continue
        prev = None
        for k in range(steps + 1):
            tt = t0 + (t1 - t0) * k / steps
            mx = x0 + (x1 - x0) * k / steps
            ox = stage.x_at(o, tt)
            d = mx - ox
            if prev is not None and prev * d < 0 and abs(ox) < stage.W + 100:
                stage.lanes[nm].append((t0, t1)); return
            prev = d if abs(d) > 1 else prev


def lane_at(stage, nm, t):
    for a, b in stage.lanes[nm]:
        if a <= t <= b:
            return max(0.0, min(1.0, (t - a) / 0.3, (b - t) / 0.3))
    return 0.0


def spread_extras(stage):
    '''People who start on stage (the two leads, plus extras that speak or act without entering) used to be placed independently,
    so extras all shared the centre. Lay everybody out together: leads near their usual places, extras around the middle.'''
    ex = [nm for nm in getattr(stage, "_ex_order", []) if stage.start_vis.get(nm)]
    W = stage.W
    pref = [(m, stage.start_x[m]) for m in stage.start_x if stage.start_vis[m] and m not in ex]
    k = len(ex)
    pref += [(nm, W / 2 + (i - (k - 1) / 2) * GAP) for i, nm in enumerate(ex)]
    if len(pref) < 2:
        return
    for nm, x in solve(pref, W).items():
        stage.start_x[nm] = x


def station(stage, nm, t, cls):
    '''Walk to the room's fixture for this activity. Returns (walk seconds, detail suffix); "~ns" switches the fake counter off.'''
    import acting
    spots = STATIONS.get(stage.scene, {}).get(cls)
    lm = acting.LANDMARKS.get(stage.scene, {})
    spots = [s for s in (spots or []) if s in lm]
    if not spots:
        return 0.0, ""
    others = _finals(stage, nm, t)
    pick = spots[0]
    for s in spots:
        if all(abs(lm[s] * stage.W - fx) >= GAP - 1 for fx in others.values()):
            pick = s; break
    sx = lm[pick] * stage.W
    wd = 0.0
    if abs(stage.x_at(nm, t) - sx) > 120:
        wd = stage._move(nm, t, sx)
    return wd, "~ns"
