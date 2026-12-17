import math
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, H = 1080, 1920
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def F(s):
    try:
        return ImageFont.truetype(FB, s)
    except OSError:
        return ImageFont.load_default()

def sky_sea(sea_y=900, sun=(780, 640)):
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    for y in range(sea_y):
        t = y / sea_y
        d.line([(0, y), (W, y)], fill=(int(40 + 215 * t ** 1.6), int(110 + 60 * t), int(210 - 60 * t)))
    for y in range(sea_y, H):
        t = (y - sea_y) / (H - sea_y)
        d.line([(0, y), (W, y)], fill=(int(30 - 20 * t), int(120 - 70 * t), int(150 - 90 * t)))
    glow = Image.new("RGB", (W, H), (0, 0, 0)); g = ImageDraw.Draw(glow)
    g.ellipse([sun[0] - 260, sun[1] - 260, sun[0] + 260, sun[1] + 260], fill=(255, 210, 140))
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    img = Image.blend(img, Image.composite(glow, img, glow.convert("L")), 0.55)
    d = ImageDraw.Draw(img); d.ellipse([sun[0] - 42, sun[1] - 42, sun[0] + 42, sun[1] + 42], fill=(255, 240, 200))
    return img

def ship(img, x, y, s=1.0, bulb=True, cut=False):
    hull = [(x - 420 * s, y - 120 * s), (x + 330 * s, y - 120 * s), (x + 470 * s, y - 40 * s), (x + 300 * s, y + 60 * s), (x - 380 * s, y + 60 * s)]
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
    ld.polygon(hull, fill=(52, 56, 68, 255))
    ld.polygon([(x - 420 * s, y - 120 * s), (x + 330 * s, y - 120 * s), (x + 470 * s, y - 40 * s), (x - 380 * s, y - 40 * s)], fill=(78, 84, 100, 255))
    ld.rectangle([x - 420 * s, y - 118 * s, x + 330 * s, y - 104 * s], fill=(200, 50, 50, 255))
    ld.rectangle([x - 300 * s, y - 260 * s, x + 120 * s, y - 120 * s], fill=(232, 234, 238, 255))
    ld.rectangle([x - 300 * s, y - 200 * s, x + 120 * s, y - 188 * s], fill=(40, 60, 90, 255))
    ld.rectangle([x - 210 * s, y - 330 * s, x + 10 * s, y - 260 * s], fill=(200, 60, 50, 255))
    if bulb:
        ld.ellipse([x + 250 * s, y + 30 * s, x + 420 * s, y + 120 * s], fill=(255, 190, 60, 255) if cut else (70, 78, 98, 255))
    img.paste(layer, (0, 0), layer)
    if cut:
        d = ImageDraw.Draw(img)
        d.text((x + 335 * s, y + 150 * s), "BULB", font=F(int(44 * s)), fill=(255, 230, 150), anchor="mm")
    return img

def scene(name):
    if name == "hook":
        return ship(sky_sea(), 400, 900, 1.05, True, True)
    if name == "weight":
        return ship(sky_sea(), 400, 900, 1.05, True, False)
    if name == "bowwave":
        im = ship(sky_sea(), 380, 900, 1.05, False); d = ImageDraw.Draw(im)
        for k, r in enumerate([120, 220, 320]):
            d.arc([380 - r * 1.2 + 40, 900 - r * 0.5, 380 + r * 1.2 + 40, 900 + r * 0.5], 200, 340, fill=(255, 255, 255), width=10 - k * 2)
        return im
    if name == "secondwave":
        im = ship(sky_sea(), 380, 900, 1.05, True, True); d = ImageDraw.Draw(im)
        for k, r in enumerate([90, 170]):
            d.arc([600 - r, 1030 - r * 0.45, 600 + r, 1030 + r * 0.45], 180, 360, fill=(255, 240, 190), width=8 - k * 2)
        return im
    if name == "cancel":
        im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
        for y in range(H):
            d.line([(0, y), (W, y)], fill=(16 + y // 60, 28 + y // 70, 48 + y // 45))
        d.text((W // 2, 520), "TWO WAVES", font=F(72), fill=(255, 255, 255), anchor="mm")
        xs = range(0, W, 4)
        d.line([(x, 900 + 110 * math.sin(0.012 * x)) for x in xs], fill=(120, 200, 255), width=8)
        d.line([(x, 900 + 110 * math.sin(0.012 * x + math.pi)) for x in xs], fill=(255, 160, 90), width=8)
        d.line([(x, 1300) for x in xs], fill=(180, 255, 180), width=10)
        d.text((W // 2, 1420), "partly cancel", font=F(56), fill=(180, 255, 180), anchor="mm")
        return im
    if name == "design":
        im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
        for y in range(H):
            d.line([(0, y), (W, y)], fill=(16 + y // 60, 28 + y // 70, 48 + y // 45))
        x0, y0, x1, y1 = 140, 700, 940, 1500
        d.line([(x0, y1), (x1, y1)], fill=(220, 220, 220), width=6)
        d.line([(x0, y0), (x0, y1)], fill=(220, 220, 220), width=6)
        pts = [(x0 + (x1 - x0) * i / 100, y1 - (y1 - y0) * (0.2 + 0.6 * ((i / 100 - 0.6) ** 2) * 4)) for i in range(101)]
        d.line(pts, fill=(120, 255, 160), width=12)
        mx = x0 + (x1 - x0) * 0.6
        d.line([(mx, y0), (mx, y1)], fill=(255, 220, 120), width=4)
        d.text((mx, y0 - 40), "design speed", font=F(52), fill=(255, 220, 120), anchor="mm")
        d.text((W // 2, 1640), "lower drag at the speed it lives at", font=F(44), fill=(230, 230, 230), anchor="mm")
        return im
    raise ValueError("unknown scene " + name)
