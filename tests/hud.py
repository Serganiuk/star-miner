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
FIRST = dict(name="LINDINIUM (ORE)", mass="16782", res="41%", mod="-30%", inst="219.74", hard="IMPOSSIBLE", bar=(150, 60, 75), scu="16.42", lines=(("15.06%", "LINDINIUM (ORE)", "505"), ("32.90%", "LINDINIUM (ORE)", "505"), ("8.00%", "TUNGSTEN (ORE)", "530"), ("44.02%", "INERT MATERIALS", "0")))
TWO = dict(name="TORITE (ORE)", mass="14170", res="16%", mod="-30%", inst="461.26", hard="MEDIUM", bar=(40, 110, 30), scu="45.06", lines=(("14.65%", "TORITE (ORE)", "520"), ("52.07%", "TORITE (ORE)", "262"), ("33.26%", "INERT MATERIALS", "0")))
THREE = dict(name="TORITE (ORE)", mass="15300", res="23%", mod=None, inst="511.45", hard="MEDIUM", bar=None, scu="47.73", lines=(("11.02%", "TORITE (ORE)", "520"), ("58.70%", "TORITE (ORE)", "262"), ("30.28%", "INERT MATERIALS", "0")))
F = {}
def scene(scanned, tag=None, label=None, effect=True, rock=FIRST, sky=(22, 58, 84), seed=5, by=(0, 0), stars=900):
    random.seed(seed); im = Image.new("RGB", (3440, 1440), sky); q = ImageDraw.Draw(im)
    for _ in range(stars):
        x, y, z = random.random() * 3440, random.random() * 1440, random.choice((1, 2, 3)); q.ellipse((x, y, x + z, y + z), fill=(225, 235, 245))
    W, Y = (238, 244, 250), (240, 215, 70)
    def T(x, y, t, s=17, c=W, right=False):
        x, y, f = x + by[0], y + by[1], F.setdefault(s, None) or F.__setitem__(s, font(s)) or F[s]
        if right: x -= q.textlength(t, font=f)
        for ch in t:  # the game's zero has a dot inside
            q.text((x, y), ch, font=f, fill=c, anchor="la"); a = q.textlength(ch, font=f)
            if ch == "0" and s < 19: q.point([(int(x + a / 2), int(y + s * .5)), (int(x + a / 2), int(y + s * .5) + 1)], fill=c)
            x += a
    X = 2174
    T(X, 700, "SCAN RESULTS", 20)
    if scanned:
        T(X, 735, rock["name"], 16, Y)
        for i, (a, b) in enumerate((("MASS:", rock["mass"]), ("RESISTANCE:", rock["res"]), ("INSTABILITY:", rock["inst"]))): T(X, 757 + i * 21, a, 16, Y); T(X + 185, 755 + i * 21, b, 16, (235, 90, 90) if i == 2 else W if i else Y, True)
        if effect and rock["mod"]: T(X + 138, 777, rock["mod"], 13, W, True)
        if rock["bar"]: q.rectangle((X + by[0], 822 + by[1], X + 178 + by[0], 836 + by[1]), fill=rock["bar"])
        T(X + 60, 820, rock["hard"], 15); T(X, 852, "COMPOSITION", 19); T(X + 180, 848, rock["scu"] + " SCU", 15, W, True)
        for i, (a, b, c) in enumerate(rock["lines"]): T(X - 2, 912 + i * 15, a, 13, Y); T(X + 55, 911 + i * 15, b, 13); T(X + 175, 910 + i * 15, c, 13, (130, 140, 150) if c in ("262", "0") else W, True)
    else: T(X, 730, "NO DATA", 12)
    T(X - 38, 1082, "CARGO  25.54 / 48.00 SCU", 19)
    for i, (a, b, c) in enumerate((("13.56", "BEXALITE (RAW)", "302"), ("6.86", "INERT MATERIALS", "0"), ("1.29", "BEXALITE (RAW)", "597"), ("1.54", "BEXALITE (RAW)", "632"), ("0.93", "IRON (ORE)", "710"), ("0.88", "BORASE (ORE)", "504"), ("0.48", "GOLD (ORE)", "644"))): T(X - 44, 1144 + i * 16, a + " SCU", 13, Y); T(X + 22, 1144 + i * 16, b, 13); T(X + 168, 1143 + i * 16, c, 13, W, True)
    for i, (a, b) in enumerate((("FRACTURE PWR", "119"), ("RESISTANCE", "70"), ("INSTABILITY", "100"), ("OPTIMAL RATE", "100"), ("OVERCH. RATE", "100"), ("WINDOW SIZE", "83"))): T(1188, 1165 + i * 16, a, 13); T(1290, 1165 + i * 16, b, 13)
    T(1190, 1110, "HELIX I MINING LASER", 18); T(1190, 745, "RIEGER-C3 MODULE", 15, (90, 220, 230)); T(1190, 835, "FOCUS III MODULE", 15, (90, 220, 230)); T(1655, 560, "FRACTURE MODE", 17)
    T(60, 700, "[GLOBAL] somebody: selling gold cheap today", 17)
    if tag: q.ellipse((1675, 548, 1683, 556), outline=W); q.rounded_rectangle((1665, 546, 1733, 563), 4, fill=(90, 130, 200)); T(1696, 547, tag, 13)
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
def run(im, n, L=None):
    L, cargo = L if L is not None else {"mining": True, "location": ["Nyx System"]}, []; it = iter(im if isinstance(im, list) else [im] * n)
    def grab():
        try: return next(it)
        except StopIteration: raise Stop
    gap, on = [0], [True]
    def tick():
        last = time.perf_counter()
        while on[0]:
            time.sleep(.01); now_ = time.perf_counter(); gap[0] = max(gap[0], now_ - last); last = now_
    import threading; threading.Thread(target=tick, daemon=True).start()
    t = time.time()
    try: eyes.watch(L, lambda: db, grab, None, remember=lambda f: None, mined=cargo.append)
    except Stop: pass
    print(f"  {(time.time() - t) / n:.2f} s a look, eyes: {L.get('eyes')} {L.get('slip', '')} longest stop {gap[0]:.2f} s"); on[0] = False; return L, cargo
