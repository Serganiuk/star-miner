#!/usr/bin/env python3
"""Builds site/data/db.json from UEX, SC Trade Tools and the Star Citizen Wiki API. Standard library only.
If a source fails, the previous good data of that source is kept and marked as old."""
import json, os, re, statistics, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site", "data", "db.json")
UEX = "https://api.uexcorp.uk/2.0/"
WIKI = "https://api.star-citizen.wiki/api/"
SCTT = "https://sc-trade.tools/api/crowdsource/commodity-listings"  # the open list; the cleaned one is only for licence holders
OLD = 120  # days a price of raw ore is kept while there are newer ones
PAUSE = 1.1  # stay under 60 requests a minute


def fetch(url, tries=4):
    """The Wiki's server drops out at times; the network in front of it then keeps the empty '404 page not found' for 12 hours.
    So such an answer is asked for once more under a slightly different address, past that copy."""
    ask, i = url, -1
    while (i := i + 1) < tries:
        try:
            time.sleep(PAUSE)
            rq = urllib.request.Request(ask, headers={"User-Agent": "star-miner/1.0", "Accept": "application/json"})
            with urllib.request.urlopen(rq, timeout=90) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404 and ask == url and url.startswith(WIKI) and e.read(60).startswith(b"404 page not found"):
                ask = f"{url}{'&' if '?' in url else '?'}fresh={int(time.time())}"
                continue
            if e.code not in (429, 500, 502, 503, 504) or i == tries - 1:
                raise
            time.sleep(20 * (i + 1))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
            if i == tries - 1:
                raise
            time.sleep(10 * (i + 1))


def uex(res, get):
    d = get(UEX + res)
    if d.get("status") != "ok" or not d.get("data"):
        raise RuntimeError(f"UEX {res}: {d.get('status')}")
    return d["data"]


def wiki_all(path, get, **params):
    out, page = [], 1
    while True:
        q = urllib.parse.urlencode({**params, "page[number]": page})
        d = get(f"{WIKI}{path}?{q}")
        out += d["data"]
        if page >= (d.get("meta") or {}).get("last_page", 1):
            return out
        page += 1


def base(name):
    """'Agricium (Ore)', 'Quantainium (Raw)', 'Raw Ice' -> one key for ore and refined metal."""
    n = re.sub(r"\s*\((ore|raw|r|gem|mineral|metal)\)", "", name or "", flags=re.I)
    n = re.sub(r"^raw\s+|\s+ore$", "", n.strip(), flags=re.I)
    return n.strip().lower()


def title(name):
    n = re.sub(r"\s*\((ore|raw|r|gem|mineral|metal)\)", "", name or "", flags=re.I)
    return re.sub(r"^raw\s+|\s+ore$", "", n.strip(), flags=re.I).strip()


def num(x, default=None):
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


