# Bautypen Kirchen der Regionen: kirche_zwiebel (Bayern, Österreich), kirche_campanile (Italien), kirche_orthodox (Griechenland, Balkan, Türkei),
# kirche_romanisch (Rheinland, Frankreich, Pyrenäen), kapelle (Feld- und Bergkapelle). Die gotische Kathedrale steht in typ_kathedrale.py.
# Achsen wie bei typ_kirche_spitzturm: x quer, y längs (Eingang im Westen = -y, Chor im Osten = +y), z oben, Boden z 0.
# Aufruf: blender -b --factory-startup -P typ_kirchen.py -- <Texturensammlung> <Ausgabeordner> [Namen ...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente  # noqa: E402

UNTEN, R90 = -1.6, math.pi / 2  # so tief reichen Wände und Sockel in den Boden (Hang)


class Bau:
    """Eine Detailstufe einer Kirche: Wände mit Sockel, umlaufende Profile, Dächer mit Untersicht, Bogenfriese, Zwiebeln, Uhr. st: 0 nah, 1 mittel, 2 fern"""

    def __init__(self, M, name, st, sockel='stein', hoch=.7):
        self.M, self.N, self.st, self.sockel, self.hoch = M, M.netz(name), st, sockel, hoch
        self.fein, self.auf = (6, 3, 2)[st], st < 2

    def grob(self, ls):
        """Kleinteile nur ganz nah, in der mittleren Stufe sind sie gebacken, fern ist die Wand geschlossen"""
        return [] if not self.auf else [dict(l) for l in ls] if self.st == 0 else [{k: v for k, v in l.items() if k not in ('masswerk', 'lamellen', 'gewaende', 'sprosse', 'eisen', 'speichen', 'fein')} for l in ls]

    def wand(self, a, b, z1, mat, ls=(), z0=None, sockel=True, tief=.38, lai='stein', ecke=.06, stufen=False, **kw):
        """Wand a -> b, außen rechts der Laufrichtung. z0 None: vom Boden, mit vorstehendem Steinsockel, der Türen ausspart. stufen: vor jeder Tür ein Podest und eine Stufe"""
        N, boden = self.N, z0 is None
        plan = self.M.plan((b[1] - a[1], a[0] - b[0], 0.))
        tueren = [l for l in ls if l['z'] < self.hoch]
        unten = z0 if not boden else UNTEN if (tueren or not sockel) else self.hoch
        N.wand(a, b, unten, z1, mat, self.grob(ls), tiefe=tief, laibung=lai, plan=plan, fein=self.fein, **kw)
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if boden and sockel:
            u, stuecke = -ecke, []
            for l in sorted(tueren, key=lambda l: l['u']):
                w = l['b'] / 2 + (l.get('rahmen', .3) if l.get('gewaende') else 0)
                stuecke.append((u, l['u'] - w))
                u = l['u'] + w
            for u0, u1 in stuecke + [(u, L + ecke)]:
                self.kasten(a, b, u0, u1, UNTEN, self.hoch, 0., .07, self.sockel, ohne='u' + ('' if tueren else 'lr'), fase=.06)
        for l in tueren if boden and stufen and self.st < 2 else ():  # Antritt vor jeder Tür: Podest auf Schwellenhöhe, davor eine Stufe; beide reichen in den Boden, am Hang kommen sie weiter heraus
            w = l['b'] / 2 + (l.get('rahmen', .3) if l.get('gewaende') else 0) + .22
            self.kasten(a, b, l['u'] - w, l['u'] + w, UNTEN, l['z'], 0., .9, self.sockel, ohne='u')
            self.kasten(a, b, l['u'] - w - .3, l['u'] + w + .3, UNTEN, l['z'] - .16, 0., 1.25, self.sockel, ohne='u')
        for l in ls if self.st == 0 else ():  # Fensterbank steht vor
            if l.get('gewaende') and l.get('fuell') == 'glas' and l.get('bogen') != 'kreis':
                w = l['b'] / 2 + .2
                self.kasten(a, b, l['u'] - w, l['u'] + w, l['z'] - .16, l['z'], 0., .2, l['gewaende'])
        return L

    def lage(self, a, b):
        """P(u, z, v): Punkt auf der Wand a -> b, u entlang, v nach außen"""
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        dx, dy = (b[0] - a[0]) / l, (b[1] - a[1]) / l
        return lambda u, z, v=0.: (a[0] + dx * u + dy * v, a[1] + dy * u - dx * v, z)

    def kasten(self, a, b, u0, u1, z0, z1, v0, v1, mat, ohne='', fase=0.):
        """Leiste oder Platte vor der Wand a -> b; ohne: o oben, u unten, l links, r rechts. fase: Oberseite läuft schräg zur Wand hoch"""
        if u1 - u0 < 1e-3:
            return
        P, f = self.lage(a, b), self.N.flaeche
        f([P(u0, z0, v1), P(u1, z0, v1), P(u1, z1, v1), P(u0, z1, v1)], mat)
        if 'l' not in ohne:
            f([P(u0, z0, v0), P(u0, z0, v1), P(u0, z1, v1), P(u0, z1 + fase, v0)], mat)
        if 'r' not in ohne:
            f([P(u1, z0, v1), P(u1, z0, v0), P(u1, z1 + fase, v0), P(u1, z1, v1)], mat)
        if 'o' not in ohne:
            f([P(u0, z1, v1), P(u1, z1, v1), P(u1, z1 + fase, v0), P(u0, z1 + fase, v0)], mat)
        if 'u' not in ohne:
            f([P(u0, z0, v0), P(u1, z0, v0), P(u1, z0, v1), P(u0, z0, v1)], mat)

    def profil(self, ring, prof, mat, zu=True):
        """Gesims an einem Linienzug (gegen den Uhrzeigersinn, außen rechts). prof: [(vor, Höhe), ...] von unten nach oben, Ecken auf Gehrung"""
        n, nr, ver = len(ring), [], []
        for i in range(n if zu else n - 1):
            (ax, ay), (bx, by) = ring[i], ring[(i + 1) % n]
            l = math.hypot(bx - ax, by - ay)
            nr.append(((by - ay) / l, (ax - bx) / l))
        for i in range(n):
            a, b = nr[i - 1] if zu or i else nr[0], nr[i] if i < len(nr) else nr[-1]
            q = 1 / max(.35, 1 + a[0] * b[0] + a[1] * b[1])
            ver.append(((a[0] + b[0]) * q, (a[1] + b[1]) * q))
        P = lambda i, v, z: (ring[i][0] + ver[i][0] * v, ring[i][1] + ver[i][1] * v, z)
        for i in range(len(nr)):
            j = (i + 1) % n
            for (va, za), (vb, zb) in zip(prof, prof[1:]):
                self.N.flaeche([P(i, va, za), P(j, va, za), P(j, vb, zb), P(i, vb, zb)], mat)
        if not zu:
            self.N.flaeche([P(0, v, z) for v, z in prof], mat)
            self.N.flaeche([P(n - 1, v, z) for v, z in reversed(prof)], mat)

    def gesims(self, ring, z, mat='stein', v=.16, h=.4, zu=True):
        """Übliches Gurt- oder Traufgesims, in der mittleren Stufe einfacher, fern keines"""
        if self.st == 0:
            self.profil(ring, [(0, z - h * .35), (v * .45, z - h * .1), (v * .45, z + h * .2), (v, z + h * .6), (v, z + h * .85), (0, z + h)], mat, zu)
        elif self.st == 1:
            self.profil(ring, [(0, z - h * .3), (v, z + h * .6), (v, z + h * .85), (0, z + h)], mat, zu)

    def dach(self, pkt, frei=(), mat='dach', unter='unter', d=.16):
        """Dachfläche als Platte mit Untersicht und Stirn an den freien Kanten (Kante i von pkt[i] nach pkt[i + 1])"""
        self.N.schraeg(pkt, mat)
        if self.st == 2:
            return
        u = [(x, y, z - d) for x, y, z in pkt]
        self.N.flaeche(u[::-1], unter)
        for i in frei:
            j = (i + 1) % len(pkt)
            self.N.flaeche([u[i], u[j], pkt[j], pkt[i]], unter)

    def sattel(self, b, y0, y1, tr, fi, ue=.45, og=.25, mat='dach', unter='unter', x=0., first='first'):
        """Satteldach über der halben Breite b von y0 bis y1; ue: Überstand der Traufe, og: am Ortgang. Firstziegel obenauf"""
        dz = (fi - tr) / b * ue
        for s in (-1, 1):
            p = [(x + s * (b + ue), y0 - og, tr - dz), (x + s * (b + ue), y1 + og, tr - dz), (x, y1 + og, fi + .05), (x, y0 - og, fi + .05)]
            self.dach(p if s > 0 else p[::-1], (0, 1, 3) if s > 0 else (1, 2, 3), mat, unter)
        if self.st == 0 and first:
            self.first((x, y0 - og - .02, fi + .05), (x, y1 + og + .02, fi + .05), first)

    def first(self, a, b, mat='first', r=.16):
        """Halbrunder Firstziegel von a nach b"""
        l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        qx, qy = (b[1] - a[1]) / l * r, -(b[0] - a[0]) / l * r
        k = [(1.35, -.10), (.75, .10), (0., .16), (-.75, .10), (-1.35, -.10)]
        P = lambda p, u, h: (p[0] + qx * u, p[1] + qy * u, p[2] + h)
        for (u0, h0), (u1, h1) in zip(k, k[1:]):
            self.N.flaeche([P(a, u0, h0), P(b, u0, h0), P(b, u1, h1), P(a, u1, h1)], mat)
        self.N.flaeche([P(a, u, h) for u, h in k], mat)
        self.N.flaeche([P(b, u, h) for u, h in reversed(k)], mat)
        self.N.flaeche([P(a, *k[-1]), P(b, *k[-1]), P(b, *k[0]), P(a, *k[0])], mat)  # unten zu: vom Boden schaut man unter den First

    def bogenfries(self, a, b, u0, u1, z, mat, w=.62, v=.1, steig=0.):
        """Rundbogenfries: vorstehende Platte mit kleinen Bögen; z Unterkante der Konsolen bei u0, steig: Anstieg je Meter (am Giebel)"""
        if self.st:
            return
        P, n = self.lage(a, b), max(1, round((u1 - u0) / w))
        w = (u1 - u0) / n
        r, zi = w * .36, lambda u: z + steig * (u - u0)
        for i in range(n):
            c = u0 + (i + .5) * w
            zb, zs = zi(c), zi(c) + w * .22
            bog = [(c - r * math.cos(math.pi * k / 3), zs + r * math.sin(math.pi * k / 3)) for k in range(4)]
            um = [(c - w / 2, zb), (c - r, zb)] + bog + [(c + r, zb), (c + w / 2, zb), (c + w / 2, zi(c + w / 2) + w * .8), (c - w / 2, zi(c - w / 2) + w * .8)]
            self.N.flaeche([P(u, h, v) for u, h in um], mat)
        o = lambda u: zi(u) + w * .8
        self.N.flaeche([P(u0, o(u0), v), P(u1, o(u1), v), P(u1, o(u1) + v * .6, 0), P(u0, o(u0) + v * .6, 0)], mat)
        for u, k in ((u0, 1), (u1, -1)):
            self.N.flaeche([P(u, o(u) - w * .8, 0), P(u, o(u) - w * .8, v), P(u, o(u), v), P(u, o(u) + v * .6, 0)][::k], mat)

    def eck(self, prof, mat, mitte, n=8, zu=False):
        """Körper mit n Seiten, eine davon genau nach Süden (-y); prof: [(halbe Breite über die Flächen, Höhe), ...]"""
        m, k = self.N.marke(), 1 / math.cos(math.pi / n)
        self.N.dreh([(r * k, z) for r, z in prof], mat, n=n, mitte=mitte, zu=zu)
        self.N.drehe(180 / n, um=mitte, ab=m)

    def ringn(self, r, mitte, n=8):
        """Eckpunkte des n-Ecks mit halber Breite r, gegen den Uhrzeigersinn, erste Seite nach Süden (-y)"""
        k = r / math.cos(math.pi / n)
        return [(mitte[0] + k * math.cos(-R90 - math.pi / n + 2 * math.pi * i / n), mitte[1] + k * math.sin(-R90 - math.pi / n + 2 * math.pi * i / n)) for i in range(n)]

    def kreuz(self, x, y, z, h=1.9, mat='gold', kugel=.26):
        """Kugel und Kreuz auf einer Spitze, das Kreuz quer zur Längsachse"""
        if self.st == 2:
            return
        N, d = self.N, h * .026
        if kugel:
            N.dreh([(0, z - kugel), (kugel * .75, z - kugel * .65), (kugel, z), (kugel * .75, z + kugel * .65), (0, z + kugel)], mat, n=8, mitte=(x, y), zu=False)
        N.quader(x - d, y - d, z + kugel * .8, x + d, y + d, z + h, mat, ohne='u')
        N.quader(x - h * .3, y - d, z + h * .66, x + h * .3, y + d, z + h * .66 + 2 * d, mat)

    def uhr(self, a, b, u, z, r, blatt='uhr', zeiger='gold'):
        """Zifferblatt mit Ring, Stundenstrichen und Zeigern vor der Wand a -> b"""
        if self.st == 2:
            return
        P, f = self.lage(a, b), self.N.flaeche
        ring = lambda q, v, n=20: [P(u + q * math.cos(2 * math.pi * k / n), z + q * math.sin(2 * math.pi * k / n), v) for k in range(n)]
        f(ring(r * 1.1, .05), zeiger)
        f(ring(r, .07), blatt)
        if self.st:
            return

        def strich(w, li, la, br, v):
            c, s = math.cos(w), math.sin(w)
            f([P(u + (l * c - q * s) * r, z + (l * s + q * c) * r, v) for l, q in ((li, -br), (la, -br), (la, br), (li, br))], zeiger)
        for k in range(12):
            strich(math.pi / 6 * k, .66 if k % 3 == 0 else .76, .93, .05 if k % 3 == 0 else .032, .085)
        strich(R90 * .35, -.1, .56, .04, .095)
        strich(-R90 * 1.2, -.1, .82, .03, .1)


