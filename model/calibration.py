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
    for (x0, y0, _), (x1, y1, _) in zip(table[:-1], table[1:]):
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
