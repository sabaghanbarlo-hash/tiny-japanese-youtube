'''Hooks actions_more into the engine (idempotent): python story/patch_engine.py'''
import os
here = os.path.dirname(os.path.abspath(__file__))


def sub(path, old, new, count=1):
    p = os.path.join(here, path); s = open(p, encoding="utf-8").read()
    if new in s:
        return "already"
    assert old in s, (path, old[:70])
    open(p, "w", encoding="utf-8").write(s.replace(old, new, count)); return "patched"


print(sub("rigsvg.py", 'PROP_HAND = {"phone", "broom"}', 'PROP_HAND = {"phone", "broom", "suitcase"}'))
print(sub("rigsvg.py", 'PROP_FRONT = {"box", "cake_box"}', 'PROP_FRONT = {"box", "cake_box", "tray"}'))
print(sub("rigsvg.py", 'def _prop_hand(p):\n', 'def _prop_hand(p):\n    import actions_more as _AM\n    _r = _AM.prop_hand(p)\n    if _r:\n        return _r\n'))
print(sub("rigsvg.py", 'def _prop_front(p):\n', 'def _prop_front(p):\n    import actions_more as _AM\n    _r = _AM.prop_front(p)\n    if _r:\n        return _r\n'))
print(sub("rigsvg.py", 'def _act(kind, detail, tr, u, sk):\n    """Props + hand targets for an action at tr seconds in (u = 0..1 progress). Returns dict(surface, tools, A, B)."""\n',
          'def _act(kind, detail, tr, u, sk):\n    """Props + hand targets for an action at tr seconds in (u = 0..1 progress). Returns dict(surface, tools, A, B)."""\n    import actions_more as _AM\n    _x = _AM.act_extra(kind, detail, tr, u, sk)\n    if _x is not None:\n        return _x\n'))
print(sub("acting.py", '"mug", "tamagoyaki", "orange", "baguette"}\nRIGPROPS = {"phone", "broom", "box", "cake_box"}', '"mug", "tamagoyaki", "orange", "baguette", "suitcase", "tray"}\nRIGPROPS = {"phone", "broom", "box", "cake_box", "suitcase", "tray"}'))
print(sub("acting.py", 'ITEM_ALIASES = {', 'ITEM_ALIASES = {"luggage": "suitcase", "baggage": "suitcase", "travel bag": "suitcase", "rolling suitcase": "suitcase", "tea tray": "tray", "serving tray": "tray", "tray of tea": "tray", '))
print(sub("acting.py", '    "fry": "fries fry flips flip cooks cook bakes bake",\n', '    "fry": "fries fry flips flip cooks cook bakes bake",\n    "sweep": "sweeps sweep", "wipe": "wipes wipe cleans clean polishes polish", "pour": "pours pour", "type": "types type",\n'))
print(sub("acting.py", '    elif verb == "hold" and re.search(r"phone.*\\bear\\b|\\bear\\b.*phone", arg, re.I):\n        verb, arg = "phone", ""\n',
          '    elif verb == "hold" and re.search(r"phone.*\\bear\\b|\\bear\\b.*phone", arg, re.I):\n        verb, arg = "phone", ""\n'
          '    elif verb == "hold" and re.match(r"^(a\\s+|some\\s+)?(selfie|photo|picture)s?\\b", arg, re.I):\n'
          '        secs_, _r = _for_secs(re.sub(r"^(a\\s+|some\\s+)?(selfie|photo|picture)s?\\s*", "", arg, flags=re.I))\n'
          '        verb, arg = "selfie", f"selfie|{secs_ or \'\'}"\n'
          '    elif verb in ("sweep", "wipe", "pour", "type", "selfie"):\n'
          '        secs_, arg2 = _for_secs(arg)\n'
          '        arg = f"{verb}|{secs_ or \'\'}"\n'))
print(sub("acting.py", '            elif verb in ("chop", "stir", "fry"):\n                det, sec_ = arg.split("|"); secs = float(sec_) if sec_ else (5.0 if verb == "fry" else 4.5)\n                self.act[nm].append((t, t + secs, verb, det)); dur = max(dur, 0.8)\n',
          '            elif verb in ("chop", "stir", "fry"):\n                det, sec_ = arg.split("|"); secs = float(sec_) if sec_ else (5.0 if verb == "fry" else 4.5)\n                self.act[nm].append((t, t + secs, verb, det)); dur = max(dur, 0.8)\n'
          '            elif verb in ("sweep", "wipe", "pour", "type", "selfie"):\n'
          '                det, sec_ = arg.split("|"); secs = float(sec_) if sec_ else {"sweep": 5.0, "wipe": 4.5, "pour": 4.6, "type": 6.0, "selfie": 4.8}[verb]\n'
          '                self.act[nm].append((t, t + secs, verb, det))\n'
          '                if verb == "selfie":\n'
          '                    self.expr[nm].append((t, "happy"))\n'
          '                dur = max(dur, 0.8)\n'))
