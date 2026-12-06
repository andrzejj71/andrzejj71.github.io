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
  // werdykt PO PODATKU 12% (kurs 2,00 → realnie 1,76); ostrożna szansa = p − 35% · (p − dolna granica)
  assert.strictEqual(C.verdict(62, 49, 2.0, 10).txt, 'Value ✓');      // EV +9,1%, ostrożnie +1,1%
  assert.strictEqual(C.verdict(65, 52, 1.9, 10).txt, 'Value ✓');      // EV +8,7%, ostrożnie +1,1%
  assert.strictEqual(C.verdict(63, 50, 1.9, 10).txt, 'Słabe value');  // EV +5,3%, ale ostrożnie −2,3%
  assert.strictEqual(C.verdict(60, 47, 1.9, 10).txt, 'Słabe value');  // EV +0,3%
  assert.strictEqual(C.verdict(55, 42, 2.0, 10).txt, 'Brak value');   // przed podatkiem +10%, po −3,2%
  assert.ok(Math.abs(C.verdict(60, 56, 2.0, 10).ev - (0.6 * 2 * 0.88 - 1)) < 1e-9);
  assert.ok(Math.abs(C.verdict(60, 50, 2.0, 10).evLo - (0.565 * 2 * 0.88 - 1)) < 1e-9);
  assert.ok(/Za mało/.test(C.verdict(80, 75, 2.0, 5).txt));
  assert.strictEqual(C.verdict(80, 75, 2.0, 6).txt, 'Value ✓');      // 6 meczów już wystarcza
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
console.log(`\n${ok} testów OK`);
