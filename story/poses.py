"""Held body poses. Script line before dialogue: @pose Alex bed cast | Mika sit   (lasts until changed, '@pose Alex stand', or a new scene)."""
from PIL import Image, ImageDraw, ImageFont

WORDS = ("stand", "sit", "bed", "cast", "crutches", "tray", "cup", "wheelchair", "fever", "medicine", "sleep", "fallen", "book", "broom", "laundry", "dishes", "tv", "box", "doorbell", "door", "shoes", "table", "pay", "umbrella", "bike", "car", "search", "directions", "write", "hand", "laptop", "present", "cake", "gift", "cry", "angry", "surprised", "sorry", "love")
CAST, EDGE = (250, 250, 246), (170, 170, 176)


def parse(text, chars, current):
    new = dict(current)
    for part in text.split("|"):
        name, *words = part.split()
        name = name.capitalize()
        if name not in chars or not words or any(w not in WORDS for w in words):
            raise ValueError(f"@pose NAME {' / '.join(WORDS)} (got '{part.strip()}')")
        if words == ["stand"]:
            new.pop(name, None)
        else:
            new[name] = tuple(words)
    return new


def cup(d, x, y):
    d.rounded_rectangle((x - 30, y - 52, x + 30, y), 12, fill=(255, 255, 255), outline=(80, 60, 60), width=5)
    d.arc((x + 18, y - 42, x + 52, y - 12), -90, 90, fill=(80, 60, 60), width=6)
    d.ellipse((x - 22, y - 50, x + 22, y - 36), fill=(150, 180, 90))


