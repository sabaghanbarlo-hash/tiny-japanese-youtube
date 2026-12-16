'''More character business for the story engine (shared by both channels): sweep, wipe, pour tea, type, take a selfie,
plus two held props: a rolling suitcase and a tea tray.

Script directions (everything after the name):
  > Yui sweeps [for 6]            a broom swings across the floor, dust puffs
  > Yui wipes the counter [for 5] a cloth rubs the counter
  > Yui pours tea [for 5]         a teapot tips over a cup (steam rises)
  > Yui types [for 6]             the back of a laptop on the counter, hands tapping
  > Haruka takes a selfie [for 5] phone held up at arm's length, peace sign, camera flash
  > Haruka holds a suitcase       a rolling suitcase beside her (also: carries / pulls a suitcase, luggage)
  > Yui holds a tray              a tray with a teapot and cups carried in front

Hooked into rigsvg._act (actions), rigsvg._prop_hand / _prop_front (props) and acting's verb tables by patch_engine.py.
'''
import math

H = lambda c: "#%02x%02x%02x" % tuple(c)


def _fo(c, o):
    return f'fill="{c}" fill-opacity="{o:.2f}"'


def act_extra(kind, detail, tr, u, sk):
    '''Same contract as rigsvg._act: dict(surface, tools, A, B) or None if the kind is not ours.'''
    import rigsvg as RV
    rr, ell, poly, line, S_ = RV.rrect, RV.ell, RV.poly, RV.line, RV._surface
    w = 2 * math.pi * tr / 1.3
    if kind == "sweep":
        th = math.radians(6 + 26 * math.sin(w))
        d = (math.sin(th), math.cos(th)); pp = (math.cos(th), -math.sin(th))
        ax, ay = 300, 640
        bx, by = ax + 64 * d[0], ay + 64 * d[1]
        top = (ax - 130 * d[0], ay - 130 * d[1])
        L = (925 - ay) / d[1]
        bot = (ax + L * d[0], ay + L * d[1])
        b0 = (bot[0] - 46 * pp[0], bot[1] - 46 * pp[1]); b1 = (bot[0] + 46 * pp[0], bot[1] + 46 * pp[1])
        b2 = (b1[0] + 20 * d[0] + 12 * pp[0], b1[1] + 20 * d[1] + 12 * pp[1]); b3 = (b0[0] + 20 * d[0] - 12 * pp[0], b0[1] + 20 * d[1] - 12 * pp[1])
        t = line([top, bot], H((160, 111, 61)), 11) + poly([b0, b1, b2, b3], H((226, 185, 78))) + "".join(line([(bot[0] + k * 17 * pp[0], bot[1] + 4), (bot[0] + k * 21 * pp[0] + 6 * d[0], bot[1] + 24)], H((184, 138, 44)), 3) for k in (-2, -1, 0, 1, 2))
        sgn = -1 if math.cos(w) > 0 else 1
        for k in range(4):
            f = (tr * 1.1 + k / 4.0) % 1
            t += f'<circle cx="{bot[0] + sgn * (24 + 34 * f):.0f}" cy="{918 - 26 * f:.0f}" r="{6 + 9 * f:.0f}" {_fo("#d9cfbb", 0.7 * (1 - f))}/>'
        return dict(surface="", tools=t, A=(ax, ay), B=(bx, by))
    if kind == "wipe":
        x = 255 + 85 * math.sin(w * 1.1)
        s = S_("counter")
        t = "".join(line([(x - 70 - 22 * k, 646 - 3 * k), (x - 36 - 22 * k, 646 - 3 * k)], H((255, 255, 255)), 4) for k in range(2)) + rr((x - 40, 624, x + 40, 652), 10, H((178, 222, 240))) + rr((x - 40, 640, x + 40, 652), 8, H((140, 196, 222)))
        t += f'<circle cx="{x + 52 * math.copysign(1, -math.cos(w)):.0f}" cy="628" r="{3 + 2 * abs(math.sin(w * 2)):.1f}" fill="#ffffff" fill-opacity="0.8"/>'
        return dict(surface=s, tools=t, A=(214, 640), B=(x + 8, 630))
    if kind == "pour":
        p = max(0.0, min(1.0, 1.6 * math.sin(2 * math.pi * tr / 4.6)))
        cx, cy = 338, 548
        pivot = (cx + 52, cy)
        ang = -24 * p

        def rot(px, py):
            a = math.radians(ang); dx, dy = px - pivot[0], py - pivot[1]
            return pivot[0] + dx * math.cos(a) - dy * math.sin(a), pivot[1] + dx * math.sin(a) + dy * math.cos(a)
        tipx, tipy = rot(cx - 78, cy - 8)
        s = S_("table")
        cup = rr((222, 626, 280, 652), 12, H((250, 250, 252))) + ell((206, 646, 296, 660), H((226, 228, 236))) + ell((226, 624, 276, 636), H((200, 128, 60)))
        pot = (f'<g transform="rotate({ang:.1f} {pivot[0]} {pivot[1]})">' + ell((cx - 62, cy - 40, cx + 62, cy + 42), H((96, 134, 176))) +
               poly([(cx - 58, cy - 6), (cx - 90, cy - 22), (cx - 82, cy - 2), (cx - 54, cy + 14)], H((96, 134, 176))) + rr((cx - 34, cy - 54, cx + 34, cy - 38), 6, H((70, 104, 146))) +
               ell((cx - 8, cy - 66, cx + 8, cy - 52), H((70, 104, 146))) + f'<path d="M{cx + 58} {cy - 22} q40 6 4 50" fill="none" stroke="{H((70, 104, 146))}" stroke-width="10" stroke-linecap="round"/></g>')
        stream = line([(tipx, tipy), (252, 630)], H((200, 128, 60)), 6) if p > 0.25 else ""
        steam = "".join(f'<circle cx="{246 + 8 * math.sin(tr * 2 + k):.0f}" cy="{616 - 70 * ((tr * 0.5 + k / 3) % 1):.0f}" r="{8 + 10 * ((tr * 0.5 + k / 3) % 1):.0f}" {_fo("#ffffff", 0.5 * (1 - ((tr * 0.5 + k / 3) % 1)))}/>' for k in range(3))
        return dict(surface=s, tools=cup + stream + pot + steam, A=(300, 616), B=(cx + 62, cy + 10))
    if kind == "type":
        a, b = 6 * math.sin(w * 3), 6 * math.sin(w * 3 + 2.1)
        s = S_("counter")
        t = (rr((160, 632, 400, 652), 8, H((176, 182, 194))) + poly([(180, 634), (380, 634), (366, 508), (194, 508)], H((200, 205, 215))) + rr((186, 514, 374, 524), 4, H((176, 182, 194))) +
             f'<circle cx="280" cy="574" r="14" fill="{H((150, 156, 170))}"/>' + ell((246, 640, 314, 652), H((120, 126, 140))))
        return dict(surface=s, tools=t, A=(232, 640 + a), B=(332, 640 + b))
    if kind == "selfie":
        bx, by = 455, 345
        ph = (tr % 2.4) / 2.4
        flash = 0.55 <= ph < 0.66
        skc = H(sk) if sk else H((255, 224, 205))
        t = line([(110, 332), (98, 300)], skc, 9) + line([(110, 332), (126, 298)], skc, 9)
        t += rr((bx - 24, by - 92, bx + 24, by - 8), 10, H((44, 50, 69))) + f'<circle cx="{bx}" cy="{by - 70}" r="9" fill="#14181f"/><circle cx="{bx}" cy="{by - 70}" r="4" fill="#4a5a8a"/><circle cx="{bx + 13}" cy="{by - 82}" r="3" fill="#fff4c4"/>'
        if flash:
            t += f'<circle cx="{bx}" cy="{by - 60}" r="120" {_fo("#ffffff", 0.75)}/><circle cx="{bx}" cy="{by - 60}" r="52" {_fo("#ffffff", 0.95)}/>'
        return dict(surface="", tools=t, A=(110, 345), B=(bx, by))
    return None