if "--profile" in sys.argv:
    base = eyes.windows_ocr()
    for title, im in (("ROCK", scene(True, rock=TWO, stars=300)), ("SIG", scene(False, "6,800")), ("LABEL", scene(False, None, ("LINDINIUM (ORE) + 1", "3.9km")))):
        names = ["zone", "pills", "read_plate", "close_look", "cargo_look", "aim", "piece", "small_print", "look", "lost_share", "lone_share", "read_cells", "crop_words"]
        spent, old = {}, {n: getattr(eyes, n) for n in names}
        def wrap(n, f):
            def g(*a, **k):
                t = time.perf_counter()
                try: return f(*a, **k)
                finally: c = spent.setdefault(n, [0, 0]); c[0] += 1; c[1] += time.perf_counter() - t
            return g
        for n in names: setattr(eyes, n, wrap(n, old[n]))
        eyes.windows_ocr = lambda: wrap("ocr", base)
        run(im, 10)
        print("PROFILE", title, {k: (v[0], round(v[1] / 10, 3)) for k, v in sorted(spent.items(), key=lambda x: -x[1][1])})
        for n in names: setattr(eyes, n, old[n])
    from PIL import Image
    for size in ((400, 200), (800, 400), (1600, 800), (2500, 1200)):
        i = im.resize(size); t = time.perf_counter(); [base(i) for _ in range(4)]; print("PROFILE ocr", size, round((time.perf_counter() - t) / 4, 3))
    import concurrent.futures as cf
    i = im.resize((1600, 800))
    with cf.ThreadPoolExecutor(3) as e: t = time.perf_counter(); list(e.map(base, [i] * 3)); print("PROFILE 3 at once", round(time.perf_counter() - t, 3), os.cpu_count())
    sys.exit()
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
im = scene(False, "6,800"); o = eyes.windows_ocr()
for n in range(4): print("RAW cargo sig", eyes.pills(im), [eyes.read_plate(im, o, b, n) for b in eyes.pills(im)])
L, _ = run(scene(False, "6,800"), 9); want("signature", (L.get("signal") or {}).get("sig") == 6800 and L["signal"]["ores"][0]["k"] == "lindinium", L.get("signal")); want("no invented ores", not L.get("contacts"), L.get("contacts"))
L, _ = run(scene(False, None, ("LINDINIUM (ORE) + 1", "3.9km")), 9); want("label", (L.get("contacts") or [{}])[0].get("k") == "lindinium", L.get("contacts")); want("distance", (L.get("contacts") or [{}])[0].get("m") == 3900, L.get("contacts"))
two = scene(False, None, ("LINDINIUM (ORE) + 1", "3.9km")); dd = ImageDraw.Draw(two); dd.text((1950, 640), "TORITE (ORE)", font=font(15), fill=(250, 235, 245)); dd.text((1990, 660), "5.2km", font=font(14), fill=(250, 235, 245))
L, _ = run(two, 9); want("only the aimed rock", [c["k"] for c in L["contacts"]] == ["lindinium"], L["contacts"])
im = scene(True, rock=THREE); o = eyes.windows_ocr()
for n in range(4):
    raw = []
    def spy(i): x = o(i); raw.append([z[0] for z in x]); return x
    eyes.close_look(im, spy, eyes.zone(im, o, eyes.RIGHT, 3, n % 3), n); print("RAW", n, raw)
