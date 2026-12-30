"""Draws every picture of a place (site/img/s-*.webp) and of a container (site/img/c-*.webp).
Own models and own path tracer (draw.cpp), nothing is taken from the game.  python3 draw.py [name ...]"""
import os, subprocess, sys, tempfile
from PIL import Image
import post
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', '..', 'site', 'img')
PLACES = ['lag-stanton', 'lag-pyro', 'lag-nyx', 'gate', 'aster', 'city-area18', 'city-lorville', 'city-newbabbage', 'city-orison'] + ['orbit-' + x for x in 'hurston microtech arccorp crusader pyro other'.split()] + [f'{k}-{g}' for k in 'mine lab scrap farm shack'.split() for g in 'ice sand grey red'.split()]
CRATES = ['crate-' + x for x in 'metal mineral gas halogen fuel food medical drug vice scrap waste agri bio ammo tech other'.split()]
LOOK = {'city-orison': dict(tint=(1.16, .97, .86), key=.2), 'city-area18': dict(tint=(1.06, .98, .98), key=.105), 'city-newbabbage': dict(tint=(.96, 1, 1.07)), 'city-lorville': dict(tint=(1.1, .99, .88))}

HERO = {'hero': (1760, 762, 1760), 'hero-tall': (1000, 1000, 1000)}  # the opening, for wide and for narrow screens

def main(names):
    tmp = tempfile.mkdtemp(); exe, raw = os.path.join(tmp, 'pt'), os.path.join(tmp, 'raw')
    subprocess.run(['g++', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-std=c++17', os.path.join(HERE, 'draw.cpp'), '-o', exe], check=True)
    for n in names or CRATES + PLACES + list(HERO):
        if n in HERO:
            w, h, out = HERO[n]
            subprocess.run([exe, n, str(w), str(h), '110', raw], check=True, stderr=subprocess.DEVNULL)
            Image.fromarray(post.finish(raw, w, h, out)).save(os.path.join(OUT, n.replace('hero', 'opening-2') + '.webp'), quality=84, method=6); print(n, flush=True); continue
        crate = n.startswith('crate-'); w, h, spp = (640, 600, 260) if crate else (1056, 704, 70 if n == 'city-orison' else 130 if n.startswith(('lag', 'orbit', 'gate', 'aster', 'city')) else 48)
        subprocess.run([exe, n, str(w), str(h), str(spp), raw], check=True, stderr=subprocess.DEVNULL)
        if crate: im = Image.fromarray(post.finish(raw, w, h, 320, alpha=True), 'RGBA')
        else: im = Image.fromarray(post.finish(raw, w, h, 792, air=not n.startswith(('lag', 'orbit', 'gate', 'aster')), **LOOK.get(n, {})))
        im.save(os.path.join(OUT, ('c-' + n[6:] if crate else 's-' + n) + '.webp'), quality=84 if crate else 80, method=6); print(n, flush=True)

if __name__ == '__main__': main(sys.argv[1:])
