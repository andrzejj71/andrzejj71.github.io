"""Wczytywanie historii meczów (bieżący sezon + poprzednie) do jednej chronologicznej listy."""
import json
from pathlib import Path

from .timeutil import et_date, days_between


def _read(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def normalize(gid, rec, season):
    h, a = rec.get("h") or {}, rec.get("a") or {}
    if h.get("score") is None or a.get("score") is None:
        return None
    return {"id": gid, "ts": rec["ts"], "date": et_date(rec["ts"]), "season": season,
            "home": h["ab"], "away": a["ab"], "hs": h["score"], "as": a["score"],
            "players": rec.get("p") or [], "dnp": rec.get("dnp") or [], "v": rec.get("v", 1)}


def load_history(root, year, current=None, past_seasons=2):
    """Lista meczów od najstarszego. `current` – słownik bieżącego sezonu (jeśli już wczytany)."""
    root = Path(root)
    games = []
    for yr in range(year - past_seasons, year):
        for gid, rec in (_read(root / "data" / f"games_{yr}.json") or {}).items():
            g = normalize(gid, rec, yr)
            if g:
                games.append(g)
    cur = current if current is not None else _read(root / "data" / "games.json")
    for gid, rec in (cur or {}).items():
        g = normalize(gid, rec, year)
        if g:
            games.append(g)
    games.sort(key=lambda g: (g["ts"], g["id"]))
    mark_b2b(games)
    return games


def mark_b2b(games):
    """g['b2b'][drużyna] = True, gdy drużyna grała poprzedniego dnia (drugi mecz back-to-back)."""
    last = {}
    for g in games:
        g["b2b"] = {}
        for ab in (g["home"], g["away"]):
            prev = last.get(ab)
            g["b2b"][ab] = prev is not None and days_between(prev, g["date"]) == 1
            last[ab] = g["date"]
    return last
