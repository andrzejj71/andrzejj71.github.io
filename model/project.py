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
from .engine import COMBOS, CORE_MIN, Engine, STATS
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


def build_projections(root, year, events, injuries, params=None, disp=None, calib=None, now=None, games=None):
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
        out_games[e["id"]] = {"ts": e["ts"], "d": date, "h": h, "a": a}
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
                    # zwięzły zapis: dystrybuanta od k0 (wcześniej ≈ 0) do momentu, gdy ≈ 1
                    cdf, acc, k0 = [], 0.0, None
                    for k, v in enumerate(pmf):
                        acc += v
                        if k0 is None:
                            if acc < 0.0005:
                                continue
                            k0 = k
                        cdf.append(round(min(acc, 1.0), 3))
                        if acc >= 0.9995:
                            break
                    var = sum((k - mu) ** 2 * v for k, v in enumerate(pmf))
                    comps = COMBOS.get(key, [key])
                    n_eff = max(1.0, min(ps.m[c].n_eff() for c in comps))
                    stats[key] = {"mu": round(mu, 2), "se": round(math.sqrt(var / n_eff), 2), "k0": k0 or 0, "cdf": cdf}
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
        "v": MODEL_VERSION, "utworzono": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "parametry": E.p, "rozklad": E.disp_by_stat, "kalibracja": calib or [],
        "mecze": out_games, "gracze": out_players,
        "liga": {"tempo": round(E.league_pace(), 2),
                 "phi": {s: (round(E.phi(s), 2) if E.phi(s) else None) for s in STATS},
                 "b2b_minuty": round(E.league.b2b.factor(150), 3), "b2b_n": E.league.b2b.n,
                 "powrot_minuty": round(E.league.ret1.factor(40), 3), "powrot_n": E.league.ret1.n},
    }


def write(root, data):
    p = Path(root) / "projections.json"
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    tmp.replace(p)
