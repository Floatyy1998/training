# Machu Picchu an der Strecke: Terrassen, dachlose Granithäuser mit Trapezfenstern und steilen Giebeln, Sonnentempel mit runder Mauer, Intihuatana, Haus des Wächters mit Strohdach.
# Achsen: Nord nach +y, z oben, Meter, Nullpunkt 13,1642 S 72,5452 W, z = 0 auf 2400 m. Umrisse aus der Karte (OpenStreetMap, ODbL) und Geländehöhen der Welt in machupicchu.json.
# Kachel inka_mauer aus tex_inka.py (eigenes Werk, CC0), Feldstein und Stroh CC0. Aufruf: blender -b --factory-startup -P mark_machupicchu.py -- <Texturensammlung> <Ausgabeordner> [stadt_west,stadt_ost,stadt_nord,terrassen,huegel]
import json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from mark import argumente  # noqa: E402
from mark_bayon import zufall  # noqa: E402
from mark_teile_asien import MalA, arbeite, welt  # noqa: E402

D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'machupicchu.json'), encoding='utf-8'))
ORT, NULL = tuple(D['ort']), 2400.
_h = D['hoehen']
HH = np.array(_h['h'], float).reshape(_h['ny'], _h['nx'])
WEG = D['weg']
SONNE = (47.5, 9.5)  # Mitte des Sonnentempels


def H(x, y):
    """Gelände der Welt in Metern über 2400"""
    a, b = (x - _h['x0']) / _h['schritt'], (y - _h['y0']) / _h['schritt']
    i, j = int(min(max(a, 0), _h['nx'] - 2)), int(min(max(b, 0), _h['ny'] - 2))
    a, b = a - i, b - j
    return float((HH[j, i] * (1 - a) + HH[j, i + 1] * a) * (1 - b) + (HH[j + 1, i] * (1 - a) + HH[j + 1, i + 1] * a) * b)


def zum_weg(x, y):
    """Abstand zur Mitte der Strecke und ihre Höhe über 2400"""
    d, z = min((math.hypot(x - q[0], y - q[1]), q[2]) for q in WEG)
    return d, z - NULL


def rechteck(r):
    """Kleinstes Rechteck um einen Umriss: Mitte, Richtung der langen Seite, halbe Länge, halbe Breite, Füllgrad"""
    P, best = np.array(r, float), None
    for i in range(len(P)):
        e = P[(i + 1) % len(P)] - P[i]
        l = np.linalg.norm(e)
        if l < 1.:
            continue
        u = e / l
        v = np.array((-u[1], u[0]))
        a, b = P @ u, P @ v
        A = (np.ptp(a)) * (np.ptp(b))
        if best is None or A < best[0]:
            m = u * (a.min() + a.max()) / 2 + v * (b.min() + b.max()) / 2
            best = (A, m, u, np.ptp(a) / 2, np.ptp(b) / 2) if np.ptp(a) >= np.ptp(b) else (A, m, v, np.ptp(b) / 2, np.ptp(a) / 2)
    x, y = P[:, 0], P[:, 1]
    fl = abs(float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))) / 2
    return (*best[1:], fl / best[0])


