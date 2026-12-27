"""Replaces the program with the newest official build when the person presses the button."""
import hashlib, json, os, shutil, subprocess, sys, time, urllib.request, zipfile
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
    rq = urllib.request.Request(base(site_url) + "app.json", headers={"Cache-Control": "no-cache"})
    with urllib.request.urlopen(rq, timeout=15) as r:
        v = json.load(r)
    return {"build": int(v["build"]), "sha256": str(v["sha256"]).lower(), "size": int(v["size"]), "runtime": int(v["runtime"])}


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
    with urllib.request.urlopen(base(site_url) + "app.zip", timeout=30) as r, open(target, "wb") as f:
        while True:
            b = r.read(131072)
            if not b:
                break
            f.write(b); h.update(b); n += len(b); progress(min(99, n * 100 // max(1, v["size"])))
    if n != v["size"] or h.hexdigest() != v["sha256"]:
        os.remove(target)
        raise ValueError("download does not match")
    return v


def swap(app, archive):
    """Unpacks next to the app folder, then the two folders change places. Python itself is never touched."""
    new, old = app + ".new", app + ".old"
    for d in (new, old):
        shutil.rmtree(d, ignore_errors=True)
    with zipfile.ZipFile(archive) as z:
        root = os.path.realpath(new)
        for n in z.namelist():
            if not os.path.realpath(os.path.join(new, n)).startswith(root + os.sep):
                raise RuntimeError("unsafe path in the archive")
        z.extractall(new)
    if not os.path.isfile(os.path.join(new, "helper.py")):
        raise RuntimeError("the archive is not the app")
    os.rename(app, old)
    try:
        os.rename(new, app)
    except OSError:
        os.rename(old, app)
        raise


def run(site_url, app, runtime, quit_program):
    """In a thread: download, check, swap, start the new one, leave."""
    state.update(busy=True, text="0%")
    pack = app + ".zip"
    try:
        if newest(site_url)["runtime"] != runtime:
            return state.update(busy=False, text="full")  # needs newer libraries: the whole program once more
        os.chdir(os.path.dirname(app))
        fetch(site_url, pack, lambda p: state.update(text=f"{p}%"))
        swap(app, pack)
        state["text"] = "restart"
        subprocess.Popen([sys.executable, "-s", "-E", os.path.join(app, "helper.py"), "--updated"], close_fds=True, cwd=os.path.dirname(app))
        quit_program()
    except ValueError:
        state.update(busy=False, text="again")
    except Exception as e:
        state.update(busy=False, text="failed", why=str(e)[:80])


def tidy(app):
    shutil.rmtree(app + ".old", ignore_errors=True)
    if os.path.exists(app + ".zip"):
        os.remove(app + ".zip")
