const a = require('assert'), { Haul } = require('../site/trade.js'), near = (x, y, e = .05) => a(Math.abs(x - y) < e, x + ' vs ' + y);
const st = (s, o, k = 'station', x = {}) => ({ s, o, l: 'P' + o + k, k, a: 1, d: 0, b: 32, ...x }), T = { terms: { 1: st('Stanton', 1), 2: st('Stanton', 2), 3: st('Pyro', 3), 4: st('Stanton', 1, 'outpost', { a: 0, b: 8 }) }, dist: { '1-2': 42, '1-10': 10, '3-11': 20 }, jumps: [[10, 'Stanton', 11, 'Pyro'], [11, 'Pyro', 10, 'Stanton']],
  goods: { Gold: { buy: [[1, 100, 0, 500, 7]], sell: [[2, 150, 0, 0, 1], [3, 200, 0, 60, 2], [4, 160, 0, 0, 7]] }, Dope: { x: 1, buy: [[1, 10, 0, 99, 7]], sell: [[2, 90, 0, 0, 1]] } } };
const C2 = { scu: 696, b: 32, d: 0, q: .532, sp: 9 }, any = () => true, base = { ship: C2, money: 1e9, from: any, to: any };
a.deepEqual(Haul.crates(75, 32), [[32, 2], [8, 1], [2, 1], [1, 1]]);
near(42 / .532, 79, .1); // the game data itself says 79 s for this ship over that distance
let r = Haul.routes(T, base); a.equal(r.length, 1); a.equal(r[0].b, 2); a.equal(r[0].scu, 500); a.equal(r[0].profit, 25000); a.equal(r[0].more[0].scu, 60); a.equal(r[0].risk.level, 'low'); a.equal(r[0].more[0].risk.level, 'high'); a.equal(r[0].more[0].t.gates, 1);
near(r[0].t.all, r[0].t.buy + r[0].t.load + r[0].t.fly + r[0].t.unload, 1e-9); near(r[0].t.fly, 5 + 42 / .532 / 60 + 34 / 60);
r = Haul.routes(T, { ...base, money: 1000 }); a.equal(r[0].scu, 10); a.equal(r[0].cost, 1000);
a.equal(Haul.routes(T, { ...base, to: t => t.s === 'Pyro', risk: 'mid' }).length, 0); a.equal(Haul.routes(T, { ...base, legal: false }).length, 2);
a.equal(Haul.routes(T, { ...base, ship: { ...C2, d: 1 } }).length, 0); // a Hull C needs loading docks
a.deepEqual(Haul.sellers(T, base, 'Gold', 1, 100).map(x => [x.id, x.gain, x.risk.level]), [[3, 100, 'high'], [2, 50, 'low']]);
{ // a mixed load: everything is listed, also what brings nothing or is out of stock
  const G = { ...T, goods: { ...T.goods, Tin: { buy: [[1, 50, 0, 40, 7]], sell: [[2, 80, 0, 0, 1]] }, Junk: { buy: [[1, 9, 0, 5, 7]], sell: [[2, 5, 0, 0, 1]] }, Gone: { buy: [[1, 9, 0, 0, 1]], sell: [] } } }, o = { ...base, from: x => x === G.terms[1], ship: { ...C2, scu: 520 }, risk: 'mid' }, s = Haul.shelf(G, o);
  a.equal(s.length, 5); a.equal(s[4].name, 'Gone'); a.equal(s.find(x => x.name === 'Junk').gain, -4); a.equal(s.find(x => x.name === 'Gold').best.id, 2); // Pyro pays more but is dangerous
  const c = Haul.fill(G, o); a.deepEqual(c.map(x => [x.name, x.q]), [['Gold', 500], ['Tin', 20]]); const d = Haul.drops(G, o, c); a.equal(d[0].b, 2); a.equal(d[0].profit, 25600); a.equal(d[0].left, 0); const p = d.find(x => x.b === 3); a.equal(p.out, true); a.equal(p.left, 460); a.equal(p.got, 12000);
  const poor = Haul.fill(G, { ...o, money: 1000 }); a(poor.reduce((n, x) => n + x.q * x.price, 0) <= 1000); a.equal(poor[0].name, 'Tin'); }
{ // crates of one size only, and a part of the hold
  const o = { ...base, box: 32 }; let x = Haul.routes(T, o)[0]; a.equal(x.scu, 480); a.deepEqual(Haul.crates(480, 32), [[32, 15]]); x = Haul.routes(T, { ...o, box: 24, scu: 100 })[0]; a.equal(x.scu, 96); a.equal(Haul.whole(o, { b: 8 }, 30), 24); a.equal(Haul.routes(T, { ...base, scu: 7 })[0].scu, 7); a(Haul.fill(T, { ...o, box: 16, from: t => t === T.terms[1] }).every(c => c.q % 16 === 0)); }
const db = JSON.parse(require('fs').readFileSync(process.argv[2])).trade, t0 = Date.now();
for (const [n, m] of [['Ironclad', 5e6], ['C2 Hercules Starlifter', 2e6], ['Freelancer', 3e5], ['Avenger Titan', 5e4], ['Hull C', 5e7]]) { const x = Haul.routes(db, { ship: db.ships.find(s => s.n === n), money: m, from: any, to: any, risk: 'high' }); console.log(n, x.length, x.slice(0, 3).map(o => `${o.good} ${o.scu} SCU ${db.terms[o.a].n} > ${db.terms[o.b].n} +${Math.round(o.profit)} in ${o.t.all.toFixed(0)} min (${o.t.load.toFixed(0)}+${o.t.fly.toFixed(0)}+${o.t.unload.toFixed(0)}) = ${Math.round(o.hour)}/h ${o.risk.level} stock ${o.stock} want ${o.want} st${o.full}`)); }
for (const l of ['Area 18', 'Port Tressler', 'MIC-L2 Long Forest Station', 'Levski']) { const o = { ship: db.ships.find(s => s.n === 'Ironclad'), money: 5e6, from: x => x.l === l, to: any, risk: 'mid', sort: 'profit' }, one = Haul.routes(db, o)[0], c = Haul.fill(db, o), d = Haul.drops(db, o, c)[0], n = c.reduce((x, y) => x + y.q, 0); console.log(l, Haul.shelf(db, o).length, 'goods; mixed', c.map(x => x.name + ' ' + x.q).join(', '), d && Math.round(d.profit), 'single', one && Math.round(one.profit)); a(n <= o.ship.scu && c.reduce((x, y) => x + y.q * y.price, 0) <= o.money); a(!one || d.profit >= one.profit * .999); }
console.log('trade OK in', Date.now() - t0, 'ms');

{ // a good sold only in crates of 8 to 16 SCU is taken in eights, never in a crate the ship cannot hold; other goods stay as they were
  const G = { ...T, goods: { Iron: { buy: [[1, 100, 0, 100, 3, 0, null, 100, 8, 16]], sell: [[2, 150, 0, 0, 1]] } } }, x = Haul.routes(G, { ...base, scu: 30 })[0]; a.equal(x.scu, 24); a.equal(Haul.at(G, 'Iron', 1).b, 16);
  a.equal(Haul.whole({ ship: { b: 4, scu: 40 } }, Haul.at(G, 'Iron', 1), 30), 0); a.equal(Haul.boxOf({ box: 1, ship: { b: 32 } }, Haul.at(G, 'Iron', 1)), 8);
}
console.log('stock and crates OK');
