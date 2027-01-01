"""Gemini adds staging (places, actions, camera, phone close-ups) to a story. Dialogue and lessons are never changed.
Usage: python story/director.py stories/x.txt -o out.txt   (needs GEMINI_API_KEY; on any failure the original is copied)"""
import argparse, json, os, re, sys, tempfile, time
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lesson as L
import continuity

MODELS = [os.environ.get("GEMINI_MODEL") or "gemini-flash-latest", "gemini-flash-lite-latest"]
SPOKEN = re.compile(r"^[A-Za-z]+(?:\s+(?:and|&)\s+[A-Za-z]+)?\s*[:：]")
ALLOWED = re.compile(r"^(>|&|@scene |@camera |@phone |@pose |@weather |@time )")


def split(text):
    head, rest = text.split("[story]", 1)
    m = re.search(r"^\[(vocab|grammar|quiz|ending)\]", rest, re.M)
    body, tail = (rest[:m.start()], rest[m.start():]) if m else (rest, "")
    return head, [s.strip() for s in body.split("\n") if SPOKEN.match(s.strip())], tail


def assemble(head, lines, tail, plan):
    out = []
    for i, line in enumerate(lines + [None]):
        out += [d.strip() for d in plan.get(i, []) if ALLOWED.match(d.strip()) and "\n" not in d.strip()]
        if line:
            out.append(line)
    return head + "[story]\n" + "\n".join(out) + "\n\n" + tail


