# Die Chinesische Mauer bei Mutianyu: Stücke entlang der Strecke. Mittellinie, Gelände und Türme stammen aus der Karte (OpenStreetMap, ODbL) und den Höhendaten: mauerlinie.json neben dem Ausgabeordner (osm/)
# Achsen: x Osten, y Norden, z Höhe über dem Bezugspunkt des Stücks. m = Meter auf der Strecke, q = Meter rechts der Laufrichtung.
# Aufruf: blender -b --factory-startup -P mark_china_mauer.py -- <Texturensammlung> <Ausgabeordner> [Funktion,...]
import json, math, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_asien import MalA, arbeite, quaderz, ring, kanten, rahmen, welt  # noqa: E402

GANG, DICK, HOCH = 2.15, .46, 5.0   # halbe Breite des Wehrgangs, Dicke der Brüstung, Höhe über dem gewachsenen Boden
SOHLE, ZINNE = 1.05, 1.82           # Scharte und Oberkante der Zinne über dem Belag


class Linie:
    """Mittellinie der Mauer mit der Höhe des Wehrgangs. Die Höhe folgt dem geglätteten Gelände; in den Türmen ist der Boden eben, davor gleicht der Gang in 24 m aus"""

    def __init__(s, pfad, tuerme):
        d = s.d = pfad if isinstance(pfad, dict) else json.load(open(pfad, encoding='utf-8'))
        s.m0, s.dm, s.x, s.y = d['m0'], d['d'], np.array(d['x']), np.array(d['y'])
        b = np.array(d['boden'])
        s.tief, s.hoch = np.minimum(b[1:6].min(0), d.get('tief', 1e9)), b[2:5].max(0)  # tief: neben der Strecke zieht die Welt den Boden auf Weghöhe herunter
        g = b[3]
        k = np.exp(-np.arange(-15, 16) ** 2 / (2 * 5.5 ** 2))
        glatt = np.convolve(np.pad(g, 15, mode='edge'), k / k.sum(), 'valid')
        z = np.maximum(glatt + HOCH, s.hoch + 3.2)
        m = s.m0 + s.dm * np.arange(len(z))
        s.tuerme, fest = [], np.zeros(len(z))
        for t in tuerme:
            r = next(q for q in d['tuerme'] if q['name'].endswith(t['name']))
            L, W, w = s._masse(r['ring'], r['m'])
            zf = float(np.interp(r['m'], m, z)) + t.get('auf', 0.)
            e = dict(t, m=r['m'], L=L, W=W, z=zf, dreh=w)
            s.tuerme.append(e)
        for e in s.tuerme:  # Ausgleich: Versatz am Turmrand klingt weich ab
            h = e['L'] / 2 + 1.2
            a, c = e['m'] - h, e['m'] + h
            va, vc = e['z'] - np.interp(a, m, z), e['z'] - np.interp(c, m, z)
            zz = z.copy()
            for i, q in enumerate(m):
                if a <= q <= c:
                    zz[i] = e['z']
                elif q < a and a - q < 24:
                    t_ = 1 - (a - q) / 24
                    zz[i] = z[i] + va * t_ * t_ * (3 - 2 * t_)
                elif q > c and q - c < 24:
                    t_ = 1 - (q - c) / 24
                    zz[i] = z[i] + vc * t_ * t_ * (3 - 2 * t_)
            z = zz
        s.m, s.z = m, z

    def _masse(s, r, m):
        """Länge entlang und Breite quer zur Mauer aus dem Umriss der Karte, dazu die Richtung der Mauer dort (Grad gegen Osten)"""
        a, b = s.ort(m - 6), s.ort(m + 6)
        w = math.atan2(b[1] - a[1], b[0] - a[0])
        k = [(math.dist(p, q), math.atan2(q[1] - p[1], q[0] - p[0])) for p, q in zip(r, r[1:] + r[:1])]
        u = max(k)[1]  # Achse des Turms: die längste Seite des Umrisses
        br = [max(v) - min(v) for v in ([p[0] * math.cos(h) + p[1] * math.sin(h) for p in r] for h in (u, u + math.pi / 2))]
        return (br if abs(math.cos(u - w)) > .7 else br[::-1]) + [math.degrees(w)]

    def ort(s, m):
        i = (m - s.m0) / s.dm
        k = np.arange(len(s.x))
        return float(np.interp(i, k, s.x)), float(np.interp(i, k, s.y))

    def quer(s, m):
        a, b = s.ort(m - 1.5), s.ort(m + 1.5)
        l = math.dist(a, b)
        return (b[1] - a[1]) / l, -(b[0] - a[0]) / l

    def P(s, m, q, z):
        (x, y), (nx, ny) = s.ort(m), s.quer(m)
        return x + nx * q - s.x0, y + ny * q - s.y0, z - s.z0

    def hoehe(s, m):
        return float(np.interp(m, s.m, s.z))

    def fuss(s, a, b):
        i = (np.array([a, b]) - s.m0) / s.dm
        return float(s.tief[max(0, int(i[0])):int(i[1]) + 2].min())

    def nimm(s, a, b):
        """Bezugspunkt für ein Stück von a bis b Metern"""
        s.x0, s.y0 = s.ort((a + b) / 2)
        s.z0 = math.floor(s.fuss(a, b))


def seite(N, p, mat, uv, dahin, **kw):
    """Fläche, die in Richtung dahin schaut, egal in welcher Reihenfolge die Ecken kommen"""
    a = np.array(p, float)
    n = np.zeros(3)
    for u, v in zip(a, np.roll(a, -1, 0)):
        n += np.cross(u, v)
    if n @ np.array(dahin, float) < 0:
        p, uv = p[::-1], uv and uv[::-1]
    N.flaeche(p, mat, uv=uv, **kw)


