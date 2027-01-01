# USA: Golden Gate Bridge (San Francisco) und Brooklyn Bridge (New York): Türme, Seile, Hänger, Fachwerk, Geländer, Laternen, Vorlandbrücken.
# Die Fahrbahn selbst baut das Brückensystem (src/welt/worldfestbruecke.ts). Beide lesen Lage, Kanten und Höhen aus src/welt/festbruecken.json, darum passt es überall zusammen.
# Achsen der ganzen Brücke: +y auf der Achse nach Norden (Brooklyn: nach Manhattan), +x nach rechts, z = Höhe über dem Meer, y 0 in der Mitte zwischen den Türmen. Jedes Teil liegt um seine eigene Stelle y0 der Achse;
# die Brücke ist um die Mitte gleich, darum steht dasselbe Teil um 180 Grad gedreht noch einmal auf der anderen Seite (auch=).
# Maße Golden Gate: Weite 1280 m, Seitenfelder 343 m, Türme 227 m über dem Wasser, Seile 0,92 m dick, Hänger alle 15,24 m, Träger 7,62 m hoch. Brooklyn: 486 m, 284 m, 84,3 m, vier Seile zu 0,4 m.
# Aufruf: blender -b --factory-startup -P mark_usa_bruecken.py -- <Texturensammlung> <Ausgabeordner> [Funktionen]
import json, math, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mark  # noqa: E402
from mark import argumente  # noqa: E402