# ---------- Mauer mit Trapezöffnungen ----------
def wand(N, a, b, z0, oben, t, off, mat, st, innen=None, kappen=(True, True), neig=.045):
    """Mauer von a nach b, Außenseite rechts der Laufrichtung. oben: [(u, z)] Mauerkrone, off: [(u, breite, von, bis, durch)] Öffnungen (oben schmaler), durch=False ist eine Nische auf der Innenseite.
    Beide Seiten neigen sich nach innen, wie die Inka bauten"""
    L = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = uy, -ux
    hk = max(z for _, z in oben) - z0
    dick = lambda z: t / 2 - neig * max(0., min(hk, z - z0)) * .5
    P = lambda u, s, z: (a[0] + ux * u + nx * s * dick(z), a[1] + uy * u + ny * s * dick(z), z)
    Z = lambda u: float(np.interp(u, [q[0] for q in oben], [q[1] for q in oben]))
    fuss = z0 - 3.2
    innen = innen or mat

    def feld(pkt, s, m):
        q = [P(u, s, z) for u, z in pkt]
        N.flaeche(q if s > 0 else q[::-1], m)
    grenzen = sorted({0., L, *[u for u, _ in oben if 0 < u < L]})
    for s, m in ((1, mat), (-1, innen)):
        da = sorted(o for o in off if o[4] or s < 0)
        zellen, letzt = [], 0.
        for i, (u, w, zu, zo, durch) in enumerate(da):
            c1 = (u + da[i + 1][0]) / 2 if i + 1 < len(da) else L
            zellen.append((letzt, c1, u, w, z0 + zu, z0 + zo))
            letzt = c1
        if not da:
            zellen = [(0., L, None, 0, 0, 0)]
        for c0, c1, u, w, zu, zo in zellen:
            kr = [(c1, Z(c1))] + [(q, Z(q)) for q in reversed(grenzen) if c0 < q < c1] + [(c0, Z(c0))]
            if u is None:
                feld([(c0, fuss), (c1, fuss)] + kr, s, m)
                continue
            wo = w * .80
            # Unter einem Giebel endet jedes Stück an der Schräge: li, re = wo die Krone die Höhe z erreicht
            stuetz = [c0] + [q for q in grenzen if c0 < q < c1] + [c1]
            def quer(z, folge):
                for q, k in zip(folge, folge[1:]):
                    if Z(q) >= z:
                        return q
                    if Z(k) >= z:
                        return q + (k - q) * (z - Z(q)) / (Z(k) - Z(q))
                return folge[-1]
            lu, lo, ru, ro = quer(zu, stuetz), quer(zo, stuetz), quer(zu, stuetz[::-1]), quer(zo, stuetz[::-1])
            zw = lambda p, q: [(k, Z(k)) for k in stuetz if p + 1e-6 < k < q - 1e-6]
            fuss_l, fuss_r = ([(c0, Z(c0))] if lu > c0 else []), ([(c1, Z(c1))] if ru < c1 else [])
            feld([(c0, fuss), (c1, fuss)] + fuss_r + zw(ru, c1)[::-1] + [(ru, zu), (lu, zu)] + zw(c0, lu)[::-1] + fuss_l, s, m)
            feld([(lu, zu), (u - w / 2, zu), (u - wo / 2, zo), (lo, zo)] + zw(lu, lo)[::-1], s, m)
            feld([(u + w / 2, zu), (ru, zu)] + zw(ro, ru)[::-1] + [(ro, zo), (u + wo / 2, zo)], s, m)
            feld([(lo, zo), (ro, zo)] + ([(c1, Z(c1))] if ro >= c1 else []) + zw(lo, ro)[::-1] + ([(c0, Z(c0))] if lo <= c0 else []), s, m)
    for u, w, zu, zo, durch in off:  # Laibungen
        zu, zo, wo = z0 + zu, z0 + zo, w * .80
        r = [(u - w / 2, zu), (u + w / 2, zu), (u + wo / 2, zo), (u - wo / 2, zo)]
        q0 = [P(x, -1, z) for x, z in r]
        q1 = [P(x, 1, z) for x, z in r] if durch else [tuple(p + d * .34 for p, d in zip(k[:2], (nx, ny))) + (k[2],) for k in q0]
        for i in range(4):
            j = (i + 1) % 4
            N.flaeche([q0[j], q0[i], q1[i], q1[j]], innen)
        if not durch:
            N.flaeche(q1[::-1], 'nische')
    for (u, z), (v, q) in zip(oben, oben[1:]):
        N.flaeche([P(u, 1, z), P(v, 1, q), P(v, -1, q), P(u, -1, z)], 'krone')
    for da, u in zip(kappen, (0., L)):
        if da:
            q = [P(u, 1, fuss), P(u, 1, Z(u)), P(u, -1, Z(u)), P(u, -1, fuss)]
            N.flaeche(q if u == 0 else q[::-1], mat)


def krone(L, z, saat, st, rau=.35, stueck=2.6):
    """Ausgebrochene Mauerkrone"""
    n = max(1, round(L / (stueck, 6., 99.)[st]))
    return [(L * i / n, z - rau * zufall(saat, i, 7) ** 1.6 * 2.) for i in range(n + 1)]