im = scene(True, rock=TWO); N = {k["k"]: k["name"] for k in db["mining"]["ores"]}
for n in range(4): c = eyes.cargo_look(im, o, eyes.zone(im, o, eyes.RIGHT, 3, n % 3), N, n); print("RAW cargo", n, c and (c["total"], c["cap"], [(l["k"], l["scu"], l["q"]) for l in c["lines"]]))
for n in range(4):
    raw = []
    def spy(i):
        if n == 0 and not raw:
            import base64, io; b = io.BytesIO(); i.convert("L").save(b, "PNG", optimize=True); t = base64.b64encode(b.getvalue()).decode()
            for q_ in range(0, len(t), 4000): print("SHEET", t[q_:q_ + 4000])
        x = o(i); raw.append([z[0] for z in x]); return x
    w = eyes.close_look(im, spy, eyes.zone(im, o, eyes.RIGHT, 3, n % 3), n); print("RAW cargo pair", n, w and w[1], raw[0], eyes.lost_share(im, o, w[0]) if w else None)
L, _ = run(scene(True, effect=False), 8); want("no laser effect", (L["rock"].get("res"), L["rock"].get("mod")) == (41, None), L["rock"])
FOUR = dict(name="TORITE (ORE)", mass="3710", res="14%", mod="-30%", inst="110.14", hard="EASY", bar=(30, 120, 30), scu="13.04", lines=(("11.44%", "TORITE (ORE)", "661"), ("43.59%", "TORITE (ORE)", "262"), ("44.95%", "INERT MATERIALS", "0")))
ICE = dict(name="RAW ICE", mass="6044", res="0%", mod=None, inst="0.00", hard="EASY", bar=(20, 110, 30), scu="42.31", lines=(("9.83%", "RAW ICE", "561"), ("68.25%", "RAW ICE", "322"), ("21.90%", "INERT MATERIALS", "0")))
def whole(L, k, what):
    r = L.get("rock") or {}
    want(what, (r.get("mass"), f"{r.get('res'):g}%" if r.get("res") is not None else None, r.get("inst"), r.get("hard"), r.get("scu")) == (float(k["mass"]), k["res"], float(k["inst"]), k["hard"].lower(), float(k["scu"])) and (r.get("mod") or None) == (int(k["mod"][:-1]) if k["mod"] else None), {x: r.get(x) for x in ("mass", "res", "mod", "inst", "hard", "scu")})
    want(what + ", inside", sorted((l["pct"], l["q"]) for l in r.get("lines", [])) == sorted((float(a[:-1]), int(c) or None) for a, b, c in k["lines"]), [(l["k"], l["pct"], l["q"]) for l in r.get("lines", [])])
for no, (sky, by, stars) in enumerate((((24, 34, 62), (0, 0), 60), ((40, 70, 95), (37, -21), 2600), ((70, 150, 195), (-45, 18), 300))):
    path = [scene(True, rock=TWO, sky=sky, seed=no * 40 + s, by=(by[0] + s % 3, by[1] - s % 2), stars=stars) for s in range(7)] + [scene(False, "11,700", sky=sky, seed=no, stars=stars)] * 2 + [scene(True, rock=THREE, sky=sky, seed=no * 40 + 20 + s, by=(by[0] - s % 3, by[1] + s % 2), stars=stars) for s in range(7)]
    L = {"mining": True, "location": ["Nyx System"]}; L, _ = run(path[:7], 7, L); whole(L, TWO, f"sky {no} rock 1")
    L, _ = run(path, 16, {"mining": True, "location": ["Nyx System"]}); whole(L, THREE, f"sky {no} switched to rock 2")
L, _ = run(scene(True, rock=FOUR, sky=(20, 60, 90), stars=300), 7); whole(L, FOUR, "third rock"); want("cargo at once", len((L.get("hold") or {}).get("lines", [])) == 7, L.get("hold"))
L, _ = run(scene(True, rock=ICE, sky=(20, 60, 90), stars=1500, seed=8), 7); whole(L, ICE, "ice")
print("zeros", eyes.ZEROS[-60:])
print("missed:", bad or "nothing")
