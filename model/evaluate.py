"""Test historyczny (walk-forward): nowy model kontra obecny model strony, dobór parametrów.

Przebieg: mecze po kolei; przed każdym meczem prognoza ze stanu zbudowanego wyłącznie z wcześniejszych meczów,
potem aktualizacja stanu wynikiem. Zero danych z przyszłości.
Podział chronologiczny okresu oceny: pierwsze 60% – dobór parametrów (walidacja), ostatnie 40% – wynik końcowy (test).
Linia zakładu w teście: tak jak na stronie, część całkowita średniej z ostatnich 10 meczów + 0,5.

Uruchomienie: python -m model.evaluate  (zapisuje model_eval.json)
"""
import json
import math
import random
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


SLIP_STATS = ["pts", "reb", "ast", "tpm"]
PAIRS_PER_GAME = 8


LINE_OFFSETS = (-0.3, -0.15, 0.0, 0.15)   # linie względem średniej z 10 meczów (jak alternatywne linie bukmacherów)


def walk(games, params, start_idx, stats=EVAL_STATS, disp_by_stat=None, slips=None, offsets=(0.0,)):
    """Zwraca listę ocen: (indeks meczu, statystyka, p_model, p_stary, trafienie, logp_model, logp_stary).
    slips (lista) – dopisywane są pary typów z tego samego meczu: (indeks, kategoria, ρ, n, p1, p2, oba_weszły)."""
    rng = random.Random(7)
    E = Engine(params)
    if disp_by_stat:
        E.disp_by_stat = dict(disp_by_stat)
    last10 = defaultdict(lambda: deque(maxlen=10))     # (pid, sezon) -> ostatnie mecze (stary model)
    slips_legs = {}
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
                legs = slips_legs.setdefault(gi, []) if slips is not None else None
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
                        lp_new = math.log(max(pmf[x] if x < len(pmf) else 0.0, 1e-6))
                        lp_old = math.log(max(dist.baseline_pmf_at(vals, x), 1e-6))
                        m10 = sum(vals) / len(vals)
                        seen = set()
                        for off in offsets:
                            line = math.floor(m10 * (1 + off)) + 0.5
                            if line < 0 or line in seen:
                                continue
                            seen.add(line)
                            k = int(line)
                            p_new = 1.0 - sum(pmf[:k + 1])
                            p_old = dist.baseline_over(vals, line)
                            out.append((gi, key, p_new, p_old, 1 if x > line else 0, lp_new, lp_old, off))
                            if off == 0.0 and legs is not None and key in SLIP_STATS:
                                legs.append((r["id"], ab, key, p_new, 1 if x > line else 0))
            if slips is not None:
                legs = slips_legs.pop(gi, [])
                if len(legs) >= 2:
                    for _ in range(PAIRS_PER_GAME):
                        a, b = rng.sample(legs, 2)
                        if a[0] == b[0] and a[2] == b[2]:
                            continue
                        cat = "P" if a[0] == b[0] else ("T" if a[1] == b[1] else "O")
                        rho, n = E.gcorr_get(cat, a[2], b[2])
                        slips.append((gi, cat, rho, n, a[3], b[3], a[4] * b[4]))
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
        bn = sum((p - y) ** 2 for _, _, p, _, y, *_ in rs) / n
        bo = sum((q - y) ** 2 for _, _, _, q, y, *_ in rs) / n
        eps = 1e-6
        ln = -sum(y * math.log(max(p, eps)) + (1 - y) * math.log(max(1 - p, eps)) for _, _, p, _, y, *_ in rs) / n
        lo = -sum(y * math.log(max(q, eps)) + (1 - y) * math.log(max(1 - q, eps)) for _, _, _, q, y, *_ in rs) / n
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