def haus(N, m, u, a, b, z0, st, saat, h=2.7, dach=False, mat='feld', offen=1, giebel=True):
    """Dachloses Haus: m Mitte, u Richtung der langen Seite, a, b halbe Länge und Breite (außen). offen: Seite mit den Türen"""
    u = np.array(u) * offen
    v = np.array((-u[1], u[0]))
    t = min(.82, b * .34)
    K = lambda x, y: tuple(m + u * x + v * y)
    a_, b_ = a - t / 2, b - t / 2
    z0 += .06
    n = max(1, round((2 * a - 2.) / 3.4)) if a > 2.4 else 1
    tuer = [(2 * a_ * (i + .5) / n, 1.02, .0, min(2.05, h - .45), True) for i in range(n)]
    if st < 2 and a > 4.2:  # zwischen den Türen kleine Fenster
        tuer += [(2 * a_ * i / n, .55, 1.05, min(1.85, h - .5), True) for i in range(1, n)]
    k = max(1, round(2 * a_ / 1.7))
    nischen = [(2 * a_ * (i + .5) / k, .52, 1.15, 1.85, False) for i in range(k)] if st == 0 else []
    glatt = 0. if dach else 1.
    wand(N, K(-a_, -b_), K(a_, -b_), z0, krone(2 * a_, z0 + h, saat, st, .30 * glatt), t, tuer if st < 2 else [], mat, st)
    wand(N, K(a_, b_), K(-a_, b_), z0, krone(2 * a_, z0 + h, saat + 1, st, .34 * glatt), t, nischen, mat, st)
    first = b_ * 1.18
    for e in (-1, 1):
        L = 2 * b_
        z = z0 + h - .1
        stumpf = 0. if dach else .10 + .32 * zufall(saat, e, 3) ** 2
        if giebel and zufall(saat, e, 5) > .12:
            r = lambda q: 0. if dach or st == 2 else .22 * (zufall(saat, e, q) - .5)
            k0, k1 = L / 2 * (1 - stumpf), L / 2 * (1 + stumpf)
            o = [(0., z), (k0 * .5, z + first * (1 - stumpf) * .5 + r(1)), (k0, z + first * (1 - stumpf) + r(2)), (max(k1, k0 + .02), z + first * (1 - stumpf) - abs(r(4))), (L - k0 * .5, z + first * (1 - stumpf) * .5 + r(6)), (L, z)]
        else:
            o = krone(L, z, saat + 9 + e, st, .5)
        off = [(L / 2 + s * min(1.0, L * .22), .48, h + .1, h + .1 + min(.85, first * .42), True) for s in ((-1, 1) if L > 4.6 else (0,))] if giebel and st < 2 and first > 1.7 else []
        if st == 0:
            off += [(L / 2 + s * L * .24, .5, 1.15, 1.85, False) for s in (-1, 1)] if not off or L > 3.2 else []
        off = [o_ for o_ in off if z0 + o_[3] < np.interp(o_[0], [q[0] for q in o], [q[1] for q in o]) - .15]
        # Fenster und Nischen liegen in getrennten Reihen: nur eine Reihe je Seite, sonst überschneiden sich die Zellen
        fen = [q for q in off if q[4]] or off
        wand(N, K(a_, -b_) if e > 0 else K(-a_, b_), K(a_, b_) if e > 0 else K(-a_, -b_), z0, o, t, fen, mat, st)
    if dach:
        strohdach(N, K, a, b, z0 + h - .15, st)


def strohdach(N, K, a, b, z, st):
    """Steiles Dach aus Ichu-Gras, dick und unten gerade geschnitten"""
    U, T = .55, .38
    f = (b + U) * 1.22
    for s in (-1, 1):
        p = lambda x, y, zz: (*K(x, s * y), zz)
        A = [p(-a - .45, b + U, z - U * .9), p(a + .45, b + U, z - U * .9), p(a + .45, 0., z + f), p(-a - .45, 0., z + f)]
        q = [(x, y, zz - T) for x, y, zz in A]
        N.flaeche(A if s < 0 else A[::-1], 'stroh')
        N.flaeche(q[::-1] if s < 0 else q, 'stroh')
        for i, j in ((0, 1), (1, 2), (3, 0)):
            r = [q[i], q[j], A[j], A[i]]
            N.flaeche(r if s < 0 else r[::-1], 'stroh')


# ---------- Terrassen ----------
LINIEN = [[tuple(q) for q in l] for l in D['mauern']]


def teile(l, schritt):
    """Linie in gleichmäßige Stücke"""
    s = [0.]
    for p, q in zip(l, l[1:]):
        s.append(s[-1] + math.dist(p, q))
    n = max(1, math.ceil(s[-1] / schritt))
    w = np.linspace(0, s[-1], n + 1)
    return [(float(np.interp(k, s, [p[0] for p in l])), float(np.interp(k, s, [p[1] for p in l]))) for k in w]


def _trifft(p, d, weit, ohne):
    """Abstand von p in Richtung d bis zur nächsten anderen Mauer"""
    best = weit
    for i, l in enumerate(LINIEN):
        if i == ohne:
            continue
        for a, b in zip(l, l[1:]):
            ex, ey = b[0] - a[0], b[1] - a[1]
            det = d[0] * -ey + d[1] * ex
            if abs(det) < 1e-9:
                continue
            rx, ry = a[0] - p[0], a[1] - p[1]
            t, k = (rx * -ey + ry * ex) / det, (d[0] * ry - d[1] * rx) / det
            if .8 < t < best and 0 <= k <= 1:
                best = t
    return best


