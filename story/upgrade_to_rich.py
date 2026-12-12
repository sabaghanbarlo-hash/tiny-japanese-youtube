'''Upgrade story scripts to the rich rooms (doors, depth, staff in the room).

  python story/upgrade_to_rich.py stories/20261223-christmas-party-prep.txt [more files] [--dry-run]

What it changes (only [story] and the scene lines; vocab/grammar/quiz are untouched):
  * the place -> the matching rich room (see MAP)
  * "> Mika enters left / & Alex enters right"  ->  the door opens, both come in through the door, the door closes
  * both walk to a sensible spot for the place (e.g. behind the kitchen island, at a cafe table)
  * for shops / cafes a silent staff member (Yui or Julien) appears behind the counter
Scripts whose place has no rich room yet are left alone (reported as SKIP).
'''
import re, sys

# old place -> rich room, where the two visitors stand ("walk"), and optional staff behind the counter
MAP = {
    "kitchen":    dict(scene="apartment",   walk=("kitchen left", "kitchen right")),
    "apartment":  dict(scene="apartment",   walk=("window", "window")),
    "home":       dict(scene="apartment",   walk=("window", "window")),
    "cafe":       dict(scene="coffee_shop", walk=("table", "table"), staff="counter"),
}
MAP_EXTRA = {}          # filled by sets_more3 upgrades: store/restaurant/station (see bottom)


def staff_name(text):
    return "Julien" if re.search(r"\b(Marinette|Adrien)\b", text) else "Yui"


def upgrade(text, mapping=None):
    mp = dict(MAP, **(mapping or {}))
    m = re.search(r"^scene:\s*(.+)$", text, re.M)
    if not m or m.group(1).strip() not in mp:
        return None, f"SKIP (place '{m.group(1).strip() if m else '?'}' has no rich room yet)"
    old = m.group(1).strip(); cfg = mp[old]; new = cfg["scene"]
    if "[story]" not in text:
        return None, "SKIP (no [story])"
    head, rest = text.split("[story]", 1)
    body, tail = (rest.split("\n[", 1) + [""])[:2] if "\n[" in rest else (rest, "")
    tail = ("\n[" + tail) if tail else ""
    head = re.sub(r"^scene:\s*.+$", f"scene: {new}", head, flags=re.M)
    body = re.sub(rf"^@scene\s+{re.escape(old)}\s*$", f"@scene {new}", body, flags=re.M)
    a_b = re.search(r"^> (\w+) enters left\n& (\w+) enters right\n", body, re.M)
    a = re.search(r"^> (\w+) enters left\n", body, re.M)
    wa, wb = cfg["walk"]
    staff = ""
    if cfg.get("staff"):
        sn = staff_name(text)
        staff = f"> {sn} enters right to {cfg['staff']}\n"
    if a_b:
        A, B = a_b.group(1), a_b.group(2)
        block = (f"> the door opens\n> {A} enters left to entrance\n& {B} enters left to entrance\n> the door closes\n{staff}"
                 f"> {A} walks to {wa}\n& {B} walks to {wb}\n")
        body = body.replace(a_b.group(0), block, 1)
    elif a:
        A = a.group(1)
        block = f"> the door opens\n> {A} enters left to entrance\n> the door closes\n{staff}> {A} walks to {wa}\n"
        body = body.replace(a.group(0), block, 1)
    else:
        return None, "SKIP (no 'enters left' opening to replace)"
    return head + "[story]" + body + tail, f"{old} -> {new}"


if __name__ == "__main__":
    dry = "--dry-run" in sys.argv
    for f in [x for x in sys.argv[1:] if not x.startswith("--")]:
        t = open(f, encoding="utf-8").read()
        out, msg = upgrade(t)
        print(("DRY " if dry else "") + f"{f}: {msg}")
        if out and not dry:
            open(f, "w", encoding="utf-8").write(out)
