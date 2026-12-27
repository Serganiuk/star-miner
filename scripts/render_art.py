#!/usr/bin/env python3
"""Developer tool: draws the small pictures of ores and places once and saves them in site/img.
New ores and places that have no saved picture are drawn in the browser, so running this is optional.
Needs: playwright with Chrome."""
import base64, json, os, subprocess, sys, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SITE = os.path.join(ROOT, "site")
db = json.load(open(os.path.join(SITE, "data", "db.json"), encoding="utf-8"))
ores = [[o["k"], not any("ship" in m.lower() for m in o["methods"]) and o["k"] != "ice"] for o in db["mining"]["ores"]]
places = [[l["n"], l["t"]] for l in db["mining"]["locations"]]
srv = subprocess.Popen([sys.executable, "-m", "http.server", "8098", "-d", SITE], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome"), args=["--no-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        g = b.new_page(); g.goto("http://localhost:8098/icon.svg"); g.goto("http://localhost:8098/manifest.webmanifest"); g.set_content("<body></body>"); g.add_script_tag(path=os.path.join(SITE, "art.js"))
        out = g.evaluate("""([ores, places]) => { const o = {}; if (!Art.start()) throw 'no WebGL'; const save = (id, f) => { if (!o[id]) o[id] = f().toDataURL('image/webp', .88).split(',')[1]; };
            for (const [k, gem] of ores) save('r-' + Art.slug(k), () => Art.drawOre(k, gem)); for (const [n, t] of places) save(Art.placeId(n, t), () => Art.drawPlace(n, t)); return o; }""", [ores, places])
        b.close()
finally:
    srv.kill()
os.makedirs(os.path.join(SITE, "img"), exist_ok=True)
for k, v in out.items():
    open(os.path.join(SITE, "img", k + ".webp"), "wb").write(base64.b64decode(v))
open(os.path.join(SITE, "art-ready.js"), "w").write("var ART_READY = " + json.dumps(" ".join(sorted(out))) + ";\n")
print(len(out), "pictures", sum(len(v) * 3 // 4 for v in out.values()) // 1024, "KB")
