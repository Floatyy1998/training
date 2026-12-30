# Gemeinsame Bausteine der Wahrzeichen in Lateinamerika (mark_cusco, mark_quito, mark_cartagena, mark_buenosaires, mark_santiago):
# Kolonialkirchen (Schauwand mit Säulen, Glockentürme, Kuppeln, Zinnen), Vieleckmauerwerk der Inka, Festungsmauern, Standbild einer Jungfrau, Gelände aus mark_latein_daten.json
import json, math, os

from mark import Mal, zufall
from mark_bau import balustrade, eckig, gebaelk, halbkugel, kuppel, saeule, welt
from mark_lissabon import rechteck, seite, tafel, walm as _walm
from typ_kirchen import Bau

F = -3.2                                                         # so tief reichen Wände in den Boden
DATEN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mark_latein_daten.json')))


def bogen(u, z, b, h, fuell='glas', tief=.45, rahmen=.22, st=0, **kw):
    """Rundbogenöffnung: h bis zum Kämpfer"""
    return {**dict(u=u, z=z, b=b, h=h, bogen='rund', fuell=fuell, tief=tief, gewaende='stein' if rahmen else None, rahmen=rahmen, fein=(5, 3, 2)[st]), **kw}


def wand(B, a, b, z0, z1, mat, ls=(), **kw):
    """Wand ohne Sockel; in Stufe 1 bleiben nur große Öffnungen, der Rest ist gebacken"""
    ls = [l for l in ls if B.st == 0 or l.get('gross')]
    ls = [{k: v for k, v in l.items() if k != 'gross'} for l in ls]
    B.wand(a, b, z1, mat, ls, z0=z0, **{'lai': mat, **kw})


def koerper(B, x0, y0, x1, y1, z0, z1, mat, ls=None, ohne=''):
    """Vier Wände; ls: {'s': [Öffnungen], ...}"""
    for s in 'senw':
        if s not in ohne:
            wand(B, *seite(x0, y0, x1, y1, s), z0, z1, mat, (ls or {}).get(s, ()))


def sockel(B, a, b, z, v=.12, mat='sockel', luecken=()):
    """Vorstehender Mauerfuß bis z, Lücken (u, Breite) für Türen"""
    if B.st:
        return
    u, L = -v, math.dist(a, b)
    for m, w in sorted(luecken) + [(L + v, 0)]:
        B.kasten(a, b, u, m - w / 2, F, z, 0, v, mat, ohne='u', fase=.05)
        u = m + w / 2


def walm(B, x0, y0, x1, y1, z0, z1, tief, mat='dach', oben='dach'):
    """Walmdach mit Untersicht am Traufrand"""
    _walm(B, x0, y0, x1, y1, z0, z1, tief, mat, oben)
    B.N.flaeche([(x, y, z0) for x, y in rechteck(x0, y0, x1, y1)][::-1], 'unter')


def flach(B, x0, y0, x1, y1, z, mat):
    B.N.flaeche([(x, y, z) for x, y in rechteck(x0, y0, x1, y1)], mat)


def sattel_x(B, y0, y1, x0, x1, tr, fi, ue=.5, og=.3, mat='dach', unter='unter'):
    """Satteldach, First entlang x"""
    m, h = (y0 + y1) / 2, (y1 - y0) / 2
    dz = (fi - tr) / h * ue
    B.dach([(x0 - og, y0 - ue, tr - dz), (x1 + og, y0 - ue, tr - dz), (x1 + og, m, fi), (x0 - og, m, fi)], (0, 1, 3), mat, unter)
    B.dach([(x1 + og, y1 + ue, tr - dz), (x0 - og, y1 + ue, tr - dz), (x0 - og, m, fi), (x1 + og, m, fi)], (0, 1, 3), mat, unter)
    if B.st == 0:
        B.first((x0 - og, m, fi), (x1 + og, m, fi), mat)


def zinnchen(B, x, y, z, h=1.8, mat='stein', n=6):
    """Zierspitze: Sockel, Kugelbauch, Spitze"""
    if B.st == 0:
        r = h * .17
        B.N.quader(x - r, y - r, z, x + r, y + r, z + h * .22, mat, ohne='u')
        B.N.dreh([(r * .55, z + h * .22), (r * 1.05, z + h * .42), (r * .6, z + h * .6), (r * .75, z + h * .7), (0, z + h)], mat, n=n, mitte=(x, y), zu=False)
    elif B.st == 1:
        B.N.dreh([(h * .17, z), (h * .15, z + h * .5), (0, z + h)], mat, n=4, mitte=(x, y), zu=False)