def terrasse(N, nr, l, st):
    """Stützmauer mit der Grasstufe dahinter: Oberkante so hoch wie das Gelände an der nächsten Mauer bergauf"""
    P = teile(l, (5., 11., 26.)[st])
    m = P[len(P) // 2] if len(P) > 2 else ((P[0][0] + P[-1][0]) / 2, (P[0][1] + P[-1][1]) / 2)
    ex, ey = P[-1][0] - P[0][0], P[-1][1] - P[0][1]
    L = math.hypot(ex, ey)
    if L < 1.5:
        return
    n = (-ey / L, ex / L)
    if H(m[0] + n[0] * 4, m[1] + n[1] * 4) < H(m[0] - n[0] * 4, m[1] - n[1] * 4):
        P, n = P[::-1], (-n[0], -n[1])  # bergauf liegt jetzt links der Laufrichtung
    d = _trifft(m, n, 8.5, nr)
    d = 2.8 if d >= 8.5 else d + .3
    R = []
    for i, (x, y) in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]
        l_ = math.dist(a, b) or 1.
        q = (-(b[1] - a[1]) / l_, (b[0] - a[0]) / l_)
        g = H(x, y)
        o = max(H(x + q[0] * d * k, y + q[1] * d * k) for k in (.25, .5, .75, 1.)) + .12
        wd, wz = zum_weg(x, y)
        if wd < 6.5:  # neben der Strecke nie über Brusthöhe und nie auf dem Weg
            o = min(o, wz + 2.4)
        R.append([x, y, q, min(max(o, g + .45), g + 3.4), min(g, H(x - q[0] * 1.5, y - q[1] * 1.5)) - 1.6])
    z = [r[3] for r in R]
    for i, r in enumerate(R):
        r[3] = sum(z[max(0, i - 1):i + 2]) / len(z[max(0, i - 1):i + 2])
    T, W = .75, .24  # Mauerkrone aus Stein, steht über dem Gras: nur so sieht man von oben, dass es Mauern sind
    weg = [zum_weg((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)[0] < 2.7 for A, B in zip(R, R[1:])]
    for i, (A, B) in enumerate(zip(R, R[1:])):
        f = lambda r, t, zz: (r[0] + r[2][0] * t, r[1] + r[2][1] * t, zz)
        mitte = ((A[0] + B[0]) / 2 + A[2][0] * d / 2, (A[1] + B[1]) / 2 + A[2][1] * d / 2)
        if weg[i]:
            continue
        kr = lambda r, k: r[3] + W - .16 * zufall(nr, k, 5)
        za, zb = kr(A, i), kr(B, i + 1)
        N.flaeche([f(A, -.07 * (za - A[4]), A[4]), f(B, -.07 * (zb - B[4]), B[4]), f(B, 0., zb), f(A, 0., za)], 'terrasse')
        N.flaeche([f(A, 0., za), f(B, 0., zb), f(B, T, zb), f(A, T, za)], 'krone')
        if st < 2:
            N.flaeche([f(B, T, B[3] - .15), f(A, T, A[3] - .15), f(A, T, za), f(B, T, zb)], 'terrasse')
        if zum_weg(*mitte)[0] > 3.:
            N.flaeche([f(A, T, A[3]), f(B, T, B[3]), f(B, d, B[3]), f(A, d, A[3])], 'gras')
            hinten = [H(*f(r, d + .3, 0.)[:2]) - r[3] for r in (A, B)]
            if min(hinten) < -.05:  # dort fällt der Hang wieder ab: Mauer auch auf der Rückseite
                N.flaeche([f(B, d, B[3] + hinten[1] - 1.2), f(A, d, A[3] + hinten[0] - 1.2), f(A, d, A[3]), f(B, d, B[3])], 'terrasse')
            for r, ende in ((A, i == 0 or weg[i - 1]), (B, i == len(R) - 2 or weg[i + 1])):  # Seiten der Stufe
                if ende:
                    q = [f(r, 0., r[4]), f(r, 0., r[3] + .02), f(r, d, r[3] + .02), f(r, d, r[4])]
                    N.flaeche(q if r is A else q[::-1], 'terrasse')


# ---------- Obere Terrassen zwischen Strecke und Haus des Wächters ----------
STUFE = 2.1
OBEN = [(44., -58.), (84., -44.), (122., -60.), (150., -72.), (176., -98.), (192., -132.), (204., -168.), (196., -196.), (160., -200.), (110., -182.), (62., -158.), (40., -112.)]


def in_ring(x, y, ring):
    c = False
    for (a, b), (p, q) in zip(ring, ring[1:] + ring[:1]):
        if (b > y) != (q > y) and x < (p - a) * (y - b) / (q - b) + a:
            c = not c
    return c


def _glatt(P, n=2):
    for _ in range(n):
        P = [P[0]] + [tuple((a[k] + 2 * b[k] + c[k]) / 4 for k in (0, 1)) for a, b, c in zip(P, P[1:], P[2:])] + [P[-1]]
    return P


def hoehenlinien(z, s=3.):
    """Linien gleicher Höhe des Geländes im oberen Hang, bergauf liegt links der Laufrichtung"""
    x0, x1 = min(p[0] for p in OBEN), max(p[0] for p in OBEN)
    y0, y1 = min(p[1] for p in OBEN), max(p[1] for p in OBEN)
    nx, ny = int((x1 - x0) / s) + 1, int((y1 - y0) / s) + 1
    h = [[H(x0 + i * s, y0 + j * s) - z for i in range(nx + 1)] for j in range(ny + 1)]
    geh = {}
    def kante(a, b):  # Schnittpunkt auf einer Gitterkante
        u, v = h[a[1]][a[0]], h[b[1]][b[0]]
        k = u / (u - v)
        return (x0 + (a[0] + (b[0] - a[0]) * k) * s, y0 + (a[1] + (b[1] - a[1]) * k) * s)
    for j in range(ny):
        for i in range(nx):
            for d in (((i, j), (i + 1, j), (i + 1, j + 1)), ((i, j), (i + 1, j + 1), (i, j + 1))):
                o = [h[q[1]][q[0]] > 0 for q in d]
                if all(o) or not any(o):
                    continue
                e = [(d[k], d[(k + 1) % 3]) for k in range(3) if o[k] != o[(k + 1) % 3]]
                # Kante hinauf -> Kante hinunter: oben liegt rechts, darum wird die Linie am Ende umgedreht
                ab = next(q for q in e if h[q[0][1]][q[0][0]] > 0)
                auf = next(q for q in e if q is not ab)
                geh[tuple(sorted(auf))] = (tuple(sorted(ab)), kante(*auf), kante(*ab))
    linien, ziele = [], {v[0] for v in geh.values()}
    for start in [k for k in geh if k not in ziele] + list(geh):
        P, k = [], start
        while k in geh:
            n, a, b = geh.pop(k)
            P += [a] if not P else []
            P.append(b)
            k = n
        if len(P) > 1:
            linien.append(P[::-1])
    return linien


def obere(N, st, nur=None):
    """Stützmauern entlang der Höhenlinien, dahinter ebenes Gras bis zur nächsten Mauer"""
    lang = (4.5, 9., 22.)[st]
    unten = min(z for *_, z in [(p[0], p[1], H(*p)) for p in OBEN]) + .4
    k = -1
    while True:
        k += 1
        z0 = unten + k * STUFE
        if z0 > max(H(x, y) for x in range(44, 206, 6) for y in range(-200, -44, 6)):
            break
        z1 = z0 + STUFE
        for L in hoehenlinien(z0):
            P = teile(_glatt(L, 4), lang)
            R = []
            for i, (x, y) in enumerate(P):
                a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]
                l_ = math.dist(a, b) or 1.
                n = (-(b[1] - a[1]) / l_, (b[0] - a[0]) / l_)
                d = .8
                while d < 9. and H(x + n[0] * d, y + n[1] * d) < z1 + .05:
                    d += .3
                R.append((x, y, n, d + .5, in_ring(x, y, OBEN) and zum_weg(x, y)[0] > 5.2))
            gut = [A[4] and B[4] for A, B in zip(R, R[1:])]
            # Einzelstücke unter 9 m sind keine Terrasse
            i = 0
            while i < len(gut):
                j = i
                while j < len(gut) and gut[j]:
                    j += 1
                if 0 < j - i and (j - i) * lang < 9.:
                    gut[i:j] = [False] * (j - i)
                i = max(j, i + 1)
            T, W = .7, .22
            top = z1 + .10
            for i, (A, B) in enumerate(zip(R, R[1:])):
                if not gut[i]:
                    continue
                f = lambda r, t, zz: (r[0] + r[2][0] * t, r[1] + r[2][1] * t, zz)
                kr = lambda q: top + W - .20 * zufall(k, q, 7) - (.55 if zufall(k, q, 9) < .07 else 0)
                za, zb, u = kr(i), kr(i + 1), min(H(A[0], A[1]), H(B[0], B[1])) - 1.5
                N.flaeche([f(A, -.10, u), f(B, -.10, u), f(B, .06, zb), f(A, .06, za)], 'terrasse')
                N.flaeche([f(A, .06, za), f(B, .06, zb), f(B, T, zb), f(A, T, za)], 'krone')
                if st < 2:
                    N.flaeche([f(B, T, top - .12), f(A, T, top - .12), f(A, T, za), f(B, T, zb)], 'terrasse')
                N.flaeche([f(A, T, top), f(B, T, top), f(B, B[3], top), f(A, A[3], top)], 'gras')
                if nur is not None:
                    m = [(p + q) / 2 for p, q in zip(f(A, (T + A[3]) / 2, top), f(B, (T + B[3]) / 2, top))]
                    nur.append((*m, (A[3] + B[3]) / 2 - T, zum_weg(m[0], m[1])[0], math.atan2(B[0] - A[0], B[1] - A[1])))
                for r, ende, vor in ((A, i == 0 or not gut[i - 1], 1), (B, i == len(gut) - 1 or not gut[i + 1], 0)):
                    if ende:
                        q = [f(r, 0., u), f(r, 0., top + W), f(r, r[3], top + W * .4), f(r, r[3], u)]
                        N.flaeche(q if vor else q[::-1], 'terrasse')