def build_prices(get):
    comm = {c["id"]: c for c in uex("commodities", get)}
    terms, prices = {}, {}
    for t in uex("terminals", get):
        place = next((t.get(k) for k in ("city_name", "space_station_name", "outpost_name", "moon_name", "planet_name", "orbit_name") if t.get(k)), "")
        if t.get("is_available_live") in (0, "0"):
            continue
        terms[t["id"]] = {"n": t.get("displayname") or t.get("nickname") or t["name"], "s": t.get("star_system_name") or "",
                          "p": t.get("planet_name") or t.get("orbit_name") or "", "l": place, "r": int(t.get("is_refinery") or 0)}

    def slot(cid):
        c = comm.get(cid)
        if not c:
            return None, None
        raw = bool(c.get("is_raw"))
        e = prices.setdefault(base(c["name"]), {"name": title(c["name"]), "raw": [], "ref": [], "yield": [], "kind": c.get("kind"),
                                                "volatile": 0, "illegal": 0})
        e["volatile"] |= int(c.get("is_volatile_qt") or 0) | int(c.get("is_volatile_time") or 0)
        e["illegal"] |= int(c.get("is_illegal") or 0)
        return e, raw

    for r in uex("commodities_raw_prices_all", get):
        e, _ = slot(r["id_commodity"])
        if e and r["id_terminal"] in terms and num(r.get("price_sell"), 0) > 0:
            e["raw"].append([r["id_terminal"], round(r["price_sell"]), r.get("date_modified") or 0])
    seen = set()
    for r in uex("commodities_prices_all", get):
        e, raw = slot(r["id_commodity"])
        if e and r["id_terminal"] in terms and num(r.get("price_sell"), 0) > 0:
            key = (r["id_commodity"], r["id_terminal"], r["price_sell"])
            if key in seen:
                continue
            seen.add(key)
            # hand gems are 'raw' and have no refined form: they are sold as they are
            c = comm[r["id_commodity"]]
            where = "raw" if raw and c.get("id_parent") else "ref"
            e[where].append([r["id_terminal"], round(r["price_sell"]), r.get("date_modified") or 0, round(num(r.get("scu_sell"), 0) or 0)])
    for r in uex("refineries_yields", get):
        e, _ = slot(r["id_commodity"])
        if e and r["id_terminal"] in terms:
            e["yield"].append([r["id_terminal"], r["value"]])
    for e in prices.values():  # prices from many patches ago and the 1 aUEC stubs only mislead
        new = [x for x in e["raw"] if x[1] > 2 and x[2] > time.time() - OLD * 86400]
        e["raw"] = new or [x for x in e["raw"] if x[1] > 2]
        e["raw"].sort(key=lambda p: -p[1]); e["ref"].sort(key=lambda p: -p[1]); e["yield"].sort(key=lambda p: -p[1])
    if len(terms) < 30 or sum(bool(e["ref"]) for e in prices.values()) < 20:
        raise RuntimeError("UEX returned too little data")
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "refining.json"), encoding="utf-8") as f:
        known = json.load(f)["methods"]
    methods = []
    for m in uex("refineries_methods", get):  # est: base yield %, minutes per SCU, aUEC per SCU
        est = next((v for k, v in known.items() if k.split()[0].lower() == m["name"].split()[0].lower()), None)
        methods.append({"n": m["name"], "y": m.get("rating_yield"), "c": m.get("rating_cost"), "s": m.get("rating_speed"), "est": est})
    return {"terminals": terms, "prices": prices, "methods": methods}


