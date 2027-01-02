#!/usr/bin/env python3
"""SC Helper (once Star Miner): reads Star Citizen's official local telemetry (5.0+)
and hands it to the web app. It never looks at the screen. Read-only: it never sends actions to the game."""
import gzip
import hashlib, hmac, ipaddress, json, mimetypes, os, secrets, socket, sys, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from urllib.parse import parse_qs, urlsplit

import ledger, updater

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = "SC Помічник"
RUNTIME = 1  # raise when the program needs other libraries than the ones in the python folder
CFG = os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~"), "StarMinerHelper.json")
PORT = 8787
try:
    with open(os.path.join(HERE, "build.txt"), encoding="utf-8") as _f:
        BUILD = int(_f.read())
except (OSError, ValueError):
    BUILD = 0
MINING = "ACTOR_OPERATOR_MODE_MINING"
# what the person can switch on and off in the window; the browser and the iPad follow at once
OPTIONS = (
    ("Робота програми", (("telemetry", "З'єднання з грою (телеметрія)"), ("lan", "Доступ для iPad і телефона"))),
    ("Майнінг: вкладка «Гра»", (("where", "Де я і мій корабель"), ("price", "Ціни"), ("sell", "Де продати"), ("crack", "Чи зламаю камінь"), ("advice", "Найкращий лазер і модулі"), ("fx", "Картинки й анімація"))),
    ("Майнінг: розділи", (("rocks", "Камені"), ("places", "Місця"), ("calc", "Розрахунок"), ("gear", "Техніка"), ("refinery", "Refinery: де переробити"), ("history", "Історія: скільки намайнив"))),
)
KEYS = [k for _, items in OPTIONS for k, _ in items]
WEB = "https://sc-help.vercel.app"  # the public page: only it may ask this PC for telemetry from a browser
live = {"helper": 1, "build": BUILD, "connected": False, "mining": False, "mode": None, "location": [], "vehicle": None, "vclass": None, "gear": [], "note": "starting", "at": 0,
        "mined": 0, "runs": 0, "volatile": None, "fits": {},
        "place": None, "fly": None, "uec": None, "show": {k: True for k in KEYS}, "lang": None}


def has(msg, name):
    f = msg.DESCRIPTOR.fields_by_name.get(name)
    if f is None:
        return False
    return msg.HasField(name) if f.has_presence else True


def child(msg, type_name):
    """The set sub-message of this type, whatever its field is called."""
    for f, v in msg.ListFields():
        if f.message_type is not None and f.message_type.name == type_name and not hasattr(v, "add"):
            return v
    return None


def texts(msg):
    """Every text inside a message: used to find the names of the fitted mining lasers."""
    out = []
    for f, v in msg.ListFields():
        for x in (v if hasattr(v, "add") or isinstance(v, (list, tuple)) or type(v).__name__.startswith("Repeated") else [v]):
            if isinstance(x, str):
                out.append(x)
            elif hasattr(x, "ListFields"):
                out += texts(x)
    return out


def read_frame(m):
    out = {"mode": None, "mining": False, "location": [], "vehicle": None, "vclass": None, "gear": [], "fly": None, "uec": None}
    actor = child(m, "ActorFrame")
    st = child(actor, "ActorState") if actor is not None else None
    if st is not None:
        if has(st, "operator_mode"):
            f = st.DESCRIPTOR.fields_by_name["operator_mode"]
            v = f.enum_type.values_by_number.get(st.operator_mode)
            out["mode"] = v.name.replace("ACTOR_OPERATOR_MODE_", "") if v else None
            out["mining"] = bool(v and v.name == MINING)
        if has(st, "uec_balance") and st.uec_balance > 0:
            out["uec"] = st.uec_balance
        if has(st, "location"):
            out["location"] = [x.display_name for x in st.location.hierarchy if x.display_name]
    veh = child(m, "VehicleFrame")
    vs = child(veh, "VehicleState") if veh is not None else None
    if vs is not None:
        out["vclass"] = getattr(vs, "class_name", "") or None  # the shown name can be translated or special, this one never is
        out["vehicle"] = vs.name or out["vclass"]
        q = child(vs, "VehicleQuantumTravel")
        if q is not None and has(q, "destination") and q.state in (3, 4) and q.destination.display_name:  # aligning, travelling
            out["going"] = (q.state, q.destination.display_name)
            out["fly"] = {"s": q.state, "to": q.destination.display_name, "eta": round(q.eta_seconds) if has(q, "eta_seconds") else None}
    guns = child(m, "WeaponsFrame")
    if guns is not None:
        out["gear"] = texts(guns)[:40]
    return out


