'''Staging checker: python story/check_staging.py stories/x.txt [more.txt]
Reports (1) the smallest distance between any two people on stage over the whole story (should stay above ~300 px except while
someone passes in the front lane) and the seconds spent closer than 280 px, and (2) cooking / eating / working with no real
fixture in the room (the old out-of-nowhere counter would appear).'''
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lesson as L
import staging as ST


def check(path):
    with tempfile.TemporaryDirectory() as tmp:
        B = L.build(path, "-12%", True, tmp)
    st = B["stage"]
    segs = [s for s in B["segs"] if s["kind"] in ("story", "act")]
    t0, t1 = segs[0]["start"], B["total"]
    worst, bad_secs, when = 9999, 0.0, 0
    t = t0
    while t < t1:
        vis = [(nm, st.x_at(nm, t)) for nm in L.CHARS if st.vis_at(nm, t) and 0 <= st.x_at(nm, t) <= L.W]
        for i in range(len(vis)):
            for j in range(i + 1, len(vis)):
                if ST.lane_at(st, vis[i][0], t) > 0.5 or ST.lane_at(st, vis[j][0], t) > 0.5:
                    continue                                   # one of them is passing in the front lane
                d = abs(vis[i][1] - vis[j][1])
                if d < worst:
                    worst, when = d, t - t0
                if d < 280:
                    bad_secs += 0.25
        t += 0.25
    nofix = []
    for nm in L.CHARS:
        for a, b, kind, det in st.act[nm]:
            if kind in ST.ACT_CLASS and not str(det).endswith("~ns"):
                nofix.append(f"{nm}:{kind}@{a - t0:.0f}s")
    return worst, when, bad_secs, nofix


if __name__ == "__main__":
    for f in sys.argv[1:]:
        w, when, bad, nofix = check(f)
        flag = "OK  " if (w >= 280 or bad == 0) and not nofix else "WARN"
        print(f"{flag} {os.path.basename(f):<46} closest {w:>5.0f}px at {when:>4.0f}s, {bad:>4.1f}s closer than 280px" + (f" | no fixture for: {', '.join(nofix)}" if nofix else ""))
