#!/usr/bin/env python3
"""Developer tool: draws the program's icon (Windows .ico and the Home Screen pictures).
Needs: playwright with Chrome, Pillow, numpy."""
import base64, io, math, os, random
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SITE = os.path.join(ROOT, "site"); N = 1024
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome"), args=["--no-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    g = b.new_page(); g.set_content("<body></body>")
    src = open(os.path.join(SITE, "art.js"), encoding="utf-8").read()
    g.add_script_tag(content=src)
    png = g.evaluate("() => { if (!Art.start()) throw 'no WebGL'; return Art.drawOre('hadanite', true, 900).toDataURL('image/png').split(',')[1]; }")
    b.close()
gem = Image.open(io.BytesIO(base64.b64decode(png))).convert("RGBA"); gem = gem.crop(gem.getbbox())
print("crystal", gem.size)
# space: deep blue to violet, a warm glow behind the crystal, a few stars
y, x = np.mgrid[0:N, 0:N] / N
d = np.hypot(x - .5, y - .5); glow = np.exp(-(d / .27) ** 2)
sky = np.stack([10 + 34 * y + 225 * glow * .85, 18 + 14 * (1 - y) + 120 * glow * .85, 44 + 46 * y + 60 * glow], -1)
im = Image.fromarray(np.clip(sky, 0, 255).astype("uint8")).convert("RGB")
q = ImageDraw.Draw(im); random.seed(8)
for _ in range(46):
    a, c, r = random.random() * N, random.random() * N, random.choice((2, 2, 3, 5)); q.ellipse((a - r, c - r, a + r, c + r), fill=(225, 235, 255))
def light(draw, blur):
    l = Image.new("RGB", (N, N)); draw(ImageDraw.Draw(l)); return l.filter(ImageFilter.GaussianBlur(blur))
def add(l):
    global im
    im = ImageChops.add(im, l)
w = int(N * .9); gem = gem.resize((w, int(gem.height * w / gem.width)), Image.LANCZOS); at = ((N - w) // 2, int(N * .95) - gem.height)
im.paste(gem, at, gem)
hit = (int(N * .53), int(N * .56))
beam = lambda c, k: lambda q: q.line((-40, int(N * .06), *hit), fill=c, width=k)
add(light(beam((20, 130, 190), 90), 34)); add(light(beam((60, 200, 255), 40), 9)); add(light(beam((255, 255, 255), 16), 3))
spark = lambda c, r: lambda q: q.ellipse((hit[0] - r, hit[1] - r, hit[0] + r, hit[1] + r), fill=c)
add(light(spark((60, 150, 190), 130), 60)); add(light(spark((255, 255, 255), 44), 14))
def rays(q):
    for i in range(8):
        a = i * math.pi / 4 + .2; r = 190 if i % 2 else 120
        q.line((*hit, hit[0] + r * math.cos(a), hit[1] + r * math.sin(a)), fill=(255, 235, 190), width=8)
add(light(rays, 4))
full = im.copy()
for n in (192, 512): full.resize((n, n), Image.LANCZOS).save(os.path.join(SITE, f"icon-{n}.png"))
m = Image.new("L", (N, N)); ImageDraw.Draw(m).rounded_rectangle((16, 16, N - 17, N - 17), 210, fill=255); m = m.filter(ImageFilter.GaussianBlur(1.5))
im = im.convert("RGBA"); im.putalpha(m)
edge = Image.new("RGBA", (N, N)); ImageDraw.Draw(edge).rounded_rectangle((22, 22, N - 23, N - 23), 204, outline=(255, 190, 90, 230), width=14); im = Image.alpha_composite(im, edge)
im.resize((256, 256), Image.LANCZOS).save(os.path.join(ROOT, "helper", "star-miner.ico"), sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)], bitmap_format="bmp")
im.resize((256, 256), Image.LANCZOS).save(os.path.join(ROOT, "docs", "icon.png"))
