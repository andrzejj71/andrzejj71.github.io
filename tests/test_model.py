"""Testy modelu (etap 1): rozkłady, silnik bez danych z przyszłości, kalibracja, raport kontuzji NBA."""
import json
import math
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from model import calibration as C  # noqa: E402
from model import dist, engine, injuries  # noqa: E402
from model.data import mark_b2b  # noqa: E402


def game(i, date, home, away, hs, as_, rows):
    return {"id": str(i), "ts": date + "T23:00Z", "date": date, "season": 2027, "home": home, "away": away,
            "hs": hs, "as": as_, "players": rows, "dnp": [], "v": 2}


def row(pid, team, pts, mins=30.0, st=True, pos="G", reb=5, ast=4, tpm=2):
    return {"id": pid, "n": "P" + pid, "t": team, "pos": pos, "st": st, "min": mins, "pts": pts, "reb": reb,
            "ast": ast, "tpm": tpm, "stl": 1, "blk": 0, "to": 2, "fga": 15, "fta": 4, "or": 1}


def season(n=12, star_pts=25):
    gs = []
    for i in range(n):
        d = f"2026-11-{i * 2 + 1:02d}"
        rows = [row("1", "AAA", star_pts + (i % 3) - 1), row("2", "AAA", 10, 24, False, "C"),
                row("3", "BBB", 15), row("4", "BBB", 8, 20, False, "F")]
        gs.append(game(i, d, "AAA", "BBB", 100 + i, 95, rows))
    mark_b2b(gs)
    return gs


class Rozklady(unittest.TestCase):
    def test_nb_srednia_i_wariancja(self):
        p = dist.pmf(20, 5, 150)
        self.assertAlmostEqual(sum(p), 1, places=4)
        self.assertAlmostEqual(sum(k * v for k, v in enumerate(p)), 20, places=2)
        self.assertAlmostEqual(sum((k - 20) ** 2 * v for k, v in enumerate(p)), 20 + 400 / 5, delta=0.5)

    def test_poisson(self):
        p = dist.pmf(3, None, 40)
        self.assertAlmostEqual(sum(k * v for k, v in enumerate(p)), 3, places=6)

    def test_mieszanka_po_minutach_ma_wieksza_wariancje(self):
        a = dist.pmf(20, 8, 120)
        b = dist.mix_pmf([(w, 20 * m / 32, 8) for m, w in dist.minute_nodes(32, 6)], 120)
        va = sum((k - 20) ** 2 * v for k, v in enumerate(a))
        vb = sum((k - 20) ** 2 * v for k, v in enumerate(b))
        self.assertGreater(vb, va)

    def test_stary_model_jak_na_stronie(self):
        # countModel strony: średnia 23, wariancja z próby -> P(>22,5) ok. 0,53
        self.assertAlmostEqual(dist.baseline_over([20, 25, 30, 18, 22], 22.5), 0.5277, places=3)


class Silnik(unittest.TestCase):
    def test_brak_prognozy_przy_malej_historii(self):
        E = engine.Engine()
        for g in season(2):
            E.update(g)
        self.assertIsNone(E.predict_means("1", {"team": "AAA", "opp": "BBB", "home": True}))

    def test_prognoza_nie_zalezy_od_przyszlosci(self):
        gs = season(12)
        E1, E2 = engine.Engine(), engine.Engine()
        for g in gs[:8]:
            E1.update(g)
        for g in gs[:8]:
            E2.update(g)
        ctx = {"team": "AAA", "opp": "BBB", "home": True, "b2b": False, "margin": 0, "absent": set()}
        a = E1.predict_means("1", ctx)
        # drugi silnik „widzi” tylko te same mecze – identyczna prognoza; dopiero update zmienia stan
        b = E2.predict_means("1", ctx)
        self.assertEqual(round(a["rates"]["pts"], 6), round(b["rates"]["pts"], 6))
        E2.update(gs[8])
        self.assertNotEqual(round(E2.predict_means("1", ctx)["rates"]["pts"], 6), round(a["rates"]["pts"], 6))

    def test_srednia_blisko_historii(self):
        E = engine.Engine({"prior_min": 15.0, "beta_def": 0.0})   # bez korekty rywala: średnia ≈ historia
        for g in season(12, star_pts=25):
            E.update(g)
        pm = E.predict_means("1", {"team": "AAA", "opp": "BBB", "home": True, "b2b": False, "margin": 0, "absent": set()})
        pmf, mu = E.stat_pmf(pm, "pts")
        self.assertTrue(22 < mu < 28, mu)
        self.assertAlmostEqual(sum(pmf), 1, places=3)
        pmf2, mu2 = E.stat_pmf(pm, "pra")
        self.assertGreater(mu2, mu)

    def test_b2b_z_dat(self):
        gs = [game(1, "2026-11-01", "AAA", "BBB", 1, 0, []), game(2, "2026-11-02", "CCC", "AAA", 1, 0, []),
              game(3, "2026-11-04", "AAA", "CCC", 1, 0, [])]
        mark_b2b(gs)
        self.assertEqual([g["b2b"].get("AAA") for g in gs], [False, True, False])


