"""Hard logic rules for a staged story. fix() repairs what it can and returns the problems it cannot."""
import re

MOVE = r"(?:enters?|exits?|walks?|runs?|leaves?|goes|go|hops?|cheers?)"
DIR = re.compile(r"^([>&])\s*(.+?)\s+(" + MOVE + r")\b(.*)$", re.I)
SAY = re.compile(r"^([A-Za-z]+(?:\s+(?:and|&)\s+[A-Za-z]+)?)\s*[:：]")


def fix(text, chars):
    head, rest = text.split("[story]", 1)
    m = re.search(r"^\[(vocab|grammar|quiz|ending)\]", rest, re.M)
    body, tail = (rest[:m.start()], rest[m.start():]) if m else (rest, "")
    present = {n for n, c in chars.items() if not c.get("extra")}
    held, hurt, out, problems, left, cups = {}, {}, [], [], {}, set()

    def pose_line():
        return "@pose " + " | ".join(f"{n} {' '.join(w)}" for n, w in held.items())

    for raw in body.split("\n"):
        s = raw.strip()
        if s.startswith("@scene "):
            out.append(s)
            held = dict(hurt)                    # an injury travels to the next place
            cups.clear()
            if held:
                out.append(pose_line())
            continue
        if s.startswith("@pose "):
            for part in s[6:].split("|"):
                name, *words = part.split()
                name = name.capitalize()
                if name in hurt:
                    if words == ["stand"]:
                        words = ["cast", "crutches"]
                    elif "cast" not in words:
                        words = words + ["cast"]
                if name in cups and "cup" not in words:
                    words = [w for w in words if w != "stand"] + ["cup"]
                if words == ["stand"]:
                    held.pop(name, None)
                else:
                    held[name] = words
                    present.add(name)
                    if "cast" in words:
                        hurt[name] = words
            if held:
                out.append(pose_line())
                continue
        t = re.match(r"^[>&]\s*(\w+)\s+(?:holds|carries|brings)\s+(?:a |the )?(?:tea )?tray", s, re.I)
        if t and t[1].capitalize() in chars:
            held[t[1].capitalize()] = ["tray"]
            present.add(t[1].capitalize())
            out.append(pose_line())
            continue
        if s.startswith("@camera") and any("bed" in w for w in held.values()):
            continue                             # stay wide so the bed and cast are never cropped
        c = re.match(r"^[>&]\s*(\w+)\s+(?:(?:holds|takes)\s+(?:a |the )?(?:mug|cup|tea)\b|(drinks))", s, re.I)
        if c and c[1].capitalize() in chars:
            who = c[1].capitalize()
            if who not in cups:
                cups.add(who)
                held[who] = [w for w in held.get(who, []) if w != "tray"] + ["cup"]
                out.append(pose_line())
            if not c[2]:
                continue                         # the pose keeps the cup in their hand
        d = DIR.match(s)
        if d and d[3].lower().startswith(("exit", "leave")):
            server = next((n for n in chars if "tray" in held.get(n, []) and re.search(rf"\b{n}\b", d[2], re.I)), None)
            if server:                           # the tea is handed out before the server leaves
                for n in sorted(present - {server} - cups):
                    cups.add(n)
                    held[n] = held.get(n, []) + ["cup"]
                held.pop(server)
                out.append(pose_line() if held else f"@pose {server} stand")
        if d:
            names = [n for n in chars if re.search(rf"\b{n}\b", d[2], re.I)]
            if re.match(r"(both|everyone|all)\b", d[2], re.I):
                names = sorted(present)
            free = [n for n in names if n not in hurt or {"crutches", "wheelchair"} & set(held.get(n, []))]
            if names and not free:
                continue                         # an injured character cannot walk
            if names and free != names:
                s = f"{d[1]} {' and '.join(free)} {d[3]}{d[4]}"
            verb = d[3].lower()
            if verb.startswith("enter"):
                present.update(free)
            elif verb.startswith(("exit", "leave")):
                present.difference_update(free)
                for n in free:
                    left[n] = (len(out), list(free))      # where they walked out, in case they still have lines
        said = SAY.match(s)
        if said:
            for n in re.split(r"\s+(?:and|&)\s+", said[1]):
                if n.capitalize() in chars and n.capitalize() not in present:
                    who = n.capitalize()                 # repair: they never left, or they walk in now
                    if who in left:
                        i, group = left.pop(who)
                        out[i] = None
                        present.update(group)
                    else:
                        out.append(f"> {who} enters right")
                        present.add(who)
        out.append(s)
    return head + "[story]\n" + "\n".join(x for x in out if x is not None).strip("\n") + "\n\n" + tail, problems