class Rahmen:
    """Zeichnet in Koordinaten (m längs, q quer, z hoch) über eine Abbildung P; b: Kachelbreite des Ziegels"""

    def __init__(s, N, P, b=3.5):
        s.N, s.P, s.b = N, P, b

    def richtung(s, m, q, z, dm, dq, dz):
        a, c = np.array(s.P(m, q, z)), np.array(s.P(m + dm * .1, q + dq * .1, z + dz * .1))
        return c - a

    def laengs(s, q, ma, mb, za, zb, zc, zd, raus, mat='ziegel'):
        """Wand längs bei q: unten za, zb (bei ma, mb), oben zd, zc. raus: +1 schaut zu größerem q"""
        P, b = s.P, s.b
        seite(s.N, [P(ma, q, za), P(mb, q, zb), P(mb, q, zc), P(ma, q, zd)], mat, [(ma / b, za / b), (mb / b, zb / b), (mb / b, zc / b), (ma / b, zd / b)], s.richtung((ma + mb) / 2, q, za, 0, raus, 0))

    def stirn(s, m, qa, qb, z0, z1, vor, mat='ziegel'):
        P, b = s.P, s.b
        seite(s.N, [P(m, qa, z0), P(m, qb, z0), P(m, qb, z1), P(m, qa, z1)], mat, [(qa / b + .3, z0 / b), (qb / b + .3, z0 / b), (qb / b + .3, z1 / b), (qa / b + .3, z1 / b)], s.richtung(m, (qa + qb) / 2, z0, vor, 0, 0))

    def platte(s, ma, mb, qa, qb, za, zb, auf=1, mat='ziegel', hb=1.):
        """Liegende Fläche, za bei ma, zb bei mb; die Ziegel liegen quer zur Laufrichtung"""
        P, b = s.P, s.b
        seite(s.N, [P(ma, qa, za), P(mb, qa, zb), P(mb, qb, zb), P(ma, qb, za)], mat, [(qa / b, ma / b * hb), (qa / b, mb / b * hb), (qb / b, mb / b * hb), (qb / b, ma / b * hb)], (0, 0, auf))

    def lochwand(s, q, ma, mb, z0, zb, z1, l, raus, mat='ziegel'):
        """Wand längs mit rechteckigem Loch l = (ma, mb, z0, z1); die Unterkante läuft von z0 nach zb"""
        a, b, u, o = l
        g = lambda m: z0 + (zb - z0) * (m - ma) / (mb - ma)
        s.laengs(q, ma, a, z0, g(a), z1, z1, raus, mat)
        s.laengs(q, b, mb, g(b), zb, z1, z1, raus, mat)
        s.laengs(q, a, b, g(a), g(b), u, u, raus, mat)
        s.laengs(q, a, b, o, o, z1, z1, raus, mat)

    def roehre(s, l, qa, qb, mat='ziegel'):
        """Laibung des Lochs zwischen den beiden Wandseiten"""
        a, b, u, o = l
        s.platte(a, b, qa, qb, u, u, 1, mat)
        s.platte(a, b, qa, qb, o, o, -1, mat)
        s.stirn(a, qa, qb, u, o, 1, mat)
        s.stirn(b, qa, qb, u, o, -1, mat)


def brustung(F, ma, mb, za, q0, q1, st, teil=2.0, luecke=.52, sohle=SOHLE, oben=ZINNE, unten=.35, aussen=.02, tief=True, anfang=False, ende=False):
    """Zinnenmauer von ma bis mb zwischen q0 (innen) und q1 (außen). za(m): Höhe des Belags. Jede Zinne liegt waagrecht, am Hang springt die Reihe in Stufen.
    tief: auch Löcher unten in der Mauer (jede zweite Zinne). anfang, ende: Stirnseiten an freien Enden"""
    raus = 1 if q1 > q0 else -1
    n = max(1, round((mb - ma) / (teil * (2 if st > 1 else 1))))
    t = (mb - ma) / n
    lu = luecke * (1.6 if st > 1 else 1)
    vor = None
    for k in range(n):
        a, b = ma + k * t, ma + (k + 1) * t
        zu, zv = za(a), za(b)
        zm = (zu + zv) / 2
        zs, zo = zm + sohle, zm + oben
        fu = min(zu, zv) - unten
        c, d = (a + lu / 2, b - lu / 2)  # Zinne in der Mitte des Stücks, Scharten zur Hälfte links und rechts
        if vor is not None and abs(vor - zs) > .004:
            F.stirn(a, q0, q1, min(vor, zs), max(vor, zs), 1 if vor > zs else -1)
        if k == 0 and anfang:
            F.stirn(a, q0, q1, fu, zs, -1)
        if k == n - 1 and ende:
            F.stirn(b, q0, q1, fu, zs, 1)
        vor = zs
        if st == 0:
            m = (c + d) / 2
            if tief and k % 2 == 0:
                l = (m - .14, m + .14, max(zu, zv) + .12, max(zu, zv) + .46)
                for q, r, e in ((q0, -raus, unten), (q1, raus, aussen)):
                    F.lochwand(q, a, b, zu - e, zv - e, zs, l, r)
                F.roehre(l, q0, q1)
            else:
                for q, r, e in ((q0, -raus, unten), (q1, raus, aussen)):
                    F.laengs(q, a, b, zu - e, zv - e, zs, zs, r)
            l = (m - .12, m + .12, zs + .10, zs + .38)
            for q, r in ((q0, -raus), (q1, raus)):
                F.lochwand(q, c, d, zs, zs, zo, l, r)
            F.roehre(l, q0, q1)
        else:
            for q, r, e in ((q0, -raus, unten), (q1, raus, aussen)):
                F.laengs(q, a, b, zu - e, zv - e, zs, zs, r)
                F.laengs(q, c, d, zs, zs, zo, zo, r)
        F.platte(a, c, q0, q1, zs, zs)
        F.platte(d, b, q0, q1, zs, zs)
        F.stirn(c, q0, q1, zs, zo, -1)
        F.stirn(d, q0, q1, zs, zo, 1)
        if st < 2:  # Deckziegel: vorstehende Schicht, darauf ein flacher Grat
            v, h, g = .045, .09, .11
            i, o = q0 - raus * v, q1 + raus * v
            qm = (q0 + q1) / 2
            e, f = c - v, d + v
            for q, r in ((i, -raus), (o, raus)):
                F.laengs(q, e, f, zo, zo, zo + h, zo + h, r, 'deck')
                seite(F.N, [F.P(e, q, zo + h), F.P(f, q, zo + h), F.P(f, qm, zo + h + g), F.P(e, qm, zo + h + g)], 'deck', [(e / F.b, 0), (f / F.b, 0), (f / F.b, .14), (e / F.b, .14)], (0, 0, 1))
            for m_, r in ((e, -1), (f, 1)):
                F.stirn(m_, i, o, zo, zo + h, r, 'deck')
                seite(F.N, [F.P(m_, i, zo + h), F.P(m_, o, zo + h), F.P(m_, qm, zo + h + g)], 'deck', [(0, 0), (.3, 0), (.15, .1)], F.richtung(m_, qm, zo, r, 0, 0))
            if st == 0:
                F.platte(e, f, i, o, zo, zo, -1, 'deck')
        else:
            F.platte(c, d, q0, q1, zo, zo, 1, 'deck')


