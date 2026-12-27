const a = require('assert'), { Calc } = require('../site/calc.js'), near = (x, y, e = .5) => a(Math.abs(x - y) < e, x + ' vs ' + y);
const surge = { power: .5, mod: { resistance: -15, laser_instability: 10 } }, hof = { max: 4060, mod: { resistance: -30, laser_instability: 10 } };
near(Calc.breakRock({ mass: 8500, res: 40, inst: 48 }, [{ laser: { max: 4080, mod: { resistance: -30 } }, modules: [] }]).need, 2361.1);            // published example
let r = Calc.breakRock({ mass: 1000, res: 100 / 2, inst: 100 }, Array(3).fill({ laser: hof, modules: [surge, surge] })); near(r.power, 27405); near(r.res, 25.3); near(r.inst, 133.1); // published example
r = Calc.breakRock({ mass: 50000, res: 25, inst: 50 }, [{ laser: { max: 3150, mod: { resistance: 25, laser_instability: 35 } }, modules: [] }]); near(r.need, 14545.45); near(r.inst, 67.5);  // published example
a.equal(Calc.bySignature(8000, [{ sig: 4000, cl: [3, 5] }])[0].count, 2); a.equal(Calc.bySignature(8300, [{ sig: 4000 }]).length, 0);
a.deepEqual(Calc.trip({ income: 100, costs: 20, hours: 2, people: 4 }), { net: 80, perHour: 40, each: 20 });
near(Calc.refine({ scu: 32, yield: 50, bonus: 7, rawPrice: 100, refPrice: 1000, cost: 500 }).refined, 17740);
r = Calc.build({ ...hof, min: 406, ext: 1295 }, [surge, surge, { ext: .2, mod: {} }], null, 3); near(r.max, 27405); near(r.eff.resistance, -49.4, .1); near(r.eff.laser_instability, 33.1, .1); near(r.ext, 4662); near(r.mass[0], 137025);
const db = JSON.parse(require('fs').readFileSync(process.argv[2])); const t = Date.now();
const rec = Calc.recommend({ mass: 9000, res: 30, inst: 200 }, { size: 2 }, 3, db.gear); console.log('calc OK, MOLE advice in', Date.now() - t, 'ms:', rec[0].laser.n, rec[0].mods.map(m => m.n), rec[0].gad && rec[0].gad.n);
