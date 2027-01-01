"""One-line idea -> a full new story script in drafts/, staged by the Gemini director. Nothing is scheduled or uploaded.
Usage: python story/writer.py "Alex breaks his leg"   (needs GEMINI_API_KEY)"""
import glob, os, re, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import director as D
import lesson as L


def check(script):
    with tempfile.TemporaryDirectory() as tmp:
        f = os.path.join(tmp, "s.txt")
        open(f, "w", encoding="utf-8").write(script)
        L.build(f, "-12%", True, tmp)


def main(idea):
    examples = [f for f in sorted(glob.glob("stories/2026*.txt")) if "[quiz]" in open(f, encoding="utf-8").read()]
    example = open(examples[-1], encoding="utf-8").read()
    prompt = f"""Write a new language-lesson story script about: {idea}
Copy the exact file format, language, level, sections and spoken-line columns of this example, with fresh content:
{example}
Rules: 10 to 16 spoken lines in [story], with a beginning, a problem or event, and an ending. Simple beginner sentences.
The speakers are {', '.join(n for n in L.CHARS)} (use the two leads unless a guest is needed). Vocab, grammar and quiz must use this story.
Do NOT write any lines starting with @ or > or &.
The animation can show: walking, entering and leaving, changing place ({', '.join(L.SCENES)}), phone calls and chat messages, holding items,
cooking, eating, drinking, pouring tea, carrying a tray, gestures and feelings, sitting on a couch, lying in bed, a leg cast, crutches, a wheelchair, fever, taking medicine, sleeping, falling down, reading, sweeping, laundry, washing dishes, watching TV, carrying a box, writing, raising a hand, typing on a laptop, presenting, birthday cake, giving a gift, crying, anger, surprise, apologising, paying, using an umbrella, cycling, driving, searching for a lost item, asking directions with a map, phone screens (incoming call, video call, map, photo, alarm, online shopping), ringing a doorbell, greeting at the door, taking off shoes, setting the table.
Logic matters most: every move to a new place and every new person arriving must be explained in a spoken line,
and nobody does what their condition makes impossible. Keep the events to these. List any event you still need that is not in that list.
Return JSON {{"script": "<the whole file>", "cannot_show": ["..."]}}"""
    for attempt in range(3):
        res = D.ask(prompt, timeout=180)
        try:
            script = "\n".join(l for l in res["script"].split("\n") if not l.lstrip().startswith(("@", ">", "&")))
            check(script)
            break
        except (Exception, SystemExit) as e:
            print(f"attempt {attempt + 1} rejected: {e}")
            prompt += f"\n\nYour last script failed with: {e}. Fix it."
    else:
        raise SystemExit("could not write a valid story")
    staged, mark = D.direct(script), "# directed\n"   # fail loudly: never render an unstaged story
    name = time.strftime("%Y%m%d%H%M") + "-" + (re.sub(r"[^a-z0-9]+", "-", idea.lower()).strip("-")[:40] or "story") + ".txt"
    os.makedirs("drafts", exist_ok=True)
    open(os.path.join("drafts", name), "w", encoding="utf-8").write(mark + staged)
    print(f"DRAFT drafts/{name}")
    print("CANNOT SHOW: " + (", ".join(res.get("cannot_show") or []) or "nothing reported"))


if __name__ == "__main__":
    main(sys.argv[1])