def gangprofil(l, a, b):
    """Belag von a bis b: Liste (m, z, Art) aus flachen Rampen und Stufengruppen. Bis 4,5 % reine Rampe; bis 26 % Rampen mit Stufengruppen dazwischen; steiler nur noch Stufen (16 cm hoch)"""
    r = [(a, l.hoehe(a), 'start')]
    m = a
    while m < b - .01:
        e = min(b, m + 9.)
        if b - e < 4.:
            e = b
        z0, z1 = l.hoehe(m), l.hoehe(e)
        s = (z1 - z0) / (e - m)
        v = 1 if s > 0 else -1
        if abs(s) < .045:
            for k in range(1, 5):
                x = m + (e - m) * k / 4
                r.append((x, l.hoehe(x), 'rampe'))
        elif abs(s) < .26:
            fl = v * min(.05, abs(s) * .35)
            n = max(1, round(abs(z1 - z0 - fl * (e - m)) / .155))
            auf = min(.55, (e - m) * .8 / n)
            h = (z1 - z0 - fl * (e - m - n * auf)) / n
            zz, x = z0, m
            la = (e - m - n * auf) / 2
            r.append((m + la, z0 + fl * la, 'rampe'))
            zz, x = z0 + fl * la, m + la
            for k in range(n):
                if v > 0:
                    zz += h
                    r.append((x, zz, 'setz'))
                    x += auf
                    r.append((x, zz, 'tritt'))
                else:
                    x += auf
                    r.append((x, zz, 'tritt'))
                    zz += h
                    r.append((x, zz, 'setz'))
            r.append((e, z1, 'rampe'))
        else:
            n = max(1, round(abs(z1 - z0) / .165))
            for k in range(n):
                x, y_ = m + (e - m) * (k + 1) / n, z0 + (z1 - z0) * (k + 1) / n
                if v > 0:
                    r += [(r[-1][0], y_, 'setz'), (x, y_, 'tritt')]
                else:
                    r += [(x, r[-1][1], 'tritt'), (x, y_, 'setz')]
        m = e
    return r


def belag(F, r, st, q=GANG):
    if st:  # Stufen nur als Schräge
        r = [r[0]] + [p for p, n in zip(r[1:], r[2:] + [(0, 0, 'rampe')]) if p[2] == 'rampe' or n[2] == 'rampe']
        r = [p for i, p in enumerate(r) if i == 0 or p[0] - r[i - 1][0] > .05]
    for (a, za, _), (b, zb, art) in zip(r, r[1:]):
        if b - a < .01:
            if abs(zb - za) > .004:
                P, w = F.P, F.b
                seite(F.N, [P(a, -q, za), P(a, q, za), P(a, q, zb), P(a, -q, zb)], 'stufe', [(-q / w, za / w), (q / w, za / w), (q / w, zb / w), (-q / w, zb / w)], F.richtung(a, 0, za, -1 if zb > za else 1, 0, 0))
        else:
            F.platte(a, b, -q, q, za, zb, 1, 'pflaster', hb=.56)


