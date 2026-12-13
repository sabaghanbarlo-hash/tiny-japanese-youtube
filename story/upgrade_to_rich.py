'''Upgrade story scripts to the rich rooms (doors, depth, staff in the room).

  python story/upgrade_to_rich.py stories/20261223-christmas-party-prep.txt [more files] [--dry-run]

What it changes (only the scene lines and the opening of [story]; vocab/grammar/quiz are untouched):
  * the place -> the matching rich room (see MAP)
  * indoors: "> Mika enters left / & Alex enters right" -> the door opens, both walk in through the door to their own spots
    (Mika left side, Alex right side, never on top of each other), the door closes
  * outdoors (street, park, market): the original opening stays, only the place changes
  * shops, cafes, stalls, clinics: the staff member (Yui or Julien) greets the guests, so they are standing behind the counter from the start
Scripts whose place has no rich room yet are left alone (reported as SKIP). Safe to run twice.

Spots: a spot name of the room, or a percent of the screen width (characters are about 20% of the screen wide, so keep
two people at least 20% apart, and outside the "behind the counter" range if they should be fully visible).
'''
import re, sys

BOTH = dict(jp="japan_street", fr="paris_street")          # the street of each channel
# old place -> rich room, where Mika / Alex (first / second visitor) stand, optional staff greeting, door=False for outdoors
MAP = {
    "kitchen":    dict(scene="apartment",   stand=("kitchen left", "kitchen right")),
    "apartment":  dict(scene="apartment",   stand=("18", "82")),
    "home":       dict(scene="apartment",   stand=("18", "82")),
    "cafe":       dict(scene="coffee_shop", stand=("18", "82"), staff=True),
    "store":      dict(scene="shop",        stand=("18", "82"), staff=True),
    "restaurant": dict(scene="restaurant",  stand=("18", "82"), staff=True),
    "station":    dict(scene="station",     stand=("18", "82"), staff=True, hello=True),
    "hospital":   dict(scene="clinic",      stand=("18", "82"), staff=True, hello=True),
    "stall":      dict(scene="market",      door=False, staff=True, greet=dict(jp="いらっしゃい！ | Welcome! | Irasshai!", fr="Bonjour ! | Hello!")),
    "park":       dict(scene="city_park",   door=False),
    "town":       dict(scene=BOTH,          door=False),
    "street":     dict(scene=BOTH,          door=False),
    "busstop":    dict(scene=BOTH,          door=False),
    "shrine":     dict(scene="shrine_grounds", door=False),
    "aquarium":   dict(scene="aquarium_hall",  door=False),
    "zoo":        dict(scene="zoo_park",       door=False),
    "sushi":      dict(scene="sushi_bar",   stand=("18", "82"), staff=True),
}
# 'store' scripts that are really something else: matched by the file name
NAME_MAP = {
    "museum": dict(scene="museum", stand=("18", "82"), staff=True, hello=True),
    "salon":  dict(scene="salon",  stand=("18", "82"), staff=True),
}
# scripts that use the generic 'store' place but are not really shops (they keep the flat place until a room exists)
EXCLUDE = ("hotel",)


def lang_of(text):
    return "fr" if re.search(r"\b(Marinette|Adrien)\b", text) else "jp"


def staff_name(text):
    return "Julien" if lang_of(text) == "fr" else "Yui"


def upgrade(text, mapping=None, name=""):
    if any(w in name for w in EXCLUDE):
        return None, "SKIP (not a shop: " + name + ")"
    mp = dict(MAP, **(mapping or {}))
    m = re.search(r"^scene:\s*(.+)$", text, re.M)
    if not m or m.group(1).strip() not in mp:
        return None, f"SKIP (place '{m.group(1).strip() if m else '?'}' has no rich room yet)"
    old = m.group(1).strip(); cfg = mp[old]; lang = lang_of(text)
    if old == "store":
        for key, c in NAME_MAP.items():
            if key in name:
                cfg = c
    new = cfg["scene"][lang] if isinstance(cfg["scene"], dict) else cfg["scene"]
    if "[story]" not in text:
        return None, "SKIP (no [story])"
    head, rest = text.split("[story]", 1)
    body, tail = (rest.split("\n[", 1) + [""])[:2] if "\n[" in rest else (rest, "")
    tail = ("\n[" + tail) if tail else ""
    if "> the door opens" in body or "greeted" in body:
        return None, "SKIP (already upgraded)"
    head = re.sub(r"^scene:\s*.+$", f"scene: {new}", head, flags=re.M)
    body = re.sub(rf"^@scene\s+{re.escape(old)}\s*$", f"@scene {new}", body, flags=re.M)
    greet = ""
    speakers = set(re.findall(r"^(\w+):", body, re.M))
    has_own_staff = bool(speakers - {"Mika", "Alex", "Marinette", "Adrien", "Yui", "Julien"})   # e.g. Ono, Hana: the script already has its shopkeeper
    if cfg.get("staff") and not has_own_staff:
        sn = staff_name(text)
        if cfg.get("greet"):
            greet = f"{sn}: {cfg['greet'][lang]}\n"
        elif lang == "fr":
            greet = f"{sn}: Bonjour ! | Hello!\n"
        else:
            greet = (f"{sn}: こんにちは。 | Hello. | Konnichiwa.\n" if cfg.get("hello") else f"{sn}: いらっしゃいませ。 | Welcome. | Irasshaimase.\n")
    a_b = re.search(r"^> (\w+) enters left\n& (\w+) enters right\n", body, re.M)
    a = re.search(r"^> (\w+) enters left\n", body, re.M)
    if cfg.get("door", True):
        sa, sb = cfg["stand"]
        if a_b:
            A, B = a_b.group(1), a_b.group(2)
            block = f"> the door opens\n> {A} enters left to {sa}\n& {B} enters left to {sb}\n> the door closes\n{greet}"
            body = body.replace(a_b.group(0), block, 1)
        elif a:
            A = a.group(1)
            block = f"> the door opens\n> {A} enters left to {sa}\n> the door closes\n{greet}"
            body = body.replace(a.group(0), block, 1)
        else:
            return None, "SKIP (no 'enters left' opening to replace)"
    elif greet:                                                    # outdoors with a vendor: keep the opening, add the greeting after it
        mm = a_b or a
        if not mm:
            return None, "SKIP (no 'enters left' opening to extend)"
        body = body.replace(mm.group(0), mm.group(0) + greet, 1)
    return head + "[story]" + body + tail, f"{old} -> {new}"


if __name__ == "__main__":
    dry = "--dry-run" in sys.argv
    for f in [x for x in sys.argv[1:] if not x.startswith("--")]:
        t = open(f, encoding="utf-8").read()
        out, msg = upgrade(t, name=f)
        print(("DRY " if dry else "") + f"{f}: {msg}")
        if out and not dry:
            open(f, "w", encoding="utf-8").write(out)
