'use strict';
// Hauling: what to buy, where to sell it, how long the run takes and what it earns.
(function (g) {
  const SIZES = [32, 24, 16, 8, 4, 2, 1], perCrate = n => 2 + (n - 1) * 16 / 31; // seconds a freight elevator or auto-loader needs for one crate: 2 for 1 SCU, 18 for 32 SCU
  const crates = (scu, max) => { const out = []; for (const s of SIZES) if (s <= max) { const n = Math.floor(scu / s); if (n) { out.push([s, n]); scu -= n * s; } } return out; };
  const LAND = { city: 5, station: 2.5, outpost: 4 }; // minutes for take-off or approach and landing
  const gm = (T, a, b) => a === b ? 0 : T.dist[`${Math.min(a, b)}-${Math.max(a, b)}`] ?? 40; // million km; a pair nobody measured counts as an average one
  // legs of the flight: within a system one jump, between systems through the gateways, the shorter way
  function path(T, a, b) {
    if (a.s === b.s) return { legs: [gm(T, a.o, b.o)], via: [], gates: 0 };
    const one = T.jumps.filter(j => j[1] === a.s && j[3] === b.s).map(j => ({ legs: [gm(T, a.o, j[0]), gm(T, j[2], b.o)], via: [], gates: 1 }));
    for (const j of T.jumps) if (j[1] === a.s && j[3] !== b.s) for (const k of T.jumps) if (k[1] === j[3] && k[3] === b.s) one.push({ legs: [gm(T, a.o, j[0]), gm(T, j[2], k[0]), gm(T, k[2], b.o)], via: [j[3]], gates: 2 });
    const cost = p => p.legs.reduce((x, y) => x + y, 0) + p.gates * 60; return one.sort((x, y) => cost(x) - cost(y))[0] || null;
  }
  // minutes: buying, loading, flying, unloading with the sale
  function time(T, ship, a, b, scu, pace = 1) {
    const p = path(T, a, b); if (!p) return null;
    const work = t => 2 + crates(scu, Math.min(ship.b, t.b)).reduce((x, [s, n]) => x + n * perCrate(s), 0) / 60 * (t.a ? 1 : 2) * pace;
    const fly = LAND[a.k] + LAND[b.k] + p.gates * 3 + p.legs.reduce((x, d) => x + (d ? d / ship.q / 60 + (ship.sp + 25) / 60 : 1.5), 0);
    const r = { buy: 1.5, load: work(a), fly, unload: work(b) + 1.5, gm: p.legs.reduce((x, y) => x + y, 0), via: p.via, gates: p.gates }; r.all = r.buy + r.load + r.fly + r.unload; return r;
  }
  function risk(a, b, via, good) { // 0 calm, 1-2 careful, 3 and more dangerous
    const why = [], at = [a.s, b.s, ...via]; let n = 0;
    if (at.includes('Pyro')) { n += 3; why.push('rkPyro'); } if (at.includes('Nyx')) { n += 1; why.push('rkNyx'); }
    if (a.k === 'outpost' || b.k === 'outpost') { n += 1; why.push('rkOut'); } if (good.x) { n += 3; why.push('rkIll'); } if (good.v) { n += 1; why.push('rkVol'); }
    return { n, level: n >= 3 ? 'high' : n ? 'mid' : 'low', why };
  }
  // o: ship, money, from(terminal), to(terminal), max risk level, legal, sort, pace
  function routes(T, o) {
    const out = [], rank = { low: 0, mid: 1, high: 2 }, cap = rank[o.risk] ?? 2;
    for (const [name, good] of Object.entries(T.goods)) {
      if (good.x && o.legal !== false) continue;
      for (const b of good.buy) {
        const A = T.terms[b[0]]; if (!A || !o.from(A) || !b[3] || (o.ship.d && !A.d)) continue; let best = null, others = [];
        for (const s of good.sell) {
          const B = T.terms[s[0]]; if (!B || s[0] === b[0] || s[1] <= b[1] || s[4] === 7 || !o.to(B) || (o.ship.d && !B.d)) continue;
          const scu = Math.floor(Math.min(o.ship.scu, b[3], o.money / b[1], s[3] || Infinity)); if (scu < 1) continue;
          const t = time(T, o.ship, A, B, scu, o.pace); if (!t) continue; const r = risk(A, B, t.via, good); if (rank[r.level] > cap) continue;
          const profit = scu * (s[1] - b[1]), x = { good: name, a: b[0], b: s[0], buy: b[1], sell: s[1], scu, cost: scu * b[1], profit, t, hour: profit / t.all * 60, risk: r, roi: (s[1] / b[1] - 1) * 100, stock: b[3], want: s[3], full: s[4], old: Math.min(b[2], s[2]), pb: b, ps: s };
          others.push(x);
        }
        const key = o.sort === 'profit' ? 'profit' : o.sort === 'roi' ? 'roi' : 'hour'; others.sort((x, y) => y[key] - x[key]); best = others[0]; if (best) out.push({ ...best, more: others.slice(1, 4) });
      }
    }
    const key = o.sort === 'profit' ? 'profit' : o.sort === 'roi' ? 'roi' : 'hour'; return out.sort((x, y) => y[key] - x[key]);
  }
  // the whole system at a glance, the goods that fill a 700 SCU hold best first: the cheapest place to buy and the dearest place to sell, no ship and no budget
  function overview(T, system, legal = true) {
    const out = [], here = r => T.terms[r[0]] && T.terms[r[0]].s === system;
    for (const [name, good] of Object.entries(T.goods)) { if (good.x && legal) continue; const buy = good.buy.filter(r => here(r) && r[3]).sort((a, b) => a[1] - b[1])[0], sells = good.sell.filter(r => r[4] !== 7).sort((a, b) => b[1] - a[1]), sell = sells.find(here), far = sells[0]; if (!buy || !sell || sell[1] <= buy[1]) { if (buy && far && far[1] > buy[1]) out.push({ name, buy, sell: null, far, gain: 0, load: 0, pct: 0 }); continue; } out.push({ name, buy, sell, far: far[1] > sell[1] * 1.03 ? far : null, gain: sell[1] - buy[1], load: (sell[1] - buy[1]) * Math.min(buy[3], sell[3] || Infinity, 700), pct: (sell[1] / buy[1] - 1) * 100 }); }
    return out.sort((a, b) => !!b.sell - !!a.sell || b.load - a.load);
  }
  g.Haul = { routes, overview, time, risk, path, crates };
})(typeof window === 'undefined' ? module.exports : window);