# ---------- Stoffe ----------
def flechten(M, stark=.45):
    def mehr(k, c):
        hell = k.spanne(k.plus(k.rauschen(.8, 5, .68, versatz=21.), k.mal(k.rauschen(3., 4, .6, versatz=23.), .30)), .62, .84, 0, stark, weich=True)
        dunkel = k.spanne(k.rauschen(.5, 5, .65, versatz=27.), .52, .76, 0, .55, weich=True)
        return k.mix(hell, k.mix(dunkel, c, (.12, .11, .095)), (.52, .51, .45))
    return mehr


def stoffe(M):
    S = dict(schmutz=.35, var=.12, streifen=.3, kante=0., dreck=(.10, .09, .07), dichte=.45, mehr=flechten(M))
    M.foto('feld', 'stone_wall', 2.7, einfarbig=True, hell=.27, farbe=(1.07, 1., .89), patina=.05, moos=.06, **S)
    M.foto('terrasse', 'stone_wall', 2.7, einfarbig=True, hell=.25, farbe=(1.05, 1., .88), patina=.05, moos=.14, **S)
    M.foto('inka', 'inka_mauer', 4., hell=.33, farbe=(1.02, 1., .95), patina=.03, moos=0., **{**S, 'schmutz': .25})
    M.foto('krone', 'stone_wall', 2.7, einfarbig=True, hell=.29, farbe=(1.04, 1., .88), moos=.30, **S)
    M.foto('nische', 'stone_wall', 2.7, einfarbig=True, hell=.10, farbe=(1.07, 1., .9), schmutz=.2, var=.1, streifen=0., kante=0., dichte=.3)
    M.foto('gras', 'Grass004', 1.6, einfarbig=True, hell=.150, farbe=(.94, 1.10, .27), schmutz=0., var=.22, streifen=0., kante=0., streu=True, dichte=.25, rau=3.6)
    M.foto('fels', 'marble_cliff_01', 6., einfarbig=True, hell=.26, farbe=(1.03, 1., .92), schmutz=.3, var=.2, streifen=.4, kante=0., moos=.12, dichte=.4, mehr=flechten(M))
    M.foto('stroh', 'thatch_roof_angled', 2.4, einfarbig=True, hell=.23, farbe=(1.18, 1., .70), schmutz=.35, var=.15, streifen=.35, kante=0., dichte=.5)


