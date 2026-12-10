"""Testy skryptu espn_update.py (bez sieci). Uruchom: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import espn_update as E  # noqa: E402


class EtDate(unittest.TestCase):
    def test_zima_utc_minus_5(self):
        # 3 grudnia, 00:30 UTC = 2 grudnia 19:30 EST
        self.assertEqual(E.et_date("2026-12-03T00:30Z"), "2026-12-02")

    def test_lato_utc_minus_4(self):
        # 22 października, 03:30 UTC = 21 października 23:30 EDT (przy stałym −5 h wyszłoby 22:30 tego samego dnia – OK),
        # ale 04:30 UTC to już 00:30 EDT 22 października; przy −5 h byłby błędnie 21 października
        self.assertEqual(E.et_date("2026-10-22T04:30Z"), "2026-10-22")

    def test_granice_czasu_letniego_2027(self):
        # 2027: czas letni od 14 marca 7:00 UTC do 7 listopada 6:00 UTC
        self.assertEqual(E.et_offset_hours(E.datetime(2027, 3, 14, 6, 59)), -5)
        self.assertEqual(E.et_offset_hours(E.datetime(2027, 3, 14, 7, 0)), -4)
        self.assertEqual(E.et_offset_hours(E.datetime(2027, 11, 7, 5, 59)), -4)
        self.assertEqual(E.et_offset_hours(E.datetime(2027, 11, 7, 6, 0)), -5)

    def test_zly_format(self):
        self.assertEqual(E.et_date("2026-12-03"), "2026-12-03")


class PodmianaGet(unittest.TestCase):
    """Bazowa klasa: testy podmieniają E.get i przywracają je po sobie."""
    def setUp(self):
        self._get = E.get

    def tearDown(self):
        E.get = self._get


class Injuries(PodmianaGet):
    def test_awaria_espn_to_none(self):
        E.get = lambda *a, **k: None
        self.assertEqual(E.fetch_injuries(), (None, None))

    def test_id_z_linku(self):
        self.assertEqual(E.athlete_id({"links": [{"href": "https://www.espn.com/nba/player/_/id/3032977/giannis"}]}), "3032977")
        self.assertEqual(E.athlete_id({"id": 42}), "42")
        self.assertEqual(E.athlete_id({}), "")

    def test_duplikat_nazwiska_tylko_po_id(self):
        payload = {"injuries": [{"displayName": "X", "injuries": [
            {"status": "Out", "athlete": {"displayName": "John Smith", "id": "1"}, "details": {}},
            {"status": "Day-To-Day", "athlete": {"displayName": "John Smith", "id": "2"}, "details": {}}]}]}
        E.get = lambda *a, **k: payload
        by_name, by_id = E.fetch_injuries()
        self.assertNotIn("john smith", by_name)
        self.assertEqual(by_id["1"]["s"], "Out")
        self.assertEqual(by_id["2"]["s"], "Day-To-Day")


def _store():
    """Dwa mecze A–B: gracz 10 (A) i 20 (B)."""
    def g(ts, hs, as_, p10, p20):
        return {"ts": ts, "h": {"ab": "AAA", "score": hs}, "a": {"ab": "BBB", "score": as_}, "p": [
            {"id": "10", "n": "Alfa Gracz", "t": "AAA", "pos": "PG", "st": True, "min": 30, "pts": p10, "reb": 3, "ast": 5, "tpm": 2},
            {"id": "20", "n": "Beta Gracz", "t": "BBB", "pos": "C", "st": True, "min": 28, "pts": p20, "reb": 9, "ast": 1, "tpm": 0}]}
    return {"1": g("2026-11-01T00:00Z", 110, 100, 20, 15), "2": g("2026-11-05T00:00Z", 99, 105, 24, 19)}


class Events(PodmianaGet):
    def setUp(self):
        super().setUp()
        self._here = E.HERE
        import tempfile
        self.tmp = tempfile.TemporaryDirectory()
        E.HERE = Path(self.tmp.name)

    def tearDown(self):
        super().tearDown()
        E.HERE = self._here
        self.tmp.cleanup()

    def teams(self, n):
        return {str(i): {} for i in range(n)}

    def test_awaria_terminarzy_przerywa(self):
        E.get = lambda url, params=None, tries=3: None
        with self.assertRaises(E.EspnDown):
            E.load_events(self.teams(30), 2027)

    def test_niepelny_stary_sezon_nie_trafia_do_cache(self):
        ev = {"id": "9", "date": "2026-01-01T00:00Z", "competitions": [{"status": {"type": {"completed": True}}, "competitors": [
            {"homeAway": "home", "team": {"abbreviation": "AAA"}, "score": "100"}, {"homeAway": "away", "team": {"abbreviation": "BBB"}, "score": "90"}]}]}
        calls = {"n": 0}

        def fake(url, params=None, tries=3):
            calls["n"] += 1
            if params and params.get("season") == 2026 and url.endswith("/teams/1/schedule"):
                return None              # jedna drużyna z zeszłego sezonu się nie pobrała
            return {"events": [ev]}
        E.get = fake
        E.load_events(self.teams(3), 2027)
        cache = E.read_json(E.HERE / "data" / "old_events.json")
        self.assertNotIn("2026", cache)      # niepełny sezon – nie zapamiętujemy
        self.assertIn("2025", cache)         # pełny – zapamiętany


class Build(unittest.TestCase):
    def setUp(self):
        self.store = _store()
        self.teams = {"1": {"id": "1", "ab": "AAA", "logo": "aaa", "name": "Alfa"}, "2": {"id": "2", "ab": "BBB", "logo": "bbb", "name": "Beta"}}
        self.events = {gid: {"id": gid, "ts": g["ts"], "home": g["h"], "away": g["a"], "done": True, "season": 2027} for gid, g in self.store.items()}

    def test_log_w_osobnym_pliku(self):
        data = E.build(self.teams, self.events, self.store, 2027, {}, None, {"10": {"s": "Out"}})
        logs = E.split_logs(data)
        self.assertTrue(all("lg" not in p for p in data["players"]))
        self.assertEqual(len(logs["10"]), 2)
        self.assertEqual(logs["10"][0][7], "AAA")          # drużyna gracza w meczu
        self.assertEqual(data["injuries_id"]["10"]["s"], "Out")

    def test_h2h_data_w_czasie_et(self):
        # 01:50 UTC 21.10 = 21:50 ET 20.10 – w H2H ma być 20.10
        self.store["1"]["ts"] = "2026-10-21T01:50Z"
        self.events["1"]["ts"] = "2026-10-21T01:50Z"
        data = E.build(self.teams, self.events, self.store, 2027, {}, None)
        self.assertIn("20.10.2026", [g[0] for g in data["detail"]["h2h"]["AAA-BBB"]])

    def test_mecze_starego_sezonu_nie_licza_sie(self):
        self.events["1"]["season"] = 2026
        data = E.build(self.teams, self.events, self.store, 2027, {}, None)
        alfa = next(p for p in data["players"] if p["id"] == "10")
        self.assertEqual(alfa["s"]["pts"][2], [24])   # tylko mecz z bieżącego sezonu

    def test_dvpx_srednia_ligi_rowna_1(self):
        data = E.build(self.teams, self.events, self.store, 2027, {}, None)
        for grp in ("G", "C"):
            vals = [data["dvpx"][ab][grp]["pts"] for ab in data["dvpx"] if grp in data["dvpx"][ab]]
            self.assertAlmostEqual(sum(vals) / len(vals), 1.0, places=2)


def espn_summary():
    """Fragment odpowiedzi ESPN /summary (układ kolumn jak w sezonie 2025-26)."""
    labels = ["MIN", "PTS", "FG", "3PT", "FT", "REB", "AST", "TO", "STL", "BLK", "OREB", "DREB", "PF", "+/-"]
    return {"boxscore": {"players": [{"team": {"abbreviation": "GS"}, "statistics": [{"labels": labels, "athletes": [
        {"athlete": {"id": "1", "displayName": "Alfa", "position": {"abbreviation": "PG"}}, "starter": True,
         "stats": ["34", "27", "9-18", "4-9", "5-6", "6", "8", "3", "2", "1", "1", "5", "2", "+7"]},
        {"athlete": {"id": "2", "displayName": "Beta", "position": {"abbreviation": "C"}}, "starter": False,
         "didNotPlay": True, "reason": "DNP-COACH'S DECISION", "stats": []},
        {"athlete": {"id": "3", "displayName": "Gamma"}, "active": False, "stats": []}]}]}]}}


class ParseBox(unittest.TestCase):
    def test_pelne_statystyki(self):
        players, dnp = E.parse_box(espn_summary(), with_dnp=True)
        self.assertEqual(len(players), 1)
        a = players[0]
        self.assertEqual((a["t"], a["min"], a["pts"], a["reb"], a["ast"]), ("GSW", 34.0, 27, 6, 8))
        self.assertEqual((a["fgm"], a["fga"], a["tpm"], a["tpa"], a["ftm"], a["fta"]), (9, 18, 4, 9, 5, 6))
        self.assertEqual((a["stl"], a["blk"], a["to"], a["or"], a["dr"], a["pf"], a["pm"]), (2, 1, 3, 1, 5, 2, 7))
        self.assertTrue(a["st"])
        self.assertEqual([(d["id"], d["r"]) for d in dnp], [("2", "DNP-COACH'S DECISION"), ("3", "nieaktywny")])

    def test_stary_uklad_kolumn(self):
        js = espn_summary()
        st = js["boxscore"]["players"][0]["statistics"][0]
        order = ["MIN", "FG", "3PT", "FT", "OREB", "DREB", "REB", "AST", "STL", "BLK", "TO", "PF", "+/-", "PTS"]
        old = dict(zip(st["labels"], st["athletes"][0]["stats"]))
        st["labels"], st["athletes"][0]["stats"] = order, [old[k] for k in order]
        a = E.parse_box(js)[0]
        self.assertEqual((a["pts"], a["tpm"], a["to"], a["pm"]), (27, 4, 3, 7))

    def test_rekord_meczu_ma_wersje(self):
        ev = {"ts": "2026-11-01T00:00Z", "home": {"ab": "GSW", "score": 110}, "away": {"ab": "LAL", "score": 100}}
        rec = E.box_record(ev, espn_summary())
        self.assertEqual(rec["v"], E.BOX_VERSION)
        self.assertEqual(len(rec["dnp"]), 2)
        self.assertIsNone(E.box_record(ev, {"boxscore": {"players": []}}))


class Backfill(PodmianaGet):
    def setUp(self):
        super().setUp()
        import tempfile
        self._here = E.HERE
        self.tmp = tempfile.TemporaryDirectory()
        E.HERE = Path(self.tmp.name)

    def tearDown(self):
        super().tearDown()
        E.HERE = self._here
        self.tmp.cleanup()

    def test_limit_i_kolejnosc(self):
        ev = lambda i, yr, ts: {"id": str(i), "ts": ts, "season": yr, "done": True,
                                "home": {"ab": "GSW", "score": 1}, "away": {"ab": "LAL", "score": 0}}
        events = {"1": ev(1, 2027, "2026-11-01T00:00Z"), "2": ev(2, 2027, "2026-11-05T00:00Z"),
                  "3": ev(3, 2026, "2026-01-01T00:00Z"), "4": ev(4, 2026, "2026-02-01T00:00Z")}
        store = {"1": {"ts": "2026-11-01T00:00Z", "p": [{"id": "x"}]}, "2": {"ts": "2026-11-05T00:00Z", "p": [{"id": "x"}]}}
        asked = []
        E.get = lambda url, params=None, tries=3: asked.append(params["event"]) or espn_summary()
        done = E.backfill(events, 2027, store, budget=3, sleep=0)
        self.assertEqual(asked, ["2", "1", "4"])          # najpierw stare rekordy sezonu (od najnowszych), potem historia
        self.assertEqual((done["upgraded"], done["past"]), (2, 1))
        self.assertEqual(store["2"]["v"], E.BOX_VERSION)
        self.assertIn("4", E.read_json(E.HERE / "data" / "games_2026.json"))

    def test_przerywa_po_serii_bledow(self):
        events = {str(i): {"id": str(i), "ts": f"2026-01-{i:02d}T00:00Z", "season": 2026, "done": True,
                           "home": {"ab": "A", "score": 1}, "away": {"ab": "B", "score": 0}} for i in range(1, 25)}
        calls = []
        E.get = lambda url, params=None, tries=3: calls.append(1) and None
        E.backfill(events, 2027, {}, budget=100, sleep=0)
        self.assertEqual(len(calls), 10)


if __name__ == "__main__":
    unittest.main()
