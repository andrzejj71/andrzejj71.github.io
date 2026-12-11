"""Silnik modelu: stan graczy, drużyn i ligi aktualizowany mecz po meczu (chronologicznie).

Zasada bez wyjątków: prognoza na mecz G korzysta wyłącznie ze stanu zbudowanego z meczów rozegranych przed G.
Wszystkie korekty (back-to-back, blowout, powrót po przerwie, dom/wyjazd, rozrzut wyników, korelacje statystyk,
wpływ nieobecności kolegów) są szacowane z danych w trakcie przechodzenia przez historię i ściągane do zera
(„brak korekty”), dopóki danych jest mało.
"""
import math
from collections import defaultdict, deque

from . import dist

STATS = ["pts", "reb", "ast", "tpm", "stl", "blk", "to"]
COMBOS = {"pr": ["pts", "reb"], "pa": ["pts", "ast"], "ra": ["reb", "ast"], "pra": ["pts", "reb", "ast"]}
GROUP = {"PG": "G", "SG": "G", "G": "G", "SF": "F", "PF": "F", "F": "F", "C": "C", "FC": "F", "GF": "G"}

DEFAULT_PARAMS = {
    "hl_min": 8.0,         # półokres pamięci minut (w meczach gracza)
    "hl_rate": 20.0,       # półokres pamięci wyników na minutę
    "season_carry": 0.5,   # ile wagi zachowuje poprzedni sezon przy starcie nowego
    "prior_min": 120.0,    # siła „przeciętnego gracza na pozycji” jako punktu startowego (w minutach gry)
    "hl_team": 20.0,       # półokres pamięci statystyk drużyn (tempo, obrona)
    "k_def": 12.0,         # ściąganie korekty obrony rywala (w „meczach” wagi)
    "beta_def": 1.0,       # siła korekty obrony rywala (0 = wyłączona)
    "beta_pace": 1.0,      # siła korekty tempa meczu (0 = wyłączona)
    "use_tm": 1.0,         # wpływ nieobecności kolegów (0 = wyłączony)
    "k_tm": 6.0,           # ściąganie wpływu nieobecności (w meczach bez danego kolegi)
    "disp": "nb",          # rozkład: "nb" (ujemny dwumianowy) albo "pois" – osobno dla statystyk w disp_by_stat
}
CORR_STATS = ["pts", "reb", "ast", "tpm", "stl", "blk", "to"]
CORR_MIN = 15.0            # korelacje szacujemy dla graczy rotacji (przewidywane ≥ 15 min)
CORR_K = 300.0             # ściąganie korelacji do 0: ρ·n/(n+300)
MIN_GAMES = 3              # poniżej tylu meczów gracza nie prognozujemy
CORE_MIN = 15.0            # kolega „ważny” dla rotacji: średnio ≥ 15 min
LEAGUE_PACE0 = 99.0        # wartość startowa tempa ligi (posiadania na 48 min), zastępowana danymi


def _decay(hl):
    return 0.5 ** (1.0 / hl) if hl and hl > 0 else 1.0


def group_of(pos):
    return GROUP.get(str(pos or "").upper(), "F")


class EW:
    """Średnia ważona z wykładniczym zanikaniem (stan: suma wag, suma wartości, suma kwadratów, suma kwadratów wag)."""
    __slots__ = ("w", "s", "ss", "w2")

    def __init__(self):
        self.w = self.s = self.ss = self.w2 = 0.0

    def add(self, x, d, wt=1.0):
        self.w = self.w * d + wt
        self.w2 = self.w2 * d * d + wt * wt
        self.s = self.s * d + wt * x
        self.ss = self.ss * d + wt * x * x

    def scale(self, f):
        self.w *= f
        self.s *= f
        self.ss *= f
        self.w2 *= f * f

    def mean(self, default=None):
        return self.s / self.w if self.w > 1e-9 else default

    def var(self):
        if self.w <= 1e-9:
            return None
        m = self.s / self.w
        return max(self.ss / self.w - m * m, 0.0)

    def n_eff(self):
        return self.w * self.w / self.w2 if self.w2 > 1e-12 else 0.0


