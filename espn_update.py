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
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
SITE = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba"
HEADERS = {"User-Agent": "Mozilla/5.0"}

# ---- USTAWIENIA ----
ALWAYS_INCLUDE = ["Ausar Thompson"]   # gracze dodawani zawsze (jeśli zagrali), nawet bez trafionej trójki
MAX_SCHEDULE_FAILS = 2   # ile terminarzy drużyn może się nie pobrać; więcej = nie zapisujemy danych (awaria ESPN)
IMG_PLAYER_W = 280   # szerokość zapisywanych zdjęć graczy (strona pokazuje je najwyżej w 140 px)
IMG_LOGO_W = 200     # szerokość zapisywanych logo drużyn
LAST_N = 10          # ile ostatnich meczów na wykresach
LAST_LINEUP = 12     # z ilu ostatnich meczów liczymy starty i minuty
MIN_EACH = 1         # minimalna suma sezonowa punktów, zbiórek i asyst
BOX_VERSION = 2      # wersja zapisu box score (2 = pełne statystyki: rzuty, przechwyty, bloki, straty, +/-, DNP)
BACKFILL_PER_RUN = 300   # ile meczów z historii (uzupełnianie/poprzednie sezony) pobieramy w jednym przebiegu
PAST_SEASONS = 2     # ile poprzednich sezonów trzymamy z pełnymi statystykami (backtest, kalibracja, korelacje)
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


# czas wschodni USA – jedna implementacja dla skryptu i modelu (model/timeutil.py)
from model.timeutil import _nth_sunday, et_offset_hours, et_date  # noqa: E402,F401


def season_year(now=None):
    now = now or datetime.now(timezone.utc)
    return now.year + 1 if now.month >= 10 else now.year


def mean(v):
    return sum(v) / len(v) if v else 0.0


