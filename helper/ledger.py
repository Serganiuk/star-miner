"""What was mined, game by game. A session starts when the game starts and ends when it is closed.
Written by the button "mined" and kept only on this PC."""
import json, os, threading, time

GAP = 90  # seconds without the game: the next start is a new session


class Ledger:
    def __init__(self, path):
        self.path, self.lock, self.rev, self.saved = path, threading.Lock(), 0, 0
        try:
            with open(path, encoding="utf-8") as f:
                self.data = json.load(f)
        except (OSError, ValueError):
            self.data = {}
        if not isinstance(self.data, dict):
            self.data = {}
        self.data.setdefault("sessions", []); self.data.setdefault("last", {})

    def save(self):
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.data, f)
        os.replace(tmp, self.path)  # never half a file
        self.saved = time.time()

    def _session(self, now):
        s = self.data["sessions"]
        if not s or now - s[-1]["end"] > GAP:
            if s and not s[-1]["ores"]:
                s.pop()  # nothing was mined in that game
            s.append({"start": int(now), "end": int(now), "ores": {}})
            del s[:-300]
            self.rev += 1
        s[-1]["end"] = int(now)
        return s[-1]

    def playing(self, now=None):
        """Called every few seconds while the game runs."""
        now = now or time.time()
        with self.lock:
            n = len(self.data["sessions"]); first = self.data["sessions"][-1:] and self.data["sessions"][-1]["start"]
            s = self._session(now)
            if n != len(self.data["sessions"]) or s["start"] != first or now - self.saved > 30:
                self.save()

    def add(self, ores, key, now=None):
        """The button "mined": the player says that this rock is in the hold. key: the same press never counts twice."""
        now = now or time.time()
        with self.lock:
            s = self._session(now)
            log = s.setdefault("adds", [])
            if any(x["id"] == key for x in log):
                return False
            for k, v in ores.items():
                s["ores"][k] = round(s["ores"].get(k, 0) + v, 2)
            log.append({"id": key, "at": int(now), "ores": ores})
            self.rev += 1
            self.save()
            return True

    def undo(self, now=None):
        """Takes back the last press of this session."""
        now = now or time.time()
        with self.lock:
            s = self._session(now)
            if not s.get("adds"):
                return False
            for k, v in s["adds"].pop()["ores"].items():
                left = round(s["ores"].get(k, 0) - v, 2)
                if left > 0.005:
                    s["ores"][k] = left
                else:
                    s["ores"].pop(k, None)
            self.rev += 1
            self.save()
            return True


class Trips:
    """Hauling runs: started, sold, thrown away. Apart from mining, in a file of its own on this PC."""
    TEXT = ("good", "from", "to", "ship")

    def __init__(self, path):
        self.path, self.lock, self.rev = path, threading.Lock(), 0
        try:
            with open(path, encoding="utf-8") as f:
                self.runs = [r for r in json.load(f)["runs"] if isinstance(r, dict) and {"id", "start", "end", "cost", "got"} <= set(r)]
        except (OSError, ValueError, KeyError, TypeError):
            self.runs = []

    def do(self, m, now=None):
        """m: {'op': 'start' | 'sold' | 'drop', 'id': ...}. Raises ValueError, KeyError or TypeError on nonsense."""
        now, op, key = int(now or time.time()), m["op"], str(m["id"])[:40]
        number = lambda k: max(0, min(10 ** 12, round(float(m[k]))))
        with self.lock:
            runs = list(self.runs)
            if op == "start":
                if any(not r["end"] or r["id"] == key for r in runs):  # one run at a time; the same press never counts twice
                    return False
                runs.append({"id": key, **{k: str(m[k])[:80] for k in self.TEXT}, "scu": number("scu"), "cost": number("cost"), "plan": number("plan"), "start": now, "end": 0, "got": 0})
            elif op == "sold":
                r = next((r for r in runs if r["id"] == key and not r["end"]), None)
                if not r:
                    return False
                runs[runs.index(r)] = {**r, "end": now, "got": number("got")}
            elif op == "drop":
                runs = [r for r in runs if r["id"] != key]
            else:
                raise ValueError(op)
            tmp = self.path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump({"runs": runs[-3000:]}, f, ensure_ascii=False)
            os.replace(tmp, self.path)
            self.runs = runs[-3000:]
            self.rev += 1
            return True


class Fixes:
    """Prices the player saw at a terminal and typed in. key: 'good~terminal~buy' or 'good~terminal~sell'."""

    def __init__(self, path):
        self.path, self.lock, self.rev, self.all = path, threading.Lock(), 0, {}
        try:
            with open(path, encoding="utf-8") as f:
                self.all = {str(k): {"p": float(v["p"]), "q": v.get("q"), "at": int(v["at"])} for k, v in json.load(f).items()}
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            pass

    def do(self, m, now=None):
        """m: {'key': ..., 'p': price or None to take it back, 'q': SCU or None}. Raises ValueError, KeyError or TypeError on nonsense."""
        key = str(m["key"])
        name, spot, side = key.rsplit("~", 2)
        if not name or len(key) > 120 or not spot.isdigit() or side not in ("buy", "sell"):
            raise ValueError(key)
        new = None
        if m.get("p") is not None:
            p, q = float(m["p"]), m.get("q")
            q = None if q is None else int(float(q))
            if not 0 < p < 1e9 or (q is not None and not 0 <= q < 1e7):
                raise ValueError(key)
            new = {"p": p, "q": q, "at": int(now or time.time())}
        with self.lock:
            fixes = {k: v for k, v in self.all.items() if k != key}
            if new:
                fixes[key] = new
            fixes = dict(sorted(fixes.items(), key=lambda x: x[1]["at"])[-1000:])
            with open(self.path + ".tmp", "w", encoding="utf-8") as f:
                json.dump(fixes, f, ensure_ascii=False)
            os.replace(self.path + ".tmp", self.path)
            self.all = fixes
            self.rev += 1
            return True


class Fuse:
    """The countdown of volatile ore. Starts when Quantainium is written down as mined, with the shortest time players report."""
    ORES, CAUTIOUS = ("quantainium",), 15 * 60

    def __init__(self):
        self.state = None

    def hold(self, ores, now=None):
        now = now or time.time()
        k = next((k for k in self.ORES if ores.get(k)), None)
        if k and not self.state:  # the oldest rock in the hold goes off first
            self.state = {"k": k, "since": int(now), "until": int(now) + self.CAUTIOUS, "exact": False}
        return self.state

    def tick(self, now=None):
        """Ten minutes after the end there is nothing left to warn about."""
        if self.state and (now or time.time()) > self.state["until"] + 600:
            self.state = None
