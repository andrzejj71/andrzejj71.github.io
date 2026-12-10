"""Test historyczny (walk-forward): nowy model kontra obecny model strony, dobór parametrów.

Przebieg: mecze po kolei; przed każdym meczem prognoza ze stanu zbudowanego wyłącznie z wcześniejszych meczów,
potem aktualizacja stanu wynikiem. Zero danych z przyszłości.
Podział chronologiczny okresu oceny: pierwsze 60% – dobór parametrów (walidacja), ostatnie 40% – wynik końcowy (test).
Linia zakładu w teście: tak jak na stronie, część całkowita średniej z ostatnich 10 meczów + 0,5.

Uruchomienie: python -m model.evaluate  (zapisuje model_eval.json)
"""
import json
import math
import sys
import time
from collections import defaultdict, deque
from pathlib import Path

from . import MODEL_VERSION, calibration, dist
from .data import load_history
from .engine import COMBOS, Engine, STATS

EVAL_STATS = ["pts", "reb", "ast", "tpm", "stl", "blk", "to", "pr", "pa", "ra", "pra"]
TUNE_STATS = ["pts", "reb", "ast", "tpm"]
MIN_PREV = 5            # tyle wcześniejszych meczów gracza w sezonie, żeby go oceniać (jak na stronie)
MIN_MINUTES = 15.0      # oceniamy graczy rotacji (średnio ≥ 15 min w ostatnich meczach)
VALID_SHARE = 0.6


def value(row, key):
    comps = COMBOS.get(key, [key])
    vals = [row.get(c) for c in comps]
    return None if any(v is None for v in vals) else sum(vals)


def walk(games, params, start_idx, stats=EVAL_STATS, disp_by_stat=None):
    """Zwraca listę ocen: (indeks meczu, statystyka, p_model, p_stary, trafienie, logp_model, logp_stary)."""
    E = Engine(params)
    if disp_by_stat:
        E.disp_by_stat = dict(disp_by_stat)
    last10 = defaultdict(lambda: deque(maxlen=10))     # (pid, sezon) -> ostatnie mecze (stary model)
    out = []
    for gi, g in enumerate(games):
        if gi >= start_idx:
            teams = {g["home"]: g["away"], g["away"]: g["home"]}
            by_team = defaultdict(list)
            for r in g["players"]:
                if r.get("min", 0) > 0:
                    by_team[r["t"]].append(r)
            for ab, rows in by_team.items():
                if ab not in teams:
                    continue
                home = ab == g["home"]
                ctx = {"team": ab, "opp": teams[ab], "home": home, "b2b": g["b2b"].get(ab, False),
                       "margin": E.expected_margin(ab, teams[ab], home), "absent": E.known_absent(ab, rows)}
                for r in rows:
                    hist = last10[(r["id"], g["season"])]
                    if len(hist) < MIN_PREV:
                        continue
                    if sum(h["min"] for h in hist) / len(hist) < MIN_MINUTES:
                        continue
                    ps = E.players.get(r["id"])
                    if ps is None or ps.team != ab:
                        continue
                    pm = E.predict_means(r["id"], ctx)
                    if not pm:
                        continue
                    for key in stats:
                        x = value(r, key)
                        vals = [value(h, key) for h in hist]
                        if x is None or any(v is None for v in vals):
                            continue
                        res = E.stat_pmf(pm, key)
                        if not res:
                            continue
                        pmf, _ = res
                        line = math.floor(sum(vals) / len(vals)) + 0.5
                        k = int(line)
                        p_new = 1.0 - sum(pmf[:k + 1])
                        p_old = dist.baseline_over(vals, line)
                        lp_new = math.log(max(pmf[x] if x < len(pmf) else 0.0, 1e-6))
                        lp_old = math.log(max(dist.baseline_pmf_at(vals, x), 1e-6))
                        out.append((gi, key, p_new, p_old, 1 if x > line else 0, lp_new, lp_old))
        E.update(g)
        for r in g["players"]:
            if r.get("min", 0) > 0:
                last10[(r["id"], g["season"])].append(r)
    return out, E