def rumpf(F, l, a, b, st):
    """Mauerkörper beiderseits: oben Ziegel, darunter Bruchstein, leicht geböscht, bis 2 m unter das Gelände. Außen auf Höhe des Belags eine vorstehende Schicht"""
    q = GANG + DICK
    n = max(1, round((b - a) / (2., 4., 6.)[st]))
    B = 4.2
    for k in range(n):
        x, y = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
        zx, zy = l.hoehe(x), l.hoehe(y)
        ux, uy = l.fuss(x - 2, x + 2) - 2., l.fuss(y - 2, y + 2) - 2.
        for s in (-1, 1):
            F.laengs(s * q, x, y, zx - 1.7, zy - 1.7, zy - .33, zx - .33, s)
            P = F.P
            t = lambda z, u: s * (q + .10 + .075 * (z - u))
            raus = F.richtung(x, s * q, zx, 0, s, 0)
            seite(F.N, [P(x, t(zx - 1.7, zx - 1.7), zx - 1.7), P(y, t(0, 0), zy - 1.7), P(y, t(zy - 1.7, uy), uy), P(x, t(zx - 1.7, ux), ux)], 'stein', [(x / B, (zx - 1.7) / B), (y / B, (zy - 1.7) / B), (y / B, uy / B), (x / B, ux / B)], raus)
            seite(F.N, [P(x, s * q, zx - 1.7), P(y, s * q, zy - 1.7), P(y, t(0, 0), zy - 1.7), P(x, t(0, 0), zx - 1.7)], 'stein', [(x / B, 0), (y / B, 0), (y / B, .03), (x / B, .03)], (0, 0, 1))
            if st < 2:  # vorstehende Schicht
                o = s * (q + .07)
                F.laengs(o, x, y, zx - .33, zy - .33, zy - .20, zx - .20, s, 'deck')
                for za, zb, auf in ((zx - .20, zy - .20, 1), (zx - .33, zy - .33, -1)):
                    F.platte(x, y, s * q, o, za, zb, auf, 'deck')


def bogenwand(N, a, b, z0, z1, luecken, tiefe, st, mat='ziegel', **kw):
    for q in luecken:
        q.setdefault('bogen', 'rund')
        q.setdefault('fein', (12, 6, 4)[st])
    N.wand(a, b, z0, z1, mat, luecken, tiefe=tiefe, **kw)


def bogenkranz(N, p, q, d, r, st, vor):
    """Kranz aus hochkant gestellten Ziegeln um den Bogen einer Öffnung d in der Wand p -> q, r: innerer Halbmesser. Steht kaum vor"""
    l = math.dist(p, q)
    ex, ey = (q[0] - p[0]) / l, (q[1] - p[1]) / l
    n, w, b = (14, 7)[st], .35, N.mal.mats['bogen']['breite']
    zb = d['z'] + d['h']
    P = lambda a, ra, v: (p[0] + ex * (d['u'] + math.cos(a) * ra) + ey * v, p[1] + ey * (d['u'] + math.cos(a) * ra) - ex * v, zb + math.sin(a) * ra)
    for k in range(n):
        a, c = math.pi * k / n, math.pi * (k + 1) / n
        ua, uc = a * (r + w / 2) / b, c * (r + w / 2) / b
        N.flaeche([P(a, r, vor), P(a, r + w, vor), P(c, r + w, vor), P(c, r, vor)], 'bogen', uv=[(.012, ua), (.112, ua), (.112, uc), (.012, uc)])
        N.flaeche([P(a, r + w, vor), P(a, r + w, 0.), P(c, r + w, 0.), P(c, r + w, vor)], 'bogen')


def zahnfries(N, L, W, z, st, zaehne=True):
    """Umlaufendes Ziegelgesims: glatte Schicht, Zahnschnitt, zwei vorstehende Schichten"""
    X, Y = W / 2, L / 2
    for v, a, b in (((.07, 0., .10), (.07, .22, .32), (.15, .32, .44)) if zaehne else ((.07, 0., .10), (.12, .10, .22))) if st < 2 else ((.12, 0., .4),):
        r = ring(X + v, Y + v)
        i = ring(X - .05, Y - .05)
        for (p, q), (u, w) in zip(kanten(r), kanten(i)):
            N.flaeche([(*p, z + a), (*q, z + a), (*q, z + b), (*p, z + b)], 'deck')
            N.flaeche([(*p, z + b), (*q, z + b), (*w, z + b), (*u, z + b)], 'deck')
            if st == 0 or a > .2:
                N.flaeche([(*u, z + a), (*w, z + a), (*q, z + a), (*p, z + a)], 'deck')
    if zaehne and st == 0:
        for p, q in kanten(ring(X, Y)):
            F, l = rahmen(p, q)
            n = round(l / .27)
            for k in range(n):
                u = -l / 2 + l * (k + .5) / n
                quaderz(N, F, u - .065, u + .065, 0., .09, z + .10, z + .22, 'deck', 'hou')


