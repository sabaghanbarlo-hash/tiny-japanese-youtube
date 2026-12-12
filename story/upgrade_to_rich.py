'''Upgrade story scripts to the rich rooms (doors, depth, staff in the room).

  python story/upgrade_to_rich.py stories/20261223-christmas-party-prep.txt [more files] [--dry-run]

What it changes (only the scene lines and the opening of [story]; vocab/grammar/quiz are untouched):
  * the place -> the matching rich room (see MAP)
  * "> Mika enters left / & Alex enters right" -> the door opens, both walk in through the door to their own spots
    (Mika left side, Alex right side, never on top of each other), the door closes
  * in shops and cafes the staff member (Yui or Julien) greets the guests, so they are standing behind the counter from the start
Scripts whose place has no rich room yet are left alone (reported as SKIP).

Spots: a spot name of the room, or a percent of the screen width (the characters are about 20% of the screen wide, so keep
two people at least 20% apart, and outside the "behind the counter" range if they should be fully visible).
'''
import re, sys

# old place -> rich room, where Mika / Alex (first / second visitor) stand, and an optional staff greeting
MAP = {
    "kitchen":   dict(scene="apartment",   stand=("kitchen left", "kitchen right")),     # both behind the island: cooking
    "apartment": dict(scene="apartment",   stand=("18", "82")),
    "home":      dict(scene="apartment",   stand=("18", "82")),
    "cafe":      dict(scene="coffee_shop", stand=("18", "82"), staff=True),
    "store":      dict(scene="shop",        stand=("18", "82"), staff=True),
    "restaurant": dict(scene="restaurant",  stand=("18", "82"), staff=True),
    "station":    dict(scene="station",     stand=("18", "82"), staff=True, hello=True),
}
# scripts that use the generic 'store' place but are not really shops (they keep the flat place until a room exists)
EXCLUDE = ("hotel", "museum", "salon")


def staff_name(text):
    return "Julien" if re.search(r"\b(Marinette|Adrien)\b", text) else "Yui"


def upgrade(text, mapping=None, name=""):
    if any(w in name for w in EXCLUDE):
        return None, "SKIP (not a shop: " + name + ")"
    mp = dict(MAP, **(mapping or {}))
    m = re.search(r"^scene:\s*(.+)$", text, re.M)
    if not m or m.group(1).strip() not in mp:
        return None, f"SKIP (place '{m.group(1).strip() if m else '?'}' has no rich room yet)"
    old = m.group(1).strip(); cfg = mp[old]; new = cfg["scene"]
    if "[story]" not in text:
        return None, "SKIP (no [story])"
    if "> the door opens" in text.split("[story]", 1)[1].split("\n[", 1)[0]:
        return None, "SKIP (already upgraded)"
    head, rest = text.split("[story]", 1)
    body, tail = (rest.split("\n[", 1) + [""])[:2] if "\n[" in rest else (rest, "")
    tail = ("\n[" + tail) if tail else ""
    head = re.sub(r"^scene:\s*.+$", f"scene: {new}", head, flags=re.M)
    body = re.sub(rf"^@scene\s+{re.escape(old)}\s*$", f"@scene {new}", body, flags=re.M)
    sa, sb = cfg["stand"]
    greet = ""
    if cfg.get("staff"):
        sn = staff_name(text)
        if sn == "Yui":
            greet = (f"{sn}: こんにちは。 | Hello. | Konnichiwa.\n" if cfg.get("hello") else f"{sn}: いらっしゃいませ。 | Welcome. | Irasshaimase.\n")
        else:
            greet = f"{sn}: Bonjour ! | Hello!\n"
    a_b = re.search(r"^> (\w+) enters left\n& (\w+) enters right\n", body, re.M)
    a = re.search(r"^> (\w+) enters left\n", body, re.M)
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
    return head + "[story]" + body + tail, f"{old} -> {new}"


if __name__ == "__main__":
    dry = "--dry-run" in sys.argv
    for f in [x for x in sys.argv[1:] if not x.startswith("--")]:
        t = open(f, encoding="utf-8").read()
        out, msg = upgrade(t, name=f)
        print(("DRY " if dry else "") + f"{f}: {msg}")
        if out and not dry:
            open(f, "w", encoding="utf-8").write(out)
