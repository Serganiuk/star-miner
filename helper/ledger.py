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
