"""Reads the scanner off the screen: signature first, then the SCAN RESULTS panel.
Looks only at the Star Citizen window while it is in front. Pictures stay in memory and are never saved or sent."""
import difflib, re, sys, time, functools

FIX = str.maketrans("OoQDSsBIl|iZz", "0000558111122")
LEVELS = ("easy", "medium", "hard", "challenging", "extreme", "impossible")  # the game's own verdict
LABELS = {"mass": "mass", "res": "resistance", "inst": "instability"}


def number(tok):
    """'9,000' -> 9000, '44O.65' -> 440.65, 'S,120kg' -> 5120; None when it is not a number."""
    tok = tok.strip().strip(":;()[]<>")
    if re.fullmatch(r"[OoQD0]{1,2}%|[OoQD08][.,][OoQD0]{2}", tok) and not tok.startswith("8"):
        return 0.0  # the game's zero has a dot inside
    t = re.sub(r"(?i)(kg|scu|%)$", "", tok)
    if not t or sum(c.isdigit() for c in t) * 2 < len(re.sub(r"[.,]", "", t)):
        return None
    t = t.translate(FIX)
    if re.fullmatch(r"\d{1,3}(,\d{3})+(\.\d+)?", t):
        t = t.replace(",", "")
    t = t.replace(",", ".")
    return float(t) if re.fullmatch(r"\d+(\.\d+)?", t) else None


def rows(words):
    """words: (text, x, y, w, h) -> lines from top to bottom, words from left to right"""
    out = []
    for w in sorted(words, key=lambda w: w[2] + w[4] / 2):
        mid = w[2] + w[4] / 2
        if out and abs(out[-1]["mid"] - mid) < 0.6 * max(out[-1]["h"], w[4]):
            r = out[-1]; r["w"].append(w); r["mid"] = (r["mid"] * (len(r["w"]) - 1) + mid) / len(r["w"])
        else:
            out.append({"mid": mid, "h": w[4], "w": [w]})
    return [sorted(r["w"], key=lambda w: w[1]) for r in out]


def like(a, b, cut=0.78):
    a, b = re.sub(r"[^a-z]", "", a.lower()), re.sub(r"[^a-z]", "", b.lower())
    return bool(a) and difflib.SequenceMatcher(None, a, b).ratio() >= cut


def own_panels(words):
    """The same words without the ship's own panels: the laser table (it also says RESISTANCE and INSTABILITY)
    and the cargo list (it is full of ore names)."""
    drop = set()
    for w in words:
        t, h = w[0], w[4]
        if like(t, "fracture", .8) or like(t, "overch", .8) or like(t, "shatter", .8):
            # the label column of the laser table: everything left-aligned with it, and the numbers beside it
            if any(like(o[0], "mode") and abs(o[2] - w[2]) < h and 0 < o[1] - w[1] < 14 * h for o in words):
                continue  # FRACTURE MODE in the middle of the view
            drop |= {i for i, o in enumerate(words) if -4 * h < o[1] - w[1] < 17 * h and abs(o[2] - w[2]) < 14 * h}
        elif like(t, "cargo", .8):
            drop |= {i for i, o in enumerate(words) if -5 * h < o[1] - w[1] < 26 * h and -h < o[2] - w[2] < 30 * h}
        elif re.search(r"(?i)scu$", t):  # '13.58 SCU  BEXALITE (RAW)  382' also when the heading was not read
            drop |= {i for i, o in enumerate(words) if abs(o[2] + o[4] / 2 - w[2] - h / 2) < .7 * max(h, o[4]) and 0 < o[1] - w[1] < 26 * h and not re.search(r"%$", o[0])
                     and not any(re.search(r"%$", p[0]) and abs(p[2] - w[2]) < h and abs(p[1] - w[1]) < 30 * h for p in words)}
    return [w for i, w in enumerate(words) if i not in drop]


def cargo_lines(words, ores):
    """The CARGO list as written: {'total', 'cap', 'lines': [{'k', 'scu', 'q'}]} or None."""
    head = next((w for w in words if like(w[0], "cargo", .72)), None)
    if not head:
        return None
    x, y, h = head[1], head[2], head[4]
    near = [w for w in words if -5 * h < w[1] - x < 26 * h and -.8 * h < w[2] - y < 30 * h]
    total, cap, lines = None, None, []
    names = {k: re.sub(r"[^a-z]", "", v.lower()) for k, v in ores.items()}
    clean = bare
    for row in rows(near):
        toks = [(w, p) for w in row for p in re.split(r"/", w[0]) if p]
        nums = [n for n in (number(re.sub(r"(?i)scu.*$", "", p)) for _, p in toks) if n is not None]
        if any(w is head for w in row):
            total, cap = (nums[0], nums[1]) if len(nums) > 1 else (None, None)  # one number alone may be the size of the hold
            continue
        if not nums or not any(re.search(r"(?i)[s5$][c(¢][u0]", w[0]) for w in row):
            continue
        r, k = max(((difflib.SequenceMatcher(None, c, n).ratio(), k) for w in row for c in {clean(w[0]), clean(re.sub(r"(?i)^.*?scu", "", w[0]))} if len(c) >= 3 and c != "scu" for k, n in names.items()), default=(0, None))
        if any(like(w[0], "inert", .72) or like(w[0], "materials", .72) for w in row):
            k, r = "inert", 1
        q = [int(w[0]) for w in row if re.fullmatch(r"\d{2,3}", w[0]) and w[1] - x > 8 * h]
        lines.append({"k": k if r >= .66 else None, "scu": nums[0], "q": q[-1] if q and k != "inert" else None, "f": form_of(row)})
    return {"total": total, "cap": cap, "lines": lines} if total is not None and 0 <= total < 5000 else None


def add_up(c):
    """{'total', 'ores'} when the lines agree with the total in the heading, otherwise None."""
    if not c or any(l["k"] is None for l in c["lines"]) or abs(sum(l["scu"] for l in c["lines"]) - c["total"]) > max(.1, c["total"] * .02):
        return None
    ore = {}
    for l in c["lines"]:
        if l["k"] != "inert":
            ore[l["k"]] = round(ore.get(l["k"], 0) + l["scu"], 2)
    return {"total": c["total"], "ores": ore}


def read_cargo(words, ores):
    return add_up(cargo_lines(words, ores))


class Hold:
    """The cargo list, collected over many looks. What was read stays until the total in the heading changes."""
    def __init__(self, kept=None):
        self.lists = []
        self.kept = kept  # the list of the last session: shown at once when the total is the same
        self.totals, self.total, self.cap, self.book, self.since, self.old = [], None, None, {}, 0, None

    def put(self, c, now):
        if not c:
            return None
        self.totals = [x for x in self.totals if now - x[0] < 30][-12:] + [(now, c["total"], c["cap"])]
        seen = [x[1] for x in self.totals]
        best = max(seen, key=lambda t: (seen.count(t), t == self.total))
        if seen.count(best) < 2:
            return None
        if best != self.total and (self.total is None or seen[-1] == best and seen.count(best) >= 2 and seen[-2:].count(best) == 2):
            self.old = self.view(now) if self.total is not None else self.kept if (self.kept or {}).get("total") == best else None
            self.total, self.cap, self.book, self.since = best, c["cap"] or self.cap, {}, now
        if c["total"] == self.total:
            if c.get("rows"):
                self.lists = [x for x in self.lists if x[0] == self.total][-11:] + [(self.total, c["rows"])]
            count = {}
            for l in c["lines"]:
                if l["scu"] <= self.total + .02:
                    count[l["scu"]] = count.get(l["scu"], 0) + 1
                    self.book.setdefault((l["scu"], count[l["scu"]]), []).append(l)
                    del self.book[(l["scu"], count[l["scu"]])][:-40]
        out = self.view(now)
        if self.old and now - self.since < 90 and sum(l["scu"] for l in out["lines"]) < .7 * self.total:
            return {**self.old, "total": self.total}  # the new list is still being read
        return out

    def done(self):
        """Everything read: the lines add up to the total."""
        v = self.view(0) if self.total is not None else None
        return bool(v) and add_up(v) is not None and all(l["q"] or l["k"] == "inert" for l in v["lines"])

    def view(self, now):
        most = lambda v: max(v, key=v.count) if v else None
        lists = [x for t, x in self.lists if t == self.total]
        if lists:
            size = most([len(x) for x in lists])
            lists = [x for x in lists if len(x) == size]
            lines = [{"k": most([x[i]["k"] for x in lists]), "scu": zeroed([x[i]["scu"] for x in lists]), "q": zeroed([x[i]["q"] for x in lists]), "f": most([x[i]["f"] for x in lists if x[i]["f"]])} for i in range(size)]
            vals = add_to([l["scu"] for l in lines], self.total, 6) if all(l["scu"] for l in lines) else []
            if vals and abs(sum(vals) - self.total) <= .05:
                for l, v in zip(lines, vals):
                    l["scu"], l["q"] = v, l["q"] and int(l["q"])
                lines.sort(key=lambda l: (l["k"] == "inert", -l["scu"]))
                return {"total": self.total, "cap": self.cap, "lines": lines}
        lines, left, used = [], self.total + .3, set()
        for (scu, _), v in sorted(self.book.items(), key=lambda x: -len(x[1])):
            k, q = most([l["k"] for l in v if l["k"]]), most([l["q"] for l in v if l["q"]])
            if len(v) >= 2 and k and scu <= left and (k, q) not in used:
                left -= scu
                if q:
                    used.add((k, q))  # one line for each ore and quality
                lines.append({"k": k, "scu": scu, "q": q, "f": most([l.get("f") for l in v if l.get("f")])})
        for l, v in zip(lines, add_to([l["scu"] for l in lines], self.total, 2.2)):
            l["scu"] = v
        lines.sort(key=lambda l: (l["k"] == "inert", -l["scu"]))
        return {"total": self.total, "cap": self.cap, "lines": lines}


def label_boxes(words):
    return [w for w in words if any(like(w[0], v) for v in LABELS.values())]


