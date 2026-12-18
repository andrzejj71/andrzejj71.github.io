// Testy rdzenia obliczeń strony (blok <script id="nba-core"> w index.html). Uruchom: node tests/test_core.js
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const m = html.match(/<script id="nba-core">([\s\S]*?)<\/script>/);
assert.ok(m, 'brak bloku nba-core');
const ctx = { window: {}, Intl, Date, Math, String, parseFloat, isNaN };
vm.createContext(ctx); vm.runInContext(m[1], ctx);
const C = ctx.window.NBA.core;
let ok = 0; const t = (name, fn) => { fn(); ok++; console.log('✓', name); };
const near = (a, b, eps, msg) => assert.ok(Math.abs(a - b) <= eps, `${msg}: ${a} vs ${b}`);

t('kurs: poprawne formaty', () => {
  assert.strictEqual(C.parseOdds('1,85'), 1.85); assert.strictEqual(C.parseOdds(' 2.10 '), 2.1); assert.strictEqual(C.parseOdds('50'), 50);
});
t('kurs: odrzuca błędne', () => {
  for (const x of ['2 10', '-110', '+150', '1.8.5', '1,85 zł', 'abc', '', '1', '1.00', '51', '0.5', null, undefined])
    assert.strictEqual(C.parseOdds(x), null, String(x));
});
t('Poisson CDF', () => { near(C.poisCdf(2, 3), 0.42319, 1e-4, 'P(X≤2|3)'); assert.strictEqual(C.poisCdf(-1, 3), 0); });
t('ujemny dwumianowy = scipy', () => {
  // scipy.stats.nbinom(n=r, p=r/(r+m)).cdf(25), m=25, v=64 -> r=625/39
  near(C.nbCdf(25, 25, 64), 0.5588864279799226, 1e-9, 'NB cdf (scipy)');
  near(C.nbCdf(25, 25, 25), C.poisCdf(25, 25), 1e-9, 'v=m -> Poisson');
});
t('model: rozrzut zwiększa niepewność', () => {
  const stable = [24, 25, 26, 25, 24, 26, 25, 25, 24, 26], wild = [10, 40, 18, 32, 25, 12, 38, 20, 30, 25];
  const a = C.countModel(stable, 22.5), b = C.countModel(wild, 22.5);
  assert.ok(a.pOver > b.pOver, 'stabilny gracz pewniej powyżej');
  assert.ok(b.hi - b.lo > a.hi - a.lo, 'szerszy zakres przy rozrzucie');
  assert.ok(a.lo <= a.pOver && a.pOver <= a.hi);
});
t('model: korekta za rywala podnosi szansę', () => {
  const v = [20, 22, 25, 18, 27, 21, 24, 19, 26, 23];
  assert.ok(C.countModel(v, 22.5, 1.1).pOver > C.countModel(v, 22.5, 1).pOver);
});
t('ocena value z niepewnością i małą próbą', () => {
  // werdykt PO PODATKU 12% (kurs 1,90 → realnie 1,672); ostrożna szansa = p − 15% · (p − dolna granica)
  assert.strictEqual(C.verdict(60, 47, 1.9, 10).txt, 'Value ✓');      // EV +0,3% (próg 59,8%), ostrożnie −2,9%
  assert.strictEqual(C.verdict(59, 46, 1.9, 10).txt, 'Na granicy');   // EV −1,4%
  assert.strictEqual(C.verdict(57, 44, 1.9, 10).txt, 'Na granicy');   // EV −4,7%
  assert.strictEqual(C.verdict(56, 43, 1.9, 10).txt, 'Brak value');   // EV −6,4%
  assert.strictEqual(C.verdict(60, 20, 1.9, 10).txt, 'Słabe value');  // EV dodatnie, ale ogromna niepewność (ostrożnie −9,7%)
  assert.ok(Math.abs(C.verdict(60, 56, 2.0, 10).ev - (0.6 * 2 * 0.88 - 1)) < 1e-9);
  assert.ok(Math.abs(C.verdict(60, 50, 2.0, 10).evLo - (0.585 * 2 * 0.88 - 1)) < 1e-9);
  assert.ok(/Za mało/.test(C.verdict(80, 75, 2.0, 4).txt));
  assert.strictEqual(C.verdict(80, 75, 2.0, 5).txt, 'Value ✓');      // 5 meczów już wystarcza
  // gra bez podatku (bukmacher pokrywa): ten sam typ przechodzi z „Brak value” na „Value ✓”
  C.CFG.TAX = 0;
  assert.strictEqual(C.verdict(56, 43, 1.9, 10).txt, 'Value ✓');      // EV +6,4%
  assert.strictEqual(C.payout(10, 2.0).win, 20);
  C.CFG.TAX = C.CFG.TAX_RATE;
  assert.strictEqual(C.verdict(56, 43, 1.9, 10).txt, 'Brak value');
  assert.strictEqual(C.verdict(60, 56, null, 10).txt, 'Wpisz kurs');
});
t('wypłata z podatkiem', () => {
  const p = C.payout(10, 2.94); near(p.win, 25.872, 1e-6, 'wygrana'); assert.ok(!p.big);
  const q = C.payout(10, 300); near(q.win, 10 * 0.88 * 300 * 0.9, 1e-6, 'duża wygrana −10%'); assert.ok(q.big);
});
t('data ET z czasem letnim', () => {
  assert.strictEqual(C.etDate('2026-12-03T00:30:00Z'), '2026-12-02');
  assert.strictEqual(C.etDate('2026-10-22T04:30:00Z'), '2026-10-22'); // EDT −4; przy stałym −5 wyszłoby 21.10
});
t('zegar meczu', () => {
  near(C.clockLeftMin('5:21'), 5.35, 1e-9, 'm:ss'); near(C.clockLeftMin('34.5'), 0.575, 1e-9, 'same sekundy');
  near(C.gameMinutes(4, '34.5').elapsed, 47.425, 1e-9, 'Q4 ostatnia minuta');
  assert.strictEqual(C.gameMinutes(5, '0:00').total, 53); assert.strictEqual(C.gameMinutes(5, '0:00').elapsed, 53);
  assert.strictEqual(C.gameMinutes(0, '').elapsed, 0);
});
t('escapowanie', () => { assert.strictEqual(C.esc('<b a="1">\'&'), '&lt;b a=&quot;1&quot;&gt;&#39;&amp;'); });
t('prognoza modelu z projections.json', () => {
  // P(X≤k) od k0=10: 10->0.1, 11->0.3, 12->0.6, 13->0.9, 14->1.0
  const st = { mu: 12, se: 1, k0: 10, cdf: [0.1, 0.3, 0.6, 0.9, 1.0] };
  assert.strictEqual(C.cdfAt(st, 5), 0); assert.strictEqual(C.cdfAt(st, 99), 1);
  near(C.pjOver(st, 11.5), 0.7, 1e-9, 'P(X>11,5)'); near(C.pjOver(st, 9.5), 1, 1e-9, 'poniżej k0');
  const r = C.pjModel(st, 11.5, true, null);
  near(r.p, 0.7, 1e-9, 'over'); near(r.lo, 0.4, 1e-9, 'linia +se'); near(r.hi, 0.9, 1e-9, 'linia −se');
  const u = C.pjModel(st, 11.5, false, null);
  near(u.p, 0.3, 1e-9, 'under'); assert.ok(u.lo <= u.p && u.p <= u.hi);
  // kalibracja: 70% modelu -> 62% (interpolacja między punktami mapy), poza zakresem – wartość skrajna
  const map = [[0.3, 0.32], [0.5, 0.5], [0.8, 0.66]];
  near(C.calib(map, 0.7), 0.5 + 0.16 * (0.2 / 0.3), 1e-9, 'interpolacja');
  near(C.calib(map, 0.95), 0.66, 1e-9, 'górna granica'); near(C.calib(map, 0.1), 0.32, 1e-9, 'dolna granica');
  near(C.pjModel(st, 11.5, true, map).p, C.calib(map, 0.7), 1e-9, 'skalibrowane over');
  assert.strictEqual(C.calib([], 0.42), 0.42);
});
t('kupon: Monte Carlo z korelacjami', () => {
  near(C.nppf(0.975), 1.959964, 1e-5, 'kwantyl 97,5%'); near(C.nppf(0.5), 0, 1e-9, 'mediana');
  assert.strictEqual(C.cholesky(new Float64Array([1, 1.2, 1.2, 1]), 2), null);   // niespójna macierz
  // dwa niezależne typy 60% i 50% -> ok. 30%
  const ind = C.slipSpec([{ kind: 'player', pid: '1', team: 'A', g: 'A-B', comps: [{ s: 'pts', sd: 6 }], p: 0.6, over: true },
                          { kind: 'player', pid: '2', team: 'C', g: 'C-D', comps: [{ s: 'pts', sd: 6 }], p: 0.5, over: true }], null, 100000, 1);
  const r0 = C.mcSlip(ind.spec); near(r0.p, 0.30, 0.006, 'niezależne'); near(r0.hits[0], 0.6, 0.006, 'marginalna 1');
  // ten sam gracz: punkty i zbiórki dodatnio skorelowane -> szansa kuponu wyższa niż iloczyn
  const corr = { P: { 'pts|reb': [0.5, 5000] }, T: { 'pts|pts': [-0.1, 9000] }, O: {}, PT: { pts: [0.2, 4000] }, PO: {}, TT: [0.13, 280], min_n: 300 };
  const sp = C.slipSpec([{ kind: 'player', pid: '1', team: 'A', g: 'A-B', comps: [{ s: 'pts', sd: 6 }], p: 0.5, over: true },
                         { kind: 'player', pid: '1', team: 'A', g: 'A-B', comps: [{ s: 'reb', sd: 3 }], p: 0.5, over: true }], corr, 100000, 2);
  const r1 = C.mcSlip(sp.spec); near(r1.p, 1 / 3, 0.006, 'P(Z1>0,Z2>0) przy ρ=0,5 = 1/3');
  near(r1.hits[1], 0.5, 0.006, 'marginalna bez zmian');
  // under na tym samym graczu zmienia znak zależności -> szansa niższa niż iloczyn
  sp.spec.legs[1].sign = -1; const r2 = C.mcSlip(sp.spec); near(r2.p, 1 / 6, 0.006, 'over pkt + under zb');
  // korelacja z małej próby trafia do ostrzeżeń
  const w = C.slipSpec([{ kind: 'player', pid: '1', team: 'A', g: 'A-B', comps: [{ s: 'pts', sd: 6 }], p: 0.5 },
                        { kind: 'team', team: 'B', g: 'A-B', p: 0.5 }, { kind: 'team', team: 'A', g: 'A-B', p: 0.5 }], corr, 2000, 3);
  assert.ok(w.weak.some(x => x.cat === 'punkty obu drużyn' && x.n === 280), 'mała próba TT');
  assert.ok(w.weak.some(x => x.cat === 'gracz i punkty rywala' && x.n === 0), 'brak oszacowania PO');
  // suma statystyk (PRA) i niespójne korelacje: wynik stabilny, ściąganie raportowane
  const bad = { n: 3, R: new Float64Array([1, 0.95, -0.95, 0.95, 1, 0.95, -0.95, 0.95, 1]), legs: [{ w: [[0, 1], [1, 1]], sign: 1, thr: 0 }], N: 20000, seed: 5 };
  const rb = C.mcSlip(bad); assert.ok(rb.shrink < 1 && rb.shrink > 0); near(rb.p, 0.5, 0.02, 'marginalna sumy');
});
t('rynek: marża, szansa bez marży, próg', () => {
  const m = C.market(1.9, 1.9, 0.12);
  near(m.implied, 1 / 1.9, 1e-12, 'z kursu'); near(m.margin, 2 / 1.9 - 1, 1e-12, 'marża'); near(m.fair, 0.5, 1e-12, 'bez marży');
  near(m.breakeven, 1 / (1.9 * 0.88), 1e-12, 'próg po podatku');
  const n = C.market(1.8, null, 0); assert.strictEqual(n.fair, null); near(n.breakeven, 1 / 1.8, 1e-12, 'bez podatku');
  near(C.market(1.7, 2.2, 0.12).fair, (1 / 1.7) / (1 / 1.7 + 1 / 2.2), 1e-12, 'asymetryczne kursy');
  assert.strictEqual(C.market(null, 2), null);
});
t('dystrybuanta w promilach (lżejszy projections.json)', () => {
  const nowy = { mu: 12, se: 1, k0: 10, c: [100, 300, 600, 900, 1000] };
  const stary = { mu: 12, se: 1, k0: 10, cdf: [0.1, 0.3, 0.6, 0.9, 1.0] };
  for (const L of [9.5, 10.5, 11.5, 13.5, 20.5]) near(C.pjOver(nowy, L), C.pjOver(stary, L), 1e-12, 'linia ' + L);
  near(C.pjModel(nowy, 11.5, true, null).p, 0.7, 1e-9, 'pjModel z "c"');
  assert.strictEqual(JSON.stringify(nowy).indexOf('_c'), -1);    // pamięć podręczna nie trafia do JSON
  assert.strictEqual(C.cdfList({}), null);
});
t('nazwa pliku logo drużyny', () => {
  assert.strictEqual(C.teamFile('GSW'), 'gs'); assert.strictEqual(C.teamFile('NYK'), 'ny');
  assert.strictEqual(C.teamFile('WAS'), 'wsh'); assert.strictEqual(C.teamFile('UTA'), 'utah');
  assert.strictEqual(C.teamFile('SAS'), 'sa'); assert.strictEqual(C.teamFile('NOP'), 'no');
  assert.strictEqual(C.teamFile('BOS'), 'bos'); assert.strictEqual(C.teamFile('GSW', '9'), '9');
  assert.strictEqual(C.teamFile(''), '');
});
console.log(`\n${ok} testów OK`);