def glocke(B, x, y, z, r=.7):
    """Glocke, Aufhängung bei z"""
    if B.st == 0:
        B.N.dreh([(r, z - 1.75 * r), (r * .82, z - 1.4 * r), (r * .6, z - .7 * r), (r * .5, z - .2 * r), (0, z)], 'bronze', n=10, mitte=(x, y), zu=False)


def rundgiebel(B, a, b, u, w, z, hoch, vor=.5, v0=.0, mat='stein', feld='stein', dick=.55, n=10):
    """Bogengiebel über [u - w, u + w] vor der Wand a -> b, Stich hoch: Feld bei v0, Bogenband davor"""
    P, f = B.lage(a, b), B.N.flaeche
    n = (n, 6, 4)[B.st]
    r = (w * w + hoch * hoch) / (2 * hoch)
    e = math.asin(min(1., w / r)) if hoch <= w else math.pi - math.asin(w / r)
    k = [(u + r * math.sin(-e + 2 * e * i / n), z + hoch - r + r * math.cos(-e + 2 * e * i / n)) for i in range(n + 1)]
    i_ = [(u + (r - dick) * math.sin(-e + 2 * e * i / n), max(z, z + hoch - r + (r - dick) * math.cos(-e + 2 * e * i / n))) for i in range(n + 1)]
    f([P(x, y, v0) for x, y in i_[::-1]], feld)
    for (xa, ya), (xb, yb), (xc, yc), (xd, yd) in zip(k, k[1:], i_[1:], i_):
        f([P(xd, yd, vor), P(xc, yc, vor), P(xb, yb, vor), P(xa, ya, vor)], mat)
        f([P(xa, ya, vor), P(xb, yb, vor), P(xb, yb, -.8), P(xa, ya, -.8)], mat)
        if B.st == 0:
            f([P(xd, yd, v0), P(xc, yc, v0), P(xc, yc, vor), P(xd, yd, vor)], mat)
    if B.st == 0:
        for s, (x, y), (p, q) in ((1, k[0], i_[0]), (-1, k[-1], i_[-1])):
            g = [P(x, y, vor), P(x, y, -.8), P(p, q, -.8), P(p, q, vor)]
            f(g[::s], mat)


def schauwand(B, a, b, u, stufen, mat='stein'):
    """Säulenaufbau (Portada) vor der Wand a -> b um die Mitte u. stufen: [dict(z0, z1, w = halbe Breite, s = Säulenabstände von der Mitte, r, v = Vorsprung)] von unten nach oben"""
    P = B.lage(a, b)
    for t in stufen:
        z0, z1, w, r, v = t['z0'], t['z1'], t['w'], t['r'], t.get('v', 1.1)
        h = z1 - z0
        so, ge = h * .13, h * .13
        if B.st == 2:
            B.kasten(a, b, u - w, u + w, z1 - ge, z1, 0, v, mat)
            continue
        paare = sorted(t['s'])
        gruppen, g = [], [paare[0]]
        for s in paare[1:]:
            if s - g[-1] < 4.2 * r:
                g.append(s)
            else:
                gruppen.append(g)
                g = [s]
        gruppen.append(g)
        for q in (-1, 1):
            for g in gruppen:
                u0, u1 = sorted((u + q * (g[0] - 1.5 * r), u + q * (g[-1] + 1.5 * r)))
                B.kasten(a, b, u0, u1, z0, z0 + so, 0, v * .95, mat, ohne='u')
                B.kasten(a, b, u0 + .1, u1 - .1, z0 + so, z1 - ge, 0, v * .3, mat, ohne='uo')   # Rücklage
                B.kasten(a, b, u0 - .05, u1 + .05, z1 - ge, z1 - ge * .35, 0, v, mat, ohne='o')
        for s in t['s']:
            for q in (-1, 1):
                x, y, _ = P(u + q * s, 0, v * .62)
                saeule(B, x, y, z0 + so, h - so - ge, r, mat, schlicht=t.get('schlicht', True))
        B.kasten(a, b, u - w, u + w, z1 - ge * .9, z1 - ge * .35, 0, v * .45, mat, ohne='o')
        B.kasten(a, b, u - w - .15, u + w + .15, z1 - ge * .35, z1, 0, v + .22, mat, fase=.05)