class Ratio:
    """Zbiorczy współczynnik rzeczywistość/prognoza, ściągany do 1 przy małej próbie."""
    __slots__ = ("a", "p", "n")

    def __init__(self):
        self.a = self.p = 0.0
        self.n = 0

    def add(self, actual, pred):
        self.a += actual
        self.p += pred
        self.n += 1

    def factor(self, k):
        if self.n == 0 or self.p <= 0:
            return 1.0
        w = self.n / (self.n + k)
        return 1.0 + w * (self.a / self.p - 1.0)


class OLS:
    """Regresja y = a + b·x liczona przyrostowo; nachylenie ściągane do 0 przy małej próbie."""
    __slots__ = ("n", "sx", "sy", "sxx", "sxy")

    def __init__(self):
        self.n = 0
        self.sx = self.sy = self.sxx = self.sxy = 0.0

    def add(self, x, y):
        self.n += 1
        self.sx += x
        self.sy += y
        self.sxx += x * x
        self.sxy += x * y

    def effect(self, x, k):
        """Przewidywana zmiana y względem średniej dla danego x (0 przy braku danych)."""
        if self.n < 30:
            return 0.0
        mx = self.sx / self.n
        vx = self.sxx / self.n - mx * mx
        if vx <= 1e-9:
            return 0.0
        b = (self.sxy / self.n - mx * self.sy / self.n) / vx
        return b * (x - mx) * self.n / (self.n + k)


class PlayerState:
    __slots__ = ("pid", "name", "team", "g", "season", "n", "last_idx", "ret", "mins", "mins_st", "mins_bn",
                 "res2", "x", "m", "last_st", "recent", "tm", "tm_season")

    def __init__(self, pid):
        self.pid = pid
        self.name = ""
        self.team = None
        self.g = "F"
        self.season = None
        self.n = 0
        self.last_idx = -1      # numer meczu drużyny, w którym gracz ostatnio zagrał
        self.ret = 99           # ile meczów od powrotu po przerwie (≥3 opuszczone mecze)
        self.mins = EW()
        self.mins_st = EW()
        self.mins_bn = EW()
        self.res2 = EW()        # kwadrat błędu prognozy minut (indywidualny rozrzut)
        self.x = {s: EW() for s in STATS}   # statystyka (znormalizowana do tempa ligi), ważona
        self.m = {s: EW() for s in STATS}   # minuty dla tych samych meczów (mianownik tempa na minutę)
        self.last_st = None
        self.recent = deque(maxlen=15)
        self.tm = {}            # kolega -> statystyki gracza z nim / bez niego (bieżący sezon i drużyna)
        self.tm_season = None


class TeamState:
    __slots__ = ("ab", "count", "last_date", "pace", "pd", "allowed", "allowed_m", "core", "season", "played_prev",
                 "off", "dfn")

    def __init__(self, ab):
        self.ab = ab
        self.count = 0
        self.last_date = None
        self.pace = EW()        # tempo meczów z udziałem drużyny (posiadania na 48 min)
        self.pd = EW()          # różnica punktów
        self.allowed = {g: {s: EW() for s in STATS} for g in "GFC"}   # oddane rywalom (znorm. tempem)
        self.allowed_m = {g: {s: EW() for s in STATS} for g in "GFC"}
        self.core = {}          # pid -> średnie minuty (EW) graczy rotacji
        self.season = None
        self.played_prev = set()  # kto zagrał w poprzednim meczu drużyny
        self.off = EW()           # punkty zdobyte
        self.dfn = EW()           # punkty stracone


