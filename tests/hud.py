"""Draws the mining screen of a 3440x1440 monitor in its true size and reads it with the program's own reader (Windows only)."""
import json, os, random, sys, time
here = sys.argv[1]
sys.path.insert(0, os.path.join(here, "app"))
import eyes
from PIL import Image, ImageDraw, ImageFilter, ImageFont
db = json.load(open(os.path.join(here, "app", "site", "data", "db.json"), encoding="utf-8"))
def font(size):
    f = ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", size)
    try: f.set_variation_by_name("Bold SemiCondensed")
    except Exception as e: print("font", e)
    return f
def scene(scanned, tag=None, label=None, effect=True):
    random.seed(5); im = Image.new("RGB", (3440, 1440), (22, 58, 84)); q = ImageDraw.Draw(im)
    for _ in range(900):
        x, y, z = random.random() * 3440, random.random() * 1440, random.choice((1, 2, 3)); q.ellipse((x, y, x + z, y + z), fill=(225, 235, 245))
    W, Y = (238, 244, 250), (240, 215, 70)
    def T(x, y, t, s=17, c=W, right=False): q.text((x, y), t, font=font(s), fill=c, anchor="ra" if right else "la")
    X = 2174
    T(X, 700, "SCAN RESULTS", 20)
    if scanned:
        T(X, 735, "LINDINIUM (ORE)", 16, Y)
        for i, (a, b) in enumerate((("MASS:", "16782"), ("RESISTANCE:", "41%"), ("INSTABILITY:", "219.74"))): T(X, 757 + i * 21, a, 16, Y); T(X + 185, 755 + i * 21, b, 16, Y, True)
        if effect: T(X + 138, 777, "-30%", 13, W, True)
        q.rectangle((X, 822, X + 178, 836), fill=(150, 60, 75)); T(X + 55, 820, "IMPOSSIBLE", 15)
        T(X, 852, "COMPOSITION", 19); T(X + 180, 848, "16.42 SCU", 15, W, True)
        for i, (a, b, c) in enumerate((("15.06%", "LINDINIUM (ORE)", "505"), ("32.90%", "LINDINIUM (ORE)", "505"), ("8.00%", "TUNGSTEN (ORE)", "530"), ("44.02%", "INERT MATERIALS", "0"))): T(X - 2, 912 + i * 15, a, 13, Y); T(X + 55, 911 + i * 15, b, 13); T(X + 175, 910 + i * 15, c, 13, W, True)
    else: T(X, 730, "NO DATA", 12)
    T(X - 38, 1082, "CARGO  25.54 / 48.00 SCU", 19)
    for i, (a, b, c) in enumerate((("13.56", "BEXALITE (RAW)", "302"), ("6.86", "INERT MATERIALS", "0"), ("1.29", "BEXALITE (RAW)", "597"), ("1.54", "BEXALITE (RAW)", "632"), ("0.93", "IRON (ORE)", "710"), ("0.88", "BORASE (ORE)", "504"), ("0.48", "GOLD (ORE)", "644"))): T(X - 44, 1144 + i * 16, a + " SCU", 13, Y); T(X + 22, 1144 + i * 16, b, 13); T(X + 168, 1143 + i * 16, c, 13, W, True)
    for i, (a, b) in enumerate((("FRACTURE PWR", "119"), ("RESISTANCE", "70"), ("INSTABILITY", "100"), ("OPTIMAL RATE", "100"), ("OVERCH. RATE", "100"), ("WINDOW SIZE", "83"))): T(1188, 1165 + i * 16, a, 13); T(1290, 1165 + i * 16, b, 13)
    T(1190, 1110, "HELIX I MINING LASER", 18); T(1190, 745, "RIEGER-C3 MODULE", 15, (90, 220, 230)); T(1190, 835, "FOCUS III MODULE", 15, (90, 220, 230)); T(1655, 560, "FRACTURE MODE", 17)
    T(60, 700, "[GLOBAL] somebody: selling gold cheap today", 17)
    if tag: q.rounded_rectangle((1665, 546, 1727, 563), 4, fill=(70, 105, 160)); T(1693, 547, tag, 13)
    if label: T(1640, 800, label[0], 15, (250, 235, 245)); T(1700, 820, label[1], 14, (250, 235, 245))
    return im.filter(ImageFilter.GaussianBlur(.45))