def turmstube(B, x0, y0, x1, y1, z0, z1, mat, n=1, b=1.6, bg=None, seiten='senw', pf=.7, glocken=True, ges=.7):
    """Glockengeschoss: je Seite n Rundbögen, Wandpfeiler, Glocken darin"""
    for s in seiten:
        a, c = seite(x0, y0, x1, y1, s)
        L = math.dist(a, c)
        w = (L - 2 * pf) / n
        h = (z1 - z0) * (bg or .5)
        ls = [bogen(pf + (i + .5) * w, z0 + .7, b, h, 'dunkel', 1.1, .18, B.st, gross=True) for i in range(n)]
        wand(B, a, c, z0, z1, mat, ls)
        if B.st < 2:
            for i in range(n + 1):
                u = min(max(pf + i * w, pf * .55), L - pf * .55)
                B.kasten(a, c, u - pf * .4, u + pf * .4, z0, z1 - .3, 0, .28, mat, ohne='uo')
        P = B.lage(a, c)
        for i in range(n) if glocken else ():
            x, y, _ = P(pf + (i + .5) * w, 0, -.55)
            glocke(B, x, y, z0 + .7 + h + b * .3, b * .3)
    r = rechteck(x0, y0, x1, y1)
    gebaelk(B, r, z1 - .25, 1.1, ges, mat)


def laterne(B, m, r, z, h, mat='stein', kap='kuppel', fenster=True):
    """Achteckige Laterne mit Haube und Kreuz"""
    B.eck([(r, z), (r, z + h)], mat, m)
    if B.st < 2:
        B.eck([(r * 1.22, z + h - .15), (r * 1.22, z + h + .12)], mat, m, zu=True)
        if fenster and B.st == 0:
            ring = B.ringn(r, m)
            for i in range(8):
                a, b = ring[i], ring[(i + 1) % 8]
                tafel(B, a, b, math.dist(a, b) / 2, z + h * .2, math.dist(a, b) * .5, h * .6, 'dunkel', .02)
    B.N.dreh([(r * 1.1, z + h), (r * .95, z + h + r * .55), (r * .5, z + h + r * 1.0), (0, z + h + r * 1.25)], kap, n=(12, 8, 6)[B.st], mitte=m, zu=False)
    B.kreuz(m[0], m[1], z + h + r * 1.3, 1.5, 'eisen_', .16)


# ---------- Vieleckmauerwerk der Inka ----------
def _schnitt(poly, nx, ny, d):
    """Vieleck auf der Seite nx * x + ny * y <= d"""
    aus = []
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        a, b = nx * p[0] + ny * p[1] - d, nx * q[0] + ny * q[1] - d
        if a <= 0:
            aus.append(p)
        if a * b < 0:
            t = a / (a - b)
            aus.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return aus


