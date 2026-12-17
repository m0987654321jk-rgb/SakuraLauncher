import math, random
from PIL import Image, ImageDraw, ImageFilter
random.seed(7)

def petal_layer(size, angle, length, width, color):
    L = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    cx = cy = size // 2
    d.ellipse([cx - width, cy - length, cx + width, cy], fill=color)
    d.polygon([(cx - 14, cy - length - 2), (cx, cy - length + 26), (cx + 14, cy - length - 2)], fill=(0, 0, 0, 0))
    return L.rotate(angle, center=(cx, cy), resample=Image.BICUBIC)

def flower(size, pal=((255, 154, 198), (255, 111, 165), (255, 205, 226))):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0)); s = size / 512
    for i in range(5):
        for scale, col in ((1.0, pal[1]), (0.72, pal[0])):
            img.alpha_composite(petal_layer(size, i * 72, int(210 * s * scale), int(78 * s * scale), col + (255,)))
    d = ImageDraw.Draw(img); c = size // 2
    d.ellipse([c - 34 * s, c - 34 * s, c + 34 * s, c + 34 * s], fill=(255, 224, 120, 255))
    for i in range(10):
        a = i * 36 * math.pi / 180
        x, y = c + math.cos(a) * 70 * s, c + math.sin(a) * 70 * s
        d.line([c, c, x, y], fill=(255, 240, 200, 255), width=max(1, int(3 * s)))
        d.ellipse([x - 7 * s, y - 7 * s, x + 7 * s, y + 7 * s], fill=(255, 200, 90, 255))
    return img

# logo
logo = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
glow = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([40, 40, 472, 472], fill=(255, 90, 160, 120))
logo.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40))); logo.alpha_composite(flower(512)); logo.save("assets/logo.png")
logo.resize((256, 256)).save("assets/icon.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])

# background
W, H = 1920, 1080
bg = Image.new("RGB", (W, H)); px = bg.load()
for y in range(H):
    for x in range(0, W):
        t = (x / W) * 0.6 + (y / H) * 0.4
        px[x, y] = (int(18 + 50 * t), int(10 + 8 * t), int(32 + 55 * t))
bg = bg.convert("RGBA")
for _ in range(14):
    r = random.randint(120, 380); x, y = random.randint(0, W), random.randint(0, H)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(L).ellipse([x - r, y - r, x + r, y + r], fill=(255, random.randint(60, 120), random.randint(140, 200), 38))
    bg.alpha_composite(L.filter(ImageFilter.GaussianBlur(70)))
for _ in range(55):
    s = random.randint(34, 130); f = flower(s).rotate(random.randint(0, 360), expand=True)
    a = random.randint(40, 150); f.putalpha(f.getchannel("A").point(lambda v: v * a // 255))
    if s < 70: f = f.filter(ImageFilter.GaussianBlur(1.2))
    bg.alpha_composite(f, (random.randint(-40, W - 40), random.randint(-40, H - 40)))
bg.convert("RGB").save("assets/bg.jpg", quality=90)
print("ok")
