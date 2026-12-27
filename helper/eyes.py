"""Reads the scanner off the screen: signature first, then the SCAN RESULTS panel.
Looks only at the Star Citizen window while it is in front. Pictures stay in memory and are never saved or sent."""
import difflib, re, sys, time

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
    def __init__(self):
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
            self.old = self.view(now) if self.total is not None else None
            self.total, self.cap, self.book, self.since = best, c["cap"] or self.cap, {}, now
        if c["total"] == self.total:
            count = {}
            for l in c["lines"]:
                if l["scu"] <= self.total + .02:
                    count[l["scu"]] = count.get(l["scu"], 0) + 1
                    self.book.setdefault((l["scu"], count[l["scu"]]), []).append(l)
                    del self.book[(l["scu"], count[l["scu"]])][:-40]
        out = self.view(now)
        if self.old and now - self.since < 25 and sum(l["scu"] for l in out["lines"]) < .7 * self.total:
            return {**self.old, "total": self.total}  # the new list is still being read
        return out

    def view(self, now):
        most = lambda v: max(v, key=v.count) if v else None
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
    """The game's dotted zero looks like 8 or 6. The lines must add up to the target, so the fewest such digits
    are changed to make that true; when it cannot be done, the values stay as they were read."""
    def forms(v):
        t = f"{v:.2f}"
        out = {round(v * 100): 0}
        cost = {"80": 1, "68": 1.2, "60": 1.3, "08": 1.7, "86": 2, "06": 2.6}
        def put(u, k):
            if not (u[0] == "0" and u[1] != "."):
                x = round(float(u) * 100)
                out[x] = min(k, out.get(x, 99))
        spots = [i for i, c in enumerate(t) if c in "860"]
        for i in spots:
            for c in "860":
                if c == t[i]:
                    continue
                u, one = t[:i] + c + t[i + 1:], cost[t[i] + c]
                put(u, one)
                for k in spots:
                    if k > i:
                        for g in "860":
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
        best = dict(sorted(new.items(), key=lambda z: z[1][0])[:4000])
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
    if "mass" not in got or not ({"res", "inst"} & set(got)):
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
        if scu is None and re.search(r"(?i)\bscu\b", text):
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


RIGHT = (.24, .42, .58, .92)  # SCAN RESULTS, COMPOSITION and CARGO
LOW = (.2, .72, .56, .92)     # CARGO alone, enlarged more
TAG = (-.2, .3, .2, .5)       # the signature under the compass


