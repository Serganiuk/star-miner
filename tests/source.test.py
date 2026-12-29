"""The source drops out and its empty 404 stays in the cache: the updater must ask past it, and only once."""
import io, os, sys, urllib.error
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import update
from unittest import mock

update.PAUSE, asked = 0, []


def answer(body):
    def fake(rq, timeout):
        asked.append(rq.full_url)
        if "fresh=" in rq.full_url and body == "back":
            return io.BytesIO(b'{"data": [1]}')
        raise urllib.error.HTTPError(rq.full_url, 404, "Not Found", {}, io.BytesIO(b"404 page not found\n" if body != "json" else b'{"message": "no"}'))
    return fake


for body, tries in (("back", 2), ("down", 2), ("json", 1)):
    asked.clear()
    with mock.patch("urllib.request.urlopen", answer(body)):
        try:
            got = update.fetch(update.WIKI + "commodities?a=1")
        except urllib.error.HTTPError:
            got = None
    assert len(asked) == tries and bool(got) == (body == "back"), (body, asked)
print("source OK")