def right_of(row, i):
    """numbers next to the word i, joining '12 540'"""
    out, reach = [], row[i][1] + row[i][3]
    for w in row[i + 1:]:
        if w[1] - reach > 24 * max(w[4], row[i][4]):  # a star between the label and the number is only a dot
            break
        out.append(w); reach = w[1] + w[3]
    return out


def form_of(row):
    t = " ".join(w[0] for w in row).upper()
    return "RAW" if re.search(r"\bRAW\b|[(\[]\W*[RU]AW|\(UW\)", t) else "ORE" if re.search(r"[(\[]\W*[O0Q]?RE\b|\bORE\b", t) else None


def bare(t):
    """'LINDINIUM(ORE)' -> 'lindinium', 'RAWICE' -> 'ice', '(ORE)' -> ''"""
    t = t.lower().strip()
    if re.fullmatch(r"\W*(ore|raw|one|0re)\W*", t):
        return ""
    if len(t) > 5:
        t = re.sub(r"[(\[{]?(ore|raw|one)[)\]}\W]*$", "", t)
    return re.sub(r"^raw(?=[a-z]{3})", "", re.sub(r"[^a-z]", "", t))


def add_to(vals, target, dear=None):
    """See fit_sum; the same question is asked every look, so the answers are kept."""
    return list(fit_sum(tuple(vals), target, dear))


@functools.lru_cache(maxsize=300)
def fit_sum(vals, target, dear=None):
    """The game's dotted zero looks like 8 or 6. The lines must add up to the target, so the fewest such digits
    are changed to make that true; when it cannot be done, the values stay as they were read."""
    def forms(v):
        t = f"{v:.2f}"
        out = {round(v * 100): 0}
        cost = {"80": 1, "68": 1.2, "60": 1.3, "08": 1.7, "86": 2, "06": 2.6, "90": 1.1, "96": 2.5, "98": 2.5, "69": 3, "89": 3, "09": 3}
        def put(u, k):
            if not (u[0] == "0" and u[1] != "."):
                x = round(float(u) * 100)
                out[x] = min(k, out.get(x, 99))
        spots = [i for i, c in enumerate(t) if c in "8609"]
        for i in spots:
            for c in "8609":
                if c == t[i]:
                    continue
                u, one = t[:i] + c + t[i + 1:], cost[t[i] + c]
                put(u, one)
                for k in spots:
                    if k > i:
                        for g in "8609":
                            if g != t[k]:
                                put(u[:k] + g + u[k + 1:], one + cost[t[k] + g])
        return out
    goal = round(target * 100)
    if not vals or len(vals) > 9 or abs(sum(vals) - target) <= .03:
        return vals
    best = {0: (0, ())}  # sum in hundredths -> (changes, values)
    for v in vals:
        new = {}
        for a, (c, way) in best.items():
            for x, k in forms(v).items():
                if a + x <= goal + 3 and (a + x not in new or new[a + x][0] > c + k):
                    new[a + x] = (c + k, way + (x,))
        best = dict(sorted(new.items(), key=lambda z: z[1][0])[:500])
    fit = min(((c, abs(a - goal), way) for a, (c, way) in best.items() if abs(a - goal) <= 2), default=None)
    return [x / 100 for x in fit[2]] if fit and fit[0] <= (dear or len(vals) * 1.6) else vals


def shares_of(row_words):
    """('-30%', '52%') -> (52, -30); ('50%',) -> (50, None)"""
    vals = [(number(re.sub(r"^[-+–—~•·.]+", "", w)), bool(re.match(r"^[-–—~]", w))) for w in row_words]
    vals = [v for v in vals if v[0] is not None and v[0] <= 100]
    if not vals:
        return None, None
    return vals[-1][0], (-vals[-2][0] if len(vals) > 1 and 0 < vals[-2][0] <= 80 else None)


def read_panel(words, ores):
    """ores: {key: name}. Returns the rock, or None unless mass and resistance were both read."""
    rs, got, parts, used = rows(own_panels(words)), {}, {}, set()
    for ri, row in enumerate(rs):
        for i, w in enumerate(row):
            for key, lab in LABELS.items():
                if key in got or not like(w[0], lab):
                    continue
                if key == "res":
                    got["res"], got["mod"] = shares_of([x[0] for x in right_of(row, i)])
                    if got["res"] is None:
                        del got["res"], got["mod"]
                    else:
                        used.add(ri)
                    continue
                nums = [number(x[0]) for x in right_of(row, i)]
                nums = [n for n in nums if n is not None]
                if not nums and ri + 1 < len(rs):  # value written under the label
                    nums = [n for n in (number(x[0]) for x in rs[ri + 1] if abs(x[1] - w[1]) < 6 * w[4]) if n is not None]
                if nums:
                    got[key] = nums[0]; used.add(ri)
    if "mass" not in got:
        return None
    names = {k: re.sub(r"[^a-z]", "", v.lower()) for k, v in ores.items()}
    scu, lines = None, []
    top = [(max((difflib.SequenceMatcher(None, bare(w[0]), n).ratio() for w in row if len(bare(w[0])) >= 3), default=0), k) for row in rs[:max(min(used), 1)] for k, n in names.items()]
    title = max(top, default=(0, None)); title = title[1] if title[0] >= .8 else None
    ins = next((x for r in rs for x in r if like(x[0], LABELS["inst"])), None)
    level = lambda t: max((difflib.SequenceMatcher(None, re.sub(r"[^a-z]", "", t.lower().replace("ß", "o").replace("0", "o")), w).ratio(), w) for w in LEVELS)
    under = [level(x[0]) for r in rs for x in r if ins and .7 * ins[4] < x[2] - ins[2] < 4.5 * ins[4] and x[1] >= ins[1] - ins[4] and len(x[0]) >= 4 and not like(x[0], "composition", .6)]  # the bar right under INSTABILITY
    hard = max(under, default=(0, None)); hard = hard[1] if hard[0] >= .55 else None
    for ri, row in enumerate(rs):
        text = " ".join(w[0] for w in row)
        beside = not ins or 1.5 * ins[4] < row[0][2] - ins[2] < 8.5 * ins[4]  # next to COMPOSITION: the cargo heading further down has SCU too
        if scu is None and beside and "/" not in text and re.search(r"(?i)\bscu\b", text):
            m = re.search(r"(?i)(\d[\d.,]*)\s*scu|scu\s*:?\s*(\d[\d.,]*)", text)
            scu = number(m[1] or m[2]) if m else None
        if ri in used:
            continue
        pct = next((number(w[0]) for w in row if w[0].rstrip().endswith("%") and number(w[0]) is not None), None)
        if pct is None:
            m = re.search(r"(\d+(?:[.,]\d+)?)\s+%", text)
            pct = number(m[1]) if m else None
        if pct is None or not 0 < pct <= 100:
            continue
        cand = [(difflib.SequenceMatcher(None, bare(w[0]), n).ratio(), k) for w in row if len(bare(w[0])) >= 3 for k, n in names.items()]
        r, k = max(cand, default=(0, None))
        if title and k != title and r < .85 and max((q for q, n in cand if n == title), default=0) >= .55:
            r, k = 1, title  # the heading names it, a few letters are smeared
        near = [number(w[0]) for w in row if re.fullmatch(r"\d{2,4}", w[0])]
        if r < 0.8 and title and not any(like(w[0], "inert", .7) or like(w[0], "materials", .7) for w in row) and max((difflib.SequenceMatcher(None, bare(w[0]), names[title]).ratio() for w in row if len(bare(w[0])) >= 4), default=0) >= .42 and r < .62:
            r, k = 1, title  # smeared letters, but it looks like the ore in the heading
        if r >= 0.62:
            parts[k] = round(parts.get(k, 0) + pct, 2)
            lines.append({"k": k, "pct": pct, "q": int(near[-1]) if near and near[-1] <= 1000 else None, "f": form_of(row)})
        elif any(like(w[0], "inert") or like(w[0], "materials") for w in row):
            lines.append({"k": "inert", "pct": pct, "q": None, "f": None})
    if not (1 <= got["mass"] <= 5e6 and 0 <= got.get("res", 0) <= 100) or sum(parts.values()) > 101.5:
        return None
    if not ({"res", "inst"} & set(got)) and not (lines and hard):
        return None
    if got.get("res", 0) == 0 and got.get("inst", 0) == 0 and not parts:
        return None  # the game shows zeros while the scan is still running
    return {"mass": got["mass"], "res": got.get("res"), "mod": got.get("mod"), "inst": got.get("inst"), "scu": scu, "hard": hard, "title": title, "lines": lines,
            "parts": [{"k": k, "pct": p} for k, p in sorted(parts.items(), key=lambda x: -x[1])]}