def zellen(L, unten, oben, gr, r, wild=.30, flachr=1.0, gross=.10):
    """Steine einer Wand [0, L] x [unten, oben]: Reihen, deren Höhe gr(z) nach oben abnimmt, mit schrägen Stoßfugen und geknickten Lagerfugen (jede Ecke versetzt),
    ein Teil der Steine reicht über zwei Reihen. Alle Ecken sind gemeinsam, die Fugen bleiben dicht. Liefert [(Vieleck, Mitte, Höhe)]"""
    hm = max(oben(L * i / 20) for i in range(21))
    reihen, z = [], unten
    while z < hm + 1e-6:
        h = gr(z) * float(r.uniform(.85, 1.15))
        n = max(1, round(L / (h * 1.25 * flachr)))
        g = [0.] + [L * (i + float(r.uniform(-1, 1)) * wild * .9) / n for i in range(1, n)] + [L]
        reihen.append((z, h, g, [x + (float(r.uniform(-1, 1)) * wild * .55 * h if 0 < x < L else 0.) for x in g]))   # Stoßfugen unten und oben
        z += h
    linien = []                                                   # Lagerfugen: Ecken der unteren Reihe oben und der oberen Reihe unten
    for k in range(len(reihen) + 1):
        unter, ueber = reihen[k - 1] if k else None, reihen[k] if k < len(reihen) else None
        zz = reihen[k][0] if k < len(reihen) else z
        h = min(q[1] for q in (unter, ueber) if q)
        xs = sorted({*(unter[3] if unter else ()), *(ueber[2] if ueber else ())})
        linien.append({x: (x, zz + (float(r.uniform(-1, 1)) * wild * .75 * h if k else 0.)) for x in xs})
    aus = []
    for k, (z, h, u, o) in enumerate(reihen):
        for i in range(len(u) - 1):
            a = [linien[k][x] for x in sorted(linien[k]) if u[i] <= x <= u[i + 1]]
            b = [linien[k + 1][x] for x in sorted(linien[k + 1], reverse=True) if o[i] <= x <= o[i + 1]]
            p = a + b
            aus.append([p, (sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p)), h, k])
    weg = set()
    for i in range(len(aus)):                                     # große Steine über zwei Reihen
        if i in weg or float(r.uniform(0, 1)) > gross * 2:
            continue
        for j in range(i + 1, len(aus)):
            if j not in weg and aus[j][3] == aus[i][3] + 1 and abs(aus[j][1][0] - aus[i][1][0]) < aus[i][2] * .4:
                p = vereinige([aus[i][0], aus[j][0]])
                if p:
                    aus[i] = [p, (sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p)), aus[i][2] * 1.5, -9]
                    weg.add(j)
                break
    return [tuple(q[:3]) for i, q in enumerate(aus) if i not in weg]


def vereinige(polys):
    """Umriss mehrerer Vielecke mit gemeinsamen Kanten, None wenn sie nicht zu einem Ring verschmelzen"""
    R_ = lambda q: (round(q[0], 3), round(q[1], 3))
    kanten = {}
    for p in polys:
        p = [R_(q) for q in p]
        for a, b in zip(p, p[1:] + p[:1]):
            if a == b:
                continue
            if (b, a) in kanten:
                del kanten[(b, a)]
            else:
                kanten[(a, b)] = 1
    nach = {a: b for a, b in kanten}
    if len(nach) != len(kanten) or not nach:
        return None
    ring = [next(iter(nach))]
    while nach[ring[-1]] != ring[0]:
        ring.append(nach[ring[-1]])
        if len(ring) > len(nach):
            return None
    return ring if len(ring) == len(nach) else None


def runde(p, eps=.012):
    aus = []
    for q in p:
        k = (round(q[0] / eps) * eps, round(q[1] / eps) * eps)
        if not aus or k != aus[-1]:
            aus.append(k)
    return aus[:-1] if len(aus) > 1 and aus[0] == aus[-1] else aus


def einwaerts(p, d):
    """Vieleck (gegen den Uhrzeigersinn) um d nach innen, Ecken auf Gehrung, höchstens bis 45 % zur Mitte"""
    n, c = len(p), (sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p))
    aus = []
    for i, q in enumerate(p):
        a, b = p[i - 1], p[(i + 1) % n]
        e, f = (q[0] - a[0], q[1] - a[1]), (b[0] - q[0], b[1] - q[1])
        le, lf = math.hypot(*e) or 1, math.hypot(*f) or 1
        n1, n2 = (-e[1] / le, e[0] / le), (-f[1] / lf, f[0] / lf)
        k = 1 / max(.45, 1 + n1[0] * n2[0] + n1[1] * n2[1])
        v = ((n1[0] + n2[0]) * k * d, (n1[1] + n2[1]) * k * d)
        l, m = math.hypot(*v), math.dist(q, c) * .45
        s = min(1., m / l) if l > 1e-9 else 0
        aus.append((q[0] + v[0] * s, q[1] + v[1] * s))
    return aus