if "--words" in sys.argv:
    ocr = eyes.windows_ocr(); im = scene(True); N = {o["k"]: o["name"] for o in db["mining"]["ores"]}
    for n in range(3):
        for name, box, z in (("RIGHT", eyes.RIGHT, 3), ("TOP", (.26, .44, .5, .72), 4), ("TOP3", (.26, .44, .5, .72), 3)):
            t = time.time(); w = eyes.zone(im, ocr, box, z, n)
            print(name, z, n, f"{time.time() - t:.2f}s", [" ".join(x[0] for x in r) for r in eyes.rows(w)]); print("   ->", eyes.read_panel(w, N))
    from PIL import Image
    for n in range(3):
        w = eyes.zone(im, ocr, eyes.RIGHT, 3, n); print("share", eyes.lost_share(im, ocr, w))
    raw = []
    def spy(i): o = ocr(i); raw.append((i.size, [x[0] for x in o])); return o
    print("share again", eyes.lost_share(im, spy, w), raw)
    for f in ("piece", "aim"):
        t = time.time(); getattr(eyes, f)(im, ocr, 0); print(f, f"{time.time() - t:.2f}s")
    t = time.time(); eyes.small_print(im, ocr); print("small_print", f"{time.time() - t:.2f}s"); t = time.time(); eyes.zone(im, ocr, eyes.TAG, 4, 0); print("tag", f"{time.time() - t:.2f}s")
    sys.exit()
class Stop(BaseException): pass
def run(im, n):
    L, cargo = {"mining": True, "location": ["Nyx System"]}, []; it = iter([im] * n)
    def grab():
        try: return next(it)
        except StopIteration: raise Stop
    t = time.time()
    try: eyes.watch(L, lambda: db, grab, None, remember=lambda f: None, mined=cargo.append)
    except Stop: pass
    print(f"  {(time.time() - t) / n:.2f} s a look, eyes: {L.get('eyes')}"); return L, cargo
bad = []
def want(name, ok, got):
    print("OK  " if ok else "MISS", name, "" if ok else got)
    if not ok: bad.append(name)
L, cargo = run(scene(True), 16); r = L.get("rock") or {}
want("mass", r.get("mass") == 16782, r); want("resistance", (r.get("res"), r.get("mod")) == (41, -30), (r.get("res"), r.get("mod"))); want("instability", r.get("inst") == 219.74, r.get("inst")); want("verdict", r.get("hard") == "impossible", r.get("hard")); want("scu", r.get("scu") == 16.42, r.get("scu"))
want("composition", [(l["k"], l["pct"]) for l in r.get("lines", [])] == [("lindinium", 32.9), ("lindinium", 15.06), ("tungsten", 8.0), ("inert", 44.02)], r.get("lines"))
want("hold", (L.get("hold") or {}).get("total") == 25.54 and len(L["hold"]["lines"]) == 7, L.get("hold")); want("qualities", [l["q"] for l in L.get("hold", {}).get("lines", [])] == [302, 632, 597, 710, 504, 644, None] and [l["q"] for l in r.get("lines", [])] == [505, 505, 530, None], ([(l["k"], l["q"], l["f"]) for l in L.get("hold", {}).get("lines", [])], r.get("lines")))
want("hold adds up", bool(cargo), cargo)
want("laser and modules", (L.get("loadout") or {}).get("modules") == ["Focus III", "Rieger-C3"] and L["loadout"]["lasers"] == ["Helix I"], L.get("loadout"))
L, _ = run(scene(False, "6,800"), 9); want("signature", (L.get("signal") or {}).get("sig") == 6800 and L["signal"]["ores"][0]["k"] == "lindinium", L.get("signal")); want("no invented ores", not L.get("contacts"), L.get("contacts"))
L, _ = run(scene(False, None, ("LINDINIUM (ORE) + 1", "3.9km")), 9); want("label", (L.get("contacts") or [{}])[0].get("k") == "lindinium", L.get("contacts")); want("distance", (L.get("contacts") or [{}])[0].get("m") == 3900, L.get("contacts"))
two = scene(False, None, ("LINDINIUM (ORE) + 1", "3.9km")); dd = ImageDraw.Draw(two); dd.text((1950, 640), "TORITE (ORE)", font=font(15), fill=(250, 235, 245)); dd.text((1990, 660), "5.2km", font=font(14), fill=(250, 235, 245))
L, _ = run(two, 9); want("only the aimed rock", [c["k"] for c in L["contacts"]] == ["lindinium"], L["contacts"])
L, _ = run(scene(True, effect=False), 8); want("no laser effect", (L["rock"].get("res"), L["rock"].get("mod")) == (41, None), L["rock"])
print("missed:", bad or "nothing")
