"""Smooth switches and buttons for the program window, and a dark title bar."""
import io, os


def _png(im):
    b = io.BytesIO(); im.save(b, "PNG")
    return b.getvalue()


def _rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def switch(scale, on):
    from PIL import Image, ImageDraw
    w, h, k = int(42 * scale), int(24 * scale), 4
    im = Image.new("RGBA", (w * k, h * k)); d = ImageDraw.Draw(im); r = h * k
    d.rounded_rectangle((0, 0, w * k - 1, r - 1), r // 2, fill=_rgb("#2edfc8" if on else "#58636b"))
    m = int(3 * scale * k); x = w * k - r + m if on else m
    d.ellipse((x, m, x + r - 2 * m, r - m), fill=(255, 255, 255))
    return _png(im.resize((w, h), Image.LANCZOS))


def plate(w, h, top, bottom, behind):
    """A rounded button with a soft top-to-bottom shade."""
    from PIL import Image, ImageDraw
    w, h, k, a, b = int(w), int(h), 4, _rgb(top), _rgb(bottom)
    shade = Image.new("RGB", (1, h)); shade.putdata([tuple(int(p + (q - p) * y / max(1, h - 1)) for p, q in zip(a, b)) for y in range(h)])
    mask = Image.new("L", (w * k, h * k)); ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * k - 1, h * k - 1), min(h * k // 2, 16 * k), fill=255)
    out = Image.new("RGB", (w, h), _rgb(behind)); out.paste(shade.resize((w, h)), (0, 0), mask.resize((w, h), Image.LANCZOS))
    return _png(out)


def dark_title(root):
    if os.name != "nt":
        return
    try:
        import ctypes
        root.update_idletasks()
        yes = ctypes.c_int(1)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(ctypes.windll.user32.GetParent(root.winfo_id()), 20, ctypes.byref(yes), 4)
    except Exception:
        pass


def stripes(w, h):
    """Yellow and black, like the tape around a work site."""
    from PIL import Image, ImageDraw
    w, h, k = int(w), int(h), 4
    im = Image.new("RGB", (w * k, h * k), _rgb("#ffb020")); d = ImageDraw.Draw(im); s = h * k
    for x in range(-2 * s, w * k + s, 3 * s):
        d.polygon([(x, s), (x + s, 0), (x + 2.5 * s, 0), (x + 1.5 * s, s)], fill=_rgb("#151617"))
    return _png(im.resize((w, h), Image.LANCZOS))
