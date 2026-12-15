'''A dining table (front layer) on the right side of the coffee shop, restaurant and sushi bar, so eating happens at a real table:
the character walks to it and stands behind it (as if seated), instead of a table appearing out of nowhere.
Spots: "table" and "table right" (two people fit). Installed after sets_more5 (see the bottom of sets.py).
'''
import sets as S
import sets_more3 as M3
from sets import R, E, Ln, _png, W

X0, X1, TOP = 1310, 1920, 650
LOOK = {"coffee_shop": ("#f4eedc", "#c8423f", "cafe"), "restaurant": ("#f4eedc", "#a8423a", "bowls"), "sushi_bar": ("#b57d4a", "#8a5c3c", "bowls")}


def _table(scene):
    cloth, edge, items = LOOK[scene]
    o = "<defs>" + M3.D + "</defs>"
    o += E((X0 + X1) / 2, 912, (X1 - X0) / 2, 26, "#00000040")
    o += R(X0 - 20, TOP - 8, X1 - X0 + 40, 36, cloth, 8) + R(X0 - 20, TOP + 16, X1 - X0 + 40, 8, edge, 4)
    o += R(X0, TOP + 26, X1 - X0, 232, cloth) + "".join(R(X0 + 20 + k * 62, TOP + 26, 8, 232, "#00000012") for k in range(int((X1 - X0) // 62)))
    o += R(X0, TOP + 236, X1 - X0, 24, edge) + R(X0, TOP + 258, X1 - X0, 12, "#00000030")
    if items == "cafe":
        o += R(1390, TOP - 40, 44, 34, "#fafafc", 8) + R(1430, TOP - 32, 14, 18, "none", 7, 'stroke="#fafafc" stroke-width="5"') + E(1412, TOP - 6, 34, 9, "#e6e8ee")
        o += R(1560, TOP - 30, 150, 12, "#d9a572", 6) + E(1600, TOP - 40, 20, 12, "#e0a24c") + E(1660, TOP - 40, 20, 12, "#c28a52")
        o += R(1800, TOP - 52, 18, 44, "#e0f0f7", 8, 'opacity="0.9"') + R(1806, TOP - 62, 6, 14, "#7bb36b", 3)
    else:
        o += E(1420, TOP - 6, 46, 11, "#f4f1ea") + f'<path d="M1376 {TOP - 8} q44 46 88 0z" fill="#f4f1ea"/>' + R(1560, TOP - 46, 60, 40, "#f4e7c8", 4) + Ln(1570, TOP - 30, 1610, TOP - 30, "#6b4630", 4) + R(1820, TOP - 52, 18, 44, "#e0f0f7", 8, 'opacity="0.9"')
    return _png(o)


def install():
    for scene in LOOK:
        old = S.BUILD[scene]

        def build(old=old, scene=scene):
            bg, fg = old()
            fg = fg.copy(); fg.alpha_composite(_table(scene))
            return bg, fg
        S.BUILD[scene] = build
        lm = S.LANDMARKS[scene]
        lm["table"] = 0.74; lm["table right"] = 0.93
        if scene != "sushi_bar" and "corner" in lm:
            lm["corner"] = 0.07