def slip_report(pairs, calib_map=None):
    """Kupony z dwóch typów z tego samego meczu: szansa „niezależna” (mnożenie) kontra z korelacją (kopuła)."""
    if not pairs:
        return None
    cal = (lambda p: calibration.isotonic_apply(calib_map, p)) if calib_map else (lambda p: p)
    ind, cor, ys = [], [], []
    by_cat = defaultdict(lambda: [[], [], []])
    for _, cat, rho, n, p1, p2, y in pairs:
        p1, p2 = cal(p1), cal(p2)
        a, b = p1 * p2, calibration.both_hit(p1, p2, rho)
        ind.append(a)
        cor.append(b)
        ys.append(y)
        by_cat[cat][0].append(a)
        by_cat[cat][1].append(b)
        by_cat[cat][2].append(y)

    def m(ps, ys_):
        return {"n": len(ys_), "sr_szansa": round(sum(ps) / len(ps), 4), "trafienia": round(sum(ys_) / len(ys_), 4),
                "brier": round(calibration.brier(ps, ys_), 5), "logloss": round(calibration.logloss(ps, ys_), 5)}
    out = {"niezalezne": m(ind, ys), "z_korelacja": m(cor, ys), "wg_kategorii": {}}
    for cat, (a, b, y) in by_cat.items():
        out["wg_kategorii"][cat] = {"niezalezne": m(a, y), "z_korelacja": m(b, y)}
    return out


def strategies(test_rows, pairs, calib_map, odds=1.87, tax=0.12):
    """Proste strategie na historii (część testowa). ROI liczone przy ZAŁOŻONYM stałym kursie – nie ma
    historycznych kursów bukmacherów, więc to symulacja, a nie wynik prawdziwych zakładów."""
    cal = (lambda p: calibration.isotonic_apply(calib_map, p)) if calib_map else (lambda p: p)
    out = []
    for thr in (0.55, 0.6, 0.65):
        sel = [r for r in test_rows if r[1] in SLIP_STATS and cal(r[2]) >= thr]
        if not sel:
            continue
        hits = sum(r[4] for r in sel)
        roi = (hits * odds * (1 - tax) - len(sel)) / len(sel)
        out.append({"nazwa": f"Pojedyncze typy z szansą ≥ {int(thr * 100)}%", "n": len(sel),
                    "sr_szansa": round(sum(cal(r[2]) for r in sel) / len(sel), 4), "trafienia": round(hits / len(sel), 4),
                    "roi_przy_kursie": odds, "roi": round(roi, 4)})
    for thr in (0.55, 0.6):
        sel = [x for x in pairs if cal(x[4]) >= thr and cal(x[5]) >= thr]
        if not sel:
            continue
        hits = sum(x[6] for x in sel)
        pc = [calibration.both_hit(cal(x[4]), cal(x[5]), x[2]) for x in sel]
        odds2 = odds * odds
        roi = (hits * odds2 * (1 - tax) - len(sel)) / len(sel)
        out.append({"nazwa": f"Kupony 2 typy z jednego meczu, oba ≥ {int(thr * 100)}%", "n": len(sel),
                    "sr_szansa": round(sum(pc) / len(pc), 4), "trafienia": round(hits / len(sel), 4),
                    "roi_przy_kursie": round(odds2, 2), "roi": round(roi, 4)})
    return out