def write_json(path, obj):
    """Zapis atomowy: najpierw plik tymczasowy, potem podmiana – przerwany zapis nie zostawi uciętego JSON-a."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    tmp.replace(path)


def read_json(path, default=None):
    path = Path(path)
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return default


def et_ddmmyyyy(ts):
    d = et_date(ts)
    return f"{d[8:10]}.{d[5:7]}.{d[:4]}"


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


class EspnDown(Exception):
    """ESPN nie oddał kompletu danych – lepiej nie zapisywać niczego niż zapisać dane niepełne."""


def load_events(teams, year):
    """Zwraca wszystkie mecze z 3 sezonów. Zakończone sezony są zapamiętywane w data/old_events.json,
    ale tylko wtedy, gdy udało się pobrać terminarze WSZYSTKICH drużyn (inaczej H2H miałoby dziury na zawsze)."""
    events = {}
    cache = HERE / "data" / "old_events.json"
    old = read_json(cache, {}) or {}
    for yr in (year, year - 1, year - 2):
        if yr != year and str(yr) in old:
            for ev in old[str(yr)]:
                events[ev["id"]] = ev
            continue
        got, fails = [], 0
        for tid in teams:
            d = get(f"{SITE}/teams/{tid}/schedule", {"season": yr, "seasontype": 2})
            if d is None:
                fails += 1
                continue
            for e in d.get("events", []):
                ev = parse_event(e, yr)
                if ev:
                    events[ev["id"]] = ev
                    got.append(ev)
        if yr == year and fails > MAX_SCHEDULE_FAILS:
            raise EspnDown(f"nie pobrano terminarza {fails} z {len(teams)} drużyn")
        if fails:
            print(f"Sezon {yr}: brak terminarza {fails} drużyn.")
        if yr != year and got and fails == 0:
            old[str(yr)] = list({ev["id"]: ev for ev in got}.values())
    write_json(cache, old)
    return events


def num(x, default=0.0):
    try:
        return float(str(x).split(":")[0].split("-")[0])
    except ValueError:
        return default


def made_att(x):
    """'5-10' -> (5, 10); brak danych -> (0, 0)."""
    m = re.match(r"\s*(\d+)\s*-\s*(\d+)", str(x or ""))
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)


# kolumny ESPN (etykiety) -> nasze klucze; kolejność kolumn ESPN bywa różna, więc szukamy po etykiecie
BOX_SIMPLE = {"MIN": "min", "PTS": "pts", "REB": "reb", "AST": "ast", "STL": "stl", "BLK": "blk", "TO": "to",
              "OREB": "or", "DREB": "dr", "PF": "pf", "+/-": "pm"}
BOX_PAIRS = {"FG": ("fgm", "fga"), "3PT": ("tpm", "tpa"), "FT": ("ftm", "fta")}


def parse_box(js, with_dnp=False):
    """Statystyki graczy z podsumowania meczu ESPN. Z with_dnp=True zwraca też listę graczy,
    którzy byli w protokole, ale nie zagrali (DNP – decyzja trenera, kontuzja, nieaktywni)."""
    players, dnp = [], []
    for tm in (js.get("boxscore") or {}).get("players", []):
        ab = tri((tm.get("team") or {}).get("abbreviation", ""))
        for st in tm.get("statistics", []):
            labels = [str(x).upper() for x in (st.get("labels") or [])]
            idx = {k: labels.index(k) for k in list(BOX_SIMPLE) + list(BOX_PAIRS) if k in labels}
            for a in st.get("athletes", []):
                ath, stats = a.get("athlete") or {}, a.get("stats") or []
                if not ath.get("id"):
                    continue
                if not stats or a.get("didNotPlay"):
                    dnp.append({"id": str(ath["id"]), "n": ath.get("displayName", ""), "t": ab,
                                "r": str(a.get("reason") or ("nieaktywny" if a.get("active") is False else ""))[:60]})
                    continue

                def val(k):
                    i = idx.get(k)
                    return stats[i] if i is not None and i < len(stats) else "0"

                row = {"id": str(ath["id"]), "n": ath.get("displayName", ""), "t": ab,
                       "pos": (ath.get("position") or {}).get("abbreviation", ""), "st": bool(a.get("starter"))}
                for lab, key in BOX_SIMPLE.items():
                    v = num(val(lab))
                    row[key] = v if key == "min" else int(v)
                for lab, (km, ka) in BOX_PAIRS.items():
                    row[km], row[ka] = made_att(val(lab))
                players.append(row)
    return (players, dnp) if with_dnp else players


def box_record(ev, js):
    """Rekord meczu do zapisu w data/games*.json (albo None, gdy ESPN nie dał jeszcze statystyk)."""
    players, dnp = parse_box(js, with_dnp=True)
    if not players:
        return None
    return {"ts": ev["ts"], "h": ev["home"], "a": ev["away"], "p": players, "dnp": dnp, "v": BOX_VERSION}


def ingest(events, year, store):
    new = 0
    for ev in sorted((e for e in events.values() if e["season"] == year and e["done"]), key=lambda e: e["ts"]):
        if ev["id"] in store:
            continue
        js = get(f"{SITE}/summary", {"event": ev["id"]})
        if not js:
            continue
        rec = box_record(ev, js)
        if rec:
            store[ev["id"]] = rec
            new += 1
    return new


def backfill(events, year, store, budget=BACKFILL_PER_RUN, sleep=0.1):
    """Stopniowe uzupełnianie historii, najwyżej `budget` zapytań na przebieg:
    1) mecze bieżącego sezonu zapisane w starym formacie (bez przechwytów, bloków, strat…) – od najnowszych,
    2) mecze PAST_SEASONS poprzednich sezonów -> data/games_<sezon>.json.
    Po 10 nieudanych zapytaniach z rzędu przerywa (ESPN ma problem – spróbujemy w następnym przebiegu)."""
    done = {"upgraded": 0, "past": 0, "failed": 0}
    fails_in_row = 0

    def fetch(ev):
        nonlocal fails_in_row
        js = get(f"{SITE}/summary", {"event": ev["id"]})
        time.sleep(sleep)
        rec = box_record(ev, js) if js else None
        if rec is None:
            fails_in_row += 1
            done["failed"] += 1
        else:
            fails_in_row = 0
        return rec

    todo = [gid for gid, g in store.items() if g.get("v", 1) < BOX_VERSION and gid in events]
    todo.sort(key=lambda gid: store[gid]["ts"], reverse=True)
    for gid in todo:
        if budget <= 0 or fails_in_row >= 10:
            return done
        budget -= 1
        rec = fetch(events[gid])
        if rec:
            store[gid] = rec
            done["upgraded"] += 1
    for yr in range(year - 1, year - 1 - PAST_SEASONS, -1):
        path = HERE / "data" / f"games_{yr}.json"
        past = read_json(path, {}) or {}
        evs = sorted((e for e in events.values() if e["season"] == yr and e["done"] and e["id"] not in past),
                     key=lambda e: e["ts"], reverse=True)
        changed = False
        for ev in evs:
            if budget <= 0 or fails_in_row >= 10:
                break
            budget -= 1
            rec = fetch(ev)
            if rec:
                past[ev["id"]] = rec
                done["past"] += 1
                changed = True
        if changed:
            write_json(path, past)
    return done


def athlete_id(ath):
    """Id gracza z obiektu ESPN: pole id albo adres w linkach (…/id/3032977/…)."""
    if ath.get("id"):
        return str(ath["id"])
    for ln in ath.get("links") or []:
        m = re.search(r"/id/(\d+)", str(ln.get("href", "")))
        if m:
            return m.group(1)
    return ""


def fetch_injuries():
    """Zwraca (po nazwisku, po id). Strona szuka najpierw po id, bo nazwiska mogą się powtarzać."""
    d = get(f"{SITE}/injuries")
    if d is None or not isinstance(d.get("injuries"), list):
        return None, None          # awaria: main() zostawi poprzednią listę kontuzji
    by_name, by_id, seen = {}, {}, defaultdict(int)
    for team in d.get("injuries", []):
        for it in team.get("injuries", []):
            ath = it.get("athlete") or {}
            name = ath.get("displayName") or ""
            if not name:
                continue
            det = it.get("details") or {}
            entry = {"s": it.get("status", ""), "r": str(det.get("returnDate") or "")[:10],
                     "d": det.get("type") or det.get("detail") or "", "t": team.get("displayName", "")}
            pid = athlete_id(ath)
            if pid:
                entry["id"] = pid
                by_id[pid] = entry
            key = norm(name)
            seen[key] += 1
            by_name[key] = entry
    # dwa różne osoby o tym samym nazwisku: wpis po nazwisku byłby mylący – zostaje tylko w by_id
    for key, n in seen.items():
        if n > 1:
            by_name.pop(key, None)
    return by_name, by_id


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
    cache = read_json(cache_path, {}) or {}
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
    write_json(cache_path, cache)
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


def roster_now(store):
    """pid -> (nazwa, drużyna) z ostatniego meczu gracza w bieżącym sezonie."""
    out = {}
    for g in sorted(store.values(), key=lambda g: g["ts"]):
        for p in g.get("p", []):
            out[p["id"]] = (p.get("n", ""), p.get("t", ""))
    return out


def http_bytes(url):
    try:
        r = requests.get(url, headers=HEADERS, timeout=20)
        return r.content if r.status_code == 200 else None
    except Exception:
        return None


def update_injuries(events, store, year, inj_name, inj_id, now=None):
    """Łączy raport ESPN z oficjalnym raportem NBA (PDF), zapisuje statusy przed meczami i rozlicza,
    czy gracze z danym statusem zagrali (z tego liczona jest szansa gry). Zwraca (po nazwisku, po id, scalone)."""
    from model import injuries as INJ
    now = now or datetime.now(timezone.utc)
    roster = roster_now(store)
    nba_rows, url = INJ.fetch_nba_report(http_bytes, now)
    print(f"Raport kontuzji NBA: {'wpisów ' + str(len(nba_rows)) + ' (' + url.rsplit('/', 1)[-1] + ')' if nba_rows else 'niedostępny – tylko ESPN'}")
    merged = INJ.merge(inj_id, nba_rows, roster)
    # strona: wpisy po id i po nazwisku; „Available” to nie kontuzja – nie pokazujemy
    by_id = {}
    for pid, m in merged.items():
        if m["s"] in ("Available", ""):
            continue
        base = dict((inj_id or {}).get(pid) or {})
        name, team = roster.get(pid, ("", ""))
        base.update({"s": m["s"], "src": m["src"], "d": m["d"] or base.get("d", ""), "id": pid})
        base.setdefault("r", "")
        base.setdefault("t", base.get("t") or team)
        by_id[pid] = base
    by_name = {}
    for key, e in (inj_name or {}).items():
        pid = e.get("id")
        if pid and pid in merged and merged[pid]["s"] in ("Available", ""):
            continue
        by_name[key] = by_id.get(pid, e) if pid else e
    for pid, e in by_id.items():
        nm = roster.get(pid, ("", ""))[0]
        if nm and norm(nm) not in by_name:
            by_name[norm(nm)] = e
    # dziennik statusów przed meczami i rozliczenie po meczach
    upcoming = {e["id"]: {"ts": e["ts"], "h": e["home"]["ab"], "a": e["away"]["ab"]}
                for e in events.values() if e.get("season") == year and not e.get("done")}
    log_path, out_path = HERE / "data" / "injury_log.json", HERE / "data" / "injury_outcomes.json"
    log = read_json(log_path, {}) or {}
    outcomes = read_json(out_path, {}) or {}
    INJ.log_statuses(log, upcoming, merged, roster, now)
    INJ.settle(log, outcomes, store)
    write_json(log_path, INJ.prune(log))
    write_json(out_path, outcomes)
    INJ.set_outcomes(outcomes)
    return by_name, by_id, merged


def write_projections(events, store, year, merged):
    """Prognozy modelu na najbliższe mecze -> projections.json (parametry z ostatniego testu historycznego)."""
    from model import project
    ev = read_json(HERE / "model_eval.json", {}) or {}
    now = datetime.now(timezone.utc)
    try:
        data = project.build_projections(HERE, year, events, merged, params=ev.get("parametry"),
                                         disp=ev.get("rozklad"), calib=ev.get("kalibracja_mapa"), now=now,
                                         calib_stat=ev.get("kalibracja_mapy_stat"))
    except Exception as e:                      # prognozy nie mogą zablokować aktualizacji danych
        print(f"Prognozy modelu: błąd ({type(e).__name__}: {e}) – zostaje poprzedni projections.json")
        return
    project.write(HERE, data)
    print(f"Prognozy modelu: {len(data['gracze'])} graczy w {len(data['mecze'])} meczach")
    # zapis prognoz przed meczami (zamrażane po rozpoczęciu) i rozliczenie z wynikami
    try:
        project.freeze_started(HERE, now)
        n = project.log_predictions(HERE, data, data["_rows"], now)
        bt = {k: ev.get(k) for k in ("utworzono", "okres_testu", "test", "kalibracja_ocena", "kalibracja_wykres_test",
                                     "kupony_test", "strategie_test", "parametry", "rozklad", "kalibracja_wg_statystyki")}
        stats = project.model_stats(HERE, store, now, bt)
        write_json(HERE / "model_stats.json", stats)
        print(f"Zapis prognoz: {n} meczów; rozliczone prognozy: {stats['rozliczone']}, oczekujące: {stats['oczekujace']}")
    except Exception as e:
        print(f"Zapis/rozliczenie prognoz: błąd ({type(e).__name__}: {e})")


def season_games(store, events, year):
    """Mecze z data/games.json należące do bieżącego sezonu (po zmianie sezonu stare zostają w pliku, ale nie są liczone)."""
    return {gid: g for gid, g in store.items() if (events.get(gid) or {}).get("season") == year}


def build(teams, events, store, year, injuries, extra=None, injuries_id=None):
    store = season_games(store, events, year)
    done = sorted((e for e in events.values() if e["season"] == year and e["done"]), key=lambda e: e["ts"])
    upcoming = sorted((e for e in events.values() if e["season"] == year and not e["done"]), key=lambda e: e["ts"])

    # bilanse, wyniki drużyn
    results = defaultdict(list)   # ab -> [(ts, own, opp, oppAb, home)]
    for e in done:
        h, a = e["home"], e["away"]
        if a["score"] is None:
            continue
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
        # przechwyty, bloki, straty – tylko gdy wszystkie ostatnie mecze mają pełny zapis (box score v2)
        for key in ("stl", "blk", "to"):
            if all(r.get(key) is not None for r in recent):
                v = [r[key] for r in recent]
                stats[key] = [int(mean(v)) + 0.5, max(max(v) + 2, 4), v]
        grp = GROUP.get(last["pos"], "F")
        # pełny log sezonu: [data ET, rywal (@ = wyjazd), pkt, zb., as., trójki, minuty, drużyna gracza w tym meczu,
        #                    przechwyty, bloki, straty (None w starych zapisach)]
        lg = [[et_date(r["ts"]), ("" if r["home"] else "@") + r["opp"], r["pts"], r["reb"], r["ast"], r["tpm"], round(r["min"]), r["t"],
               r.get("stl"), r.get("blk"), r.get("to")]
              for r in rows if r.get("min", 0) > 0]
        players.append({"id": pid, "n": last["n"], "ini": "".join(w[0] for w in last["n"].split()[:2]).upper(),
                        "team": last["t"], "pos": grp, "opp": None, "time": "", "home": False, "real": "espn.com",
                        "rec": rec.get(last["t"]), "recNote": "Brak bilansu drużyny w danych.",
                        "o": [("" if r["home"] else "@") + r["opp"] for r in recent], "s": stats, "lg": lg})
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
    # dvpx: ile rywal traci względem średniej ligi dla danej grupy pozycji (1.08 = o 8% więcej)
    dvpx = {}
    for grp in ("G", "F", "C"):
        for k in ("pts", "reb", "ast", "tpm"):
            vals = [avg[(ab, g_)][k] for (ab, g_) in avg if g_ == grp]
            lgm = mean(vals)
            for (ab, g_) in avg:
                if g_ == grp and lgm > 0:
                    dvpx.setdefault(ab, {}).setdefault(grp, {})[k] = round(avg[(ab, grp)][k] / lgm, 3)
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
        if e["done"] and e["home"]["score"] is not None and e["away"]["score"] is not None:
            a, b = sorted((e["home"], e["away"]), key=lambda s: s["ab"])
            pairs[f'{a["ab"]}-{b["ab"]}'].append((e["ts"], a["ab"], a["score"], b["ab"], b["score"]))
    h2h = {}
    for key, gs in pairs.items():
        gs.sort(reverse=True)
        # data meczu w czasie amerykańskim (jak w całej stronie), nie w UTC – mecz o 21:50 ET to w UTC już następny dzień
        h2h[key] = [[et_ddmmyyyy(ts), a, ap, b, bp] for ts, a, ap, b, bp in gs[:3]]
    days = sorted({et_date(e["ts"]) for e in upcoming})[:6]
    h2h["_schedule"] = [{"home": e["home"]["ab"], "away": e["away"]["ab"], "ts": e["ts"], "date": et_date(e["ts"])}
                        for e in upcoming if et_date(e["ts"]) in days]

    if extra and extra.get("top"):
        h2h["_top"] = extra["top"]

    return {"players": players,
            "teams": [{"team": ab, "w": r[0], "l": r[1], "pct": round(r[0] / max(1, sum(r)) * 100, 1)} for ab, r in rec.items()],
            "dvp": dvp, "dvpx": dvpx, "detail": {"teams": detail, "h2h": h2h}, "injuries": injuries,
            "injuries_id": injuries_id or {}}


def split_logs(data):
    """Log sezonu idzie do osobnego pliku players_log.json (strona wczytuje go dopiero, gdy jest potrzebny),
    żeby nba_data.json nie rósł z każdym meczem sezonu."""
    logs = {}
    for p in data["players"]:
        lg = p.pop("lg", None)
        if lg:
            logs[p["id"]] = lg
    return logs


def shrink_png(path, width):
    """Zmniejsza PNG do podanej szerokości (z zachowaniem przezroczystości). Bez Pillow nic nie robi."""
    try:
        from PIL import Image
    except ImportError:
        return False
    try:
        with Image.open(path) as im:
            if im.width <= width:
                return False
            h = round(im.height * width / im.width)
            small = im.convert("RGBA").resize((width, h), Image.LANCZOS)
        tmp = path.with_name(path.name + ".tmp")
        small.save(tmp, "PNG", optimize=True)
        tmp.replace(path)
        return True
    except Exception:
        return False


def download_images(data, teams):
    jobs = [(f"img/players/{p['id']}.png", f"https://a.espncdn.com/i/headshots/nba/players/full/{p['id']}.png", IMG_PLAYER_W)
            for p in data["players"]]
    jobs += [(f"img/teams/{t['logo']}.png", f"https://a.espncdn.com/i/teamlogos/nba/500/{t['logo']}.png", IMG_LOGO_W)
             for t in teams.values()]
    shrunk = 0
    for rel, url, width in jobs:
        target = HERE / rel
        if not (target.exists() and target.stat().st_size > 0):
            target.parent.mkdir(parents=True, exist_ok=True)
            try:
                r = requests.get(url, headers=HEADERS, timeout=30)
                if r.status_code == 200 and r.content:
                    target.write_bytes(r.content)
            except Exception:
                pass
            time.sleep(0.05)
        # także zdjęcia pobrane wcześniej w pełnym rozmiarze (jednorazowo)
        if target.exists() and shrink_png(target, width):
            shrunk += 1
    # zdjęcia graczy spoza obecnej listy (wymiany, zwolnienia) – też do 280 px; strona pokazuje je np. w składach i H2H
    done = {rel for rel, _, _ in jobs}
    for f in sorted((HERE / "img" / "players").glob("*.png")):
        if f"img/players/{f.name}" not in done and shrink_png(f, IMG_PLAYER_W):
            shrunk += 1
    if shrunk:
        print(f"Zmniejszono zdjęć: {shrunk}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--images", action="store_true")
    ap.add_argument("--no-backfill", action="store_true", help="bez uzupełniania historii (szybki przebieg)")
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--nba", action="store_true", help="dodatkowo odśwież dane z nba.com (nba_api): 4 kwarty i top 3 w H2H")
    args = ap.parse_args()
    year = season_year()
    try:
        run(args, year)
    except EspnDown as e:
        sys.exit(f"ESPN nie oddał kompletu danych ({e}). Niczego nie zapisuję – poprzednie dane zostają.")


def run(args, year):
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
    store = read_json(store_path, {}) or {}
    new = ingest(events, year, store)
    write_json(store_path, store)
    print(f"Nowe mecze z box score: {new}, zapisanych łącznie: {len(store)}")
    if not args.no_backfill:
        bf = backfill(events, year, store)
        write_json(store_path, store)
        print(f"Historia: uzupełniono {bf['upgraded']} meczów sezonu, dociągnięto {bf['past']} z poprzednich sezonów"
              f"{', nieudane: ' + str(bf['failed']) if bf['failed'] else ''}.")
    if not season_games(store, events, year):
        sys.exit("Brak statystyk meczów tego sezonu. Uruchom z --probe, żeby sprawdzić odpowiedź ESPN.")
    extra_path = HERE / "data" / "nba_extra.json"
    if args.nba:
        extra_new = nba_extra(year)
        if extra_new:
            write_json(extra_path, extra_new)
            print("Dane z nba.com (nba_api) zapisane w data/nba_extra.json.")
    extra = read_json(extra_path)
    inj_name, inj_id = fetch_injuries()
    if inj_name is None:
        prev = read_json(HERE / "nba_data.json", {}) or {}
        inj_name, inj_id = prev.get("injuries") or {}, prev.get("injuries_id") or {}
        print("Nie pobrano listy kontuzji z ESPN – zostawiam poprzednią.")
    inj_name, inj_id, merged = update_injuries(events, store, year, inj_name, inj_id)
    data = build(teams, events, store, year, inj_name, extra, inj_id)
    if not data["players"] or not data["detail"]["teams"]:
        raise EspnDown("po przeliczeniu brak graczy albo drużyn")
    logs = split_logs(data)
    write_json(HERE / "players_log.json", logs)
    write_json(HERE / "nba_data.json", data)
    print(f"Zapisano nba_data.json: graczy {len(data['players'])}, drużyn {len(data['detail']['teams'])}, kontuzji {len(data['injuries'])}")
    write_projections(events, store, year, merged)
    if args.images:
        download_images(data, teams)
        print("Zdjęcia i loga: gotowe.")


if __name__ == "__main__":
    main()
