"""Replaces the program with the newest official build when the person presses the button."""
import hashlib, json, os, subprocess, sys, time, urllib.request
from urllib.parse import urlsplit

state = {"text": "", "new": 0, "busy": False}


def base(site_url):
    """Only this project's own release page (a local address is accepted for the build check)."""
    test = os.environ.get("STAR_MINER_UPDATE_TEST", "")
    if test.startswith("http://127.0.0.1:"):
        return test
    u = urlsplit(site_url)
    return f"https://github.com/{u.netloc.split('.')[0]}{u.path.rstrip('/')}/releases/download/helper/"


def newest(site_url):
    rq = urllib.request.Request(base(site_url) + "version.json", headers={"Cache-Control": "no-cache"})
    with urllib.request.urlopen(rq, timeout=15) as r:
        v = json.load(r)
    return {"build": int(v["build"]), "sha256": str(v["sha256"]).lower(), "size": int(v["size"])}


def watch(site_url, build):
    while True:
        check(site_url, build)
        time.sleep(180)


def check(site_url, build):
    if state["busy"]:
        return
    try:
        n = newest(site_url)["build"]
        state["new"] = n if n > build else 0
        state["text"] = "" if state["new"] else "latest"
    except Exception:
        state["text"] = "offline"


def fetch(site_url, target, progress=lambda p: None):
    """Downloads to target; raises unless the file is complete and matches the published fingerprint."""
    v = newest(site_url)
    h, n = hashlib.sha256(), 0
    with urllib.request.urlopen(base(site_url) + "StarMinerHelper.exe", timeout=30) as r, open(target, "wb") as f:
        while True:
            b = r.read(262144)
            if not b:
                break
            f.write(b); h.update(b); n += len(b); progress(min(99, n * 100 // max(1, v["size"])))
    if n != v["size"] or h.hexdigest() != v["sha256"]:
        os.remove(target)
        raise ValueError("download does not match")
    return v


def swap(exe, new):
    """Windows lets a running program be renamed, so the new file takes over the old name and the shortcut keeps working."""
    old = exe + ".old"
    if os.path.exists(old):
        os.remove(old)
    os.rename(exe, old)
    try:
        os.rename(new, exe)
    except OSError:
        os.rename(old, exe)
        raise


def run(site_url, quit_program):
    """In a thread: download, check, swap, start the new one, leave."""
    exe = sys.executable
    state.update(busy=True, text="0%")
    try:
        if not getattr(sys, "frozen", False):
            raise RuntimeError("not a built program")
        fetch(site_url, exe + ".new", lambda p: state.update(text=f"{p}%"))
        swap(exe, exe + ".new")
        state["text"] = "restart"
        env = {**os.environ, "PYINSTALLER_RESET_ENVIRONMENT": "1"}
        env.pop("STAR_MINER_UPDATE_TEST", None)
        subprocess.Popen([exe, "--updated"], env=env, close_fds=True, cwd=os.path.dirname(exe))
        quit_program()
    except ValueError:
        state.update(busy=False, text="again")
    except Exception as e:
        state.update(busy=False, text="failed", why=str(e)[:80])


def tidy():
    for tail in (".old", ".new"):
        for _ in range(20):
            try:
                if os.path.exists(sys.executable + tail):
                    os.remove(sys.executable + tail)
                break
            except OSError:
                time.sleep(0.5)
