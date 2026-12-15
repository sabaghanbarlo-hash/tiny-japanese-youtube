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
    '''Where the others will be standing (their last scheduled position), if they are on stage.'''
    out = []
    for o in stage.start_x:
        if o == nm:
            continue
        v_final = stage.vis[o][-1][1] if stage.vis[o] else stage.start_vis[o]
        if not (stage.vis_at(o, t) or v_final):
            continue
        fx = stage.moves[o][-1][3] if stage.moves[o] else stage.start_x[o]
        if -50 <= fx <= stage.W + 50:
            out.append(fx)
    return out


def free_x(stage, nm, t, x1):
    W = stage.W
    if x1 < LO - 1 or x1 > W - HI_PAD + 1:          # walking off screen: leave alone
        return x1
    others = _finals(stage, nm, t)
    if not others:
        return x1
    cur = stage.x_at(nm, t)
    x = x1
    for _ in range(8):
        near = [fx for fx in others if abs(x - fx) < GAP - 1]
        if not near:
            return max(LO, min(W - HI_PAD, x))
        fx = min(near, key=lambda f: abs(x - f))
        side = 1 if (cur > fx or (cur == fx and x >= fx)) else -1        # stop on the side we came from
        x = fx + side * GAP
        if x < LO or x > W - HI_PAD:
            x = fx - side * GAP
        x = max(LO, min(W - HI_PAD, x))
    return x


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
    '''Extras that start on stage (they speak or act without entering) used to share one spot: spread them around the middle.'''
    ex = [nm for nm in getattr(stage, "_ex_order", []) if stage.start_vis.get(nm)]
    if not ex:
        return
    W = stage.W
    n = len(ex)
    slots = [W / 2 + (i - (n - 1) / 2) * (GAP - 20) for i in range(n)]
    mains = [stage.start_x[m] for m in stage.start_x if stage.start_vis[m] and m not in ex]
    for nm, sx in zip(ex, slots):
        x = sx
        for _ in range(6):
            near = [m for m in mains if abs(x - m) < GAP - 60]
            if not near:
                break
            m = min(near, key=lambda a: abs(x - a))
            x = m + (GAP if x >= m else -GAP)
        stage.start_x[nm] = max(LO, min(W - HI_PAD, x))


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
        if all(abs(lm[s] * stage.W - fx) >= GAP - 1 for fx in others):
            pick = s; break
    sx = lm[pick] * stage.W
    wd = 0.0
    if abs(stage.x_at(nm, t) - sx) > 120:
        wd = stage._move(nm, t, sx)
    return wd, "~ns"
