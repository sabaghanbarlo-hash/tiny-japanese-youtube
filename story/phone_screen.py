"""Close-up of a character's hand holding a phone, with a chat on screen. Script line: @phone Mika  (optional: | incoming text)"""
from PIL import Image, ImageDraw, ImageFilter

SKIN, SHADE = (246, 208, 180), (222, 170, 142)


def draw(L, fr, owner, incoming, text, age):
    W, H = fr.size
    out = Image.blend(fr.convert("RGB").filter(ImageFilter.GaussianBlur(14)), Image.new("RGB", (W, H), (40, 30, 45)), 0.35)
    d = ImageDraw.Draw(out)
    x0, y0, pw = W // 2 - 270, 30, 540
    acc = L.CHARS[owner]["accent"]
    d.ellipse((x0 - 40, 640, x0 + pw + 80, 1010), fill=SKIN)
    d.rounded_rectangle((x0 + 90, 850, x0 + pw - 40, H + 90), 90, fill=SKIN)
    d.rounded_rectangle((x0, y0, x0 + pw, H - 90), 60, fill=(36, 36, 44))
    d.rounded_rectangle((x0 + 18, y0 + 18, x0 + pw - 18, H - 108), 46, fill=(247, 243, 238))
    d.rounded_rectangle((W // 2 - 70, y0 + 30, W // 2 + 70, y0 + 58), 14, fill=(36, 36, 44))
    other = next((n for n in L.CHARS if n != owner and not L.CHARS[n].get("extra")), "Friend")
    d.rectangle((x0 + 18, y0 + 75, x0 + pw - 18, y0 + 150), fill=acc)
    d.text((W // 2, y0 + 112), other, font=L.font(40), fill=(255, 255, 255), anchor="mm")

    def bubble(msg, y, mine):
        f = L.font(36, False)
        lines = L.wrap(msg, f, pw - 170)
        bw = int(max(f.getlength(s) for s in lines)) + 48
        bh = 52 * len(lines) + 32
        bx = x0 + pw - 40 - bw if mine else x0 + 40
        d.rounded_rectangle((bx, y, bx + bw, y + bh), 30, fill=acc if mine else (255, 255, 255))
        for i, s in enumerate(lines):
            d.text((bx + 24, y + 18 + 52 * i), s, font=f, fill=(255, 255, 255) if mine else (50, 40, 55))
        return y + bh + 24

    kind = incoming.strip("[]").lower() if incoming.startswith("[") else ""
    if kind:
        screen(L, d, kind, other, L.CHARS, owner, x0 + 18, y0 + 75, x0 + pw - 18, H - 108)
    y = y0 + 180
    if kind:
        pass
    elif incoming:
        y = bubble(incoming, y, False)
    if age > 0.6 and not kind:
        bubble(text, y, True)
    for i in range(4):
        d.rounded_rectangle((x0 - 55, 430 + i * 105, x0 + 28, 515 + i * 105), 42, fill=SKIN, outline=SHADE, width=3)
    d.rounded_rectangle((x0 + pw - 50, 610, x0 + pw + 75, 850), 60, fill=SKIN, outline=SHADE, width=3)
    return out


def screen(L, d, kind, other, chars, owner, x0, y0, x1, y1):
    """Full screens: call, video, map, photo, alarm, shop."""
    cx, white, ink = (x0 + x1) // 2, (255, 255, 255), (50, 40, 55)

    def face(x, y, r, name):
        d.ellipse((x - r, y - r, x + r, y + r), fill=(250, 214, 190), outline=chars[name]["accent"], width=12)
        for s in (-1, 1):
            d.ellipse((x + s * r * .35 - 9, y - r * .15 - 9, x + s * r * .35 + 9, y - r * .15 + 9), fill=ink)
        d.arc((x - r * .4, y, x + r * .4, y + r * .5), 20, 160, fill=ink, width=8)
        d.chord((x - r, y - r, x + r, y - r * .1), 180, 360, fill=(110, 76, 58))

    def button(x, y, color):
        d.ellipse((x - 55, y - 55, x + 55, y + 55), fill=color)
        d.arc((x - 30, y - 30, x + 30, y + 30), 100, 190, fill=white, width=16)

    def label(y, text, size=42, fill=ink):
        d.text((cx, y), text, font=L.font(size), fill=fill, anchor="mm")

    if kind == "call":
        d.rectangle((x0, y0, x1, y1), fill=(60, 66, 100))
        face(cx, y0 + 230, 110, other)
        label(y0 + 400, other, 56, white)
        label(y0 + 465, "...", 56, white)
        button(x0 + 120, y1 - 100, (220, 80, 70))
        button(x1 - 120, y1 - 100, (80, 180, 100))
    elif kind == "video":
        d.rectangle((x0, y0, x1, y1), fill=(196, 214, 226))
        face(cx, (y0 + y1) // 2 - 40, 150, other)
        d.rounded_rectangle((x1 - 180, y0 + 20, x1 - 20, y0 + 220), 20, fill=(240, 228, 214))
        face(x1 - 100, y0 + 120, 55, owner)
        button(cx, y1 - 90, (220, 80, 70))
    elif kind == "map":
        d.rectangle((x0, y0, x1, y1), fill=(228, 236, 214))
        for y in range(y0 + 90, y1, 170):
            d.line((x0, y, x1, y + 40), fill=white, width=34)
        for x in range(x0 + 80, x1, 160):
            d.line((x, y0, x - 30, y1), fill=white, width=28)
        d.line((x0 + 95, y1 - 100, x0 + 80, y0 + 300, x1 - 120, y0 + 320, x1 - 130, y0 + 170), fill=(66, 120, 230), width=18)
        d.ellipse((x0 + 68, y1 - 128, x0 + 122, y1 - 74), fill=(66, 120, 230), outline=white, width=7)
        px, py = x1 - 130, y0 + 150
        d.polygon([(px - 34, py - 30), (px + 34, py - 30), (px, py + 40)], fill=(220, 70, 60))
        d.ellipse((px - 40, py - 80, px + 40, py), fill=(220, 70, 60), outline=white, width=6)
    elif kind == "photo":
        d.rectangle((x0, y0, x1, y1), fill=(30, 30, 38))
        top, bot = y0 + 100, y1 - 120
        d.rectangle((x0, top, x1, bot), fill=(180, 220, 246))
        d.ellipse((x1 - 140, top + 30, x1 - 50, top + 120), fill=(250, 210, 90))
        d.rectangle((x0, bot - 140, x1, bot), fill=(130, 190, 110))
        face(cx - 100, bot - 210, 85, owner)
        face(cx + 100, bot - 210, 85, other)
    elif kind == "alarm":
        d.rectangle((x0, y0, x1, y1), fill=(40, 44, 70))
        label(y0 + 150, "7:00", 120, white)
        bx, by = cx, y0 + 390
        d.pieslice((bx - 90, by - 90, bx + 90, by + 90), 180, 360, fill=(250, 200, 70))
        d.rectangle((bx - 90, by, bx + 90, by + 40), fill=(250, 200, 70))
        d.ellipse((bx - 24, by + 40, bx + 24, by + 84), fill=(250, 200, 70))
        for s in (-1, 1):
            d.arc((bx + s * 130 - 40, by - 70, bx + s * 130 + 40, by + 30), 300 if s > 0 else 120, 60 if s > 0 else 240, fill=white, width=10)
        d.rounded_rectangle((cx - 150, y1 - 140, cx + 150, y1 - 50), 45, fill=(220, 80, 70))
    elif kind == "shop":
        d.rectangle((x0, y0, x1, y1), fill=(247, 243, 238))
        for k, c in enumerate(((220, 90, 80), (80, 130, 210), (90, 170, 110), (240, 180, 60))):
            bx, by = x0 + 25 + (k % 2) * 240, y0 + 25 + (k // 2) * 250
            d.rounded_rectangle((bx, by, bx + 215, by + 225), 18, fill=white, outline=(200, 196, 190), width=3)
            d.polygon([(bx + 70, by + 45), (bx + 145, by + 45), (bx + 185, by + 85), (bx + 155, by + 105), (bx + 150, by + 165),
                       (bx + 65, by + 165), (bx + 60, by + 105), (bx + 30, by + 85)], fill=c)
            d.rounded_rectangle((bx + 60, by + 185, bx + 155, by + 205), 8, fill=(90, 80, 90))
        d.rounded_rectangle((cx - 150, y1 - 110, cx + 150, y1 - 35), 38, fill=(240, 140, 60))
        label(y1 - 73, "¥ / €", 40, white)
