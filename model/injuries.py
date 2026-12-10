"""Raporty kontuzji: oficjalny raport NBA (PDF, statusy Out/Doubtful/Questionable/Probable/Available)
z raportem ESPN (Out/Day-To-Day) jako zapasem, oraz szansa gry wyliczana z danych.

Szansa gry dla statusu = (zagrał + a·wstępna) / (wszystkie + a). Wstępne wartości obowiązują tylko na start;
po każdym meczu skrypt dopisuje, czy gracz z danym statusem zagrał (data/injury_outcomes.json),
więc z czasem decydują dane, a nie założenia."""
import io
import json
import re
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .timeutil import et_offset_hours

NBA_URL = "https://ak-static.cms.nba.com/referee/injury/Injury-Report_{d}_{hh}_{mm}{ap}.pdf"
STATUSES = ("Out", "Doubtful", "Questionable", "Probable", "Available")
PRIOR = {"Available": 1.0, "Probable": 0.93, "Questionable": 0.55, "Doubtful": 0.12, "Day-To-Day": 0.6,
         "Out": 0.0, "Suspension": 0.0, "": 1.0}
PRIOR_WEIGHT = 20.0
FIXED = {"Out", "Suspension", "Available", ""}     # tych nie szacujemy – wynik jest z definicji
NBA_TEAMS = {
    "Atlanta Hawks": "ATL", "Boston Celtics": "BOS", "Brooklyn Nets": "BKN", "Charlotte Hornets": "CHA",
    "Chicago Bulls": "CHI", "Cleveland Cavaliers": "CLE", "Dallas Mavericks": "DAL", "Denver Nuggets": "DEN",
    "Detroit Pistons": "DET", "Golden State Warriors": "GSW", "Houston Rockets": "HOU", "Indiana Pacers": "IND",
    "LA Clippers": "LAC", "Los Angeles Clippers": "LAC", "Los Angeles Lakers": "LAL", "Memphis Grizzlies": "MEM",
    "Miami Heat": "MIA", "Milwaukee Bucks": "MIL", "Minnesota Timberwolves": "MIN", "New Orleans Pelicans": "NOP",
    "New York Knicks": "NYK", "Oklahoma City Thunder": "OKC", "Orlando Magic": "ORL", "Philadelphia 76ers": "PHI",
    "Phoenix Suns": "PHX", "Portland Trail Blazers": "POR", "Sacramento Kings": "SAC", "San Antonio Spurs": "SAS",
    "Toronto Raptors": "TOR", "Utah Jazz": "UTA", "Washington Wizards": "WAS",
}
_TEAM_RE = re.compile("^(" + "|".join(sorted(map(re.escape, NBA_TEAMS), key=len, reverse=True)) + r")\b\s*")
_PLAYER_RE = re.compile(r"^(?P<last>[^,]{2,40}), (?P<first>.{1,40}?) (?P<st>" + "|".join(STATUSES) + r")\b\s*(?P<reason>.*)$")

_outcomes = {}


def set_outcomes(data):
    global _outcomes
    _outcomes = data or {}


def status_label(s):
    s = str(s or "").strip()
    low = s.lower()
    for name in STATUSES + ("Day-To-Day", "Suspension"):
        if low == name.lower():
            return name
    if "day" in low:
        return "Day-To-Day"
    if "susp" in low:
        return "Suspension"
    return s


def play_prob(status):
    """Szansa, że gracz z tym statusem zagra (z danych, ściągana do wartości wstępnej przy małej próbie)."""
    st = status_label(status)
    prior = PRIOR.get(st, 0.6)
    if st in FIXED:
        return prior
    n, played = (_outcomes.get(st) or [0, 0])[:2]
    return (played + PRIOR_WEIGHT * prior) / (n + PRIOR_WEIGHT)


