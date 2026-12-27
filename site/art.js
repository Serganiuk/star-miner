/* All pictures are drawn here by code: rocks, gems, planets, laser, radar. No image files. */
(function (g) {
  const COLORS = { quantainium:'#ffb52e', savrilium:'#ff6a3d', stileron:'#e0483c', riccite:'#ff7fb0', lindinium:'#b18cff', ouratite:'#c65cff', bexalite:'#4fe0a0', borase:'#6fb7ff', gold:'#ffd34d', taranite:'#3fd6c6', beryl:'#7be88a', agricium:'#5fd0e8', laranite:'#a77bff', tungsten:'#a9b8c4', titanium:'#cfd8dd', torite:'#e58a4a', aslarite:'#8fe0d0', hephaestanite:'#e07a5f', corundum:'#ff5f74', quartz:'#f2e9ff', copper:'#e88a55', tin:'#c9c2b0', iron:'#c76b4a', aluminum:'#d5dee4', silicon:'#8ea4c8', ice:'#bfeaff', hadanite:'#ff6fd0', janalite:'#ffe06a', dolivine:'#9ae05a', aphorite:'#c08bff', beradom:'#ff9d5c', feynmaline:'#5ce0ff', glacosite:'#8ff0ff', carinite:'#ff8a3d', 'carinite (pure)':'#ffa040', jaclium:'#7fffb0', saldynium:'#fff27a', sadaryx:'#ff5cc0' };
  const hash = s => { let h = 2166136261; for (const c of String(s)) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; };
  const rng = seed => () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const color = k => COLORS[k] || `#${[0, 8, 16].map(b => (110 + ((hash(k) >> b) & 127)).toString(16)).join('')}`;
  const norm = v => { const l = Math.hypot(...v) || 1; return v.map(x => x / l); }, dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const dir = r => { const z = r() * 2 - 1, a = r() * 6.283, s = Math.sqrt(1 - z * z); return [Math.cos(a) * s, Math.sin(a) * s, z]; };
  // a ball of triangles
  const ball = (() => {
    const p = (1 + Math.sqrt(5)) / 2; let v = [[-1, p, 0], [1, p, 0], [-1, -p, 0], [1, -p, 0], [0, -1, p], [0, 1, p], [0, -1, -p], [0, 1, -p], [p, 0, -1], [p, 0, 1], [-p, 0, -1], [-p, 0, 1]].map(norm);
    let f = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]];
    for (let n = 0; n < 2; n++) { const m = {}, mid = (a, b) => { const k = a < b ? a + '_' + b : b + '_' + a; return m[k] ?? (m[k] = v.push(norm(v[a].map((x, i) => (x + v[b][i]) / 2))) - 1); }; f = f.flatMap(([a, b, c]) => { const x = mid(a, b), y = mid(b, c), z = mid(c, a); return [[a, x, z], [b, y, x], [c, z, y], [x, y, z]]; }); }
    return { v, f };
  })();
  const STONE = [116, 112, 106];
  function face(a, b, c, col, glow) { let n = norm(cross(b.map((x, i) => x - a[i]), c.map((x, i) => x - a[i]))); const m = a.map((x, i) => (x + b[i] + c[i]) / 3); return { p: [a, b, c], n, m, col, glow }; }
  // parts: [{k, pct}] - coloured faces take up the same share of the surface as the ore takes in the rock
  function rock(seed, parts) {
    const r = rng(hash(seed)), cuts = Array.from({ length: 15 }, () => [dir(r), .74 + r() * .24]), bumps = Array.from({ length: 6 }, () => [dir(r), r() * .16 - .06]);
    const v = ball.v.map(p => { let d = 1.12; for (const [n, h] of cuts) { const c = dot(p, n); if (c > .05) d = Math.min(d, h / c); } for (const [n, h] of bumps) d += h * Math.max(0, dot(p, n)) ** 3; d *= .97 + r() * .05; return [p[0] * d * 1.12, p[1] * d * .92, p[2] * d]; });
    const faces = ball.f.map(([a, b, c]) => { const s = .82 + r() * .3; return face(v[a], v[b], v[c], STONE.map(x => x * s), 0); });
    for (const { k, pct } of [...parts].reverse()) {
      const veins = Array.from({ length: pct > 15 ? 5 : 2 }, () => dir(r)), free = faces.filter(f => !f.glow), col = rgb(color(k));
      free.map(f => [Math.max(...veins.map(w => dot(norm(f.m), w))) + r() * .1, f]).sort((x, y) => y[0] - x[0]).slice(0, Math.round(faces.length * pct / 100)).forEach(([, f]) => { const s = .8 + r() * .35; f.col = col.map(x => Math.min(255, x * s)); f.glow = 1; });
    }
    return faces;
  }
  function gem(seed, k) {
    const r = rng(hash(seed)), out = rock(seed + 'base', []).map(f => { const q = f.p.map(p => [p[0] * .8, p[1] * .34 - .62, p[2] * .8]); return face(...q, f.col, 0); }), col = rgb(color(k));
    for (let i = 0; i < 7; i++) {
      const a = i * .9 + r() * .5, lean = i ? .25 + r() * .5 : .05, up = norm([Math.cos(a) * lean, 1, Math.sin(a) * lean]), sx = norm(cross(up, [.3, .1, 1])), sz = cross(up, sx), w = (i ? .13 : .22) + r() * .06, h = (i ? .7 : 1.25) + r() * .35, o = [Math.cos(a) * (i ? .33 : 0), -.6, Math.sin(a) * (i ? .33 : 0)];
      const at = (q, l, s) => o.map((x, j) => x + up[j] * l + (sx[j] * Math.cos(q) + sz[j] * Math.sin(q)) * w * s), tip = at(0, h * 1.22, 0);
      for (let s = 0; s < 6; s++) { const q = s * 1.0472, q2 = q + 1.0472, A = at(q, 0, 1), B = at(q2, 0, 1), D = at(q, h, .9), E = at(q2, h, .9), c = col.map(x => Math.min(255, x * (.75 + r() * .45))); const add = (...t) => { const f = face(...t, c, 1); if (dot(f.n, f.m.map((x, j) => x - o[j] - up[j] * dot(f.m.map((y, z) => y - o[z]), up))) < 0) f.n = f.n.map(x => -x); out.push(f); }; add(A, B, E); add(A, E, D); add(D, E, tip); }
    }
    return out;
  }
  const L = norm([-.55, .7, .65]);
  function paint(c, W, H, faces, angle, scale, time) {
    const ca = Math.cos(angle), sa = Math.sin(angle), ct = Math.cos(.32), st = Math.sin(.32), R = Math.min(W, H) * .36 * scale;
    const turn = ([x, y, z]) => { const X = x * ca + z * sa, Z = -x * sa + z * ca; return [X, y * ct - Z * st, y * st + Z * ct]; }, q = [];
    for (const f of faces) { const n = turn(f.n); if (n[2] <= 0) continue; q.push([turn(f.m)[2], f, n]); }
    q.sort((a, b) => a[0] - b[0]);
    for (const [, f, n] of q) {
      const d = Math.max(0, dot(n, L)), h = Math.max(0, dot(n, norm([L[0], L[1], L[2] + 1]))) ** 28, spark = f.glow ? .16 + .1 * Math.sin(time * 2 + f.m[0] * 9 + f.m[1] * 7) : 0, b = .2 + .9 * d + spark + (f.glow ? .12 : 0);
      c.fillStyle = `rgb(${f.col.map(x => Math.min(255, x * b + h * (f.glow ? 190 : 60)) | 0)})`; c.strokeStyle = c.fillStyle; c.lineWidth = .7; c.beginPath();
      f.p.forEach((p, i) => { const t = turn(p); c[i ? 'lineTo' : 'moveTo'](W / 2 + t[0] * R, H / 2 - t[1] * R); }); c.closePath(); c.fill(); c.stroke();
    }
  }
  const meshes = new Map();
  function mesh(k, isGem, parts) { const id = k + JSON.stringify(parts || 0); if (!meshes.has(id)) { if (meshes.size > 90) meshes.clear(); meshes.set(id, isGem ? gem(k, k) : rock(k, parts || [{ k, pct: 34 }])); } return meshes.get(id); }
  const pics = new Map();
  function still(id, size, draw) { if (!pics.has(id)) { const c = document.createElement('canvas'); c.width = c.height = size; draw(c.getContext('2d'), size); pics.set(id, c.toDataURL()); } return pics.get(id); }
  const thumb = (k, isGem) => still('r' + k, 112, (c, s) => paint(c, s, s, mesh(k, isGem), .6, 1.22, 0));
  const LAND = { microtech:['#dfeaf2', '#7fa3b8'], hurston:['#b78a5a', '#6b4a33'], arccorp:['#c87b4a', '#6a4038'], crusader:['#e9b3a0', '#c97f86'], genesis:['#4f9a6a', '#3a6ea5'], daymar:['#c9a070', '#8a6a48'], yela:['#cfe3ee', '#8fb0c4'], cellin:['#a9a29a', '#6e6a66'] };
  function place(name, type) {
    return still('p' + name + type, 112, (c, s) => {
      const r = rng(hash(name));
      if (!/planet|moon/i.test(type || '')) { const m = rock(name, []); c.save(); c.translate(-s * .1, s * .06); paint(c, s, s, m, r() * 6, .92, 0); c.restore(); for (let i = 0; i < 4; i++) { c.save(); c.translate(s * (.2 + r() * .3), s * (r() * .6 - .42)); paint(c, s, s, rock(name + i, []), r() * 6, .14 + r() * .16, 0); c.restore(); } return; }
      const h = hash(name) % 360, [a, b] = LAND[name.toLowerCase()] || [`hsl(${h} 38% 62%)`, `hsl(${(h + 30) % 360} 34% 38%)`], R = s * (/planet/i.test(type) ? .45 : .36), m = s / 2;
      c.beginPath(); c.arc(m, m, R, 0, 7); c.clip(); c.fillStyle = a; c.fillRect(0, 0, s, s); c.fillStyle = b;
      for (let i = 0; i < 26; i++) { c.globalAlpha = .18 + r() * .4; c.beginPath(); c.ellipse(m + (r() - .5) * 2 * R, m + (r() - .5) * 2 * R, R * (.1 + r() * .42), R * (.04 + r() * .13), -.35 + r() * .3, 0, 7); c.fill(); }
      c.globalAlpha = 1; const g2 = c.createRadialGradient(m - R * .45, m - R * .5, R * .1, m, m, R * 1.12); g2.addColorStop(0, 'rgba(255,255,255,.28)'); g2.addColorStop(.45, 'rgba(0,0,0,0)'); g2.addColorStop(1, 'rgba(4,9,12,.93)'); c.fillStyle = g2; c.fillRect(0, 0, s, s);
    });
  }
  // moving pictures: every canvas[data-rock] on the page
  const still0 = matchMedia('(prefers-reduced-motion: reduce)'); let last = 0, sparks = [];
  function frame(now) {
    requestAnimationFrame(frame); if (document.hidden || now - last < 32) return; const dt = Math.min(.1, (now - last) / 1000); last = now;
    for (const cv of document.querySelectorAll('canvas[data-rock]')) {
      if (still0.matches && cv.dataset.done) continue; cv.dataset.done = 1;
      const s = cv.clientWidth, d = Math.min(2, devicePixelRatio || 1); if (!s) continue; const px = Math.round(s * d); if (cv.width !== px || cv.height !== px) cv.width = cv.height = px;
      const c = cv.getContext('2d'), t = now / 1000, m = mesh(cv.dataset.rock, cv.dataset.gem === '1', cv.dataset.parts ? JSON.parse(cv.dataset.parts) : null), hot = cv.dataset.laser === '1'; c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, s, s);
      const G = c.createRadialGradient(s / 2, s / 2, s * .12, s / 2, s / 2, s * .5), col = rgb(color(cv.dataset.rock)); G.addColorStop(0, `rgba(${col},${.22 + .05 * Math.sin(t * 2)})`); G.addColorStop(1, `rgba(${col},0)`); c.fillStyle = G; c.fillRect(0, 0, s, s);
      const shake = hot ? Math.sin(t * 47) * .6 : 0; c.save(); c.translate(shake, Math.sin(t * .9) * s * .012); paint(c, s, s, m, t * .35, 1.12, t); c.restore();
      if (hot) {
        const x = s * .57, y = s * .6, fx = s * 1.02, fy = s * 1.02, k = .75 + .25 * Math.sin(t * 31); c.lineCap = 'round';
        for (const [w, a] of [[15, .1], [8, .22], [3.2, .75], [1.2, 1]]) { c.strokeStyle = `rgba(${w < 2 ? '255,250,235' : '255,170,60'},${a * k})`; c.lineWidth = w; c.beginPath(); c.moveTo(fx, fy); c.lineTo(x, y); c.stroke(); }
        const f = c.createRadialGradient(x, y, 0, x, y, s * .13); f.addColorStop(0, `rgba(255,245,215,${k})`); f.addColorStop(.3, `rgba(255,170,60,${.6 * k})`); f.addColorStop(1, 'rgba(255,120,20,0)'); c.fillStyle = f; c.fillRect(x - s * .13, y - s * .13, s * .26, s * .26);
        if (sparks.length < 42) for (let i = 0; i < 2; i++) { const a = Math.random() * 6.28, v = 35 + Math.random() * 120; sparks.push({ x: 0, y: 0, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 25, l: .35 + Math.random() * .55 }); }
        sparks = sparks.filter(p => (p.l -= dt) > 0); for (const p of sparks) { p.x += p.vx * dt; p.y += p.vy * dt; c.fillStyle = `rgba(255,${170 + p.l * 90 | 0},90,${Math.min(1, p.l * 2)})`; c.fillRect(x + p.x, y + p.y, 2, 2); }
      }
    }
  }
  requestAnimationFrame(frame);
  // round scale; value 0..1 of the arc
  function gauge(label, text, part, tone) { const p = Math.max(0, Math.min(1, part)); return `<div class="gauge"><svg viewBox="0 0 120 92" aria-hidden="true"><path d="M18 82A50 50 0 1 1 102 82" pathLength="100" class="g0"/><path d="M18 82A50 50 0 1 1 102 82" pathLength="100" class="g1" style="stroke:var(--${tone});--to:${100 - p * 100}"/></svg><b class="num">${text}</b><span>${label}</span></div>`; }
  g.Art = { color, thumb, place, gauge };
})(window);