FEST = {f['id']: f for f in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src', 'lib', 'festbruecken.json'), encoding='utf-8'))}



class Mal(mark.Mal):
    """Wie mark.Mal, aber ohne schwarze Löcher im Atlas: Stäbe, die schmaler als ein Bildpunkt abgewickelt sind, trifft das Backen nicht, sie blieben schwarz.
    Solche Dreiecke bekommen die mittlere Farbe ihres Stoffs, alles Übrige die mittlere Farbe des Bildes (sonst dunkeln die Verkleinerungen dünne Teile ab)."""

    def _abwickeln(self, ob, N, packen):
        super()._abwickeln(ob, N, packen)
        me = ob.data
        me.calc_loop_triangles()
        uv, tri, mi = np.empty(len(me.loops) * 2, np.float32), np.empty(len(me.loop_triangles) * 3, np.int32), np.empty(len(me.loop_triangles), np.int32)
        me.uv_layers['atlas'].data.foreach_get('uv', uv)
        me.loop_triangles.foreach_get('loops', tri)
        me.loop_triangles.foreach_get('material_index', mi)
        self._dreiecke = uv.reshape(-1, 2)[tri.reshape(-1, 3)], mi
        mark.saum = self._dicht

    def _dicht(self, bild, da):
        mark.saum = SAUM  # nur das Farbbild, das zuerst kommt
        aus, (uv, mi), N = SAUM(bild, da).copy(), self._dreiecke, bild.shape[0]
        leer = aus.sum(2) < .02
        m = np.clip((uv.mean(1) * N).astype(int), 0, N - 1)
        hat = da[m[:, 1], m[:, 0]] > 0
        alle = bild[da > 0].mean(0)
        mittel = {k: np.median(bild[m[w, 1], m[w, 0]], axis=0) if (w := (mi == k) & hat).any() else alle for k in np.unique(mi)}
        voll = np.zeros_like(leer)
        for k in np.nonzero(leer[m[:, 1], m[:, 0]])[0]:
            a, b = np.floor(uv[k].min(0) * N).astype(int) - 1, np.ceil(uv[k].max(0) * N).astype(int) + 1
            s = np.s_[max(0, a[1]):b[1], max(0, a[0]):b[0]]
            w = leer[s] & ~voll[s]
            aus[s][w] = mittel[mi[k]]
            voll[s] |= w
        aus[leer & ~voll] = alle
        print('Lücken im Atlas gefüllt: %d Dreiecke von %d' % (leer[m[:, 1], m[:, 0]].sum(), len(mi)), flush=True)
        return aus


SAUM = mark.saum


def lin(l, y):
    k = 1
    while k < len(l) - 1 and l[k][0] < y:
        k += 1
    (a, p), (c, q) = l[k - 1][:2], l[k][:2]
    return p + (q - p) * max(0., min(1., (y - a) / ((c - a) or 1)))


def norm(v):
    l = math.sqrt(sum(x * x for x in v)) or 1
    return tuple(x / l for x in v)


kreuz = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def stufe(M, st, N, kaefig):
    """Mittlere und ferne Stufen backen aus Stufe 0 und aus sich selbst: wo ein Stab der nahen Stufe fehlt, trifft der Strahl den eigenen"""
    if not st:
        M.nahnetz = N
    M.stufe(st, N, quelle=[M.objekt(M.nahnetz, 'nah%d' % st), M.objekt(N, 'selbst%d' % st)] if st and hasattr(M, 'objekt') else None, kaefig=kaefig[st])


def fahne(N, x, y, z, w=3., h=1.7, dreh=0., fein=True):
    """Flagge der USA am Mast bei x, y: Streifen und blaues Feld, leicht gewellt, von beiden Seiten. dreh: Windrichtung in Grad"""
    c, s = math.cos(math.radians(dreh)), math.sin(math.radians(dreh))
    P = lambda u, v, k: (x + u * w * c - k * s, y + u * w * s + k * c, z + v * h - .06 * w * u * u)
    welle = lambda u: .09 * w * math.sin(u * 5.2)
    us, n = ((0., .4, .7, 1.), 7) if fein else ((0., .4, 1.), 3)
    for i in range(n):
        for u0, u1 in zip(us, us[1:]):
            v0, v1 = i / n, (i + 1) / n
            f, g = ([P(u0, v0, welle(u0) + d), P(u1, v0, welle(u1) + d), P(u1, v1, welle(u1) + d), P(u0, v1, welle(u0) + d)] for d in (0., .02))  # Rückseite 2 cm daneben: deckungsgleiche Flächen fielen beim Verschmelzen weg
            m = 'fblau' if u1 < .45 and v0 > .42 else 'frot' if i % 2 == 0 else 'fweiss'
            N.flaeche(f, m)
            N.flaeche(g[::-1], m)


def flaggenfarben(M):
    M.farbton('frot', (.50, .035, .045), rau=.8, schmutz=.05, var=.05, streifen=0, kante=0, dichte=1.)
    M.farbton('fweiss', (.78, .77, .74), rau=.8, schmutz=.05, var=.03, streifen=0, kante=0, dichte=1.)
    M.farbton('fblau', (.035, .05, .19), rau=.8, schmutz=.05, var=.05, streifen=0, kante=0, dichte=1.)


class Bruecke:
    """Eine Stufe eines Teils der Brücke fest, Ursprung bei y0 auf der Achse"""

    def __init__(self, M, st, fest, y0):
        self.M, self.st, self.F, self.y0, self.N = M, st, FEST[fest], y0, M.netz('%s%d' % (M.id, st))

    def achse(self, y):
        return lin(self.F['achse'], y)

    def hoch(self, y):
        return lin(self.F['hoch'], y)

    def rand(self, y):
        return lin(self.F['rand'], y)

    def P(self, q, y, z):
        """q Meter rechts der Achse, y auf der Achse, z über dem Meer"""
        s = (self.achse(y + 2) - self.achse(y - 2)) / 4
        l = math.hypot(1, s)
        return (self.achse(y) + q / l, y - q * s / l - self.y0, z)

    def stab(self, a, b, r, mat, n=4, r2=None, zu=False):
        """Stab von a nach b: r halbe Breite waagrecht quer, r2 halbe Höhe (sonst gleich), n Ecken (4: Kasten)"""
        d = norm(tuple(q - p for p, q in zip(a, b)))
        u = norm(kreuz(d, (0, 0, 1.)) if abs(d[2]) < .98 else kreuz(d, (0, 1., 0)))
        v = kreuz(u, d)
        r2 = r if r2 is None else r2
        w = [(r * i, r2 * j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] if n == 4 else [(r * math.cos(2 * math.pi * k / n + .3), r2 * math.sin(2 * math.pi * k / n + .3)) for k in range(n)]
        ring = lambda p: [tuple(p[k] + u[k] * i + v[k] * j for k in range(3)) for i, j in w]
        A, B = ring(a), ring(b)
        h = (u[1] * v[2] - u[2] * v[1]) * d[0] + (u[2] * v[0] - u[0] * v[2]) * d[1] + (u[0] * v[1] - u[1] * v[0]) * d[2]
        for i in range(len(w)):
            j = (i + 1) % len(w)
            f = [A[i], A[j], B[j], B[i]]
            self.N.flaeche(f if h > 0 else f[::-1], mat)
        if zu:
            self.N.flaeche(A[::-1] if h > 0 else A, mat)
            self.N.flaeche(B if h > 0 else B[::-1], mat)

    def rohr(self, pts, r, mat, n=8):
        """Seil oder Bogenrohr entlang von Punkten, Ringe geteilt"""
        ringe = []
        for i, p in enumerate(pts):
            a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
            d = norm(tuple(q - o for o, q in zip(a, b)))
            u = norm(kreuz(d, (0, 0, 1.)) if abs(d[2]) < .98 else (1., 0, 0))
            v = kreuz(u, d)
            ringe.append([self.N.punkt(tuple(p[k] + r * (u[k] * math.cos(2 * math.pi * j / n + .39) + v[k] * math.sin(2 * math.pi * j / n + .39)) for k in range(3))) for j in range(n)])
        for A, B in zip(ringe, ringe[1:]):
            for j in range(n):
                k = (j + 1) % n
                self.N.flaeche([A[k], A[j], B[j], B[k]], mat)

    def band(self, a, b, a2, b2, mat, hoehe):
        """Durchbrochene Fläche: unten von a nach b, oben von a2 nach b2; Bild in Einheiten der Höhe"""
        l = math.dist(a, b) / hoehe
        u0 = (a[1] + self.y0) / hoehe
        self.N.flaeche([a, b, b2, a2], mat, uv=[(u0, 0.), (u0 + l, 0.), (u0 + l, 1.), (u0, 1.)])

    def beid(self, f, mat, d=.02):
        """Fläche mit zwei Seiten, die hintere um d nach rechts versetzt (deckungsgleiche fielen beim Verschmelzen weg)"""
        self.N.flaeche(f, mat)
        self.N.flaeche([(x + d, y, z) for x, y, z in f[::-1]], mat)

    def zuglinie(self, q, stellen, mat, prof, zu=True):
        """Querschnitt prof [(q, z über der Fahrbahn)] an der Fahrbahn entlang. q: Funktion von y"""
        ringe = [[self.N.punkt(self.P(q(y) + u, y, self.hoch(y) + h)) for u, h in prof] for y in stellen]
        m = len(prof)
        for A, B in zip(ringe, ringe[1:]):
            for i in range(m if zu else m - 1):
                j = (i + 1) % m
                self.N.flaeche([A[i], B[i], B[j], A[j]], mat)

    def kasten(self, x0, y0, z0, x1, y1, z1, mat, ohne=''):
        self.N.quader(x0, y0 - self.y0, z0, x1, y1 - self.y0, z1, mat, ohne)

    def prisma(self, umriss, z0, z1, mat, oben=None, deckel=True):
        """Senkrechter Körper über einem Umriss (gegen den Uhrzeigersinn, schon in Teilachsen). oben: Umriss oben, wenn er sich ändert"""
        o = oben or umriss
        n = len(umriss)
        for i in range(n):
            j = (i + 1) % n
            self.N.flaeche([(*umriss[i], z0), (*umriss[j], z0), (*o[j], z1), (*o[i], z1)], mat)
        if deckel:
            self.N.flaeche([(*p, z1) for p in o], mat)


def folge(a, b, schritt):
    """Stellen von a bis b: die Enden und alle Vielfachen von schritt dazwischen"""
    l = [a] + [k * schritt for k in range(math.floor(a / schritt), math.ceil(b / schritt) + 1) if a + .2 < k * schritt < b - .2] + [b]
    return l


def mittel(a, b, schritt):
    """Teilungspunkte (k + 1/2) mal schritt in a bis b"""
    return [(k + .5) * schritt for k in range(math.floor(a / schritt) - 1, math.ceil(b / schritt) + 1) if a <= (k + .5) * schritt < b]


# ---------------------------------------------------------------- Golden Gate ----------------------------------------------------------------
GT, GP = 640., 983.                                              # Türme und Pylone
SEIL, REL = 14.05, 13.35                                         # Ebene der Seile, Geländer
FACH = 7.62


def gg_seil(y):
    y = abs(y)
    if y <= GT:
        return 76.2 + 150.3 * (y / GT) ** 2
    t = (y - GT) / (GP - GT)
    return 226.5 + (67.5 - 226.5) * t - 4 * 10.8 * t * (1 - t)


def gg_farben(M):
    lack = dict(einfarbig=True, patina=0, dreck=(.10, .035, .025))
    M.foto('rot', 'Paint001', 2.6, hell=.20, farbe=(2.25, .27, .225), schmutz=.3, var=.07, streifen=.25, kante=0, dichte=.5, **lack)
    M.farbton('stange', (.45, .055, .032), rau=.55, schmutz=.2, var=.05, streifen=.1, kante=0, dichte=.25)
    M.foto('beton', 'concrete_wall_004', 5., einfarbig=True, hell=.40, farbe=(1.04, 1., .90), schmutz=.5, var=.12, streifen=.45, dichte=.4, dreck=(.12, .11, .09))
    M.farbton('platte', (.19, .19, .19), rau=.9, schmutz=.2, var=.05, streifen=0, kante=0, dichte=.1)
    M.farbton('lampe', (.72, .52, .16), rau=.4, schmutz=.1, var=.05, streifen=0, kante=0, dichte=.3)
    M.foto('stabgitter', 'Paint001', 1., gitter=(3, .125, .055, .07), hell=.20, farbe=(2.25, .27, .225), schmutz=.2, var=.05, streifen=.1, kante=0, dichte=.1, **lack)
    M.foto('fachgitter', 'Paint001', 1., gitter=(1, 1., .10, .10), hell=.18, farbe=(2.2, .27, .225), schmutz=.2, var=.05, streifen=.1, kante=0, dichte=.1, **lack)


def gg_deck(B, a, b, innen=True):
    """Alles, was der Fahrbahn folgt: Ersatzplatte, Fachwerkträger, Geländer, Laternen"""
    st = B.st
    grob = folge(a, b, 40. if abs(a) < 1100 and abs(b) < 1100 else 12. if st == 0 else 20.)
    # Platte im Körper der Fahrbahn: von fern, wo die Kachel sie nicht zeichnet, schließt sie die Brücke
    for p, q in zip(grob, grob[1:]):
        zp, zq = B.hoch(p) - .55, B.hoch(q) - .55
        B.N.flaeche([B.P(-13.8, p, zp), B.P(13.8, p, zp), B.P(13.8, q, zq), B.P(-13.8, q, zq)], 'platte')
        B.N.flaeche([B.P(-13.8, q, zq - .4), B.P(13.8, q, zq - .4), B.P(13.8, p, zp - .4), B.P(-13.8, p, zp - .4)], 'rot')
        for s in (-1, 1):
            f = [B.P(s * 13.8, p, zp - .4), B.P(s * 13.8, q, zq - .4), B.P(s * 13.8, q, zq), B.P(s * 13.8, p, zp)]
            B.N.flaeche(f if s > 0 else f[::-1], 'rot')
    if st == 2:
        for s in (-1, 1):
            for p, q in zip(grob, grob[1:]):
                zp, zq = B.hoch(p), B.hoch(q)
                B.band(B.P(s * 13.7, p, zp - 8.2), B.P(s * 13.7, q, zq - 8.2), B.P(s * 13.7, p, zp - .9), B.P(s * 13.7, q, zq - .9), 'fachgitter', 7.3)
                f = [B.P(s * 13.86, p, zp - 1.), B.P(s * 13.86, q, zq - 1.), B.P(s * 13.86, q, zq + 1.1), B.P(s * 13.86, p, zp + 1.1)]
                B.N.flaeche(f if s > 0 else f[::-1], 'rot')
        return
    # Fachwerk unter der Fahrbahn: Gurte, Pfosten, wechselnde Streben, Querträger
    T, U = -1.75, -8.7
    lang = 2 if st == 1 and b - a > 325 else 1                    # Vorlandbrücken auf Stufe 1: doppelte Felder, sonst zu viele Dreiecke fürs Handy
    felder = folge(a, b, FACH * lang)
    for s in (-1, 1):
        for h, r in ((T, .42), (U, .42)):
            for p, q in zip(grob, grob[1:]):
                B.stab(B.P(s * 13.7, p, B.hoch(p) + h), B.P(s * 13.7, q, B.hoch(q) + h), .4, 'rot', r2=r)
        for i, (p, q) in enumerate(zip(felder, felder[1:])):
            zp, zq = B.hoch(p), B.hoch(q)
            B.stab(B.P(s * 13.7, p, zp + U), B.P(s * 13.7, p, zp + T), .2, 'rot')
            k = round(p / FACH / lang) % 2 == 0
            B.stab(B.P(s * 13.7, p, zp + (U if k else T)), B.P(s * 13.7, q, zq + (T if k else U)), .27, 'rot')
    for i, p in enumerate(felder[:-1]):
        z = B.hoch(p)
        B.stab(B.P(-13.5, p, z + T - .1), B.P(13.5, p, z + T - .1), .22, 'rot', r2=.75)
        if st == 0:
            q = felder[i + 1]
            B.stab(B.P(-13.5, p, z + U), B.P(13.5, p, z + U), .2, 'rot')
            s = 1 if i % 2 else -1
            B.stab(B.P(-13.5 * s, p, z + U), B.P(0, q, B.hoch(q) + U), .18, 'rot')
            B.stab(B.P(0, p, z + U), B.P(13.5 * s, q, B.hoch(q) + U), .18, 'rot')
    # Geländer außen: Stäbe, sechskantiger Handlauf, Pfosten
    alle = 3.81 if st == 0 else 7.62 * lang
    for s in (-1, 1):
        q = lambda y, s=s: s * (B.rand(y) - .55)
        weg = folge(a, b, 20.) if abs(abs(a) - 640) > 30 and abs(abs(b) - 640) > 30 and abs(a) < 1100 and abs(b) < 1100 else sorted(set(folge(a, b, 12.) + [y for y, _ in B.F['rand'] if a < y < b]))
        for p, r in zip(weg, weg[1:]):
            B.band(B.P(q(p), p, B.hoch(p) + .12), B.P(q(r), r, B.hoch(r) + .12), B.P(q(p), p, B.hoch(p) + 1.16), B.P(q(r), r, B.hoch(r) + 1.16), 'stabgitter', 1.04)
        hand = [(-.10, 1.14), (.10, 1.14), (.13, 1.24), (.05, 1.33), (-.05, 1.33), (-.13, 1.24)] if st == 0 else [(-.11, 1.14), (.11, 1.14), (.06, 1.33), (-.06, 1.33)]
        B.zuglinie(q, weg, 'stange', hand)
        for y in mittel(a, b, alle):
            c, r = B.P(q(y), y, B.hoch(y)), .13
            B.N.quader(c[0] - r, c[1] - r, c[2] - .5, c[0] + r, c[1] + r, c[2] + 1.27, 'stange', 'uo')
        if not innen:
            continue
        # Schutzgeländer zwischen Fahrbahn und Gehweg: dünne Pfosten mit Rohr und Drähten
        g = lambda y, s=s: s * 9.98
        gerade = [y for y in weg if not (abs(abs(y) - 640) < 13)] if abs(abs(a) - 640) > 30 and abs(abs(b) - 640) > 30 else weg
        for p, r in zip(gerade, gerade[1:]):
            B.stab(B.P(g(p), p, B.hoch(p) + 1.3), B.P(g(r), r, B.hoch(r) + 1.3), .06, 'stange')
            for h in (.42, .72, 1.02) if st == 0 else (.7,):
                B.stab(B.P(g(p), p, B.hoch(p) + h), B.P(g(r), r, B.hoch(r) + h), .014 if st == 0 else .02, 'stange', n=3)
        for y in mittel(a, b, alle):
            c = B.P(g(y), y, B.hoch(y))
            B.N.quader(c[0] - .05, c[1] - .07, c[2] - .1, c[0] + .05, c[1] + .07, c[2] + 1.27, 'stange', 'uo')
        for y in mittel(a, b, 45.72):
            if abs(abs(y) - 640) > 12:
                laterne(B, s * 10.25, y, -s)


def laterne(B, q, y, k):
    """Laterne: Pfosten aus Stahl, Bogen über die Fahrbahn (k = -1 oder 1), Bernsteinglas im Kasten"""
    z, st = B.hoch(y), B.st
    c = B.P(q, y, z)
    B.N.quader(c[0] - .2, c[1] - .2, z - .3, c[0] + .2, c[1] + .2, z + 1., 'stange', 'u')
    n = 6 if st == 0 else 2
    pts = [B.P(q, y, z + .9), B.P(q, y, z + 6.6)] + [B.P(q + k * 1.15 * (1 - math.cos(math.pi / 2 * i / n)), y, z + 6.6 + 1.5 * math.sin(math.pi / 2 * i / n)) for i in range(1, n + 1)] + [B.P(q + k * 2.0, y, z + 8.1)]
    B.rohr(pts, .11, 'stange', 6 if st == 0 else 4)
    e = B.P(q + k * 2.35, y, z)
    B.N.quader(e[0] - .5, e[1] - .2, z + 7.86, e[0] + .5, e[1] + .2, z + 8.02, 'lampe')
    B.N.quader(e[0] - .55, e[1] - .24, z + 8.02, e[0] + .55, e[1] + .24, z + 8.2, 'stange', 'u')


def gg_seile(B, a, b):
    st = B.st
    n = (15.24, 20., 40.)[st]
    for s in (-1, 1):
        l = folge(a, b, n)
        B.rohr([B.P(s * SEIL, y, gg_seil(y)) for y in l], (.46, .5, .8)[st], 'rot', (8, 6, 4)[st])
        for y in mittel(a, b, 15.24):
            if abs(abs(y) - GT) < 9:
                continue
            zs, zd = gg_seil(y), B.hoch(y) - 1.
            if zs - zd < 1.2:
                continue
            if st == 0:  # zwei Paare Seile, dazu die Schelle am Hauptseil
                for d in (-.3, .3):
                    B.stab(B.P(s * (SEIL + .1), y + d, zd), B.P(s * (SEIL + .1), y + d, zs), .055, 'stange', n=3)
                    B.stab(B.P(s * (SEIL - .12), y + d, zd), B.P(s * (SEIL - .12), y + d, zs), .045, 'stange', n=3)
                e = (gg_seil(y + .5) - gg_seil(y - .5))
                B.rohr([B.P(s * SEIL, y - .5, zs - .5 * e), B.P(s * SEIL, y + .5, zs + .5 * e)], .56, 'rot', 8)
            elif st == 1:
                B.stab(B.P(s * SEIL, y, zd), B.P(s * SEIL, y, zs), .11, 'stange', n=3)
            else:
                p, q = B.P(s * SEIL, y - .17, zd), B.P(s * SEIL, y + .17, zd)
                p2, q2 = B.P(s * SEIL, y - .17, zs), B.P(s * SEIL, y + .17, zs)
                B.beid([p, q, q2, p2], 'stange', -.02)
        if st == 0:  # Handseile über dem Hauptseil
            for d in (-.42, .42):
                for p, q in zip(l, l[1:]):
                    B.stab(B.P(s * SEIL + d, p, gg_seil(p) + 1.5), B.P(s * SEIL + d, q, gg_seil(q) + 1.5), .025, 'stange', n=3)


STUFEN = [(13.4, 60.5, 4.7, 8.1), (60.5, 112., 3.8, 6.6), (112., 150., 3.4, 5.75), (150., 186., 3.0, 4.95), (186., 222.6, 2.6, 4.15)]
RIEGEL = [(107., 117.5), (146., 154.), (182., 189.), (215.5, 223.)]


def zelle(a, b, st):
    """Grundriss eines Turmbeins: ein Kreuz aus Stahlzellen, nach außen abgestuft"""
    v = [(a, .36 * b), (.80 * a, .36 * b), (.80 * a, .68 * b), (.52 * a, .68 * b), (.52 * a, b)] if st == 0 else [(a, .5 * b), (.62 * a, .5 * b), (.62 * a, b)] if st == 1 else [(a, .55 * b), (.6 * a, b)]
    return v + [(-x, y) for x, y in v[::-1]] + [(-x, -y) for x, y in v] + [(x, -y) for x, y in v[::-1]]


def ggturm(tex, aus):
    M = Mal('golden-gate-turm', tex, aus, name='Golden Gate Bridge', atlas=(2048, 1024, 512))
    gg_farben(M)
    for st in (0, 1, 2):
        B = Bruecke(M, st, 'goldengate', GT)
        N = B.N
        for s in (-1, 1):
            for i, (z0, z1, a, b) in enumerate(STUFEN):
                u = [(s * 13.5 + x, y) for x, y in zelle(a, b, st)]
                B.prisma(u, z0, z1, 'rot')
                if st == 0 and i:  # Absatz mit Kante, senkrechte Rippen auf den breiten Flächen
                    k = [(s * 13.5 + x * 1.035, y * 1.02) for x, y in zelle(a, b, 1)]
                    B.prisma(k, z1 - 1.5, z1 - .9, 'rot')
                    N.flaeche([(*p, z1 - 1.5) for p in k[::-1]], 'rot')
                    for d in (-1, 1):
                        for x in (-.26, .26):
                            for lo, hi in ((z0 + 1., z1 - 2.),):
                                N.quader(s * 13.5 + x * a - .16, min(d * b, d * (b + .14)), lo, s * 13.5 + x * a + .16, max(d * b, d * (b + .14)), hi, 'rot', 'n' if d < 0 else 's')
                        for y in (-.2, .2):
                            N.quader(min(s * 13.5 + d * a, s * 13.5 + d * (a + .13)), y * b - .16, z0 + 1., max(s * 13.5 + d * a, s * 13.5 + d * (a + .13)), y * b + .16, z1 - 2., 'rot', 'w' if d > 0 else 'e')
            # Kopf mit Sattel, darüber das Seil
            N.quader(s * 13.5 - 2.9, -4.6, 222.6, s * 13.5 + 2.9, 4.6, 224.2, 'rot')
            N.quader(s * 13.8 - 1.5, -3.4, 224.2, s * 13.8 + 1.5, 3.4, 227.3, 'rot', 'u')
            if st == 0:
                N.quader(s * 13.8 - .12, -.12, 227.3, s * 13.8 + .12, .12, 230.6, 'stange', 'u')
                N.quader(s * 13.8 - .3, -.3, 230.6, s * 13.8 + .3, .3, 231.3, 'lampe')
            # Fuß aus Beton
            N.quader(s * 13.5 - 7.4, -11.2, -9., s * 13.5 + 7.4, 11.2, 10.5, 'beton', 'u')
            N.quader(s * 13.5 - 6.2, -9.8, 10.5, s * 13.5 + 6.2, 9.8, 13.4, 'beton', 'u')
        N.quader(-6.1, -8.6, -9., 6.1, 8.6, 9., 'beton', 'uew')
        # Riegel über der Fahrbahn mit senkrechten Rippen und abgestuften Konsolen
        for (z0, z1), (_, _, a, b) in zip(RIEGEL, STUFEN[1:]):
            x, t = 13.5 - a + .1, b * .62
            N.quader(-x, -t, z0, x, t, z1, 'rot')
            h = z1 - z0
            if st == 2:
                continue
            for d in (-1, 1):
                y0, y1 = sorted((d * t, d * (t + .35)))
                o = 'n' if d < 0 else 's'
                N.quader(-x, y0, z1 - h * .14, x, y1, z1, 'rot', o)
                N.quader(-x, y0, z0, x, y1, z0 + h * .12, 'rot', o)
                m = 9 if st == 0 else 5
                for k in range(m):
                    c = (k - (m - 1) / 2) * 2 * x / (m + .6)
                    w = x / (m + .6) * .52
                    y2, y3 = sorted((d * t, d * (t + .28)))
                    N.quader(c - w, y2, z0 + h * .12, c + w, y3, z1 - h * .14, 'rot', o + 'uo')
            for s in (-1, 1):
                for w, u0, u1 in (((3.2, 0, 1.5), (2.1, 1.5, 4.2), (1.2, 4.2, 7.6)) if z0 < 110 else ((2.2, 0, 1.2), (1.2, 1.2, 3.4))):
                    x0, x1 = sorted((s * x, s * (x - w)))
                    N.quader(x0, -t * .8, z0 - u1, x1, t * .8, z0 - u0, 'rot', 'o' + ('e' if s > 0 else 'w'))
                w, u = (1.5, 1.6) if z1 < 215 else (0, 0)
                if w:
                    x0, x1 = sorted((s * x, s * (x - w)))
                    N.quader(x0, -t * .7, z1, x1, t * .7, z1 + u, 'rot', 'u' + ('e' if s > 0 else 'w'))
        # Unter der Fahrbahn: Riegel und zwei gekreuzte Felder
        for z0, z1 in ((13.4, 16.6), (35.6, 38.6), (55., 58.8)):
            for d in (-1, 1):
                N.quader(-9.2, d * 4.4 - 1.3, z0, 9.2, d * 4.4 + 1.3, z1, 'rot', 'ew')
        for z0, z1 in ((16.6, 35.6), (38.6, 55.)):
            for d in (-1, 1):
                B.stab((-9., d * 4.4, z0), (9., d * 4.4, z1), .85, 'rot', r2=.8)
                B.stab((9., d * 4.4, z0), (-9., d * 4.4, z1), .82, 'rot', r2=.78)
        gg_deck(B, GT - 16, GT + 16, innen=False)
        # Schürze um den Fuß der Beine auf dem Gehweg
        for s in (-1, 1):
            B.prisma([(s * 13.5 + x, y) for x, y in zelle(4.05, 6.9, 1)], 66.5, 69.2, 'rot')
        for a, b in ((GT - 16, GT), (GT, GT + 16)):
            for s in (-1, 1):
                B.rohr([B.P(s * SEIL, y, gg_seil(y)) for y in (a, b)], (.46, .5, .8)[st], 'rot', (8, 6, 4)[st])
        stufe(M, st, N, (.1, .6, 1.5))
    fertig(M, 'goldengate', GT, 16., ('golden-gate-turm-sued', 'Golden Gate Bridge'), sicht=14000, wikidata='Q44440', breite=22., ao=.45)


def ort(f, y, x=0.):
    """Lage eines Punktes der Achse. 110540 und 111320: so rechnet die Welt (worldgeo.ts), damit passen die Teile auf den Zentimeter aneinander"""
    F = FEST[f]
    c, s = math.cos(math.radians(F['nord'])), math.sin(math.radians(F['nord']))
    return F['lat'] + (y * c - x * s) / 110540, F['lon'] + (x * c + y * s) / (111320 * math.cos(math.radians(F['lat'])))


def fertig(M, f, y0, halb, auch=None, breite=14.5, sicht=8000, ao=.22, **meta):
    # ao klein: dünne Stäbe liegen als winzige Inseln im Atlas, volle Verschattung machte Seile und Geländer fleckig schwarz
    F = FEST[f]

    def umriss(k):
        l = [y0 - halb, y0, y0 + halb]
        p = [(lin(F['achse'], k * y) + breite, k * y) for y in l] + [(lin(F['achse'], k * y) - breite, k * y) for y in l[::-1]]
        return [[round(v, 7) for v in ort(f, y, x)[::-1]] for x, y in p]
    la, lo = ort(f, y0)
    if auch:
        a, o = ort(f, -y0)
        meta['auch'] = [{'id': auch[0], 'name': auch[1], 'lat': round(a, 7), 'lon': round(o, 7), 'nord': round(F['nord'] + 180, 3), 'grund': umriss(-1)}]
    M.fertig(round(la, 7), round(lo, 7), F['nord'], hoehe=0., grund=umriss(1), sicht=sicht, ao=ao, **meta)


def gg_teil(kennung, a, b, nochmal, tex, aus):
    M = Mal(kennung, tex, aus, name='Golden Gate Bridge', atlas=(1024, 512, 256))
    gg_farben(M)
    y0 = (a + b) / 2
    for st in (0, 1, 2):
        B = Bruecke(M, st, 'goldengate', y0)
        gg_deck(B, a, b)
        gg_seile(B, a, b)
        stufe(M, st, B.N, (.1, .4, 1.))
    fertig(M, 'goldengate', y0, (b - a) / 2, (nochmal, 'Golden Gate Bridge'), sicht=9000)


def ggmitte(tex, aus):
    gg_teil('golden-gate-mitte', 0., 312., 'golden-gate-mitte-sued', tex, aus)


def ggfeld(tex, aus):
    gg_teil('golden-gate-feld', 312., 624., 'golden-gate-feld-sued', tex, aus)


def ggseite(tex, aus):
    gg_teil('golden-gate-seite', 656., 978., 'golden-gate-seite-sued', tex, aus)


def ggfender(tex, aus):
    """Betonring um den Fuß des Südturms im Wasser"""
    M = Mal('golden-gate-fender', tex, aus, name='Golden Gate Bridge, Südpfeiler', atlas=(1024, 512, 256))
    gg_farben(M)
    for st in (0, 1, 2):
        B, n = Bruecke(M, st, 'goldengate', -GT), (48, 28, 16)[st]
        R = lambda a, b, z: [(a * math.cos(2 * math.pi * i / n), b * math.sin(2 * math.pi * i / n), z) for i in range(n)]
        ringe = [R(47., 25.5, -9.), R(46., 24.5, 3.9), R(46.6, 25.1, 3.9), R(46.6, 25.1, 4.7), R(38., 17.8, 4.7), R(38., 17.8, -9.)]
        for p, q in zip(ringe, ringe[1:]):
            for i in range(n):
                j = (i + 1) % n
                B.N.flaeche([p[i], p[j], q[j], q[i]], 'beton')
        stufe(M, st, B.N, (.1, .5, 1.))
    fertig(M, 'goldengate', -GT, 27., breite=48., sicht=5000, ao=.6)


def pylon(B, y, tief, oben=9.5, halb=5.6):
    """Betonpfeiler zu beiden Seiten der Fahrbahn, abgestuft, unter der Fahrbahn verbunden"""
    st, z = B.st, B.hoch(y)
    x0 = B.achse(y)
    for s in (-1, 1):
        for i, (d, h0, h1) in enumerate(((0., -tief, 3.2), (.55, 3.2, 6.6), (1.1, 6.6, oben))):
            p, q = sorted((s * 14.6, s * (21.6 - d * 1.6)))
            B.kasten(x0 + p, y - halb + d, z + h0, x0 + q, y + halb - d, z + h1, 'beton', 'u')
        if st == 0:  # senkrechte Rillen: vorstehende Lisenen
            for d in (-1, 1):
                for u in (15.9, 18.1, 20.2):
                    p, q = sorted((d * halb, d * (halb + .3)))
                    B.kasten(x0 + s * u - .45, y + p, z - tief, x0 + s * u + .45, y + q, z + 2.6, 'beton', 'u' + ('n' if d < 0 else 's'))
            for v in (-3.2, 0., 3.2):
                p, q = sorted((s * 21.6, s * 21.9))
                B.kasten(x0 + p, y + v - .5, z - tief, x0 + q, y + v + .5, z + 2.6, 'beton', 'u' + ('w' if s > 0 else 'e'))
    B.kasten(x0 - 14.6, y - halb + 1.2, z - tief, x0 + 14.6, y + halb - 1.2, z - 9.3, 'beton', 'uew')


def bock(B, y, fuss):
    """Stahlgerüst unter der Vorlandbrücke: vier Beine, Riegel, Kreuze"""
    st, z = B.st, B.hoch(y) - 8.7
    if z - fuss < 3:
        return
    d = 4.6
    b = lambda q, v, h: B.P(q * (1 + .10 * (z - h) / 12), y + v * d, h)
    for q in (-10.5, 10.5):
        for v in (-1, 1):
            B.stab(b(q, v, fuss), b(q, v, z), .5, 'rot')
    n = max(1, round((z - fuss) / 14))
    for i in range(n + 1):
        h = fuss + (z - fuss) * i / n
        for v in (-1, 1):
            B.stab(b(-10.5, v, h), b(10.5, v, h), .3, 'rot')
        for q in (-10.5, 10.5):
            B.stab(b(q, -1, h), b(q, 1, h), .3, 'rot')
        if i and st < 2:
            u = fuss + (z - fuss) * (i - 1) / n
            for v in (-1, 1):
                B.stab(b(-10.5, v, u), b(10.5, v, h), .24, 'rot')
                B.stab(b(10.5, v, u), b(-10.5, v, h), .22, 'rot')
            for q in (-10.5, 10.5):
                B.stab(b(q, -1, u), b(q, 1, h), .22, 'rot')


def ggsued(tex, aus):
    """Zwei Betonpylone, dazwischen der Stahlbogen über Fort Point, danach die gekrümmte Vorlandbrücke auf Stahlgerüsten"""
    M = Mal('golden-gate-fortpoint', tex, aus, name='Golden Gate Bridge, Bogen am Fort Point', atlas=(2048, 1024, 512))
    gg_farben(M)
    a, b, y0 = -1306., -978., -1100.
    S1, S2 = -983., -1086.
    for st in (0, 1, 2):
        B = Bruecke(M, st, 'goldengate', y0)
        gg_deck(B, a, b)
        for y in (S1, S2):
            pylon(B, y, 64.)
        # Bogen aus Fachwerk, Pfeil 34 m, Ständer bis zum Träger der Fahrbahn
        m, h, n = (S1 + S2) / 2, (S1 - S2) / 2 - 5.6, (12, 10, 6)[st]
        oben = B.hoch(m) - 10.4
        bogen = lambda u, d: (m + u * h, oben - 34. * u * u - d * (1 + .5 * u * u))
        for q in (-11.5, 11.5):
            l = [2 * i / n - 1 for i in range(n + 1)]
            for d in (0., 4.2):
                for u, v in zip(l, l[1:]):
                    (p, z0), (r, z1) = bogen(u, d), bogen(v, d)
                    B.stab(B.P(q, p, z0), B.P(q, r, z1), .45, 'rot')
            for i, u in enumerate(l):
                (p, z0), (r, z1) = bogen(u, 0.), bogen(u, 4.2)
                B.stab(B.P(q, p, z1), B.P(q, p, z0), .25, 'rot')
                B.stab(B.P(q, p, z0), B.P(q, p, B.hoch(p) - 8.7), .32, 'rot')
                if i < n and st < 2:
                    w = l[i + 1]
                    (p2, z2) = bogen(w, 0.)
                    B.stab(B.P(q, p, z1), B.P(q, p2, z2), .22, 'rot')
        if st < 2:
            for u in l:
                (p, z0) = bogen(u, 0.)
                B.stab(B.P(-11.5, p, z0), B.P(11.5, p, z0), .28, 'rot')
        B.kasten(-15., -1113., -4., 15., -1091., 38., 'beton', 'u')
        for y, f in ((-1134., 2.), (-1172., 4.), (-1210., 12.), (-1246., 24.)):
            bock(B, y, f)
        stufe(M, st, B.N, (.1, .5, 1.2))
    fertig(M, 'goldengate', y0, 122., breite=23., sicht=9000)


def ggnord(tex, aus):
    """Nordufer: Pylon, Ankerblock und Vorlandbrücke"""
    M = Mal('golden-gate-nord', tex, aus, name='Golden Gate Bridge, Nordufer', atlas=(1024, 1024, 512))
    gg_farben(M)
    a, b, y0 = 978., 1400., 1180.
    for st in (0, 1, 2):
        B = Bruecke(M, st, 'goldengate', y0)
        gg_deck(B, a, b)
        pylon(B, 983., 40.)
        pylon(B, 1093., 50., 6.)
        B.kasten(-15.5, 989., 20., 15.5, 1087., 49.2, 'beton', 'u')
        for y, f in ((1136., 14.), (1180., 12.), (1224., 14.), (1268., 20.), (1312., 30.)):
            bock(B, y, f)
        stufe(M, st, B.N, (.1, .5, 1.2))
    fertig(M, 'goldengate', y0, 200., breite=23., sicht=8000)


# ---------------------------------------------------------------- Brooklyn Bridge ----------------------------------------------------------------
BT, BA = 243., 527.                                              # Türme, Ankerblöcke
SI, SA = 3.05, 13.25                                             # innere und äußere Seile neben der Mitte
STEG = FEST['brooklynsteg']


def bb_seil(y):
    y = abs(y)
    if y <= BT:
        return 45.3 + 37.4 * (y / BT) ** 2
    t = (y - BT) / (BA - BT)
    return 82.7 + (26.8 - 82.7) * t - 4 * 11.5 * t * (1 - t)


def bb_farben(M):
    lack = dict(einfarbig=True, patina=0, dreck=(.09, .07, .05), schmutz=.35, var=.09, streifen=.25, kante=0)
    tan = (1.24, 1., 1.12)  # das Blau gleicht den Farbstich von Paint001 aus
    M.foto('stahl', 'Paint001', 2.2, hell=.40, farbe=tan, dichte=.5, **lack)
    M.farbton('stange', (.40, .335, .265), rau=.6, schmutz=.25, var=.06, streifen=.12, kante=0, dichte=.25)
    M.farbton('seil', (.47, .445, .40), rau=.6, schmutz=.3, var=.06, streifen=.15, kante=0, dichte=.4)
    M.farbton('draht', (.27, .245, .215), rau=.6, schmutz=.2, var=.06, streifen=.1, kante=0, dichte=.2)
    M.foto('granit', 'white_sandstone_blocks_02', 5.2, einfarbig=True, hell=.52, farbe=(1.13, 1., .80), schmutz=.5, var=.16, streifen=.55, kante=.02, dreck=(.13, .115, .095))
    M.foto('kalk', 'white_sandstone_blocks_02', 5.2, einfarbig=True, hell=.43, farbe=(1.14, 1., .79), schmutz=.55, var=.16, streifen=.6, kante=.02, dreck=(.10, .09, .075))
    M.foto('sims', 'concrete_wall_004', 4., einfarbig=True, hell=.46, farbe=(1.12, 1., .81), schmutz=.5, var=.1, streifen=.5, kante=.02, dreck=(.10, .09, .075))
    M.farbton('platte', (.17, .165, .16), rau=.9, schmutz=.2, var=.05, streifen=0, kante=0, dichte=.1)
    flaggenfarben(M)
    M.farbton('lampe', (.80, .78, .68), rau=.4, schmutz=.1, var=.05, streifen=0, kante=0, dichte=.4)
    M.foto('netz', 'Paint001', 1., gitter=(1, .22, .035, .055), hell=.34, farbe=tan, dichte=.1, **lack)
    M.foto('fachgitter', 'Paint001', 1., gitter=(1, .9, .075, .08), hell=.32, farbe=tan, dichte=.1, **lack)


def bb_deck(B, a, b):
    st = B.st
    steg, srand = (lambda y: lin(STEG['hoch'], y)), (lambda y: lin(STEG['rand'], y))
    grob = folge(a, b, 27.)
    for p, q in zip(grob, grob[1:]):
        zp, zq = B.hoch(p) - .5, B.hoch(q) - .5
        B.N.flaeche([B.P(-12.8, p, zp), B.P(12.8, p, zp), B.P(12.8, q, zq), B.P(-12.8, q, zq)], 'platte')
        B.N.flaeche([B.P(-12.8, q, zq - .3), B.P(12.8, q, zq - .3), B.P(12.8, p, zp - .3), B.P(-12.8, p, zp - .3)], 'stahl')
        for s in (-1, 1):
            f = [B.P(s * 12.8, p, zp - .3), B.P(s * 12.8, q, zq - .3), B.P(s * 12.8, q, zq), B.P(s * 12.8, p, zp)]
            B.N.flaeche(f if s > 0 else f[::-1], 'stahl')
        sp, sq = steg(p) - .22, steg(q) - .22
        B.N.flaeche([B.P(-2.4, p, sp), B.P(2.4, p, sp), B.P(2.4, q, sq), B.P(-2.4, q, sq)], 'platte')
    U, O = -.9, 4.9                                               # Unter- und Obergurt der Fachwerke über der Fahrbahn
    for x in (-SA + .1, -SI - .25, SI + .25, SA - .1):
        if st == 2 and abs(x) < 5:
            continue
        for p, q in zip(grob, grob[1:]):
            zp, zq = B.hoch(p), B.hoch(q)
            if st:
                B.band(B.P(x, p, zp + U), B.P(x, q, zq + U), B.P(x, p, zp + O), B.P(x, q, zq + O), 'fachgitter', O - U)
            if st < 2:
                B.stab(B.P(x, p, zp + O), B.P(x, q, zq + O), .2, 'stahl', r2=.24)
                B.stab(B.P(x, p, zp + U), B.P(x, q, zq + U), .2, 'stahl', r2=.28)
        if st == 0:
            l = folge(a, b, 4.6)
            for i, (p, q) in enumerate(zip(l, l[1:])):
                zp, zq = B.hoch(p), B.hoch(q)
                B.stab(B.P(x, p, zp + U), B.P(x, p, zp + O), .1, 'stange')
                B.stab(B.P(x, p, zp + U), B.P(x, q, zq + O), .075, 'stange')
                B.stab(B.P(x, p, zp + O), B.P(x, q, zq + U), .06, 'stange', n=3)
    # Querträger unter der Fahrbahn und darüber zwischen den Fachwerken
    for y in folge(a, b, (4.6, 9.2, 54.)[st])[:-1]:
        if st == 2:
            break
        z = B.hoch(y)
        B.stab(B.P(-13., y, z - 1.5), B.P(13., y, z - 1.5), .16, 'stahl', r2=.55)
        for s in (-1, 1):
            e = [B.P(s * 3.2, y, z + 4.55), B.P(s * 13.1, y, z + 4.55)]
            B.stab(*(e if s > 0 else e[::-1]), .13, 'stahl', r2=.2)
    if st == 2:
        for s in (-1, 1):
            for p, q in zip(grob, grob[1:]):
                f = [B.P(s * 13.2, p, B.hoch(p) - 1.9), B.P(s * 13.2, q, B.hoch(q) - 1.9), B.P(s * 13.2, q, B.hoch(q) + .1), B.P(s * 13.2, p, B.hoch(p) + .1)]
                B.N.flaeche(f if s > 0 else f[::-1], 'stahl')
        return
    # Geländer des Stegs, Laternen
    weg = sorted(set(folge(a, b, 13.5) + [y for y, _ in STEG['rand'] if a < y < b]))
    for s in (-1, 1):
        q = lambda y: s * (srand(y) - .08)
        for p, r in zip(weg, weg[1:]):
            B.band(B.P(q(p), p, steg(p) + .08), B.P(q(r), r, steg(r) + .08), B.P(q(p), p, steg(p) + 1.16), B.P(q(r), r, steg(r) + 1.16), 'netz', 1.08)
            B.stab(B.P(q(p), p, steg(p) + 1.19), B.P(q(r), r, steg(r) + 1.19), .055, 'stahl')
        for y in mittel(a, b, 2.3 if st == 0 else 4.6):
            c = B.P(q(y), y, steg(y))
            B.N.quader(c[0] - .035, c[1] - .05, c[2] - .3, c[0] + .035, c[1] + .05, c[2] + 1.17, 'stange', 'uo')
        for y in mittel(a, b, 55.2):
            v = y + (0 if s > 0 else 27.6)
            if a < v < b - 1 and abs(abs(v) - BT) > 14:
                bb_laterne(B, s * (srand(v) + .22), v, steg(v))


def bb_laterne(B, q, y, z):
    st = B.st
    c = B.P(q, y, z)
    N, m, n = B.N, c[:2], 8 if st == 0 else 5
    N.dreh([(.24, z - 1.), (.24, z + .35), (.17, z + .5), (.15, z + 1.25), (.08, z + 1.4), (.06, z + 3.1), (.12, z + 3.2)] if st == 0 else [(.2, z - 1.), (.17, z + 1.2), (.07, z + 1.4), (.07, z + 3.2)], 'stange', n, m, zu=False)
    N.dreh([(.10, z + 3.2), (.21, z + 3.35), (.23, z + 3.85)], 'lampe', n, m, zu=False)
    N.dreh([(.40, z + 3.82), (.30, z + 4.05), (.13, z + 4.2), (.12, z + 4.4), (0., z + 4.6)], 'stange', n, m, zu=False)
    if st == 0:
        N.flaeche([(m[0] + .4 * math.cos(-2 * math.pi * i / n), m[1] + .4 * math.sin(-2 * math.pi * i / n), z + 3.82) for i in range(n)], 'stange')


def bb_seile(B, a, b):
    """Vier Hauptseile, senkrechte Hänger und die schrägen Seile, die vom Turm aus fächern"""
    st = B.st
    l = folge(a, b, (13.5, 20.25, 40.5)[st])
    for x in (-SA, -SI, SI, SA):
        B.rohr([B.P(x, y, bb_seil(y)) for y in l], (.21, .23, .42)[st], 'seil', (8, 5, 4)[st])
        unten = lambda y: B.hoch(y) - .6
        for y in mittel(a, b, (2.3, 4.6, 9.2)[st]):
            if abs(abs(y) - BT) < 8.5 or bb_seil(y) - unten(y) < 1.:
                continue
            if st == 0:
                B.stab(B.P(x, y, unten(y)), B.P(x, y, bb_seil(y)), .035, 'draht', n=3)
                if round((y / 2.3 - .5)) % 2 == 0:
                    e = bb_seil(y + .2) - bb_seil(y - .2)
                    B.rohr([B.P(x, y - .16, bb_seil(y) - .4 * e), B.P(x, y + .16, bb_seil(y) + .4 * e)], .26, 'seil', 6)
            else:
                r = (.05, .05, .09)[st]
                p = [B.P(x, y - r, unten(y)), B.P(x, y + r, unten(y)), B.P(x, y + r, bb_seil(y)), B.P(x, y - r, bb_seil(y))]
                B.beid(p, 'draht', -.02)
        # Fächer: vom Kopf des Turms zu Punkten alle 4,6 m, bis 122 m weit
        for t in (-BT, BT):
            for k in range(3, 27, (1, 2, 3)[st]):
                for r in (-1, 1):
                    e = t + r * (k * 4.6 + 1.2)
                    if abs(e) > BA - 6:
                        continue
                    s, w = t + r * 7.4, (.03, .045, .08)[st]
                    z1 = lambda y: 81.6 + (unten(e) - 81.6) * (y - s) / (e - s)
                    p, q = max(a, min(s, e)), min(b, max(s, e))
                    if q - p < .5:
                        continue
                    if st == 0:
                        B.stab(B.P(x + .12, p, z1(p)), B.P(x + .12, q, z1(q)), w, 'draht', n=3)
                    else:
                        f = [B.P(x, p, z1(p) - w), B.P(x, q, z1(q) - w), B.P(x, q, z1(q) + w), B.P(x, p, z1(p) + w)]
                        B.beid(f, 'draht', -.02)


def spitz(st):
    """Umriss des halben Spitzbogens: (Abstand von der Mitte, Höhe über dem Kämpfer). Weite 10,3 m, Stich 14,2 m"""
    w, h, n = 5.15, 14.2, (9, 6, 3)[st]
    R = (w * w + h * h) / (2 * w)                                  # Mittelpunkt auf Kämpferhöhe
    e = math.asin(h / R)
    return [(w - R * (1 - math.cos(e * i / n)), R * math.sin(e * i / n)) for i in range(n + 1)]


def bbturm(tex, aus):
    """Turm aus Granit und Kalkstein: drei Pfeiler mit Vorlagen, zwei Spitzbögen, kräftiges Gesims"""
    M = Mal('brooklyn-bridge', tex, aus, name='Brooklyn Bridge', atlas=(2048, 1024, 512))
    bb_farben(M)
    K, T0 = 56.6, 34.2                                            # Kämpfer der Bögen; Absatz auf Höhe der Fahrbahn
    for st in (0, 1, 2):
        B = Bruecke(M, st, 'brooklyn', BT)
        N, s0 = B.N, spitz(st)
        d0, d1 = 5.6, 5.3                                         # halbe Tiefe der Wand unten und oben
        OB = 76.2                                                 # Unterkante des Gesimses
        tief = lambda z: d0 + (d1 - d0) * (z - T0) / (OB - T0)
        # Wand mit den beiden Öffnungen: Streifen neben und über den Bögen, vorn und hinten
        for v in (-1, 1):
            Q = lambda pts, mat='granit': N.flaeche([(x, v * tief(z), z) for x, z in (pts if v < 0 else pts[::-1])], mat)
            for x0, x1 in ((-19.6, -12.75), (-2.45, 2.45), (12.75, 19.6)):
                Q([(x0, T0), (x1, T0), (x1, K), (x0, K)])
            for m in (-7.6, 7.6):
                au = m + 7.6 * (1 if m > 0 else -1)
                li, re = (min(0., au), max(0., au))               # die Hälfte der Wand von der Mitte bis 15,2
                L = [(m - x, K + z) for x, z in s0]
                R_ = [(m + x, K + z) for x, z in s0]
                ze = K + s0[-1][1]
                for (p, q) in zip(L, L[1:]):
                    Q([(li, p[1]), p, q, (li, q[1])])
                for (p, q) in zip(R_, R_[1:]):
                    Q([p, (re, p[1]), (re, q[1]), q])
                Q([(li, ze), (re, ze), (re, OB), (li, OB)])
                if st < 2:  # Bogensteine: vorstehender Ring
                    for l, k in ((L, -1), (R_, 1)):
                        for (p, q) in zip([(l[0][0], K - 1.2)] + l, l):
                            w = 1.05
                            po, qo = (p[0] + k * w, p[1] + (.35 if p[1] > K else 0)), (q[0] + k * w * (1 if q[1] < ze - .1 else .2), q[1] + (.35 if q[1] < ze - .1 else 1.5))
                            f = [(x, v * (tief(z) + .22), z) for x, z in (p, po, qo, q)]
                            N.flaeche(f if (k * v < 0) else f[::-1], 'kalk')
                            g = [(*[po[0], v * (tief(po[1]) + .22)], po[1]), (po[0], v * tief(po[1]), po[1]), (qo[0], v * tief(qo[1]), qo[1]), (qo[0], v * (tief(qo[1]) + .22), qo[1])]
                            N.flaeche(g if (k * v < 0) else g[::-1], 'kalk')
            for x0, x1 in ((-19.6, -15.2), (15.2, 19.6)):
                Q([(x0, K), (x1, K), (x1, OB), (x0, OB)])
        # Laibungen der Öffnungen
        for m in (-7.6, 7.6):
            for k in (-1, 1):
                l = [(m + k * 5.15, T0)] + [(m + k * x, K + z) for x, z in s0]
                for p, q in zip(l, l[1:]):
                    f = [(p[0], -tief(p[1]), p[1]), (p[0], tief(p[1]), p[1]), (q[0], tief(q[1]), q[1]), (q[0], -tief(q[1]), q[1])]
                    N.flaeche(f if k < 0 else f[::-1], 'kalk')
        # Schmalseiten und die Vorlagen: außen breit, in der Mitte schmal, unten tiefer als oben
        for s in (-1, 1):
            f = [(s * 19.6, -tief(T0), T0), (s * 19.6, tief(T0), T0), (s * 19.6, tief(OB), OB), (s * 19.6, -tief(OB), OB)]
            N.flaeche(f if s > 0 else f[::-1], 'granit')
        for x0, x1, t in ((-19.0, -14.0, 2.3), (-2.05, 2.05, 2.3), (14.0, 19.0, 2.3)):
            for v in (-1, 1):
                for (z0, z1, e) in ((T0, 57.5, t), (57.5, 71.2, t * .78), (71.2, OB, t * .62)):
                    y0, y1 = sorted((v * 4.9, v * (5.6 + e)))
                    N.quader(x0, y0, z0, x1, y1, z1, 'granit', 'u' + ('n' if v < 0 else 's'))
        for s in (-1, 1):
            for (z0, z1, e) in ((T0, 57.5, 1.4), (57.5, OB, 1.0)):
                x0, x1 = sorted((s * 19.3, s * (19.6 + e)))
                N.quader(x0, -3.1, z0, x1, 3.1, z1, 'granit', 'u' + ('w' if s > 0 else 'e'))
        # Gurt und Gesims: Stufen nach außen, darüber die Attika
        for z0, z1, e, mat in ((71.6, 72.5, .35, 'sims'), (OB, 77.4, .7, 'sims'), (77.4, 80.6, .2, 'granit'), (80.6, 81.6, .9, 'sims'), (81.6, 82.8, 1.5, 'sims'), (82.8, 84.3, .8, 'granit')) if st < 2 else ((OB, 80.6, .4, 'granit'), (80.6, 84.3, 1.3, 'sims')):
            if z0 < OB and st:
                continue
            zu = z0 < OB
            N.quader(-19.9 - e, -(5.4 + e), z0, 19.9 + e, 5.4 + e, z1, mat)
            if zu:
                continue
            for x0, x1 in ((-19.0, -14.0), (-2.05, 2.05), (14.0, 19.0)):
                N.quader(x0 - e, -(7.0 + e), z0, x1 + e, 7.0 + e, z1, mat)
        if st == 0:  # Zahnschnitt unter dem Gesims
            for i in range(29):
                x = (i - 14) * 1.36
                for v in (-1, 1):
                    y0, y1 = sorted((v * 5.5, v * 6.4))
                    N.quader(x - .32, y0, 79.6, x + .32, y1, 80.6, 'sims', 'o' + ('n' if v < 0 else 's'))
        # Sockel bis unter das Wasser: Absatz auf Höhe der Fahrbahn, Rücksprünge zwischen den Vorlagen
        for z0, z1, e in ((31.6, T0, .9), (30.4, 31.6, .45)):
            N.quader(-21.2 - e, -(6.2 + e), z0, 21.2 + e, 6.2 + e, z1, 'sims')
            for x0, x1 in ((-20.2, -13.2), (-3.2, 3.2), (13.2, 20.2)):
                N.quader(x0 - e * .5, -(8.6 + e), z0, x1 + e * .5, 8.6 + e, z1, 'sims')
        r = lambda x0, x1, y: [(x0, -y), (x1, -y), (x1, y), (x0, y)]
        B.prisma(r(-22.4, 22.4, 7.2), -7., 30.4, 'granit', r(-21.2, 21.2, 6.2), False)
        for x0, x1 in ((-21.2, -12.4), (-4.1, 4.1), (12.4, 21.2)):
            B.prisma(r(x0, x1, 9.8), -7., 30.4, 'granit', r(x0 + 1, x1 - 1, 8.6), False)
        N.quader(-23.6, -10.9, -7., 23.6, 10.9, 3.4, 'kalk', 'u')
        # Sättel und Seilstücke auf dem Turm, Fahnenmast
        for x in (-SA, -SI, SI, SA):
            for v in (-1, 1):
                B.rohr([(x, v * 16., bb_seil(BT + v * 16.)), (x, v * 7., bb_seil(BT + v * 7.) + .1), (x, 0., 82.95)][::v], (.21, .23, .42)[st], 'seil', (8, 5, 4)[st])
        if st < 2:
            N.dreh([(.12, 84.3), (.05, 93.5)], 'stange', 6 if st == 0 else 4, (0., 0.))
            fahne(N, .05, 0., 90.6, 3.4, 1.9, 20., st == 0)
        bb_deck(B, BT - 16., BT + 16.)
        stufe(M, st, N, (.1, .6, 1.5))
    # Neben der Promenade laufen auf beiden Seiten die Auffahrten: die Karte führt sie als Gebäude von 12 bis 15 m Höhe, Häuser gehören dort nicht hin
    frei = [[[round(v, 7) for v in ort('brooklyn', y, x)[::-1]] for x, y in ((-19., a), (19., a), (19., b), (-19., b))] for a, b in ((-800., -520.), (520., 900.))]
    fertig(M, 'brooklyn', BT, 11., ('brooklyn-bridge-ost', 'Brooklyn Bridge'), sicht=9000, wikidata='Q125006', breite=24., ao=.6, weg=frei)


def bb_teil(kennung, a, b, nochmal, tex, aus, anker=False):
    M = Mal(kennung, tex, aus, name='Brooklyn Bridge', atlas=(1024, 512, 256))
    bb_farben(M)
    y0 = (a + b) / 2
    for st in (0, 1, 2):
        B = Bruecke(M, st, 'brooklyn', y0)
        bb_deck(B, a, b)
        bb_seile(B, a, b)
        if anker:  # Ankerblock aus Granit unter der Fahrbahn, mit Gesims
            z = B.hoch(502.)
            B.kasten(-18., 484., -4., 18., 526.5, z - 3.4, 'granit', 'u')
            B.kasten(-18.7, 483.4, z - 3.4, 18.7, 526.9, z - 2.3, 'sims')
            for y in (380., 432.):  # steinerne Zwischenpfeiler des Seitenfelds
                B.kasten(-14.5, y - 1.9, -4., 14.5, y + 1.9, B.hoch(y) - 2.1, 'granit', 'u')
        stufe(M, st, B.N, (.08, .4, 1.))
    fertig(M, 'brooklyn', y0, (b - a) / 2, (nochmal, 'Brooklyn Bridge'), sicht=6000, breite=13.5)


def bbmitte(tex, aus):
    bb_teil('brooklyn-bridge-mitte', 0., 227., 'brooklyn-bridge-mitte-ost', tex, aus)


def bbseite(tex, aus):
    bb_teil('brooklyn-bridge-seite', 259., 526., 'brooklyn-bridge-seite-ost', tex, aus, True)


if __name__ == '__main__':
    a = argumente()
    for f in (a[2] if len(a) > 2 else 'ggturm,ggmitte,ggfeld,ggseite,ggfender,ggsued,ggnord,bbturm,bbmitte,bbseite').split(','):
        globals()[f](a[0], a[1])
