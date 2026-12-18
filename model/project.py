"""Prognozy na najbliższe mecze -> projections.json (czytane przez stronę).

Dla każdego gracza rotacji drużyn grających w ciągu najbliższych 40 godzin:
przewidywane minuty, szansa gry (status kontuzji), rozkład wyniku dla każdej statystyki (dystrybuanta),
składowe prognozy (tempo, rywal, back-to-back, powrót, nieobecni koledzy) i średnie z sezonu / 5 / 10 / 15 meczów.
"""
import json
import math
import time
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import MODEL_VERSION, calibration
from .data import load_history
from .engine import COMBOS, CORE_MIN, CORR_STATS, Engine, STATS
from .injuries import play_prob, status_label
from .timeutil import days_between, et_date

ALL_KEYS = STATS + list(COMBOS)
HORIZON_H = 40
MIN_SHOW = 8.0          # pomijamy graczy z przewidywanymi minutami poniżej tego progu (chyba że mają status)


def _val(row, key):
    comps = COMBOS.get(key, [key])
    vals = [row.get(c) for c in comps]
    return None if any(v is None for v in vals) else sum(vals)


def averages(rows, opp):
    """Średnie: sezon, ostatnie 5, 10, 15, dom, wyjazd, przeciw rywalowi (+ liczba meczów z nim)."""
    out = {}
    for key in ALL_KEYS:
        vals = [(_val(r, key), r) for r in rows]
        vals = [(v, r) for v, r in vals if v is not None]
        if not vals:
            continue

        def m(sel):
            sel = [v for v, _ in sel]
            return round(sum(sel) / len(sel), 1) if sel else None
        vs = [(v, r) for v, r in vals if r["_opp"] == opp]
        out[key] = [m(vals), m(vals[-5:]), m(vals[-10:]), m(vals[-15:]),
                    m([x for x in vals if x[1]["_home"]]), m([x for x in vals if not x[1]["_home"]]), m(vs), len(vs)]
    return out


def quality(n_season, sd_min, mu_min, status, n_total):
    """Prosta ocena jakości danych (0–100) – rozwijana w etapie 4. Nie zmienia prognozy, tylko ją opisuje."""
    q = 100.0
    if n_season < 5:
        q -= 35
    elif n_season < 10:
        q -= 15
    if n_total < 15:
        q -= 10
    cv = sd_min / max(mu_min, 1.0)
    q -= min(30.0, max(0.0, (cv - 0.15) * 100))
    if status in ("Questionable", "Day-To-Day", "Doubtful"):
        q -= 25
    elif status == "Probable":
        q -= 5
    q = max(0.0, min(100.0, q))
    lab = "bardzo dobra" if q >= 80 else "dobra" if q >= 60 else "średnia" if q >= 40 else "słaba"
    return round(q), lab


def cal_p(p, key, calib, calib_stat):
    """Szansa po kalibracji: mapa dla statystyki (pusta = bez korekty), inaczej mapa wspólna."""
    if calib_stat and key in calib_stat:
        m = calib_stat[key]
        return calibration.isotonic_apply(m, p) if m else p
    return calibration.isotonic_apply(calib, p) if calib else p


def correlations(E):
    """Korelacje do symulacji kuponu: wartość ściągnięta do 0 i liczba par, z których ją oszacowano."""
    out = {"P": {}, "T": {}, "O": {}, "PT": {}, "PO": {}}
    for cat in ("P", "T", "O"):
        for i, a in enumerate(CORR_STATS):
            for b in CORR_STATS[i if cat != "P" else i + 1:]:
                rho, n = E.gcorr_get(cat, a, b)
                if n:
                    out[cat][a + "|" + b] = [round(rho, 3), n]
    for cat in ("PT", "PO"):
        for a in CORR_STATS:
            rho, n = E.gcorr_get(cat, a, "pts")
            if n:
                out[cat][a] = [round(rho, 3), n]
    rho, n = E.gcorr_get("TT", "pts", "pts")
    out["TT"] = [round(rho, 3), n]
    out["min_n"] = 300
    return out