def prop_hand(p):
    '''Held beside the character on the right forearm (origin = elbow): a rolling suitcase.'''
    if p == "suitcase":
        return ('<rect x="-4" y="96" width="8" height="74" rx="3" fill="#8f96a2"/><rect x="-16" y="90" width="32" height="14" rx="6" fill="#4a4f58"/>'
                '<rect x="-52" y="166" width="104" height="152" rx="16" fill="#c8423f" stroke="#8a2a2a" stroke-width="5"/>'
                '<rect x="-52" y="226" width="104" height="10" fill="#8a2a2a"/><rect x="-14" y="246" width="28" height="20" rx="4" fill="#e8c06a"/>'
                '<path d="M-34 166V318M34 166V318" stroke="#a8322f" stroke-width="5" opacity="0.7"/>'
                '<circle cx="-34" cy="326" r="11" fill="#2b2f36"/><circle cx="34" cy="326" r="11" fill="#2b2f36"/>')
    return None


def prop_front(p):
    '''Carried in front with both hands (hands at (236,612) and (324,612)): a tray with a teapot and two cups.'''
    if p == "tray":
        return ('<rect x="170" y="602" width="220" height="16" rx="7" fill="#b57d4a" stroke="#8a5c3c" stroke-width="3"/>'
                '<ellipse cx="270" cy="578" rx="40" ry="26" fill="#6086b0"/><rect x="246" y="548" width="48" height="12" rx="5" fill="#46688e"/><path d="M232 570l-26-10 4 18 24 6z" fill="#6086b0"/>'
                '<path d="M306 566q30 4 4 32" fill="none" stroke="#46688e" stroke-width="8" stroke-linecap="round"/>'
                '<rect x="332" y="578" width="34" height="24" rx="8" fill="#fafafc" stroke="#d9d9e2" stroke-width="2"/><rect x="190" y="580" width="34" height="22" rx="8" fill="#fafafc" stroke="#d9d9e2" stroke-width="2"/>')
    return None
