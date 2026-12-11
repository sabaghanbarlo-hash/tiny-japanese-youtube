'''Render frames across a story script (no audio, no video) to eyeball the animation:
  python story/preview_frames.py story/examples/demo-snowy-inn.txt out_dir [--every 2.0]
Saves one PNG per sample plus contact.jpg (a sheet of all samples). Used by the "Preview story frames" workflow.'''
import argparse, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lesson as L
from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script"); ap.add_argument("out"); ap.add_argument("--every", type=float, default=2.0)
    ap.add_argument("--max", type=int, default=60)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        B = L.build(a.script, "-12%", True, tmp)
        R = L.Renderer(B)
        story = [s for s in B["segs"] if s["kind"] in ("story", "act")]
        t0, t1 = story[0]["start"], story[-1]["start"] + story[-1].get("dur", 2)
        t1 = min(t1, B["total"] - 0.1)
        shots, t = [], t0 + 0.3
        while t < t1 and len(shots) < a.max:
            i = min(int(t * L.FPS), B["n"] - 1)
            im = R.frame(i); p = os.path.join(a.out, f"t{t:06.1f}.png"); im.save(p); shots.append((t, im)); t += a.every
        cols = 4; w, h = 480, 270
        sheet = Image.new("RGB", (cols * w, ((len(shots) + cols - 1) // cols) * h), (20, 20, 20))
        for k, (t, im) in enumerate(shots):
            sheet.paste(im.convert("RGB").resize((w, h)), ((k % cols) * w, (k // cols) * h))
        sheet.save(os.path.join(a.out, "contact.jpg"), quality=82)
        print(f"{len(shots)} frames, {t0:.1f}s - {t1:.1f}s  ->  {a.out}")


if __name__ == "__main__":
    main()