def dachhaus(N, X, Y, zp, st):
    """Ziegelhaus mit grauem Satteldach auf der Wehrplatte (Turm 12, nach Fotos): Giebel quer zur Mauer, geschwungene Dachflächen, First mit Drachen an den Enden, Tierfiguren auf den Graten"""
    b, t, ue, ug = X * .56, Y * .60, .55, .30  # halbe Breite, halbe Länge, Überstand an Traufe und Giebel
    ze, h = zp + 2.15, (b + ue) * .74
    n = (6, 4, 2)[st]
    prof = [((b + ue) * k / n, ze - .16 + h * (1 - k / n) ** 1.28) for k in range(n + 1)]  # vom First zur Traufe
    unter = lambda x: float(np.interp(x, [p[0] for p in prof], [p[1] for p in prof])) - .14
    for s in (-1, 1):
        g = [(-b, zp)] + [(b, zp)] + [(x, unter(x)) for x in [b * k / 4 for k in range(4, -5, -1)]]
        g = [(x, unter(abs(x)) if z != zp else z) for x, z in g]
        N.flaeche([(x, s * t, z) for x, z in (g if s < 0 else g[::-1])], 'ziegel')
        p, q = (s * b, -s * t), (s * b, s * t)
        N.flaeche([(*p, zp), (*q, zp), (*q, unter(b)), (*p, unter(b))], 'ziegel')
        if st < 2:  # Tür und zwei Fenster in den Langseiten
            for y0, w, z0, z1 in ((0., .55, .02, 1.75), (-t * .6, .38, .75, 1.6), (t * .6, .38, .75, 1.6)):
                x = s * (b + .012)
                N.flaeche([(x, y0 - s * w, zp + z0), (x, y0 + s * w, zp + z0), (x, y0 + s * w, zp + z1), (x, y0 - s * w, zp + z1)], 'dunkel')
        lauf, br = 0., N.mal.mats['dach']['breite']
        for (x0, z0), (x1, z1) in zip(prof, prof[1:]):  # Dachhaut, Reihen laufen den Hang hinunter
            l1 = lauf + math.hypot(x1 - x0, z1 - z0)
            ya, yb = -s * (t + ug), s * (t + ug)
            N.flaeche([(s * x1, ya, z1), (s * x1, yb, z1), (s * x0, yb, z0), (s * x0, ya, z0)], 'dach', uv=[(ya / br, -l1 / br), (yb / br, -l1 / br), (yb / br, -lauf / br), (ya / br, -lauf / br)])
            N.flaeche([(s * x1, yb, z1 - .13), (s * x1, ya, z1 - .13), (s * x0, ya, z0 - .13), (s * x0, yb, z0 - .13)], 'dunkel')
            for e in (-1, 1):  # Ortgang: gemauertes Band unter der Dachkante, darauf der Grat
                y = e * (t + ug)
                f = [(s * x0, y, z0 - .34), (s * x1, y, z1 - .34), (s * x1, y, z1 + .02), (s * x0, y, z0 + .02)]
                N.flaeche(f if e * s < 0 else f[::-1], 'first')
                f = [(s * x0, y, z0 - .34), (s * x1, y, z1 - .34), (s * x1, y - e * ug, z1 - .34), (s * x0, y - e * ug, z0 - .34)]
                N.flaeche(f if e * s > 0 else f[::-1], 'first')
                if st < 2:
                    y0, y1 = sorted((y, y - e * .24))
                    F = lambda q: N.flaeche(q if s > 0 else q[::-1], 'first')
                    F([(s * x1, y0, z1 + .17), (s * x1, y1, z1 + .17), (s * x0, y1, z0 + .17), (s * x0, y0, z0 + .17)])
                    F([(s * x1, y0, z1), (s * x1, y0, z1 + .17), (s * x0, y0, z0 + .17), (s * x0, y0, z0)])
                    F([(s * x1, y1, z1 + .17), (s * x1, y1, z1), (s * x0, y1, z0), (s * x0, y1, z0 + .17)])
            lauf = l1
        x1, z1 = prof[-1]
        ya, yb = -s * (t + ug), s * (t + ug)
        N.flaeche([(s * x1, ya, z1 - .13), (s * x1, yb, z1 - .13), (s * x1, yb, z1), (s * x1, ya, z1)], 'first')
        if st == 0:  # runde Ziegelköpfe an der Traufe, Zahnband unter dem Dach
            for k in range(round(2 * (t + ug) / .27)):
                y = -(t + ug) + .135 + k * .27
                quaderz(N, (s * x1, y, s, 0.), -.07, .07, 0., .05, z1 - .10, z1 + .05, 'first', 'h')
    zf = prof[0][1]
    N.quader(-.13, -(t + ug - .05), zf - .1, .13, t + ug - .05, zf + .34, 'first', ohne='u')
    if st < 2:
        N.quader(-.17, -(t + ug - .02), zf + .34, .17, t + ug - .02, zf + .42, 'first', ohne='')
        for e in (-1, 1):  # Firstdrachen und kleine Tiere auf den vier Graten
            y = e * (t + ug - .14)
            for a, c, z0, z1 in ((.12, .20, .42, .70), (.10, .12, .70, .92)):
                N.quader(-a, y - c - (.06 if z0 > .6 else 0) * e, zf + z0, a, y + c - (.06 if z0 > .6 else 0) * e, zf + z1, 'first', ohne='u')
            for s in (-1, 1) if st == 0 else ():
                for k in range(4):
                    x = (b + ue) * (.70 + .085 * k)
                    z = float(np.interp(x, [p[0] for p in prof], [p[1] for p in prof])) + .15
                    g = .16 if k == 0 else .085
                    N.dreh([(g * .8, z), (g, z + g), (g * .45, z + g * 2.), (g * .6, z + g * 2.6), (0., z + g * 3.3)], 'first', n=6, mitte=(s * x, e * (t + ug - .12)), zu=False)


