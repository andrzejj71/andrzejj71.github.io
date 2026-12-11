"""Kalibracja prawdopodobieństw: regresja izotoniczna (PAV) i skalowanie Platta, Brier Score, Log Loss.

Mapa kalibracji jest dopasowywana WYŁĄCZNIE na prognozach wcześniejszych niż te, na których się ją ocenia."""
import math


def isotonic_fit(ps, ys, min_bin=30):
    """Regresja izotoniczna (algorytm PAV) -> lista punktów (p, p_skalibrowane) rosnąca w p.
    Bloki mniejsze niż min_bin są łączone z sąsiadami, żeby mapa nie odwzorowywała szumu."""
    pts = sorted(zip(ps, ys))
    blocks = []                      # [suma_p, suma_y, n]
    for p, y in pts:
        blocks.append([p, float(y), 1])
        while len(blocks) > 1 and (blocks[-2][1] / blocks[-2][2] >= blocks[-1][1] / blocks[-1][2]
                                   or blocks[-2][2] < min_bin):
            b = blocks.pop()
            blocks[-1][0] += b[0]
            blocks[-1][1] += b[1]
            blocks[-1][2] += b[2]
    if len(blocks) > 1 and blocks[-1][2] < min_bin:
        b = blocks.pop()
        blocks[-1] = [blocks[-1][0] + b[0], blocks[-1][1] + b[1], blocks[-1][2] + b[2]]
    return [(round(sp / n, 4), round(sy / n, 4), n) for sp, sy, n in blocks]


def isotonic_apply(table, p):
    """Interpolacja liniowa między środkami bloków; poza zakresem – wartość skrajnego bloku."""
    if not table:
        return p
    if p <= table[0][0]:
        return table[0][1]
    if p >= table[-1][0]:
        return table[-1][1]
    for t0, t1 in zip(table[:-1], table[1:]):
        x0, y0, x1, y1 = t0[0], t0[1], t1[0], t1[1]
        if x0 <= p <= x1:
            return y0 + (y1 - y0) * (p - x0) / (x1 - x0) if x1 > x0 else y1
    return p


def platt_fit(ps, ys, iters=200):
    """Skalowanie Platta na logitach: p' = σ(a·logit(p) + b). Zwraca (a, b)."""
    a, b = 1.0, 0.0
    xs = [math.log(max(p, 1e-6) / max(1 - p, 1e-6)) for p in ps]
    for _ in range(iters):           # metoda Newtona
        ga = gb = haa = hab = hbb = 0.0
        for x, y in zip(xs, ys):
            q = 1 / (1 + math.exp(-(a * x + b)))
            d = q - y
            w = q * (1 - q)
            ga += d * x
            gb += d
            haa += w * x * x
            hab += w * x
            hbb += w
        det = haa * hbb - hab * hab
        if abs(det) < 1e-12:
            break
        da = (hbb * ga - hab * gb) / det
        db = (haa * gb - hab * ga) / det
        a -= da
        b -= db
        if abs(da) < 1e-7 and abs(db) < 1e-7:
            break
    return a, b


def platt_apply(ab, p):
    a, b = ab
    x = math.log(max(p, 1e-6) / max(1 - p, 1e-6))
    return 1 / (1 + math.exp(-(a * x + b)))


def brier(ps, ys):
    return sum((p - y) ** 2 for p, y in zip(ps, ys)) / max(len(ps), 1)


def logloss(ps, ys):
    e = 1e-6
    return -sum(y * math.log(max(p, e)) + (1 - y) * math.log(max(1 - p, e)) for p, y in zip(ps, ys)) / max(len(ps), 1)


# ---------- rozkład normalny i prawdopodobieństwa dla par (kupony z dwóch typów) ----------
def ncdf(z):
    return 0.5 * math.erfc(-z / math.sqrt(2))


def nppf(p):
    """Odwrotność dystrybuanty N(0,1) (algorytm Acklama, błąd < 1e-9 po korekcie Newtona)."""
    p = min(max(p, 1e-12), 1 - 1e-12)
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02, 1.383577518672690e+02,
         -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02, 6.680131188771972e+01,
         -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00, -2.549732539343734e+00,
         4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00, 3.754408661907416e+00]
    pl = 0.02425
    if p < pl:
        q = math.sqrt(-2 * math.log(p))
        x = (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    elif p > 1 - pl:
        q = math.sqrt(-2 * math.log(1 - p))
        x = -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    else:
        q = p - 0.5
        r = q * q
        x = (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)
    e = ncdf(x) - p
    u = e * math.sqrt(2 * math.pi) * math.exp(x * x / 2)
    return x - u / (1 + x * u / 2)


def both_hit(p1, p2, rho, steps=200):
    """P(oba typy wejdą) przy korelacji ρ zmiennych ukrytych (kopuła Gaussa): P(Z1 > a, Z2 > b)."""
    if abs(rho) < 1e-6:
        return p1 * p2
    a, b = nppf(1 - p1), nppf(1 - p2)
    s = math.sqrt(max(1 - rho * rho, 1e-9))
    hi = 8.0
    if a >= hi:
        return 0.0
    h = (hi - a) / steps
    tot = 0.0
    for i in range(steps + 1):
        z = a + i * h
        f = math.exp(-z * z / 2) / math.sqrt(2 * math.pi) * (1 - ncdf((b - rho * z) / s))
        tot += f * (1 if i in (0, steps) else (4 if i % 2 else 2))
    return max(0.0, min(min(p1, p2), tot * h / 3))