# ---------- Einteilung ----------
def _dabei(r):
    """Umriss frei von der Strecke? Sonst wird er kleiner gerechnet oder fällt weg"""
    m, u, a, b, voll = rechteck(r)
    v = np.array((-u[1], u[0]))
    for _ in range(12):
        ecken = [m + u * a * i + v * b * j for i in np.linspace(-1, 1, 9) for j in (-1, 0, 1)]
        nah = min((zum_weg(*e)[0], k) for k, e in enumerate(ecken))
        if nah[0] >= 2.8:
            return m, u, a, b, voll
        e = ecken[nah[1]] - m
        if abs(e @ u) / a >= abs(e @ v) / b:
            m, a = m - u * math.copysign(.3, e @ u), a - .3
        else:
            m, b = m - v * math.copysign(.25, e @ v), b - .25
        if a < 1.7 or b < 1.3:
            return None
    return None


def haeuser(N, st, wo, ab):
    for i, q in enumerate(D['haeuser']):
        R_ = _dabei(q['r'])
        if R_ is None:
            continue
        m, u, a, b, voll = R_
        if not wo(m[0], m[1]) or math.hypot(m[0] - SONNE[0], m[1] - SONNE[1]) < 8.5:
            continue
        v = np.array((-u[1], u[0]))
        g = [H(*(m + u * a * s + v * b * t)) for s in (-1, 0, 1) for t in (-1, 0, 1)]
        z = max(np.mean(g), max(g) - 1.1)
        ziel = np.array(min(((math.hypot(p[0] - m[0], p[1] - m[1]), p[0], p[1]) for p in WEG))[1:3])
        offen = 1 if (ziel - m) @ v < 0 else -1  # Türen zur Strecke hin
        heilig = m[0] < 5 and 45 < m[1] < 80
        stroh = q['n'] == 'Casa del Guardian' or (m[0] > 155 and i % 2 == 0)
        if b > 5.6 and not heilig:  # Hof: niedrige Mauer rundum
            haus(N, m, u, a, b, z, st, i * 7, 2.0, False, 'feld', offen, giebel=False)
        else:
            haus(N, m, u, a, b, z, st, i * 7, 3.3 if heilig else 2.45 + .5 * zufall(i, 3), stroh, 'inka' if heilig or i % 9 == 4 else 'feld', offen, giebel=not heilig or b < 3.6)
        ab.append((m, a))