class Place:
    """In open space the game names only the star system. Where the ship jumped last is the place then."""
    def __init__(self, path):
        self.path, self.name, self.system = path, None, None
        try:
            with open(path, encoding="utf-8") as f:
                self.name, self.system = json.load(f)
        except (OSError, ValueError, TypeError):
            pass

    def now(self, frame):
        going, where = frame.pop("going", None), frame["location"]
        old = (self.name, self.system)
        if going and going[0] == 4:
            self.name, self.system = going[1], None
        elif where:
            if self.name and self.system is None:
                self.system = where[0]  # arrived
            if len(where) > 1 or self.system != where[0]:
                self.name = self.system = None
        if old != (self.name, self.system) and (self.system or not self.name):
            try:
                with open(self.path, "w", encoding="utf-8") as f:
                    json.dump([self.name, self.system], f)
            except OSError:
                pass
        return {**frame, "place": self.name}


def load_stream():
    from google.protobuf import descriptor_pb2, descriptor_pool, message_factory
    fds = descriptor_pb2.FileDescriptorSet()
    with open(os.path.join(HERE, "telemetry.binpb"), "rb") as f:
        fds.ParseFromString(f.read())
    pool = descriptor_pool.DescriptorPool()
    for fd in fds.file:
        pool.Add(fd)
    meth = pool.FindServiceByName("sc.game.telemetry.v1.GameTelemetryService").methods_by_name["TelemetryStream"]
    return message_factory.GetMessageClass(meth.input_type), message_factory.GetMessageClass(meth.output_type)


def telemetry(cfg):
    import grpc
    Req, Resp = load_stream()
    place = Place(os.path.join(os.path.dirname(CFG), "StarMinerPlace.json"))
    while True:
        if not cfg.get("pass") or not live["show"]["telemetry"]:
            live.update(connected=False, mining=False, location=[], vehicle=None, vclass=None, gear=[], fly=None, uec=None, note="NO_PASS" if not cfg.get("pass") else "OFF")
            time.sleep(1)
            continue
        try:
            with grpc.insecure_channel("127.0.0.1:2942") as ch:
                call = ch.unary_stream("/sc.game.telemetry.v1.GameTelemetryService/TelemetryStream",
                                       request_serializer=Req.SerializeToString, response_deserializer=lambda b: b)
                last = 0
                for raw in call(Req(), metadata=(("authorization", "Bearer " + cfg["pass"]),)):
                    if not live["show"]["telemetry"]:
                        call.cancel()
                        break
                    if time.time() - last < .15:  # 20 frames a second come in: only the newest state matters, so nothing queues up
                        continue
                    last = time.time()
                    live.update(place.now(read_frame(Resp.FromString(raw))), connected=True, note="ok", at=int(last))
            live.update(connected=False, mining=False, fly=None, note="ENDED")  # the game closed the stream
        except grpc.RpcError as e:
            code = e.code().name
            live.update(connected=False, mining=False, fly=None, note=code)
            if code in ("UNAUTHENTICATED", "RESOURCE_EXHAUSTED"):
                live["bad_pass"] = True
                cfg["pass"] = ""  # never repeat a wrong passphrase: the window asks for a new one
                save(cfg)
                live["note"] = code
                time.sleep(3)
                continue
        except Exception as e:
            live.update(connected=False, mining=False, fly=None, note=type(e).__name__)
        time.sleep(5)


book = ledger.Ledger(os.path.join(os.path.dirname(CFG), "StarMinerHistory.json"))
trips = ledger.Trips(os.path.join(os.path.dirname(CFG), "StarMinerTrips.json"))
COVER = os.path.join(os.path.dirname(CFG), "StarMinerCover.jpg")  # the player's own picture for the opening, only on this PC
fixes = ledger.Fixes(os.path.join(os.path.dirname(CFG), "StarMinerPrices.json"))
fuse = ledger.Fuse()


