'''Director's pass: give a short dialogue script the animation of a real show, without touching its lesson.

  python story/enrich_story.py stories/20261215-supermarket.txt [more files] [--dry-run]

Keeps every spoken line and the whole vocab / grammar / quiz exactly as they are. Adds (only inside [story]):
  * camera work: wide opening, two shots, close-ups on questions and exclamations, wide again when people move
  * an establishing exterior for shops, restaurants, cafes, clinics, stations ... (street, a car arrives, "Here it is!"),
    then the staff greeting, the door opens and the guests come in
  * the staff keep busy while others talk (typing, wiping the counter, pouring tea, stirring the pot)
  * gestures for the speaker (waves, bows, points, cheers) and a reaction for the listener
  * a goodbye wave and a proper exit through the door (or off screen outdoors)
Safe to run twice (it skips scripts that already have @camera lines). Validate with lesson.py / check_staging.py afterwards.
'''
import re, sys

MAINS = {"Mika", "Alex", "Marinette", "Adrien"}
STREET = dict(jp="japan_street", fr="paris_street")
HERE = dict(jp="ここだよ！ | Here it is! | Koko da yo!", fr="C'est ici ! | Here it is!")
# room -> (has exterior shot, what the staff do while others talk)
ROOMS = {
    "shop":        dict(ext=True,  bus=["types for 5", "wipes the counter for 4"]),
    "restaurant":  dict(ext=True,  bus=["wipes the counter for 4", "stirs soup for 5"]),
    "coffee_shop": dict(ext=True,  bus=["wipes the counter for 4", "pours tea for 5", "types for 5"]),
    "sushi_bar":   dict(ext=True,  bus=["wipes the counter for 4", "types for 5"]),
    "clinic":      dict(ext=True,  bus=["types for 5", "wipes the counter for 3"]),
    "station":     dict(ext=True,  bus=["types for 5"]),
    "museum":      dict(ext=True,  bus=["types for 5", "wipes the counter for 3"]),
    "salon":       dict(ext=True,  bus=["wipes the counter for 4", "types for 4"]),
    "market":      dict(ext=False, bus=["wipes the counter for 4"], outdoor=True),
    "apartment":   dict(ext=False, bus=[]),
    "school_room": dict(ext=False, bus=[]),
    "train_car":   dict(ext=False, bus=[]),
}
OUTDOOR = {"japan_street", "paris_street", "city_park", "shrine_grounds", "zoo_park", "aquarium_hall", "market"}
GREET = {"Yui", "Julien"}
OWN_STAFF = {"Hana", "Ono", "Camille", "Pierre"}

SAY = re.compile(r"^(\w+):\s*(.*)$")
GREETW = re.compile(r"こんにちは|おはよう|こんばんは|はじめまして|Bonjour|Salut|Bonsoir|Hello|Enchant")
THANKW = re.compile(r"ありがとう|どうも|すみません|ごめん|Merci|Pardon|Excusez|Désolé")
POINTW = re.compile(r"これ|それ|あれ|ここ|あちら|こちら|Voici|Voilà|Regarde|Regardez")
CHEERW = re.compile(r"やった|すごい|いいね|さいこう|Super|Génial|Formidable|Bravo|Parfait")
SURPW = re.compile(r"えっ|ほんとう|まさか|Quoi|Vraiment|Oh là|Incroyable")


def lang_of(text):
    return "fr" if re.search(r"\b(Marinette|Adrien)\b", text) else "jp"


def parse(body):
    items = []
    for ln in body.strip("\n").splitlines():
        if not ln.strip():
            continue
        if ln.startswith(("> ", "& ")):
            m = re.match(r"^[>&]\s+(\w+)\s+(.*)$", ln)
            items.append(dict(k="dir", raw=ln, who=m.group(1) if m else "", rest=m.group(2) if m else ln[2:]))
        elif ln.startswith("@"):
            items.append(dict(k="cmd", raw=ln))
        else:
            m = SAY.match(ln)
            if m and m.group(1) not in ("title", "scene", "episode"):
                items.append(dict(k="say", raw=ln, who=m.group(1), text=m.group(2)))
            else:
                items.append(dict(k="other", raw=ln))
    return items