def turm(N0, l, e, st):
    """Wachturm: quer durch läuft der Gang der Strecke, seitlich je drei Nischen mit Fenstern, oben Wehrplatte mit Zinnen. Eigene Achsen: y entlang der Mauer, z 0 = Boden des Gangs"""
    (x, y), L, W, zf = l.ort(e['m']), e['L'], e['W'], e['z']
    N = N0.mal.netz('turm')  # erst in eigenen Achsen bauen, am Ende hinstellen: Netz.wand() dreht seine Punkte selbst
    inv = math.radians(e['dreh'] - 90.)
    c, s_ = math.cos(inv), math.sin(inv)
    plan = lambda n: N0.mal.plan((n[0] * c - n[1] * s_, n[0] * s_ + n[1] * c, 0))
    X, Y, D = W / 2, L / 2, .85
    zd = 4.35  # Oberkante der Wände = Wehrplatte
    fu = l.fuss(e['m'] - Y, e['m'] + Y) - 2.2 - zf
    # Sockel unter dem Gang: Bruchstein, oben Ziegel
    for (p, q) in kanten(ring(X, Y)):
        N.flaeche([(*p, fu), (*q, fu), (*q, -1.9), (*p, -1.9)], 'stein', plan=plan((q[1] - p[1], p[0] - q[0])))
        N.flaeche([(*p, -1.9), (*q, -1.9), (*q, 0.), (*p, 0.)], 'ziegel', plan=plan((q[1] - p[1], p[0] - q[0])))
    fen = lambda u, z=.95, b=.72, h=.8, **k: dict(u=u, z=z, b=b, h=h, **k)
    tor = lambda u: dict(u=u, z=0., b=1.6, h=1.85)
    aussen = [L * k for k in (.2, .5, .8)]
    for (p, q), seit in zip(kanten(ring(X, Y)), (0, 1, 0, 1)):
        g = L if seit else W
        lue = [fen(u) for u in aussen] if seit else [fen(W * .17, fuell='dunkel'), tor(W / 2), fen(W * .83, fuell='dunkel')]
        if st > 1:
            lue = [dict(d_, fuell='dunkel') for d_ in lue if d_['b'] > 1 or seit]
        bogenwand(N, p, q, 0., zd + .42, lue, D, st)
        for d_ in lue if st < 2 else ():
            for i in range(2 if d_['b'] > 1 else 1):
                bogenkranz(N, p, q, d_, d_['b'] / 2 + .36 * i, st, .03 - .012 * i)
    # Innenraum
    G, S = 1.2, X - D
    if st < 2:
        kante = Y - D
        nis = [dict(u=L * k - D, z=0., b=1.5, h=1.5) for k in (.2, .5, .8)]
        for s in (-1, 1):
            bogenwand(N, (s * G, s * kante), (s * G, -s * kante), 0., 2.35, nis, S - G, st, 'innen')
            bogenwand(N, (-s * G, s * kante), (s * G, s * kante), 0., 3.3, [dict(u=G, z=0., b=1.6, h=1.85)], .02, st, 'innen')
            for k in (.2, .5, .8):  # Rückwand der Nische mit Fenster
                m = -Y + L * k
                bogenwand(N, (s * S, m + s * .8), (s * S, m - s * .8), 0., 2.35, [fen(.8)], .02, st, 'innen')
        nb = (10, 5)[st]
        bg = [(math.cos(math.pi * k / nb) * G, 2.3 + math.sin(math.pi * k / nb) * .95) for k in range(nb + 1)]
        for (xa, za), (xb, zb) in zip(bg, bg[1:]):
            N.flaeche([(xb, -kante, zb), (xb, kante, zb), (xa, kante, za), (xa, -kante, za)], 'innen')
        N.flaeche([(-S, -kante, 0.), (S, -kante, 0.), (S, kante, 0.), (-S, kante, 0.)], 'pflaster')
        for s in (-1, 1):
            a, b = sorted((s * kante, s * Y))
            N.flaeche([(-.8, a, 0.), (.8, a, 0.), (.8, b, 0.), (-.8, b, 0.)], 'pflaster')
    # Wände leicht einwärts geneigt (nur die Schale, nicht der Gang)
    for i, (u, v, z) in enumerate(N.v):
        k = .045 * (zd - z)
        u += math.copysign(1, u) * k if abs(u) > S - .1 else 0
        v += math.copysign(1, v) * k if abs(v) > Y - .3 else 0
        N.v[i] = (u, v, z)
    zahnfries(N, L, W, zd - .02, st)
    if st < 2:  # schlichtes Band auf Höhe des Gangs
        b = .045 * zd
        zahnfries(N, L + 2 * b, W + 2 * b, -.32, st, False)
    # Wehrplatte und Zinnen
    zp = zd + .42
    N.flaeche([(-X, -Y, zp), (X, -Y, zp), (X, Y, zp), (-X, Y, zp)], 'pflaster')
    t = .42
    for s in (-1, 1):
        F = Rahmen(N, lambda m, q, z: (m, q, z))
        brustung(F, -X, X, lambda m: zp, s * (Y - t), s * Y, st, teil=1.55, luecke=.5, sohle=1.15, oben=1.9, unten=.02, anfang=True, ende=True)
        F = Rahmen(N, lambda m, q, z: (q, m, z))
        brustung(F, -Y + t, Y - t, lambda m: zp, s * (X - t), s * X, st, teil=1.55, luecke=.5, sohle=1.15, oben=1.9, unten=.02)
    if e.get('haus'):
        dachhaus(N, X, Y, zp, st)
    _hinstellen(N0, N, x - l.x0, y - l.y0, zf - l.z0, c, s_)


def _hinstellen(N0, N, x, y, z, c, s):
    """Setzt ein fertiges Netz gedreht ins große. Das Foto wird vorher in den eigenen Achsen aufgelegt, sonst wäre es auf schräg stehenden Wänden gestaucht"""
    ab = len(N0.v)
    for idx, mat, uv, plan, kantig, norm in N.f:
        if uv is None:
            p = np.array([N.v[i] for i in idx])
            n = np.zeros(3)
            for u, v in zip(p, np.roll(p, -1, 0)):
                n += np.cross(u, v)
            k, b = int(np.argmax(abs(n))), N0.mal.mats[mat]['breite']
            uv = [(float(q[1 if k == 0 else 0]) / b, float(q[1 if k == 2 else 2]) / b) for q in p]
        N0.f.append(([i + ab for i in idx], mat, uv, plan, kantig, norm))
    N0.v += [(x + p[0] * c - p[1] * s, y + p[0] * s + p[1] * c, z + p[2]) for p in N.v]


