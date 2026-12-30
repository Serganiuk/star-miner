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
  // a shop as it sells one good: b the biggest crate of it there, c the smallest
  const lot = (T, row) => ({ ...T.terms[row[0]], b: Math.min(T.terms[row[0]].b || 32, row[9] || 32), c: row[8] || 1 }), at = (T, name, id) => { const r = T.goods[name].buy.find(x => x[0] === +id); return r ? lot(T, r) : T.terms[id]; };
  // minutes: buying, loading, flying, unloading with the sale
  // o.scu: how much of the hold to use, o.box: the crate size picked (0 = any mix); a place with smaller crates gives its biggest
  const holdOf = o => Math.min(o.ship.scu, o.scu > 0 ? o.scu : Infinity), boxOf = (o, A) => o.box ? Math.max(Math.min(o.box, o.ship.b, A.b), A.c || 1) : 0, whole = (o, A, q) => { if (A.c > o.ship.b) return 0; const n = boxOf(o, A) || A.c || 1; return Math.floor(n ? q - q % n : q); };
  function time(T, ship, a, b, scu, pace = 1, box = 0) {
    const p = path(T, a, b); if (!p) return null;
    const work = t => 2 + crates(scu, Math.min(ship.b, t.b, box || 32)).reduce((x, [s, n]) => x + n * perCrate(s), 0) / 60 * (t.a ? 1 : 2) * pace;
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
        const A = T.terms[b[0]] && lot(T, b); if (!A || !o.from(A) || !b[3] || (o.ship.d && !A.d)) continue; let best = null, others = [];
        for (const s of good.sell) {
          const B = T.terms[s[0]]; if (!B || s[0] === b[0] || s[1] <= b[1] || s[4] === 7 || !o.to(B) || (o.ship.d && !B.d)) continue;
          const scu = whole(o, A, Math.min(holdOf(o), b[3], o.money / b[1], s[3] || Infinity)); if (scu < 1) continue;
          const t = time(T, o.ship, A, B, scu, o.pace, o.box); if (!t) continue; const r = risk(A, B, t.via, good); if (rank[r.level] > cap) continue;
          const profit = scu * (s[1] - b[1]), x = { good: name, a: b[0], b: s[0], buy: b[1], sell: s[1], scu, cost: scu * b[1], profit, t, hour: profit / t.all * 60, risk: r, roi: (s[1] / b[1] - 1) * 100, stock: b[3], want: s[3], full: s[4], old: Math.min(b[2], s[2]), pb: b, ps: s };
          others.push(x);
        }
        const key = o.sort === 'profit' ? 'profit' : o.sort === 'roi' ? 'roi' : 'hour'; others.sort((x, y) => y[key] - x[key]); best = others[0]; if (best) out.push({ ...best, more: others.slice(1, 4) });
      }
    }
    const key = o.sort === 'profit' ? 'profit' : o.sort === 'roi' ? 'roi' : 'hour'; return out.sort((x, y) => y[key] - x[key]);
  }
  // ---- a mixed load from one place. o: as in routes, from picks the terminals of that place
  const RK = { low: 0, mid: 1, high: 2 }, spotOf = x => x.s + '|' + x.l;
  const buyers = (T, o, good, a) => good.sell.filter(s => { const B = T.terms[s[0]]; return B && s[4] !== 7 && spotOf(B) !== spotOf(a) && o.to(B) && !(o.ship.d && !B.d); });
  // every buyer of one good for somebody who loads it at terminal a, the best price first
  function sellers(T, o, name, a, price) {
    const A = T.terms[a], good = T.goods[name], best = new Map(); for (const s of buyers(T, o, good, A)) { const k = spotOf(T.terms[s[0]]); if (!best.has(k) || best.get(k)[1] < s[1]) best.set(k, s); }
    return [...best.values()].map(s => { const B = T.terms[s[0]], p = path(T, A, B); return p && { id: s[0], price: s[1], at: s[2], want: s[3], me: !!s.me, gain: s[1] - price, risk: risk(A, B, p.via, { ...good, x: 0 }) }; }).filter(Boolean).sort((x, y) => y.price - x.price);
  }
  // everything the place sells, with the best buyer of each good: the calm ones first, the dangerous only when nobody else pays more than it costs
  function shelf(T, o) {
    const out = [], cap = RK[o.risk] ?? 2;
    for (const [name, good] of Object.entries(T.goods)) for (const b of good.buy) {
      const A = T.terms[b[0]]; if (!A || !o.from(A)) continue;
      const all = buyers(T, o, good, A).map(s => { const p = path(T, A, T.terms[s[0]]); return p && { id: s[0], price: s[1], want: s[3], risk: risk(A, T.terms[s[0]], p.via, { ...good, x: 0 }) }; }).filter(Boolean).sort((x, y) => y.price - x.price);
      const calm = all.find(x => RK[x.risk.level] <= cap), best = calm && (calm.price > b[1] || !(all[0].price > b[1])) ? calm : all[0] || null;
      out.push({ key: name + '~' + b[0], name, id: b[0], price: b[1], stock: b[3] || 0, at: b[2], x: !!good.x, me: !!b.me, est: !!b.est, last: b.last, best, gain: best ? best.price - b[1] : null });
    }
    return out.sort((a, b) => !!b.stock - !!a.stock || (b.gain ?? -1e12) - (a.gain ?? -1e12));
  }
  // where to take the load: every place that buys some of it. cart: [{ name, id, price, q }]
  function drops(T, o, cart) {
    if (!cart.length) return []; const A = { ...T.terms[cart[0].id], a: cart.every(c => T.terms[c.id].a) ? 1 : 0 }, scu = cart.reduce((n, c) => n + c.q, 0), cost = cart.reduce((n, c) => n + c.q * c.price, 0), by = new Map(), cap = RK[o.risk] ?? 2;
    for (const c of cart) for (const s of buyers(T, o, T.goods[c.name], A)) { const k = spotOf(T.terms[s[0]]), m = by.get(k) || by.set(k, { b: s[0], sold: {} }).get(k), key = c.name + '~' + c.id; if (!m.sold[key] || m.sold[key].price < s[1]) m.sold[key] = { name: c.name, price: s[1], q: Math.min(c.q, s[3] || Infinity), all: c.q, cost: c.price, id: s[0] }; }
    const out = []; for (const m of by.values()) {
      const B = T.terms[m.b], t = time(T, o.ship, A, B, scu, o.pace, o.box), sold = Object.values(m.sold); if (!t) continue;
      const got = sold.reduce((n, x) => n + x.q * x.price, 0), profit = got - cost, r = risk(A, B, t.via, { x: cart.some(c => T.goods[c.name].x), v: cart.some(c => T.goods[c.name].v) });
      out.push({ a: cart[0].id, b: m.b, scu, cost, got, profit, hour: profit / t.all * 60, roi: cost ? profit / cost * 100 : 0, t, risk: r, sold, left: scu - sold.reduce((n, x) => n + x.q, 0), out: RK[r.level] > cap });
    }
    const key = ['profit', 'roi'].includes(o.sort) ? o.sort : 'hour'; return out.sort((x, y) => x.out - y.out || y[key] - x[key]);
  }
  // the load that pays best for one drop: hold and money are both limited, so the goods are ranked with several weights between the two
  function fill(T, o) {
    const goods = shelf(T, o).filter(x => x.stock && !(x.x && o.legal !== false)), spots = new Set(goods.flatMap(x => buyers(T, o, T.goods[x.name], T.terms[x.id]).map(s => spotOf(T.terms[s[0]])))); let best = null; const key = ['profit', 'roi'].includes(o.sort) ? o.sort : 'hour';
    for (const spot of spots) {
      const can = goods.map(x => { const s = buyers(T, o, T.goods[x.name], T.terms[x.id]).filter(r => spotOf(T.terms[r[0]]) === spot).sort((a, b) => b[1] - a[1])[0]; return s && s[1] > x.price ? { x, gain: s[1] - x.price, max: Math.min(x.stock, s[3] || Infinity) } : null; }).filter(Boolean);
      for (const w of [1, .85, .6, .35, .1, 0]) {
        let room = holdOf(o), cash = o.money; const cart = [], took = {};
        for (const c of [...can].sort((a, b) => b.gain / (w / o.ship.scu + (1 - w) * b.x.price / o.money) - a.gain / (w / o.ship.scu + (1 - w) * a.x.price / o.money))) { const q = whole(o, at(T, c.x.name, c.x.id), Math.min(c.max - (took[c.x.name] || 0), room, cash / c.x.price)); if (q < 1) continue; cart.push({ name: c.x.name, id: c.x.id, price: c.x.price, q }); took[c.x.name] = (took[c.x.name] || 0) + q; room -= q; cash -= q * c.x.price; }
        const d = drops(T, { ...o, to: x => spotOf(x) === spot }, cart)[0]; if (d && !d.out && d.profit > 0 && (!best || d[key] > best.d[key])) best = { cart, d };
      }
    }
    return best ? best.cart : [];
  }
  g.Haul = { at, sellers, SIZES, holdOf, boxOf, whole, shelf, drops, fill, routes, time, risk, path, crates };
})(typeof window === 'undefined' ? module.exports : window);