def rund(u, z, b, h, fuell='glas', rahmen=.2, gewaende='stein', **kw):
    """Rundbogenöffnung; Fenster mit Bleifeldern"""
    q = dict(u=u, z=z, b=b, h=h, bogen='rund', fuell=fuell, gewaende=gewaende, rahmen=rahmen)
    if fuell == 'glas':
        q['eisen'] = 'blei'
    if b < 1:
        q['fein'] = 3
    return {**q, **kw}


def tuer(u, b, h, bogen='rund', z=.12, rahmen=.3, gewaende='stein', tief=.6, **kw):
    """Portal mit zwei Holzflügeln"""
    return dict(u=u, z=z, b=b, h=h, bogen=bogen, fuell='holz', tief=tief, sprosse='laden', gewaende=gewaende, rahmen=rahmen, **kw)


def kreis(u, z, b, gewaende='stein', rahmen=.22, **kw):
    """Rundfenster mit Durchmesser b, z Unterkante"""
    return dict(u=u, z=z, b=b, h=b, bogen='kreis', fuell='glas', gewaende=gewaende, rahmen=rahmen, **kw)


def stoffe(M, *namen, **eigen):
    """Gemeinsame Werkstoffe aller Kirchentypen; eigen: Werkstoff durch eigene Angaben ersetzen"""
    feucht = lambda k, c: k.mix(k.spanne(k.plus(k.y, k.mal(k.rauschen(.55, 4, versatz=2.2), 2.4)), 1.7, 4.0, .42, 0, weich=True), c, (.33, .30, .235))  # aufsteigende Feuchte über dem Sockel
    alle = {
        'putz': lambda n: M.foto(n, 'plastered_wall', 2.5, einfarbig=True, streu=True, hell=.70, farbe=(1.08, 1., .90), schmutz=.35, var=.06, streifen=.36, moos=.08, patina=.08, kante=.012, dreck=(.25, .22, .17), mehr=feucht),
        'fasche': lambda n: M.foto(n, 'plastered_wall', 2.5, einfarbig=True, streu=True, hell=.50, farbe=(1.36, 1., .52), schmutz=.35, var=.07, streifen=.3, kante=.012, dreck=(.24, .19, .12)),
        'stein': lambda n: M.foto(n, 'sandstone_blocks_05', 2.0, hell=.34, farbe=(1.12, 1., .82), schmutz=.5, var=.1, streifen=.3, moos=.3, kante=.015),
        'dach': lambda n: M.foto(n, 'clay_roof_tiles_03', 2.6, hell=.17, farbe=(1.75, .9, .58), schmutz=.35, var=.16, streifen=.35, patina=.3, kante=.01, dreck=(.07, .055, .04), dichte=.9),
        'first': lambda n: M.farbton(n, (.30, .115, .06), rau=.85, schmutz=.5, var=.2, streifen=.3, kante=.01),
        'unter': lambda n: M.farbton(n, (.16, .12, .085), rau=.85, schmutz=.5, var=.15, streifen=.2, kante=0, dichte=.4),
        'kupfer': lambda n: M.farbton(n, (.235, .345, .30), rau=.55, schmutz=.45, var=.2, streifen=.6, kante=.01, dichte=1.1),
        'blei': lambda n: M.farbton(n, (.17, .18, .19), rau=.55, schmutz=.4, var=.15, streifen=.4, kante=0),
        'glas': lambda n: M.farbton(n, (.018, .024, .034), rau=.08, schmutz=.2, var=.25, streifen=.1, kante=0, glanz=1., dichte=.8),
        'holz': lambda n: M.foto(n, 'rough_pine_door', 2.0, einfarbig=True, kachel=False, hell=.075, farbe=(1.4, .98, .7), schmutz=.4, var=.12, streifen=.3, kante=.008, dichte=5.),
        'laden': lambda n: M.farbton(n, (.045, .034, .026), rau=.8, schmutz=.3, var=.2, streifen=.5, kante=0, dichte=.7),
        'dunkel': lambda n: M.farbton(n, (.02, .018, .016), rau=.95, schmutz=0, var=.1, streifen=0, kante=0, dichte=.25),
        'uhr': lambda n: M.farbton(n, (.02, .024, .04), rau=.4, schmutz=.2, var=.05, streifen=.1, kante=0, dichte=1.5),
        'gold': lambda n: M.farbton(n, (.78, .56, .14), rau=.3, schmutz=.25, var=.08, streifen=.1, kante=0, dichte=1.2)}
    for n in namen:
        (eigen.get(n) or alle[n])(n)