def summarize(rows):
    def agg(rs):
        n = len(rs)
        if not n:
            return None
        bn = sum((p - y) ** 2 for _, _, p, _, y, _, _ in rs) / n
        bo = sum((q - y) ** 2 for _, _, _, q, y, _, _ in rs) / n
        eps = 1e-6
        ln = -sum(y * math.log(max(p, eps)) + (1 - y) * math.log(max(1 - p, eps)) for _, _, p, _, y, _, _ in rs) / n
        lo = -sum(y * math.log(max(q, eps)) + (1 - y) * math.log(max(1 - q, eps)) for _, _, _, q, y, _, _ in rs) / n
        return {"n": n, "trafienia": round(sum(r[4] for r in rs) / n, 4),
                "brier_nowy": round(bn, 5), "brier_stary": round(bo, 5),
                "logloss_nowy": round(ln, 5), "logloss_stary": round(lo, 5),
                "logscore_nowy": round(-sum(r[5] for r in rs) / n, 4), "logscore_stary": round(-sum(r[6] for r in rs) / n, 4),
                "sr_szansa_nowy": round(sum(r[2] for r in rs) / n, 4), "sr_szansa_stary": round(sum(r[3] for r in rs) / n, 4)}

    by = defaultdict(list)
    for r in rows:
        by[r[1]].append(r)
    return {k: agg(v) for k, v in sorted(by.items())}


def calib_table(rows, which=2, edges=(0, .3, .4, .45, .5, .55, .6, .65, .7, .8, 1.0001)):
    """Tabela kalibracji: przedział szansy -> liczba prognoz, trafienia, rzeczywista skuteczność."""
    out = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        rs = [r for r in rows if lo <= r[which] < hi]
        if rs:
            hits = sum(r[4] for r in rs)
            out.append({"od": lo, "do": min(hi, 1.0), "n": len(rs), "trafienia": hits,
                        "skutecznosc": round(hits / len(rs), 4), "sr_szansa": round(sum(r[which] for r in rs) / len(rs), 4)})
    return out


def objective(rows):
    """Średni log score (ujemny log prawdopodobieństwa faktycznego wyniku) – im niższy, tym lepiej."""
    rs = [r for r in rows if r[1] in TUNE_STATS]
    return -sum(r[5] for r in rs) / max(len(rs), 1)


def tune(games, start_idx, split_idx, log=print):
    """Dobór parametrów po kolei (coordinate descent) wyłącznie na części walidacyjnej."""
    grid = {
        "prior_min": [15.0, 40.0, 120.0, 300.0],
        "hl_rate": [10.0, 20.0, 40.0, 80.0],
        "hl_min": [4.0, 8.0, 16.0],
        "beta_def": [0.0, 0.5, 1.0],
        "beta_pace": [0.0, 1.0],
        "use_tm": [0.0, 1.0],
        "season_carry": [0.25, 0.5, 0.8],
    }
    best = {}
    rows, _ = walk(games[:split_idx], best, start_idx, TUNE_STATS)
    best_score = objective(rows)
    log(f"  start: {best_score:.4f}")
    for name, values in grid.items():
        for v in values:
            trial = dict(best, **{name: v})
            if trial == best:
                continue
            rows, _ = walk(games[:split_idx], trial, start_idx, TUNE_STATS)
            sc = objective(rows)
            if sc < best_score - 1e-4:
                best, best_score = trial, sc
                log(f"  {name}={v}: {sc:.4f} ✓")
    # rozkład na statystykę: ujemny dwumianowy czy Poisson
    disp = {}
    for s in STATS:
        rows_nb, _ = walk(games[:split_idx], best, start_idx, [s], disp)
        rows_po, _ = walk(games[:split_idx], best, start_idx, [s], dict(disp, **{s: "pois"}))
        if rows_nb and rows_po:
            a = -sum(r[5] for r in rows_nb) / len(rows_nb)
            b = -sum(r[5] for r in rows_po) / len(rows_po)
            disp[s] = "pois" if b < a - 1e-4 else "nb"
    return best, disp, best_score


