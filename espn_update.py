#!/usr/bin/env python3
"""Aktualizacja danych NBA wyłącznie z publicznego API ESPN (działa też na serwerach GitHuba).

Działa przyrostowo: pobiera statystyki tylko NOWYCH, zakończonych meczów i zapamiętuje je w data/games.json,
a z nich liczy wszystko, czego potrzebuje strona, i zapisuje nba_data.json.

Uruchom:  python espn_update.py            (tylko dane)
          python espn_update.py --images   (dodatkowo zdjęcia graczy i loga do folderu img)
          python espn_update.py --nba      (dodatkowo dane z nba.com przez nba_api: 4 kwarty, top 3 w H2H; z komputera domowego)
          python espn_update.py --probe    (pokazuje, co zwraca ESPN, do diagnozy)
"""
import argparse
import json
import re
import sys
import time
import unicodedata
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
SITE = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba"
HEADERS = {"User-Agent": "Mozilla/5.0"}

# ---- USTAWIENIA ----
ALWAYS_INCLUDE = ["Ausar Thompson"]   # gracze dodawani zawsze (jeśli zagrali), nawet bez trafionej trójki
LAST_N = 10          # ile ostatnich meczów na wykresach
LAST_LINEUP = 12     # z ilu ostatnich meczów liczymy starty i minuty
MIN_EACH = 1         # minimalna suma sezonowa punktów, zbiórek i asyst
ABM = {"NY": "NYK", "GS": "GSW", "SA": "SAS", "NO": "NOP", "UTAH": "UTA", "WSH": "WAS"}   # ESPN -> skróty NBA
GROUP = {"PG": "G", "SG": "G", "G": "G", "SF": "F", "PF": "F", "F": "F", "C": "C"}


def tri(abbr):
    return ABM.get(abbr, abbr)


def get(url, params=None, tries=3):
    for i in range(tries):
        try:
            r = requests.get(url, params=params, headers=HEADERS, timeout=60)
            if r.status_code == 200:
                return r.json()
        except Exception:
            pass
        time.sleep(2 * (i + 1))
    return None


def norm(text):
    plain = "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z ]", "", plain.lower()).strip()


def et_date(ts):
    try:
        d = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except Exception:
        return ts[:10]
    return (d - timedelta(hours=5)).strftime("%Y-%m-%d")


def season_year(now=None):
    now = now or datetime.utcnow()
    return now.year + 1 if now.month >= 10 else now.year


def mean(v):
    return sum(v) / len(v) if v else 0.0


# ---------------- pobieranie ----------------
def load_teams():
    d = get(f"{SITE}/teams", {"limit": 40}) or {}
    leagues = ((d.get("sports") or [{}])[0].get("leagues") or [{}])
    out = {}
    for item in leagues[0].get("teams", []):
        t = item.get("team", {})
        if t.get("id") and t.get("abbreviation"):
            out[str(t["id"])] = {"id": str(t["id"]), "ab": tri(t["abbreviation"]), "logo": t["abbreviation"].lower(),
                                 "name": t.get("displayName", t["abbreviation"])}
    return out


def parse_event(e, year):
    comp = (e.get("competitions") or [{}])[0]
    sides = {}
    for c in comp.get("competitors", []):
        sc = c.get("score")
        if isinstance(sc, dict):
            sc = sc.get("value", sc.get("displayValue"))
        try:
            sc = int(float(sc))
        except (TypeError, ValueError):
            sc = None
        sides[c.get("homeAway")] = {"ab": tri((c.get("team") or {}).get("abbreviation", "")), "score": sc}
    status = (comp.get("status") or e.get("status") or {}).get("type") or {}
    if "home" not in sides or "away" not in sides:
        return None
    return {"id": str(e.get("id")), "ts": e.get("date", ""), "home": sides["home"], "away": sides["away"],
            "done": bool(status.get("completed")) and sides["home"]["score"] is not None, "season": year}


