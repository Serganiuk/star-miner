/* Pure calculations. Break model: community formula, power needed = mass × 0.2 ÷ (1 − resistance). */
(function (g) {
  const M = (o, k) => 1 + (Number(o && o[k]) || 0) / 100;
  // rigs: [{laser, modules:[...]}], gadget optional. resistance in %, instability as shown by the scanner.
  function breakRock(rock, rigs, gadget) {
    // Tools disagree on whether several lasers stack their resistance bonus; we take the cautious reading: they do not.
    let power = 0, held = 0, inst = rock.inst || 0, win = 1;
    const g = k => gadget ? M(gadget.mod, k) : 1, base = Math.max(0, rock.res) / 100;
    for (const r of rigs) {
      let p = r.laser.max, res = base * g('resistance');
      for (const x of [r.laser, ...r.modules]) { if (x !== r.laser) p *= 1 + (x.power || 0); res *= M(x.mod, 'resistance'); }
      power += p; held += p * (1 - Math.min(Math.max(res, 0), 0.99));
    }
    for (const x of rigs.length ? [rigs[0].laser, ...rigs[0].modules] : []) { inst *= M(x.mod, 'laser_instability'); win *= M(x.mod, 'optimal_charge_window_size'); }
    inst *= g('laser_instability'); win *= g('optimal_charge_window_size');
    const res = power ? 1 - held / power : base, need = rock.mass * 0.2 / (1 - res);
    return { power, need, ratio: need ? power / need : 0, res: res * 100, inst, win };
  }
  // what a build gives, without any rock: multipliers against the bare laser stats
  const KEYS = ['resistance', 'laser_instability', 'optimal_charge_window_size', 'optimal_charge_rate', 'inert_materials', 'overcharge_rate', 'shatter_damage', 'cluster_factor'];
  function build(laser, mods, gadget, heads = 1) {
    let p = 1, e = 1; const eff = {};
    for (const m of mods) { p *= 1 + (m.power || 0); e *= 1 + (m.ext || 0); }
    for (const k of KEYS) { const x = [laser, ...mods, gadget].filter(Boolean).reduce((a, i) => a * M(i.mod, k), 1); eff[k] = (x - 1) * 100; }
    const max = laser.max * p * heads, left = r => 1 - Math.min(Math.max(r * (1 + eff.resistance / 100), 0), 0.99);
    return { min: laser.min * p, max, ext: (laser.ext || 0) * e * heads, eff, mass: [0, 0.25, 0.5, 0.75].map(r => max * left(r) / 0.2) };
  }
  function combos(list, n) {
    const out = [[]];
    (function rec(start, cur) {
      if (cur.length) out.push(cur);
      if (cur.length === n) return;
      for (let i = start; i < list.length; i++) rec(i, [...cur, list[i]]);
    })(0, []);
    return out;
  }
  const score = r => (r.ratio < 1 ? r.ratio * 100 - 1000 : 0) + Math.min(r.ratio, 1.6) * 60 - Math.min(r.inst, 1000) / 12 + Math.min(r.win, 2.5) * 12;
  // best equipment for the rock; one entry per laser
  function recommend(rock, ship, heads, db) {
    let lasers = db.lasers.filter(l => l.size === ship.size && (l.n !== 'Hyūn' || ship.fixed === 'Hyūn'));
    if (ship.swap === false && ship.fixed) { const f = lasers.filter(l => l.n.includes(ship.fixed)); if (f.length) lasers = f; }
    const out = [];
    for (const laser of lasers) {
      let best = null;
      for (const mods of combos(db.modules, Math.min(laser.slots, 3))) {
        const rigs = Array(heads).fill({ laser, modules: mods });
        for (const gad of [null, ...db.gadgets]) {
          const r = breakRock(rock, rigs, gad);
          const s = score(r) - mods.length * 1.5 - mods.filter(m => m.active).length * 3 - (gad ? 4 : 0);
          if (!best || s > best.s) best = { s, r, laser, mods, gad };
        }
      }
      if (best) out.push(best);
    }
    return out.sort((a, b) => b.s - a.s);
  }
  function trip(t) {
    const net = t.income - t.costs, hours = Math.max(t.hours, 0);
    return { net, perHour: hours ? net / hours : 0, each: net / Math.max(1, t.people) };
  }
  function refine(q) {
    const y = Math.max(0, q.yield + q.bonus) / 100, out = q.scu * y;
    return { raw: q.scu * q.rawPrice, out, refined: out * q.refPrice - q.cost, diff: out * q.refPrice - q.cost - q.scu * q.rawPrice };
  }
  // a cluster shows signature × number of rocks
  function bySignature(n, rocks) {
    const hits = [];
    rocks.forEach((r, i) => {
      if (!r.sig) return;
      const max = Math.max((r.cl && r.cl[1]) || 1, 10);
      const c = Math.round(n / r.sig);
      if (c >= 1 && c <= max) { const off = Math.abs(n - c * r.sig) / n; if (off <= 0.0015) hits.push({ i, count: c, off }); }
    });
    return hits.sort((a, b) => a.off - b.off || a.count - b.count);
  }
  // Quality of an ore in a rock. The game rolls a normal spread cut at both ends and then takes the nearest of the ore's own fixed steps.
  // part: [ore, name, share min, share max, quality min, max, instability, resistance, mean, spread, steps]
  const Phi = z => { const x = Math.abs(z) / Math.SQRT2, t = 1 / (1 + .3275911 * x), e = 1 - ((((1.061405429 * t - 1.453152027) * t + 1.421413741) * t - .284496736) * t + .254829592) * t * Math.exp(-x * x); return .5 * (1 + (z < 0 ? -e : e)); };
  const mine = (parts, k) => parts.filter(p => p[0] === k && p[4]), weight = p => ((p[2] || 0) + (p[3] || 0)) / 2 || 1;
  const below = (p, q) => { if (q <= p[4]) return 0; if (q >= p[5]) return 1; if (!p[9]) return (q - p[4]) / (p[5] - p[4]); const f = x => Phi((x - p[8]) / p[9]); return (f(q) - f(p[4])) / (f(p[5]) - f(p[4])); };
  function quality(parts, k) { // [[quality, % of this ore]], from the lowest step up; null when nobody knows the steps
    const own = mine(parts, k), all = own.reduce((a, p) => a + weight(p), 0), out = new Map(); if (!own.length || own.some(p => !p[10])) return null;
    for (const p of own) p[10].forEach((q, i, s) => { const share = (i < s.length - 1 ? below(p, (q + s[i + 1]) / 2) : 1) - (i ? below(p, (s[i - 1] + q) / 2) : 0); out.set(q, (out.get(q) || 0) + share * weight(p) / all * 100); });
    return [...out].sort((a, b) => a[0] - b[0]);
  }
  function above(parts, k, min) { // how much of this ore has at least this quality, %
    const s = quality(parts, k), own = mine(parts, k), all = own.reduce((a, p) => a + weight(p), 0); if (!own.length) return null;
    return s ? s.reduce((a, [q, x]) => a + (q >= min ? x : 0), 0) : own.reduce((a, p) => a + (1 - below(p, min)) * weight(p), 0) / all * 100;
  }
  g.Calc = { quality, above, build, breakRock, recommend, trip, refine, bySignature };
})(typeof window === 'undefined' ? module.exports : window);
