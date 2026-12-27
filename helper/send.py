"""Sends a snapshot to the person's own private GitHub repository, only after they pressed the snapshot button.
The access key is typed by the person in this program and kept encrypted by Windows for this user account."""
import base64, json, os, time, urllib.error, urllib.request

REPO = "star-miner-shots"


def _dpapi(data, protect):
    import ctypes
    from ctypes import wintypes

    class Blob(ctypes.Structure):
        _fields_ = [("n", wintypes.DWORD), ("p", ctypes.POINTER(ctypes.c_char))]
    buf = ctypes.create_string_buffer(data, len(data))
    a, b = Blob(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char))), Blob()
    f = ctypes.windll.crypt32.CryptProtectData if protect else ctypes.windll.crypt32.CryptUnprotectData
    if not f(ctypes.byref(a), None, None, None, None, 1, ctypes.byref(b)):
        raise OSError("Windows could not protect the key")
    out = ctypes.string_at(b.p, b.n)
    ctypes.windll.kernel32.LocalFree(b.p)
    return out


def lock(key):
    return base64.b64encode(_dpapi(key.encode(), True)).decode()


def unlock(text):
    return _dpapi(base64.b64decode(text), False).decode()


def api(key, path, body=None):
    rq = urllib.request.Request("https://api.github.com/" + path, method="PUT" if body else "GET", data=json.dumps(body).encode() if body else None,
                                headers={"Authorization": "Bearer " + key, "Accept": "application/vnd.github+json", "User-Agent": "StarMiner"})
    with urllib.request.urlopen(rq, timeout=30) as r:
        return json.load(r)


def check(key, owner):
    """'' when the repository is there, private and writable; otherwise what is wrong."""
    try:
        r = api(key, f"repos/{owner}/{REPO}")
    except urllib.error.HTTPError as e:
        return "Ключ не підходить" if e.code == 401 else f"Немає доступу до {REPO}: створи репозиторій і вибери його для ключа"
    except Exception:
        return "Немає зв'язку з GitHub"
    if not r.get("private"):
        return f"Репозиторій {REPO} публічний. Зроби його приватним"
    return "" if (r.get("permissions") or {}).get("push") else "Ключ не має права Contents: Read and write"


def snapshot(key, owner, picture, text):
    why = check(key, owner)  # each time: never into a public place
    if why:
        raise RuntimeError(why)
    name = time.strftime("%Y-%m-%d_%H-%M-%S")
    for ext, data in (("jpg", picture), ("txt", text.encode())):
        api(key, f"repos/{owner}/{REPO}/contents/{name}.{ext}", {"message": "Snapshot", "content": base64.b64encode(data).decode()})