def load_events(teams, year):
    events = {}
    cache = HERE / "data" / "old_events.json"
    old = json.loads(cache.read_text(encoding="utf-8")) if cache.exists() else {}
    for yr in (year, year - 1, year - 2):
        if yr != year and str(yr) in old:
            for ev in old[str(yr)]:
                events[ev["id"]] = ev
            continue
        got = []
        for tid in teams:
            d = get(f"{SITE}/teams/{tid}/schedule", {"season": yr, "seasontype": 2}) or {}
            for e in d.get("events", []):
                ev = parse_event(e, yr)
                if ev:
                    events[ev["id"]] = ev
                    got.append(ev)
        if yr != year and got:
            old[str(yr)] = list({ev["id"]: ev for ev in got}.values())
    cache.parent.mkdir(exist_ok=True)
    cache.write_text(json.dumps(old, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return events


def num(x, default=0.0):
    try:
        return float(str(x).split(":")[0].split("-")[0])
    except ValueError:
        return default


def parse_box(js):
    players = []
    for tm in (js.get("boxscore") or {}).get("players", []):
        ab = tri((tm.get("team") or {}).get("abbreviation", ""))
        for st in tm.get("statistics", []):
            labels = st.get("labels") or []
            idx = {k: labels.index(k) for k in ("MIN", "PTS", "REB", "AST", "3PT") if k in labels}
            for a in st.get("athletes", []):
                ath, stats = a.get("athlete") or {}, a.get("stats") or []
                if not ath.get("id") or not stats:
                    continue

                def val(k):
                    i = idx.get(k)
                    return stats[i] if i is not None and i < len(stats) else "0"

                players.append({"id": str(ath["id"]), "n": ath.get("displayName", ""), "t": ab,
                                "pos": (ath.get("position") or {}).get("abbreviation", ""), "st": bool(a.get("starter")),
                                "min": num(val("MIN")), "pts": int(num(val("PTS"))), "reb": int(num(val("REB"))),
                                "ast": int(num(val("AST"))), "tpm": int(num(val("3PT")))})
    return players


def ingest(events, year, store):
    new = 0
    for ev in sorted((e for e in events.values() if e["season"] == year and e["done"]), key=lambda e: e["ts"]):
        if ev["id"] in store:
            continue
        js = get(f"{SITE}/summary", {"event": ev["id"]})
        if not js:
            continue
        players = parse_box(js)
        if players:
            store[ev["id"]] = {"ts": ev["ts"], "h": ev["home"], "a": ev["away"], "p": players}
            new += 1
    return new


def fetch_injuries():
    d = get(f"{SITE}/injuries") or {}
    out = {}
    for team in d.get("injuries", []):
        for it in team.get("injuries", []):
            name = (it.get("athlete") or {}).get("displayName") or ""
            if not name:
                continue
            det = it.get("details") or {}
            out[norm(name)] = {"s": it.get("status", ""), "r": str(det.get("returnDate") or "")[:10],
                               "d": det.get("type") or det.get("detail") or "", "t": team.get("displayName", "")}
    return out


# ---------------- obliczenia ----------------
def nba_extra(year):
    """Dodatkowe dane z nba.com (biblioteka nba_api): odsetek gry we wszystkich 4 kwartach i top 3 graczy w H2H.
    Działa z komputera domowego; z serwerów w chmurze (GitHub Actions) nba.com zwykle blokuje zapytania.
    Wynik trafia do data/nba_extra.json i jest dołączany przy każdej kolejnej aktualizacji."""
    try:
        import pandas as pd
        from nba_api.stats.endpoints import gamerotation, leaguegamelog
    except ImportError:
        print("nba_api nie jest zainstalowane (pip install nba_api): pomijam dane z nba.com.")
        return None
    seasons = [f"{y - 1}-{str(y)[2:]}" for y in (year, year - 1, year - 2)]

    def fetch(fn, **kw):
        for _ in range(3):
            try:
                return fn(timeout=60, **kw).get_data_frames()[0]
            except Exception:
                time.sleep(3)
        return None

    tlogs, plogs = [], []
    for season in seasons:
        t = fetch(leaguegamelog.LeagueGameLog, season=season)
        p = fetch(leaguegamelog.LeagueGameLog, season=season, player_or_team_abbreviation="P")
        if t is None or p is None:
            print("Nie udało się pobrać danych z nba.com (zwykle blokada w chmurze). Pomijam.")
            return None
        tlogs.append(t)
        plogs.append(p)

    # top 3 graczy (punkty, zbiórki, asysty) w ostatnich H2H, tylko gracze obecnych składów
    pall = pd.concat(plogs)
    current = plogs[0].sort_values("GAME_DATE").groupby("PLAYER_ID")["TEAM_ABBREVIATION"].last().to_dict()
    pall["cur"] = pall.PLAYER_ID.map(current)
    pall = pall[pall.cur == pall.TEAM_ABBREVIATION]
    pairs = defaultdict(list)
    for gid, g in pd.concat(tlogs).groupby("GAME_ID"):
        if len(g) != 2:
            continue
        a, b = sorted(g.itertuples(), key=lambda r: r.TEAM_ABBREVIATION)
        pairs[f"{a.TEAM_ABBREVIATION}-{b.TEAM_ABBREVIATION}"].append(
            (a.GAME_DATE, a.TEAM_ABBREVIATION, int(a.PTS), b.TEAM_ABBREVIATION, int(b.PTS), gid))
    top = {}
    for key, games in pairs.items():
        games.sort(reverse=True)
        recent = games[:3]
        sub = pall[pall.GAME_ID.isin([g[5] for g in recent])]
        entry = {}
        for tm in key.split("-"):
            pts = [g[2] if g[1] == tm else g[4] for g in recent]
            part = sub[sub.TEAM_ABBREVIATION == tm].groupby("PLAYER_NAME")[["PTS", "REB", "AST"]].mean()
            tops = {k.lower(): [[n, round(float(v), 1)] for n, v in part[k].nlargest(3).items()] for k in ("PTS", "REB", "AST")}
            tops["avg"] = round(sum(pts) / len(pts), 1) if pts else None
            entry[tm] = tops
        top[key] = entry

    # odsetek meczów z grą we wszystkich 4 kwartach (rotacje), przyrostowo z pamięcią podręczną
    cache_path = HERE / "data" / "nba_rotation.json"
    cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
    cur_log = tlogs[0].sort_values("GAME_DATE")
    abbr_of = dict(zip(cur_log.TEAM_ID.astype(int), cur_log.TEAM_ABBREVIATION))
    windows = {ab: list(g.tail(LAST_LINEUP).GAME_ID) for ab, g in cur_log.groupby("TEAM_ABBREVIATION")}
    needed = sorted({gid for ids in windows.values() for gid in ids} - set(cache))
    for i, gid in enumerate(needed, 1):
        try:
            frames = gamerotation.GameRotation(game_id=gid, timeout=60).get_data_frames()
        except Exception:
            continue
        game = {}
        for df in frames:
            for (team_id, _pid), rows in df.groupby(["TEAM_ID", "PERSON_ID"]):
                quarters = set()
                for r in rows.itertuples():
                    start, end = float(r.IN_TIME_REAL), float(r.OUT_TIME_REAL)
                    for k in range(4):
                        if start < (k + 1) * 7200 and end > k * 7200:
                            quarters.add(k)
                name = norm(f"{rows.iloc[0].PLAYER_FIRST} {rows.iloc[0].PLAYER_LAST}")
                game[name] = [abbr_of.get(int(team_id), ""), len(quarters) == 4]
        cache[gid] = game
        print(f"\rRotacje z nba.com: {i}/{len(needed)}", end="", flush=True)
        time.sleep(0.6)
    if needed:
        print()
    cache_path.parent.mkdir(exist_ok=True)
    cache_path.write_text(json.dumps(cache, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    quarters_pct = {}
    for ab, ids in windows.items():
        counts = defaultdict(lambda: [0, 0])
        for gid in ids:
            for name, (tm_ab, full) in cache.get(gid, {}).items():
                if tm_ab == ab:
                    counts[name][0] += 1
                    counts[name][1] += 1 if full else 0
        quarters_pct[ab] = {name: round(100 * f / n) for name, (n, f) in counts.items()}
    return {"q": quarters_pct, "top": top}


def build(teams, events, store, year, injuries, extra=None):
    by_ab = {t["ab"]: t for t in teams.values()}
    done = sorted((e for e in events.values() if e["season"] == year and e["done"]), key=lambda e: e["ts"])
    upcoming = sorted((e for e in events.values() if e["season"] == year and not e["done"]), key=lambda e: e["ts"])

    # bilanse, wyniki drużyn
    results = defaultdict(list)   # ab -> [(ts, own, opp, oppAb, home)]
    for e in done:
        h, a = e["home"], e["away"]
        results[h["ab"]].append((e["ts"], h["score"], a["score"], a["ab"], True))
        results[a["ab"]].append((e["ts"], a["score"], h["score"], h["ab"], False))
    rec = {ab: [sum(1 for r in rs if r[1] > r[2]), sum(1 for r in rs if r[1] < r[2])] for ab, rs in results.items()}

    # logi graczy z zapisanych meczów
    logs = defaultdict(list)
    team_games = defaultdict(list)   # ab -> [(ts, {player id: row})]
    for gid, g in sorted(store.items(), key=lambda kv: kv[1]["ts"]):
        for side, opp in (("h", "a"), ("a", "h")):
            ab = g[side]["ab"]
            team_games[ab].append((g["ts"], {p["id"]: p for p in g["p"] if p["t"] == ab}))
        for p in g["p"]:
            opp_ab = g["a"]["ab"] if p["t"] == g["h"]["ab"] else g["h"]["ab"]
            logs[p["id"]].append({**p, "ts": g["ts"], "opp": opp_ab, "home": p["t"] == g["h"]["ab"]})

    always = {norm(n) for n in ALWAYS_INCLUDE}
    players = []
    for pid, rows in logs.items():
        rows.sort(key=lambda r: r["ts"])
        last = rows[-1]
        forced = norm(last["n"]) in always
        if not forced and any(sum(r[k] for r in rows) < MIN_EACH for k in ("pts", "reb", "ast")):
            continue
        recent = rows[-LAST_N:]
        stats = {}
        for key in ("pts", "reb", "ast", "tpm"):
            v = [r[key] for r in recent]
            stats[key] = [int(mean(v)) + 0.5, max(max(v) + 2, 6), v]
        grp = GROUP.get(last["pos"], "F")
        players.append({"id": pid, "n": last["n"], "ini": "".join(w[0] for w in last["n"].split()[:2]).upper(),
                        "team": last["t"], "pos": grp, "opp": None, "time": "", "home": False, "real": "espn.com",
                        "rec": rec.get(last["t"]), "recNote": "Brak bilansu drużyny w danych.",
                        "o": [("" if r["home"] else "@") + r["opp"] for r in recent], "s": stats})
    players.sort(key=lambda p: p["n"])

    # obrona przeciw pozycji
    agg = defaultdict(lambda: defaultdict(lambda: defaultdict(float)))   # (opp, pos) -> gid -> stat
    for gid, g in store.items():
        for p in g["p"]:
            opp_ab = g["a"]["ab"] if p["t"] == g["h"]["ab"] else g["h"]["ab"]
            grp = GROUP.get(p["pos"], "F")
            for k in ("pts", "reb", "ast", "tpm"):
                agg[(opp_ab, grp)][gid][k] += p[k]
    avg = {key: {k: mean([g[k] for g in games.values()]) for k in ("pts", "reb", "ast", "tpm")} for key, games in agg.items()}
    dvp = {}
    for grp in ("G", "F", "C"):
        for k in ("pts", "reb", "ast", "tpm"):
            ranked = sorted((ab for (ab, g_) in avg if g_ == grp), key=lambda ab: -avg[(ab, grp)][k])
            for i, ab in enumerate(ranked, 1):
                dvp.setdefault(ab, {}).setdefault(grp, {})[k] = i

    # szczegóły drużyn
    detail = {}
    for tid, t in teams.items():
        ab = t["ab"]
        rs = sorted(results.get(ab, []))
        if not rs:
            continue
        lastn = rs[-LAST_N:]
        games = team_games.get(ab, [])[-LAST_LINEUP:]
        agg_p = defaultdict(lambda: {"n": 0, "st": 0, "min": 0.0, "name": "", "last": 0})
        for gi, (ts, rows) in enumerate(games):
            for pid, p in rows.items():
                a_ = agg_p[pid]
                a_["n"] += 1
                a_["st"] += 1 if p["st"] else 0
                a_["min"] += p["min"]
                a_["name"] = p["n"]
                if gi == len(games) - 1:
                    a_["last"] = 1
        pl = sorted(([a_["name"], a_["st"], round(a_["min"] / a_["n"], 1), None, a_["n"], a_["last"], pid]
                     for pid, a_ in agg_p.items()), key=lambda r: (-r[1], -r[2]))[:8]
        q = ((extra or {}).get("q") or {}).get(ab, {})
        for row in pl:
            row[3] = q.get(norm(row[0]), row[3])
        nxt = next((e for e in upcoming if ab in (e["home"]["ab"], e["away"]["ab"])), None)
        nx = None
        if nxt:
            home = nxt["home"]["ab"] == ab
            nx = {"opp": nxt["away"]["ab"] if home else nxt["home"]["ab"], "home": home, "ts": nxt["ts"],
                  "label": "", "date": et_date(nxt["ts"])}
        detail[ab] = {"id": t["logo"], "n": t["name"], "last": et_date(rs[-1][0]), "rec": rec.get(ab, [0, 0]),
                      "p": [r[1] for r in lastn], "o": [r[2] for r in lastn],
                      "pa": [r[1] for r in rs], "oa": [r[2] for r in rs], "pl": pl}
        if nx:
            detail[ab]["next"] = nx

    # H2H z trzech sezonów
    pairs = defaultdict(list)
    for e in events.values():
        if e["done"]:
            a, b = sorted((e["home"], e["away"]), key=lambda s: s["ab"])
            pairs[f'{a["ab"]}-{b["ab"]}'].append((e["ts"], a["ab"], a["score"], b["ab"], b["score"]))
    h2h = {}
    for key, gs in pairs.items():
        gs.sort(reverse=True)
        h2h[key] = [[f"{ts[8:10]}.{ts[5:7]}.{ts[:4]}", a, ap, b, bp] for ts, a, ap, b, bp in gs[:3]]
    days = sorted({et_date(e["ts"]) for e in upcoming})[:6]
    h2h["_schedule"] = [{"home": e["home"]["ab"], "away": e["away"]["ab"], "ts": e["ts"], "date": et_date(e["ts"])}
                        for e in upcoming if et_date(e["ts"]) in days]

    if extra and extra.get("top"):
        h2h["_top"] = extra["top"]

    return {"players": players,
            "teams": [{"team": ab, "w": r[0], "l": r[1], "pct": round(r[0] / max(1, sum(r)) * 100, 1)} for ab, r in rec.items()],
            "dvp": dvp, "detail": {"teams": detail, "h2h": h2h}, "injuries": injuries}


def load_roster_player_ids(teams):
    """Pobiera identyfikatory zawodników z aktualnych rosterów ESPN wszystkich drużyn."""
    players = {}
    for tid, team in teams.items():
        roster = get(f"{SITE}/teams/{tid}/roster")
        if not roster:
            print(f"Roster ESPN niedostępny: {team['ab']}")
            continue

        def walk(node):
            if isinstance(node, dict):
                pid = node.get("id")
                name = node.get("fullName") or node.get("displayName") or node.get("name")
                if pid is not None and name and str(pid).isdigit():
                    players[str(pid)] = name
                for value in node.values():
                    walk(value)
            elif isinstance(node, list):
                for value in node:
                    walk(value)

        walk(roster)
        time.sleep(0.05)
    return players


def download_images(data, teams):
    # Statystyki obejmują tylko graczy, którzy wystąpili w zapisanych meczach.
    # Roster ESPN dodaje również pozostałych zawodników z aktualnych składów.
    player_ids = {str(p["id"]) for p in data.get("players", []) if p.get("id")}
    roster_ids = load_roster_player_ids(teams)
    player_ids.update(roster_ids)

    jobs = [
        (f"img/players/{pid}.png",
         f"https://a.espncdn.com/i/headshots/nba/players/full/{pid}.png")
        for pid in sorted(player_ids)
    ]
    jobs += [
        (f"img/teams/{t['logo']}.png",
         f"https://a.espncdn.com/i/teamlogos/nba/500/{t['logo']}.png")
        for t in teams.values()
    ]

    downloaded = 0
    skipped = 0
    failed = []
    for rel, url in jobs:
        target = HERE / rel
        if target.exists() and target.stat().st_size > 0:
            skipped += 1
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            r = requests.get(url, headers=HEADERS, timeout=30)
            if r.status_code == 200 and r.content:
                target.write_bytes(r.content)
                downloaded += 1
            else:
                failed.append(rel)
        except requests.RequestException:
            failed.append(rel)
        time.sleep(0.05)

    print(
        f"Zdjęcia/loga: pobrano {downloaded}, już istniało {skipped}, "
        f"nie udało się pobrać {len(failed)}."
    )
    if failed:
        print("Niepobrane pliki (pierwsze 20):", ", ".join(failed[:20]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--images", action="store_true")
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--nba", action="store_true", help="dodatkowo odśwież dane z nba.com (nba_api): 4 kwarty i top 3 w H2H")
    args = ap.parse_args()
    year = season_year()
    teams = load_teams()
    if not teams:
        sys.exit("Nie udało się pobrać listy drużyn z ESPN.")
    if args.probe:
        tid = next(iter(teams))
        d = get(f"{SITE}/teams/{tid}/schedule", {"season": year, "seasontype": 2}) or {}
        print("Drużyny:", len(teams), "| klucze harmonogramu:", list(d.keys()), "| liczba wydarzeń:", len(d.get("events", [])))
        if d.get("events"):
            print(json.dumps(d["events"][0], indent=1)[:1500])
        return
    print(f"Sezon ESPN: {year}, drużyn: {len(teams)}")
    events = load_events(teams, year)
    print(f"Mecze w harmonogramach: {len(events)}, zakończone w tym sezonie: {sum(1 for e in events.values() if e['season'] == year and e['done'])}")
    store_path = HERE / "data" / "games.json"
    store = json.loads(store_path.read_text(encoding="utf-8")) if store_path.exists() else {}
    new = ingest(events, year, store)
    store_path.parent.mkdir(exist_ok=True)
    store_path.write_text(json.dumps(store, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Nowe mecze z box score: {new}, zapisanych łącznie: {len(store)}")
    if not store:
        sys.exit("Brak statystyk meczów. Uruchom z --probe, żeby sprawdzić odpowiedź ESPN.")
    extra_path = HERE / "data" / "nba_extra.json"
    if args.nba:
        extra_new = nba_extra(year)
        if extra_new:
            extra_path.parent.mkdir(exist_ok=True)
            extra_path.write_text(json.dumps(extra_new, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
            print("Dane z nba.com (nba_api) zapisane w data/nba_extra.json.")
    extra = json.loads(extra_path.read_text(encoding="utf-8")) if extra_path.exists() else None
    data = build(teams, events, store, year, fetch_injuries(), extra)
    (HERE / "nba_data.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Zapisano nba_data.json: graczy {len(data['players'])}, drużyn {len(data['detail']['teams'])}, kontuzji {len(data['injuries'])}")
    if args.images:
        download_images(data, teams)
        print("Zdjęcia i loga: gotowe.")


if __name__ == "__main__":
    main()
