"""Held body poses. Script line before dialogue: @pose Alex bed cast | Mika sit   (lasts until changed, '@pose Alex stand', or a new scene)."""
from PIL import Image, ImageDraw, ImageFont

WORDS = ("stand", "sit", "bed", "cast", "crutches", "tray", "cup", "wheelchair", "fever", "medicine", "sleep", "fallen")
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
    out = Image.new("RGBA", (int(w * 1.6), h), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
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
    out.alpha_composite(s, (ox, 0))
    if "cup" in words:
        cup(d, ox + w * .76, h * .7)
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
