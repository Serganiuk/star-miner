"""How well is the signature label read? Draws it the way the game does: small, on a blue pill, zeros with a dot inside."""
import json, os, random, sys, time
here = sys.argv[1]
sys.path.insert(0, os.path.join(here, "app"))
import eyes
from PIL import Image, ImageDraw, ImageFilter, ImageFont
db = json.load(open(os.path.join(here, "app", "site", "data", "db.json"), encoding="utf-8"))
def font(size):
    f = ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", size)
    try: f.set_variation_by_name("SemiBold SemiCondensed")
    except Exception: pass
    return f
def scene(value, seed):
    R = random.Random(seed); k = 4
    base = R.choice([(22, 58, 84), (30, 90, 130), (12, 18, 30), (70, 110, 140), (90, 85, 70)])
    im = Image.new("RGB", (3440, 1440), base); q = ImageDraw.Draw(im)
    for _ in range(1500):
        x, y, z = R.random() * 3440, R.random() * 1440, R.choice((1, 2, 3)); q.ellipse((x, y, x + z, y + z * 1.4), fill=(225, 235, 245))
    size = R.choice((12, 13, 14, 15)); cx, cy = 1696 + R.uniform(-60, 60), 555 + R.uniform(-45, 45)
    w = int(size * 4.9 + (len(value) - 5) * size * .55); h = int(size * 1.35)
    pill = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0)); p = ImageDraw.Draw(pill); f = font(size * k)
    p.rounded_rectangle((0, 0, w * k - 1, h * k - 1), 3 * k, fill=(90, 130, 200, 170)); W = (238, 244, 250, 255)
    p.ellipse((size * k * .9, k, size * k * 1.6, k + size * k * .7), outline=W, width=k); p.rectangle((size * k * .8, h * k * .78, size * k * 1.8, h * k * .9), fill=W)
    x = size * k * 2.3
    for c in value:
        p.text((x, h * k / 2), c, font=f, fill=W, anchor="lm"); a = p.textlength(c, font=f)
        if c == "0": p.ellipse((x + a / 2 - .06 * size * k, h * k / 2 - .02 * size * k, x + a / 2 + .06 * size * k, h * k / 2 + .14 * size * k), fill=W)
        x += a
    pill = pill.resize((w, h), Image.LANCZOS); im.paste(pill, (int(cx - w / 2), int(cy - h / 2)), pill)
    q.text((1640, 450), "61º     5.0km", font=font(22), fill=(240, 160, 30)); q.text((1860, 760), "STRONG", font=font(16), fill=(90, 230, 120))
    return im.filter(ImageFilter.GaussianBlur(R.choice((.4, .6, .8))))
ocr = eyes.windows_ocr(); sigs = eyes.known(db, ["Nyx System"])[1]
here = eyes.here_ores(db, ["Nyx System"]); R0 = random.Random(3)
VALUES = [f"{r['sig'] * c:,}" for r in db["mining"]["rocks"] if r.get("sig") and r["k"] in here and (r.get("cl") or [9, 9])[1] <= 8 for c in range(r["cl"][0], r["cl"][1] + 1)]
VALUES = sorted(set(VALUES)) + ["6,370", "3,400", "3,185", "4,300", "2,000", "3,900"]; print("in Nyx", len(VALUES), sorted(here))
right = wrong = none = found = 0; cost = []
for j, v in enumerate(VALUES * 2):
    P = eyes.Plate(); im = scene(v, j); s = None
    if j < 3:
        from io import BytesIO; import base64
        b = BytesIO(); im.crop((1590, 480, 1800, 640)).save(b, "PNG"); print("PNG", j, base64.b64encode(b.getvalue()).decode())
    log = []
    for n in range(5):
        t = time.time(); boxes = eyes.pills(im); a = time.time() - t; texts = [eyes.read_plate(im, ocr, b, n) for b in boxes]; cost.append((a, time.time() - t))
        reads = [r for x in texts for r in eyes.number_like(x)]; log.append((boxes, texts)); s = P.put(reads, db, ["Nyx System"], n * .5) or s
    want = int(v.replace(",", "")); found += bool(log[0][0]); ok = s and s["sig"] == want
    right += bool(ok); none += s is None; wrong += bool(s) and not ok
    if not ok or j < 6: print(v, "OK" if ok else s, eyes.weigh([r for l in log for x in l[1] for r in eyes.number_like(x)], eyes.groups(db, ["Nyx System"]))[:2], log)
print("TOTAL", len(VALUES) * 2, "right", right, "wrong", wrong, "none", none, "plate found", found, "seconds", [round(max(c), 3) for c in zip(*cost)])
