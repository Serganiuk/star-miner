const a = require('assert'), { Haul } = require('../site/trade.js'), near = (x, y, e = .05) => a(Math.abs(x - y) < e, x + ' vs ' + y);
const st = (s, o, k = 'station', x = {}) => ({ s, o, k, a: 1, d: 0, b: 32, ...x }), T = { terms: { 1: st('Stanton', 1), 2: st('Stanton', 2), 3: st('Pyro', 3), 4: st('Stanton', 1, 'outpost', { a: 0, b: 8 }) }, dist: { '1-2': 42, '1-10': 10, '3-11': 20 }, jumps: [[10, 'Stanton', 11, 'Pyro'], [11, 'Pyro', 10, 'Stanton']],
  goods: { Gold: { buy: [[1, 100, 0, 500, 7]], sell: [[2, 150, 0, 0, 1], [3, 200, 0, 60, 2], [4, 160, 0, 0, 7]] }, Dope: { x: 1, buy: [[1, 10, 0, 99, 7]], sell: [[2, 90, 0, 0, 1]] } } };
const C2 = { scu: 696, b: 32, d: 0, q: .532, sp: 9 }, any = () => true, base = { ship: C2, money: 1e9, from: any, to: any };
a.deepEqual(Haul.crates(75, 32), [[32, 2], [8, 1], [2, 1], [1, 1]]);
near(42 / .532, 79, .1); // the game data itself says 79 s for this ship over that distance
let r = Haul.routes(T, base); a.equal(r.length, 1); a.equal(r[0].b, 2); a.equal(r[0].scu, 500); a.equal(r[0].profit, 25000); a.equal(r[0].more[0].scu, 60); a.equal(r[0].risk.level, 'low'); a.equal(r[0].more[0].risk.level, 'high'); a.equal(r[0].more[0].t.gates, 1);
near(r[0].t.all, r[0].t.buy + r[0].t.load + r[0].t.fly + r[0].t.unload, 1e-9); near(r[0].t.fly, 5 + 42 / .532 / 60 + 34 / 60);
r = Haul.routes(T, { ...base, money: 1000 }); a.equal(r[0].scu, 10); a.equal(r[0].cost, 1000);
a.equal(Haul.routes(T, { ...base, to: t => t.s === 'Pyro', risk: 'mid' }).length, 0); a.equal(Haul.routes(T, { ...base, legal: false }).length, 2);
a.equal(Haul.routes(T, { ...base, ship: { ...C2, d: 1 } }).length, 0); // a Hull C needs loading docks
a.equal(Haul.overview(T, 'Stanton')[0].gain, 50); a.equal(Haul.overview(T, 'Stanton')[0].far[0], 3);
const db = JSON.parse(require('fs').readFileSync(process.argv[2])).trade, t0 = Date.now();
for (const [n, m] of [['Ironclad', 5e6], ['C2 Hercules Starlifter', 2e6], ['Freelancer', 3e5], ['Avenger Titan', 5e4], ['Hull C', 5e7]]) { const x = Haul.routes(db, { ship: db.ships.find(s => s.n === n), money: m, from: any, to: any, risk: 'high' }); console.log(n, x.length, x.slice(0, 3).map(o => `${o.good} ${o.scu} SCU ${db.terms[o.a].n} > ${db.terms[o.b].n} +${Math.round(o.profit)} in ${o.t.all.toFixed(0)} min (${o.t.load.toFixed(0)}+${o.t.fly.toFixed(0)}+${o.t.unload.toFixed(0)}) = ${Math.round(o.hour)}/h ${o.risk.level} stock ${o.stock} want ${o.want} st${o.full}`)); }
console.log('trade OK in', Date.now() - t0, 'ms');
