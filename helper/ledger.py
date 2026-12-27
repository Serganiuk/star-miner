"""What was mined, game by game. A session starts when the game starts and ends when it is closed.
Counted from the CARGO list on the mining screen and kept only on this PC."""
import json, os, re, threading, time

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

    def put(self, ship, cargo, now=None):
        """cargo: {'total': SCU, 'ores': {key: SCU}}. Only growth counts: selling, dropping cargo or changing the ship takes nothing away."""
        now = now or time.time()
        with self.lock:
            old, session = self.data["last"].get(ship or ""), self._session(now)
            if old == cargo:
                return False
            grown = {}
            if old:  # the very first look at a ship only shows what was already in the hold
                rise = cargo["total"] - old["total"]
                grown = {k: round(v - old["ores"].get(k, 0), 2) for k, v in cargo["ores"].items() if v - old["ores"].get(k, 0) > 0.015}
                if grown and sum(grown.values()) > rise + 0.15 + 0.1 * max(rise, 0):
                    if rise > -0.02:  # the hold did not grow that much: one of the numbers was misread
                        return False
                    grown = {}  # sold or emptied
            for k, v in grown.items():
                session["ores"][k] = round(session["ores"].get(k, 0) + v, 2)
            self.data["last"][ship or ""] = cargo
            self.rev += 1
            self.save()
            return bool(grown)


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


class Fuse:
    """The countdown of volatile ore. Starts when Quantainium shows up in the hold with the shortest time players report,
    and follows the game's own clock as soon as a running mm:ss countdown is read from the screen."""
    ORES, CAUTIOUS = ("quantainium",), 15 * 60

    def __init__(self):
        self.state, self.seen = None, []

    def hold(self, ores, now=None):
        now = now or time.time()
        k = next((k for k in self.ORES if ores.get(k)), None)
        if not k:
            self.state, self.seen = None, []
        elif not self.state:
            self.state = {"k": k, "since": int(now), "until": int(now) + self.CAUTIOUS, "exact": False}
        return self.state

    def clock(self, texts, now=None):
        now = now or time.time()
        if not self.state:
            return
        self.seen = [x for x in self.seen if now - x[1] < 40]
        for t in texts:
            m = re.fullmatch(r"(\d{1,2}):([0-5]\d)", t.strip("()[]<>| "))
            left = int(m[1]) * 60 + int(m[2]) if m else 0
            if not 0 < left <= 1800:
                continue
            if any(now - at >= 4 and abs((was - left) - (now - at)) <= 1.6 for was, at in self.seen):
                self.state = {**self.state, "until": int(now) + left, "exact": True}
            self.seen.append((left, now))