def ask(prompt, timeout=90):
    err = None
    for model in MODELS:
        for wait in (0, 20, 60, 120):
            time.sleep(wait)
            try:
                r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                                  headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]}, timeout=timeout,
                                  json={"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"responseMimeType": "application/json"}})
                if r.ok:
                    return json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
                err = f"{model}: {r.status_code}"
            except (requests.RequestException, ValueError, KeyError) as e:
                err = f"{model}: {type(e).__name__}"
    raise RuntimeError(err)


def review(script):
    """A second, strict read: does what we SEE agree with what is SAID?"""
    return ask("""You are a strict continuity editor. Read this staged animation script (@ and > lines are what viewers see).
List every logical contradiction: an injured or sick person walking or leaving; a speaker or listener missing from the room;
a place that changes with no reason given in the dialogue; a room that does not match the situation (a hospital patient shown at home);
an injury or illness that is spoken of but not shown. Report only obvious errors a viewer would notice; ignore props, cups,
hands and matters of taste. "for 5" means 5 seconds, not 5 people. Return JSON {"problems": ["..."]} (empty list if none).
""" + script.split("[vocab]")[0]).get("problems", [])


def build_pruned(script):
    """Build the story; a direction the engine rejects is dropped instead of losing the whole staging."""
    lines = script.split("\n")
    for _ in range(25):
        try:
            with tempfile.TemporaryDirectory() as tmp:
                f = os.path.join(tmp, "s.txt")
                open(f, "w", encoding="utf-8").write("\n".join(lines))
                L.build(f, "-12%", True, tmp)
            return "\n".join(lines)
        except (Exception, SystemExit) as e:
            msg = str(e)
            num, word = re.search(r"line (\d+)", msg), re.search(r"'([^']+)'", msg.replace("don't", "do not"))
            staged = [i for i, l in enumerate(lines) if l.lstrip().startswith((">", "&", "@"))]
            bad = [int(num[1]) - 1] if num and int(num[1]) - 1 in staged else []
            bad = bad or [i for i in staged if word and word[1].lower() in lines[i].lower()][:1]
            if not bad:
                raise
            print(f"dropped direction '{lines[bad[0]]}': {msg}")
            del lines[bad[0]]
    raise ValueError("too many invalid directions")


def direct(text):
    head, lines, tail = split(text)
    guide = open(os.path.join(HERE, "DIRECTING.md"), encoding="utf-8").read()
    prompt = f"""You direct a short animated language-lesson story. Make it feel like animation, not two people talking.
Use ONLY commands documented in this guide:
{guide}
Extra command: "@phone NAME" (optional "@phone NAME | incoming message in Japanese") placed before a spoken line shows a close-up
of NAME's hand holding a phone, sending that line as a chat message. Use it once or twice, on a line that could be a text message.
Extra command: "@pose NAME words" holds a body pose until changed or until the next @scene. Words: sit (on a couch), bed (lying in bed),
cast (broken leg in a cast), crutches, wheelchair, fever (looks ill), medicine (holding medicine), sleep (Zzz), fallen (on the floor
after a fall; switch to another pose once helped up), stand (back to normal), and home activities while standing: book (reading), broom (sweeping), laundry, dishes (washing up),
tv (watching, remote in hand), box (carrying or unpacking), doorbell (ringing it), door (opening it to greet a guest), shoes (just taken off),
table (setting the table).
Out and about: pay (paying at a till), umbrella (use with "@weather rain"), bike (cycling), car (driving), search (looking for a lost
item), directions (holding a map, asking the way). bike and car only in outdoor scenes.
School, work, events and feelings: write, hand (raising a hand), laptop (typing), present (presenting a chart), cake (birthday),
gift (giving a present), cry, angry, surprised, sorry (apologising), love (hearts for a warm moment).
Places matter: doorbell only in "@scene front_door" (the person arriving); door and shoes only in "@scene genkan" (door = host greeting). Use "cast" ONLY for a broken bone. Combine people with "|", e.g. "@pose Alex bed cast | Mika sit".
Whenever the dialogue says or implies someone is sitting, resting, in bed, injured or on crutches, you MUST show it with @pose
(repeat it after every @scene where it still applies). Never use these poses when the dialogue does not call for them.
Special phone screens: "@phone NAME | [call]" (incoming call), "[video]" (video call), "[map]", "[photo]", "[alarm]", "[shop]"
(online shopping). Use the one that matches what the line says; put it before that line.
Scenes available: {', '.join(L.SCENES)}.
LOGIC COMES FIRST. Change place only when the dialogue gives a reason; staying in one place is correct if the talk stays there.
A patient in hospital stays in the hospital scene. An injured person never walks, exits or leaves without crutches.
Everyone who speaks must be in the room. Every line must make sense where it is spoken. Give the others something to do.
Return JSON {{"plan": [{{"before": <line index>, "directions": ["> Mika enters left", ...]}}]}}. Index {len(lines)} means after the last line.
The story currently opens in the scene named on the "scene:" line below. If that does not fit the first line (for example a hospital
visit that opens in a bedroom), your first direction must be "@scene x" with the right place.
Old staging script (replace its staging):
{text.split('[vocab]')[0]}
Spoken lines:
""" + "\n".join(f"{i}: {s}" for i, s in enumerate(lines))
    best = None
    for attempt in range(3):
        try:
            res = ask(prompt)
            plan = {}
            for p in res["plan"]:
                plan.setdefault(int(p["before"]), []).extend(p["directions"])
            new, _ = continuity.fix(assemble(head, lines, tail, plan), L.CHARS)
            new = continuity.fix(build_pruned(new), L.CHARS)[0]
            best = new
            problems = review(new)
            if not problems:
                return new
            why = "logic errors: " + "; ".join(problems)
        except (Exception, SystemExit) as e:
            res, why = {}, str(e)
        print(f"attempt {attempt + 1} to improve: {why}")
        prompt += f"\n\nYour previous answer {json.dumps(res, ensure_ascii=False)} had problems: {why}. Fix them."
    if best:
        return best                      # staged and repaired beats two people standing still
    raise RuntimeError("no valid staging after 3 attempts")


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("script"); a.add_argument("-o", "--out", required=True); o = a.parse_args()
    text = open(o.script, encoding="utf-8").read()
    try:
        if "\n@pose " in text or text.startswith("# directed"):
            raise RuntimeError("hand-staged story (@pose)")
        new = direct(text)
        print("directed by Gemini")
    except Exception as e:
        print(f"keeping the original script: {e}")
        new = text
    os.makedirs(os.path.dirname(o.out) or ".", exist_ok=True)
    open(o.out, "w", encoding="utf-8").write(new)