def cdf_list(S):
    """Dystrybuanta statystyki jako ułamki 0–1 (nowy zapis "c" w promilach albo starszy "cdf")."""
    if S.get("c"):
        return [x / 1000 for x in S["c"]]
    return S.get("cdf") or []


def build_projections(root, year, events, injuries, params=None, disp=None, calib=None, now=None, games=None,
                      calib_stat=None):
    """events: słownik meczów (jak w espn_update); injuries: {pid: {"s": status, "src": "NBA"/"ESPN", "d": powód}}."""
    now = now or datetime.now(timezone.utc)
    games = games if games is not None else load_history(root, year)
    E = Engine(params)
    if disp:
        E.disp_by_stat = dict(disp)
    for g in games:
        E.update(g)
    # bieżący sezon: wiersze graczy do średnich
    rows_by_pid = defaultdict(list)
    for g in games:
        if g["season"] != year:
            continue
        for r in g["players"]:
            if r.get("min", 0) > 0:
                opp = g["away"] if r["t"] == g["home"] else g["home"]
                rows_by_pid[r["id"]].append(dict(r, _opp=opp, _home=r["t"] == g["home"], _date=g["date"]))

    limit = now + timedelta(hours=HORIZON_H)
    upcoming = []
    for e in events.values():
        if e.get("season") != year or e.get("done"):
            continue
        try:
            ts = datetime.fromisoformat(str(e["ts"]).replace("Z", "+00:00"))
        except ValueError:
            continue
        if now - timedelta(hours=3) <= ts <= limit:
            upcoming.append((ts, e))
    upcoming.sort(key=lambda x: x[0])
    seen_team = set()
    out_games, out_players = {}, {}
    for ts, e in upcoming:
        h, a = e["home"]["ab"], e["away"]["ab"]
        if h in seen_team or a in seen_team:
            continue                     # tylko najbliższy mecz drużyny
        seen_team.update((h, a))
        date = et_date(e["ts"])
        th, ta = E.team_points(h, a, True), E.team_points(a, h, False)
        out_games[e["id"]] = {"ts": e["ts"], "d": date, "h": h, "a": a,
                              "pts": {h: [round(th[0], 1), round(th[1], 1)], a: [round(ta[0], 1), round(ta[1], 1)]}}
        for ab, opp, home in ((h, a, True), (a, h, False)):
            T = E.team(ab)
            b2b = bool(T.last_date) and days_between(T.last_date, date) == 1
            roster = [ps for ps in E.players.values() if ps.team == ab and ps.season == year and ps.n >= 3]
            # kto prawdopodobnie nie zagra: status kontuzji (szansa gry < 50%)
            absent, notes = set(), []
            for ps in roster:
                inj = injuries.get(ps.pid)
                if inj and play_prob(inj.get("s")) < 0.5 and ps.pid in T.core:
                    absent.add(ps.pid)
            margin = E.expected_margin(ab, opp, home)
            ctx = {"team": ab, "opp": opp, "home": home, "b2b": b2b, "margin": margin, "absent": absent}
            for ps in roster:
                inj = injuries.get(ps.pid) or {}
                st = inj.get("s", "")
                pp = play_prob(st)
                pm = E.predict_means(ps.pid, ctx)
                if not pm:
                    continue
                mu_m, sd_m = pm["min"]
                if mu_m < MIN_SHOW and not st:
                    continue
                stats = {}
                for key in ALL_KEYS:
                    res = E.stat_pmf(pm, key)
                    if not res:
                        continue
                    pmf, mu = res
                    # zwięzły zapis: dystrybuanta od k0 (wcześniej ≈ 0) do momentu, gdy ≈ 1,
                    # w promilach jako liczby całkowite ("c": 0–1000) – plik o ok. 17% mniejszy niż ułamki
                    cdf, acc, k0 = [], 0.0, None
                    for k, v in enumerate(pmf):
                        acc += v
                        if k0 is None:
                            if acc < 0.0005:
                                continue
                            k0 = k
                        cdf.append(int(round(min(acc, 1.0) * 1000)))
                        if acc >= 0.9995:
                            break
                    var = sum((k - mu) ** 2 * v for k, v in enumerate(pmf))
                    comps = COMBOS.get(key, [key])
                    n_eff = max(1.0, min(ps.m[c].n_eff() for c in comps))
                    stats[key] = {"mu": round(mu, 2), "se": round(math.sqrt(var / n_eff), 2), "k0": k0 or 0, "c": cdf}
                rows = rows_by_pid.get(ps.pid, [])
                q, ql = quality(len(rows), sd_m, mu_m, status_label(st), ps.n)
                fx_def = {s: round(f["rywal"], 3) for s, f in pm["fx"].items()}
                fx_tm = {s: round(f["koledzy"], 3) for s, f in pm["fx"].items() if abs(f["koledzy"] - 1) > 0.005}
                out_players[ps.pid] = {
                    "n": ps.name, "t": ab, "g": e["id"], "opp": opp, "home": home, "b2b": b2b,
                    "min": [round(mu_m, 1), round(sd_m, 1)], "min_base": round(pm["base_min"], 1),
                    "fx_min": {k: round(v, 3) for k, v in pm["fx_min"].items()},
                    "pace": round(pm["pace"], 3), "rywal": fx_def, "koledzy": fx_tm,
                    "status": status_label(st), "src": inj.get("src", ""), "play": round(pp, 2),
                    "stats": stats, "avg": averages(rows, opp), "ns": len(rows), "q": q, "ql": ql,
                    "absent": sorted(E.players[t].name for t in absent if t in E.players),
                }
    return {
        "_rows": rows_by_pid,
        "v": MODEL_VERSION, "utworzono": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "parametry": E.p, "rozklad": E.disp_by_stat, "kalibracja": calib or [], "kalibracja_stat": calib_stat or {},
        "korelacje": correlations(E),
        "mecze": out_games, "gracze": out_players,
        "liga": {"tempo": round(E.league_pace(), 2),
                 "phi": {s: (round(E.phi(s), 2) if E.phi(s) else None) for s in STATS},
                 "b2b_minuty": round(E.league.b2b.factor(150), 3), "b2b_n": E.league.b2b.n,
                 "powrot_minuty": round(E.league.ret1.factor(40), 3), "powrot_n": E.league.ret1.n},
    }