class Kalibracja(unittest.TestCase):
    def test_izotoniczna_jest_monotoniczna(self):
        ps = [i / 100 for i in range(100)] * 5
        ys = [1 if (i % 100) / 100 > 0.6 else 0 for i in range(500)]
        t = C.isotonic_fit(ps, ys, min_bin=20)
        vals = [b for _, b, _ in t]
        self.assertEqual(vals, sorted(vals))
        self.assertLess(C.isotonic_apply(t, 0.2), 0.2)
        self.assertGreater(C.isotonic_apply(t, 0.9), 0.8)

    def test_platt_skraca_nadmierna_pewnosc(self):
        ps = [0.9] * 100 + [0.1] * 100
        ys = [1] * 70 + [0] * 30 + [0] * 70 + [1] * 30
        ab = C.platt_fit(ps, ys)
        self.assertAlmostEqual(C.platt_apply(ab, 0.9), 0.7, places=2)

    def test_brier_logloss(self):
        self.assertAlmostEqual(C.brier([0.5, 0.5], [1, 0]), 0.25)
        self.assertAlmostEqual(C.logloss([0.5], [1]), math.log(2))


RAPORT = """Injury Report: 12/10/26 05:30 PM
Page 1 of 2
Game Date Game Time Matchup Team Player Name Current Status Reason
12/10/2026 07:30 (ET) CLE@MIA Cleveland Cavaliers Mitchell, Donovan Questionable Injury/Illness - Left Ankle; Sprain
Strus, Max Out
Injury/Illness - Right Foot;
Surgery
Miami Heat Jackson Jr., Jaren Probable Injury/Illness - Right Knee; Soreness
08:00 (ET) BOS@MIL Boston Celtics NOT YET SUBMITTED
Milwaukee Bucks Antetokounmpo, Giannis Doubtful Injury/Illness - Left Calf; Strain
Page 2 of 2
Lillard, Damian Available Injury/Illness - Left Achilles Tendon; Injury Management
"""


class RaportNBA(unittest.TestCase):
    def test_parsowanie(self):
        rows = injuries.parse_report_text(RAPORT)
        got = [(r["team"], r["name"], r["status"]) for r in rows]
        self.assertEqual(got, [("CLE", "Donovan Mitchell", "Questionable"), ("CLE", "Max Strus", "Out"),
                               ("MIA", "Jaren Jackson Jr.", "Probable"), ("MIL", "Giannis Antetokounmpo", "Doubtful"),
                               ("MIL", "Damian Lillard", "Available")])
        self.assertIn("Surgery", rows[1]["reason"])

    def test_laczenie_nba_przed_espn(self):
        espn = {"10": {"s": "Day-To-Day", "d": "Ankle"}, "11": {"s": "Out", "d": "Knee"}}
        players = {"10": ("Donovan Mitchell", "CLE"), "11": ("Max Strus", "CLE"), "12": ("Jaren Jackson Jr.", "MIA")}
        m = injuries.merge(espn, injuries.parse_report_text(RAPORT), players)
        self.assertEqual((m["10"]["s"], m["10"]["src"]), ("Questionable", "NBA"))
        self.assertEqual(m["12"]["s"], "Probable")
        self.assertEqual(m["11"]["src"], "NBA")

    def test_szansa_gry_z_danych(self):
        injuries.set_outcomes({})
        self.assertAlmostEqual(injuries.play_prob("Questionable"), 0.55)
        injuries.set_outcomes({"Questionable": [200, 160]})
        self.assertAlmostEqual(injuries.play_prob("Questionable"), (160 + 20 * 0.55) / 220)
        self.assertEqual(injuries.play_prob("Out"), 0.0)
        injuries.set_outcomes({})

    def test_adresy_co_15_minut(self):
        urls = injuries.candidate_urls(datetime(2026, 12, 10, 22, 40, tzinfo=timezone.utc), 3)
        self.assertTrue(urls[0].endswith("Injury-Report_2026-12-10_05_30PM.pdf"), urls[0])
        self.assertTrue(urls[1].endswith("_05_15PM.pdf"))

    def test_rozliczenie_statusow(self):
        log = {"g1": {"10": "Questionable", "11": "Doubtful", "_ts": "x"}}
        out = injuries.settle(log, {}, {"g1": {"p": [{"id": "10", "min": 30}]}})
        self.assertEqual(out, {"Questionable": [1, 1], "Doubtful": [1, 0]})
        self.assertTrue(log["g1"]["_done"])
        self.assertEqual(injuries.settle(log, out, {"g1": {"p": []}}), {"Questionable": [1, 1], "Doubtful": [1, 0]})


