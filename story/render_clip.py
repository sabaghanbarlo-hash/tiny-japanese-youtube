'''Render a short clip of a story script: python story/render_clip.py script.txt out.mp4 --start 15 --dur 35 [--scale 0.5] [--fps 15] [--dummy-audio]'''
import argparse, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lesson as L
from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script"); ap.add_argument("out")
    ap.add_argument("--start", type=float, default=0); ap.add_argument("--dur", type=float, default=30)
    ap.add_argument("--scale", type=float, default=0.5); ap.add_argument("--fps", type=int, default=15)
    ap.add_argument("--dummy-audio", action="store_true")
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        B = L.build(a.script, "-12%", a.dummy_audio, tmp)
        R = L.Renderer(B)
        wav = os.path.join(tmp, "final.wav"); L.write_wav(wav, B["audio"])
        w, h = int(L.W * a.scale) // 2 * 2, int(L.H * a.scale) // 2 * 2
        t1 = min(a.start + a.dur, B["total"])
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(a.fps), "-i", "-",
                              "-ss", str(a.start), "-t", str(t1 - a.start), "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "24",
                              "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", "-shortest", a.out], stdin=subprocess.PIPE)
        n = int((t1 - a.start) * a.fps)
        for k in range(n):
            i = min(int((a.start + k / a.fps) * L.FPS), B["n"] - 1)
            p.stdin.write(R.frame(i).resize((w, h), Image.LANCZOS).tobytes())
        p.stdin.close(); p.wait()
        print(f"Wrote {a.out}: {t1 - a.start:.0f}s, {w}x{h}")


if __name__ == "__main__":
    main()