def norm(text):
    t = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]", "", re.sub(r"[.\-']", "", t)).strip()


def candidate_urls(now=None, back_slots=10):
    """Adresy raportów NBA od najnowszego (co 15 minut, czas ET)."""
    now = now or datetime.now(timezone.utc)
    et = now + timedelta(hours=et_offset_hours(now))
    et = et.replace(minute=et.minute - et.minute % 15, second=0, microsecond=0)
    out = []
    for i in range(back_slots):
        t = et - timedelta(minutes=15 * i)
        hh = t.strftime("%I")
        out.append(NBA_URL.format(d=t.strftime("%Y-%m-%d"), hh=hh, mm=t.strftime("%M"), ap=t.strftime("%p")))
    return out


def parse_report_text(text):
    """Tekst raportu -> lista {team, last_first, name, status, reason}. Odporny na zawijanie wierszy."""
    out, team = [], None
    for raw in text.splitlines():
        line = " ".join(raw.split())
        if not line or line.startswith(("Injury Report:", "Page ", "Game Date")):
            continue
        line = re.sub(r"^\d{2}/\d{2}/\d{4}\s+", "", line)
        line = re.sub(r"^\d{1,2}:\d{2}\s*\(ET\)\s+", "", line)
        line = re.sub(r"^[A-Z]{2,4}@[A-Z]{2,4}\s*", "", line)
        m = _TEAM_RE.match(line)
        if m:
            team = NBA_TEAMS[m.group(1)]
            line = line[m.end():]
        if not line or line.startswith("NOT YET SUBMITTED"):
            continue
        pm = _PLAYER_RE.match(line)
        if not pm or not team:
            if out and not pm:              # zawinięty powód – doklejamy do poprzedniego wpisu
                out[-1]["reason"] = (out[-1]["reason"] + " " + line).strip()[:120]
            continue
        last, first = pm.group("last").strip(), pm.group("first").strip()
        out.append({"team": team, "name": f"{first} {last}", "status": pm.group("st"),
                    "reason": pm.group("reason").strip()[:120]})
    return out


def fetch_nba_report(get_bytes, now=None):
    """get_bytes(url) -> bytes|None. Zwraca (lista wpisów, url) albo (None, None), gdy się nie udało."""
    try:
        import pdfplumber
    except ImportError:
        return None, None
    for url in candidate_urls(now):
        data = get_bytes(url)
        if not data or not data.startswith(b"%PDF"):
            continue
        try:
            with pdfplumber.open(io.BytesIO(data)) as pdf:
                text = "\n".join((p.extract_text() or "") for p in pdf.pages)
        except Exception:
            continue
        rows = parse_report_text(text)
        if rows:
            return rows, url
    return None, None


def merge(espn_by_id, nba_rows, players):
    """Łączy raporty. players: {pid: (nazwa, drużyna)}. Wynik: {pid: {s, src, d, t}}.
    Wpis z raportu NBA ma pierwszeństwo (dokładniejszy status); ESPN uzupełnia resztę."""
    out = {}
    for pid, e in (espn_by_id or {}).items():
        out[pid] = {"s": status_label(e.get("s")), "src": "ESPN", "d": e.get("d", ""), "r": e.get("r", "")}
    if nba_rows:
        idx = {}
        for pid, (name, team) in players.items():
            idx.setdefault((norm(name), team), []).append(pid)
        for row in nba_rows:
            pids = idx.get((norm(row["name"]), row["team"])) or []
            if len(pids) != 1:
                continue
            pid = pids[0]
            prev = out.get(pid, {})
            out[pid] = {"s": row["status"], "src": "NBA", "d": row["reason"] or prev.get("d", ""), "r": prev.get("r", "")}
    return out


def log_statuses(log, upcoming, merged, players, now):
    """Zapisuje ostatni status PRZED meczem: log[gid][pid] = status (tylko dla meczów, które się jeszcze nie zaczęły)."""
    for gid, g in upcoming.items():
        try:
            ts = datetime.fromisoformat(str(g["ts"]).replace("Z", "+00:00"))
        except ValueError:
            continue
        if now >= ts:
            continue
        rec = log.setdefault(gid, {})
        if rec.get("_done"):
            continue
        rec["_ts"] = g["ts"]
        for pid, inj in merged.items():
            team = (players.get(pid) or (None, None))[1]
            if team in (g["h"], g["a"]) and inj.get("s"):
                rec[pid] = inj["s"]
    return log


def settle(log, outcomes, store):
    """Po meczu: czy gracze ze statusem zagrali -> outcomes[status] = [wszyscy, zagrali]."""
    for gid, rec in log.items():
        if rec.get("_done") or gid not in store:
            continue
        played = {r["id"] for r in store[gid].get("p", []) if r.get("min", 0) > 0}
        for pid, st in rec.items():
            if pid.startswith("_"):
                continue
            o = outcomes.setdefault(st, [0, 0])
            o[0] += 1
            o[1] += 1 if pid in played else 0
        rec["_done"] = True
    return outcomes


def prune(log, keep=300):
    """Zostawia nierozliczone wpisy i `keep` ostatnich rozliczonych (wyniki i tak są w outcomes)."""
    done = sorted((rec.get("_ts", ""), gid) for gid, rec in log.items() if rec.get("_done"))
    drop = {gid for _, gid in done[:-keep]} if len(done) > keep else set()
    return {gid: rec for gid, rec in log.items() if gid not in drop}
