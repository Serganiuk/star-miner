"""Light into picture: bloom, exposure, film curve."""
import numpy as np, cv2

def lum(c): return c @ np.array([.2126, .7152, .0722], np.float32)

def finish(raw, w, h, out_w, key=.17, sat=1.08, alpha=False, air=False, tint=(1, 1, 1)):
    a = np.nan_to_num(np.fromfile(raw, np.float32).reshape(h, w, -1)); c = np.maximum(a[..., :3], 0)
    # single hot dots left by the light paths
    m = np.stack([cv2.medianBlur(c[..., i], 3) for i in range(3)], -1); hot = lum(c) > 3.2 * lum(m) + .06
    if not alpha: hot &= lum(m) > .012  # stars stay
    c = np.where(hot[..., None], m, c)
    L = lum(c); vis = L[L > 1e-4]; ex = key / max(1e-4, float(np.exp(np.mean(np.log(np.clip(vis, 4e-3, 8))))))
    hi = float(np.percentile(L, 95)) + 1e-4
    c = c * (1.15 if alpha else ex * 1.5 if air else min(ex, 6.0, 1.0 / hi))
    c = c * np.array(tint, np.float32)
    b = np.clip(c, 0, 14); br = np.maximum(b - 1.0, 0); glow = sum(cv2.GaussianBlur(br, (0, 0), s * w / 1000) * k for s, k in ((2.2, .22), (8, .12), (30, .07))); c = c + glow
    M1 = np.array([[.59719, .35458, .04823], [.076, .90834, .01566], [.0284, .13383, .83777]], np.float32); M2 = np.array([[1.60475, -.53108, -.07367], [-.10208, 1.10813, -.00605], [-.00327, -.07276, 1.07602]], np.float32)
    x = c @ M1.T; x = (x * (x + .0245786) - .000090537) / (x * (.983729 * x + .432951) + .238081); x = np.clip(x @ M2.T, 0, 1)
    if air: sat = 1.28
    g = lum(x)[..., None]; x = np.clip(g + (x - g) * sat, 0, 1); x = np.where(x <= .0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-6), 1 / 2.4) - .055)
    if not alpha:
        yy, xx = np.mgrid[0:h, 0:w]; r = ((xx / w - .5) ** 2 + (yy / h - .5) ** 2) * 2; x = x * (1 - .28 * r[..., None] ** 1.2)
    A = a[..., 9:10] if alpha and a.shape[-1] > 9 else None
    if A is not None: x = np.concatenate([x, np.clip(A, 0, 1)], -1)
    x = cv2.resize(x.astype(np.float32), (out_w, round(h * out_w / w)), interpolation=cv2.INTER_AREA)
    if not alpha:
        s = cv2.GaussianBlur(x, (0, 0), .8); x = x + (x - s) * .35; x = x + np.random.default_rng(1).normal(0, .006, x.shape[:2])[..., None]
    return (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)
