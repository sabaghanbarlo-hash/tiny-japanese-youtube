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

    y = y0 + 180
    if incoming:
        y = bubble(incoming, y, False)
    if age > 0.6:
        bubble(text, y, True)
    for i in range(4):
        d.rounded_rectangle((x0 - 55, 430 + i * 105, x0 + 28, 515 + i * 105), 42, fill=SKIN, outline=SHADE, width=3)
    d.rounded_rectangle((x0 + pw - 50, 610, x0 + pw + 75, 850), 60, fill=SKIN, outline=SHADE, width=3)
    return out