def stueck(M, l, a, b, st):
    """Mauer von a bis b Meter samt der Türme darin"""
    N = M.netz('mauer%d' % st)
    F = Rahmen(N, l.P)
    tt = [e for e in l.tuerme if a < e['m'] < b]
    grenzen, frei = [a], []
    for e in tt:
        grenzen += [e['m'] - e['L'] / 2 + .05, e['m'] + e['L'] / 2 - .05]
        turm(N, l, e, st)
    grenzen.append(b)
    q, innen = GANG + DICK, getattr(l, 'innen', None) or (lambda m: l.m0 + 70 < m < 2590)  # nur die beiden Enden der ganzen Mauer bekommen Stirnseiten
    for x, y in zip(grenzen[::2], grenzen[1::2]):
        belag(F, gangprofil(l, x, y), st)
        x, y = x - .4 * (x > a), y + .4 * (y < b)  # bis in die Turmwand hinein
        rumpf(F, l, x, y, st)
        for s in (-1, 1):
            brustung(F, x, y, l.hoehe, s * GANG, s * q, st, aussen=.20 if st < 2 else .33, anfang=not innen(x), ende=not innen(y))
    return N


def farben(M):
    """Ziegel graubeige mit hellen Fugen, Wehrgang in abgetretenem Grau, unten heller Bruchstein. Töne nach Fotos: Ziegel in der Sonne 209/194/168, Belag trocken rund 0,4-mal so hell wie der Ziegel (vier Fotos 0,3 bis 0,6)"""
    alt = dict(schmutz=.30, var=.10, streifen=.16, dreck=(.10, .09, .075))
    M.foto('ziegel', 'asien_mauer', 3.5, hell=.34, farbe=(1.13, .99, .77), patina=.12, kante=.012, dichte=.6, **alt)
    M.foto('bogen', 'asien_mauer', 3.5, hell=.37, farbe=(1.10, .99, .80), patina=0., kante=.012, dichte=.8, **alt)
    M.foto('innen', 'asien_mauer', 3.5, hell=.30, farbe=(1.12, .99, .78), patina=0., kante=.01, dichte=.5, **alt)
    M.foto('deck', 'asien_mauer', 3.5, hell=.24, farbe=(1.08, 1., .84), patina=.25, kante=.012, dichte=.8, **alt)
    M.foto('pflaster', 'asien_mauerboden', 3.5, hell=.145, farbe=(1.03, 1., .92), patina=0., kante=0., dichte=.8, schmutz=.25, var=.10, streifen=0., dreck=(.05, .045, .035))
    M.foto('stufe', 'asien_mauerboden', 3.5, hell=.17, farbe=(1.04, 1., .91), patina=0., kante=0., dichte=.8, schmutz=.35, var=.10, streifen=0., dreck=(.05, .045, .035))
    M.foto('stein', 'white_sandstone_blocks_02', 4.2, hell=.21, farbe=(1.06, 1., .86), patina=.15, moos=0., kante=.02, dichte=.5, **alt)
    M.foto('dach', 'asien_glasur', .27 * 4, einfarbig=True, hell=.135, farbe=(1.0, 1., .98), patina=0., kante=0., dichte=.8, schmutz=.35, var=.14, streifen=.3, dreck=(.05, .048, .04))
    M.farbton('first', (.150, .150, .145), rau=.9, schmutz=.35, var=.12, streifen=.1, kante=.006, dichte=1.)
    M.farbton('dunkel', (.020, .017, .014), rau=.95, schmutz=0, var=.1, streifen=0, kante=0, dichte=.25)


TUERME = [dict(name=n, haus=n == 'Tower 12') for n in ('Tower 5', 'Tower 6', 'Tower 7', 'Tower 8', 'Tower 9', 'Tower 10', 'Tower 12', 'Tower 13')]


def linie(aus):
    return Linie(os.path.join(os.path.dirname(os.path.abspath(aus)) if os.path.isabs(aus) else os.environ.get('RAMPE_ARBEIT', '.'), 'osm', 'mauerlinie.json'), TUERME)


def _bau(lib, aus, kennung, a, b, name, lokal):
    l = linie(aus)
    l.nimm(a, b)
    M = MalA(kennung, lib, aus, name=name, gross=2., atlas=(2048, 1024, 512))
    M.winkel = 40.
    farben(M)
    print('MAUER', kennung, 'Bezug', l.z0, [(e['name'], round(e['z'] - l.z0, 2), round(e['L'], 1), round(e['W'], 1)) for e in l.tuerme if a < e['m'] < b])
    for st in (0, 1, 2):
        M.stufe(st, stueck(M, l, a, b, st), kaefig=(.06, .3, .8)[st])
    nord = l.d['lat'] + l.y0 / 110950., l.d['lon'] + l.x0 / (111320 * math.cos(math.radians(l.d['lat'])))
    w = welt(*nord, 0.)
    q = GANG + DICK
    mm = np.linspace(a, b, max(2, round((b - a) / 6) + 1))
    um = [l.P(m, q + .3, 0)[:2] for m in mm] + [l.P(m, -q - .3, 0)[:2] for m in mm[::-1]]
    enge = []
    for e in l.tuerme:
        if a < e['m'] < b:
            p, r = l.P(e['m'] - e['L'] / 2 - .5, 0, 0), l.P(e['m'] + e['L'] / 2 + .5, 0, 0)
            enge.append({'a': [round(p[0], 2), round(p[1], 2)], 'b': [round(r[0], 2), round(r[1], 2)], 'frei': .8, 'hoch': round(e['z'] - l.z0 + 2.6, 2)})
    bahn = []
    for m, z, art in _bahn(l, a, b):
        x, y, _ = l.P(m, 0, 0)
        bahn.append([*w(x, y), round(z, 2)])
    M.fertig(*nord, 0., wikidata='Q12501', name_lokal=lokal, hoehe=l.z0, sicht=6000, enge=enge, grund=[w(x, y) for x, y in um], weg=[[w(x, y) for x, y in um]], bahn=dict(linie=bahn, breite=GANG + .3, anlauf=40))