def read_signature(words, sigs):
    """sigs: [(ore key, signature of one rock, biggest group)]. Only exact multiples count."""
    best = None
    for w in words:
        t = w[0].strip()
        m = re.search(r"(?<![\d.,])(\d{1,3})[.,](\d{3})$|(?<![\d.,])(\d{4,6})$", t)  # '6,800' also with the pin of the label stuck to it
        t = (m[1] + "," + m[2] if m[1] else m[3]) if m else t
        n = number(t)
        if n is None or n != int(n) or not 1000 <= n <= 200000 or re.search(r"(?i)%|kg|scu|[.]", t):
            continue
        hits = sorted({(k, int(n // s)) for k, s, big in sigs if s and n % s == 0 and 1 <= n // s <= big}, key=lambda h: (h[1], h[0]))
        if hits and (best is None or w[4] > best[1]):
            best = ({"sig": int(n), "ores": [{"k": k, "count": c} for k, c in hits]}, w[4])
    return best[0] if best else None


def pills(img):
    """The signature stands on a small bluish plate under the compass. Finds such plates: [(x0, y0, x1, y1)]"""
    from PIL import ImageChops, ImageFilter
    W, H = img.size
    k = H / 1440
    x0, y0, x1, y1 = (int(v) for v in (W / 2 - .13 * H, .31 * H, W / 2 + .13 * H, .47 * H))
    blue = img.crop((x0, y0, x1, y1)).convert("RGB").split()[2]
    if k > 1.2 or k < .9:
        blue = blue.resize((int(blue.width / k), int(blue.height / k)))
    calm = blue.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MinFilter(3))  # stars go, the plate stays
    lift = ImageChops.subtract(calm, blue.resize((blue.width // 8, blue.height // 8)).filter(ImageFilter.MedianFilter(9)).resize(blue.size))
    w, h = lift.size
    out = []
    for cut in (14, 28, 45):
        data = lift.point(lambda v: 1 if v > cut else 0).tobytes()
        done = bytearray(w * h)
        for i in range(w * h):
            if not data[i] or done[i]:
                continue
            todo, xs, ys, n, per = [i], [i % w] * 2, [i // w] * 2, 0, {}
            done[i] = 1
            while todo:
                j = todo.pop(); n += 1
                x, y = j % w, j // w
                per.setdefault(y, []).append(x)
                xs = [min(xs[0], x), max(xs[1], x)]; ys = [min(ys[0], y), max(ys[1], y)]
                for m in ((j - 1) if x else j, (j + 1) if x < w - 1 else j, j - w, j + w):
                    if 0 <= m < w * h and data[m] and not done[m]:
                        done[m] = 1; todo.append(m)
            size = max(map(len, per.values()))
            solid = [y for y, v in per.items() if len(v) > .6 * size]  # a star that touches the plate does not belong to it
            ys = [min(solid), max(solid)]
            xs = [min(min(per[y]) for y in solid), max(max(per[y]) for y in solid)]
            n = sum(len(per[y]) for y in solid)
            a, b = xs[1] - xs[0] + 5, ys[1] - ys[0] + 5
            if 10 <= b <= 34 and 2.2 <= a / b <= 7 and n > .6 * (a - 4) * (b - 4):
                box = tuple(int(v * (k if k > 1.2 or k < .9 else 1)) for v in (xs[0] - 2, ys[0] - 2, xs[1] + 3, ys[1] + 3))
                box = (box[0] + x0, box[1] + y0, box[2] + x0, box[3] + y0)
                if all(abs(box[0] - o[0]) + abs(box[2] - o[2]) + abs(box[1] - o[1]) > 12 for o in out):
                    out.append(box)
    return out[:4]


def read_plate(img, ocr, box, n):
    """The number of one plate as Windows reads it, several times over: [text]"""
    from PIL import Image, ImageOps
    x0, y0, x1, y1 = box
    h = y1 - y0
    part = img.crop((int(x0 + 1.5 * h), y0 + 1, x1 - 1, y1 - 1)).convert("L")
    z = (7, 8, 6, 10)[n % 4]
    part = part.resize((part.width * z, part.height * z), Image.LANCZOS)
    part = ImageOps.invert(ImageOps.autocontrast(part, cutoff=((20, 1), (45, 1), (30, 4), (20, 1))[n % 4]))
    gap = part.height
    sheet = Image.new("L", (part.width * 3 + gap * 4, part.height * 3), 255)
    for i in range(3):
        sheet.paste(part, (gap + i * (part.width + gap), part.height))
    return [w[0] for w in ocr(sheet.convert("RGB"))]


# how the reader sees the game's digits: the zero has a dot inside and comes out as 9, 8 or 6
SEEN = {"0": {"9": .5, "8": .2, "6": .12, "0": .3, "g": .4, "o": .3, "q": .2, "e": .2, "a": .1, "d": .2, "3": .05, "5": .04}, "1": {"1": .9, "i": .5, "l": .5, "j": .3, "t": .1, "7": .05},
        "2": {"2": .95, "z": .3}, "3": {"3": .9, "8": .04, "5": .04}, "4": {"4": .95, "a": .1}, "5": {"5": .9, "s": .4, "6": .05, "3": .03}, "6": {"6": .9, "8": .05, "5": .04, "g": .05, "0": .03, "b": .2},
        "7": {"7": .95, "1": .04, "z": .1, "t": .1}, "8": {"8": .85, "6": .06, "0": .04, "3": .05, "g": .1, "9": .05, "b": .2}, "9": {"9": .9, "g": .4, "0": .04, "8": .05, "q": .2}}


def number_like(texts):
    """Pieces that look like a signature, digits only, letters kept where the reader took a digit for one"""
    out = []
    for t in " ".join(texts).lower().replace("ß", "8").split():
        t = re.sub(r"[^0-9a-z,.]", "", t).strip(",.")
        m = re.fullmatch(r"([0-9a-z]{1,3})[,.]([0-9a-z]{3})|([0-9a-z]{4,5})", t)
        core = (m[1] + m[2]) if m and m[1] else m[3] if m else ""
        if core and sum(c.isdigit() or c in "gq" for c in core) * 2 >= len(core) and any(c.isdigit() for c in core):
            out.append(core)
    return out


def groups(db, place):
    """{signature: how likely (log)} for every ore and size of group; ores of this star system first"""
    rocks, here, out = (db.get("mining") or {}).get("rocks") or [], here_ores(db, place), {}
    for r in rocks:
        lo, hi = r.get("cl") or [1, 3]
        for c in range(1, 26 if hi > 8 else 9):
            if r.get("sig"):
                far = 0 if lo <= c <= hi else 1 if c <= hi + 1 else 3
                v = r["sig"] * c
                out[v] = max(out.get(v, -99), -far - (4 if here and r["k"] not in here else 0) - (1 if hi > 8 else 0))
    return out


def weigh(reads, chances):
    """Every possible signature with the likelihood of the given readings: [(log, value)] best first"""
    import math
    got = []
    for value, start in chances.items():
        t, total = str(value), start
        for r in reads:
            total += max(sum(math.log(SEEN[a].get(b, .004)) for a, b in zip(t, r)) if len(r) == len(t) else -14, -14)
        got.append((total, value))
    return sorted(got, reverse=True)


class Plate:
    """Readings of the last seconds together decide which signature it is."""
    def __init__(self, span=6):
        self.span, self.looks = span, []

    def put(self, reads, db, place, now):
        self.looks = [x for x in self.looks if now - x[0] < self.span]
        if self.looks and reads and max(map(len, reads)) != max(map(len, self.looks[-1][1])):
            self.looks = []  # another rock
        if reads:
            self.looks.append((now, reads))
        every = [r for _, rs in self.looks for r in rs]
        if not reads or len(every) < 2:
            return None
        chances = groups(db, place)
        best = weigh(every, chances)[:2]
        if not best or best[0][0] - chances[best[0][1]] < -3.6 * len(every) or (len(best) > 1 and best[0][0] - best[1][0] < 1.2):
            most = max(every, key=every.count)  # clearly a number, but no rock has it: say so
            if every.count(most) >= 3 and most.isdigit() and int(most) >= 1000 and (not best or best[0][0] - chances[best[0][1]] < -3.6 * len(every)):
                return {"sig": int(re.sub(r"([689])\1$", "00", most)), "ores": []}
            return None
        v = best[0][1]
        here = here_ores(db, place)
        hits = {}
        for r in (db.get("mining") or {}).get("rocks") or []:
            if r.get("sig") and v % r["sig"] == 0:
                c, (lo, hi) = v // r["sig"], r.get("cl") or [1, 3]
                far = (4 if here and r["k"] not in here else 0) + (0 if lo <= c <= hi else 1 if c <= hi + 1 else 3 if c <= max(hi, 8) else 99)
                if far < 50:
                    hits[r["k"]] = min(hits.get(r["k"], (99, c)), (far, c))
        near = min(x[0] for x in hits.values())
        return {"sig": v, "ores": [{"k": k, "count": c} for k, (far, c) in sorted(hits.items(), key=lambda x: (x[1], x[0])) if far <= near + 1][:4]}


def read_loadout(words, gear):
    """Laser and module names written on the mining screen. gear: {'lasers': [...], 'modules': [...]}"""
    # I, l, 1 and | look the same in the game's lettering, so they count as one letter
    norm = lambda s: re.sub(r"[^a-z0-9 ]", " ", re.sub(r"[l1|]", "i", s.lower())).split()
    toks = [norm(" ".join(w[0] for w in row)) for row in rows(words)]
    names = sorted(((k, n, norm(n)) for k in ("lasers", "modules") for n in gear.get(k) or []), key=lambda x: -len("".join(x[2])))
    out = {"lasers": [], "modules": []}
    if any("moduie" in row for row in toks):  # the game writes RIEGER-C3 MODULE, HELIX I MINING LASER: other lines are noise
        toks = [row for row in toks if {"moduie", "iaser", "mining"} & set(row)]
    for row in toks:
        i = 0
        while i < len(row):
            best = (0, 0, None)  # closest spelling wins, so 'Helix I' is never taken for 'Helix II'
            for k, n, t in names:
                full = "".join(t)
                if len(row) < i + len(t) or len(full) < 3:
                    continue
                r = difflib.SequenceMatcher(None, "".join(row[i:i + len(t)]), full).ratio()
                if r >= (0.9 if len(full) > 5 else 1) and (r, len(full)) > best[:2]:
                    best = (r, len(full), (k, n, len(t)))
            hit = best[2]
            if hit:
                out[hit[0]].append(hit[1]); i += hit[2]
            else:
                i += 1
    out["modules"] = sorted(out["modules"][:3]); out["lasers"] = sorted(set(out["lasers"]))
    return out if out["modules"] or out["lasers"] else None


def distances(words):
    """'15.2 km', '15.2km', '800m' -> (metres, x, y, h)"""
    out = []
    for row in rows(words):
        for i, w in enumerate(row):
            t = w[0].lower().replace("krn", "km").replace("krm", "km").strip("()[]<>:;|")
            unit = row[i + 1][0].lower().replace("krn", "km").strip("()[]<>:;|.") if i + 1 < len(row) else ""
            m = re.fullmatch(r"([\dolis.,]+)(km|m)", t)
            n, u = (number(m[1]), m[2]) if m else (number(t), unit if unit in ("km", "m") else None)
            if n is not None and u:
                out.append((n * (1000 if u == "km" else 1), w[1], w[2] + w[4] / 2, w[4]))
    return out


def read_names(words, ores, spots=None):
    """Ore names written in the view next to a distance: [(key, metres or None)]. Nearest first."""
    words = own_panels(words)
    near, out = distances(words), {}
    same = lambda s: re.sub(r"[^a-z]", "", re.sub(r"[l1|]", "i", s.lower()))
    names = {k: same(v) for k, v in ores.items()}
    for row in rows(words):
        for w in row:
            tag = re.search(r"(?i)[\W_]*[(\[{]?(ore|raw|0re)[)\]}\W]*$", w[0]) if len(w[0]) > 5 else None  # 'LINDINIUM(ORE)' in one piece
            t = same(w[0][:tag.start()] if tag else w[0])
            if len(t) < 3:
                continue
            r, k = max(((difflib.SequenceMatcher(None, t, n).ratio(), k) for k, n in names.items()), default=(0, None))
            if r < (0.86 if len(names.get(k, "")) >= 6 else 1):
                continue
            h, x, y = w[4], w[1] + w[3] / 2, w[2] + w[4] / 2
            ds = sorted((abs(d[2] - y) * 2 + abs(d[1] - x), d[0]) for d in near if abs(d[2] - y) < 4 * h and abs(d[1] - x) < 12 * h)
            if any(o[0].rstrip().endswith("%") and 0 < w[1] - o[1] < 20 * h for o in row):
                continue  # a line of the scan panel
            by = [o for o in row if o is not w and w[1] - o[1] - o[3] < 4 * h and o[1] - w[1] - w[3] < 4 * h]
            tag = tag or any(re.fullmatch(r"(?i)\W*(ore|raw|0re)\W*", o[0]) for o in by)
            if not ds and not tag and (len(t) < 6 or len(by) > 1):
                continue  # a short word, or one inside a sentence such as the chat
            m = ds[0][1] if ds else None
            if k not in out or (m is not None and (out[k] is None or m < out[k])):
                out[k] = m
                if spots is not None:
                    spots[k] = (x, y)
    return sorted(out.items(), key=lambda x: (x[1] is None, x[1] or 0))


class Tally:
    """Things seen at least twice within some seconds; forgets what is no longer on the screen."""
    def __init__(self, need=2, span=15):
        self.need, self.span, self.hits, self.info = need, span, {}, {}

    def add(self, key, info, now):
        self.hits.setdefault(key, []).append(now); self.info[key] = info

    def now(self, now):
        self.hits = {k: [t for t in v if now - t < self.span] for k, v in self.hits.items()}
        self.hits = {k: v for k, v in self.hits.items() if v}
        return [(k, self.info[k], v[-1]) for k, v in self.hits.items() if len(v) >= self.need]


class Steady:
    """Lets a value through only after it was read the same way twice."""
    def __init__(self):
        self.last = self.shown = None

    def put(self, v):
        same, self.last = v is not None and v == self.last, v
        if same and v != self.shown:
            self.shown = v
            return v
        return None


def known(db, place):
    """Signatures for this place when it is known, otherwise all of them."""
    m = db.get("mining") or {}
    rocks, ores = m.get("rocks") or [], m.get("ores") or []
    names = {o["k"]: o["name"] for o in ores}
    norm = lambda s: re.sub(r"[^a-z0-9]", "", (s or "").lower())
    here = {norm(p) for p in place}
    places = m.get("locations") or []
    idx = {r[0] for l in places if norm(l["n"]) in here for g in l["g"] for r in g["r"]}
    if not idx:  # the exact place is not known: only what occurs in this star system
        here = {re.sub(r"system$", "", h) for h in here}
        idx = {r[0] for l in places if norm(l["s"]) in here for g in l["g"] for r in g["r"]}
    pick = [rocks[i] for i in idx] if idx else rocks
    sigs = {(r["k"], r["sig"], max((r.get("cl") or [1, 1])[1] or 1, 8)) for r in pick if r.get("sig")}
    if not idx:
        sigs |= {(o["k"], o["sig"], 8) for o in ores if o.get("sig") and o["k"] not in {r["k"] for r in rocks}}
    return names, sorted(sigs)


def here_ores(db, place):
    """Every ore that can be inside a rock of this place, or of this star system; empty when unknown."""
    m = db.get("mining") or {}
    norm = lambda s: re.sub(r"system$", "", re.sub(r"[^a-z0-9]", "", (s or "").lower()))
    here = {norm(p) for p in place}
    rocks = m.get("rocks") or []
    idx = {r[0] for l in m.get("locations") or [] if norm(l["n"]) in here or norm(l["s"]) in here for g in l["g"] for r in g["r"]}
    return {rocks[i]["k"] for i in idx}


def crop_words(ocr, img, box, scale):
    part = img.crop(box)
    scale = min(scale, 2560 / max(part.size))
    part = part.resize((max(1, int(part.width * scale)), max(1, int(part.height * scale))))
    return [(t, x / scale + box[0], y / scale + box[1], w / scale, h / scale) for t, x, y, w, h in ocr(part)]


def plain(img, cut=(35, 1)):
    from PIL import ImageChops, ImageOps
    r, g, b = img.convert("RGB").split()
    return ImageOps.invert(ImageOps.autocontrast(ImageChops.lighter(ImageChops.lighter(r, g), b), cutoff=cut))


def pink(img):
    """Ore labels are pink letters over a bright rock: keep what is redder than green, as dark on white."""
    from PIL import ImageChops, ImageOps
    r, g, b = img.convert("RGB").split()
    return ImageOps.invert(ImageOps.autocontrast(ImageChops.subtract(ImageChops.darker(r, b), g), cutoff=(60, .5)))


def aim(img, ocr, n):
    """The middle of the view, strongly enlarged: the name on the rock in front of the ship. Three ways in turn."""
    W, H = img.size
    way = (lambda i: i, pink, plain)[n % 3]
    half = min(W * .2, H * .36)
    x0, y0, x1, y1 = (int(v) for v in (W / 2 - half, H * .3, W / 2 + half, H * .82))
    part = way(img.crop((x0, y0, x1, y1)))
    return [(t, x + x0, y + y0, w, h) for t, x, y, w, h in crop_words(ocr, part, (0, 0, *part.size), 3)]


def zone(img, ocr, box, scale, n):
    """A part of the mining screen, measured from the middle in screen heights, so wide monitors work the same."""
    W, H = img.size
    part = img.crop(tuple(int(v) for v in (max(0, W / 2 + box[0] * H), box[1] * H, min(W, W / 2 + box[2] * H), box[3] * H)))
    x0, y0 = max(0, int(W / 2 + box[0] * H)), int(box[1] * H)
    if n % 3:
        part = plain(part, (35, 1) if n % 3 == 1 else (60, .5))
    return [(t, x + x0, y + y0, w, h) for t, x, y, w, h in crop_words(ocr, part, (0, 0, *part.size), scale)]


def lost_share(img, ocr, words):
    """Windows skips a short lonely '50%'. The spot right of RESISTANCE is cut out and shown to it several times in a row."""
    from PIL import Image
    lab = next((w for w in words if like(w[0], LABELS["res"])), None)
    end = next((w for r_ in rows(words) for w in r_ if lab and number(w[0]) is not None and 0 < abs(w[2] - lab[2]) < 3 * lab[4] and w[1] > lab[1] + lab[3]), None)
    if not lab or not end:
        return None
    h, left, right = lab[4], lab[1] + lab[3], end[1] + end[3]
    cut = max(left + .5 * h, right - 3.6 * h)  # the value stands at the right edge, the laser's effect left of it

    def spot(x0, x1):
        if x1 - x0 < 1.5 * h:
            return None
        raw, got = img.convert("RGB").crop(tuple(int(v) for v in (x0, lab[2] - .8 * h, x1, lab[2] + 1.7 * h))), []
        for k, way in ((6, None), (6, plain), (8, None), (5, plain), (7, plain)):
            part = way(raw) if way else raw
            part = part.resize((int(part.width * k), int(part.height * k)), Image.LANCZOS)
            strip = Image.new("RGB", (part.width * 3 + 20, part.height + 20), part.getpixel((1, 1)))
            for n in range(3):
                strip.paste(part, (10 + n * part.width, 10))
            for w in ocr(strip):
                if w[0].rstrip().endswith("%"):
                    v = number(re.sub(r"^[^\dOoQD]+", "", w[0]))
                    if v is not None and v <= 100:
                        got.append(v)
            if got and max(map(got.count, got)) >= 2:
                break
        return max(got, key=got.count) if got else None
    value = spot(cut, right + .5 * h)
    if value is None:
        return None
    effect = spot(max(left + .5 * h, right - 9.5 * h), cut)
    return value, -effect if effect and effect <= 80 else None


RIGHT = (.22, .38, .6, .92)  # SCAN RESULTS, COMPOSITION and CARGO
LEFT = (-.52, .4, -.16, .95)  # modules and laser
LOW = (.2, .72, .56, .92)     # CARGO alone, enlarged more
TAG = (-.2, .3, .2, .5)       # the signature under the compass


def read_cells(img, ocr, cells, p, h, n):
    """cells: [(name, x0, x1, middle, half height in lines)]. Every small value enlarged, three times in a row, on one sheet."""
    from PIL import Image, ImageChops, ImageFilter, ImageOps
    zoom = (44, 54, 38, 48)[n % 4] / max(h, 6)
    W, H = img.size
    ready, wide = [], 0
    for name, x0, x1, y, r_ in cells:
        box = tuple(int(v) for v in (max(0, x0), max(0, y - r_ * p), min(W, x1), min(H, y + r_ * p)))
        if box[2] - box[0] < 6 or box[3] - box[1] < 6:
            continue
        cut = img.crop(box).convert("RGB")
        cr, cg, cb = cut.split()
        one = cr if n % 2 else ImageChops.lighter(cr, cg)  # yellow, white, green and red letters are all light here, the blue sky is not
        lo, hi = one.filter(ImageFilter.BoxBlur(1)).getextrema()
        if hi - lo < 28:
            continue  # nothing is written here
        one = ImageOps.invert(ImageOps.autocontrast(one, cutoff=((30, 1), (45, 2), (20, 1), (55, 1))[n % 4])).resize((max(1, int(cut.width * zoom)), max(1, int(cut.height * zoom))), Image.LANCZOS)
        ready.append((name, one, box)); wide = max(wide, (one.width + 30) * (1 if name[0] in "nh" else 3) + 60)
    out, half = {}, -(-len(ready) // 2)
    for part in (ready[:half], ready[half:]):
        if not part:
            continue
        sheet = Image.new("RGB", (int(wide), sum(o.height + 26 for _, o, _ in part) + 26), (255, 255, 255))
        y, bands = 26, []
        for name, one, box in part:
            for t in range(1 if name[0] in "nh" else 3):
                sheet.paste(one, (30 + t * (one.width + 30), y))
            bands.append((name, y, y + one.height, one.width + 30)); y += one.height + 26
        for w in ocr(sheet):
            c = w[2] + w[4] / 2
            for name, y0, y1, step_ in bands:
                if y0 <= c <= y1:
                    out.setdefault(name, []).append((w[0], int((w[1] - 25) // step_), w[1])); break
    pics = {name: one for name, one, _ in ready if name[0] in "mrpqist"}

    def value(name, fits):
        """the reading that most of the three copies agree on"""
        got = {}
        for t, copy, _ in sorted(out.get(name, []), key=lambda z: z[2]):
            got[copy] = got.get(copy, "") + t
        good = [(v, t) for v, t in ((fits(t), t) for t in got.values()) if v is not None]
        if not good:
            return None
        best = max(good, key=[g[0] for g in good].count)
        fixed = fits(round_zeros(pics[name], best[1]))
        return best[0] if fixed is None else fixed

    value.pics = pics

    def num(t, lo, hi, pct=False):
        t = re.sub(r"(?i)scu.*$", "", percent(t))
        t = re.sub(r"^[^0-9A-Za-z]+", "", t).replace("%", "").replace(",", ".").rstrip(".;:'")
        v = number(t.replace(".", "") if hi > 9999 else t)
        return v if v is not None and lo <= v <= hi else None
    return value, out, {name: box for name, _, box in ready}, num


def glyphs(pic, cut):
    """Dark columns of an enlarged value: [(from, to)]"""
    row = pic.resize((pic.width, 1), 4).tobytes()
    top, runs, on = max(row), [], None
    for x, v in enumerate(row + bytes([top])):
        if v < top - cut:
            on = x if on is None else on
        elif on is not None:
            runs.append((on, x)); on = None
    return runs


def lone_share(pic, ocr):
    """Windows does not see a lonely '16%' or '-30%'. Without the minus and set close together, like one long word, it does."""
    from PIL import Image, ImageOps
    runs = glyphs(pic, 14)
    ink = lambda b: ImageOps.invert(pic.crop((b[0], 0, b[1], pic.height))).point(lambda v: 255 if v > 90 else 0).getbbox()
    solid = [b for b in runs if (lambda z: z and z[3] - z[1] > .3 * pic.height)(ink(b))]  # a minus or a dot is flat
    if len(solid) < 2:
        return None
    a, b = max(0, solid[0][0] - 2), min(pic.width, solid[-1][1] + 2)
    if b - a > 3.2 * pic.height:
        return None
    part, got = pic.crop((a, 0, b, pic.height)), []
    for k, gap in ((1, 0), (1.3, 0), (.8, 2), (1.6, 0)):
        p = part.resize((max(1, int(part.width * k)), max(1, int(part.height * k))), Image.LANCZOS)
        strip = Image.new("RGB", ((p.width + gap) * 4 + 40, p.height + 40), (255, 255, 255))
        for n in range(4):
            strip.paste(p, (20 + n * (p.width + gap), 20))
        text = "".join(w[0] for w in ocr(strip))
        for x in re.findall(r"[0-9OoQDSlIgB]{1,3}(?=%)", re.sub(r"[0oO]/[0oO]", "%", text)):
            v = number(round_zeros(part, x.replace("g", "9") + "%")[:-1])
            if v is not None and v <= 100:
                got.append(v)
        if got and max(map(got.count, got)) >= 2:
            break
    return max(got, key=got.count) if got else None


def written(pic):
    """How many figures stand in the cell; a single star is not one"""
    from PIL import ImageOps
    dark = ImageOps.invert(pic)
    z = [dark.crop((a, 0, b, pic.height)).point(lambda v: 255 if v > 90 else 0).getbbox() for a, b in glyphs(pic, 30)]
    return sum(1 for q in z if q and .3 * pic.height < q[3] - q[1])


def only_zeros(pic):
    """'0.00' with the dotted zeros: three figures, each the same upside down, all alike"""
    from PIL import ImageChops, ImageOps, ImageStat
    dark = ImageOps.invert(pic)
    for cut in (14, 30, 50, 80):
        figs = []
        for a, b in glyphs(pic, cut):
            g = dark.crop((a, 0, b, pic.height)); z = g.point(lambda v: 255 if v > 90 else 0).getbbox()
            if z and z[3] - z[1] > .3 * pic.height:
                figs.append(g.crop((0, z[1], g.width, z[3])).resize((24, 36)))
        if len(figs) == 3:
            off = lambda x, y: ImageStat.Stat(ImageChops.difference(x, y)).mean[0] / max(1, ImageStat.Stat(x).mean[0])
            return all(off(f, ImageOps.flip(f)) < ROUND for f in figs) and off(figs[0], figs[1]) < .45 and off(figs[1], figs[2]) < .45
    return False


def zeroed(vals):
    """The most frequent value; when the same number was also read with a zero in place of a 9, 8 or 6, that one: a zero is never invented."""
    vals = [v for v in vals if v is not None]
    if not vals:
        return None
    best = max(vals, key=vals.count)
    a = f"{best:.2f}"
    for v in set(vals):
        b = f"{v:.2f}"
        if len(a) == len(b) and a != b and all(x == y or (y == "0" and x in "986") for x, y in zip(a, b)) and vals.count(v) * 5 >= vals.count(best):
            best, a = v, b
    return best


def round_zeros(pic, text):
    """A dotted zero looks the same upside down, 9 and 6 do not: that tells them apart where Windows reads 9 or 6."""
    from PIL import ImageChops, ImageStat, ImageOps
    t = re.sub(r"^[^0-9A-Za-z]+", "", text)
    if not re.search(r"[96]", t):
        return text
    w, h = pic.size
    small = pic.resize((w, 1), 4).tobytes(), pic.resize((1, h), 4).tobytes()
    want = len(re.sub(r"[.,]", "", t))
    for cut in range(8, 120, 6):
        top = max(small[0])
        runs, on = [], None
        for x, v in enumerate(small[0]):
            ink = v < top - cut
            if ink and on is None:
                on = x
            if not ink and on is not None:
                runs.append((on, x)); on = None
        if on is not None:
            runs.append((on, w))
        big = [b for b in runs if b[1] - b[0] > .22 * h]  # digits; dots and stars are narrower
        if len(big) >= want:
            break
    else:
        return text
    big = big[-want:] if "%" not in t else big[:want]
    rowink = ImageOps.invert(pic).point(lambda v: 255 if v > 110 else 0).getbbox()
    out, k = [], 0
    for c in t:
        if c in ".,":
            out.append(c); continue
        if c in "96" and k < len(big):
            g = ImageOps.invert(pic.crop((big[k][0], 0, big[k][1], h)))
            box = g.point(lambda v: 255 if v > 90 else 0).getbbox()
            if box and box[3] - box[1] > .3 * h:
                g = g.crop((0, box[1], g.width, box[3]))
                diff = ImageStat.Stat(ImageChops.difference(g, ImageOps.flip(g))).mean[0] / max(1, ImageStat.Stat(g).mean[0])
                ZEROS.append((c, round(diff, 2)))
                if diff < ROUND:
                    c = "0"
        out.append(c); k += 1
    return "".join(out)


ROUND, ZEROS = .46, []


def close_look(img, ocr, words, n):
    """The labels of SCAN RESULTS are read easily, the small values are not. Each value is cut out of its place next to the
    labels, enlarged and shown three times in a row, all on one sheet. Returns the panel's words with the values put in place."""
    own = own_panels(words)
    lab = {k: next((w for w in own if like(w[0], LABELS[k], .74)), None) for k in ("mass", "res", "inst")}
    have = [(i, lab[k]) for i, k in enumerate(("mass", "res", "inst")) if lab[k]]
    if len(have) < 2:
        return None
    (i, a), (j, b) = have[0], have[-1]
    mid = lambda w: w[2] + w[4] / 2
    p = (mid(b) - mid(a)) / (j - i)  # from line to line
    h, left = sorted(w[4] for _, w in have)[len(have) // 2], sum(w[1] for _, w in have) / len(have)
    if not .8 * h < p < 4 * h:
        return None
    res = mid(a) + (1 - i) * p  # the middle of the RESISTANCE line
    cells = [("mass", left + 6.5 * p, left + 9.25 * p, res - p, .5), ("mod", left + 4.9 * p, left + 7.1 * p, res, .5), ("res", left + 7.25 * p, left + 9.25 * p, res, .5), ("inst", left + 6.3 * p, left + 9.12 * p, res + p, .5),
             ("hard", left + 1.6 * p, left + 8.2 * p, res + 1.98 * p, .5), ("scu", left + 5.7 * p, left + 9.25 * p, res + 3.33 * p, .6)]
    low = [w for w in words if res + 5.5 * p < mid(w) < res + 12.5 * p and left + 1.9 * p < w[1] < left + 4.4 * p and len(re.sub(r"[^A-Za-z]", "", w[0])) >= 3 and not like(w[0], "cargo", .7)]
    lines = []
    for w in sorted(low, key=mid):
        if not lines or mid(w) - lines[-1][0] > .35 * p:
            lines.append((mid(w), w[1]))
    if lines:
        gaps = [b[0] - a[0] for a, b in zip(lines, lines[1:])]
        step = min([g for g in gaps if .5 * p < g < .85 * p], default=.68 * p)
        full = [lines[0]]
        for y, x in lines[1:]:  # a line that was not read stands between two others
            while y - full[-1][0] > 1.6 * step:
                full.append((full[-1][0] + step, full[-1][1]))
            full.append((y, x))
        while full[0][0] - step > res + 5.8 * p:
            full.insert(0, (full[0][0] - step, full[0][1]))
        lines = full[:8]
        for m, (y, x) in enumerate(lines):
            cells += [(f"p{m}", x - 2.95 * p, x - .3 * p, y, .33), (f"n{m}", x - .15 * p, x + 4.35 * p, y, .33), (f"q{m}", x + 4.3 * p, x + 6.05 * p, y, .33)]
    value, out, where, num = read_cells(img, ocr, cells, p, h, n)
    got = {"mass": value("mass", lambda t: num(t, 1, 5e6)), "inst": value("inst", lambda t: num(t, 0, 9999)), "scu": value("scu", lambda t: num(t, .01, 5000)),
           "res": value("res", lambda t: num(t, 0, 100) if "%" in percent(t) else None), "mod": value("mod", lambda t: num(t, 1, 80) if "%" in percent(t) else None)}
    for k in ("mod", "res"):
        if got[k] is None and k in value.pics:
            got[k] = lone_share(value.pics[k], ocr)
    if got["inst"] is None and got["res"] in (None, 0) and "inst" in value.pics and only_zeros(value.pics["inst"]):
        got["inst"] = got["res"] = 0.0  # 0% and 0.00 stand together: ice and the like
    if got["mod"] is not None and got["mod"] > 80:
        got["mod"] = None
    if got["mod"] is not None and "mod" not in where:
        got["mod"] = None
    made = [(LABELS[k].upper() + ":", left, res + (m - 1) * p - h / 2, 5 * h, h) for m, k in enumerate(("mass", "res", "inst"))]
    def put(text, name, right=False):
        x0, y0, x1, y1 = where[name]
        width = h * .6 * len(text)
        made.append((text, x1 - width if right else x0, (y0 + y1) / 2 - h * .4, width, h * .8))
    for k in ("mass", "inst"):
        if got[k] is not None:
            put(f"{got[k]:g}" if got[k] < 1e5 else str(int(got[k])), k, True)
    if got["res"] is not None:
        if got["mod"] is not None:
            put(f"-{got['mod']:g}%", "mod")
        put(f"{got['res']:g}%", "res", True)
    for t, _, _ in out.get("hard", []):
        if len(re.sub(r"[^A-Za-z]", "", t)) >= 4:
            put(t, "hard")
    if got["scu"] is not None:
        put(f"{got['scu']:g}", "scu"); made.append(("SCU", where["scu"][2] - 2 * h, made[-1][2], 2 * h, h * .8))
    for m, (y, x) in enumerate(lines):
        share = value(f"p{m}", lambda t: num(t, .01, 100))
        if share is None:
            continue
        put(f"{share:g}%", f"p{m}")
        texts = [z[0] for z in sorted(out.get(f"n{m}", []), key=lambda z: z[2])]
        if not any(len(bare(t)) >= 3 for t in texts):
            texts = [w[0] for w in words if abs(mid(w) - y) < .3 * p and x - .3 * p < w[1] < x + 4 * p]
        if texts:
            put(" ".join(texts), f"n{m}"); made[-1:] = [(t, made[-1][1] + 3 * h * e, *made[-1][2:]) for e, t in enumerate(texts)]
        q = value(f"q{m}", lambda t: (lambda v: int(v) if v and v == int(v) else None)(num(t, 1, 1000)))
        if q is not None and q >= 10:
            put(str(q), f"q{m}")
    head = [w for w in words if res - 2.7 * p < mid(w) < res - 1.5 * p and left - p < w[1] < left + 8 * p]
    return head + made, got["mod"] or ("mod" in value.pics and bool(got["res"]) and written(value.pics["mod"]) >= 2)


def cargo_look(img, ocr, words, ores, n):
    """The CARGO list, every amount and quality enlarged in its own place."""
    head = next((w for w in words if like(w[0], "cargo", .72)), None)
    if not head:
        return None
    mid = lambda w: w[2] + w[4] / 2
    names = {k: re.sub(r"[^a-z]", "", v.lower()) for k, v in ores.items()}
    def ore(texts):
        if any(like(t, "inert", .72) or like(t, "materials", .72) for t in texts):
            return 1, "inert"
        return max(((difflib.SequenceMatcher(None, c, v).ratio(), k) for t in texts for c in {bare(t), bare(re.sub(r"(?i)^.*?scu", "", t))} if len(c) >= 3 and c != "scu" for k, v in names.items()), default=(0, None))
    h = head[4]
    spots = [(mid(w), w[1], w[4]) for w in sorted(words, key=mid) if 1.5 * h < mid(w) - mid(head) < 16 * h and -h < w[1] - head[1] < 9 * h and len(re.sub(r"[^A-Za-z]", "", w[0])) >= 4 and not re.match(r"^\d", w[0]) and ore([w[0]])[0] >= .66 and not like(w[0], "materials", .72)]
    lines = []
    for y, x, t in spots:
        if not lines or y - lines[-1][0] > .5 * h:
            lines.append((y, x))
    if not lines:
        return None
    gaps = sorted(b[0] - a[0] for a, b in zip(lines, lines[1:]))
    step = next((g for g in gaps if .6 * h < g < 1.5 * h), .95 * h)
    full = [lines[0]]
    for y, x in lines[1:]:
        parts = max(1, round((y - full[-1][0]) / step)); y0, x0 = full[-1]
        full += [(y0 + (y - y0) * e / parts, x0 + (x - x0) * e / parts) for e in range(1, parts + 1)]
    while full[0][0] - step > mid(head) + 2.9 * step:
        full.insert(0, (full[0][0] - step, full[0][1]))
    full = (full + [(full[-1][0] + step, full[-1][1])])[:14]
    small, cells = .75 * step, [("total", head[1] + head[3] + .3 * h, head[1] + 13.6 * h, mid(head), .75)]
    for m, (y, x) in enumerate(full):
        cells += [(f"p{m}", x - 4.9 * step, x - .08 * step, y, .5), (f"n{m}", x - .1 * step, x + 7.3 * step, y, .5), (f"q{m}", x + 7.4 * step, x + 10.7 * step, y, .5)]
    value, out, where, num = read_cells(img, ocr, cells, step, small, n)
    def both(t):
        m = re.search(r"([\dOo.,]+)\s*[/|l]\s*([\dOo.,]+)", re.sub(r"(?i)scu.*$", "", t))
        a, b = (num(m[1], 0, 5000), num(m[2], 1, 5000)) if m else (None, None)
        return (a, b) if a is not None and b and a <= b + .01 else None
    total = value("total", both)
    if not total:
        c = cargo_lines(words, ores)
        total = (c["total"], c["cap"]) if c else None
    if not total:
        return None
    lines = []
    for m, (y, x) in enumerate(full):
        amount = value(f"p{m}", lambda t: num(t, .01, 5000))
        texts = [z[0] for z in out.get(f"n{m}", [])] + [w[0] for w in words if abs(mid(w) - y) < .35 * step and x - .5 * step < w[1] < x + 7 * step]
        sure, k = ore(texts)
        if sure < .66:
            continue
        q = value(f"q{m}", lambda t: num(t, 10, 1000)) if k != "inert" else None
        lines.append({"k": k, "scu": amount, "q": int(q) if q else None, "f": form_of([(t,) for t in texts])})
    return {"total": total[0], "cap": total[1], "lines": [l for l in lines if l["scu"] is not None], "rows": lines}


def panel_place(words, img):
    """Where SCAN RESULTS stands, with room for its movement, so that the next look reads only this part."""
    own = own_panels(words)
    lab = [(i, w) for i, k in enumerate(("mass", "res", "inst")) for w in own if like(w[0], LABELS[k], .74)]
    if len(lab) < 2 or lab[0][0] == lab[-1][0]:
        return None
    (i, a), (j, b) = lab[0], lab[-1]
    p = (b[2] + b[4] / 2 - a[2] - a[4] / 2) / (j - i)
    if not .8 * a[4] < p < 4 * a[4]:
        return None
    top, left = a[2] + (1 - i) * p, min(w[1] for _, w in lab)
    return (int(max(0, left - 2 * p)), int(max(0, top - 4 * p)), int(min(img.width, left + 11 * p)), int(min(img.height, top + 12 * p)))


def alike(a, b):
    """Two readings of one mass? The dotted zero is taken for 9, 8 or 6; one more digit may be wrong."""
    a, b = str(int(a)), str(int(b))
    return len(a) == len(b) and sum(0 if x == y else .3 if {x, y} <= set("0689") else 1 for x, y in zip(a, b)) < 1.3


def true_mass(vals):
    import math
    vals = [str(int(v)) for v in vals]
    size = max(map(len, vals), key=[len(v) for v in vals].count)
    vals = [v for v in vals if len(v) == size]
    return float("".join(max("0123456789", key=lambda d: sum(math.log(SEEN[d].get(v[i], .01)) for v in vals)) for i in range(size)))


class Vote:
    """The panel moves with the ship, so single digits are misread now and then: the last looks vote."""
    def __init__(self, span=30):
        self.span, self.looks, self.shown = span, [], None

    def put(self, r, now):
        if r:
            self.looks.append((now, r))
        self.looks = [x for x in self.looks if now - x[0] < self.span]
        if not r:
            return None
        same = [x[1] for x in self.looks if alike(x[1]["mass"], r["mass"])]
        full = all(r.get(k) is not None for k in ("res", "inst", "scu")) and abs(sum(l["pct"] for l in r["lines"]) - 100) < 1.5
        if len(same) < 2 and not full:  # another rock or a misreading: the next look decides, the old rock is not shown as fresh
            return None
        mass = true_mass([x["mass"] for x in same])
        most = lambda vals: max(vals, key=vals.count) if vals else None
        out = {"mass": mass, **{k: most([s[k] for s in same if s.get(k) is not None]) for k in ("hard", "title")}, **{k: zeroed([s.get(k) for s in same]) for k in ("inst", "scu")}}
        pairs = [(s["res"], s.get("mod")) for s in same if s.get("res") is not None][-6:]
        out["res"], out["mod"] = most(pairs) or (None, None)
        if out["mod"] is None:
            out["mod"] = most([m for v, m in pairs if m and v == out["res"]])
        lines = {}  # each line is known by its percentage; seen twice, it counts
        for one in same:
            count = {}
            for l in one["lines"]:
                count[l["pct"]] = count.get(l["pct"], 0) + 1
                lines.setdefault((l["pct"], count[l["pct"]]), []).append(l)
        good = sorted(((len(v), pct, v) for (pct, _), v in lines.items() if len(v) >= min(2, len(same))), key=lambda x: -x[0])
        out["lines"], total = [], 0
        for n, pct, v in good:
            if total + pct <= 101.5:
                total += pct
                out["lines"].append({"k": most([l["k"] for l in v]), "pct": pct, "q": zeroed([l["q"] for l in v]), "f": most([l.get("f") for l in v if l.get("f")])})
        if any(l["k"] == "inert" for l in out["lines"]):
            for l, v in zip(out["lines"], add_to([l["pct"] for l in out["lines"]], 100)):
                l["pct"] = v
        out["lines"].sort(key=lambda l: (l["k"] == "inert", -l["pct"]))
        parts = {}
        for l in out["lines"]:
            if l["k"] != "inert":
                parts[l["k"]] = round(parts.get(l["k"], 0) + l["pct"], 2)
        out["parts"] = [{"k": k, "pct": p} for k, p in sorted(parts.items(), key=lambda x: -x[1])]
        return out


def tiles(img):
    """Overlapping pieces, small enough to be enlarged well also on a very wide screen."""
    W, H = img.size
    nx = max(2, -(-W // 1000)); w, h = W / nx * 1.25, H * .55
    return [tuple(int(v) for v in (x, y, x + w, y + h)) for y in (0, H * .45) for x in ((W - w) * i / (nx - 1) for i in range(nx))]


def piece(img, ocr, n):
    """One enlarged piece of the picture; the pieces take turns, so small labels are read too.
    Every second round the picture is turned into dark letters on white, which suits thin glowing text."""
    ts = tiles(img)
    if n // len(ts) % 2:
        img = plain(img)
    return crop_words(ocr, img, ts[n % len(ts)], 2.5)


def small_print(img, ocr):
    """The laser and module names are small: read the screen in enlarged, overlapping pieces."""
    return [crop_words(ocr, img, b, 2.5) for b in tiles(img)]


def look(img, ocr, names, sigs, seen=None):
    W, H = img.size
    words = crop_words(ocr, img, (0, 0, W, H), 1.5)
    if seen is not None:
        seen[:] = words
    found = label_boxes(own_panels(words))
    if len(found) >= 2:  # the panel is on screen: read it again, enlarged
        x0, y0 = min(w[1] for w in found), min(w[2] for w in found)
        h = max(w[4] for w in found)
        box = tuple(int(v) for v in (max(0, x0 - 12 * h), max(0, y0 - 8 * h), min(W, x0 + 34 * h), min(H, y0 + 34 * h)))
        for ws in (crop_words(ocr, img, box, 3), crop_words(ocr, plain(img), box, 3), [w for w in words if box[0] <= w[1] <= box[2] and box[1] <= w[2] <= box[3]]):
            rock = read_panel(ws, names)
            if rock:
                return rock, None
        return None, None
    centre = crop_words(ocr, img, (int(W * .15), int(H * .12), int(W * .85), int(H * .8)), 2)
    if seen is not None:
        seen += centre
    return None, read_signature(centre, sigs)


def percent(t):
    """Windows reads the % sign as 0/0: '500/0' is 50%."""
    return re.sub(r"(?<=[\d.,])[0oO]/[0oO]$", "%", t)


def windows_ocr():
    import winocr
    from PIL import Image
    lang, err = None, None
    for tag in ("en", "en-US", "en-GB", "es", "es-ES", "es-MX", "de", "fr", "pl", "it"):  # any Latin alphabet reads the scanner
        try:
            winocr.recognize_pil_sync(Image.new("RGBA", (64, 64)), tag)
            lang = tag
            break
        except Exception as e:
            err = e
    if not lang:
        raise RuntimeError(f"no OCR language ({err})")

    def run(img):
        r = winocr.recognize_pil_sync(img.convert("RGBA"), lang)
        return [(percent(w["text"]), w["bounding_rect"]["x"], w["bounding_rect"]["y"], w["bounding_rect"]["width"], w["bounding_rect"]["height"])
                for l in r["lines"] for w in l["words"]]
    return run


def program(hwnd):
    """The file name of the program that owns a window."""
    import ctypes, os
    from ctypes import wintypes
    k, pid = ctypes.windll.kernel32, wintypes.DWORD()
    ctypes.windll.user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    k.OpenProcess.restype = wintypes.HANDLE
    h = k.OpenProcess(0x1000, False, pid.value)
    if not h:
        return ""
    buf, n = ctypes.create_unicode_buffer(1024), wintypes.DWORD(1024)
    ok = k.QueryFullProcessImageNameW(wintypes.HANDLE(h), 0, buf, ctypes.byref(n))
    k.CloseHandle(wintypes.HANDLE(h))
    return os.path.basename(buf.value).lower() if ok else ""


def in_front():
    import ctypes
    from ctypes import wintypes
    u = ctypes.windll.user32
    u.GetForegroundWindow.restype = wintypes.HWND
    return program(wintypes.HWND(u.GetForegroundWindow()))


def game_picture():
    """The game window as an image, or None when another window is in front."""
    import ctypes
    from ctypes import wintypes
    from PIL import ImageGrab
    u = ctypes.windll.user32
    u.GetForegroundWindow.restype = wintypes.HWND
    hwnd = wintypes.HWND(u.GetForegroundWindow())
    title = ctypes.create_unicode_buffer(256)
    u.GetWindowTextW(hwnd, title, 256)
    if title.value.strip() != "Star Citizen" and program(hwnd) != "starcitizen.exe":
        return None
    r, p = wintypes.RECT(), wintypes.POINT(0, 0)
    u.GetClientRect(hwnd, ctypes.byref(r)); u.ClientToScreen(hwnd, ctypes.byref(p))
    if r.right < 640:
        return None
    return ImageGrab.grab(bbox=(p.x, p.y, p.x + r.right, p.y + r.bottom), all_screens=True)


last_check = {}  # the picture for the iPad, kept in memory only


def save_check(img, ocr, live, folder=None, send=None):
    """Only when the person asks: one picture of the game and the text read from it, on the desktop."""
    import json, os
    home = os.path.expanduser("~")
    folder = folder or next((p for p in (os.path.join(home, "OneDrive", "Desktop"), os.path.join(home, "Desktop")) if os.path.isdir(p)), home)
    folder = os.path.join(folder, "StarMiner-check")
    os.makedirs(folder, exist_ok=True)
    img.convert("RGB").save(os.path.join(folder, "StarMiner-check.png"))
    import io
    b = io.BytesIO()
    img.convert("RGB").save(b, "JPEG", quality=92)
    last_check["jpg"] = b.getvalue()
    W, H = img.size
    text = [f"{img.size}", json.dumps({k: v for k, v in live.items() if k not in ("show", "site")}, ensure_ascii=False)]
    for name, words in [*((f"aim {i}", aim(img, ocr, i)) for i in range(3)), *((f"scan {i}", zone(img, ocr, RIGHT, 3, i)) for i in range(2)), *((f"tag {i}", zone(img, ocr, TAG, 4, i)) for i in range(2)), ("whole", crop_words(ocr, img, (0, 0, W, H), 1.5)), *((f"part {i}", w) for i, w in enumerate(small_print(img, ocr)))]:
        text += [f"== {name}"] + [" | ".join(w[0] for w in row) + f"   @{int(row[0][1])},{int(row[0][2])}" for row in rows(words)]
    with open(os.path.join(folder, "StarMiner-check.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(text))
    if send:
        send(last_check["jpg"], "\n".join(text))


def watch(live, get_db, grab=None, ocr=None, once=False, remember=lambda fit: None, mined=lambda cargo: None, clock=lambda texts: None, send=None):
    if grab is None:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
        grab = game_picture
    hold = Hold(live.get("hold"))
    rock, fit, db, db_at = Vote(), Steady(), {}, 0
    deep = front = turn = panel_at = 0
    plate, doubt, share_of, place, cargo_at = Plate(), {}, {}, None, 0
    labels, marks = Tally(span=40), Tally(span=12)
    try:
        import ctypes
        ctypes.windll.kernel32.SetThreadPriority(ctypes.windll.kernel32.GetCurrentThread(), -1)  # the game goes first
    except Exception:
        pass
    while True:
        began = time.time()
        try:
            if not (live.get("show") or {}).get("eyes", True):
                live["eyes"] = "off"
                rock, live["contacts"] = Vote(), []
                if once:
                    return
                time.sleep(0.8)
                continue
            ocr = ocr or windows_ocr()
            if time.time() - db_at > 300 or not db.get("mining"):
                db, db_at = get_db(), time.time()
            img = grab()
            if img is None:
                live["eyes"], front = "game not in front", 0
                try:
                    live["front"] = in_front()[:40]
                except Exception:
                    live["front"] = ""
                live["read"] = None
            else:
                if not (live.get("show") or {}).get("scan", True):  # the rock is picked by hand: only the hold and the gear are read, rarely
                    rock, live["contacts"], live["signal"], live["rock"] = Vote(), [], None, None
                    if live.get("check") in ("now", "wait"):
                        live["check"] = "done"; save_check(img, ocr, live, send=send)
                    if live.get("mining") or not live.get("connected"):
                        names, _ = known(db, live.get("location") or [])
                        low = zone(img, ocr, LOW, 4, turn % 3)
                        full = hold.put(cargo_look(img, ocr, low, names, turn) or cargo_lines(low, names), time.time())
                        if full:
                            live["hold"] = {**full, "at": int(time.time())}
                            sure = add_up(full)
                            if sure:
                                mined(sure)
                        gear = {k: [x["n"] for x in (db.get("gear") or {}).get(k) or []] for k in ("lasers", "modules")}
                        left = zone(img, ocr, LEFT, 3, turn % 3) if not fit.shown or turn % 15 == 0 else []
                        got = read_loadout(left, gear) if left else None
                        if got and (fit.last is None or len(got["modules"]) >= len(fit.last["modules"]) or got == fit.last):
                            new = fit.put(got)
                            if new:
                                live["loadout"] = {**new, "at": int(time.time())}
                                remember({"src": "screen", **({"mods": new["modules"]} if new["modules"] else {}), **({"laser": new["lasers"][0]} if len(new["lasers"]) == 1 else {})})
                        clock([w[0] for w in low + left])
                        turn += 1
                    live["eyes"] = "ok"
                    if once:
                        return
                    time.sleep(1.2 if not hold.done() or not fit.shown else 3)
                    continue
                front = front or time.time()
                if live.get("check") == "now" or (live.get("check") == "wait" and time.time() - front >= 5):
                    try:
                        live["check"] = "done"
                        save_check(img, ocr, live, send=send)
                    except Exception:
                        live["check"] = "fail"
                names, sigs = known(db, live.get("location") or [])
                seen = []
                reads = []
                for box in pills(img):
                    reads += number_like(read_plate(img, ocr, box, turn))
                s = plate.put(reads, db, live.get("location") or [], time.time())
                if s:
                    marks.add(s["sig"], s, time.time()); marks.add(s["sig"], s, time.time())
                    was, now = live.get("signal") or {}, time.time()
                    live["signal"] = {**s, "at": was["at"] if was.get("sig") == s["sig"] and now - was.get("seen", 0) < 30 else int(now), "seen": int(now)}  # at once, before the slower reading
                panel_on = True  # without a scan panel the names and distances go first
                side = []
                if place:
                    side = crop_words(ocr, plain(img.crop(place)) if turn % 3 else img.crop(place), (0, 0, place[2] - place[0], place[3] - place[1]), 3)
                    side = [(w[0], w[1] + place[0], w[2] + place[1], w[3], w[4]) for w in side]
                    if sum(any(like(w[0], v, .74) for v in LABELS.values()) for w in side) < 2:
                        side = []
                whole_ = not side
                if whole_:
                    side = zone(img, ocr, RIGHT, 3, turn % 3)
                place = panel_place(side, img)
                side = side if panel_on else []  # two looks of three with dark letters on white
                r = read_panel(side, names)
                try:
                    fine, effect = (close_look(img, ocr, side, turn) if side else None) or (None, None)
                    r2 = read_panel(fine, names) if fine else None
                    if r2 and r2["res"] is None:  # Windows skips a short lonely '23%'
                        near = share_of.get(r2["mass"])
                        v = lost_share(img, ocr, fine) if not near or time.time() - near[0] > 4 else near[1]
                        if v:
                            r2["res"], r2["mod"] = v[0], v[1] or (-effect if effect and effect is not True else None)
                            share_of = {r2["mass"]: (near[0] if near and v is near[1] else time.time(), v)}
                except Exception as e:
                    r2 = None
                    live["slip"] = f"{type(e).__name__}: {e}"[:120]
                known_mods = {abs(int(v)) for g in ("lasers", "modules") for x in (db.get("gear") or {}).get(g) or [] for k, v in (x.get("mod") or {}).items() if "resist" in k}
                for one_ in (r, r2):
                    if one_ and one_.get("mod") and abs(int(one_["mod"])) not in known_mods and int(abs(one_["mod"]) // 10 * 10) in known_mods:
                        one_["mod"] = -(abs(one_["mod"]) // 10 * 10)  # 38 is the dotted zero of 30
                if r2 and r2["res"] is not None and not r2["mod"] and effect:  # something is written there: it is the effect of the laser on this ship
                    now_on = {x.lower() for x in ((live.get("loadout") or fit.last or {}).get("lasers") or [])}
                    own_ = [x["mod"].get("resistance") for x in (db.get("gear") or {}).get("lasers") or [] if x["n"].lower() in now_on and x.get("mod")]
                    if len(own_) == 1 and own_[0]:
                        r2["mod"] = own_[0]
                if r or r2:
                    panel_at = time.time()
                sure_sig = bool(s)
                if not r and not r2 and turn % 8 == 3:  # other screens and layouts: search the whole picture now and then
                    r, s2 = look(img, ocr, names, sigs, seen)
                    s = s or s2
                full = None
                if whole_ or time.time() - cargo_at > (12 if hold.done() else 1.5):
                    cargo_at = time.time()
                    low = side if whole_ else zone(img, ocr, LOW, 3 if turn % 2 else 4, turn % 3)
                    try:
                        full = hold.put(cargo_look(img, ocr, low, names, turn), time.time())
                    except Exception as e:
                        live["slip"] = f"cargo {type(e).__name__}: {e}"[:120]
                    if full is None:
                        full = hold.put(cargo_lines(low, names), time.time())
                if full:
                    live["hold"] = {**full, "at": int(time.time())}
                    sure = add_up(full)
                    if sure:
                        mined(sure)
                seen += side
                if live.get("mining") or r or r2:  # these names only mean something on the mining screen
                    gear = {k: [x["n"] for x in (db.get("gear") or {}).get(k) or []] for k in ("lasers", "modules")}
                    got = read_loadout(seen, gear)
                    if time.time() >= deep:  # often until the gear is known, then now and then
                        deep = time.time() + (90 if fit.shown else 2)
                        small = small_print(img, ocr)
                        tries = [x for x in [got, *(read_loadout(w, gear) for w in small)] if x]
                        slots = {x["n"]: x.get("slots") or 0 for x in (db.get("gear") or {}).get("lasers") or []}
                        most = max((slots.get(l, 0) for x in tries for l in x["lasers"]), default=0) or 3  # more modules than the laser holds: misread
                        got = max([x for x in tries if len(x["modules"]) <= most], key=lambda x: (len(x["modules"]), len(x["lasers"])), default=None)
                        if got:
                            deep = min(deep, time.time() + (0 if got != fit.last else 90 if fit.shown else 6))
                    if got and (fit.last is None or len(got["modules"]) >= len(fit.last["modules"]) or got == fit.last):
                        new = fit.put(got)
                        if new:
                            live["loadout"] = {**new, "at": int(time.time())}
                            keep = {"src": "screen"}
                            if new["modules"]:
                                keep["mods"] = new["modules"]
                            if len(new["lasers"]) == 1:
                                keep["laser"] = new["lasers"][0]
                            remember(keep)
                else:
                    fit, deep = Steady(), 0
                live["eyes"] = "ok"
                turn += 1
                now = time.time()
                agree = r and r2 and alike(r["mass"], r2["mass"])
                if r2:  # the enlarged values count, the quick reading only fills what is missing
                    if agree:
                        r2 = {**r2, **{k: r[k] for k in ("inst", "scu", "hard", "title") if r2.get(k) is None}}
                        if r2["res"] is None:
                            r2["res"], r2["mod"] = r["res"], r["mod"]
                        if abs(sum(l["pct"] for l in r2["lines"]) - 100) > 1.5 and abs(sum(l["pct"] for l in r["lines"]) - 100) < abs(sum(l["pct"] for l in r2["lines"]) - 100):
                            r2["lines"] = r["lines"]
                    r = r2
                new = rock.put(r, now) if r else None
                if agree:
                    new = rock.put(r, now)
                if new:
                    was = live.get("rock") or {}
                    live["rock"] = {**new, "at": was["at"] if was.get("mass") == new["mass"] and now - was.get("seen", 0) < 60 else int(now), "seen": int(now)}
                if not r and place:
                    pass  # the panel is on the screen, only a value was missed: nothing else to look for
                elif not r:
                    extra, mid = [] if s or turn % 3 else piece(img, ocr, turn // 3), aim(img, ocr, turn)
                    seen += mid  # so that the iPad shows what was read there
                    s = s or read_signature(mid, sigs) or read_signature(extra, sigs)
                    if s and not sure_sig:
                        marks.add(s["sig"], s, now)
                    found, spots = {}, {}
                    local = here_ores(db, live.get("location") or [])
                    near_by = {k: v for k, v in names.items() if not local or k in local}
                    parts_ = [mid, extra, seen[:-len(mid)] if mid else seen]
                    for words_ in parts_:  # the middle of the view comes first
                        here_ = {}
                        for k, m in read_names(words_, near_by, here_):
                            if k not in found or found[k] is None:
                                found[k] = m
                            spots.setdefault(k, here_.get(k))
                    W_, H_ = img.size
                    off = {k: ((p[0] - W_ / 2) ** 2 + (p[1] - H_ * .56) ** 2) ** .5 / H_ for k, p in spots.items() if p}
                    if off:  # only the rock the ship points at
                        nearest = min(off, key=off.get)
                        found = {nearest: found[nearest]} if len(off) > 1 else found
                    for k, m in found.items():
                        was = labels.info.get(k)
                        if m is None:
                            m = was
                        elif was is not None and not .55 < (m + 5) / (was + 5) < 1.8 and doubt.get(k) != round(m / 20):
                            doubt[k], m = round(m / 20), was  # 37 m does not become 7 m at once: seen again, it counts
                        else:
                            doubt.pop(k, None)
                        labels.add(k, m, now)
                clock([w[0] for w in seen])
                live["took"] = round(time.time() - began, 2)
                live["read"] = {"n": len(seen), "some": [w[0][:18] for w in reversed(seen) if len(re.sub(r"[^A-Za-z]", "", w[0])) >= 4][:10], "size": f"{img.size[0]}x{img.size[1]}"}
                fresh_ = labels.now(now)
                newest = max((x[2] for x in fresh_), default=0)
                live["contacts"] = [{"k": k, "m": m} for k, m, at in sorted(fresh_, key=lambda x: -x[2]) if newest - at < 4][:1]
                for _, v, last in sorted(marks.now(now), key=lambda x: x[2])[-1:]:
                    was = live.get("signal") or {}
                    if last == now or now - last < 1.5:
                        live["signal"] = {**v, "at": was["at"] if was.get("sig") == v["sig"] and now - was.get("seen", 0) < 30 else int(now), "seen": int(now)}
                for c in live["contacts"]:
                    c["at"] = int(newest)
        except Exception as e:
            live["eyes"] = f"error: {type(e).__name__}: {e}"[:160]
        if once:
            return
        time.sleep(max(.05, min(.4, .2 * (time.time() - began))) if live.get("mining") or not live.get("connected") else .8)  # the game needs the processor too
