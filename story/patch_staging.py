'''Hooks staging.py into the engine (idempotent): python story/patch_staging.py'''
import os
here = os.path.dirname(os.path.abspath(__file__))


def sub(path, old, new, count=1):
    p = os.path.join(here, path); s = open(p, encoding="utf-8").read()
    if new in s:
        return "already"
    assert old in s, (path, old[:80])
    open(p, "w", encoding="utf-8").write(s.replace(old, new, count)); return "patched"


print(sub("acting.py", "        self.moves, self.vis, self.expr, self.face = mk(), mk(), mk(), mk()\n", "        self.moves, self.vis, self.expr, self.face = mk(), mk(), mk(), mk()\n        self.lanes = mk()                               # (t0, t1) of walks that cross someone: the walker uses the front lane\n        self._ex_order = []\n"))
print(sub("acting.py", "    def _move(self, nm, t, x1, dur=None, speed=SPEED):\n        x0 = self.x_at(nm, t)\n        d = abs(x1 - x0)\n        dur = dur or max(0.6, d / speed)\n        self.moves[nm].append((t, t + dur, x0, x1))\n",
          "    def _move(self, nm, t, x1, dur=None, speed=SPEED, _noadj=False):\n        import staging as _ST\n        x0 = self.x_at(nm, t)\n        if not _noadj:\n            x1, shifts = _ST.free_x(self, nm, t, x1)   # never end a walk on top of someone; if the room is full, the others step aside\n            for o, nx in shifts.items():\n                self._move(o, t, nx, _noadj=True)\n        d = abs(x1 - x0)\n        dur = dur or max(0.6, d / speed)\n        _ST.mark_lane(self, nm, t, t + dur, x0, x1)    # a walk through someone runs in the front lane\n        self.moves[nm].append((t, t + dur, x0, x1))\n"))
print(sub("acting.py", "                    if nm not in seen:\n                        seen.add(nm)\n                        if verb == \"enter\":", "                    if nm not in seen:\n                        seen.add(nm)\n                        if L.CHARS[nm].get(\"extra\"):\n                            self._ex_order.append(nm)\n                        if verb == \"enter\":"))
print(sub("acting.py", "            if sp in L.CHARS and sp not in seen:\n                seen.add(sp)\n                if L.CHARS[sp].get(\"extra\"):\n                    self.start_vis[sp] = True\n", "            if sp in L.CHARS and sp not in seen:\n                seen.add(sp)\n                if L.CHARS[sp].get(\"extra\"):\n                    self.start_vis[sp] = True\n                    self._ex_order.append(sp)\n        import staging as _ST\n        _ST.spread_extras(self)\n"))
print(sub("acting.py", "                    act=self.act_at(nm, t), outfit=self.outfit_at(nm, t), poof=self.poof_at(nm, t))", "                    act=self.act_at(nm, t), outfit=self.outfit_at(nm, t), poof=self.poof_at(nm, t),\n                    lane=__import__(\"staging\").lane_at(self, nm, t))"))
print(sub("acting.py", "        y0 = SOLE_Y - (s.height - _sole_pad(nm))           # sprite top when the soles are on the ground\n", "        y0 = SOLE_Y - (s.height - _sole_pad(nm)) + 34 * st.get(\"lane\", 0.0)    # sprite top when the soles are on the ground (+ front lane)\n"))
print(sub("acting.py", "    R._lay = {e[\"nm\"]:", "    lay.sort(key=lambda e: e[\"y0\"])                       # whoever is closer to the camera is drawn last\n    R._lay = {e[\"nm\"]:"))
print(sub("acting.py", "                self.act[nm].append((t, t + secs, \"meal\", kind_)); self.expr[nm].append((t, \"happy\")); dur = max(dur, 0.8)\n",
          "                import staging as _ST\n                wd, ns = _ST.station(self, nm, t, \"eat\")\n                self.act[nm].append((t + wd, t + wd + secs, \"meal\", kind_ + ns)); self.expr[nm].append((t + wd, \"happy\")); dur = max(dur, wd + 0.8)\n"))
print(sub("acting.py", "                det, sec_ = arg.split(\"|\"); secs = float(sec_) if sec_ else (5.0 if verb == \"fry\" else 4.5)\n                self.act[nm].append((t, t + secs, verb, det)); dur = max(dur, 0.8)\n",
          "                det, sec_ = arg.split(\"|\"); secs = float(sec_) if sec_ else (5.0 if verb == \"fry\" else 4.5)\n                import staging as _ST\n                wd, ns = _ST.station(self, nm, t, \"cook\")\n                self.act[nm].append((t + wd, t + wd + secs, verb, det + ns)); dur = max(dur, wd + 0.8)\n"))
print(sub("acting.py", "                self.act[nm].append((t, t + secs, verb, det))\n                if verb == \"selfie\":", "                import staging as _ST\n                wd, ns = _ST.station(self, nm, t, \"work\") if verb in (\"wipe\", \"pour\", \"type\") else (0.0, \"\")\n                self.act[nm].append((t + wd, t + wd + secs, verb, det + ns))\n                dur = max(dur, wd)\n                if verb == \"selfie\":"))
p = os.path.join(here, "rigsvg.py"); s = open(p, encoding="utf-8").read()
if "_act_orig" not in s:
    s = s.replace("def _act(kind, detail, tr, u, sk):\n", "def _act_orig(kind, detail, tr, u, sk):\n", 1)
    s += '''

def _act(kind, detail, tr, u, sk):
    """Wrapper: a detail ending in ~ns means the character stands at a real fixture, so the built-in counter / table block is not drawn."""
    ns = isinstance(detail, str) and detail.endswith("~ns")
    r = _act_orig(kind, detail[:-3] if ns else detail, tr, u, sk)
    if ns and isinstance(r, dict):
        r = dict(r); r["surface"] = ""
    return r
'''
    open(p, "w", encoding="utf-8").write(s); print("patched")
else:
    print("already")