def _bahn(l, a, b):
    """Höhe, auf der gelaufen wird: durch die Stufen als Schräge, nur die Knickpunkte"""
    tt = [e for e in l.tuerme if a < e['m'] < b]
    g = [a] + [v for e in tt for v in (e['m'] - e['L'] / 2, e['m'] + e['L'] / 2)] + [b]
    r = []
    for x, y in zip(g[::2], g[1::2]):
        p = gangprofil(l, x, y)
        r += [p[0]] + [q for q, n in zip(p[1:], p[2:] + [(0, 0, 'rampe')]) if q[2] == 'rampe' or n[2] == 'rampe']
    return [q for i, q in enumerate(r) if i == 0 or q[0] - r[i - 1][0] > .3]


def mauer6(lib, aus):
    _bau(lib, aus, 'great-wall-mutianyu-06', 1540, 1660, 'Große Mauer bei Mutianyu, Wachturm 6', '慕田峪长城')


def probe(lib, aus):
    _bau(lib, aus, 'great-wall-probe', 1540, 1580, 'Probe', '')


def mauer7(lib, aus):
    _bau(lib, aus, 'great-wall-mutianyu-07', 1660, 1780, 'Große Mauer bei Mutianyu, Wachturm 7', '慕田峪长城')


STUECKE = {'05': (1422, 1540, ', Wachturm 5'), '07b': (1780, 1870, ''), '08': (1870, 1965, ', Wachturm 8'), '09': (1965, 2090, ', Wachturm 9'), '10': (2090, 2200, ', Wachturm 10'), '11': (2200, 2320, ''), '12': (2320, 2490, ', Wachturm 12'),
           '13': (2490, 2600, ', Wachturm 13')}  # Turm 11 steht 45 m neben der Strecke


def _stueck(nr):
    von, bis, zusatz = STUECKE[nr]
    return lambda lib, aus: _bau(lib, aus, 'great-wall-mutianyu-' + nr, von, bis, 'Große Mauer bei Mutianyu' + zusatz, '慕田峪长城')


def _fern(name, titel, nah=False, weit=False):
    """Mauer abseits der Strecke (mauerfern.json): bei Turm 14 so fein wie auf der Strecke, der Pass (nie näher als 100 m) und die Züge auf den Bergen eine Stufe gröber, die weitesten durchweg grob"""
    def bau(lib, aus):
        d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(aus)) if os.path.isabs(aus) else os.environ.get('RAMPE_ARBEIT', '.'), 'osm', 'mauerfern.json'), encoding='utf-8'))[name]
        l = Linie(d, [dict(name=q['name']) for q in d['tuerme']])
        l.innen, b = (lambda m: False), float(l.m[-1])
        l.nimm(0., b)
        M = MalA('great-wall-mutianyu-' + name, lib, aus, name='Große Mauer bei Mutianyu, ' + titel, gross=2., atlas=(2048, 1024, 512) if nah else (1024, 512, 512))
        M.winkel = 40.
        farben(M)
        for st in (0, 1, 2):
            M.stufe(st, stueck(M, l, 0., b, st if nah else 2 if weit else min(2, st + 1)), kaefig=((.06, .3, .8) if nah else (.3, .8, .8))[st])
        nord = d['lat'] + l.y0 / 110950., d['lon'] + l.x0 / (111320 * math.cos(math.radians(d['lat'])))
        w, q = welt(*nord, 0.), GANG + DICK
        mm = np.linspace(0., b, max(2, round(b / 8) + 1))
        um = [l.P(m, q + .3, 0)[:2] for m in mm] + [l.P(m, -q - .3, 0)[:2] for m in mm[::-1]]
        M.fertig(*nord, 0., name_lokal='慕田峪长城', hoehe=l.z0, sicht=6000, grund=[w(x, y) for x, y in um])
    return bau


ALLE = {'mauer6': mauer6, 'mauer7': mauer7, 'probe': probe, **{'mauer' + nr.lstrip('0'): _stueck(nr) for nr in STUECKE},
        'pass_': _fern('pass', 'Zhengguantai'), 'turm14': _fern('14', 'Wachturm 14', True), 'west1': _fern('west1', 'Westen 1'), 'west2': _fern('west2', 'Westen 2'), 'west3': _fern('west3', 'Westen 3', weit=True),
        'sued1': _fern('sued1', 'Süden 1'), 'sued2': _fern('sued2', 'Süden 2', weit=True), 'ost1': _fern('ost1', 'Osten 1'), 'ost2': _fern('ost2', 'Osten 2', weit=True)}
for _n, _f in ALLE.items():
    globals()[_n] = _f
if __name__ == '__main__':
    arbeite(ALLE, argumente())