class ZapisPrognoz(unittest.TestCase):
    """Etap 3: prognoza zapisana przed meczem, zamrożona po starcie, rozliczona po wyniku."""

    def setUp(self):
        import tempfile
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def proj(self, ts):
        cdf = [0.1, 0.3, 0.6, 0.9, 1.0]          # P(X ≤ 20..24)
        return {"v": "2.0", "kalibracja": [], "kalibracja_stat": {},
                "mecze": {"g1": {"ts": ts, "d": "2026-12-10", "h": "AAA", "a": "BBB"}},
                "gracze": {"1": {"n": "Alfa", "t": "AAA", "g": "g1", "opp": "BBB", "min": [32.0, 4.0], "play": 1.0,
                                 "status": "", "q": 80, "stats": {"pts": {"mu": 22.0, "se": 1.0, "k0": 20, "cdf": cdf}}}}}

    def rows(self):
        return {"1": [{"pts": 21}] * 10}         # linia jak na stronie: 21 + 0,5

    def test_zapis_przed_meczem_i_zamrozenie(self):
        from model import project
        before = datetime(2026, 12, 10, 20, 0, tzinfo=timezone.utc)
        n = project.log_predictions(self.root, self.proj("2026-12-11T00:30Z"), self.rows(), before)
        self.assertEqual(n, 1)
        book = json.loads((self.root / "predictions" / "2026-12-10.json").read_text())
        mu, line, p_raw, p_cal = book["g1"]["gracze"]["1"]["s"]["pts"]
        self.assertEqual(line, 21.5)
        self.assertAlmostEqual(p_raw, 0.7)       # P(X > 21,5) = 1 − P(X ≤ 21) = 1 − 0,3
        after = datetime(2026, 12, 11, 1, 0, tzinfo=timezone.utc)
        project.freeze_started(self.root, after)
        changed = self.proj("2026-12-11T00:30Z")
        changed["gracze"]["1"]["stats"]["pts"]["cdf"] = [0.5, 0.6, 0.7, 0.9, 1.0]
        self.assertEqual(project.log_predictions(self.root, changed, self.rows(), after), 0)   # po starcie: nic
        book2 = json.loads((self.root / "predictions" / "2026-12-10.json").read_text())
        self.assertEqual(book2["g1"]["gracze"]["1"]["s"]["pts"][2], 0.7)

    def test_zapis_w_promilach(self):
        # nowy, lżejszy zapis dystrybuanty: "c" w promilach (liczby całkowite) daje ten sam wynik co "cdf"
        from model import project
        p = self.proj("2026-12-11T00:30Z")
        st = p["gracze"]["1"]["stats"]["pts"]
        st["c"] = [round(x * 1000) for x in st.pop("cdf")]
        before = datetime(2026, 12, 10, 20, 0, tzinfo=timezone.utc)
        self.assertEqual(project.log_predictions(self.root, p, self.rows(), before), 1)
        book = json.loads((self.root / "predictions" / "2026-12-10.json").read_text())
        self.assertAlmostEqual(book["g1"]["gracze"]["1"]["s"]["pts"][2], 0.7)
        self.assertEqual(project.cdf_list({"c": [2, 500, 1000]}), [0.002, 0.5, 1.0])

    def test_rozliczenie(self):
        from model import project
        now = datetime(2026, 12, 10, 20, 0, tzinfo=timezone.utc)
        project.log_predictions(self.root, self.proj("2026-12-11T00:30Z"), self.rows(), now)
        st = project.model_stats(self.root, {}, now)
        self.assertEqual((st["zapisane"], st["rozliczone"], st["oczekujace"]), (1, 0, 1))
        store = {"g1": {"p": [{"id": "1", "min": 30, "pts": 25}]}}
        st = project.model_stats(self.root, store, now)
        self.assertEqual(st["rozliczone"], 1)
        self.assertEqual(st["razem"]["trafienia"], 1.0)
        self.assertAlmostEqual(st["razem"]["brier"], 0.09, places=4)
        # gracz nie zagrał -> nie liczymy (zakład zwracany)
        st = project.model_stats(self.root, {"g1": {"p": [{"id": "1", "min": 0, "pts": 0}]}}, now)
        self.assertEqual(st["rozliczone"], 0)


class Korelacje(unittest.TestCase):
    def test_korelacje_z_danych_i_sciaganie(self):
        E = engine.Engine()
        for g in season(12):
            E.update(g)
        rho, n = E.gcorr_get("P", "pts", "reb")
        self.assertLessEqual(abs(rho), 0.95 * n / (n + engine.CORR_K) + 1e-9)
        self.assertEqual(E.gcorr_get("T", "reb", "pts"), E.gcorr_get("T", "pts", "reb"))
        E2 = engine.Engine()
        self.assertEqual(E2.gcorr_get("O", "pts", "pts"), (0.0, 0))   # brak par -> 0

    def test_para_typow_kopula(self):
        self.assertAlmostEqual(C.both_hit(0.6, 0.5, 0.0), 0.3)
        self.assertAlmostEqual(C.both_hit(0.5, 0.5, 0.5), 1 / 3, places=4)
        self.assertLess(C.both_hit(0.5, 0.5, -0.5), 0.25)
        self.assertAlmostEqual(C.nppf(0.975), 1.959964, places=5)


if __name__ == "__main__":
    unittest.main()