class League:
    def __init__(self):
        self.pace = EW()
        self.rate = {g: {s: EW() for s in STATS} for g in "GFC"}       # znorm. statystyka na minutę
        self.rate_m = {g: {s: EW() for s in STATS} for g in "GFC"}
        self.home_margin = EW()
        self.b2b = Ratio()
        self.ret1 = Ratio()                    # pierwszy mecz po ≥3 opuszczonych
        self.ret_res2 = EW()
        self.blow_hi = OLS()                   # podstawowi (≥ 24 min): minuty vs oczekiwana przewaga
        self.blow_lo = OLS()                   # rezerwowi (< 20 min)
        self.home = {s: [Ratio(), Ratio()] for s in STATS}   # [dom, wyjazd]
        self.disp = {s: [0.0, 0.0, 0] for s in STATS}        # Σμ², Σ(r²-μ), n  (rozrzut ponad Poissona)
        self.minres = {True: EW(), False: EW()}             # rozrzut minut: podstawowi / rezerwowi
        self.corr = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0.0, 0])  # para -> Σa, Σb, Σa², Σb², Σab, n
        # korelacje BEZWARUNKOWYCH odchyleń od prognozy przedmeczowej (zawierają wahania minut i tempa meczu):
        # (kategoria, a, b): P – ten sam gracz, T – koledzy z drużyny, O – rywale, PT/PO – gracz vs punkty
        # własnej drużyny / rywala, TT – punkty obu drużyn
        self.gcorr = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0.0, 0])
        self.team_res = EW()                   # kwadrat błędu prognozy punktów drużyny