def enrich(text, name=""):
    if "[story]" not in text:
        return None, "SKIP (no [story])"
    head, rest = text.split("[story]", 1)
    body, tail = (rest.split("\n[", 1) + [""])[:2] if "\n[" in rest else (rest, "")
    tail = ("\n[" + tail) if tail else ""
    if "@camera" in body:
        return None, "SKIP (already has camera work)"
    lang = lang_of(text)
    m = re.search(r"^scene:\s*(.+)$", head, re.M)
    scene = m.group(1).strip() if m else ""
    room = ROOMS.get(scene)
    items = parse(body)
    says = [i for i in items if i["k"] == "say"]
    if len(says) < 4:
        return None, "SKIP (too short)"
    out, cam = [], None
    mains_seen = [i["who"] for i in says if i["who"] in MAINS]
    A, B = (sorted(set(i["who"] for i in items if i["who"] in MAINS and i["k"] == "dir")) + mains_seen + ["Mika", "Alex"])[:2] if False else (None, None)

    # ---- opening: find the door block that the earlier upgrade put at the start
    pre, i0 = [], 0
    ext_done = False
    greet_idx = next((j for j, it in enumerate(items) if it["k"] == "say" and it["who"] in GREET), None)
    door_idx = next((j for j, it in enumerate(items) if it["raw"].strip() == "> the door opens"), None)
    if room and room["ext"] and greet_idx is not None and door_idx is not None and greet_idx > door_idx and lang in STREET:
        # the block: [@scene room]? door opens, enters.., door closes, greeting
        enters = [it for it in items[door_idx:greet_idx] if it["k"] == "dir" and "enters left" in it["raw"]]
        if enters:
            names = [e["who"] for e in enters][:2]
            tgt = {e["who"]: e["raw"].rsplit(" to ", 1)[-1] for e in enters}
            a = names[0]; b = names[1] if len(names) > 1 else None
            ext = [f"@camera wide", "> a car arrives", f"> {a} enters left to 18"] + ([f"& {b} enters left to 82"] if b else []) + \
                  [f"{a}: {HERE[lang]}", f"> {'both' if b else a} exit{'' if b else 's'} left", f"@scene {scene}"]
            new_head_scene = STREET[lang]
            items = [dict(k="raw", raw=r) for r in ext] + [it for it in items[greet_idx:door_idx]] + [it for it in items[door_idx:greet_idx]] + items[greet_idx + 1:]
            # order: (staff greeting must come first in the room) -> greeting line, then door block
            greet_line = next(it for it in [dict(k="raw", raw=ln) for ln in []])  if False else None
            ext_done = True
            # rebuild precisely: ext + greeting + door block + rest
            orig = parse(body)
            doorblk = [it for it in orig[door_idx:greet_idx]]
            greet = orig[greet_idx]
            items = [dict(k="raw", raw=r) for r in ext] + [greet] + doorblk + orig[greet_idx + 1:]
            items = [it for it in items if not (it["k"] == "cmd" and it["raw"].strip() == f"@scene {scene}" and it is not None and False)]
            head = re.sub(r"^scene:\s*.+$", f"scene: {new_head_scene}", head, flags=re.M)
    # ---- rhythm over the dialogue
    staff = [n for n in sorted(set(i["who"] for i in items if i["k"] in ("say", "dir")) & (GREET | OWN_STAFF))]
    bus = room["bus"] if room else []
    out = [] if ext_done else ["@camera wide"]
    cur = "wide"
    k = 0
    last_bus = -9
    bus_i = 0
    moved = False
    seen_say = [it for it in items if it["k"] == "say"]
    say_pos = {id(it): n for n, it in enumerate(seen_say)}
    between = []                                     # raw directions since the last spoken line
    prev_say = None
    on_stage = set(MAINS)
    for idx, it in enumerate(items):
        if it["k"] == "say":
            n = say_pos[id(it)]
            S = it["who"]; text_ = it["text"]
            # camera
            want = None
            if moved:
                want = "wide"
            elif n == len(seen_say) - 1:
                want = f"close on {S}"
            elif re.search(r"[?？]", text_) and n % 2 == 1:
                want = f"close on {S}"
            elif re.search(r"[!！]", text_) and n % 3 == 0:
                want = f"close on {S}"
            elif n % 2 == 0:
                want = "two shot"
            elif S in staff and n % 3 == 1:
                want = f"medium on {S}"
            if want and want != cur:
                out.append(f"@camera {want}"); cur = want
            moved = False
            # speaker gesture (only when nothing is already happening for this speaker)
            has_dir = any(d.get("who") == S for d in between)
            if not has_dir and not ext_done or (not has_dir and n > 1):
                g = None
                if S in staff and GREETW.search(text_):
                    g = "bows"
                elif S in MAINS and GREETW.search(text_):
                    g = "waves"
                elif THANKW.search(text_):
                    g = "bows"
                elif CHEERW.search(text_) and S in MAINS:
                    g = "cheers"
                elif POINTW.search(text_):
                    g = "points"
                if g and n % 2 == 0 or (g in ("bows", "cheers") and n % 3 != 1):
                    out.append(f"> {S} {g}")
            out.append(it["raw"])
            # listener reaction
            nxt = seen_say[n + 1] if n + 1 < len(seen_say) else None
            L_ = None
            if S in MAINS:
                L_ = next((m for m in ("Mika", "Alex", "Marinette", "Adrien") if m in MAINS and m != S and m in {i["who"] for i in seen_say} | {d.get("who") for d in items if d["k"] == "dir"}), None)
            elif prev_say and prev_say["who"] in MAINS:
                L_ = prev_say["who"]
            if L_ and L_ != S and n % 2 == 1 and not any(True for _ in []):
                fe = "looks surprised" if SURPW.search(text_) else ("looks happy" if re.search(r"[!！]", text_) else "nods")
                # skip if the next stretch already directs this listener
                j = idx + 1; clash = False
                while j < len(items) and items[j]["k"] != "say":
                    if items[j].get("who") == L_:
                        clash = True
                    j += 1
                if not clash and nxt is not None:
                    out.append(f"> {L_} {fe}")
            # staff business under the next lines
            if bus and staff and n - last_bus >= 3 and nxt is not None and S not in staff and nxt["who"] not in staff and 1 <= n < len(seen_say) - 2:
                who = staff[0] if staff[0] in GREET else staff[-1]
                if who in {i["who"] for i in items[:idx + 1] if i["k"] in ("say", "dir")}:
                    out.append(f"> {who} {bus[bus_i % len(bus)]}"); bus_i += 1; last_bus = n
            between = []; prev_say = it
        else:
            out.append(it["raw"])
            if it["k"] == "dir":
                between.append(it)
                if re.search(r"\b(enters|walks|runs|exits|rides)\b", it["raw"]):
                    moved = True
    # ---- ending
    mains_on = [m for m in ("Mika", "Alex", "Marinette", "Adrien") if m in {i["who"] for i in items if i["k"] in ("say", "dir")}]
    first = mains_on[0] if mains_on else None
    if first:
        indoor_door = bool(room) and not room.get("outdoor") and scene in ROOMS and ("> the door opens" in "\n".join(out))
        out.append("@camera wide")
        out.append(f"> {first} waves")
        if indoor_door:
            out += ["> the door opens", "> both exit left", "> the door closes"]
        else:
            out.append("> both exit right")
    body_new = "\n" + "\n".join(out) + "\n"
    return head + "[story]" + body_new + tail, ("exterior + " if ext_done else "") + f"{sum(1 for o in out if o.startswith('@camera'))} camera cuts"


if __name__ == "__main__":
    dry = "--dry-run" in sys.argv
    for f in [x for x in sys.argv[1:] if not x.startswith("--")]:
        t = open(f, encoding="utf-8").read()
        res, msg = enrich(t, f)
        print(("DRY " if dry else "") + f"{f}: {msg}")
        if res and not dry:
            open(f, "w", encoding="utf-8").write(res)
