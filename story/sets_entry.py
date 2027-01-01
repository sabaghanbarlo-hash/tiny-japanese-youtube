"""Entrance places: front_door (outside the house, where you ring) and genkan (inside, where shoes come off)."""
import sets as S
from sets import R, P, E, _png, W, H

SCENES = {"front_door": dict(top=(190, 224, 248), bot=(236, 244, 250), floor=(176, 172, 164), table=(150, 110, 76), edge=(112, 80, 56)),
          "genkan": dict(top=(244, 234, 216), bot=(230, 216, 194), floor=(150, 140, 130), table=(150, 110, 76), edge=(112, 80, 56))}
KEYWORDS = {"front_door": ["front door"], "genkan": ["genkan", "entryway", "げんかん"]}
ALIASES = {"front_door": "front_door", "front door": "front_door", "genkan": "genkan", "entryway": "genkan"}
LANDMARKS = {"front_door": {"entrance": 0.09, "gate": 0.2, "door": 0.6}, "genkan": {"entrance": 0.09, "shoe shelf": 0.2, "door": 0.6}}


def _outside():
    o = R(0, 0, W, 700, "#bfe0f6") + R(0, 150, W, 600, "#b5664c") + "".join(R((k % 2) * 60 + j * 120, 190 + k * 40, 112, 6, "#d89a7e") for k in range(14) for j in range(16)) + P([(0, 180), (W, 180), (W - 80, 60), (80, 60)], "#54606f")
    for x in (140, 520, 1300):
        o += R(x, 300, 260, 220, "#6d5a48", 6) + R(x + 14, 314, 232, 192, "#cfe8f4") + R(x + 124, 314, 12, 192, "#6d5a48")
    o += R(0, 750, W, 330, "#b0aca4") + "".join(R(x, 770, 150, 60, "#c4c0b8", 8) for x in range(40, W, 190))
    o += "".join(E(x, 730, 90, 60, "#5c9a52") for x in (60, 420, 1740, 1870))
    return _png(o)


def _inside():
    o = R(0, 0, W, 760, "#f0e4cc") + R(0, 700, W, 60, "#a97c54")                     # wall, raised wooden step
    o += R(0, 760, W, 320, "#8f867c") + "".join(R(x, 770, 4, 310, "#7c736a") for x in range(0, W, 170))
    o += R(120, 430, 360, 280, "#8a5c3c", 8) + "".join(R(136, 450 + k * 88, 328, 10, "#5f3f28") for k in range(3))
    for k, c in enumerate(("#3f4a66", "#c8423f", "#e8e4da")):
        o += "".join(E(190 + j * 100, 515 + k * 88, 40, 18, c) for j in range(3))
    o += R(1500, 200, 260, 320, "#6d5a48", 6) + R(1516, 216, 228, 288, "#dcebe4") + E(1630, 360, 60, 60, "#e9a2a2")
    return _png(o)


BUILD = {"front_door": lambda: (_outside(), _png("")), "genkan": lambda: (_inside(), _png(""))}


def install():
    S.SCENES.update(SCENES); S.KEYWORDS.update(KEYWORDS); S.ALIASES.update(ALIASES); S.LANDMARKS.update(LANDMARKS)
    S.BUILD.update(BUILD)
    S.OUTDOOR_NEW.add("front_door")