def sonnentempel(N, st):
    """Halbrunde Mauer aus feinstem Mauerwerk auf einem Felsen, darin zwei Trapezfenster, dahinter die gerade Wand"""
    x, y = SONNE
    z0 = max(H(x + 5 * math.cos(w), y + 5 * math.sin(w)) for w in np.linspace(0, 6.28, 9)) + 1.5
    n = (20, 10, 6)[st]
    for lage, (r, z_u, z_o) in enumerate(((6.0, z0 - 6., z0 - .7), (5.35, z0 - .8, z0 + .1))):  # Fels darunter
        k = (18, 10, 6)[st]
        rad = [r + (.9 * zufall(lage, i, 1) - .3) for i in range(k)]
        P = [[(x + (rad[i] - .5 * j) * math.cos(6.2832 * i / k), y + (rad[i] - .5 * j) * math.sin(6.2832 * i / k), (z_u, z_o - .5 * zufall(i, lage, 4))[j]) for i in range(k)] for j in (0, 1)]
        for i in range(k):
            j = (i + 1) % k
            N.flaeche([P[0][i], P[0][j], P[1][j], P[1][i]], 'fels')
        N.flaeche(P[1], 'fels')
    ro, ri, h = 4.7, 3.95, 3.9
    a0, a1 = math.radians(-65), math.radians(125)
    w = np.linspace(a0, a1, n + 1)
    Q = lambda r, t, z: (x + r * math.cos(t), y + r * math.sin(t), z)
    z1 = z0 + h
    fenster = {round(n * .33), round(n * .72)} if st < 2 else set()
    for i in range(n):
        t, q = w[i], w[i + 1]
        for r, s in ((ro, 1), (ri, -1)):
            e = -.22 * s
            pl = [(z0 - 1.2, z1)] if i not in fenster else [(z0 - 1.2, z0 + 1.25), (z0 + 2.15, z1)]
            for za, zb in pl:
                k = lambda z: r + e * max(0., z - z0) / h
                f = [Q(k(za), t, za), Q(k(za), q, za), Q(k(zb), q, zb), Q(k(zb), t, zb)]
                N.flaeche(f if s > 0 else f[::-1], 'inka')
        if i in fenster:
            for za in (z0 + 1.25, z0 + 2.15):
                f = [Q(ro - .1, t, za), Q(ro - .1, q, za), Q(ri + .1, q, za), Q(ri + .1, t, za)]
                N.flaeche(f if za < z0 + 2 else f[::-1], 'inka')
            for k, s in ((t, 1), (q, -1)):
                f = [Q(ro - .1, k, z0 + 1.25), Q(ri + .1, k, z0 + 1.25), Q(ri + .1, k, z0 + 2.15), Q(ro - .1, k, z0 + 2.15)]
                N.flaeche(f[::-1] if s > 0 else f, 'inka')
        N.flaeche([Q(ro - .22, t, z1), Q(ro - .22, q, z1), Q(ri + .22, q, z1), Q(ri + .22, t, z1)], 'krone')
    A, B = Q(4.33, a1, 0)[:2], Q(4.33, a0, 0)[:2]
    L = math.dist(A, B)
    wand(N, A, B, z0, krone(L, z1, 77, st, .15), .8, [(L * .5, 1.05, 0., 2.15, True), (L * .2, .5, 1.3, 2., False), (L * .8, .5, 1.3, 2., False)] if st < 2 else [], 'inka', st)


def intihuatana(N, st):
    """Gipfelplatz: zwei Mauerkränze und der gehauene Stein mit dem Zeiger"""
    x, y = -52., 125.
    z = max(H(x + i, y + j) for i in (-5, 0, 5) for j in (-5, 0, 5))
    for r, o in ((8.5, .4), (5.6, 1.5)):
        k = (14, 9, 6)[st]
        P = [(x + r * (1 + .10 * zufall(i, r)) * math.cos(6.2832 * i / k), y + r * .8 * (1 + .10 * zufall(i, r)) * math.sin(6.2832 * i / k)) for i in range(k)]
        for i in range(k):
            a, b = P[i], P[(i + 1) % k]
            N.flaeche([(*a, z - 6.), (*b, z - 6.), (*b, z + o), (*a, z + o)], 'inka')
        N.flaeche([(*p, z + o) for p in P], 'gras' if o < 1 else 'krone')
    N.quader(x - 1.9, y - 1.3, z + 1.4, x + 1.7, y + 1.4, z + 1.9, 'fels', 'u', dreh=12)
    N.quader(x - 1.2, y - 1.0, z + 1.9, x + 1.3, y + .9, z + 2.35, 'fels', 'u', dreh=12)
    N.quader(x - .28, y - .32, z + 2.35, x + .30, y + .30, z + 3.55, 'fels', 'u', dreh=12)


def felsen(N, st, stellen):
    """Einzelne Granitblöcke zwischen den Mauern"""
    for i, (x, y, r) in enumerate(stellen):
        k, z = (9, 6, 5)[st], H(x, y)
        o = None
        for zz, f in ((-1.5, 1.05), (r * .35, 1.), (r * .8, .72), (r * 1.05, .3)):
            R_ = [(x + r * f * (.8 + .45 * zufall(i, j, zz)) * math.cos(6.2832 * j / k), y + r * f * (.8 + .45 * zufall(i, j, zz)) * math.sin(6.2832 * j / k), z + zz + .25 * r * (zufall(i, j, 8) - .5) * (zz > 0)) for j in range(k)]
            if o:
                for j in range(k):
                    N.flaeche([o[j], o[(j + 1) % k], R_[(j + 1) % k], R_[j]], 'fels')
            o = R_
        N.flaeche(o, 'fels')


WEST = lambda x, y: x < 66 and y < 90
OST = lambda x, y: (y >= 90 or x >= 66) and x < 135 and y > -45
LAGER = lambda x, y: x >= 135 or y < -100
# Mauern der Karte, nach Gebiet
TERR = lambda x, y: x > 66 and y < 26 or (y < -58)