def write(root, data):
    data = {k: v for k, v in data.items() if not k.startswith("_")}
    p = Path(root) / "projections.json"
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    tmp.replace(p)


# ---------- zapis prognoz przed meczem i rozliczanie po meczu ----------
LOG_STATS = ["pts", "reb", "ast", "tpm", "stl", "blk", "to", "pr", "pa", "ra", "pra"]


def proxy_line(rows, key):
    """Linia jak domyślna na stronie: część całkowita średniej z ostatnich 10 meczów + 0,5."""
    vals = [_val(r, key) for r in rows[-10:]]
    vals = [v for v in vals if v is not None]
    if len(vals) < 5:
        return None
    return math.floor(sum(vals) / len(vals)) + 0.5


def log_predictions(root, proj, rows_by_pid, now):
    """predictions/<data ET>.json: ostatnia prognoza sprzed rozpoczęcia meczu. Po starcie meczu wpis jest
    zamrożony – nigdy go już nie zmieniamy (żadnego „poprawiania” historii)."""
    root = Path(root)
    by_date = defaultdict(dict)
    for gid, g in proj["mecze"].items():
        try:
            ts = datetime.fromisoformat(str(g["ts"]).replace("Z", "+00:00"))
        except ValueError:
            continue
        if now >= ts:
            continue
        by_date[g["d"]][gid] = g
    written = 0
    for d, gms in by_date.items():
        path = root / "predictions" / f"{d}.json"
        try:
            book = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        except ValueError:
            book = {}
        for gid, g in gms.items():
            if book.get(gid, {}).get("zamrozone"):
                continue
            pl = {}
            for pid, P in proj["gracze"].items():
                if P["g"] != gid or P["min"][0] < 10:
                    continue
                st = {}
                for key in LOG_STATS:
                    S = P["stats"].get(key)
                    line = proxy_line(rows_by_pid.get(pid, []), key)
                    if not S or line is None:
                        continue
                    k = int(line) - S["k0"]
                    cl = cdf_list(S)
                    c = 0.0 if k < 0 else (1.0 if k >= len(cl) else cl[k])
                    p_raw = 1 - c
                    p_cal = cal_p(p_raw, key, proj.get("kalibracja"), proj.get("kalibracja_stat"))
                    st[key] = [S["mu"], line, round(p_raw, 4), round(p_cal, 4)]
                if st:
                    pl[pid] = {"n": P["n"], "t": P["t"], "opp": P["opp"], "min": P["min"], "play": P["play"],
                               "status": P["status"], "q": P["q"], "s": st}
            book[gid] = {"ts": g["ts"], "h": g["h"], "a": g["a"], "zapisano": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
                         "v": proj["v"], "gracze": pl}
            written += 1
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_text(json.dumps(book, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        tmp.replace(path)
    return written


def freeze_started(root, now):
    """Mecze, które się zaczęły, oznaczamy jako zamrożone (prognoza zostaje taka, jaka była przed meczem)."""
    for path in sorted((Path(root) / "predictions").glob("*.json")):
        try:
            book = json.loads(path.read_text(encoding="utf-8"))
        except ValueError:
            continue
        changed = False
        for gid, g in book.items():
            if g.get("zamrozone"):
                continue
            try:
                ts = datetime.fromisoformat(str(g["ts"]).replace("Z", "+00:00"))
            except ValueError:
                continue
            if now >= ts:
                g["zamrozone"] = True
                changed = True
        if changed:
            path.write_text(json.dumps(book, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def model_stats(root, store, now, backtest=None):
    """Rozliczenie zapisanych prognoz z wynikami -> model_stats.json (skuteczność, Brier, Log Loss, kalibracja)."""
    root = Path(root)
    rows = []          # (statystyka, p_skalibrowana, trafienie, data)
    pending = 0
    total = 0
    for path in sorted((root / "predictions").glob("*.json")):
        try:
            book = json.loads(path.read_text(encoding="utf-8"))
        except ValueError:
            continue
        for gid, g in book.items():
            for pid, P in g.get("gracze", {}).items():
                total += len(P["s"])
            if gid not in store:
                pending += sum(len(P["s"]) for P in g.get("gracze", {}).values())
                continue
            box = {r["id"]: r for r in store[gid].get("p", []) if r.get("min", 0) > 0}
            for pid, P in g.get("gracze", {}).items():
                r = box.get(pid)
                if r is None:
                    continue                  # nie zagrał – zakład zwykle zwracany, nie liczymy
                for key, (mu, line, p_raw, p_cal) in P["s"].items():
                    x = _val(r, key)
                    if x is None:
                        continue
                    rows.append((key, p_cal, 1 if x > line else 0, path.stem))

    def agg(rs):
        if not rs:
            return None
        ps, ys = [r[1] for r in rs], [r[2] for r in rs]
        return {"n": len(rs), "sr_szansa": round(sum(ps) / len(ps), 4), "trafienia": round(sum(ys) / len(ys), 4),
                "brier": round(calibration.brier(ps, ys), 5), "logloss": round(calibration.logloss(ps, ys), 5)}
    bins = []
    for i in range(20):
        lo, hi = i / 20, (i + 1) / 20 + (1e-9 if i == 19 else 0)
        rs = [r for r in rows if lo <= r[1] < hi]
        if rs:
            bins.append({"od": lo, "do": round(min(hi, 1), 2), "n": len(rs), "trafienia": sum(r[2] for r in rs),
                         "skutecznosc": round(sum(r[2] for r in rs) / len(rs), 4),
                         "sr_szansa": round(sum(r[1] for r in rs) / len(rs), 4)})
    by = defaultdict(list)
    for r in rows:
        by[r[0]].append(r)
    return {"utworzono": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "zapisane": total, "rozliczone": len(rows),
            "oczekujace": pending, "razem": agg(rows), "wg_statystyki": {k: agg(v) for k, v in sorted(by.items())},
            "kalibracja": bins,
            "od": min((r[3] for r in rows), default=None), "do": max((r[3] for r in rows), default=None),
            "backtest": backtest or {}}