class Engine:
    def __init__(self, params=None):
        self.p = dict(DEFAULT_PARAMS)
        if params:
            self.p.update(params)
        self.d_min = _decay(self.p["hl_min"])
        self.d_rate = _decay(self.p["hl_rate"])
        self.d_team = _decay(self.p["hl_team"])
        self.d_league = _decay(400.0)
        self.players = {}
        self.teams = {}
        self.league = League()
        self.disp_by_stat = {}        # opcjonalnie: wybór rozkładu na statystykę ("nb"/"pois") z testu historycznego

    # ---------- pomocnicze ----------
    def team(self, ab):
        t = self.teams.get(ab)
        if t is None:
            t = self.teams[ab] = TeamState(ab)
        return t

    def player(self, pid):
        ps = self.players.get(pid)
        if ps is None:
            ps = self.players[pid] = PlayerState(pid)
        return ps

    def league_pace(self):
        return self.league.pace.mean(LEAGUE_PACE0)

    def team_pace(self, ab):
        return self.team(ab).pace.mean(self.league_pace())

    def league_rate(self, g, s):
        L = self.league
        m = L.rate_m[g][s].s
        return L.rate[g][s].s / m if m > 1 else None

    def def_factor(self, opp, g, s):
        """Ile rywal oddaje danej pozycji (na minutę, w tempie ligi) względem średniej ligi; ściągane do 1."""
        t = self.team(opp)
        a, am = t.allowed[g][s], t.allowed_m[g][s]
        lr = self.league_rate(g, s)
        if am.s < 30 or not lr:
            return 1.0
        f = (a.s / am.s) / lr
        n_games = am.w                  # waga = liczba meczów (z zanikaniem)
        return 1.0 + (f - 1.0) * n_games / (n_games + self.p["k_def"])

    def expected_margin(self, team, opp, home):
        L = self.league
        ha = L.home_margin.mean(0.0) or 0.0
        if L.home_margin.w < 30:
            ha *= L.home_margin.w / 30.0
        a = self.team(team).pd.mean(0.0) or 0.0
        b = self.team(opp).pd.mean(0.0) or 0.0
        return (a - b) / 2.0 + (ha / 2.0 if home else -ha / 2.0)

    def team_points(self, team, opp, home):
        """Oczekiwane punkty drużyny (atak drużyny i obrona rywala) i odchylenie z błędów prognoz."""
        L = self.league
        lg = L.home_margin  # tylko jako znacznik dostępności danych
        a, b = self.team(team), self.team(opp)
        base = 112.0
        off = a.off.mean(base)
        dfn = b.dfn.mean(base)
        ha = (L.home_margin.mean(0.0) or 0.0) / 2.0 if L.home_margin.w >= 30 else 0.0
        mu = (off + dfn) / 2.0 + (ha / 2.0 if home else -ha / 2.0)
        v = L.team_res.mean(None)
        sd = math.sqrt(v) if v and L.team_res.w > 30 else 12.0
        return mu, sd

    def gcorr_get(self, cat, a, b):
        """(ρ ściągnięte do 0, liczba par). Kolejność a/b bez znaczenia dla kategorii symetrycznych."""
        if cat in ("P", "T", "O") and b < a:
            a, b = b, a
        sa, sb, saa, sbb, sab, n = self.league.gcorr[(cat, a, b)]
        if n < 30:
            return 0.0, n
        va = saa / n - (sa / n) ** 2
        vb = sbb / n - (sb / n) ** 2
        if va <= 1e-9 or vb <= 1e-9:
            return 0.0, n
        rho = (sab / n - sa / n * sb / n) / math.sqrt(va * vb)
        return max(-0.95, min(0.95, rho)) * n / (n + CORR_K), n

    def _gadd(self, cat, a, b, za, zb):
        if cat in ("P", "T", "O") and b < a:
            a, b, za, zb = b, a, zb, za
        c = self.league.gcorr[(cat, a, b)]
        c[0] += za
        c[1] += zb
        c[2] += za * za
        c[3] += zb * zb
        c[4] += za * zb
        c[5] += 1

    def phi(self, s):
        """Parametr rozrzutu (size) dla statystyki, szacowany z danych; None = Poisson."""
        if self.disp_by_stat.get(s, self.p["disp"]) == "pois":
            return None
        mu2, ex, n = self.league.disp[s]
        if n < 200:
            return 8.0 if s in ("pts", "reb", "ast") else 4.0
        if ex <= 0:
            return None
        return max(0.5, min(1e4, mu2 / ex))

    def corr(self, a, b):
        k = (a, b) if a < b else (b, a)
        sa, sb, saa, sbb, sab, n = self.league.corr[k]
        if n < 300:
            return 0.0
        va = saa / n - (sa / n) ** 2
        vb = sbb / n - (sb / n) ** 2
        if va <= 1e-9 or vb <= 1e-9:
            return 0.0
        r = (sab / n - sa / n * sb / n) / math.sqrt(va * vb)
        return max(-0.9, min(0.9, r)) * n / (n + 300)

    # ---------- prognoza ----------
    def minutes(self, ps, ctx):
        """Przewidywane minuty (średnia, odchylenie) i rozbicie korekt."""
        L = self.league
        st = ctx.get("starter")
        if st is None:
            st = ps.last_st
        role = ps.mins_st if st else ps.mins_bn
        base = role.mean() if role.w >= 2.0 else ps.mins.mean(0.0)
        base = base if base is not None else ps.mins.mean(0.0)
        fx = {}
        mu = base
        t_idx = self.team(ctx["team"]).count
        missed = t_idx - ps.last_idx - 1 if ps.last_idx >= 0 and ps.team == ctx["team"] else 0
        if missed >= 3:
            f = L.ret1.factor(40)
            fx["powrot"] = f
            mu *= f
        if ctx.get("b2b"):
            f = L.b2b.factor(150)
            fx["b2b"] = f
            mu *= f
        em = abs(ctx.get("margin", 0.0))
        if base >= 24:
            e = L.blow_hi.effect(em, 800)
        elif base < 20:
            e = L.blow_lo.effect(em, 800)
        else:
            e = 0.0
        if e:
            fx["blowout"] = 1.0 + e
            mu *= 1.0 + e
        if self.p["use_tm"] and ctx.get("absent"):
            f = self.tm_factor(ps, ctx["absent"], None)
            if f != 1.0:
                fx["koledzy"] = f
                mu *= f
        mu = max(0.0, min(dist.MAX_MIN, mu))
        pooled = L.minres[bool(st)].mean(None)
        own = ps.res2.mean(None)
        if pooled is None:
            pooled = 36.0
        if own is None:
            var = pooled
        else:
            k = ps.res2.n_eff()
            var = (own * k + pooled * 8.0) / (k + 8.0)
        if missed >= 3:
            rv = L.ret_res2.mean(None)
            if rv is not None and L.ret_res2.w > 20:
                var = max(var, rv)
        return mu, math.sqrt(max(var, 1.0)), base, fx, missed

    def tm_factor(self, ps, absent, stat):
        """Mnożnik minut (stat=None) albo wyniku na minutę (stat) przy nieobecnych kolegach – tylko z danych."""
        if not ps.tm or ps.tm_season != ps.season:
            return 1.0
        k = self.p["k_tm"]
        cands = []
        for t in absent:
            rec = ps.tm.get(t)
            if not rec or rec["na"] < 1 or rec["np"] < 3:
                continue
            if stat is None:
                ma, mp = rec["ma"] / rec["na"], rec["mp"] / rec["np"]
                if mp <= 0:
                    continue
                f = ma / mp
            else:
                xa, ma = rec["xa"].get(stat, 0.0), rec["mxa"].get(stat, 0.0)
                xp, mp = rec["xp"].get(stat, 0.0), rec["mxp"].get(stat, 0.0)
                if ma < 30 or mp < 60 or xp <= 0:
                    continue
                f = (xa / ma) / (xp / mp)
            w = rec["na"] / (rec["na"] + k)
            cands.append((rec["na"], 1.0 + w * (f - 1.0)))
        cands.sort(reverse=True)
        out = 1.0
        for _, f in cands[:2]:
            out *= f
        return max(0.6, min(1.6, out))

    def rate(self, ps, s):
        """Wynik na minutę w tempie ligi: historia gracza + „przeciętny gracz na pozycji” jako punkt startowy."""
        lr = self.league_rate(ps.g, s)
        pm = self.p["prior_min"]
        x, m = ps.x[s], ps.m[s]
        if lr is None:
            return (x.s / m.s) if m.s > 1 else None
        return (x.s + pm * lr) / (m.s + pm)

    def predict_means(self, pid, ctx):
        """Średnie oczekiwane (warunkowo na grę) i składowe prognozy – szybka wersja, bez rozkładów."""
        ps = self.players.get(pid)
        if ps is None or ps.n < MIN_GAMES:
            return None
        mu_m, sd_m, base_m, fx_m, missed = self.minutes(ps, ctx)
        lp = self.league_pace()
        # oczekiwane tempo meczu względem ligi: (tempo drużyny/liga)·(tempo rywala/liga)
        pace_f = ((self.team_pace(ctx["team"]) / lp) * (self.team_pace(ctx["opp"]) / lp)) ** self.p["beta_pace"] if lp else 1.0
        rates, fx_s = {}, {}
        for s in STATS:
            r = self.rate(ps, s)
            if r is None:
                continue
            f_def = self.def_factor(ctx["opp"], ps.g, s) ** self.p["beta_def"]
            hr = self.league.home[s][0 if ctx.get("home") else 1].factor(3000)
            f_tm = self.tm_factor(ps, ctx.get("absent") or (), s) if self.p["use_tm"] else 1.0
            rates[s] = r * pace_f * f_def * hr * f_tm
            fx_s[s] = {"rywal": f_def, "dom": hr, "koledzy": f_tm}
        return {"ps": ps, "min": (mu_m, sd_m), "base_min": base_m, "fx_min": fx_m, "rates": rates,
                "pace": pace_f, "fx": fx_s, "missed": missed}

    def stat_pmf(self, pm, key, kmax=None):
        """Rozkład wyniku (statystyka albo suma statystyk) z mieszanką po minutach."""
        comps = COMBOS.get(key, [key])
        if any(c not in pm["rates"] for c in comps):
            return None
        nodes = dist.minute_nodes(*pm["min"])
        parts = []
        for mins, w in nodes:
            mu = var = 0.0
            sds = []
            for c in comps:
                mc = mins * pm["rates"][c]
                ph = self.phi(c)
                vc = mc + (mc * mc / ph if ph else 0.0)
                mu += mc
                var += vc
                sds.append((c, math.sqrt(vc)))
            for i in range(len(sds)):
                for j in range(i + 1, len(sds)):
                    var += 2 * self.corr(sds[i][0], sds[j][0]) * sds[i][1] * sds[j][1]
            parts.append((w, mu, dist.disp_for(mu, var)))
        mu_all = sum(w * mu for w, mu, _ in parts)
        if kmax is None:
            kmax = max(dist.kmax_for(mu, d) for _, mu, d in parts)
        return dist.mix_pmf(parts, kmax), mu_all

    # ---------- aktualizacja po meczu ----------
    def update(self, g):
        """g: rekord meczu (ts, date, season, home, away, hs, as, players, b2b={ab: bool})."""
        L = self.league
        season = g["season"]
        rows_by_team = defaultdict(list)
        for r in g["players"]:
            if r.get("min", 0) and r["min"] > 0:
                rows_by_team[r["t"]].append(r)
        if len(rows_by_team) != 2:
            return
        # tempo meczu (posiadania na 48 min) – tylko gdy zapis ma rzuty i straty
        poss, gmin = {}, {}
        for ab, rows in rows_by_team.items():
            gmin[ab] = sum(r["min"] for r in rows) / 5.0
            if all(r.get("fga") is not None and r.get("to") is not None for r in rows):
                poss[ab] = sum(r["fga"] - r.get("or", 0) + r["to"] + 0.44 * r.get("fta", 0) for r in rows)
        pace = None
        if len(poss) == 2:
            gm = max(48.0, sum(gmin.values()) / 2.0)
            pace = (sum(poss.values()) / 2.0) * 48.0 / gm
        lp = self.league_pace()
        pnorm = (lp / pace) if pace else 1.0          # normalizacja do tempa ligi

        teams = {g["home"]: g["away"], g["away"]: g["home"]}
        scores = {g["home"]: g["hs"], g["away"]: g["as"]}
        # --- pomiary względem prognozy sprzed meczu (zanim stan się zmieni) ---
        zgame = {}          # drużyna -> [(pid, {stat: z})]  bezwarunkowe odchylenia graczy rotacji
        zteam = {}          # drużyna -> z punktów drużyny
        for ab in rows_by_team:
            mu_t, sd_t = self.team_points(ab, teams[ab], ab == g["home"])
            if self.team(ab).off.w >= 3 and self.team(teams[ab]).dfn.w >= 3:
                zteam[ab] = (scores[ab] - mu_t) / sd_t
                L.team_res.add((scores[ab] - mu_t) ** 2, self.d_league)
        for ab, rows in rows_by_team.items():
            opp = teams[ab]
            T = self.team(ab)
            home = ab == g["home"]
            absent = self.known_absent(ab, rows)
            margin = self.expected_margin(ab, opp, home)
            ctx = {"team": ab, "opp": opp, "home": home, "b2b": g["b2b"].get(ab, False), "margin": margin,
                   "absent": absent}
            for r in rows:
                ps = self.players.get(r["id"])
                if ps is None or ps.n < MIN_GAMES or ps.team != ab:
                    continue
                c2 = dict(ctx, starter=None)
                mu_m, sd_m, base, fx, missed = self.minutes(ps, c2)
                st_flag = bool(ps.last_st)
                if base > 0:
                    if ctx["b2b"] and base >= 20:
                        L.b2b.add(r["min"], base)
                    if missed >= 3:
                        L.ret1.add(r["min"], base)
                        L.ret_res2.add((r["min"] - mu_m) ** 2, self.d_league)
                    if base >= 24:
                        L.blow_hi.add(abs(margin), r["min"] / base - 1.0)
                    elif base < 20 and base >= 4:
                        L.blow_lo.add(abs(margin), r["min"] / base - 1.0)
                    L.minres[st_flag].add((r["min"] - mu_m) ** 2, self.d_league)
                # rozrzut wyników i korelacje: względem tempa na minutę × RZECZYWISTE minuty
                pm = self.predict_means(r["id"], ctx)
                if not pm:
                    continue
                zs = {}
                for s, rt in pm["rates"].items():
                    v = r.get(s)
                    if v is None:
                        continue
                    mu = rt * r["min"]
                    if mu <= 0.05:
                        continue
                    d = L.disp[s]
                    d[0] += mu * mu
                    d[1] += (v - mu) ** 2 - mu
                    d[2] += 1
                    hr = L.home[s][0 if home else 1]
                    hr.add(v, mu / pm["fx"][s]["dom"])
                    ph = self.phi(s)
                    zs[s] = (v - mu) / math.sqrt(mu + (mu * mu / ph if ph else 0.0))
                ks = sorted(zs)
                for i in range(len(ks)):
                    for j in range(i + 1, len(ks)):
                        c = L.corr[(ks[i], ks[j])]
                        a, b = zs[ks[i]], zs[ks[j]]
                        c[0] += a
                        c[1] += b
                        c[2] += a * a
                        c[3] += b * b
                        c[4] += a * b
                        c[5] += 1
                # bezwarunkowe odchylenie od prognozy przedmeczowej (minuty też są niepewne)
                if mu_m >= CORR_MIN:
                    zu = {}
                    for s in CORR_STATS:
                        v, rt = r.get(s), pm["rates"].get(s)
                        if v is None or rt is None:
                            continue
                        mu = rt * mu_m
                        if mu < 0.3:
                            continue
                        ph = self.phi(s)
                        var = mu + (mu * mu / ph if ph else 0.0) + (rt * sd_m) ** 2
                        zu[s] = (v - mu) / math.sqrt(var)
                    if zu:
                        zgame.setdefault(ab, []).append((r["id"], zu))
                # błąd minut gracza (indywidualny)
                ps.res2.add((r["min"] - mu_m) ** 2, self.d_min)
        # korelacje w obrębie meczu: ten sam gracz, koledzy, rywale, gracz–punkty drużyn, drużyna–drużyna
        for ab, lst in zgame.items():
            opp = teams[ab]
            for i, (pid, zu) in enumerate(lst):
                ks = list(zu)
                for x in range(len(ks)):
                    for y in range(x + 1, len(ks)):
                        self._gadd("P", ks[x], ks[y], zu[ks[x]], zu[ks[y]])
                for pid2, zv in lst[i + 1:]:
                    for a_, za in zu.items():
                        for b_, zb in zv.items():
                            self._gadd("T", a_, b_, za, zb)
                if ab < opp:
                    for pid2, zv in zgame.get(opp, []):
                        for a_, za in zu.items():
                            for b_, zb in zv.items():
                                self._gadd("O", a_, b_, za, zb)
                for a_, za in zu.items():
                    if ab in zteam:
                        self._gadd("PT", a_, "pts", za, zteam[ab])
                    if opp in zteam:
                        self._gadd("PO", a_, "pts", za, zteam[opp])
        if len(zteam) == 2:
            self._gadd("TT", "pts", "pts", zteam[g["home"]], zteam[g["away"]])

        # --- aktualizacja stanu drużyn ---
        for ab, rows in rows_by_team.items():
            opp = teams[ab]
            T = self.team(ab)
            if T.season != season:
                if T.season is not None:
                    T.pace.scale(self.p["season_carry"])
                    T.pd.scale(self.p["season_carry"])
                    T.off.scale(self.p["season_carry"])
                    T.dfn.scale(self.p["season_carry"])
                    for gg in "GFC":
                        for s in STATS:
                            T.allowed[gg][s].scale(self.p["season_carry"])
                            T.allowed_m[gg][s].scale(self.p["season_carry"])
                    T.core = {}
                T.season = season
            if pace:
                T.pace.add(pace, self.d_team)
            T.pd.add(scores[ab] - scores[opp], self.d_team)
            T.off.add(scores[ab], self.d_team)
            T.dfn.add(scores[opp], self.d_team)
            # co drużyna `opp` oddała pozycjom tej drużyny -> zapisujemy u rywala
            O = self.team(opp)
            sums = {gg: {s: [0.0, 0.0] for s in STATS} for gg in "GFC"}
            for r in rows:
                gg = group_of(r.get("pos"))
                for s in STATS:
                    v = r.get(s)
                    if v is None:
                        continue
                    sums[gg][s][0] += v * pnorm
                    sums[gg][s][1] += r["min"]
            for gg in "GFC":
                for s in STATS:
                    x, m = sums[gg][s]
                    if m > 0:
                        O.allowed[gg][s].add(x, self.d_team)
                        O.allowed_m[gg][s].add(m, self.d_team)
                        L.rate[gg][s].add(x, self.d_league)
                        L.rate_m[gg][s].add(m, self.d_league)
        if pace:
            L.pace.add(pace, self.d_league)
        L.home_margin.add(g["hs"] - g["as"], self.d_league)

        # --- aktualizacja graczy (w tym statystyki z kolegą / bez niego) ---
        for ab, rows in rows_by_team.items():
            T = self.team(ab)
            absent = self.known_absent(ab, rows)
            played_ids = {r["id"] for r in rows}
            for r in rows:
                ps = self.player(r["id"])
                ps.name = r.get("n", ps.name)
                if ps.team != ab:
                    ps.team = ab
                    ps.last_idx = -1
                    ps.tm = {}
                if ps.season != season:
                    if ps.season is not None:
                        for s in STATS:
                            ps.x[s].scale(self.p["season_carry"])
                            ps.m[s].scale(self.p["season_carry"])
                        for e in (ps.mins, ps.mins_st, ps.mins_bn):
                            e.scale(self.p["season_carry"])
                    ps.season = season
                    ps.tm = {}
                ps.tm_season = season
                ps.g = group_of(r.get("pos")) if r.get("pos") else ps.g
                missed = T.count - ps.last_idx - 1 if ps.last_idx >= 0 else 0
                ps.ret = 1 if missed >= 3 else ps.ret + 1
                ps.mins.add(r["min"], self.d_min)
                (ps.mins_st if r.get("st") else ps.mins_bn).add(r["min"], self.d_min)
                for s in STATS:
                    v = r.get(s)
                    if v is None:
                        continue
                    ps.x[s].add(v * pnorm, self.d_rate)
                    ps.m[s].add(r["min"], self.d_rate)
                ps.last_st = bool(r.get("st"))
                ps.last_idx = T.count
                ps.n += 1
                ps.recent.append((g["date"], r["min"], {s: r.get(s) for s in STATS}, ab == g["home"], teams[ab]))
                # z kim / bez kogo
                for t, tmin in T.core.items():
                    if t == r["id"]:
                        continue
                    rec = ps.tm.get(t)
                    if rec is None:
                        rec = ps.tm[t] = {"na": 0, "np": 0, "ma": 0.0, "mp": 0.0, "xa": {}, "mxa": {}, "xp": {}, "mxp": {}}
                    if t in played_ids:
                        key_n, key_m, key_x, key_mx = "np", "mp", "xp", "mxp"
                    elif t in absent:
                        key_n, key_m, key_x, key_mx = "na", "ma", "xa", "mxa"
                    else:
                        continue
                    rec[key_n] += 1
                    rec[key_m] += r["min"]
                    for s in STATS:
                        v = r.get(s)
                        if v is None:
                            continue
                        rec[key_x][s] = rec[key_x].get(s, 0.0) + v * pnorm
                        rec[key_mx][s] = rec[key_mx].get(s, 0.0) + r["min"]
            # rotacja drużyny: średnie minuty graczy, którzy grają w tej drużynie
            for r in rows:
                ps = self.players[r["id"]]
                T.core[r["id"]] = ps.mins.mean(0.0)
            T.core = {pid: m for pid, m in T.core.items()
                      if m >= CORE_MIN and self.players.get(pid) and self.players[pid].team == ab}
            T.played_prev = played_ids
            T.count += 1
            T.last_date = g["date"]

    def known_absent(self, ab, rows):
        """Ważni gracze rotacji, których nie ma w tym meczu i nie było też w poprzednim meczu drużyny
        (czyli nieobecność znana przed meczem – bez zaglądania w przyszłość)."""
        T = self.team(ab)
        played = {r["id"] for r in rows}
        return {pid for pid in T.core if pid not in played and pid not in T.played_prev}