def reports(get, now):
    """What players sent to SC Trade Tools in the last 30 days."""
    since, rows, page = (now - timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ"), [], 0
    while True:
        d = get(f"{SCTT}?{urllib.parse.urlencode({'page': page, 'submitedAtOrAfter': since})}")
        rows += d["content"]
        page += 1
        if page >= min((d.get("page") or {}).get("totalPages", 1), 150):
            return rows


def compare(rows, terms, table, key_of, now):
    """Compares prices with the reports and keeps the newer ones.
    Reports are not filtered at the source, so a number far from the rest counts only when a second report says the same.
    table: {key: [[terminal, price, time, SCU], ...]}; key_of(report) -> key. A row gets two more fields, state and the other price:
    1 both sources agree, 2 taken from SC Trade Tools, 3 SC Trade Tools differs but is older or unconfirmed."""
    flat = lambda n: re.sub(r"[^a-z0-9]", "", (n or "").lower())
    at = {}
    for i in {r[0] for lst in table.values() for r in lst}:
        for n in {flat(re.sub(r"\(.*?\)", "", terms[i][w]) if cut else terms[i][w]) for w in "ln" for cut in (0, 1)} - {""}:
            at.setdefault(n, []).append(i)
    found, unknown = {}, set()
    for r in rows:
        key, price = key_of(r), num(r.get("price"), 0) or 0
        if key not in table or price <= 0:
            continue
        path = [x.strip() for x in (r.get("location") or "").split(">")]
        system = flat(re.sub(r" system$", "", path[0], flags=re.I))
        ids = at.get(flat(path[-1]).replace("sheperd", "shepherd"), [])
        if len(path) > 1:
            ids = [i for i in ids if flat(terms[i]["s"]) == system]
        if not ids or len({terms[i]["s"] for i in ids}) > 1:  # a gateway has the same name on both sides
            unknown.add(r.get("location"))
            continue
        spot = next((x[0] for x in table[key] if x[0] in ids), ids[0])
        ts = int(datetime.fromisoformat(r["timestamp"].replace("Z", "+00:00")).timestamp())
        if ts <= now.timestamp() + 3600:
            stock = round(num(r.get("quantity"), 0) or 0) if r["transaction"] == "SELLS" else None  # where the player sells it is the shop's own stock, not its demand
            found.setdefault((key, spot), []).append((ts, round(price), r.get("batchId"), stock))
    near = lambda a, b, part: abs(a - b) <= part * max(a, b)
    middle = {k: statistics.median(x[1] for x in v) for k, v in table.items() if v}
    count = {"same": 0, "newer": 0, "differs": 0, "added": 0, "refused": 0}
    for (key, spot), seen in found.items():
        seen.sort(key=lambda x: x[:2], reverse=True)
        mid, mine = middle.get(key), next((x for x in table[key] if x[0] == spot), None)
        sure = lambda x: len({y[2] for y in seen if near(x[1], y[1], .1)}) > 1
        good = [x for x in seen if (.4 * mid <= x[1] <= 2.5 * mid if mid else sure(x))]
        if not good:
            count["refused"] += 1
            continue
        ts, price, _, scu = good[0]
        if not mine:
            all_ = [x[1] for x in table[key]] or [price]
            if not min(all_) / 1.15 <= price <= 1.15 * max(all_) and not sure(good[0]):
                count["refused"] += 1
                continue
            table[key].append([spot, price, ts, scu or 0, 2, None])
            count["added"] += 1
            continue
        mine += [0] * (4 - len(mine))
        if near(price, mine[1], .1):
            old = mine[1]
            if ts > mine[2]:
                mine[1:4] = [price, ts, mine[3] if scu is None else scu]
            mine += [1, old if old != mine[1] else None]
            count["same"] += 1
        elif ts > mine[2] and (near(price, mine[1], .35) or sure(good[0])):
            mine[1:] = [price, ts, mine[3] if scu is None else scu, 2, mine[1]]
            count["newer"] += 1
        else:
            mine += [3, price]
            count["differs"] += 1
    print("SC Trade Tools:", len(rows), "reports,", count, "unknown places:", sorted(x for x in unknown if x))
    if not found:
        raise RuntimeError("SC Trade Tools returned nothing usable")
    return count


def cross_check(prices, get, now=None):
    """The selling prices of ores."""
    now = now or datetime.now(timezone.utc)
    rows, goods = reports(get, now), prices["prices"]
    table = {(k, w): e[w] for k, e in goods.items() for w in ("raw", "ref")}

    def key_of(r):  # BUYS: the shop buys, the player sells
        k = base(r.get("commodity"))
        if r.get("transaction") != "BUYS" or k not in goods:
            return None
        return k, "raw" if re.search(r"\((ore|raw|r)\)|^raw ", r["commodity"], re.I) and goods[k]["raw"] else "ref"
    count = compare(rows, prices["terminals"], table, key_of, now)
    for lst in table.values():
        lst.sort(key=lambda p: -p[1])
    return count


SYSTEMS = {"Stanton": 68, "Pyro": 64, "Nyx": 55}


def build_trade(get, now=None, ships=None):
    """Everything for hauling: what is sold where and for how much, distances, jump points, cargo ships."""
    now = now or datetime.now(timezone.utc)
    goods, comm = {}, {}
    for c in uex("commodities", get):
        if c.get("is_raw") and c.get("id_parent"):  # raw ore belongs to mining
            continue
        comm[c["id"]] = c["name"]
        goods[c["name"]] = {"k": c.get("kind") or "", "x": int(c.get("is_illegal") or 0), "v": int(c.get("is_volatile_qt") or 0) | int(c.get("is_volatile_time") or 0) | int(c.get("is_explosive") or 0)}
    terms = {}
    for t in uex("terminals", get):
        if t.get("type") != "commodity" or t.get("is_available_live") in (0, "0") or t.get("star_system_name") not in SYSTEMS:
            continue
        kind = "city" if t.get("city_name") else "station" if t.get("space_station_name") else "outpost"
        terms[t["id"]] = {"n": t.get("displayname") or t.get("nickname") or t["name"], "s": t["star_system_name"], "p": t.get("planet_name") or t.get("orbit_name") or "", "o": t.get("id_orbit"), "on": t.get("orbit_name") or "",
                          "m": t.get("moon_name") or "", "l": t.get("city_name") or t.get("space_station_name") or t.get("outpost_name") or t.get("displayname") or t["name"], "k": kind,
                          "sh": (t.get("name") or "").split(" - ")[0], "a": int(t.get("is_auto_load") or 0), "d": int(t.get("has_loading_dock") or 0), "b": int(t.get("max_container_size") or 0) or 32}
    table, state, usual = {}, {}, {}
    for r in sorted(uex("commodities_prices_all", get), key=lambda r: -(r.get("date_modified") or 0)):  # the newest line of a shop wins
        name = comm.get(r["id_commodity"])
        if not name or r["id_terminal"] not in terms:
            continue
        for w, price, qty, st in (("buy", r.get("price_buy"), r.get("scu_buy"), r.get("status_buy")), ("sell", r.get("price_sell"), r.get("scu_sell"), r.get("status_sell"))):
            key = (name.lower(), w)
            if num(price, 0) and (key, r["id_terminal"]) not in state:
                state[key, r["id_terminal"]] = st or 0
                if w == "buy":  # the usual stock, and the smallest and the biggest crate this good is sold in there
                    box = [int(x) for x in re.findall(r"\d+", str(r.get("container_sizes") or ""))] or [0]
                    usual[r["id_terminal"], name.lower()] = [round(num(r.get("scu_buy_avg"), 0) or 0), min(box), max(box)]
                table.setdefault(key, []).append([r["id_terminal"], round(num(price)), r.get("date_modified") or 0, round(num(qty, 0) or 0)])
    if len(table) < 40 or len(terms) < 40:
        raise RuntimeError("UEX returned too little trade data")
    found = None
    try:
        found = compare(reports(get, now), terms, table, lambda r: (r.get("commodity", "").lower(), {"BUYS": "sell", "SELLS": "buy"}.get(r.get("transaction"))), now)
    except Exception as e:
        print("FAILED trade check", repr(e), file=sys.stderr)
    deck = None
    try:  # the 30-day market report of SC CargoDeck, CC BY 4.0: UEX history plus the site's own terminal scans
        for c in get("https://sccargodeck.com/api/market-report.json")["commodities"]:
            deck = deck or 0
            g = next((g for n, g in goods.items() if n.lower() == c["commodity"].lower()), None)
            if g is not None:
                g["m"] = [c.get("medianBuy"), c.get("medianSell"), c.get("changePct"), c.get("volatilityPct"), c.get("playerScans")]
                deck += 1
    except Exception as e:
        print("FAILED market report", repr(e), file=sys.stderr)
    out = {}
    for name, g in goods.items():
        rows = {w: [r[:4] + [state.get(((name.lower(), w), r[0]), 0)] + (r[4:] if len(r) > 4 else []) for r in table.get((name.lower(), w), [])] for w in ("buy", "sell")}
        rows["buy"] = [r + [0, None][len(r) - 5:] * (len(r) < 7) + usual.get((r[0], name.lower()), [0, 0, 0]) for r in rows["buy"]]
        if rows["buy"] or rows["sell"]:
            out[name] = {**g, **rows}
    used = {r[0] for g in out.values() for w in ("buy", "sell") for r in g[w]}
    terms = {i: t for i, t in terms.items() if i in used}
    for t in terms.values():  # the name of the shop matters only where a place has several
        if sum((x["l"], x["s"]) == (t["l"], t["s"]) for x in terms.values()) < 2 or t["sh"] == t["l"]:
            t["sh"] = ""
    jumps = [[j["id_orbit_origin"], j["star_system_origin_name"], j["id_orbit_destination"], j["star_system_destination_name"]] for j in uex("jump_points", get)]
    orbits, dist = {t["o"] for t in terms.values()} | {j[0] for j in jumps}, {}
    for sid in SYSTEMS.values():
        for d in uex(f"orbits_distances?id_star_system={sid}", get):
            a, b, far = d["id_orbit_origin"], d["id_orbit_destination"], num(d.get("distance"), 0) or 0
            if a in orbits and b in orbits and far > 0:
                dist[f"{min(a, b)}-{max(a, b)}"] = round(far, 1)
    drive, known = {}, ships
    try:
        craft = wiki_all("vehicles", get, **{"page[size]": 50})
    except Exception as e:  # the Wiki only gives the speed of the ships: without it the last list of ships serves, the prices must not wait
        if not known:
            raise
        craft = []
        print("Wiki is off, the ships stay as they were:", repr(e), file=sys.stderr)
    for v in craft:
        q = v.get("quantum") or {}
        name = re.sub(r"^misc ", "", (v.get("name") or "").lower())  # UEX leaves the maker out
        drive.setdefault(name, None)
        if num(q.get("quantum_speed"), 0):
            drive[name] = [round(q["quantum_speed"] / 1e9, 3), round(num(q.get("quantum_spool_time"), 0) or 0)]
    ships = []
    for v in uex("vehicles", get):
        if (num(v.get("scu"), 0) or 0) < 1 or not v.get("is_spaceship") or v.get("is_concept") or v.get("is_addon") or v.get("is_mining") or re.search(r"Edition|Best In Show|Emerald|Renegade|Vindicator|Module", v["name"]):
            continue
        name = re.sub(r"^misc ", "", v["name"].lower())
        name = {"600i explorer": "600i", "retaliator bomber": "retaliator"}.get(name, name)
        if name in drive and not drive[name]:  # no quantum drive: such a craft cannot haul between places
            continue
        q = drive.get(name) or {"S": [.19, 5], "M": [.28, 7]}.get(v.get("pad_type"), [.53, 9])
        boxes = [int(x) for x in re.findall(r"\d+", str(v.get("container_sizes") or ""))]
        ships.append({"n": v["name"], "f": v.get("company_name") or "", "scu": round(num(v["scu"])), "b": max(boxes) if boxes else 32, "d": int(v.get("is_loading_dock") or 0), "q": q[0], "sp": q[1], "g": int(name not in drive)})
    if not craft:
        ships = known
    if len(ships) < 20 or not dist:
        raise RuntimeError("no ships or distances")
    return {"terms": terms, "goods": out, "dist": dist, "jumps": jumps, "ships": sorted(ships, key=lambda x: x["n"]), "found": found, "deck": deck}


def signatures(get, old, ores, places):
    """Signatures stand only on the pages of places, and some of those pages fail at times. What cannot be read keeps its last known number."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "extra.json"), encoding="utf-8") as f:
        known = {tuple(k.split("~")) if "~" in k else (k, "Ship Mining"): v for k, v in json.load(f)["signatures"].items()}
    known.update({(r["k"], r["m"]): r["sig"] for r in old.get("rocks") or [] if r.get("sig")})
    version, fresh, tried = None, {}, 0
    for uid in places:
        if tried >= 40 or (version and set(known) <= set(fresh)):
            break
        tried += 1
        try:
            d = get(f"{WIKI}locations/{uid}?include=resources")["data"]
        except (urllib.error.HTTPError, KeyError):
            continue
        version = version or d.get("version")
        for g in d.get("resources") or []:
            for r in g.get("resources") or []:
                if g.get("resource_kind") == "mineable" and r.get("signature"):
                    fresh[base(r.get("name")), g.get("mining_type")] = r["signature"]
    return {**known, **fresh}, version or old.get("version")


def build_mining(get, old=None):
    ores, loc_ids, uids = {}, {}, []
    for c in wiki_all("commodities", get, **{"filter[kind]": "mineable", "page[size]": 20}):
        k = base(c["name"])
        if not k:
            continue
        o = {"k": k, "name": title(c["name"]), "tier": c.get("tier"), "sig": c.get("signature"), "inst": c.get("instability"),
             "res": c.get("resistance"), "density": c.get("density_g_per_cc"), "methods": c.get("methods") or [],
             "systems": [s.replace(" System", "") for s in c.get("systems") or []]}
        if k not in ores or len(o["methods"]) > len(ores[k]["methods"]):
            ores[k] = o
        if c.get("locations"):
            uids.append(c["uuid"])
        for l in c.get("locations") or []:
            loc_ids[l["uuid"]] = l
    if len(ores) < 15 or len(loc_ids) < 30:
        raise RuntimeError("Wiki returned too few ores")
    # every ore's own page lists its rocks place by place, with composition and quality
    old, rocks, index, found = old or {}, [], {}, {}
    sigs, version = signatures(get, old, ores, loc_ids)
    for c in uids:
        for l in get(f"{WIKI}commodities/{c}")["data"].get("locations") or []:
            loc_ids[l["uuid"]] = l
            for r in l.get("resources") or []:
                if r.get("resource_kind") != "mineable":
                    continue
                g, k = r.get("group_name") or "", base(r.get("label"))
                m = "FPS Mining" if "FPS" in g else "Vehicle Mining" if "Vehicle" in g else "Ship Mining"
                parts = {}
                for x in r.get("materials") or []:
                    parts.setdefault((base(x["name"]), x.get("quality_min"), x.get("quality_max"), x.get("min_percentage"), x.get("max_percentage"), x.get("quality_stddev")),
                                     [base(x["name"]), title(x["name"]), x.get("min_percentage"), x.get("max_percentage"), x.get("quality_min"),
                                      x.get("quality_max"), x.get("instability"), x.get("resistance"),
                                      x.get("quality_mean"), x.get("quality_stddev"), x.get("quality_quantized_values") or None])
                cl = r.get("clustering") or {}
                rock = {"n": title(r.get("label")), "k": k, "tier": (ores.get(k) or {}).get("tier"), "sig": sigs.get((k, m)),
                        "cl": [cl.get("min_size"), cl.get("max_size")] if cl else None, "m": m, "parts": list(parts.values())}
                key = json.dumps(rock, sort_keys=True)
                if key not in index:
                    index[key] = len(rocks); rocks.append(rock)
                place = found.setdefault(l["uuid"], {}).setdefault(m, {"p": None, "r": {}})
                place["p"] = max(place["p"] or 0, r.get("group_probability_percent") or l.get("group_probability_percent") or 0) or None
                share = r.get("relative_probability_max_percent")
                if place["r"].get(index[key]) is None or (share or 0) > place["r"][index[key]]:
                    place["r"][index[key]] = share
    order, locs = ["Ship Mining", "Vehicle Mining", "FPS Mining"], []
    for uid, groups in found.items():
        l = loc_ids[uid]
        locs.append({"id": uid, "n": l.get("name") or l.get("display_name"), "s": (l.get("system") or "").replace(" System", ""), "t": l.get("type"), "p": l.get("parent_name"),
                     "g": [{"m": m, "p": groups[m]["p"], "r": [[i, s] for i, s in groups[m]["r"].items()]} for m in order if m in groups]})
    if len(locs) < 20:
        raise RuntimeError("Wiki returned too few locations")
    add_places(ores, rocks, locs)
    return {"ores": list(ores.values()), "rocks": rocks, "locations": sorted(locs, key=lambda x: (x["s"], x["n"] or "")), "version": version}


KIND = {"Ship Mining": "Ship", "Vehicle Mining": "Ground Vehicle", "FPS Mining": "FPS"}


def add_places(ores, rocks, locs):
    """Fills the gaps of the API from extra.json: places it does not have and the ores found only there."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "extra.json"), encoding="utf-8") as f:
        extra = json.load(f)
    flat = lambda n: re.sub(r"[^a-z0-9]", "", (n or "").lower())
    known, placed, home = {flat(l["n"]) for l in locs}, {rocks[i]["k"] for l in locs for g in l["g"] for i, _ in g["r"]}, {}
    for l in sorted(locs, key=lambda l: ["Nyx", "Stanton"].index(l["s"]) if l["s"] in ("Nyx", "Stanton") else 2):
        for g in l["g"]:
            for i, _ in g["r"]:
                home.setdefault((rocks[i]["k"], g["m"]), i)  # the same kind of rock, Nyx first: it shares its numbers with Stanton

    def rock(k, m):
        if (k, m) not in home:
            o = ores[k]
            home[k, m] = len(rocks)
            # every hand and ROC gem in the game files rolls its quality the same way; only the steps differ
            rocks.append({"n": o["name"], "k": k, "tier": o["tier"], "sig": 4000 if m == "Vehicle Mining" else o["sig"], "cl": None, "m": m,
                          "parts": [[k, o["name"], 50, 100, 201, 1000, o["inst"], o["res"], 201, 298, extra["steps"].get(k)]]})
        return home[k, m]
    for p in extra["places"]:
        if flat(p["n"]) in known or p.get("unless") in placed or any(k not in ores for g in p["g"] for k, _ in g["r"]):
            continue
        groups = [{"m": g["m"], "p": None, **({"z": g["z"]} if "z" in g else {}), "r": [[rock(k, g["m"]), s] for k, s in g["r"]]} for g in p["g"]]
        locs.append({"id": "x-" + flat(p["n"]), "n": p["n"], "s": p["s"], "t": p["t"], "p": p["p"], "note": p["note"], "g": groups})
        for g in p["g"]:
            for k, _ in g["r"]:
                o = ores[k]
                if not any(KIND[g["m"]] == x for x in o["methods"]):
                    o["methods"] = [*o["methods"], KIND[g["m"]]]
                if p["s"] not in o["systems"]:
                    o["systems"] = sorted([*o["systems"], p["s"]])


def effects(x):
    """The source has used both {'resistance': -30} and [{'name': 'resistance', 'value': -30}]."""
    m = x.get("modifier_map") or x.get("modifiers") or {}
    if isinstance(m, list):
        m = {e["name"]: e.get("value") for e in m}
    out = {k: num(v) for k, v in m.items() if num(v) not in (None, 0)}
    out.pop("all_charge_rates", None)  # only mirrors the inert filter with the opposite sign
    if "inert_materials" in out:  # every filter removes inert material, whatever sign the source uses
        out["inert_materials"] = -abs(out["inert_materials"])
    return out


def powers(it, mm):
    """A module's power bonus goes either to breaking or to extraction; only the item text says which."""
    p, text = mm.get("power_modifier") or 0, json.dumps([it.get("description_data"), it.get("description")], ensure_ascii=False)
    if not p:
        return 0, 0
    if "Extraction Laser Power" in text:
        return 0, p
    if "Mining Laser Power" in text:
        return p, 0
    print("unclear power bonus, left out:", it.get("name"), p, file=sys.stderr)
    return 0, 0


def item_name(n):
    return re.sub(r"\s*(Mining Laser|Module)?\s*(\(\d+\))?$", "", n or "").strip()


def shop_index(get):
    """Shops by item id and by name, straight from UEX."""
    terms = {t["id"]: t for t in uex("terminals", get)}
    out = {}
    for r in uex("items_prices_all", get):
        if num(r.get("price_buy"), 0) > 0:
            t = terms.get(r["id_terminal"]) or {}
            row = [t.get("displayname") or r.get("terminal_name"), t.get("star_system_name") or "", round(num(r["price_buy"]))]
            for key in {r.get("item_uuid"), item_name(r.get("item_name")).lower()} - {None, ""}:
                out.setdefault(key, []).append(row)
    return {k: sorted(v, key=lambda x: x[2]) for k, v in out.items()}


def build_gear(get):
    lasers, mods, version = {}, {}, None
    index = shop_index(get)
    shops = lambda it: index.get(it.get("uuid")) or index.get(item_name(it["name"]).lower()) or []
    for it in wiki_all("items", get, **{"filter[type]": "WeaponMining", "page[size]": 25}):
        ml, cls = it.get("mining_laser") or {}, it.get("class_name") or ""
        version = version or it.get("version")
        pw = ml.get("laser_power") or {}
        if not pw.get("max") or re.search(r"test|mpuv|template", cls, re.I):
            continue
        name = item_name(it["name"])
        if "_" in name:  # no proper name in the source yet
            name = "Hyūn" if "hyun" in name.lower() else name.replace("_", " ")
        lasers.setdefault(name, {"n": name, "size": it.get("size"), "min": pw.get("min"), "max": pw["max"], "ext": ml.get("extraction_throughput"),
                                 "opt": ml.get("optimal_range"), "rng": ml.get("maximum_range"), "slots": ml.get("module_slots") or 0,
                                 "mod": effects(ml), "shops": shops(it)})
    for kind, flt in (("module", {"filter[type]": "MiningModifier"}), ("gadget", {"filter[classification]": "Mining.Gadget"})):
        for it in wiki_all("items", get, **flt, **{"page[size]": 25}):
            mm = it.get("mining_modifier") or {}
            if not (effects(mm) or mm.get("power_modifier")) or re.search(r"test|template", it.get("class_name") or "", re.I):
                continue
            name = item_name(it["name"])
            is_gadget = "Gadget" in (it.get("classification") or "") or mm.get("item_type") == "Gadget"
            mods.setdefault(("gadget" if is_gadget else "module", name),
                            {"n": name, "active": mm.get("type") == "Active", "uses": mm.get("charges"), "sec": mm.get("duration"),
                             "power": powers(it, mm)[0], "ext": powers(it, mm)[1], "mod": effects(mm), "shops": shops(it)})
    if len(lasers) < 6 or len(mods) < 10 or not any(l["mod"].get("resistance") for l in lasers.values()):
        raise RuntimeError("Wiki returned too little equipment")
    return {"lasers": sorted(lasers.values(), key=lambda x: (x["size"] or 0, x["n"])),
            "modules": sorted((v for (k, _), v in mods.items() if k == "module"), key=lambda x: x["n"]),
            "gadgets": sorted((v for (k, _), v in mods.items() if k == "gadget"), key=lambda x: x["n"]), "version": version}


def main(get=fetch, out=OUT, auto=False):
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        with open(out, encoding="utf-8") as f:
            db = json.load(f)
    except (OSError, ValueError):
        db = {}
    db.setdefault("sources", {})
    ok, kept, ask = 0, {}, get

    def get(url):  # trade and mining ask for some of the same lists: once is enough
        if url not in kept:
            kept[url] = ask(url)
        return json.loads(json.dumps(kept[url]))
    for key, fn in (("prices", build_prices), ("mining", lambda g: build_mining(g, db.get("mining"))), ("gear", build_gear), ("trade", lambda g: build_trade(g, ships=(db.get("trade") or {}).get("ships")))):
        if auto and key in ("mining", "gear") and not old_enough(db["sources"].get(key), now):
            continue
        try:
            data = fn(get)
            if key == "prices":
                try:  # the second source only improves the first: without it the prices still come
                    whole = json.loads(json.dumps(data))
                    whole["terminals"] = {int(k): v for k, v in whole["terminals"].items()}
                    found = cross_check(whole, get)
                    data = whole
                    db["sources"]["check"] = {"ok": True, "at": now, "version": None, "found": found}
                except Exception as e:
                    db["sources"]["check"] = {**db["sources"].get("check", {}), "ok": False, "error": f"{type(e).__name__}: {e}"[:200]}
                    print("FAILED check", repr(e), file=sys.stderr)
            db[key] = data
            db["sources"][key] = {"ok": True, "at": now, "version": data.get("version")}
            ok += 1
            print("OK", key)
        except Exception as e:  # keep the last good copy
            old = db["sources"].get(key, {})
            db["sources"][key] = {**old, "ok": False, "error": f"{type(e).__name__}: {e}"[:200]}
            print("FAILED", key, repr(e), file=sys.stderr)
    try:
        db["game"] = uex("game_versions", get).get("live")
        db["sources"].get("prices", {})["version"] = db["game"]
    except Exception as e:
        print("FAILED game version", repr(e), file=sys.stderr)
    with open(os.path.join(ROOT, "scripts", "ships.json"), encoding="utf-8") as f:
        db["ships"] = json.load(f)
    db["checked"] = now
    if ok:
        db["updated"] = now
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out + ".tmp", "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(out + ".tmp", out)
    return 0 if ok else 1


def old_enough(source, now, hours=6):
    """Rocks and gear change with game patches, not by the hour: they are asked for again after six hours, a failed one at the next run."""
    return not source or not source.get("ok") or not source.get("at") or datetime.fromisoformat(now) - datetime.fromisoformat(source["at"]) > timedelta(hours=hours)


if __name__ == "__main__":
    sys.exit(main(auto="--auto" in sys.argv))
