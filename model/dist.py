"""Rozkłady liczby zdarzeń (punkty, zbiórki, asysty…) z uwzględnieniem niepewności minut."""
import math

# 7 węzłów rozkładu normalnego (środki równych przedziałów prawdopodobieństwa) – mieszanka po minutach
_Z = [-1.4652, -0.7916, -0.3661, 0.0, 0.3661, 0.7916, 1.4652]
_W = [1 / 7] * 7
MAX_MIN = 48.0


def minute_nodes(mu, sd):
    """Węzły (minuty, waga) dla przewidywanych minut ~ N(mu, sd), obcięte do [0.5, 48]."""
    if sd <= 0.05:
        return [(min(MAX_MIN, max(0.5, mu)), 1.0)]
    return [(min(MAX_MIN, max(0.5, mu + z * sd)), w) for z, w in zip(_Z, _W)]


def pmf(mu, disp, kmax):
    """Rozkład P(X=k), k=0..kmax. disp=None -> Poisson; inaczej ujemny dwumianowy o średniej mu
    i wariancji mu + mu^2/disp (disp = parametr „size”: im większy, tym bliżej Poissona)."""
    mu = max(mu, 1e-9)
    out = [0.0] * (kmax + 1)
    if disp is None or disp > 1e6:
        p = math.exp(-mu)
        for k in range(kmax + 1):
            out[k] = p
            p *= mu / (k + 1)
        return out
    r = disp
    q = mu / (r + mu)
    p = math.exp(r * math.log(r / (r + mu)))
    for k in range(kmax + 1):
        out[k] = p
        p *= (k + r) / (k + 1) * q
    return out


def mix_pmf(parts, kmax):
    """Mieszanka rozkładów: parts = [(waga, mu, disp), …]."""
    out = [0.0] * (kmax + 1)
    for w, mu, disp in parts:
        for k, v in enumerate(pmf(mu, disp, kmax)):
            out[k] += w * v
    return out


def kmax_for(mu, disp):
    """Zakres, który obejmuje praktycznie całą masę rozkładu."""
    var = mu + (mu * mu / disp if disp else 0.0)
    return int(mu + 7 * math.sqrt(max(var, 1.0)) + 6)


def cdf_list(p, eps=2e-4):
    """Dystrybuanta P(X<=k) ucięta tam, gdzie ogon jest pomijalny (dla zwięzłego zapisu)."""
    out, s = [], 0.0
    for v in p:
        s += v
        out.append(min(1.0, s))
        if s >= 1 - eps:
            break
    return out


def disp_for(mean, var):
    """Parametr disp z momentów (wariancja ≤ średnia -> Poisson)."""
    return None if var <= mean * 1.0001 else mean * mean / (var - mean)


def baseline_over(vals, line):
    """Obecny model strony (countModel): NB z próbki ostatnich meczów, wariancja ≥ średnia."""
    n = len(vals)
    if not n:
        return None
    m = sum(vals) / n
    v = sum((x - m) ** 2 for x in vals) / (n - 1) if n > 1 else m
    v = max(v, m)
    d = disp_for(m, v)
    k = math.floor(line)
    p = pmf(m, d, max(k, 0) + 1)
    return 1 - sum(p[:k + 1]) if k >= 0 else 1.0


def baseline_pmf_at(vals, x):
    n = len(vals)
    m = sum(vals) / n
    v = sum((y - m) ** 2 for y in vals) / (n - 1) if n > 1 else m
    v = max(v, m)
    return pmf(max(m, 0.05), disp_for(max(m, 0.05), max(v, 0.05)), int(x))[int(x)]