def keep_time():
    while True:
        if live["connected"]:
            try:
                book.playing()
                live["mined"] = book.rev
            except OSError:
                pass
        fuse.tick()
        live["volatile"] = fuse.state
        time.sleep(5)


def save(cfg):
    with open(CFG, "w", encoding="utf-8") as f:
        json.dump(cfg, f)


front = {"asked": 0, "done": 0}  # another start asks for the window; the window answers


def cover():
    return int(os.path.getmtime(COVER) * 1000) if os.path.exists(COVER) else 0


live["cover"] = cover()


class Web(BaseHTTPRequestHandler):

    protocol_version = "HTTP/1.1"  # one connection stays open: quicker answers over Wi-Fi
    timeout = 60
    site_url, cache, key, seen = "", (0, b""), "", 0

    def log_message(self, *a):
        pass

    def allowed_host(self):
        h = (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]")
        if h == "localhost":
            return True
        try:
            return ipaddress.ip_address(h).is_private
        except ValueError:
            return False

    def may_enter(self):
        """This PC always may. Other devices need the key from the QR code."""
        if ipaddress.ip_address(self.client_address[0]).is_loopback:
            return True
        if not live["show"]["lan"]:
            return False
        c = SimpleCookie(self.headers.get("Cookie") or "").get("star_miner")
        given = (parse_qs(urlsplit(self.path).query).get("k") or [c.value if c else ""])[0]
        return hmac.compare_digest(given.encode(), self.key.encode())

    def setup(self):
        super().setup()
        self.connection.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)

    def reply(self, code, body=b"", ctype="application/json", keep="no-store", tag=""):
        packed = len(body) > 2000 and not ctype.startswith("image/") and "gzip" in (self.headers.get("Accept-Encoding") or "")
        if packed:
            body = gzip.compress(body, 5)
        self.send_response(code)
        origin = self.headers.get("Origin")
        u = urlsplit(self.site_url)
        if origin and origin in (f"{u.scheme}://{u.netloc}", WEB):
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Private-Network", "true")
            self.send_header("Vary", "Origin")
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", keep)
        if tag:
            self.send_header("ETag", tag)
        if packed:
            self.send_header("Content-Encoding", "gzip")
        if code == 200 and "k=" in urlsplit(self.path).query:
            self.send_header("Set-Cookie", f"star_miner={self.key}; Max-Age=31536000; HttpOnly; SameSite=Lax; Path=/")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.reply(204 if self.allowed_host() else 403)

    @classmethod
    def database(cls):
        """Never waits for the internet: the newest copy at hand, at once."""
        if not Web.cache[1]:
            with open(os.path.join(HERE, "site", "data", "db.json"), "rb") as f:
                return f.read()
        return Web.cache[1]

    @classmethod
    def refresh(cls):
        while True:
            u = urlsplit(cls.site_url)  # the site first, then the same file straight from the repository
            for url in (cls.site_url + "data/db.json", f"https://raw.githubusercontent.com/{u.netloc.split('.')[0]}{u.path.rstrip('/')}/main/site/data/db.json"):
                try:
                    with urllib.request.urlopen(url, timeout=15) as r:
                        body = r.read()
                    if json.loads(body).get("mining"):
                        Web.cache = (time.time(), body)
                        live["web"] = url.startswith(cls.site_url)  # the page itself is on the internet: its link can be shared
                        break
                except Exception:
                    continue
            time.sleep(600)

    def do_POST(self):
        """The buttons on the iPad: mined, undo, countdown off. Only pages served from here may press them."""
        same = urlsplit(self.headers.get("Origin") or "").netloc == self.headers.get("Host")
        path = urlsplit(self.path).path
        self.close_connection = True
        if not self.allowed_host() or not self.may_enter() or not same or path not in ("/mined", "/undo", "/fuse", "/run", "/fix", "/cover"):
            return self.reply(403)
        if path == "/fuse":
            fuse.state = live["volatile"] = None
            return self.reply(200, b"{}")
        try:
            if path == "/cover":  # a JPEG made by the page; an empty body brings the usual picture back
                size = int(self.headers.get("Content-Length") or 0)
                if not 0 <= size <= 6_000_000:
                    return self.reply(400)
                body = self.rfile.read(size)
                if body and not (body[:3] == b"\xff\xd8\xff" and body[-2:] == b"\xff\xd9"):
                    return self.reply(400)
                if body:
                    with open(COVER + ".tmp", "wb") as f:
                        f.write(body)
                    os.replace(COVER + ".tmp", COVER)
                elif os.path.exists(COVER):
                    os.remove(COVER)
                live["cover"] = cover()
                return self.reply(200, b'{"ok": true}')
            if path == "/fix":
                size = int(self.headers.get("Content-Length") or 0)
                ok = fixes.do(json.loads(self.rfile.read(size)) if 0 < size < 2000 else {})
                live["fixes"] = fixes.rev
                return self.reply(200, json.dumps({"ok": ok}).encode())
            if path == "/run":
                size = int(self.headers.get("Content-Length") or 0)
                got = json.loads(self.rfile.read(size)) if 0 < size < 5000 else {}
                ok = trips.do(got)
                live["runs"] = trips.rev
                return self.reply(200, json.dumps({"ok": ok}).encode())
            if path == "/mined":
                size = int(self.headers.get("Content-Length") or 0)
                got = json.loads(self.rfile.read(size)) if 0 < size < 5000 else {}
                ores = {str(k): round(float(v), 2) for k, v in got["ores"].items()}
                if not 0 < len(ores) <= 12 or not all(0 < v <= 5000 and 1 < len(k) < 40 and k.replace(" ", "").replace("(", "").replace(")", "").isalnum() for k, v in ores.items()):
                    return self.reply(400)
                ok = book.add(ores, str(got["id"])[:40])
                if ok:
                    fuse.hold(ores)
                    live["volatile"] = fuse.state
            else:
                ok = book.undo()
        except (ValueError, KeyError, TypeError, AttributeError):
            return self.reply(400)
        except OSError:
            return self.reply(500)
        live["mined"] = book.rev
        self.reply(200, json.dumps({"ok": ok}).encode())

    def do_GET(self):
        if not self.allowed_host():
            return self.reply(403)
        icon = urlsplit(self.path).path in ("/icon-192.png", "/icon-512.png", "/icon.svg")  # iOS asks for these without the key
        if not icon and not self.may_enter():
            return self.reply(403, "Відскануй QR-код у вікні SC Помічника на ПК.".encode(), "text/plain; charset=utf-8")
        path = urlsplit(self.path).path
        if path == "/live":
            if not ipaddress.ip_address(self.client_address[0]).is_loopback:
                Web.seen = time.time()
            return self.reply(200, json.dumps({**live, "now": time.time()}, ensure_ascii=False).encode())
        if path in ("/show", "/quit"):  # only another start of this program on this PC sends the header
            if not ipaddress.ip_address(self.client_address[0]).is_loopback or self.headers.get("X-Star-Miner") != "1":
                return self.reply(403)
            if path == "/quit":
                self.reply(200, b'{"ok": true}')
                os._exit(0)
            front["asked"] = time.time()
            for _ in range(25):
                if front["done"] >= front["asked"]:
                    return self.reply(200, b'{"ok": true}')
                time.sleep(0.1)
            return self.reply(200, b'{"ok": false}')
        if path == "/data/db.json":
            return self.reply(200, self.database())
        if path == "/history.json":
            with book.lock:
                body = json.dumps({"sessions": book.data["sessions"], "gap": ledger.GAP}).encode()
            return self.reply(200, body)
        if path == "/cover.jpg":
            try:
                with open(COVER, "rb") as f:
                    return self.reply(200, f.read(), "image/jpeg")
            except OSError:
                return self.reply(404)
        if path == "/fixes.json":
            with fixes.lock:
                body = json.dumps(fixes.all, ensure_ascii=False).encode()
            return self.reply(200, body)
        if path == "/runs.json":
            with trips.lock:
                body = json.dumps({"runs": trips.runs}, ensure_ascii=False).encode()
            return self.reply(200, body)
        root = os.path.realpath(os.path.join(HERE, "site"))
        full = os.path.realpath(os.path.join(root, path.lstrip("/") or "index.html"))
        if not full.startswith(root + os.sep) or not os.path.isfile(full):
            return self.reply(404)
        with open(full, "rb") as f:
            body = f.read()
            if path == "/manifest.webmanifest":  # the Home Screen icon keeps the key
                body = json.dumps({**json.loads(body), "start_url": f"./?k={self.key}"}).encode()
            kind = mimetypes.guess_type(full)[0] or "application/octet-stream"
            if not path.startswith(("/img/", "/icon")):
                return self.reply(200, body, kind)
            tag = f'"{hashlib.md5(body).hexdigest()}"'  # the device keeps the picture but asks each time whether it is still the same one
            same = self.headers.get("If-None-Match") == tag
            self.reply(304 if same else 200, b"" if same else body, kind, "private, no-cache", tag)