def mitte_von(l):
    return sum(p[0] for p in l) / len(l), sum(p[1] for p in l) / len(l)


# kurz gehaltener Rasen der Anlage: hier wächst in der Welt kein Baum
RASEN = [(-60., 150.), (40., 150.), (100., 125.), (140., 40.), (165., -45.), (150., -110.), (60., -90.), (-20., -80.), (-45., 40.)]


def bau(lib, aus, kennung, name, ort, fn, sicht, atlas=(2048, 1024, 512), gross=2.2, **mehr):
    """ort: Mitte des Teils in Metern; alles wird dorthin verschoben, z = 0 auf dem Gelände dort"""
    M = MalA(kennung, lib, aus, glatt=32., name=name, gross=gross, atlas=atlas)
    M.winkel = 45.
    stoffe(M)
    z = H(*ort)
    for st in (0, 1, 2):
        N = M.netz('%s%d' % (kennung, st))
        fn(N, st)
        N.v[:] = [(p[0] - ort[0], p[1] - ort[1], p[2] - z) for p in N.v]
        M.stufe(st, N, kaefig=(.12, .35, .9)[st])
    w = welt(*ORT, 0.)
    lon, lat = w(*ort)
    # leicht über dem Wert, den die Prüfung für eine Bauhöhe hält, kommt nicht vor: z liegt immer über 2400 m
    M.fertig(lat, lon, sicht=sicht, ao=.85, hoehe=NULL + z, **{k: [w(*p) for p in v] if k == 'grund' else v for k, v in mehr.items()})


def stadt_west(lib, aus):
    def fn(N, st):
        haeuser(N, st, WEST, [])
        sonnentempel(N, st)
        felsen(N, st, [(30., -58., 2.2), (12., 36., 1.8), (-2., 4., 2.4)])
    bau(lib, aus, 'machu-picchu-west', 'Machu Picchu, Stadt', (25., 5.), fn, 2600, wikidata='Q676203', deckt=['machu-picchu'], grund=[(-28., 88.), (-32., 40.), (-12., -60.), (22., -62.), (78., -12.), (60., 16.), (58., 36.), (30., 62.), (4., 60.), (-4., 84.)])


def stadt_ost(lib, aus):
    def fn(N, st):
        haeuser(N, st, lambda x, y: OST(x, y) and y < 122, [])
        felsen(N, st, [(72., 62., 2.4), (88., 100., 2.6), (40., 90., 2.2)])
    bau(lib, aus, 'machu-picchu-ost', 'Machu Picchu, Oststadt', (80., 60.), fn, 2600, grund=[(28., 122.), (34., 92.), (60., 70.), (62., 24.), (96., -6.), (135., 36.), (100., 80.), (88., 122.)])


def stadt_nord(lib, aus):
    def fn(N, st):
        haeuser(N, st, lambda x, y: OST(x, y) and y >= 122, [])
        felsen(N, st, [(60., 128., 2.2), (-30., 236., 2.6)])
    bau(lib, aus, 'machu-picchu-nord', 'Machu Picchu, Oberstadt', (30., 175.), fn, 2600, grund=[(-85., 300.), (-20., 200.), (28., 122.), (88., 122.), (84., 210.), (0., 250.)])


def terrassen(lib, aus):
    def fn(N, st):
        for i, l in enumerate(LINIEN):
            if TERR(*mitte_von(l)) and mitte_von(l)[1] < 60 and not in_ring(*mitte_von(l), OBEN):  # die sieben Linien der Karte dort ersetzt obere()
                terrasse(N, i, l, st)
        haeuser(N, st, LAGER, [])
    bau(lib, aus, 'machu-picchu-terrassen', 'Machu Picchu, Terrassen', (125., -35.), fn, 2600, grund=[(78., -20.), (118., 22.), (176., -4.), (205., -56.), (165., -90.), (150., -112.), (56., -126.), (52., -110.), (76., -88.), (86., -58.), (150., -62.), (120., -44.)], weg=[[welt(*ORT, 0.)(*p) for p in RASEN]])


def hang(lib, aus):
    bau(lib, aus, 'machu-picchu-hang', 'Machu Picchu, obere Terrassen', (120., -118.), lambda N, st: obere(N, st), 2600, grund=OBEN)


def huegel(lib, aus):
    def fn(N, st):
        for i, l in enumerate(LINIEN):
            if not TERR(*mitte_von(l)):
                terrasse(N, i, l, st)
        intihuatana(N, st)
    bau(lib, aus, 'machu-picchu-huegel', 'Machu Picchu, Intihuatana', (-5., 110.), fn, 2600, grund=[(-96., 262.), (-70., 262.), (-46., 205.), (-24., 100.), (-10., 66.), (-24., 0.), (-60., 0.), (-60., 60.), (-66., 170.)])


ALLE = {'stadt_west': stadt_west, 'stadt_ost': stadt_ost, 'stadt_nord': stadt_nord, 'terrassen': terrassen, 'hang': hang, 'huegel': huegel}
if __name__ == '__main__':
    arbeite(ALLE, argumente())