class Vote:
    """The panel moves with the ship, so single digits are misread now and then: the last looks vote."""
    def __init__(self, span=30):
        self.span, self.looks, self.shown = span, [], None

    def put(self, r, now):
        if r:
            self.looks.append((now, r))
        self.looks = [x for x in self.looks if now - x[0] < self.span]
        masses = [x[1]["mass"] for x in self.looks]
        mass = next((m for m in reversed(masses) if masses.count(m) >= 2), None)
        if not r or mass is None:
            return None
        same = [x[1] for x in self.looks if x[1]["mass"] == mass]
        most = lambda vals: max(vals, key=vals.count) if vals else None
        out = {"mass": mass, **{k: most([s[k] for s in same if s.get(k) is not None]) for k in ("inst", "scu", "hard", "title")}}
        pairs = [(s["res"], s.get("mod")) for s in same if s.get("res") is not None][-5:]
        out["res"], out["mod"] = most(pairs) or (None, None)
        lines = {}  # each line is known by its percentage; seen twice, it counts
        for one in same:
            count = {}
            for l in one["lines"]:
                count[l["pct"]] = count.get(l["pct"], 0) + 1
                lines.setdefault((l["pct"], count[l["pct"]]), []).append(l)
        good = sorted(((len(v), pct, v) for (pct, _), v in lines.items() if len(v) >= 2), key=lambda x: -x[0])
        out["lines"], total = [], 0
        for n, pct, v in good:
            if total + pct <= 101.5:
                total += pct
                out["lines"].append({"k": most([l["k"] for l in v]), "pct": pct, "q": most([l["q"] for l in v if l["q"] is not None]), "f": most([l.get("f") for l in v if l.get("f")])})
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
    hold = Hold()
    rock, fit, db, db_at = Vote(), Steady(), {}, 0
    deep = front = turn = panel_at = 0
    share_of, doubt = {}, {}
    labels, marks = Tally(span=40), Tally(span=12)
    while True:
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
                front = front or time.time()
                if live.get("check") == "now" or (live.get("check") == "wait" and time.time() - front >= 5):
                    try:
                        live["check"] = "done"
                        save_check(img, ocr, live, send=send)
                    except Exception:
                        live["check"] = "fail"
                names, sigs = known(db, live.get("location") or [])
                seen = []
                panel_on = time.time() - panel_at < 6 or turn % 2 == 0  # without a scan panel the names and distances go first
                side = zone(img, ocr, RIGHT, 3, turn % 3) if panel_on else []  # two looks of three with dark letters on white
                tag = zone(img, ocr, TAG, 4, turn // 2)
                r, s = read_panel(side, names), read_signature(tag, sigs)
                if r:
                    panel_at = time.time()
                if r and share_of.get(r["mass"], (0,))[0] < 3:  # the short percentages get a closer look a few times per rock
                    v = lost_share(img, ocr, side)
                    if v:
                        r["res"], r["mod"] = v
                        share_of = {r["mass"]: (share_of.get(r["mass"], (0,))[0] + 1, v)}
                elif r:
                    r["res"], r["mod"] = share_of[r["mass"]][1]
                    if turn % 12 == 0:
                        share_of = {}  # the laser may have been switched on or off meanwhile
                if not r and turn % 3 == 0:  # other screens and layouts: search the whole picture now and then
                    r, s2 = look(img, ocr, names, sigs, seen)
                    s = s or s2
                low = side if turn % 4 or not live.get("mining") else zone(img, ocr, LOW, 4.5, turn // 4 % 3)
                full = hold.put(cargo_lines(low, names), time.time())
                if full:
                    live["hold"] = {**full, "at": int(time.time())}
                    sure = add_up(full)
                    if sure:
                        mined(sure)
                seen += side + tag
                if live.get("mining") or r:  # these names only mean something on the mining screen
                    gear = {k: [x["n"] for x in (db.get("gear") or {}).get(k) or []] for k in ("lasers", "modules")}
                    got = read_loadout(seen, gear)
                    if time.time() >= deep:  # often until the gear is known, then now and then
                        deep = time.time() + (20 if fit.shown else 5)
                        small = small_print(img, ocr)
                        tries = [x for x in [got, *(read_loadout(w, gear) for w in small)] if x]
                        slots = {x["n"]: x.get("slots") or 0 for x in (db.get("gear") or {}).get("lasers") or []}
                        most = max((slots.get(l, 0) for x in tries for l in x["lasers"]), default=0) or 3  # more modules than the laser holds: misread
                        got = max([x for x in tries if len(x["modules"]) <= most], key=lambda x: (len(x["modules"]), len(x["lasers"])), default=None)
                        if got:
                            deep = min(deep, time.time() + (0 if got != fit.last else 20 if fit.shown else 5))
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
                new = rock.put(r, now)
                if new:
                    was = live.get("rock") or {}
                    live["rock"] = {**new, "at": was["at"] if was.get("mass") == new["mass"] and now - was.get("seen", 0) < 60 else int(now), "seen": int(now)}
                if not r:
                    extra, mid = [] if s or turn % 3 else piece(img, ocr, turn // 3), aim(img, ocr, turn)
                    seen += mid  # so that the iPad shows what was read there
                    s = s or read_signature(mid, sigs) or read_signature(extra, sigs)
                    if s:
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
                live["read"] = {"n": len(seen), "some": [w[0][:18] for w in reversed(seen) if len(re.sub(r"[^A-Za-z]", "", w[0])) >= 4][:10], "size": f"{img.size[0]}x{img.size[1]}"}
                fresh_ = labels.now(now)
                newest = max((x[2] for x in fresh_), default=0)
                live["contacts"] = [{"k": k, "m": m} for k, m, at in sorted(fresh_, key=lambda x: -x[2]) if newest - at < 4][:1]
                for _, v, last in marks.now(now):
                    if last == now and ((live.get("signal") or {}).get("sig") != v["sig"] or now - live["signal"]["at"] > 60):
                        live["signal"] = {**v, "at": int(now)}
        except Exception as e:
            live["eyes"] = f"error: {type(e).__name__}: {e}"[:160]
        if once:
            return
        time.sleep(0.25)