def main(root=".", year=None):
    sys.path.insert(0, str(root))
    from espn_update import season_year  # noqa: WPS433 – tylko przy uruchomieniu z wiersza poleceń
    year = year or season_year()
    t0 = time.time()
    games = load_history(root, year)
    if len(games) < 120:
        print("Za mało meczów do testu historycznego.")
        return None
    start_idx = min(150, len(games) // 4)          # rozgrzewka: model musi mieć historię
    split_idx = start_idx + int((len(games) - start_idx) * VALID_SHARE)
    print(f"Mecze: {len(games)} ({games[0]['date']} – {games[-1]['date']}), ocena od {start_idx}, test od {split_idx}")
    params, disp, sc = tune(games, start_idx, split_idx)
    rows, _ = walk(games, params, start_idx, EVAL_STATS, disp)
    test = [r for r in rows if r[0] >= split_idx]
    valid = [r for r in rows if r[0] < split_idx]
    # kalibracja: dopasowana na walidacji, oceniona na teście (nigdy na tych samych prognozach)
    iso_v = calibration.isotonic_fit([r[2] for r in valid], [r[4] for r in valid], min_bin=100)
    ys = [r[4] for r in test]
    raw = [r[2] for r in test]
    cal = [calibration.isotonic_apply(iso_v, p) for p in raw]
    old = [r[3] for r in test]
    test_cal = [(r[0], r[1], c, r[3], r[4], r[5], r[6]) for r, c in zip(test, cal)]
    calib_eval = {name: {"brier": round(calibration.brier(q, ys), 5), "logloss": round(calibration.logloss(q, ys), 5)}
                  for name, q in (("nowy_surowy", raw), ("nowy_skalibrowany", cal), ("stary", old))}
    # mapa używana na żywo: dopasowana na całej historii ocen (wszystkie są wcześniejsze niż przyszłe mecze)
    iso_live = calibration.isotonic_fit([r[2] for r in rows], [r[4] for r in rows], min_bin=100)
    report = {
        "wersja_modelu": MODEL_VERSION,
        "utworzono": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "mecze": len(games), "okres": [games[0]["date"], games[-1]["date"]],
        "okres_testu": [games[split_idx]["date"], games[-1]["date"]],
        "parametry": params, "rozklad": disp,
        "test": summarize(test), "walidacja": summarize(valid),
        "kalibracja_test_nowy": calib_table(test, 2), "kalibracja_test_stary": calib_table(test, 3),
        "kalibracja_test_po_korekcie": calib_table(test_cal, 2), "kalibracja_ocena": calib_eval,
        "kalibracja_mapa": [[a, b] for a, b, _ in iso_live], "kalibracja_n": len(rows),
        "czas_s": round(time.time() - t0, 1),
    }
    Path(root, "model_eval.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(report["test"], ensure_ascii=False, indent=1))
    return report


def age_hours(path):
    """Wiek raportu w godzinach według pola „utworzono” (czas modyfikacji pliku po checkout jest zawsze „teraz”)."""
    import calendar
    try:
        made = json.loads(Path(path).read_text(encoding="utf-8"))["utworzono"]
        return (time.time() - calendar.timegm(time.strptime(made, "%Y-%m-%dT%H:%M:%SZ"))) / 3600
    except Exception:
        return float("inf")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--if-older", type=float, default=0, help="uruchom tylko, gdy model_eval.json jest starszy niż tyle godzin")
    a = ap.parse_args()
    if a.if_older and age_hours("model_eval.json") < a.if_older:
        print(f"Test historyczny z ostatnich {a.if_older:.0f} h – pomijam.")
        sys.exit(0)
    main()