def schluss(B, ec, ya, yb, fc, tr, ue, dz, mat='dach', unter='unter'):
    """Dach über einem Chor: ec Wandecken (gegen den Uhrzeigersinn, von Süden um den Schluss nach Norden), First auf Höhe fc von ya bis yb"""
    d = [(x * (1 + ue / abs(ec[0][0])), y + (ue * 1.1 if 0 < i < len(ec) - 1 else 0), tr - dz) for i, (x, y) in enumerate(ec)]
    B.dach([d[0], d[1], (0, yb, fc), (0, ya, fc)], (0,), mat, unter)
    B.dach([d[-2], d[-1], (0, ya, fc), (0, yb, fc)], (0,), mat, unter)
    for a, b in zip(d[1:-2], d[2:-1]):
        B.dach([a, b, (0, yb, fc)], (0,), mat, unter)


# ---------- Bayern, Österreich, Südtirol: Barockkirche mit Zwiebelturm ----------
def zwiebel(M, name, st):
    B = Bau(M, name, st)
    N = B.N
    BS, Y0, Y1, TR, FI = 6.2, -14., 9., 8.6, 16.4  # halbe Schiffbreite, Schiff von/bis, Traufe, First
    BC, YC, YA, FC = 4.4, 15., 18.6, 14.0  # Chor
    T, HQ, HA = 2.7, 22.6, 29.2  # Turm: halbe Breite, Oberkante des Vierecks und des Achtecks
    tx, ty = -BC - T, Y1 + .15 + T
    fe = lambda u, z=3.0, b=1.45, h=3.3: rund(u, z, b, h, gewaende='fasche', rahmen=.24)
    ys, L = [-10.9, -5.4, .1, 5.6], Y1 - Y0
    sued, nord, west = ((BS, Y0), (BS, Y1)), ((-BS, Y1), (-BS, Y0)), ((-BS, Y0), (BS, Y0))
    B.wand(*sued, TR, 'putz', [fe(y - Y0) for y in ys], lai='putz')
    B.wand(*nord, TR, 'putz', [fe(Y1 - y) for y in ys], lai='putz')
    B.wand(*west, TR, 'putz', [tuer(BS, 1.9, 2.2), kreis(BS, 6.0, 1.7, 'fasche', eisen='blei'), rund(BS, 10.6, .9, 1.1, gewaende='fasche', fuell='laden', rahmen=.16)], lai='putz', giebel=FI - TR)
    B.wand((BS, Y1), (BC, Y1), TR, 'putz')
    N.flaeche([(BS, Y1, TR), (-BS, Y1, TR), (0, Y1, FI)], 'putz')
    if st < 2:  # Lisenen zwischen den Fenstern und an den Ecken
        zw = [(p + q) / 2 for p, q in zip(ys, ys[1:])]
        for w, us in ((sued, [.35] + [y - Y0 for y in zw] + [L - .35]), (nord, [.35] + [Y1 - y for y in zw] + [L - .35]), (west, [.35, 2 * BS - .35])):
            for u in us:
                B.kasten(*w, u - .35, u + .35, B.hoch, TR - .3, 0., .08, 'fasche', ohne='uo')
    B.gesims([(-BS, Y1), (-BS, Y0), (BS, Y0), (BS, Y1)], TR - .34, 'fasche', .2, .34, zu=False)
    B.sattel(BS, Y0, Y1, TR, FI)
    # Chor mit dreiseitigem Schluss; die Nordseite verdeckt der Turm
    ec = [(BC, Y1), (BC, YC), (BC * .42, YA), (-BC * .42, YA), (-BC, YC), (-BC, ty + T - .05)]
    for i, (a, b) in enumerate(zip(ec, ec[1:])):
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        B.wand(a, b, TR - .06, 'putz', [fe(l / 2, 3.2, 1.25, 3.0)] if i in (0, 1, 3) else [], lai='putz', ecke=.03)
    B.gesims(ec, TR - .38, 'fasche', .18, .32, zu=False)
    schluss(B, ec[:5] + [(-BC, Y1)], Y1, YC - .4, FC, TR, .42, .45)
    if st == 0:
        B.first((0, Y1, FC), (0, YC - .3, FC))
    # Turm: Viereck mit Ecklisenen, Fenster, Uhr
    q = [(tx - T, ty - T), (tx + T, ty - T), (tx + T, ty + T), (tx - T, ty + T)]
    for i in range(4):  # West, Süd, Ost, Nord
        a, b = q[i], q[(i + 1) % 4]
        ls = [rund(T, 13.2, .9, 1.5, gewaende='fasche', rahmen=.18)] + ([rund(T, 5., .7, 1.2, gewaende='fasche', rahmen=.16)] if i > 1 else [])
        B.wand(a, b, HQ, 'putz', ls, z0=TR - .8 if i == 1 else None, lai='putz', ecke=.05)
        for u in (.32, 2 * T - .32) if st < 2 else ():
            for z0, z1 in ((B.hoch, 9.5), (10.0, 17.0), (17.5, HQ - .5)):
                if i != 1 or z1 > 10:
                    B.kasten(a, b, u - .32, u + .32, z0, z1, 0., .09, 'fasche', ohne='uo')
        B.uhr(a, b, T, 19.9, 1.08)
    for z, v, h in ((9.7, .16, .34), (17.2, .16, .34), (HQ - .3, .3, .5)):
        B.gesims(q, z, 'fasche', v, h)
    # vom Viereck ins Achteck, mit Kupfer abgedeckt
    e, o8 = T + .26, B.ringn(2.42, (tx, ty))
    ek = [(tx + sx * e, ty + sy * e, HQ + .18) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    oz = [(x, y, HQ + .75) for x, y in o8]
    for k in range(4):
        N.schraeg([ek[k], ek[(k + 1) % 4], oz[2 * k + 1], oz[2 * k]], 'kupfer')
        N.schraeg([ek[k], oz[2 * k], oz[(2 * k - 1) % 8]], 'kupfer')
    for k in range(8):
        a, b = o8[k], o8[(k + 1) % 8]
        B.wand(a, b, HA, 'putz', [rund(math.dist(a, b) / 2, 24.6, 1.05, 2.3, fuell='laden', gewaende='fasche', rahmen=.16, lamellen='holz')] if k % 2 == 0 else [], z0=HQ + .4, lai='putz')
    B.gesims(o8, HA - .1, 'fasche', .34, .62)
    bauch = [(2.86, HA + .5), (2.42, HA + .95), (2.2, 30.7), (2.32, 31.4), (2.72, 32.3), (2.93, 33.1), (2.84, 33.9), (2.42, 34.8), (1.72, 35.65), (1.12, 36.25), (.8, 36.75)]
    if st == 2:
        B.eck([(2.9, HA + .4), (2.2, 30.7), (2.9, 33.2), (1.7, 35.7), (.8, 36.7), (.8, 38.3), (.9, 39.4), (0, 41.8)], 'kupfer', (tx, ty))
    else:
        B.eck(bauch if st == 0 else bauch[::2], 'kupfer', (tx, ty))
        B.eck([(.62, 36.6), (.62, 38.4)], 'putz', (tx, ty))
        l8 = B.ringn(.62, (tx, ty))
        for k in range(8):  # Laterne mit dunklen Öffnungen
            a, b = l8[k], l8[(k + 1) % 8]
            l = math.dist(a, b)
            B.kasten(a, b, l * .24, l * .76, 36.85, 38.0, 0., .012, 'dunkel', ohne='oulr')
        B.eck([(.62, 38.25), (1.02, 38.4), (.74, 38.7), (.70, 38.9), (.90, 39.35), (.88, 39.8), (.52, 40.5), (.2, 41.05), (.06, 41.6)], 'kupfer', (tx, ty))
    B.kreuz(tx, ty, 41.8, 2.3)
    if st < 2:  # Vorhalle vor dem Westportal, offen mit Rundbogen
        w, y, h = 2.0, Y0 - 2.7, 3.2
        seite = lambda: rund(1.35, .9, 1.1, 1.0, fuell=None, gewaende='fasche', rahmen=.14, tief=.3)
        for a, b, l, g in (((-w, y), (w, y), rund(w, .1, 2.2, 1.6, fuell=None, gewaende='fasche', rahmen=.18, tief=.3), {'giebel': 1.7}), ((w, y), (w, Y0), seite(), {}), ((-w, Y0), (-w, y), seite(), {})):
            B.wand(a, b, h, 'putz', [l], lai='putz', **g)
            if st == 0:  # Innenseite links und rechts der Öffnung und darüber
                P, W, u, r, zo = B.lage(a, b), math.dist(a, b), l['u'], l['b'] / 2, l['z'] + l['h'] + l['b'] / 2
                for u0, u1, z0, z1 in ((0, u - r, 0, h), (u + r, W, 0, h), (u - r, u + r, zo, h)):
                    N.flaeche([P(u1, z0, -.3), P(u0, z0, -.3), P(u0, z1, -.3), P(u1, z1, -.3)], 'putz')
        N.flaeche([(-w, y, h - .02), (-w, Y0, h - .02), (w, Y0, h - .02), (w, y, h - .02)], 'putz')
        N.flaeche([(-w, y, .05), (w, y, .05), (w, Y0, .05), (-w, Y0, .05)], 'stein')
        B.sattel(w, y, Y0 - .28, h, h + 1.7, .3, .25)
        B.kreuz(0, y, h + 1.95, .9, 'blei', 0)
    N.schiebe(1.75, -(Y0 + YA) / 2)  # mit dem Turm mittig im Umriss
    return N


# ---------- Italien: Basilika mit Backstein-Glockenturm neben der Apsis ----------
def campanile(M, name, st):
    B = Bau(M, name, st, hoch=.5)
    N = B.N
    BM, BA, Y0, Y1 = 5.2, 9.2, -14., 12.
    TS, TO, TM, FI = 6.4, 8.9, 12.6, 15.0  # Traufe Seitenschiff, Anschluss am Mittelschiff, Traufe und First Mittelschiff
    # Westfassade aus hellem Stein: Mittelteil mit Portal und Rose, Seitenteile mit schräger Oberkante
    m, li, re = ((-BM, Y0), (BM, Y0)), ((-BA, Y0), (-BM, Y0)), ((BM, Y0), (BA, Y0))
    B.wand(*m, TM, 'marmor', [tuer(BM, 2.3, 2.9, gewaende='marmor', rahmen=.45, tief=.7), kreis(BM, 7.9, 3.0, 'marmor', .38, masswerk='marmor', speichen=12)], lai='marmor', giebel=FI - TM + .35)
    for s, (a, b) in ((-1, li), (1, re)):
        B.wand(a, b, TS, 'marmor', [tuer((BA - BM) / 2, 1.3, 2.1, gewaende='marmor', rahmen=.28, tief=.5)], lai='marmor')
        N.flaeche([(*a, TS), (*b, TS), (*(b if s < 0 else a), TO + .3)], 'marmor')
    if st < 2:  # Wandpfeiler und Gurtgesims der Fassade, Bogenfries den Giebel und die Seiten hinauf
        for u in (.32, 2 * BM - .32):
            B.kasten(*m, u - .32, u + .32, B.hoch, TM - .1, 0., .16, 'marmor', ohne='uo')
        for w, u in ((li, .28), (re, BA - BM - .28)):
            B.kasten(*w, u - .28, u + .28, B.hoch, TS - .1, 0., .12, 'marmor', ohne='uo')
        B.kasten(*m, .64, 2 * BM - .64, 6.55, 6.85, 0., .14, 'marmor', ohne='lr')
    g, gs = (FI - TM + .35) / BM, (TO + .3 - TS) / (BA - BM)
    B.bogenfries(*m, .64, BM, TM - .75 + .64 * g, 'marmor', .72, .11, g)
    B.bogenfries(*m, BM, 2 * BM - .64, FI - .4, 'marmor', .72, .11, -g)
    B.bogenfries(*li, .56, BA - BM, TS - .75 + .56 * gs, 'marmor', .7, .09, gs)
    B.bogenfries(*re, 0., BA - BM - .56, TO - .45, 'marmor', .7, .09, -gs)
    if st < 2:  # Abdeckung der Fassadenkanten
        for p, q in (((-BM - .15, TM), (0, FI + .42)), ((0, FI + .42), (BM + .15, TM)), ((-BA - .15, TS - .05), (-BM, TO + .35)), ((BM, TO + .35), (BA + .15, TS - .05))):
            y0, y1 = Y0 - .22, Y0 + .3
            p, q = (p[0], p[1] - .1), (q[0], q[1] - .1)
            N.flaeche([(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y0, q[1] + .26), (p[0], y0, p[1] + .26)], 'marmor')
            N.flaeche([(p[0], y0, p[1] + .26), (q[0], y0, q[1] + .26), (q[0], y1, q[1] + .26), (p[0], y1, p[1] + .26)], 'marmor')
            N.flaeche([(p[0], Y0, p[1]), (q[0], Y0, q[1]), (q[0], y0, q[1]), (p[0], y0, p[1])], 'marmor')
            N.flaeche([(q[0], y1, q[1] - .2), (p[0], y1, p[1] - .2), (p[0], y1, p[1] + .26), (q[0], y1, q[1] + .26)], 'marmor')
            for e, o in ((p, 1), (q, -1)):  # Stirnseiten
                N.flaeche([(e[0], y1, e[1] - .2), (e[0], y0, e[1]), (e[0], y0, e[1] + .26), (e[0], y1, e[1] + .26)][::o], 'marmor')
    for s in (-1, 1):  # die Fassade steht 30 cm vor dem Mittelschiff
        N.flaeche([(s * BM, Y0, TO - .2), (s * BM, Y0 + .32, TO - .2), (s * BM, Y0 + .32, TM + .05), (s * BM, Y0, TM + .05)][::s], 'marmor')
    # Seitenwände und Obergaden aus Backstein
    ys = [-10.9, -5.7, -.5, 4.7, 9.4]
    for s in (1, -1):
        W = lambda x, y0, y1: ((s * x, y0), (s * x, y1)) if s > 0 else ((s * x, y1), (s * x, y0))
        U = lambda y: y - Y0 if s > 0 else Y1 - y
        w = W(BA, Y0, Y1)
        B.wand(*w, TS, 'ziegel', [rund(U(y), 3.0, .7, 1.5, rahmen=.14) for y in ys], lai='ziegel')
        B.bogenfries(*w, .3, Y1 - Y0 - .3, TS - .9, 'ziegel', 1.0, .09)
        w = W(BM, Y0 + .3, Y1)
        B.wand(*w, TM, 'ziegel', [rund(U(y) - (.3 if s > 0 else 0), TO + .75, .85, 1.3, rahmen=.14) for y in ys], z0=TO - .3, lai='ziegel')
        B.bogenfries(*w, .1, Y1 - Y0 - .4, TM - .86, 'ziegel', 1.0, .09)
        k = (TO - TS) / (BA - BM)  # Pultdach des Seitenschiffs
        p = [(s * (BA + .4), Y0 + .3, TS - .4 * k), (s * (BA + .4), Y1 + .2, TS - .4 * k), (s * BM, Y1 + .2, TO), (s * BM, Y0 + .3, TO)]
        B.dach(p if s > 0 else p[::-1], (0, 1) if s > 0 else (1, 2))
        a, b = ((s * BA, Y1), (s * BM, Y1)) if s > 0 else ((s * BM, Y1), (s * BA, Y1))
        B.wand(a, b, TS, 'ziegel', [rund((BA - BM) / 2, 3.0, .7, 1.4, rahmen=.14)] if s < 0 else [], lai='ziegel')
        N.flaeche([(*a, TS), (*b, TS), (s * BM, Y1, TO)], 'ziegel')
    B.sattel(BM, Y0 + .3, Y1, TM, FI, .42, .0)
    B.wand((BM, Y1), (-BM, Y1), TM, 'ziegel', [kreis(BM, 10.4, 1.4, rahmen=.2, eisen='blei')], z0=UNTEN, lai='ziegel', giebel=FI - TM - .1)
    # halbrunde Apsis
    n, r = (10, 6, 6)[st], 3.7
    ap = [(r * math.cos(math.pi * i / n), Y1 + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for i, (a, b) in enumerate(zip(ap, ap[1:])):
        l = math.dist(a, b)
        B.wand(a, b, 8.2, 'ziegel', [rund(l / 2, 3.6, .55, 1.6, rahmen=.1, tief=.3)] if st == 0 and i in (2, 7) or st == 1 and i in (1, 4) else [], lai='ziegel', ecke=.02)
        B.bogenfries(a, b, 0, l, 7.4, 'ziegel', .75, .08)
        q = [(x * (1 + .35 / r), Y1 + (y - Y1) * (1 + .35 / r), 8.1) for x, y in (a, b)]
        B.dach([q[0], q[1], (0, Y1, 9.9)], (0,), d=.12)
    # Glockenturm im Winkel zwischen Seitenschiff und Apsis
    T, cx, cy, HT = 2.5, BA - 2.45, Y1 + 2.5, 26.6
    q = [(cx - T, cy - T), (cx + T, cy - T), (cx + T, cy + T), (cx - T, cy + T)]
    stock = [(0., 8.4), (8.4, 13.2), (13.2, 17.8), (17.8, 22.2), (22.2, HT)]
    arkaden = [(13.2, 2, .92), (17.8, 2, .92), (22.2, 3, .84)]  # Klangarkaden: Stockwerk, Zahl der Bögen, Breite
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]
        ls = [] if i == 0 else [tuer(T, 1.0, 1.6, rahmen=.2, tief=.4) if i == 1 else rund(T, 4.0, .35, 1.3, fuell='dunkel', gewaende=None)]  # im Westen steht das Seitenschiff davor
        ls += [rund(T, 9.9, .7, 1.4, fuell='dunkel', rahmen=.12, tief=.6)]
        for z0, k, w in arkaden:
            ls += [rund(T + (j - (k - 1) / 2) * (w + .2), z0 + 1.0, w, 1.75, fuell='dunkel', gewaende=None, tief=.62) for j in range(k)]
        if B.auf:  # ein Wandstück je Stockwerk, sonst kämen sich die Öffnungsgruppen in die Quere
            for z0, z1 in stock:
                B.wand(a, b, z1, 'ziegel', [l for l in ls if z0 <= l['z'] < z1], z0=z0 or (TS - .5 if i == 0 else None), lai='ziegel', ecke=.05)
                for u in (.36, 2 * T - .36):
                    B.kasten(a, b, u - .36, u + .36, max(z0 + .25, TS if i == 0 else B.hoch), z1 - .02, 0., .11, 'ziegel', ohne='uo')
                B.bogenfries(a, b, .72, 2 * T - .72, z1 - .74, 'ziegel', .72, .11)
        else:
            B.wand(a, b, HT, 'ziegel')
        for z0, k, w in arkaden if st == 0 else ():  # helle Säulen vor den Zwischenpfeilern, mit Kämpfer
            for j in range(k - 1):
                u = T + (j - (k - 2) / 2) * (w + .2)
                B.kasten(a, b, u - .1, u + .1, z0 + 1.0, z0 + 2.5, 0., .03, 'marmor', ohne='uo')
                B.kasten(a, b, u - .17, u + .17, z0 + 2.5, z0 + 2.75, -.3, .09, 'marmor')
    for z0, z1 in stock:
        if st < 2:
            B.profil(q, [(.11, z1 - .1), (.2, z1 - .02), (.2, z1 + .1), (.27, z1 + .16), (.27, z1 + .24), (0, z1 + .32)] if st == 0 else [(0, z1 - .1), (.27, z1 + .14), (.27, z1 + .24), (0, z1 + .32)], 'ziegel')
    e = T + .42
    ek = [(cx + sx * e, cy + sy * e, HT + .22) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for k in range(4):
        B.dach([ek[k], ek[(k + 1) % 4], (cx, cy, HT + 3.0)], (0,), d=.1)
    B.kreuz(cx, cy, HT + 3.1, 1.7, 'blei', .16)
    N.quader(-BA + .4, Y0 - 1.0, UNTEN, BA - .4, Y0 + .02, .12, 'stein', ohne='un')  # Stufe vor der Fassade
    N.schiebe(0., -(Y0 + Y1 + 5.) / 2)
    return N


# ---------- Griechenland, Balkan, Türkei: Kreuzkuppelkirche ----------
def orthodox(M, name, st):
    B = Bau(M, name, st, hoch=.6)
    N = B.N
    BB, Y0, Y1, TE, KA, TK, FK = 5.3, -5.4, 5.6, 5.2, 2.2, 7.3, 8.7  # halbe Breite, Kernbau, Traufe der Eckräume, halbe Kreuzarmbreite, Traufe und First der Kreuzarme
    zwil = lambda u, z, w=.62, h=1.35: [rund(u + s * (w / 2 + .09), z, w, h, gewaende=None, tief=.3) for s in (-1, 1)]  # Zwillingsfenster
    klein = lambda u, z=2.4, w=.55, h=1.0: rund(u, z, w, h, gewaende=None, tief=.3)
    ring = [(-BB, Y0), (BB, Y0), (BB, Y1), (-BB, Y1)]
    for i in (1, 2, 3):  # Süd, Ost, Nord (West liegt hinter der Vorhalle)
        a, b = ring[i], ring[(i + 1) % 4]
        l = math.dist(a, b)
        B.wand(a, b, TE, 'mauer', [] if i == 2 else [tuer(l / 2, 1.2, 1.9, rahmen=.18, tief=.45), klein(l / 2 - 3.6), klein(l / 2 + 3.6)], lai='ziegel')
    for i in range(4):  # Kreuzarme: Giebelwände über der Traufe der Eckräume, Satteldächer kreuzweise
        a, b = ring[i], ring[(i + 1) % 4]
        l, P, ue, k = math.dist(a, b), B.lage(a, b), .28, (FK - TK) / KA
        tiefe = (Y1 - Y0 if i % 2 == 0 else 2 * BB) / 2  # bis zur Mitte
        B.wand(P(l / 2 - KA, 0)[:2], P(l / 2 + KA, 0)[:2], TK, 'mauer', zwil(KA, 5.75, .55, .85), z0=TE - .3, lai='ziegel', giebel=FK - TK)
        for s in (-1, 1):  # Seitenwände des Arms und seine Dachhälften
            p0, p1 = P(l / 2 + s * KA, 0)[:2], P(l / 2 + s * KA, 0, -tiefe + KA - .2)[:2]
            B.wand(*((p0, p1) if s > 0 else (p1, p0)), TK, 'mauer', z0=TE + .1)
            d = [P(l / 2 + s * (KA + ue), TK - ue * k, .25), P(l / 2 + s * (KA + ue), TK - ue * k, -tiefe + KA - ue), P(l / 2, FK, -tiefe + .5), P(l / 2, FK, .25)]
            B.dach(d if s > 0 else d[::-1], (0, 3) if s > 0 else (2, 3), d=.1)
        if st == 0:
            B.first(P(l / 2, FK, .27), P(l / 2, FK, -tiefe + 2.), r=.12)
    mitte = (Y0 + Y1) / 2
    for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):  # Eckräume: flach geneigte Pultdächer nach außen
        yk, ym, o = Y1 if sy > 0 else Y0, mitte + sy * KA, 1 if sx * sy > 0 else -1
        p = [(sx * (BB + .28), ym, TE - .1), (sx * (BB + .28), yk + sy * .28, TE - .1), (sx * KA, yk + sy * .28, TE + 1.15), (sx * KA, ym, TE + 1.15)]
        B.dach(p[::o], (0, 1) if o > 0 else (1, 2), d=.1)
        N.flaeche([(sx * BB, yk, TE), (sx * KA, yk, TE), (sx * KA, yk, TE + 1.05)][::o], 'mauer')
    # Tambour mit acht Seiten, Ecksäulchen und Kuppel aus Ziegeln
    c, r8, z0, z1 = (0., mitte), 1.95, 7.6, 11.0
    o8 = B.ringn(r8, c)
    for k in range(8):
        a, b = o8[k], o8[(k + 1) % 8]
        B.wand(a, b, z1, 'mauer', [rund(math.dist(a, b) / 2, 8.75, .62, 1.35, gewaende='ziegel', rahmen=.13, tief=.3)], z0=z0, lai='ziegel')
        if st == 0:
            N.dreh([(.12, 8.3), (.10, 8.5), (.10, 10.2), (.16, 10.4)], 'marmor', n=6, mitte=a, zu=False)
    n, r = (24, 16, 8)[st], r8 + .42
    kup = [(r, z1 - .1), (r, z1), (r8 + .05, z1 + .45), (r8 * .93, z1 + .95), (r8 * .74, z1 + 1.55), (r8 * .45, z1 + 2.0), (r8 * .16, z1 + 2.22), (0, z1 + 2.27)]
    N.dreh(kup if st < 2 else kup[1::2], 'kuppel', n=n, mitte=c, zu=False)
    if st < 2:  # Untersicht der Traufe
        N.dreh([(r8 - .1, z1 - .1), (r, z1 - .1)], 'ziegel', n=n, mitte=c, zu=False)
    B.kreuz(*c, z1 + 2.4, 1.15, 'blei', .12)
    for x, w, t, h in ((0., 1.75, 1.7, 4.9), (-3.55, 1.0, .85, 3.8), (3.55, 1.0, .85, 3.8)):  # drei Apsiden im Osten, jede mit drei Seiten
        p = [(x + w, Y1), (x + w * .5, Y1 + t), (x - w * .5, Y1 + t), (x - w, Y1)]
        for i, (a, b) in enumerate(zip(p, p[1:])):
            l = math.dist(a, b)
            B.wand(a, b, h, 'mauer', [] if i != 1 else zwil(l / 2, 2.2, .42, 1.1) if w > 1.5 else [klein(l / 2, 2.2, .34, .9)], lai='ziegel', ecke=.03)
            q = [(x + (px - x) * (1 + .22 / w), Y1 + (py - Y1) * (1 + .22 / t), h - .08) for px, py in (a, b)]
            B.dach([q[0], q[1], (x, Y1, h + (.85 if w > 1.5 else .55))], (0,), d=.08)
        if st == 0:
            B.profil(p, [(0, h - .3), (.08, h - .22), (.08, h - .14), (.15, h - .1), (0, h - .02)], 'ziegel', zu=False)
    # Vorhalle im Westen mit Pultdach, Tür und zwei Bogenfenstern
    V = Y0 - 3.3
    bogen = lambda u: rund(u, 1.3, 1.1, 1.0, gewaende='ziegel', rahmen=.14)
    B.wand((-BB, V), (BB, V), 3.7, 'mauer', [bogen(BB - 3.2), tuer(BB, 1.5, 2.0, gewaende='marmor', rahmen=.22, tief=.5), bogen(BB + 3.2)], lai='ziegel')
    B.wand((-BB, Y0), (-BB, V), 3.7, 'mauer', [klein(1.65, 1.7, .6)], lai='ziegel')
    B.wand((BB, V), (BB, Y0), 3.7, 'mauer', [klein(1.65, 1.7, .6)], lai='ziegel')
    B.dach([(-BB - .28, V - .3, 3.6), (BB + .28, V - .3, 3.6), (BB + .28, Y0, 4.95), (-BB - .28, Y0, 4.95)], (0, 1, 3), d=.1)
    for x, o in ((BB, 1), (-BB, -1)):
        N.flaeche([(x, V, 3.7), (x, Y0, 3.7), (x, Y0, 4.9)][::o], 'mauer')
    N.flaeche([(-BB, Y0, 4.6), (BB, Y0, 4.6), (BB, Y0, TE), (-BB, Y0, TE)], 'mauer')
    if st < 2:  # Zahnschnitt aus Ziegeln unter den Traufen
        B.profil([(BB, Y0), (BB, Y1), (-BB, Y1), (-BB, Y0)], [(0, TE - .42), (.07, TE - .34), (.07, TE - .24), (.15, TE - .2), (0, TE - .1)], 'ziegel', zu=False)
        B.profil(o8, [(0, z1 - .45), (.08, z1 - .36), (.08, z1 - .26), (.18, z1 - .2), (.18, z1 - .1), (0, z1 - .05)], 'ziegel')
        # Glockenwand über der Vorhalle, seitlich
        gx, gy = -BB + 1.6, Y0 + .02
        glocke = lambda u: rund(u, 5.6, .6, .9, fuell=None, gewaende=None, tief=.275)
        for a, b in (((gx - 1.1, gy - .55), (gx + 1.1, gy - .55)), ((gx + 1.1, gy), (gx - 1.1, gy))):
            B.wand(a, b, 7.2, 'mauer', [glocke(.62), glocke(1.58)], z0=4.2, lai='ziegel', giebel=.7)
        for a, b in (((gx + 1.1, gy - .55), (gx + 1.1, gy)), ((gx - 1.1, gy), (gx - 1.1, gy - .55))):
            B.wand(a, b, 7.2, 'mauer', z0=4.2)
        for s in (-1, 1):
            p = [(gx + s * 1.25, gy - .7, 7.12), (gx + s * 1.25, gy + .15, 7.12), (gx, gy + .15, 7.98), (gx, gy - .7, 7.98)]
            B.dach(p[::s], (0, 1, 3) if s > 0 else (1, 2, 3), d=.08)
        for x in (gx - .48, gx + .48):
            N.dreh([(.24, 5.95), (.21, 6.05), (.15, 6.3), (.12, 6.42), (0, 6.48)], 'blei', n=8, mitte=(x, gy - .275), zu=False)
        B.kreuz(gx, gy - .275, 8.0, .7, 'blei', 0)
    N.schiebe(0., -(V + Y1 + 1.7) / 2)
    return N


# ---------- Rheinland, Frankreich, Pyrenäen: romanische Kirche aus Haustein ----------
def romanisch(M, name, st):
    B = Bau(M, name, st, hoch=.6)
    N = B.N
    BM, BA, Y0, Y1 = 4.2, 7.6, -9., 11.
    TS, TO, TM, FI = 5.0, 7.3, 10.6, 14.2
    ys, L = [-6.9, -2.9, 1.1, 5.1, 9.0], Y1 - Y0
    for s in (1, -1):
        W = lambda x: ((s * x, Y0), (s * x, Y1)) if s > 0 else ((s * x, Y1), (s * x, Y0))
        U = lambda y: y - Y0 if s > 0 else Y1 - y
        aussen, oben = W(BA), W(BM)
        ls = [rund(U(y), 2.5, .75, 1.3, rahmen=.16) for y in ys]
        if s > 0:
            ls[1] = tuer(U(ys[1]), 1.5, 2.0, rahmen=.4, tief=.7)
        B.wand(*aussen, TS, 'quader', ls)
        B.bogenfries(*aussen, .55, L - .55, TS - .92, 'stein', .95, .11)
        B.wand(*oben, TM, 'quader', [rund(U(y), TO + .7, .8, 1.35, rahmen=.16) for y in ys], z0=TO - .3)
        B.bogenfries(*oben, .1, L - .1, TM - .92, 'stein', .95, .11)
        zw = [(U(e) + U(f)) / 2 for e, f in zip(ys, ys[1:])]
        for w, h, z0, us in ((aussen, TS, B.hoch, [.28] + zw + [L - .28]), (oben, TM, TO, zw)) if st < 2 else ():  # Lisenen
            for u in us:
                B.kasten(*w, u - .28, u + .28, z0, h - .7, 0., .11, 'stein', ohne='uo')
        k = (TO - TS) / (BA - BM)
        p = [(s * (BA + .4), Y0 - .2, TS - .4 * k), (s * (BA + .4), Y1 + .2, TS - .4 * k), (s * BM, Y1 + .2, TO), (s * BM, Y0 - .2, TO)]
        B.dach(p[::s], (0, 1, 3) if s > 0 else (1, 2, 3))
        for y, o in ((Y0, -1), (Y1, 1)):  # Stirnwände der Seitenschiffe
            e, f = ((s * BM, y), (s * BA, y)) if s * o < 0 else ((s * BA, y), (s * BM, y))
            B.wand(e, f, TS, 'quader', [rund((BA - BM) / 2, 2.5, .7, 1.2, rahmen=.15)])
            N.flaeche([(*e, TS), (*f, TS), (s * BM, y, TO)], 'quader')
    B.sattel(BM, Y0, Y1, TM, FI, .42, .2)
    B.wand((BM, Y1), (-BM, Y1), TM, 'quader', [kreis(BM, 11.3, 1.0, rahmen=.16)], z0=UNTEN, giebel=FI - TM - .1)
    B.wand((-BM, Y0), (BM, Y0), TM, 'quader', z0=UNTEN, giebel=FI - TM - .1)
    # Chorjoch und Apsis mit kleiner Bogengalerie unter der Traufe
    n, r, YA, HA = (12, 8, 6)[st], 3.6, Y1 + 2.6, 8.6
    B.wand((r, Y1), (r, YA), HA, 'quader', [rund(1.3, 3.6, .8, 1.7, rahmen=.16)], ecke=.02)
    B.wand((-r, YA), (-r, Y1), HA, 'quader', [rund(1.3, 3.6, .8, 1.7, rahmen=.16)], ecke=.02)
    ap = [(r * math.cos(math.pi * i / n), YA + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for i, (a, b) in enumerate(zip(ap, ap[1:])):
        l = math.dist(a, b)
        if st == 0:
            B.wand(a, b, 6.5, 'quader', [rund(l / 2, 3.2, .52, 1.7, gewaende=None, tief=.3)] if i in (2, 5, 6, 9) else [], ecke=.02)
            B.wand(a, b, HA, 'quader', [rund(l / 2, 7.0, l - .28, .55, fuell='dunkel', gewaende=None, tief=.4)], z0=6.5)  # Zwerggalerie
            N.dreh([(.09, 6.98), (.065, 7.08), (.065, 7.42), (.11, 7.55)], 'stein', n=6, mitte=(a[0] * 1.004, YA + (a[1] - YA) * 1.004), zu=False)
        else:
            B.wand(a, b, HA, 'quader', ecke=.02)
        q = [(x * (1 + .38 / r), YA + (y - YA) * (1 + .38 / r), HA - .1) for x, y in (a, b)]
        B.dach([q[0], q[1], (0, YA, HA + 2.6)], (0,), d=.12)
    if st < 2:
        rundum = [(r, Y1)] + ap + [(-r, Y1)]
        B.profil(rundum, [(0, 6.55), (.14, 6.68), (.14, 6.8), (0, 6.88)], 'stein', zu=False)
        B.profil(rundum, [(0, HA - .4), (.1, HA - .3), (.22, HA - .16), (0, HA - .06)], 'stein', zu=False)
    for s in (-1, 1):  # Dach des Chorjochs
        p = [(s * (r + .38), Y1, HA - .1), (s * (r + .38), YA, HA - .1), (0, YA, HA + 2.6), (0, Y1, HA + 2.6)]
        B.dach(p[::s], (0,) if s > 0 else (2,), d=.12)
    # Westturm mit Rautendach
    T, cy, HT, G = 3.1, Y0 - 2.9, 22.0, 3.6
    q = [(-T, cy - T), (T, cy - T), (T, cy + T), (-T, cy + T)]
    stock, w = [(0., 7.6), (7.6, 13.0), (13.0, 17.6), (17.6, HT)], .78
    for i in range(4):  # West, Süd, Ost, Nord
        a, b = q[i], q[(i + 1) % 4]
        for j, (z0, z1) in enumerate(stock):
            if i == 2 and j == 0:
                continue  # dahinter liegt das Schiff
            k = (0, 0, 2, 3)[j]
            ls = [tuer(T, 1.7, 2.3, rahmen=.5, tief=.8), kreis(T, 5.4, .9, rahmen=.16)] if j == 0 and i == 0 else [rund(T, 3.4, .5, 1.1, rahmen=.14)] if j == 0 else [rund(T, 9.2, .6, 1.4, rahmen=.14)] if j == 1 and i != 2 else \
                [rund(T + (m - (k - 1) / 2) * (w + .24), z0 + 1.15, w, 1.5, fuell='dunkel', gewaende=None, tief=.55) for m in range(k)]
            B.wand(a, b, z1 + (.2 if j == 3 else 0), 'quader', ls, z0=z0 or None, ecke=.05, **({'giebel': G - .2} if j == 3 else {}))
            for m in range(k - 1) if st == 0 else ():  # Säulchen mit Kämpfer vor den Zwischenpfeilern
                u = T + (m - (k - 2) / 2) * (w + .24)
                B.kasten(a, b, u - .12, u + .12, z0 + 1.15, z0 + 2.4, 0., .03, 'stein', ohne='uo')
                B.kasten(a, b, u - .2, u + .2, z0 + 2.4, z0 + 2.66, -.3, .1, 'stein')
            for u in (.34, 2 * T - .34) if st < 2 else ():
                B.kasten(a, b, u - .34, u + .34, max(z0 + .22, B.hoch), z1 - .02, 0., .12, 'stein', ohne='uo')
            if j < 3:
                B.bogenfries(a, b, .68, 2 * T - .68, z1 - .8, 'stein', .75, .12)
        g = G / T  # Bogenfries den Giebel hinauf
        B.bogenfries(a, b, .68, T, HT - .8 + .68 * g, 'stein', .75, .12, g)
        B.bogenfries(a, b, T, 2 * T - .68, HT - .8 + G, 'stein', .75, .12, -g)
    for z0, z1 in stock[:3] if st < 2 else ():
        B.profil(q, [(.12, z1 - .12), (.24, z1), (.24, z1 + .12), (0, z1 + .26)] if st == 0 else [(0, z1 - .12), (.24, z1), (.24, z1 + .12), (0, z1 + .26)], 'stein')
    e, ue, sp = T + .22, -.15, (0, cy, HT + 2 * G - .15)
    giebel = [(0, cy - e, HT + G + ue), (e, cy, HT + G + ue), (0, cy + e, HT + G + ue), (-e, cy, HT + G + ue)]
    for k in range(4):  # Raute: Giebelspitze, Ecke, nächste Giebelspitze, Turmspitze
        ecke = (e * (1, 1, -1, -1)[k], cy + e * (-1, 1, 1, -1)[k], HT + ue)
        B.dach([giebel[k], ecke, giebel[(k + 1) % 4], sp], (0, 1), d=.12)
    B.kreuz(0, cy, HT + 2 * G + .05, 2.0, 'blei', .2)
    N.quader(-1.7, cy - T - 1.0, UNTEN, 1.7, cy - T + .02, .1, 'stein', ohne='un')
    N.schiebe(0., -(cy - T + YA + r) / 2)
    return N


# ---------- Feld- und Bergkapelle ----------
def kapelle(M, name, st):
    B = Bau(M, name, st, hoch=.45)
    N = B.N
    BS, Y0, Y1, TR, FI = 2.5, -3.6, 2.4, 3.3, 6.2
    f = lambda u: rund(u, 1.35, .62, .95, gewaende='putz', rahmen=.14, tief=.34)
    B.wand((BS, Y0), (BS, Y1), TR, 'putz', [f(1.7), f(4.3)], lai='putz')
    B.wand((-BS, Y1), (-BS, Y0), TR, 'putz', [f(1.7), f(4.3)], lai='putz')
    B.wand((-BS, Y0), (BS, Y0), TR, 'putz', [tuer(BS, 1.05, 1.65, rahmen=.17, tief=.32), kreis(BS, 3.7, .62, 'putz', .12)], lai='putz', giebel=FI - TR)
    ec = [(BS, Y1), (BS * .48, Y1 + 2.0), (-BS * .48, Y1 + 2.0), (-BS, Y1)]
    for i, (a, b) in enumerate(zip(ec, ec[1:])):
        B.wand(a, b, TR, 'putz', [f(math.dist(a, b) / 2)] if i != 1 else [], lai='putz', ecke=.02)
    ue, yf = .5, Y1 - .2
    dz = (FI - TR) / BS * ue
    for s in (-1, 1):
        p = [(s * (BS + ue), Y0 - .6, TR - dz), (s * (BS + ue), Y1 + .1, TR - dz), (0, yf, FI + .05), (0, Y0 - .6, FI + .05)]
        B.dach(p[::s], (0, 3) if s > 0 else (2, 3), d=.1)
    d = [(BS + ue, Y1 + .1), (BS * .48 + .26, Y1 + 2.0 + ue), (-BS * .48 - .26, Y1 + 2.0 + ue), (-BS - ue, Y1 + .1)]
    for a, b in zip(d, d[1:]):
        B.dach([(*a, TR - dz), (*b, TR - dz), (0, yf, FI + .05)], (0,), d=.1)
    if st == 0:
        B.first((0, Y0 - .62, FI + .05), (0, yf, FI + .05), 'dach', .11)
        for x, z in ((BS - .1, TR - .16), (-BS + .1, TR - .16), (0, FI - .42)):  # Pfettenköpfe unter dem Vordach
            N.quader(x - .08, Y0 - .55, z - .1, x + .08, Y0, z + .1, 'laden', ohne='n')
    # Dachreiter mit Glocke und spitzem Helm
    t, ry, z0, z1 = .55, Y0 + .75, FI - .75, FI + 1.55
    q = [(-t, ry - t), (t, ry - t), (t, ry + t), (-t, ry + t)]
    for i in range(4):
        B.wand(q[i], q[(i + 1) % 4], z1, 'schalung', [rund(t, FI + .55, .5, .4, fuell='dunkel', gewaende=None, tief=.12)], z0=z0, lai='schalung')
    e = t + .2
    ek = [(-e, ry - e, z1 - .08), (e, ry - e, z1 - .08), (e, ry + e, z1 - .08), (-e, ry + e, z1 - .08)]
    m = [(x * .52, ry + (y - ry) * .52, z1 + .5) for x, y, _ in ek]
    for k in range(4):
        N.schraeg([ek[k], ek[(k + 1) % 4], m[(k + 1) % 4], m[k]], 'dach')
        N.schraeg([m[k], m[(k + 1) % 4], (0, ry, z1 + 2.6)], 'dach')
    N.flaeche(ek[::-1], 'unter')
    B.kreuz(0, ry, z1 + 2.7, .95, 'blei', .09)
    N.quader(-.95, Y0 - .55, UNTEN, .95, Y0 + .02, .1, 'stein', ohne='un')
    N.schiebe(0., -(Y0 + Y1 + 2.) / 2)
    return N


# ---------- Backen ----------
DEHN = {'b': [.6, 1.6], 't': [.6, 1.6], 'h': [.6, 1.4]}


def backe(kennung, name, lib, aus, form, werk, atlas=(2048, 1024, 512), gross=1.6, kaefig=(.05, .15, .6), **meta):
    M = Mal(kennung, lib, aus, name=name, art='typ', atlas=atlas, gross=gross, glatt=30., orm=True)
    werk(M)
    for st in (0, 1, 2):
        M.stufe(st, form(M, '%s%d' % (kennung, st), st), kaefig=kaefig[st])
    M.fertig(gleich=False, vorn='-y', dehnbar=DEHN, **meta)


# Werkstoffe, die mehrere Typen brauchen
ROM_ZIEGEL = lambda M: lambda n: M.foto(n, 'Bricks094', 1.8, hell=.24, farbe=(1.42, .95, .66), schmutz=.4, var=.13, streifen=.35, moos=.08, patina=.2, kante=.012, dreck=(.13, .10, .075))
MOENCH = lambda M: lambda n: M.foto(n, 'clay_roof_tiles_02', 2.5, hell=.24, farbe=(1.42, .95, .66), schmutz=.35, var=.14, streifen=.2, patina=.3, kante=.01, dreck=(.12, .10, .075), dichte=.9)  # Mönch und Nonne
SCHIEFER = lambda M: lambda n: M.foto(n, 'grey_roof_tiles_02', 2.2, einfarbig=True, hell=.105, farbe=(.94, 1., 1.10), schmutz=.35, var=.2, streifen=.5, patina=.4, kante=.01, dreck=(.05, .058, .035))


def kirche_zwiebel(lib, aus):
    backe('kirche_zwiebel', 'Barockkirche mit Zwiebelturm', lib, aus, zwiebel,
          lambda M: stoffe(M, 'putz', 'fasche', 'stein', 'dach', 'first', 'unter', 'kupfer', 'blei', 'glas', 'holz', 'laden', 'dunkel', 'uhr', 'gold'),
          b=16.3, t=32.6, h=44.1, hinweis='Turm im Norden des Chors (-x)')


def kirche_campanile(lib, aus):
    def werk(M):
        stoffe(M, 'marmor', 'ziegel', 'stein', 'dach', 'first', 'unter', 'blei', 'glas', 'holz', 'laden', 'dunkel', ziegel=ROM_ZIEGEL(M), dach=MOENCH(M),
               marmor=lambda n: M.foto(n, 'sandstone_blocks_08', 3.0, einfarbig=True, hell=.50, farbe=(1.08, 1., .86), schmutz=.5, var=.09, streifen=.45, moos=.1, patina=.16, kante=.012, dreck=(.19, .165, .125)))
    backe('kirche_campanile', 'Basilika mit Glockenturm', lib, aus, campanile, werk, b=18.4, t=31., h=31.4, hinweis='Glockenturm im Südosten neben der Apsis (+x, +y)')


def kirche_orthodox(lib, aus):
    def werk(M):
        lagen = lambda k, c: k.mix(k.spanne(k.math('SINE', k.mal(k.z, 2 * math.pi / .56)), .86, .97, 0, .85, weich=True), c, (.32, .13, .075))  # alle 56 cm eine Lage flacher Ziegel zwischen den Steinen
        stoffe(M, 'mauer', 'ziegel', 'marmor', 'stein', 'dach', 'kuppel', 'first', 'unter', 'blei', 'glas', 'holz', 'laden', dach=MOENCH(M),
               mauer=lambda n: M.foto(n, 'white_sandstone_blocks_02', 2.0, hell=.40, farbe=(1.16, 1., .78), schmutz=.45, var=.12, streifen=.3, moos=.05, patina=.15, kante=.012, dreck=(.2, .165, .115), mehr=lagen),
               ziegel=lambda n: M.foto(n, 'Bricks094', 1.8, hell=.22, farbe=(1.55, .92, .62), schmutz=.4, var=.13, streifen=.25, kante=.01, dreck=(.13, .10, .075)),
               marmor=lambda n: M.farbton(n, (.56, .53, .47), rau=.6, schmutz=.5, var=.1, streifen=.3, kante=.01),
               kuppel=lambda n: M.farbton(n, (.33, .165, .095), rau=.85, schmutz=.45, var=.2, streifen=.3, kante=.01, dichte=1.4))
    backe('kirche_orthodox', 'Kreuzkuppelkirche', lib, aus, orthodox, werk, gross=1.2, b=10.6, t=16.0, h=14.6, hinweis='drei Apsiden im Osten (+y), Vorhalle im Westen')


def kirche_romanisch(lib, aus):
    def werk(M):
        stoffe(M, 'quader', 'stein', 'dach', 'first', 'unter', 'blei', 'glas', 'holz', 'laden', 'dunkel', dach=SCHIEFER(M),
               quader=lambda n: M.foto(n, 'large_sandstone_blocks_01', 2.4, hell=.30, farbe=(1.14, 1., .80), schmutz=.45, var=.13, streifen=.35, moos=.15, patina=.22, kante=.012, dreck=(.15, .125, .09)),
               first=lambda n: M.farbton(n, (.13, .14, .15), rau=.6, schmutz=.4, var=.15, streifen=.3, kante=0))
    backe('kirche_romanisch', 'Romanische Kirche', lib, aus, romanisch, werk, b=15.2, t=32.2, h=31.6, hinweis='Westturm mit Rautendach')


def kapelle_typ(lib, aus):
    def werk(M):
        stoffe(M, 'putz', 'stein', 'dach', 'unter', 'schalung', 'blei', 'glas', 'holz', 'laden', 'dunkel',
               dach=lambda n: M.foto(n, 'roof_slates_02', 3.0, einfarbig=True, hell=.17, farbe=(1.10, 1., .88), schmutz=.4, var=.18, streifen=.4, moos=.1, patina=.3, kante=.008, dreck=(.07, .065, .045), dichte=1.2),
               schalung=lambda n: M.foto(n, 'weathered_planks', 1.6, einfarbig=True, hell=.15, farbe=(1.3, 1., .74), schmutz=.4, var=.15, streifen=.3, kante=.008))
    backe('kapelle', 'Kapelle', lib, aus, kapelle, werk, atlas=(1024, 512, 256), gross=1., kaefig=(.03, .1, .3), b=5.0, t=8.0, h=11.4)


ALLE = {'kirche_zwiebel': kirche_zwiebel, 'kirche_campanile': kirche_campanile, 'kirche_orthodox': kirche_orthodox, 'kirche_romanisch': kirche_romanisch, 'kapelle': kapelle_typ}

if __name__ == '__main__':
    a = argumente()
    for n in a[2:] or ALLE:
        ALLE[n](a[0], a[1])