def steinwand(N, a, b, unten, oben, fuss, gr, r, st, mats, bauch=.16, fase=.10, tiefe=1.2, neig=.06, zack=.0, flachr=1., extra=None, deckel=True, rueck=None, fuge=None, stirn=(True, True), lot=None, ecke=(0., 0.), kissen=0.):
    """Eine gerade Mauer aus Vieleckblöcken von a nach b (außen rechts). unten: Unterkante im Boden, oben(u): Mauerkrone, fuss(u): Geländehöhe.
    mats: Werkstoffe im Wechsel, neig: Neigung nach innen je Meter Höhe, zack: so weit darf die Krone um ganze Steine schwanken, rueck: Werkstoff der Rückseite, fuge: dunkler Werkstoff der äußeren Fase, kissen: so breit (Anteil der Steinhöhe) läuft die Wölbung zum Rand aus, stirn: Stirnseite bei a und b schließen, lot: Höhe, in der die geneigte Mauer genau auf der Linie steht, ecke: so viel rücken die Enden je Meter Neigung nach innen (Gehrung mit der Nachbarmauer)"""
    lot = unten if lot is None else lot
    L = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = uy, -ux

    def Q(u, z, v):
        s = neig * (z - lot)
        u = u + s * (ecke[0] * (1 - u / L) - ecke[1] * u / L)
        return a[0] + ux * u + nx * (v - s), a[1] + uy * u + ny * (v - s), z
    if kissen and st < 2 and L > .6:                              # dunkler Grund hinter den Fugen: an Ecken, wo vier Steine zusammenkommen, bliebe sonst ein Loch
        N.flaeche([Q(.1, unten, -.3), Q(L - .1, unten, -.3), Q(L - .1, max(unten, oben(L) - .8), -.3), Q(.1, max(unten, oben(0) - .8), -.3)], fuge)
    Z = extra if extra else zellen(L, unten, oben, gr, r, flachr=flachr)
    rand = {}
    for p, m, h in Z:
        if zack and m[1] > oben(m[0]) - h * .25 + zack * float(r.uniform(-.8, .8)):
            continue
        if not zack:                                              # glatte Krone: abschneiden
            t = (oben(min(L, m[0] + .1)) - oben(max(0, m[0] - .1))) / max(1e-6, min(L, m[0] + .1) - max(0, m[0] - .1))
            l = math.hypot(t, 1)
            p = _schnitt(p, -t / l, 1 / l, (oben(m[0]) - t * m[0]) / l)
        p = runde(p)
        if len(p) < 3:
            continue
        mat = mats[int(r.integers(len(mats)))]
        for i, q in enumerate(p):
            k, s = (q, p[(i + 1) % len(p)]), (p[(i + 1) % len(p)], q)
            if s in rand:
                del rand[s]
            else:
                rand[k] = mat
        if max(q[1] for q in p) < min(fuss(q[0]) for q in p) - .4:   # ganz im Boden
            continue
        d = bauch * (.7 + .6 * float(r.uniform(0, 1))) * min(1., h / 1.4)
        if st == 1 and kissen:                                    # mittlere Stufe: flacher Stein mit dunklem Fugenring, sonst wirkt die Wand auf Stufe 0 wie Beton
            fl = abs(sum(q[0] * w[1] - w[0] * q[1] for q, w in zip(p, p[1:] + p[:1]))) / 2
            p1 = einwaerts(p, min(fase * 1.1, fl / sum(math.dist(q, w) for q, w in zip(p, p[1:] + p[:1])) * .4))
            A, B_ = [Q(u, z, 0) for u, z in p], [Q(u, z, d * .6) for u, z in p1]
            for i in range(len(p)):
                j = (i + 1) % len(p)
                N.flaeche([A[i], A[j], B_[j], B_[i]], fuge or mat)
            N.flaeche(B_, mat)
            continue
        if st:
            N.flaeche([Q(u, z, d * .5) for u, z in p], mat)
            continue
        fa = min(fase, h * .16)
        fl = abs(sum(q[0] * w[1] - w[0] * q[1] for q, w in zip(p, p[1:] + p[:1]))) / 2
        eng = 2 * fl / sum(math.dist(q, w) for q, w in zip(p, p[1:] + p[:1]))      # halbe Breite des Steins: der Rand darf sich nicht überschlagen
        p1, p2 = einwaerts(p, min(fa * .45, eng * .2)), einwaerts(p, min(max(fa * 1.6, h * kissen), eng * .5))
        A, B_, C = [Q(u, z, 0) for u, z in p], [Q(u, z, d * .72) for u, z in p1], [Q(u, z, d) for u, z in p2]
        n = len(p)
        for R0, R1, m_ in ((A, B_, fuge or mat), (B_, C, mat)):
            for i in range(n):
                j = (i + 1) % n
                N.flaeche([R0[i], R0[j], R1[j], R1[i]], m_)
        N.flaeche(C, mat)
    if not deckel:
        return
    v0 = bauch * .35 if st else 0.
    for (p, q), mat in rand.items():                             # freie Ränder (Krone, Stirn, Lücken): Tiefe des Steins und Rückwand
        if min(p[1], q[1]) < min(fuss(p[0]), fuss(q[0])) - .3 or q[0] - p[0] > .3 * abs(q[1] - p[1]):
            continue
        if not stirn[0] and max(p[0], q[0]) < .03 or not stirn[1] and min(p[0], q[0]) > L - .03:
            continue
        N.flaeche([Q(q[0], q[1], v0), Q(p[0], p[1], v0), Q(p[0], p[1], -tiefe), Q(q[0], q[1], -tiefe)], mat)
        if rueck and p[0] - q[0] > .02:
            N.flaeche([Q(q[0], unten, -tiefe), Q(q[0], q[1], -tiefe), Q(p[0], p[1], -tiefe), Q(p[0], unten, -tiefe)], rueck)