def draw(sprite, words):
    """Return the posed sprite (RGBA), same bottom line as the standing one."""
    s = sprite.crop(sprite.getbbox())
    w, h = s.size
    f = ImageDraw.Draw(s)
    if "fever" in words:                                       # red cheeks, cooling patch, sweat
        for x in (.34, .66):
            f.ellipse((w * x - 26, h * .34 - 14, w * x + 26, h * .34 + 14), fill=(236, 110, 110))
        f.rounded_rectangle((w * .36, h * .17, w * .64, h * .23), 10, fill=(170, 220, 245), outline=(70, 130, 180), width=4)
        f.ellipse((w * .76, h * .22, w * .82, h * .29), fill=(120, 190, 240))
    if "sleep" in words:
        for k, (x, y, z) in enumerate(((.68, .14, 40), (.78, .07, 56), (.88, 0, 72))):
            f.text((w * x, h * y), "Z", font=ImageFont.load_default(size=z), fill=(80, 90, 170), stroke_width=3, stroke_fill=(255, 255, 255))
    if "fallen" in words:
        down = s.rotate(78, expand=True, resample=Image.BICUBIC)
        down = down.crop(down.getbbox())
        out = Image.new("RGBA", (down.width + 80, down.height + 110), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
        d.ellipse((10, out.height - 60, out.width - 10, out.height), fill=(0, 0, 0, 70))
        out.alpha_composite(down, (40, 110))
        for x, y in ((60, 50), (130, 20), (200, 60)):
            d.line((x - 24, y, x + 24, y), fill=(245, 180, 40), width=12)
            d.line((x, y - 24, x, y + 24), fill=(245, 180, 40), width=12)
        return out
    if "bed" in words:
        W, H = int(w * 1.7), int(h * 0.82)
        out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
        d.rounded_rectangle((0, H * .25, W * .08, H), 20, fill=(150, 160, 176))                      # headboard
        d.rounded_rectangle((0, H * .66, W, H * .84), 24, fill=(238, 244, 248), outline=EDGE, width=4)
        for x in (W * .06, W * .92):
            d.rectangle((x, H * .84, x + W * .025, H), fill=(150, 160, 176))
        d.rounded_rectangle((W * .08, H * .45, W * .34, H * .7), 50, fill=(255, 255, 255), outline=EDGE, width=4)
        top = s.crop((0, 0, w, int(h * .62)))
        out.alpha_composite(top, (int(W * .04), int(H * .7 - top.height)))                           # head and chest, propped up
        d.rounded_rectangle((W * .3, H * .55, W * (.7 if "cast" in words else .97), H * .72), 40, fill=(150, 196, 220))
        if "cast" in words:                                   # big, outlined, raised in a sling
            a, b = (W * .6, H * .6), (W * .88, H * .36)
            d.line((b[0] - W * .04, H * .42, b[0] - W * .04, 0), fill=(90, 90, 100), width=8)
            d.line((*a, *b), fill=(70, 70, 82), width=int(h * .17))
            d.line((*a, *b), fill=CAST, width=int(h * .17) - 14)
            d.ellipse((b[0] - 10, b[1] - 38, b[0] + 52, b[1] + 22), fill=(250, 214, 190), outline=(70, 70, 82), width=5)
        if "cup" in words:
            cup(d, W * .36, H * .64)
        if "medicine" in words:
            d.rounded_rectangle((W * .44, H * .52, W * .5, H * .66), 12, fill=(240, 150, 60), outline=(90, 55, 35), width=5)
            d.rectangle((W * .455, H * .48, W * .485, H * .52), fill=(255, 255, 255), outline=(90, 55, 35), width=4)
        return out
    out = Image.new("RGBA", (int(w * (1.9 if {"bike", "car"} & set(words) else 2.2 if {"present", "tv", "door", "doorbell"} & set(words) else 1.6)), h), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    ox = int(w * .3)

    def cast(a, b):
        d.line((*a, *b), fill=(90, 90, 100), width=int(h * .13))
        d.line((*a, *b), fill=CAST, width=int(h * .13) - 10)
        d.ellipse((b[0] - 22, b[1] - 22, b[0] + 30, b[1] + 22), fill=(250, 214, 190), outline=(90, 90, 100), width=4)
    if "wheelchair" in words:
        metal, seat = (60, 60, 70), (80, 110, 170)
        d.rounded_rectangle((ox + w * .06, h * .4, ox + w * .94, h * .8), 30, fill=seat, outline=metal, width=8)   # chair back
        for x in (ox - w * .02, ox + w * 1.02):                                                                    # big wheels, behind
            r = h * .17
            d.ellipse((x - r * .55, h - 2 * r, x + r * .55, h - 2), fill=None, outline=metal, width=22)
            d.line((x, h - 2 * r, x, h - 2), fill=(150, 150, 162), width=6)
            d.line((x - r * .55, h - r, x + r * .55, h - r), fill=(150, 150, 162), width=6)
        out.alpha_composite(s.crop((0, 0, w, int(h * .68))), (ox, int(h * .08)))
        d.rounded_rectangle((ox + w * .08, h * .73, ox + w * .92, h * .8), 14, fill=metal)                         # seat
        for k, x in enumerate((ox + w * .28, ox + w * .54)):
            if k == 1 and "cast" in words:
                cast((x + w * .1, h * .79), (ox + w * .98, h * .9))
                continue
            d.rounded_rectangle((x, h * .76, x + w * .18, h * .94), 26, fill=(96, 112, 150))
            d.rounded_rectangle((x - w * .03, h * .92, x + w * .21, h * .97), 10, fill=(96, 66, 60))
        d.line((ox + w * .2, h * .98, ox + w * .8, h * .98), fill=metal, width=12)                                 # footrest
        return out
    if "bike" in words:                                            # seated on the saddle, knees bent to the pedals
        r, metal, blue = h * .15, (60, 60, 70), (40, 120, 190)
        a, b, crank = (ox - w * .04, h - r - 4), (ox + w * 1.06, h - r - 4), (ox + w * .52, h - r)
        for x, y in (a, b):
            d.ellipse((x - r, y - r, x + r, y + r), outline=metal, width=18)
        d.line((a, (ox + w * .34, h * .68), crank, a), fill=blue, width=18)
        d.line(((ox + w * .34, h * .68), (ox + w * .88, h * .66), crank), fill=blue, width=18)
        d.line((b, (ox + w * .86, h * .56), (ox + w * .72, h * .56)), fill=metal, width=18)
        out.alpha_composite(s.crop((0, 0, w, int(h * .66))), (ox, int(h * .03)))
        d.line((ox + w * .45, h * .68, ox + w * .76, h * .72, ox + w * .56, h * .86), fill=(96, 112, 150), width=int(w * .14), joint="curve")
        d.rounded_rectangle((ox + w * .48, h * .85, ox + w * .68, h * .9), 10, fill=(96, 66, 60))
        d.line((ox + w * .22, h * .69, ox + w * .48, h * .69), fill=metal, width=26)
        raised = Image.new("RGBA", (out.width, int(h * 1.2)), (0, 0, 0, 0))   # lift it clear of the caption card
        raised.alpha_composite(out, (0, 0))
        return raised
    if "car" in words:                                             # side view: head and shoulders in the window
        red, metal = (220, 90, 80), (60, 60, 70)
        d.polygon([(ox - w * .12, h * .6), (ox + w * .06, h * .04), (ox + w * .92, h * .04), (ox + w * 1.18, h * .6)], fill=red, outline=metal)
        d.polygon([(ox, h * .58), (ox + w * .13, h * .1), (ox + w * .86, h * .1), (ox + w * 1.05, h * .58)], fill=(200, 230, 250))
        out.alpha_composite(s.crop((0, 0, w, int(h * .58))), (ox, int(h * .08)))
        d.arc((ox + w * .66, h * .46, ox + w * .98, h * .68), 150, 390, fill=metal, width=18)
        d.rounded_rectangle((ox - w * .29, h * .58, ox + w * 1.29, h * .88), 60, fill=red, outline=metal, width=8)
        d.rounded_rectangle((ox + w * .42, h * .64, ox + w * .58, h * .67), 8, fill=metal)
        for x in (ox, ox + w):
            d.ellipse((x - h * .12, h * .76, x + h * .12, h - 2), fill=metal)
            d.ellipse((x - 24, h * .88 - 24, x + 24, h * .88 + 24), fill=(190, 190, 200))
        return out
    if "sit" in words:
        out.alpha_composite(s.crop((0, 0, w, int(h * .68))), (ox, int(h * .12)))
        for k, x in enumerate((ox + w * .26, ox + w * .54)):
            if k == 1 and "cast" in words:
                cast((x + w * .1, h * .82), (ox + w * 1.1, h * .9))
                continue
            d.rounded_rectangle((x, h * .76, x + w * .2, h * .97), 30, fill=(96, 112, 150))
            d.ellipse((x - w * .02, h * .94, x + w * .23, h), fill=(96, 66, 60))
        if "cup" in words:
            cup(d, ox + w * .72, h * .74)
        return out
    if {"door", "doorbell"} & set(words):                        # doorway behind, beside them
        x0, x1, wood = ox + w * 1.02, out.width - 6, (150, 98, 62)
        d.rectangle((x0, h * .05, x1, h - 2), fill=(90, 58, 40))
        if "door" in words:                                      # open: light outside
            d.rectangle((x0 + 14, h * .07, x1 - 14, h - 2), fill=(255, 238, 190))
            d.polygon([(x1 - 14, h * .07), (x1 - 60, h * .11), (x1 - 60, h * .96), (x1 - 14, h - 2)], fill=wood)
        else:
            d.rectangle((x0 + 14, h * .07, x1 - 14, h - 2), fill=wood)
            d.ellipse((x0 + 28, h * .52, x0 + 58, h * .55), fill=(245, 200, 80))
    out.alpha_composite(s, (ox, 0))
    if "doorbell" in words:
        x, y = ox + w * .98, h * .5
        d.rounded_rectangle((x - 30, y - 45, x + 30, y + 45), 12, fill=(245, 245, 240), outline=(70, 60, 60), width=5)
        d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(220, 80, 70))
        d.line((ox + w * .76, h * .58, x - 16, y), fill=(250, 214, 190), width=26)
        for r in (60, 90):
            d.arc((x - r, y - 110 - r / 2, x + r, y - 110 + r * 1.5), 225, 315, fill=(245, 180, 40), width=9)
    if "shoes" in words:                                         # a pair neatly on a mat, in front
        d.rounded_rectangle((ox + w * .9, h * .93, ox + w * 1.28, h - 2), 10, fill=(170, 140, 110))
        for x in (ox + w * .94, ox + w * 1.1):
            d.rounded_rectangle((x, h * .89, x + w * .14, h * .95), 20, fill=(96, 66, 60), outline=(50, 35, 30), width=5)
            d.ellipse((x + w * .03, h * .89, x + w * .11, h * .915), fill=(50, 35, 30))
    if "table" in words:                                         # low table laid with bowls and chopsticks
        cx, y = ox + w / 2, h * .74
        d.rounded_rectangle((cx - w * .8, y, cx + w * .8, y + h * .05), 12, fill=(170, 112, 70), outline=(80, 50, 35), width=6)
        for x in (cx - w * .72, cx + w * .66):
            d.rectangle((x, y + h * .05, x + w * .06, h - 2), fill=(120, 78, 50))
        for x in (cx - w * .4, cx + w * .4):
            d.chord((x - 85, y - 95, x + 85, y + 30), 0, 180, fill=(255, 255, 255), outline=(70, 90, 130), width=6)
            d.line((x + 70, y - 8, x + 150, y - 14), fill=(90, 55, 35), width=7)
        d.ellipse((cx - 60, y - 26, cx + 60, y + 6), fill=(240, 240, 235), outline=(70, 90, 130), width=5)
    if "cup" in words:
        cup(d, ox + w * .76, h * .7)
    ink, cx = (80, 55, 40), ox + w / 2
    if "book" in words:
        for a, b in ((-.3, 0), (0, .3)):
            d.rounded_rectangle((cx + w * a, h * .6, cx + w * b, h * .74), 8, fill=(255, 250, 235), outline=ink, width=6)
            for k in range(3):
                d.line((cx + w * a + 20, h * (.635 + .03 * k), cx + w * b - 20, h * (.635 + .03 * k)), fill=(150, 150, 160), width=5)
    if "broom" in words:
        d.line((ox + w * .72, h * .45, ox + w * 1.18, h * .88), fill=(150, 105, 60), width=18)
        d.polygon([(ox + w * 1.14, h * .84), (ox + w * 1.24, h * .88), (ox + w * 1.28, h - 4), (ox + w * .98, h - 4)], fill=(230, 185, 80), outline=ink)
    if "laundry" in words:
        for k, c in enumerate(((235, 110, 110), (110, 170, 230), (250, 250, 250))):
            d.ellipse((cx - w * .3 + k * w * .18, h * .56, cx - w * .04 + k * w * .18, h * .68), fill=c, outline=ink, width=4)
        d.polygon([(cx - w * .36, h * .63), (cx + w * .36, h * .63), (cx + w * .28, h * .8), (cx - w * .28, h * .8)], fill=(205, 160, 105), outline=ink)
    if "box" in words:
        d.rounded_rectangle((cx - w * .34, h * .6, cx + w * .34, h * .82), 10, fill=(200, 155, 100), outline=ink, width=6)
        d.rectangle((cx - w * .06, h * .6, cx + w * .06, h * .82), fill=(225, 200, 150))
    if "dishes" in words:                                      # sink, tap, plate, bubbles
        d.line((cx + w * .34, h * .72, cx + w * .34, h * .52, cx + w * .14, h * .52, cx + w * .14, h * .57), fill=(130, 140, 155), width=18)
        d.ellipse((cx - w * .24, h * .56, cx + w * .16, h * .74), fill=(255, 255, 255), outline=(70, 90, 130), width=7)
        d.ellipse((cx - w * .15, h * .6, cx + w * .07, h * .7), outline=(160, 180, 210), width=5)
        d.rounded_rectangle((cx - w * .5, h * .7, cx + w * .5, h * .86), 18, fill=(190, 200, 212), outline=(90, 100, 120), width=7)
        d.rectangle((cx - w * .44, h * .7, cx + w * .44, h * .74), fill=(120, 190, 235))
        for x, y, r in ((-.34, .68, 24), (-.22, .7, 18), (.2, .68, 26), (.32, .7, 16)):
            d.ellipse((cx + w * x - r, h * y - r, cx + w * x + r, h * y + r), fill=(255, 255, 255), outline=(110, 180, 235), width=4)
    if "tv" in words:                                          # a set beside them, remote in hand
        x = ox + w * .98
        d.rounded_rectangle((x, h * .42, out.width - 4, h * .7), 14, fill=(45, 45, 55))
        d.rectangle((x + 12, h * .44, out.width - 16, h * .68), fill=(120, 190, 235))
        d.rectangle((x + 20, h * .7, out.width - 20, h * .86), fill=(150, 105, 70))
        d.rounded_rectangle((ox + w * .7, h * .62, ox + w * .8, h * .72), 8, fill=(60, 60, 70))
    dark, mid = (60, 60, 70), ox + w / 2
    if "pay" in words:                                            # card in hand over a pay terminal
        d.rounded_rectangle((mid + w * .14, h * .66, mid + w * .46, h * .86), 14, fill=dark)
        d.rectangle((mid + w * .18, h * .69, mid + w * .42, h * .74), fill=(150, 220, 170))
        d.rounded_rectangle((mid + w * .02, h * .6, mid + w * .26, h * .67), 10, fill=(80, 130, 210), outline=dark, width=5)
    if "umbrella" in words:
        d.line((mid + w * .54, h * .14, mid + w * .54, h * .66), fill=dark, width=14)
        d.pieslice((mid - w * .2, -h * .02, mid + w * 1.1, h * .24), 180, 360, fill=(220, 80, 90), outline=dark, width=6)
    if "search" in words:                                          # question mark + magnifier
        d.text((ox + w * .92, 0), "?", font=ImageFont.load_default(size=130), fill=(240, 150, 40), stroke_width=5, stroke_fill=(255, 255, 255))
        d.ellipse((mid + w * .16, h * .56, mid + w * .5, h * .72), fill=(200, 230, 250), outline=dark, width=14)
        d.line((mid + w * .2, h * .71, mid + w * .04, h * .8), fill=(120, 80, 50), width=24)
    if "directions" in words:                                      # open paper map held out
        for k, c in enumerate(((240, 234, 214), (228, 220, 196), (240, 234, 214))):
            x = mid - w * .36 + k * w * .24
            d.rectangle((x, h * .6, x + w * .24, h * .76), fill=c, outline=dark, width=5)
        d.line((mid - w * .28, h * .72, mid - w * .06, h * .65, mid + w * .1, h * .71, mid + w * .26, h * .64), fill=(220, 80, 70), width=10)
    edge, m = (70, 55, 55), ox + w / 2
    if "write" in words:
        d.polygon([(m - w * .3, h * .66), (m + w * .22, h * .64), (m + w * .28, h * .8), (m - w * .26, h * .82)], fill=(255, 255, 250), outline=edge)
        for k in range(3):
            d.line((m - w * .2, h * (.69 + .035 * k), m + w * .16, h * (.68 + .035 * k)), fill=(120, 130, 170), width=6)
        d.line((m + w * .12, h * .72, m + w * .34, h * .55), fill=(240, 170, 50), width=18)
    if "hand" in words:
        d.line((m + w * .26, h * .58, m + w * .5, h * .14), fill=(90, 60, 60), width=int(w * .13))
        d.line((m + w * .26, h * .58, m + w * .5, h * .14), fill=(250, 214, 190), width=int(w * .1))
        d.ellipse((m + w * .42, h * .06, m + w * .58, h * .17), fill=(250, 214, 190), outline=edge, width=4)
    if "laptop" in words:
        d.rounded_rectangle((m - w * .32, h * .54, m + w * .32, h * .74), 12, fill=(150, 155, 170), outline=edge, width=6)
        d.ellipse((m - 22, h * .64 - 22, m + 22, h * .64 + 22), fill=(220, 225, 235))
        d.rounded_rectangle((m - w * .42, h * .74, m + w * .42, h * .79), 8, fill=(120, 124, 140), outline=edge, width=4)
    if "present" in words:                                        # chart board beside the speaker
        x = ox + w * .98
        d.rectangle((x, h * .18, out.width - 4, h * .6), fill=(255, 255, 255), outline=edge, width=8)
        bw = (out.width - x - 40) / 3
        for k, (c, t) in enumerate((((80, 130, 210), .48), ((90, 170, 110), .38), ((220, 90, 80), .28))):
            d.rectangle((x + 20 + k * bw, h * t, x + 10 + (k + 1) * bw, h * .56), fill=c)
        d.line((m + w * .3, h * .6, x + 20, h * .45), fill=(120, 80, 50), width=12)
    if "cake" in words:
        d.rounded_rectangle((m - w * .34, h * .66, m + w * .34, h * .82), 18, fill=(255, 226, 214), outline=edge, width=6)
        d.rectangle((m - w * .34, h * .72, m + w * .34, h * .75), fill=(220, 90, 110))
        for k in (-.2, 0, .2):
            d.rectangle((m + w * k - 8, h * .58, m + w * k + 8, h * .66), fill=(90, 150, 220))
            d.ellipse((m + w * k - 13, h * .53, m + w * k + 13, h * .58), fill=(255, 180, 50))
    if "gift" in words:
        d.rounded_rectangle((m - w * .26, h * .62, m + w * .26, h * .82), 10, fill=(220, 80, 100), outline=edge, width=6)
        d.rectangle((m - w * .04, h * .62, m + w * .04, h * .82), fill=(250, 210, 90))
        for a in (-1, 1):
            d.ellipse((m + a * w * .09 - 40, h * .56, m + a * w * .09 + 40, h * .62), outline=(250, 210, 90), width=14)
    if "cry" in words:
        for x in (m - w * .2, m + w * .2):
            for k in range(3):
                d.ellipse((x - 14, h * (.32 + .06 * k), x + 14, h * (.36 + .06 * k)), fill=(110, 185, 240), outline=(60, 120, 180), width=3)
    if "angry" in words:
        x, y = m + w * .34, h * .08
        for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            d.arc((x + a * 38 - 30, y + b * 38 - 30, x + a * 38 + 30, y + b * 38 + 30), {(-1, -1): 0, (1, -1): 90, (1, 1): 180, (-1, 1): 270}[(a, b)],
                  {(-1, -1): 90, (1, -1): 180, (1, 1): 270, (-1, 1): 360}[(a, b)], fill=(220, 60, 50), width=14)
    if "surprised" in words:
        d.text((m + w * .36, 0), "!", font=ImageFont.load_default(size=150), fill=(240, 150, 40), stroke_width=6, stroke_fill=(255, 255, 255))
    if "sorry" in words:                                          # palms together, sweat drop
        d.polygon([(m - w * .1, h * .68), (m, h * .54), (m + w * .1, h * .68)], fill=(250, 214, 190), outline=edge)
        d.line((m, h * .55, m, h * .68), fill=edge, width=4)
        d.ellipse((m + w * .34, h * .16, m + w * .42, h * .25), fill=(120, 190, 240))
    if "love" in words:                                           # hearts: affection, thanks, a warm moment
        for x, y, r in ((m + w * .36, h * .14, 32), (m - w * .42, h * .2, 24), (m + w * .48, h * .02, 20)):
            d.ellipse((x - r, y - r / 2, x, y + r / 2), fill=(235, 90, 120))
            d.ellipse((x, y - r / 2, x + r, y + r / 2), fill=(235, 90, 120))
            d.polygon([(x - r, y), (x + r, y), (x, y + r)], fill=(235, 90, 120))
    if "medicine" in words:
        x, y = ox + w * .2, h * .7
        d.rounded_rectangle((x - 34, y - 76, x + 34, y), 12, fill=(240, 150, 60), outline=(90, 55, 35), width=5)
        d.rectangle((x - 24, y - 100, x + 24, y - 76), fill=(255, 255, 255), outline=(90, 55, 35), width=4)
        d.rectangle((x - 8, y - 56, x + 8, y - 20), fill=(255, 255, 255))
        d.rectangle((x - 18, y - 46, x + 18, y - 30), fill=(255, 255, 255))
    if "tray" in words:
        cx, y = ox + w / 2, h * .66
        d.rounded_rectangle((cx - w * .42, y, cx + w * .42, y + h * .05), 10, fill=(150, 98, 62), outline=(80, 50, 35), width=5)
        for x in (cx - w * .2, cx + w * .2):
            d.rounded_rectangle((x - 34, y - 58, x + 34, y), 14, fill=(255, 255, 255), outline=(80, 60, 60), width=5)
            d.ellipse((x - 26, y - 56, x + 26, y - 40), fill=(150, 180, 90))
    if "cast" in words:
        cast((ox + w * .64, h * .72), (ox + w * .68, h * .95))
    if "crutches" in words:
        for x, dx in ((ox - w * .02, -w * .2), (ox + w * 1.02, w * .2)):
            d.line((x, h * .52, x + dx, h - 6), fill=(90, 90, 100), width=20)
            d.line((x - 40, h * .52, x + 40, h * .52), fill=(90, 90, 100), width=26)
    return out


def sofa(d, xs, floor):
    """One shared couch behind everyone who is sitting."""
    x0, x1 = min(xs) - 230, max(xs) + 230
    d.rounded_rectangle((x0, floor - 330, x1, floor - 40), 60, fill=(198, 112, 96))
    d.rounded_rectangle((x0, floor - 130, x1, floor - 30), 40, fill=(222, 138, 118))
    for x in (x0 - 30, x1 - 50):
        d.rounded_rectangle((x, floor - 210, x + 80, floor - 20), 36, fill=(176, 94, 80))