def lan_ip():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 53))  # sends nothing: only asks Windows which network is in use
            return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


def selftest():
    """Used while building: checks that the finished program has everything it needs."""
    import look
    return 0 if look.switch(1, True) and load_stream() else 1


def set_option(cfg, key, value):
    live["show"] = {**live["show"], key: bool(value)}
    cfg["show"] = live["show"]
    save(cfg)


def set_lang(cfg, value):
    live["lang"] = cfg["lang"] = value
    save(cfg)


def support_url():
    """The donation page. No button is shown until site/support.json has an https address."""
    try:
        with open(os.path.join(HERE, "site", "support.json"), encoding="utf-8") as f:
            u = json.load(f).get("url") or ""
        return u if u.startswith("https://") else ""
    except (OSError, ValueError, AttributeError):
        return ""


def window(cfg, address):
    """The control panel: connection on the left, everything that can be switched on the right."""
    import tkinter as tk, webbrowser
    import qrcode, look
    BG, CARD, FG, DIM, ORE, GOOD, BAD, SEL = "#161a1d", "#293035", "#f7f9fa", "#c6ced4", "#ffb83d", "#4fe0a0", "#ff8490", "#394349"
    root = tk.Tk(); big = max(1.0, root.winfo_fpixels("1i") / 96)
    root.title(NAME); root.configure(bg=BG, padx=22, pady=20); root.resizable(False, False); root.geometry("+40+8")
    pic = lambda png: tk.PhotoImage(data=png)
    root.pics = pics = {"on": pic(look.switch(big, True)), "off": pic(look.switch(big, False)), "main": pic(look.plate(330 * big, 52 * big, "#77f4e3", "#26d9c1", BG)),
                        "quiet": pic(look.plate(330 * big, 38 * big, SEL, SEL, BG)), "new": pic(look.plate(330 * big, 38 * big, "#6df0b4", "#33c98a", BG)), "tape": pic(look.stripes(330 * big, 10 * big)), "small": pic(look.plate(230 * big, 36 * big, SEL, SEL, CARD))}
    left, right = tk.Frame(root, bg=BG), tk.Frame(root, bg=CARD, padx=24, pady=18)
    left.pack(side="left", anchor="n"); right.pack(side="left", anchor="n", padx=(26, 0), fill="y")
    text = lambda t, size=11, fg=FG, parent=left: tk.Label(parent, text=t, bg=parent.cget("bg"), fg=fg, font=("Segoe UI", size), justify="left", wraplength=int(330 * big))
    head = tk.Frame(left, bg=BG); head.pack(anchor="w")
    try:
        logo = tk.PhotoImage(file=os.path.join(HERE, "site", "icon-192.png")); small = logo.subsample(3)
        root.iconphoto(True, logo)
        if os.name == "nt":
            root.iconbitmap(default=os.path.join(HERE, "star-miner.ico"))
        root.logo = (logo, small)  # keep them alive
        tk.Label(head, image=small, bg=BG).pack(side="left", padx=(0, 10))
    except tk.TclError:
        pass
    text(NAME, 20, FG, head).pack(side="left")
    tk.Button(left, text="Відкрити в браузері", image=pics["main"], compound="center", bg=BG, fg="#08332d", activebackground=BG, relief="flat", bd=0, highlightthickness=0, cursor="hand2", font=("Segoe UI Semibold", 14),
              command=lambda: webbrowser.open(f"http://localhost:{PORT}/")).pack(fill="x", pady=(8, 12))
    upd = tk.Button(left, image=pics["quiet"], compound="center", bg=BG, fg=DIM, activebackground=BG, activeforeground=FG, relief="flat", bd=0, highlightthickness=0, cursor="hand2", font=("Segoe UI", 11))
    upd.pack(fill="x", pady=(0, 10))

    def press():
        if updater.state["busy"]:
            return
        job = (lambda: updater.run(Web.site_url, HERE, RUNTIME, lambda: os._exit(0))) if updater.state["new"] else (lambda: updater.check(Web.site_url, BUILD))
        threading.Thread(target=job, daemon=True).start()
    upd.config(command=press)
    tk.Label(left, image=pics["tape"], bg=BG, bd=0).pack(anchor="w", pady=(0, 10))
    lights = [text("") for _ in range(2)]
    for l in lights:
        l.pack(anchor="w")
    box = tk.Frame(left, bg=BG)
    text("Один раз встав passphrase з гри:\nOptions > Comms, FOIP, VR & Head Tracking.\nТам само постав Game Telemetry = Yes.", 10, DIM, box).pack(anchor="w", pady=(10, 4))
    entry = tk.Entry(box, show="•", width=32, font=("Segoe UI", 11)); entry.pack(side="left")

    def accept(*_):
        if entry.get().strip():
            cfg["pass"] = entry.get().strip(); live["bad_pass"] = False; save(cfg); entry.delete(0, "end"); live["note"] = "connecting"
    entry.bind("<Return>", accept)
    tk.Button(box, text="OK", command=accept).pack(side="left", padx=6)
    qr = tk.Frame(left, bg=BG); qr.pack(anchor="w", pady=(12, 0))
    text("iPad або телефон: наведи камеру на код.\nПристрій має бути в тому ж Wi-Fi.", 10, DIM, qr).pack(anchor="w", pady=(0, 6))
    q = qrcode.QRCode(border=3); q.add_data(address); q.make(); m = q.get_matrix(); px = max(4, int(220 * big) // len(m))
    cv = tk.Canvas(qr, width=px * len(m), height=px * len(m), bg="white", highlightthickness=0); cv.pack(anchor="w")
    for y, line in enumerate(m):
        for x, on in enumerate(line):
            if on:
                cv.create_rectangle(x * px, y * px, (x + 1) * px, (y + 1) * px, fill="black", width=0)

    text("Що показувати", 14, FG, right).pack(anchor="w")
    keep = []  # Tk forgets variables that nothing holds
    cols = tk.Frame(right, bg=CARD); cols.pack(anchor="w")
    halves = [tk.Frame(cols, bg=CARD), tk.Frame(cols, bg=CARD)]
    halves[0].pack(side="left", anchor="n"); halves[1].pack(side="left", anchor="n", padx=(28, 0))
    for n, (head, items) in enumerate(OPTIONS):
        side = halves[1 if n == 1 else 0]  # two columns, so the window fits a small screen
        text(head, 11, ORE, side).pack(anchor="w", pady=(10, 2))
        for key, label in items:
            v = tk.BooleanVar(value=live["show"][key]); keep.append(v)
            tk.Checkbutton(side, text="  " + label, variable=v, command=lambda k=key, v=v: set_option(cfg, k, v.get()), image=pics["off"], selectimage=pics["on"], indicatoron=False, compound="left", bg=CARD, fg=FG, selectcolor=CARD, offrelief="flat", overrelief="flat", relief="flat",
                           activebackground=CARD, activeforeground=FG, font=("Segoe UI", 11), anchor="w", highlightthickness=0, bd=0, cursor="hand2").pack(anchor="w", pady=2)
    text("Мова в браузері", 11, ORE, halves[0]).pack(anchor="w", pady=(10, 2))
    row = tk.Frame(halves[0], bg=CARD); row.pack(anchor="w")
    lang = tk.StringVar(value=live["lang"] or "uk"); keep.append(lang)
    for code, label in (("uk", "Українська"), ("en", "English")):
        tk.Radiobutton(row, text=label, value=code, variable=lang, command=lambda: set_lang(cfg, lang.get()), bg=CARD, fg=FG, selectcolor=SEL,
                       activebackground=CARD, activeforeground=FG, font=("Segoe UI", 11), highlightthickness=0, bd=0).pack(side="left", padx=(0, 12))

    foot = tk.Frame(halves[1], bg=CARD); foot.pack(anchor="w", pady=(26, 0))
    if support_url():
        tk.Button(foot, text="♥  Підтримати автора", bg=SEL, fg=ORE, activebackground=SEL, activeforeground=ORE, relief="flat", font=("Segoe UI", 11), padx=12, pady=6,
                  command=lambda: webbrowser.open(support_url())).pack(anchor="w", pady=(0, 10))
    text("© 2026 SC Helper. Усі права захищено.\nНеофіційна програма фанатів Star Citizen.", 9, DIM, foot).pack(anchor="w")

    look.dark_title(root)

    def raise_window():
        if front["asked"] > front["done"]:
            root.deiconify(); root.lift(); root.attributes("-topmost", True); root.after(400, lambda: root.attributes("-topmost", False)); root.focus_force()
            front["done"] = time.time()
        root.after(300, raise_window)
    raise_window()

    def add_shortcut():
        try:
            import shortcut
            cfg["shortcut"] = shortcut.place(HERE, None); save(cfg)
            short.config(text="Готово: ярлик на робочому столі")
        except Exception:
            short.config(text="Не вийшло створити ярлик")
    short = tk.Button(foot, text="Ярлик на робочий стіл", image=pics["small"], compound="center", bg=CARD, fg=FG, activebackground=CARD, activeforeground=FG, relief="flat", bd=0, highlightthickness=0, cursor="hand2", font=("Segoe UI", 10), command=add_shortcut)
    short.pack(anchor="w", pady=(0, 8))

    def tick():
        u = updater.state
        said = {"latest": f"Версія {BUILD}, найновіша", "offline": f"Версія {BUILD}. Перевірити оновлення", "restart": "Перезапускаю…",
                "again": "Не докачалося. Натисни ще раз", "failed": "Не вийшло оновити. Натисни ще раз", "full": "Потрібна повна нова версія з GitHub"}.get(u["text"], f"Завантажую {u['text']}" if u["busy"] else f"Версія {BUILD}")
        go = bool(u["new"]) and not u["busy"] and u["text"] not in ("again", "failed", "full")
        upd.config(text=f"Оновити до версії {u['new']}" if go else said, image=pics["new" if go else "quiet"], fg="#0c1f12" if go else DIM)
        on, pad = live["show"], time.time() - Web.seen < 6
        state = ((live["connected"], "З'єднання з грою вимкнено" if not on["telemetry"] else "Не та passphrase: скопіюй її з гри ще раз" if live.get("bad_pass") else "Гра підключена" if live["connected"] else "Чекаю на гру"),
                 (pad and on["lan"], "Доступ для iPad вимкнено" if not on["lan"] else "iPad або телефон на зв'язку" if pad else "iPad або телефон ще не підключено"))
        for l, (ok, t) in zip(lights, state):
            l.config(text="●  " + t, fg=GOOD if ok else BAD if t.startswith("Не ") else DIM)
        if cfg.get("pass"):
            box.pack_forget()
        elif not box.winfo_ismapped():
            box.pack(anchor="w", before=qr)
        if not on["lan"]:
            qr.pack_forget()
        elif not qr.winfo_ismapped():
            qr.pack(anchor="w", pady=(12, 0))
        root.after(700, tick)
    tick()
    root.mainloop()


def already_running():
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(f"http://127.0.0.1:{PORT}/live", timeout=2) as r:
            return json.load(r).get("helper") == 1
    except Exception:
        return False


def ask_running(what):
    """Talks to the copy that already runs: 'show' brings its window to the front, 'quit' ends it."""
    rq = urllib.request.Request(f"http://127.0.0.1:{PORT}/{what}", headers={"X-Star-Miner": "1"})
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(rq, timeout=3) as r:
            return json.load(r).get("ok") is True
    except Exception:
        return False


def second_start():
    """True when the running copy has shown its window. A copy without a living window is ended, so this one can take over."""
    if ask_running("show"):
        return True
    ask_running("quit")
    for _ in range(10):
        if not already_running():
            return False
        time.sleep(0.5)
    trouble("Попередня копія SC Помічника зависла. Перезавантаж комп'ютер і запусти ще раз.\n\nAn earlier copy of SC Helper is stuck. Restart the PC and start it again.")
    return True


class Server(ThreadingHTTPServer):
    allow_reuse_address = os.name != "nt"  # on Windows it would let two programs share one port
    daemon_threads = True


def trouble(text):
    import tkinter
    from tkinter import messagebox
    root = tkinter.Tk(); root.withdraw(); messagebox.showerror(NAME, text); root.destroy()


def main():
    if os.name == "nt":
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("SCHelper.StarMiner")  # its own icon on the taskbar
        ctypes.windll.shcore.SetProcessDpiAwareness(2)  # before any window: true pixels on scaled 2K and 4K screens
    if "--selftest" in sys.argv:
        import grpc, qrcode, tkinter  # noqa: F401 - must be in the package
        load_stream()
        sys.exit(selftest())
    mimetypes.add_type("text/javascript", ".js")
    mimetypes.add_type("application/manifest+json", ".webmanifest")
    try:
        with open(CFG, encoding="utf-8") as f:
            cfg = json.load(f)
    except (OSError, ValueError):
        cfg = {}
    cfg.setdefault("key", secrets.token_urlsafe(9))
    saved = cfg.get("show") if isinstance(cfg.get("show"), dict) else {}
    for old in ("shots", "by_hand"):  # left from the versions that read the screen
        cfg.pop(old, None)
    for old in ("StarMinerHold.json",):
        try:
            os.remove(os.path.join(os.path.dirname(CFG), old))
        except OSError:
            pass
    live["show"] = {k: bool(saved.get(k, True)) for k in KEYS}
    live["lang"] = cfg.get("lang") if cfg.get("lang") in ("uk", "en") else None
    live["fits"] = cfg.get("fits") if isinstance(cfg.get("fits"), dict) else {}
    if os.name == "nt":
        try:
            import shortcut
            cfg["shortcut"] = shortcut.place(HERE, cfg.get("shortcut"))
        except Exception:
            pass  # only a convenience
    save(cfg)
    Web.key = cfg["key"]
    with open(os.path.join(HERE, "site_url.txt"), encoding="utf-8") as f:
        Web.site_url = live["site"] = f.read().strip()
    if "--updated" in sys.argv:  # the old copy is just leaving
        for _ in range(40):
            if not already_running():
                break
            time.sleep(0.5)
        threading.Thread(target=updater.tidy, args=(HERE,), daemon=True).start()
    if already_running() and second_start():
        return
    try:
        srv = Server(("0.0.0.0", PORT), Web)
    except OSError:
        return trouble(f"Порт {PORT} зайнятий іншою програмою. Закрий її або перезавантаж комп'ютер і спробуй ще раз.")
    for target, args in ((telemetry, (cfg,)), (keep_time, ()), (srv.serve_forever, ()), (Web.refresh, ()), (updater.watch, (Web.site_url, BUILD))):
        threading.Thread(target=target, args=args, daemon=True).start()
    if "--update-now" in sys.argv:  # used by the build check
        updater.run(Web.site_url, HERE, RUNTIME, lambda: os._exit(0))
    window(cfg, f"http://{lan_ip()}:{PORT}/?k={cfg['key']}")
    os._exit(0)  # the window is closed: leave at once, whatever the game connection is doing


def start():
    try:
        main()
    except Exception:  # without a console nobody would see it
        import traceback
        note = traceback.format_exc()
        log = os.path.join(os.path.dirname(CFG), "StarMiner-error.txt")
        try:
            with open(log, "w", encoding="utf-8") as f:
                f.write(f"version {BUILD}\n{note}")
        except OSError:
            pass
        trouble(f"SC Помічник не запустився. Сфотографуй це вікно й надішли.\n\nВерсія {BUILD}\n{note[-700:]}")
        os._exit(1)


if __name__ == "__main__":
    start()