class Boden:
    """Geländehöhen aus den Höhenkacheln in den Achsen des Modells, gemessen ab null"""

    def __init__(self, name, null):
        d = DATEN[name]['hoehen']
        self.x0, self.y1, self.d, self.h, self.null = d['x0'], d['y1'], d['d'], d['h'], null

    def __call__(self, x, y):
        u = min(max((x - self.x0) / self.d, 0), len(self.h[0]) - 1.001)
        v = min(max((self.y1 - y) / self.d, 0), len(self.h) - 1.001)
        i, j = int(u), int(v)
        s, t = u - i, v - j
        h = self.h
        return (h[j][i] * (1 - s) + h[j][i + 1] * s) * (1 - t) + (h[j + 1][i] * (1 - s) + h[j + 1][i + 1] * s) * t - self.null


# ---------- Festungsmauern ----------
def festung(B, ring, fuss, oben, mat='mauer', neig=.14, brust=1.1, dick=1.6, scharten=6., boden='pflaster', zu=True, ohne=()):
    """Geböschte Mauer entlang ring (gegen den Uhrzeigersinn, außen rechts) von fuss(x, y) bis oben, mit Wulst und Brüstung mit Schießscharten"""
    N, st, n = B.N, B.st, len(ring)
    k = range(n if zu else n - 1)
    nr = []
    for i in k:
        (ax, ay), (bx, by) = ring[i], ring[(i + 1) % n]
        l = math.hypot(bx - ax, by - ay) or 1
        nr.append(((by - ay) / l, (ax - bx) / l))
    ver = []
    for i in range(n):
        a, b = nr[i - 1] if zu or i else nr[0], nr[i] if i < len(nr) else nr[-1]
        q = 1 / max(.4, 1 + a[0] * b[0] + a[1] * b[1])
        ver.append(((a[0] + b[0]) * q, (a[1] + b[1]) * q))
    P = lambda i, v, z: (ring[i][0] + ver[i][0] * v, ring[i][1] + ver[i][1] * v, z)
    for i in k:
        j = (i + 1) % n
        za, zb = fuss(*ring[i]) - 2.5, fuss(*ring[j]) - 2.5
        N.flaeche([P(i, neig * (oben - za), za), P(j, neig * (oben - zb), zb), P(j, 0, oben), P(i, 0, oben)], mat)
        if i in ohne:
            continue
        if st < 2:
            for (va, ha), (vb, hb) in (((0, oben - .2), (.22, oben)), ((.22, oben), (.0, oben + .25))) if st == 0 else ():
                N.flaeche([P(i, va, ha), P(j, va, ha), P(j, vb, hb), P(i, vb, hb)], mat)
        a, b = ring[i], ring[j]
        L = math.dist(a, b)
        m = int(L // scharten) if st == 0 and L > scharten else 0
        Q = B.lage(a, b)
        z1 = oben + brust
        g = [0.] + [x for q in range(m) for x in ((q + .5) * L / m - .45, (q + .5) * L / m + .45)] + [L]
        for q in range(0, len(g), 2):
            u0, u1 = g[q], g[q + 1]
            N.flaeche([Q(u0, oben, 0), Q(u1, oben, 0), Q(u1, z1, 0), Q(u0, z1, 0)], mat)
            N.flaeche([Q(u1, oben, -dick), Q(u0, oben, -dick), Q(u0, z1 + .1, -dick), Q(u1, z1 + .1, -dick)], mat)
            N.flaeche([Q(u0, z1, 0), Q(u1, z1, 0), Q(u1, z1 + .1, -dick), Q(u0, z1 + .1, -dick)], mat)
            if st == 0:
                N.flaeche([Q(u0, oben, -dick), Q(u0, oben, 0), Q(u0, z1, 0), Q(u0, z1 + .1, -dick)], mat)
                N.flaeche([Q(u1, oben, 0), Q(u1, oben, -dick), Q(u1, z1 + .1, -dick), Q(u1, z1, 0)], mat)
        for q in range(1, len(g) - 1, 2):
            N.flaeche([Q(g[q], oben + .25, 0), Q(g[q + 1], oben + .25, 0), Q(g[q + 1], oben + .25, -dick), Q(g[q], oben + .25, -dick)], mat)
            N.flaeche([Q(g[q], oben, 0), Q(g[q + 1], oben, 0), Q(g[q + 1], oben + .25, 0), Q(g[q], oben + .25, 0)], mat)
    if boden and zu:
        N.flaeche([(x, y, oben + .02) for x, y in ring], boden)


def garita(B, x, y, z, h=3.2, r=.95, mat='mauer', kap='mauer'):
    """Wachhäuschen auf der Mauerecke: Kragfuß, runder Leib mit Schlitzen, Kuppelhaube mit Kugel"""
    n = (12, 8, 5)[B.st]
    p = [(.12, z - 1.7), (r * .75, z - .7), (r * 1.1, z), (r * 1.1, z + .18), (r, z + .22), (r, z + h * .66), (r * 1.2, z + h * .7), (r * 1.15, z + h * .76), (r * .8, z + h * .92), (r * .3, z + h * 1.03), (0, z + h * 1.06)]
    B.N.dreh(p if B.st == 0 else [p[0], p[2], p[5], p[6], p[8], p[10]], mat, n=n, mitte=(x, y), zu=False)
    if B.st == 0:
        B.N.dreh([(0, z + h * 1.03), (.16, z + h * 1.1), (0, z + h * 1.2)], mat, n=6, mitte=(x, y), zu=False)
        for i in range(4):
            w = math.pi / 2 * i + .4
            c, s = math.cos(w), math.sin(w)
            q = r * 1.005
            B.N.flaeche([(x + c * q - s * e, y + s * q + c * e, zz) for e, zz in ((-.12, z + h * .3), (.12, z + h * .3), (.12, z + h * .55), (-.12, z + h * .55))], 'dunkel')


# ---------- Standbild einer Jungfrau im langen Mantel ----------
def jungfrau(N, st, z, h, mat, blick=0., arme='offen', mitte=(0., 0.), fluegel=False):
    """Stehende Marienfigur der Höhe h: Gewand mit Falten, Schleier, Kopf, Arme. arme: 'offen' (seitlich gesenkt und geöffnet) oder 'erhoben' (rechter Arm erhoben). Blick in Himmelsrichtung blick (0 = -y)"""
    m = (36, 18, 8)[st]
    w = math.radians(blick)
    c0, s0 = math.cos(w), math.sin(w)

    def O(q, v, k):                                               # q nach links der Figur, v nach vorn (alles in Anteilen der Höhe)
        x, y = q * h, -v * h
        return (mitte[0] + x * c0 - y * s0, mitte[1] + x * s0 + y * c0, z + k * h)

    def ring(k, v0, rv, rq, falten=0, tief=0., ph=0., q0=0.):
        aus = []
        for i in range(m):
            a = 2 * math.pi * i / m
            f = 1 + (tief * math.cos(falten * a + ph) if st < 2 else 0)
            aus.append(O(q0 + rq * math.cos(a) * f, v0 - rv * math.sin(a) * f, k))
        return aus

    def haut(R, deckel=True, dreh=1):
        for A, B in zip(R, R[1:]):
            for i in range(m):
                j = (i + 1) % m
                N.flaeche([A[i], A[j], B[j], B[i]][::dreh], mat)
        if deckel:
            N.flaeche(R[-1][::dreh], mat)
    haut([ring(0, 0, .120, .148, 11, .09), ring(.06, 0, .110, .138, 11, .10), ring(.25, .0, .095, .122, 11, .09, .2), ring(.42, .0, .085, .108, 9, .06, .5), ring(.55, .0, .078, .104, 9, .05, .7), ring(.66, 0, .072, .106, 7, .04, 1.),
          ring(.745, -.002, .066, .112, 5, .02), ring(.80, -.004, .055, .100, 5, .02), ring(.832, -.004, .040, .062), ring(.852, 0, .030, .034)])
    haut([ring(.835, -.012, .046, .062), ring(.87, -.012, .050, .056), ring(.91, -.010, .054, .052), ring(.95, -.010, .050, .046), ring(.982, -.010, .034, .032), ring(1., -.010, .010, .010)])   # Schleier
    if st < 2:                                                    # Gesicht vor dem Schleier
        haut([ring(.866, .022, .020, .022), ring(.885, .028, .026, .028), ring(.915, .028, .028, .030), ring(.945, .024, .025, .027), ring(.962, .014, .016, .018)])
    k = (10, 7, 4)[st]

    def arm(pkt):                                                 # Schlauch: [(q, v, k, r)]
        R = []
        for i, (q, v, e, r) in enumerate(pkt):
            a, b = pkt[max(0, i - 1)], pkt[min(len(pkt) - 1, i + 1)]
            d = [b[j] - a[j] for j in range(3)]
            l = math.sqrt(sum(t * t for t in d)) or 1
            d = [t / l for t in d]
            u = (d[2], 0, -d[0]) if abs(d[1]) < .9 else (1, 0, 0)
            l = math.sqrt(sum(t * t for t in u)) or 1
            u = [t / l for t in u]
            x = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
            R.append([O(*(p + r * (math.cos(2 * math.pi * j / k) * s + math.sin(2 * math.pi * j / k) * t) for p, s, t in zip((q, v, e), u, x))) for j in range(k)])
        for A, B in zip(R, R[1:]):
            for i in range(k):
                j = (i + 1) % k
                N.flaeche([A[i], B[i], B[j], A[j]], mat)
        N.flaeche(R[-1][::-1], mat)
        N.flaeche(R[0], mat)
    if arme == 'offen':
        for q in (-1, 1):
            arm([(q * .085, .0, .775, .034), (q * .125, .015, .70, .036), (q * .155, .04, .62, .038), (q * .195, .075, .575, .034), (q * .215, .095, .565, .016), (q * .245, .115, .56, .011)])
            if st < 2:                                              # herabhängender Ärmel
                P = [O(q * .14, .03, .64), O(q * .20, .08, .575), O(q * .175, .055, .47), O(q * .13, .02, .50)]
                N.flaeche(P, mat)
                N.flaeche(P[::-1], mat)
    else:
        arm([(-.085, .0, .775, .034), (-.135, .02, .80, .032), (-.185, .035, .86, .026), (-.20, .045, .92, .016), (-.205, .05, .965, .010)])
        arm([(.085, .0, .775, .034), (.13, .03, .70, .032), (.145, .075, .64, .026), (.13, .11, .62, .014), (.12, .13, .615, .010)])
    if fluegel:
        for q in (-1, 1):
            for lage, (tief, ab) in enumerate(((0., 0.), (.012, .02))) if st < 2 else ((0, (0., 0.)),):
                n = (9, 5, 3)[st]
                for i in range(n):                                   # Federn: schmale Blätter von der Schulter aus
                    a0, a1 = [math.radians(82 - 105 * (i + e) / n) for e in (0., 1.12)]
                    l = .30 + .07 * math.sin(math.pi * (i + .5) / n) - ab
                    b = (q * .055, -.055 - tief, .72)
                    s = lambda a, r: O(b[0] + q * r * math.cos(a), b[1] - .05 * r / .3, b[2] + r * math.sin(a))
                    P = [O(*b), s(a1, l * .9), s((a0 + a1) / 2, l), s(a0, l * .93)]
                    N.flaeche(P[::q], mat)
                    N.flaeche(P[::-q], mat)


def abschluss(M, netze, kaefig=(.12, .5, 1.6), **kw):
    for st in (0, 1, 2):
        M.stufe(st, netze(st), kaefig=kaefig[st], **kw)


def allgemein(M):
    """Werkstoffe, die jeder Bau braucht"""
    M.farbton('glas', (.020, .026, .034), rau=.08, glanz=1.)
    M.farbton('dunkel', (.014, .013, .012), rau=.95)
    M.farbton('eisen_', (.03, .03, .032), rau=.6)
    M.farbton('bronze', (.07, .055, .03), rau=.45)
