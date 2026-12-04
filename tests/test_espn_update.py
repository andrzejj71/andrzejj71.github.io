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


class Injuries(unittest.TestCase):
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

    def test_dvpx_srednia_ligi_rowna_1(self):
        data = E.build(self.teams, self.events, self.store, 2027, {}, None)
        for grp in ("G", "C"):
            vals = [data["dvpx"][ab][grp]["pts"] for ab in data["dvpx"] if grp in data["dvpx"][ab]]
            self.assertAlmostEqual(sum(vals) / len(vals), 1.0, places=2)


if __name__ == "__main__":
    unittest.main()