def per_stat_calibration(valid, test):
    """Dla każdej statystyki: mapa izotoniczna i Platt dopasowane na walidacji; wybór lepszej na walidacji
    (kroswalidacja w czasie: pierwsza połowa dopasowuje, druga ocenia), raport na teście."""
    out = {}
    stats = sorted({r[1] for r in valid})
    for st in stats:
        v = [r for r in valid if r[1] == st]
        t = [r for r in test if r[1] == st]
        if len(v) < 400 or len(t) < 100:
            continue
        half = len(v) // 2
        fit_a, chk_a = v[:half], v[half:]
        iso_a = calibration.isotonic_fit([r[2] for r in fit_a], [r[4] for r in fit_a], min_bin=150)
        pl_a = calibration.platt_fit([r[2] for r in fit_a], [r[4] for r in fit_a])
        ys = [r[4] for r in chk_a]
        ll_raw = calibration.logloss([r[2] for r in chk_a], ys)
        ll_iso = calibration.logloss([calibration.isotonic_apply(iso_a, r[2]) for r in chk_a], ys)
        ll_pl = calibration.logloss([calibration.platt_apply(pl_a, r[2]) for r in chk_a], ys)
        method = min((ll_raw, "brak"), (ll_iso, "isotonic"), (ll_pl, "platt"))[1]
        iso = calibration.isotonic_fit([r[2] for r in v], [r[4] for r in v], min_bin=150)
        pl = calibration.platt_fit([r[2] for r in v], [r[4] for r in v])
        f = {"isotonic": lambda p: calibration.isotonic_apply(iso, p), "platt": lambda p: calibration.platt_apply(pl, p),
             "brak": lambda p: p}[method]
        yt = [r[4] for r in t]
        raw = [r[2] for r in t]
        out[st] = {"metoda": method, "n_walidacja": len(v), "n_test": len(t),
                   "test_surowy": {"brier": round(calibration.brier(raw, yt), 5), "logloss": round(calibration.logloss(raw, yt), 5)},
                   "test_skalibrowany": {"brier": round(calibration.brier([f(p) for p in raw], yt), 5),
                                         "logloss": round(calibration.logloss([f(p) for p in raw], yt), 5)}}
    return out


def live_maps(rows, per_stat):
    """Mapy kalibracji na żywo (dopasowane na całej historii ocen) w jednym formacie [[p, p_skalib.], …]:
    metoda wybrana dla statystyki na walidacji; Platt zapisany jako gęsta tabela punktów."""
    maps = {}
    for st, info in per_stat.items():
        rs = [r for r in rows if r[1] == st]
        if info["metoda"] == "isotonic":
            maps[st] = [[a, b] for a, b, _ in calibration.isotonic_fit([r[2] for r in rs], [r[4] for r in rs], min_bin=150)]
        elif info["metoda"] == "platt":
            ab = calibration.platt_fit([r[2] for r in rs], [r[4] for r in rs])
            maps[st] = [[x / 50, round(calibration.platt_apply(ab, x / 50), 4)] for x in range(1, 50)]
        else:
            maps[st] = []                     # bez korekty – surowa szansa była najlepsza
    return maps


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
    pairs = []
    rows, E_end = walk(games, params, start_idx, EVAL_STATS, disp, slips=pairs, offsets=LINE_OFFSETS)
    test = [r for r in rows if r[0] >= split_idx]
    valid = [r for r in rows if r[0] < split_idx]
    # kalibracja: dopasowana na walidacji, oceniona na teście (nigdy na tych samych prognozach)
    iso_v = calibration.isotonic_fit([r[2] for r in valid], [r[4] for r in valid], min_bin=100)
    ys = [r[4] for r in test]
    raw = [r[2] for r in test]
    cal = [calibration.isotonic_apply(iso_v, p) for p in raw]
    old = [r[3] for r in test]
    test_cal = [(r[0], r[1], c) + tuple(r[3:]) for r, c in zip(test, cal)]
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
        "kalibracja_wg_linii": {str(off): {"stary": calib_table([r for r in test if r[7] == off], 3),
                                           "nowy": calib_table([r for r in test_cal if r[7] == off], 2)}
                                for off in LINE_OFFSETS},
        "kalibracja_wg_statystyki": (pst := per_stat_calibration(valid, test)),
        "kalibracja_mapy_stat": live_maps(rows, pst),
        "kupony_test": slip_report([x for x in pairs if x[0] >= split_idx], iso_v),
        "strategie_test": strategies(test, [x for x in pairs if x[0] >= split_idx], iso_v),
        "kalibracja_wykres_test": calib_table(test_cal, 2, edges=tuple(i / 20 for i in range(21))[:-1] + (1.0001,)),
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
