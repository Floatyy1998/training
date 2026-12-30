# Lissabon (Strecke lissabon): Praça do Comércio mit Triumphbogen, Rossio-Säule und Theater D. Maria II, Elevador de Santa Justa, Carmo-Ruine, Sé, Castelo de São Jorge, gelber Tramwagen der Linie 28.
# Maße: Umrisse aus OpenStreetMap, Höhen an Fotos in S/iberia/ref abgegriffen (nur angesehen). Achsen je Bau in der Kommentarzeile der Funktion; z = 0 Boden.
# Aufruf: blender -b --factory-startup -P mark_lissabon.py -- <Texturensammlung> <Ausgabeordner> [funktion,…]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente, zufall  # noqa: E402
from mark_bau import Figuren, balustrade, docken, eckig, front, gebaelk, giebelfeld, punkte_von, saeule, welt  # noqa: E402
from typ_kirchen import Bau, rund  # noqa: E402

F = -2.6                                                         # so tief reichen Wände in den Boden (Hang)
BAIXA = -17.                                                     # Richtung der Rua Augusta (343 Grad)


# ---------- gemeinsame Bausteine (auch für mark_madrid.py und mark_marrakesch.py) ----------
def rechteck(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def seite(x0, y0, x1, y1, s):
    """Wand a -> b der Seite s, w, n, e eines Rechtecks, außen rechts der Laufrichtung"""
    r = rechteck(x0, y0, x1, y1)
    i = 'senw'.index(s)
    return r[i], r[(i + 1) % 4]


def walm(B, x0, y0, x1, y1, z0, z1, tief, mat='dach', oben='dach'):
    """Walmdach: vier Schrägen bis tief m nach innen, dann eine flache Mitte (von unten nie zu sehen)"""
    t = min(tief, (x1 - x0) / 2, (y1 - y0) / 2)
    a, i = rechteck(x0, y0, x1, y1), rechteck(x0 + t, y0 + t, x1 - t, y1 - t)
    for k in range(4):
        j = (k + 1) % 4
        p = [(*a[k], z0), (*a[j], z0), (*i[j], z1), (*i[k], z1)]
        if math.dist(i[k], i[j]) < .02:
            p = p[:3]
        B.N.schraeg(p, mat)
    if x1 - x0 > 2 * t + .02 and y1 - y0 > 2 * t + .02:
        B.N.flaeche([(x, y, z1) for x, y in i], oben)


def tafel(B, a, b, u, z, w, h, mat, v=.05):
    """Flache Scheibe vor der Wand a -> b, Mitte unten u, z"""
    P = B.lage(a, b)
    B.N.flaeche([P(u - w / 2, z, v), P(u + w / 2, z, v), P(u + w / 2, z + h, v), P(u - w / 2, z + h, v)], mat)


def scheibe(B, a, b, u, z, r, mat, v=.05, n=16, ring=None):
    P = B.lage(a, b)
    k = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    B.N.flaeche([P(u + c * r, z + s * r, v) for c, s in k], mat)
    if ring:
        for (c, s), (d, t) in zip(k, k[1:] + k[:1]):
            B.N.flaeche([P(u + c * r, z + s * r, v + .08), P(u + c * r * 1.2, z + s * r * 1.2, v + .08), P(u + d * r * 1.2, z + t * r * 1.2, v + .08), P(u + d * r, z + t * r, v + .08)], ring)


class Gestalten(Figuren):
    """Standbilder aus beliebigen CC0-Scans: gestalt(kennung, x, y, z, hoch, blick). blick 0 = nach -y, 90 = nach +x. Je Scan auf Höhe hoch gebracht, Füße auf z"""

    def gestalt(self, kennung, x, y, z, hoch, blick=0., breit=1.):
        self.orte.append((x, y, z, hoch, blick, (kennung, breit)))

    def figur(self, x, y, z, hoch=2.6, blick=0., breit=1.):
        self.gestalt('kas252', x, y, z, hoch, blick, breit)

    def _stelle(self, N, orte, dreiecke):
        import numpy as np
        form = {}
        for x, y, z, h, w, (ken, br) in orte:
            if ken not in form:
                co, ec = punkte_von(self.M, ken, dreiecke)
                lo, hi = co.min(0), co.max(0)
                form[ken] = ((co - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]) / (hi[2] - lo[2]), ec)
            co, ec = form[ken]
            c, s = math.cos(math.radians(w)), math.sin(math.radians(w))
            sp = -1 if br < 0 else 1
            u, v, k = co[:, 0] * h * br, co[:, 1] * h * abs(br), co[:, 2] * h
            basis = len(N.v)
            N.v.extend(map(tuple, np.stack([x + u * c - v * s, y + u * s + v * c, z + k], 1).tolist()))
            N.f.extend((e, self.mat, None, -1, False, None) for e in (basis + (ec if sp > 0 else ec[:, ::-1])).tolist())

    def netz(self, st):
        if getattr(self.M, 'probe', False):
            self.orte = [(x, y, z, h, w, b) for x, y, z, h, w, b in self.orte]
        return super().netz(st)


def zinnen(B, a, b, z, mat, b0=1.1, luecke=.8, h=1., d=.5, spitz=0.):
    """Zinnenreihe auf der Wand a -> b; nur nah, sonst ein durchgehender Streifen halber Höhe. spitz: Zinnen enden als kleine Pyramide"""
    L = math.dist(a, b)
    if B.st:
        B.kasten(a, b, 0, L, z, z + h * .6, -d, 0, mat, ohne='u')
        return
    n = max(1, round((L + luecke) / (b0 + luecke)))
    w = L / n
    P = B.lage(a, b)
    for i in range(n):
        u0, u1 = i * w + (w - b0) / 2, i * w + (w + b0) / 2
        B.kasten(a, b, u0, u1, z, z + h, -d, 0, mat, ohne='uo' if spitz else 'u')
        if spitz:
            t = P((u0 + u1) / 2, z + h + spitz, -d / 2)
            q = [P(u0, z + h, 0), P(u1, z + h, 0), P(u1, z + h, -d), P(u0, z + h, -d)]
            for k in range(4):
                B.N.flaeche([q[k], q[(k + 1) % 4], t], mat)


def stoffe(M, **mehr):
    """Lissabon: heller Lioz-Kalkstein, ockergelber und heller Putz, Mönch-und-Nonne-Ziegel, schwarzes Eisen"""
    M.foto('stein', 'sandstone_blocks_05', 2.6, einfarbig=True, hell=.49, farbe=(1.07, 1., .86), schmutz=.35, var=.1, streifen=.35, patina=.12, dreck=(.22, .19, .15), nk=.6)
    M.foto('gelb', 'plastered_wall', 2.5, einfarbig=True, hell=.36, farbe=(1.72, 1., .17), schmutz=.3, var=.07, streifen=.3, dreck=(.30, .20, .08))
    M.foto('putz', 'plastered_wall', 2.5, einfarbig=True, hell=.55, farbe=(1.06, 1., .88), schmutz=.35, var=.07, streifen=.35, dreck=(.26, .23, .18))
    M.foto('dach', 'clay_roof_tiles_02', 2.5, einfarbig=True, hell=.15, farbe=(1.75, 1., .66), schmutz=.4, var=.16, patina=.2, streifen=.2)
    M.farbton('glas', (.020, .026, .034), rau=.08, glanz=1.)
    M.farbton('dunkel', (.016, .015, .014), rau=.9)
    M.farbton('weiss', (.60, .58, .53), rau=.5)
    M.farbton('tuer', (.045, .075, .055), rau=.5)
    M.foto('eisen', 'Metal035', 1., einfarbig=True, hell=.03, farbe=(.95, 1., .98), gitter=(3, .16, .16, 0.))
    docken(M, hell=.42, farbe=(1.07, 1., .86))


def abschluss(M, netze, kaefig=(.12, .5, 1.6)):
    for st in (0, 1, 2):
        M.stufe(st, netze(st), kaefig=kaefig[st])


# ---------- Praça do Comércio ----------
def arkade(B, a, b, n, tief=4.4, stein=0):
    """Pombalinische Platzfront: Bogengang, darüber gelb verputzt mit Balkontüren und Mezzanin, Gesims und Balustrade; n Achsen zu 4 m. stein: Achsen am Anfang (+) oder Ende (-) ganz aus Stein"""
    st, L = B.st, math.dist(a, b)
    w = L / n
    P = B.lage(a, b)
    bg = lambda i, u: dict(u=u, z=F, b=2.9, h=3. - F, bogen='rund', fuell=None if st == 0 else 'dunkel', tief=.95 if st == 0 else .5, fein=4 if st == 0 else 2)
    front(B, a, b, F, 5.15, 'stein', n, bg, offen=True, sockel=False)
    if st == 0:                                                   # Gang dahinter: Rückwand, Decke, Stirnen
        B.N.flaeche([P(0, F, -tief), P(L, F, -tief), P(L, 5., -tief), P(0, 5., -tief)], 'gelb')
        B.N.flaeche([P(0, 4.9, -tief), P(L, 4.9, -tief), P(L, 4.9, -.9), P(0, 4.9, -.9)], 'putz')
        B.N.flaeche([P(.05, F, -.9), P(.05, F, -tief), P(.05, 5., -tief), P(.05, 5., -.9)], 'putz')
        B.N.flaeche([P(L - .05, F, -tief), P(L - .05, F, -.9), P(L - .05, 5., -.9), P(L - .05, 5., -tief)], 'putz')
        for i in range(n):
            tafel(B, P(0, 0, -tief)[:2], P(L, 0, -tief)[:2], (i + .5) * w, 0, 1.5, 3.1, 'tuer', .03)
    fe = lambda i, u: [eckig(u, 5.75, 1.2, 2.95, tief=.28, rahmen=.24, sprosse='weiss'), eckig(u, 9.95, 1.2, 1.35, tief=.28, rahmen=.22, sprosse='weiss')]
    front(B, a, b, 5.15, 12.5, 'gelb', n, fe)
    if st == 0:
        for i in range(n):
            u = (i + .5) * w
            B.kasten(a, b, u - .95, u + .95, 5.55, 5.7, 0, .55, 'stein')
            B.N.flaeche([P(u - .92, 5.7, .5), P(u + .92, 5.7, .5), P(u + .92, 6.7, .5), P(u - .92, 6.7, .5)], 'eisen', uv=[(0, 0), (1.84, 0), (1.84, 1), (0, 1)])
    if st < 2:
        B.kasten(a, b, 0, L, 5.0, 5.4, 0, .18, 'stein')
        B.kasten(a, b, 0, L, 12.2, 12.55, 0, .16, 'stein')
        B.kasten(a, b, 0, L, 12.55, 13.0, 0, .5, 'stein')
        for u in (0., L) if not stein else ():
            B.kasten(a, b, max(0, u - .9), min(L, u + .9), 5.4, 12.2, 0, .12, 'stein', ohne='uo')
    if stein:                                                     # Eckachse am Bogen: Steinfeld mit zwei Wandpfeilern
        u0, u1 = (0., w) if stein > 0 else (L - w, L)
        B.kasten(a, b, u0, u1, 5.4, 12.2, 0, .1, 'stein', ohne='uo')
        if st == 0:
            tafel(B, a, b, (u0 + u1) / 2, 5.75, 1.2, 2.95, 'glas', .13)
            for u in (u0 + .4, u1 - .4):
                B.kasten(a, b, u - .38, u + .38, 0., 12.3, 0, .42, 'stein')
    balustrade(B, [a, b], 13.0, 1.15, 'stein', zu=False, feld=w)


def strassenfront(B, a, b, n, z1=13., mat='gelb', laden=True):
    """Hausfront zur Straße: Erdgeschoss aus Stein mit Türen, zwei Geschosse Fenster"""
    st, L = B.st, math.dist(a, b)
    front(B, a, b, F, 5.15, 'stein', n, lambda i, u: eckig(u, F, 1.9, 3.7 - F, fuell='tuer' if (i + 1) % 3 else 'glas', rahmen=.2) if laden else None, sockel=False)
    front(B, a, b, 5.15, z1, mat, n, lambda i, u: [eckig(u, 5.75, 1.15, 2.5, rahmen=.2, sprosse='weiss'), eckig(u, 9.7, 1.15, 1.7, rahmen=.2, sprosse='weiss')])
    if st < 2:
        B.kasten(a, b, 0, L, 5.0, 5.35, 0, .15, 'stein')
        B.kasten(a, b, 0, L, z1 - .5, z1, 0, .45, 'stein')


def platzhaus(B, x0, y0, x1, y1, wie, dach=(8., 3.3), ab=None):
    """Baublock am Platz; wie: je Seite 'A' Bogengang, 'S' Straßenfront, 'W' glatte Wand. ab: Ost- und Westseite beginnen erst dort (davor steht der Bogen)"""
    for s, art in wie.items():
        a, b = seite(x0, y0 if ab is None or s not in ab[1] else ab[0], x1, y1, s)
        n = max(1, round(math.dist(a, b) / 4.))
        if art[0] == 'A':
            arkade(B, a, b, n, stein={'+': 1, '-': -1}.get(art[1:], 0))
        elif art[0] == 'S':
            strassenfront(B, a, b, n)
        else:
            B.N.wand(a, b, F, 13., 'putz', plan=B.M.plan((b[1] - a[1], a[0] - b[0], 0.)))
    walm(B, x0 + .4, y0 + .4, x1 - .4, y1 - .4, 13., 13. + dach[1], dach[0])


def torturm(B, x0, y0, x1, y1):
    """Torreão an der Flussseite: weißer Eckbau mit Pilastern, drei Geschosse, Balustrade"""
    st = B.st
    for s in 'senw':
        a, b = seite(x0, y0, x1, y1, s)
        L = math.dist(a, b)
        n = 4 if L < 18 else 5
        w = (L - 1.6) / n
        front(B, a, b, F, 5.15, 'stein', n, lambda i, u: dict(u=u, z=F, b=2.5, h=3.1 - F, bogen='rund', fuell='dunkel', tief=.8, fein=4 if st == 0 else 2), rand=.8, offen=True, sockel=False)
        front(B, a, b, 5.15, 18.6, 'stein', n, lambda i, u: [eckig(u, 6., 1.5, 3.6, rahmen=.26, sprosse='weiss'), eckig(u, 12.6, 1.5, 2.6, rahmen=.26, sprosse='weiss')], rand=.8, pfeiler=.75, vor=.25)
        if st < 2:
            B.kasten(a, b, -.1, L + .1, 5., 5.5, 0, .4, 'stein')
            B.kasten(a, b, -.1, L + .1, 11.2, 11.6, 0, .35, 'stein')
    r = rechteck(x0, y0, x1, y1)
    gebaelk(B, r, 18.6, 1.6, .8)
    balustrade(B, r, 20.2, 1.2)
    walm(B, x0 + .6, y0 + .6, x1 - .6, y1 - .6, 20.2, 24., 9.)


def bogen(B, G):
    """Arco da Rua Augusta: Säulenpaare auf Postamenten, hoher Mittelbau mit Wappen, Gruppe der Glorie. Achse x = 0, Durchgang in y von -2 bis 12.4, 8,4 m breit"""
    N, st = B.N, B.st
    W, y0, y1 = 9.05, -2., 12.4
    loch = dict(u=W, z=F, b=8.4, h=13. - F, bogen='rund', fuell=None, tief=y1 - y0, gewaende='stein', rahmen=.75, fein=(9, 6, 3)[st])
    a, b = (-W, y0), (W, y0)
    N.wand(a, b, F, 25.1, 'stein', [loch], tiefe=y1 - y0, plan=B.M.plan((0, -1, 0)), fein=(9, 6, 3)[st])
    N.wand((W, y1), (-W, y1), F, 25.1, 'stein', [{**loch, 'tief': .02}], tiefe=.02, plan=B.M.plan((0, 1, 0)), fein=(9, 6, 3)[st])
    for s in 'ew':
        N.wand(*seite(-W, y0, W, y1, s), F, 25.1, 'stein')
        x = sorted((W * (1 if s == 'e' else -1), 10.15 * (1 if s == 'e' else -1)))
        N.quader(x[0], y0, F, x[1], y1, 12.6, 'stein', ohne='u' + ('w' if s == 'e' else 'e'))
    # Gebälk über den Säulen, links und rechts des Bogens
    for s in (-1, 1):
        pfad = [(10.15, y1), (10.15, y0), (8.75, y0), (8.75, -4.15), (4.75, -4.15), (4.75, y0 + .02)]
        pfad = [(s * x, y) for x, y in pfad]
        gebaelk(B, pfad if s < 0 else pfad[::-1], 10.4, 2.2, .7, zu=False)
        x0, x1 = sorted((s * 4.75, s * 8.75))
        N.quader(x0, -4.15, 10.4, x1, y0, 12.6, 'stein', ohne='n')
        N.quader(x0 - .1, -4.3, F, x1 + .1, y0, 1.7, 'stein', ohne='un')
        if st < 2:
            N.quader(x0 - .25, -4.45, 1.45, x1 + .25, y0, 1.75, 'stein', ohne='n')
        for x in (5.75, 7.75):
            saeule(B, s * x, -3.2, 1.7, 8.7, .66)
        saeule(B, s * 9.55, -2.35, 1.7, 8.7, .55) if st == 0 else None
        # Postamente und Wandpfeiler des Obergeschosses, Figuren davor
        x0, x1 = sorted((s * 5.2, s * 8.5))
        N.quader(x0, -3.9, 12.6, x1, y0, 16.4, 'stein', ohne='un')
        N.quader(*sorted((s * 9.05, s * 10.1))[:1], y0, 12.6, sorted((s * 9.05, s * 10.1))[1], 3., 16.4, 'stein', ohne='u' + ('w' if s > 0 else 'e'))
        if st < 2:
            N.quader(x0 - .15, -4.05, 16., x1 + .15, y0, 16.4, 'stein', ohne='n')
            for x in (5.35, 8.35):
                N.quader(s * x - .5, y0 - .35, 16.4, s * x + .5, y0, 23.2, 'stein', ohne='n')
        G.figur(s * 6.85, -3., 16.4, 4.6, 0)
        G.figur(s * 9.6, -.9, 16.4, 4.1, 45 * s)
        G.gestalt('kas250' if s < 0 else 'kas202', s * 12.6, 1.6, 14.4, 3.6, 25 * s, 1.35)   # Flussgötter Tejo und Douro
        N.quader(*[min(s * 10.15, s * 15.4), -.1, 13.], *[max(s * 10.15, s * 15.4), 3.4, 14.4], 'stein', ohne='u')
    gebaelk(B, [(-W, y0 - .35), (W, y0 - .35), (W, y1), (-W, y1)], 23.2, 1.9, .9)
    N.flaeche([(-W, y0 - .3, 25.09), (W, y0 - .3, 25.09), (W, y1, 25.09), (-W, y1, 25.09)], 'stein')
    N.quader(-W + .7, y0 + .1, 25.1, W - .7, y1 - .5, 26.7, 'stein', ohne='u')
    N.quader(-4.4, -1.6, 26.7, 4.4, 4., 27.3, 'stein', ohne='u')
    N.quader(-2., -1.2, 27.3, 2., 3.2, 28.6, 'stein', ohne='u')
    G.figur(0, .8, 28.6, 6.2, 0, 1.25)
    G.gestalt('kas202', -3.2, .3, 27.3, 4., -20, 1.1)
    G.gestalt('kas250', 3.2, .3, 27.3, 4., 20, 1.1)
    # Wappen über dem Bogen: Schild, Krone, Zweige
    if st < 2:
        P = B.lage(a, b)
        schild = [(-1., 21.7), (-1.05, 20.4), (-.7, 19.5), (0, 19.), (.7, 19.5), (1.05, 20.4), (1., 21.7)]
        N.flaeche([P(W + x, z, .5) for x, z in schild], 'stein')
        for (x, z), (u, v) in zip(schild, schild[1:] + schild[:1]):
            N.flaeche([P(W + x * 1.35, 20.4 + (z - 20.4) * 1.3, .02), P(W + u * 1.35, 20.4 + (v - 20.4) * 1.3, .02), P(W + u, v, .5), P(W + x, z, .5)], 'stein')
        if st == 0:
            r = zufall(7)
            for i in range(46):                                  # Lorbeer und Palmzweige als Büschel
                s, k = (-1 if i % 2 else 1), i // 2 / 22
                g = -1.25 + 2.6 * k
                x, z = s * (1.75 + 1.3 * math.cos(g) + float(r.uniform(-.2, .2))), 20.6 + 2.1 * math.sin(g) + float(r.uniform(-.2, .2))
                q = float(r.uniform(.3, .5))
                c, h = P(W + x, z, .42), [P(W + x + q * math.cos(t), z + q * 1.25 * math.sin(t), .0) for t in (0, 1.26, 2.51, 3.77, 5.03)]
                for e in range(5):
                    N.flaeche([h[e], h[(e + 1) % 5], c], 'stein')
            for x in (-.6, 0, .6):
                N.dreh([(.32, 21.9), (.42, 22.3), (.3, 22.8), (0, 23.)], 'stein', n=6, mitte=(x, y0 - .3), zu=False)
        # Rückseite zur Rua Augusta: Uhr
        scheibe(B, (W, y1), (-W, y1), W, 20.6, 1.25, 'weiss', .1, 20 if st == 0 else 10, 'stein')
        if st == 0:
            for g, l in ((.5, .75), (2.6, 1.05)):
                Q = B.lage((W, y1), (-W, y1))
                N.flaeche([Q(W + l * math.cos(g), 20.6 + l * math.sin(g), .14), Q(W - .06 * math.sin(g), 20.6 + .06 * math.cos(g), .14), Q(W + .06 * math.sin(g), 20.6 - .06 * math.cos(g), .14)], 'dunkel')


LA, LO = 38.7084, -9.1368                                        # Achse des Bogens, y = 0 an der Platzfront


def praca_ebene():
    """Der Platz fällt im Höhenmodell um 7 m (Dächer der Baixa). Hier fast eben, zur Rua Augusta und zum Fluss läuft er aus. Höhe je Ringpunkt"""
    w = welt(LA, LO, BAIXA)
    ring = [(-94, -128, 9.3), (94, -128, 9.3), (94, -13, 12.3), (62, -1, 12.6), (12, -1, 12.6), (8, 14, 13.5), (-8, 14, 13.5), (-12, -1, 12.6), (-62, -1, 12.6), (-94, -13, 12.3)]
    return dict(ring=[w(x, y) for x, y, _ in ring], hoehe=[h for *_, h in ring], rand=2., saum=30.)


def rua_augusta_arch(lib, aus):
    """x Ost entlang der Platzfront, y Rua Augusta (nord -17); die Strecke läuft auf x = 0 durch den Bogen"""
    M = Mal('rua-augusta-arch', lib, aus, name='Arco da Rua Augusta', gross=1.6, orm=True, atlas=(2048, 1024, 512))
    stoffe(M)
    G = Gestalten(M, 'stein', (620, 130, 0))

    def netze(st):
        B = Bau(M, 'arco%d' % st, st)
        bogen(B, G)
        platzhaus(B, -65.2, .3, -10.15, 44.1, dict(s='A-', e='S', n='S', w='S'), ab=(12.4, 'e'))
        platzhaus(B, 10.15, .3, 65.2, 44.1, dict(s='A+', e='S', n='S', w='S'), ab=(12.4, 'w'))
        return [B.N, G.netz(st)]
    abschluss(M, netze)
    w = welt(LA, LO, BAIXA)
    M.fertig(LA, LO, BAIXA, name_lokal='Arco da Rua Augusta', wikidata='Q1277225', sicht=5000, front=163., hoehe=12.6, deckt=['rua-augusta-arch'],
             grund=[w(*p) for p in ((-66, -1), (-10.5, -1), (-10.5, -5), (10.5, -5), (10.5, -1), (66, -1), (66, 45), (-66, 45))], eben=[praca_ebene()],
             enge=[dict(a=w(0, -5), b=w(0, 14), frei=3.9, hoch=12.)])


def praca_do_comercio(lib, aus):
    """Ost- und Westflügel des Platzes mit den Ecktürmen am Fluss, das Reiterdenkmal steht für sich"""
    M = Mal('praca-do-comercio', lib, aus, name='Praça do Comércio', gross=1.6, orm=True, atlas=(2048, 1024, 512))
    stoffe(M)

    def netze(st):
        B = Bau(M, 'praca%d' % st, st)
        platzhaus(B, -111.7, -127., -95.6, -41.5, dict(e='A', w='W'), (6., 3.))
        platzhaus(B, -279., -41.5, -95.6, -12.8, dict(e='A', n='S', w='W', s='W'))
        platzhaus(B, 96.4, -125.6, 142., -12., dict(w='A', n='S', e='W', s='W'))
        torturm(B, -112.2, -145.6, -95.2, -127.)
        torturm(B, 96., -144.6, 113., -125.6)
        return [B.N]
    abschluss(M, netze)
    w = welt(LA, LO, BAIXA)
    M.fertig(LA, LO, BAIXA, name_lokal='Praça do Comércio', wikidata='Q1140478', sicht=2500, hoehe=11.2,
             grund=[w(*p) for p in ((-95, -146), (-112.5, -146), (-112.5, -96), (-165, -96), (-165, -53), (-221, -53), (-221, -42), (-280, -42), (-280, -9.5), (-95, -12))],
             weg=[[w(*p) for p in rechteck(95.8, -145, 143, -11)]])


# ---------- Reiterdenkmal José I ----------
def reitstand(M, netz, pferde, st, x, y, z, k, mat='gruen', drehe=0.):
    """Ross und Reiter aus mark_paris3.reiter() auf einen Sockel setzen: k facher Maßstab, Blick nach -y, dann um drehe Grad"""
    for j, (ob, n) in enumerate(pferde):
        if n[st]:
            m = netz.marke()
            netz.aus(M.dezimiere(ob, n[st], 'r%d_%d' % (st, j)), mat)
            netz.v[m:] = [(a * k, b * k, c * k + z) for a, b, c in netz.v[m:]]
            netz.drehe(drehe, ab=m)
            netz.schiebe(x, y, 0, ab=m)


def pferde_von(M, faktor=1.):
    if getattr(M, 'probe', False):
        return []
    from mark_paris3 import reiter
    return [(ob, tuple(int(q * faktor) for q in n)) for ob, n in reiter(M)]


def statue_jose(lib, aus):
    """Dom José I zu Pferd, Blick zum Fluss (-y); hoher Sockel aus Lioz mit zwei Figurengruppen, runder Unterbau. nord -17"""
    M = Mal('statue-of-jose-i-of-portugal', lib, aus, name='Dom José I', gross=1., orm=True, atlas=(1024, 512, 256))
    stoffe(M)
    M.farbton('gruen', (.13, .20, .16), rau=.55, schmutz=.5, var=.16, streifen=.6, kante=0, dichte=2.)
    G, pf = Gestalten(M, 'stein', (900, 160, 0)), pferde_von(M, 1.6)

    def netze(st):
        B = Bau(M, 'jose%d' % st, st)
        N = B.N
        for i, (r, z) in enumerate(((6.2, .25), (5.7, .5), (5.2, .75))):
            N.dreh([(r, F if i == 0 else z - .3), (r, z)], 'stein', n=(28, 14, 8)[st])
        N.quader(-2.9, -4.1, .75, 2.9, 4.1, 1.7, 'stein', ohne='u')
        N.quader(-1.9, -3.1, 1.7, 1.9, 3.1, 6.6, 'stein', ohne='uo')
        gebaelk(B, rechteck(-1.9, -3.1, 1.9, 3.1), 6.3, .75, .4, zahn=False)
        N.flaeche([(-1.9, -3.1, 7.05), (1.9, -3.1, 7.05), (1.9, 3.1, 7.05), (-1.9, 3.1, 7.05)], 'stein')
        if st < 2:
            for s in 'senw':
                a, b = seite(-1.9, -3.1, 1.9, 3.1, s)
                L = math.dist(a, b)
                B.kasten(a, b, .4, L - .4, 2.4, 5.7, 0, .12, 'stein')
        scheibe(B, (-1.9, -3.1), (1.9, -3.1), 1.9, 4.2, .8, 'gruen', .2, 14)
        for s in (-1, 1):
            G.gestalt('kas250', s * 3.3, 1.2, 1.7, 2.6, 90 * s, 1.1)
            G.figur(s * 3.1, -1.6, 1.7, 3.1, 90 * s)
        Q = M.netz('ross%d' % st)
        reitstand(M, Q, pf, st, 0, 0, 7.05, 2.25)
        if st == 2:                                              # fern: ein schlanker dunkler Körper
            Q.dreh([(1.1, 7.05), (1.5, 9.5), (.7, 11.5), (.3, 13.6), (0, 13.8)], 'gruen', n=5, sy=1.8)
        return [N, G.netz(st), Q]
    abschluss(M, netze, (.06, .2, .8))
    w = welt(LA, LO, BAIXA)
    p = w(-.2, -101.9)
    M.fertig(p[1], p[0], BAIXA, name_lokal='Dom José I', wikidata='Q18476235', sicht=900, front=163., grund=[welt(p[1], p[0], BAIXA)(6.8 * math.cos(i * .785), 6.8 * math.sin(i * .785)) for i in range(8)])


# ---------- Rossio ----------
ROSSIO = (38.713796, -9.139368, -18.)


def column_of_pedro(lib, aus):
    """Säule Dom Pedro IV auf dem Rossio: Stufen, Sockel mit vier sitzenden Tugenden, korinthische Säule, Bronzefigur; 27,5 m. Die Strecke läuft 10 m westlich vorbei. nord -18"""
    M = Mal('column-of-pedro-iv', lib, aus, name='Coluna de D. Pedro IV', gross=1., orm=True, atlas=(1024, 512, 256))
    stoffe(M)
    M.farbton('bronze', (.050, .060, .050), rau=.5, schmutz=.4, var=.12, streifen=.5, kante=0, dichte=2.)
    G, D = Gestalten(M, 'stein', (1100, 200, 0)), Gestalten(M, 'bronze', (1500, 260, 0))

    def netze(st):
        B = Bau(M, 'pedro%d' % st, st)
        N = B.N
        for i in range(3):                                       # Stufen, achteckig
            B.eck([(6.1 - i * .55, F if i == 0 else .25 * i), (6.1 - i * .55, .25 * (i + 1))], 'stein', (0, 0), 8, zu=True)
        N.quader(-3.5, -3.5, .75, 3.5, 3.5, 2.5, 'stein', ohne='u')
        N.quader(-2.5, -2.5, 2.5, 2.5, 2.5, 6.2, 'stein', ohne='uo')
        gebaelk(B, rechteck(-2.5, -2.5, 2.5, 2.5), 5.9, .8, .4, zahn=False)
        N.flaeche([(x, y, 6.7) for x, y in rechteck(-2.5, -2.5, 2.5, 2.5)], 'stein')
        if st < 2:
            gebaelk(B, rechteck(-3.5, -3.5, 3.5, 3.5), 2.15, .4, .2, zahn=False)
            for s in 'senw':
                a, b = seite(-2.5, -2.5, 2.5, 2.5, s)
                B.kasten(a, b, 1.1, 3.9, 3.2, 5.3, 0, .1, 'stein')
        n = (20, 10, 6)[st]
        N.quader(-1.6, -1.6, 6.7, 1.6, 1.6, 7.4, 'stein', ohne='u')
        N.dreh([(1.5, 7.4), (1.5, 7.7), (1.25, 7.9), (1.25, 10.9), (1.4, 11.1), (1.4, 11.4)] if st < 2 else [(1.35, 7.4), (1.35, 11.4)], 'stein', n=n, zu=False)
        if st == 0:                                              # kannelierter Schaft: Sternquerschnitt, vier Schüsse mit leichter Schwellung
            m = 40
            ring = lambda r, z: [N.punkt(((r - (.075 if i % 2 else 0)) * math.cos(2 * math.pi * i / m), (r - (.075 if i % 2 else 0)) * math.sin(2 * math.pi * i / m), z)) for i in range(m)]
            q = [ring(r, z) for r, z in ((1.12, 11.4), (1.1, 14.5), (1.02, 18.), (.93, 21.))]
            for u, o in zip(q, q[1:]):
                for i in range(m):
                    N.flaeche([u[i], u[(i + 1) % m], o[(i + 1) % m], o[i]], 'stein')
        else:
            N.dreh([(1.12, 11.4), (.93, 21.)], 'stein', n=n, zu=False)
        N.dreh([(.92, 20.98), (1.0, 21.2), (1.05, 21.9), (1.45, 22.9)], 'stein', n=n, zu=False)
        if st == 0:                                              # zwei Reihen Akanthusblätter
            for r0, r1, z0, h in ((1.02, 1.42, 21.2, .75), (1.05, 1.62, 21.8, .85)):
                for i in range(8):
                    g = 2 * math.pi * (i + (.5 if z0 > 21.5 else 0)) / 8
                    c, s = math.cos(g), math.sin(g)
                    T = lambda r, q, z: (c * r - s * q, s * r + c * q, z)
                    N.flaeche([T(r0, -.3, z0), T(r0, .3, z0), T(r0 + .1, .32, z0 + h * .7), T(r0 + .1, -.32, z0 + h * .7)], 'stein')
                    N.flaeche([T(r0 + .1, -.32, z0 + h * .7), T(r0 + .1, .32, z0 + h * .7), T(r1, .15, z0 + h), T(r1, -.15, z0 + h)], 'stein')
        N.quader(-1.45, -1.45, 22.85, 1.45, 1.45, 23.15, 'stein')
        N.dreh([(.95, 23.15), (.95, 24.1), (1.05, 24.2), (.6, 24.35)], 'stein', n=n, zu=True)
        for i in range(4):                                       # Klugheit, Gerechtigkeit, Stärke, Mäßigung an den Ecken
            g = 45 + 90 * i
            c, s = math.cos(math.radians(g)), math.sin(math.radians(g))
            G.gestalt('kas202' if i % 2 else 'kas250', 3.75 * c, 3.75 * s, 2.5, 2.7, g + 90, 1.1)
        D.figur(0, 0, 24.3, 3.3, 0)
        if st == 2:
            N.quader(-.45, -.4, 24.3, .45, .4, 27.4, 'bronze', ohne='u')
        return [N, G.netz(st), D.netz(st)]
    abschluss(M, netze, (.05, .2, .8))
    w = welt(*ROSSIO)
    M.fertig(ROSSIO[0], ROSSIO[1], ROSSIO[2], name_lokal='Coluna de D. Pedro IV', wikidata='Q5150196', sicht=2000, front=162.,
             grund=[w(6.6 * math.cos(i * .785 + .39), 6.6 * math.sin(i * .785 + .39)) for i in range(8)])   # kein eben: der Weg liegt hier geglättet 2 m höher, eine Ebene gäbe eine Stufe von 12 %


def rossio_brunnen(lib, aus):
    """Die beiden gleichen Bronzebrunnen des Rossio (Val d'Osne): rundes Becken, Seejungfrauen, zwei Schalen. Nord- und Südseite der Säule"""
    M = Mal('rossio-brunnen', lib, aus, name='Fontes do Rossio', gross=.8, orm=True, atlas=(1024, 512, 256))
    stoffe(M)
    M.farbton('bronze', (.055, .085, .070), rau=.5, schmutz=.45, var=.14, streifen=.5, kante=0, dichte=2.)
    M.farbton('wasser', (.05, .085, .085), rau=.06, glanz=1., schmutz=0, streifen=0)
    D = Gestalten(M, 'bronze', (900, 160, 0))

    def netze(st):
        N, n = M.netz('brunnen%d' % st), (32, 16, 10)[st]
        N.dreh([(6., F), (6., .12), (5.6, .2), (5.35, .35), (5.45, .8), (5.6, .92), (5.6, 1.02), (5.1, 1.02), (5., .6)] if st == 0 else [(5.8, F), (5.6, 1.0), (5.1, 1.0), (5., .6)], 'stein', n=n, zu=False)
        N.dreh([(0, .72), (5.05, .72)][::-1], 'wasser', n=n, zu=False)
        N.dreh([(1.5, .7), (1.3, 1.2), (.7, 1.5), (.55, 3.0), (.9, 3.3), (2.3, 3.6), (2.5, 3.85), (2.3, 3.85), (.5, 3.6), (.34, 3.9), (.3, 5.2), (.55, 5.4), (1.25, 5.65), (1.35, 5.85), (1.2, 5.85), (.3, 5.7), (.35, 6.1)] if st == 0 else [(1.3, .7), (.6, 1.5), (.55, 3.2), (2.5, 3.8), (.4, 3.6), (.3, 5.3), (1.3, 5.8), (.3, 6.1)], 'bronze', n=(20, 10, 6)[st], zu=False)
        for i in range(4):
            g = 90 * i + 45
            D.gestalt('kas202', 1.55 * math.cos(math.radians(g)), 1.55 * math.sin(math.radians(g)), 1.0, 1.7, g + 90)
        D.figur(0, 0, 6.05, 1.5, 0)
        return [N, D.netz(st)]
    abschluss(M, netze, (.04, .15, .5))
    w = welt(*ROSSIO)
    a, b = w(4, 36), w(4, -36)
    um = lambda p: [welt(p[1], p[0], ROSSIO[2])(6.2 * math.cos(i * .785), 6.2 * math.sin(i * .785)) for i in range(8)]
    M.fertig(a[1], a[0], ROSSIO[2], sicht=600, grund=um(a), auch=[{'id': 'rossio-brunnen-sued', 'name': 'Fontes do Rossio', 'lat': b[1], 'lon': b[0], 'nord': ROSSIO[2], 'grund': um(b)}])


def teatro(lib, aus):
    """Teatro Nacional D. Maria II an der Nordseite des Rossio: heller klassizistischer Bau, Portikus aus sechs ionischen Säulen mit Giebel, Gil Vicente auf dem First. -y = Rossio, nord -18"""
    M = Mal('teatro-nacional-d-maria-ii', lib, aus, name='Teatro Nacional D. Maria II', gross=1.4, orm=True, atlas=(2048, 1024, 512))
    stoffe(M)
    M.foto('fassade', 'plastered_wall', 2.5, einfarbig=True, hell=.52, farbe=(1.16, 1., .66), schmutz=.3, var=.07, streifen=.35, dreck=(.26, .22, .15))
    G = Gestalten(M, 'stein', (700, 140, 0))

    def netze(st):
        B = Bau(M, 'teatro%d' % st, st)
        N = B.N
        x, y0, y1 = 30.6, -14.7, 14.7
        for s in 'senw':
            a, b = seite(-x, y0, x, y1, s)
            n = 15 if s in 'sn' else 7
            fe = lambda i, u: [eckig(u, .7, 1.4, 3.3, rahmen=.24, sprosse='weiss'), eckig(u, 6.9, 1.4, 3.4, rahmen=.26, sprosse='weiss')] if not (s == 's' and 4 < i < 10) else [eckig(u, F, 1.9, 4.2 - F, fuell='tuer', rahmen=.25), eckig(u, 6.9, 1.4, 3.4, rahmen=.26, sprosse='weiss')]
            front(B, a, b, F, 12.2, 'fassade', n, fe, pfeiler=.55 if s in 'sn' else 0., vor=.14, pmat='stein', sockel=False)
            if st < 2:
                L = math.dist(a, b)
                B.kasten(a, b, 0, L, F, .55, 0, .12, 'stein')
                B.kasten(a, b, 0, L, 5.4, 5.9, 0, .2, 'stein')
        r = rechteck(-x, y0, x, y1)
        gebaelk(B, r, 12.2, 1.5, .7)
        balustrade(B, r, 13.7, 1.1)
        walm(B, -x + .6, y0 + .6, x - .6, y1 - .6, 13.7, 17.2, 7.)
        # Bühnenhaus und Saal ragen dahinter heraus
        N.quader(-11, -3, 13.7, 11, y1 - 1, 19., 'fassade', ohne='uo')
        gebaelk(B, rechteck(-11, -3, 11, y1 - 1), 18.4, .9, .4, zahn=False)
        walm(B, -11.2, -3.2, 11.2, y1 - .8, 19.2, 22.2, 7.)
        # Portikus
        px, py = 9.6, -20.2
        N.quader(-px - .8, py - .8, F, px + .8, y0, .7, 'stein', ohne='un')
        for i in range(3) if st < 2 else ():
            N.quader(-px - .8, py - 1.2 - .4 * i, F, px + .8, py - .8 - .4 * i, .52 - .18 * i, 'stein', ohne='un')
        for i in range(6):
            saeule(B, -px + .9 + i * (2 * px - 1.8) / 5, py + .3, .7, 9.6, .62, art='ionisch')
        for s in (-1, 1):
            saeule(B, s * (px - .9), -17.4, .7, 9.6, .62, art='ionisch') if st < 2 else None
        ring = [(-px, y0), (-px, py - .4), (px, py - .4), (px, y0)]
        N.quader(-px, py - .4, 10.3, px, y0, 12.2, 'stein', ohne='no')
        gebaelk(B, ring, 12.2, 1.4, .6, zu=False)
        a, b = (-px - .2, py - .5), (px + .2, py - .5)
        giebelfeld(B, a, b, 13.6, 3.9, .7)
        N.schraeg([(-px - .7, y0, 13.7), (-px - .7, py - .55, 13.7), (0, py - .55, 17.7), (0, y0, 17.7)], 'dach')
        N.schraeg([(px + .7, py - .55, 13.7), (px + .7, y0, 13.7), (0, y0, 17.7), (0, py - .55, 17.7)], 'dach')
        N.quader(-.8, py - .6, 17.2, .8, py + .8, 18.6, 'stein', ohne='u')
        G.gestalt('kas250', 0, py + .1, 18.6, 3., 0)
        for s in (-1, 1):
            N.quader(s * px - .6, py - .5, 13.6, s * px + .6, py + .7, 14.8, 'stein', ohne='u')
            G.figur(s * px, py + .1, 14.8, 2.6, 0)
        for i in range(5) if st == 0 else ():                     # Figuren im Giebelfeld (Apoll und die Musen)
            G.gestalt('kas252', (i - 2) * 1.9, py - .42, 13.95, 2.7 - abs(i - 2) * .75, 0)
        return [N, G.netz(st)]
    abschluss(M, netze)
    la, lo = 38.714779, -9.139771
    w = welt(la, lo, -18.)
    M.fertig(la, lo, -18., name_lokal='Teatro Nacional D. Maria II', wikidata='Q116125', sicht=2500, front=162., hoehe=24.6,
             grund=[w(*p) for p in ((-31.5, 15.6), (-31.5, -15.6), (-11, -15.6), (-11, -22), (11, -22), (11, -15.6), (31.5, -15.6), (31.5, 15.6))], eben=[dict(ring=[w(*p) for p in rechteck(-31, -23, 31, 15)], hoehe=[25.4, 24.2, 24.8, 26.4], rand=2., saum=14.)])


# ---------- Elevador de Santa Justa ----------
def spitzfenster(u, z, b, h, **kw):
    return {**dict(u=u, z=z, b=b, h=h, bogen='spitz', steil=.8, fuell='dunkel', tief=.45, masswerk='grau', gewaende='grau', rahmen=.12), **kw}


def santa_justa(lib, aus):
    """Neugotischer Eisenturm von 1902: sechs Geschosse mit Spitzbogengittern, ausladende Plattform auf Konsolen, Wendeltreppen zur Dachterrasse, Steg nach Westen zum Carmo. 45 m. x entlang der Rua de Santa Justa, nord -16"""
    M = Mal('santa-justa-lift', lib, aus, name='Elevador de Santa Justa', gross=1., orm=True, atlas=(2048, 1024, 512))
    stoffe(M)
    M.farbton('grau', (.245, .26, .262), rau=.55, schmutz=.45, var=.1, streifen=.5, kante=.006)
    M.farbton('holz', (.17, .085, .040), rau=.6)
    M.foto('gelaender', 'Metal035', 1., einfarbig=True, hell=.26, farbe=(.96, 1., 1.), gitter=(4, .8, .10, .06))

    def netze(st):
        B = Bau(M, 'lift%d' % st, st)
        N = B.N
        X, Y = 5.5, 3.3
        r = rechteck(-X, -Y, X, Y)
        N.quader(-X - .5, -Y - .5, F, X + .5, Y + .5, .5, 'stein', ohne='u')
        zs = [.5, 7.2, 13.6, 19.4, 24.8, 29.8, 33.2]
        for k, (z0, z1) in enumerate(zip(zs, zs[1:])):
            h = z1 - z0
            for s in 'senw':
                a, b = seite(-X, -Y, X, Y, s)
                L = math.dist(a, b)
                n = 4 if s in 'sn' else 3
                w = (L - 1.5) / n
                front(B, a, b, z0, z1, 'grau', n, lambda i, u: spitzfenster(u, z0 + .55, w * .74, max(.8, h - 1.5 - w * .6 - .5)), rand=.75, offen=k < 5, sockel=False, lai='grau')
                if st == 0:
                    B.kasten(a, b, 0, L, z1 - .5, z1 - .1, 0, .28, 'grau')
                    B.kasten(a, b, 0, L, z0 + .12, z0 + .4, 0, .14, 'grau')
                    for i in range(n):                            # Kreise im Band über den Bögen
                        u = .75 + (i + .5) * w
                        for q in (-.27, .27):
                            scheibe(B, a, b, u + q * w, z1 - 1.02, .2, 'dunkel', .03, 6)
        if st < 2:                                               # Eckpfeiler
            for x in (-X, X):
                for y in (-Y, Y):
                    N.quader(x - .42, y - .42, .5, x + .42, y + .42, 29.6, 'grau', ohne='uo')
        # Konsolen: schräge Untersicht mit Rippen, darüber der Rundgang
        PX, PY, z0, z1 = 7.6, 5.7, 27.2, 33.2
        i, o = rechteck(-X, -Y, X, Y), rechteck(-PX, -PY, PX, PY)
        mitte = rechteck(-(X + .5), -(Y + .55), X + .5, Y + .55)
        for k in range(4):
            j = (k + 1) % 4
            N.flaeche([(*mitte[k], 30.2), (*mitte[j], 30.2), (*o[j], z1), (*o[k], z1)], 'grau')
            N.flaeche([(*i[k], z0), (*i[j], z0), (*mitte[j], 30.2), (*mitte[k], 30.2)], 'grau')
            if st == 0:
                a, b = i[k], i[j]
                L = math.dist(a, b)
                P = B.lage(a, b)
                for q in range(5):                               # Rippenbögen unter der Auskragung
                    u = L * q / 4
                    v = [(.02, z0 - .8), (.7, 29.7), (1.5, 31.6), (2.1, z1 - .2)]
                    for (v0, h0), (v1, h1) in zip(v, v[1:]):
                        for d in (-1, 1):
                            f = [P(u + d * .09, h0, v0 + .12), P(u + d * .09, h1, v1 + .12), P(u + d * .09, h1, 0), P(u + d * .09, h0, 0)]
                            N.flaeche(f if d < 0 else f[::-1], 'grau')
                        N.flaeche([P(u - .09, h0, v0 + .12), P(u + .09, h0, v0 + .12), P(u + .09, h1, v1 + .12), P(u - .09, h1, v1 + .12)], 'grau')
        N.quader(-PX, -PY, z1, PX, PY, z1 + .4, 'grau', ohne='u')
        for s in 'senw':                                         # Raum mit Fensterband, Geländer
            a, b = seite(-PX, -PY, PX, PY, s)
            L = math.dist(a, b)
            P = B.lage(a, b)
            if st < 2:
                N.flaeche([P(0, z1 + .4, -.02), P(L, z1 + .4, -.02), P(L, z1 + 1.6, -.02), P(0, z1 + 1.6, -.02)], 'gelaender', uv=[(0, 0), (L / 1.2, 0), (L / 1.2, 1), (0, 1)])
            n = max(4, round(L / 1.9))
            for q in range(n + 1) if st == 0 else ():
                u = min(max(.1, L * q / n), L - .1)
                B.kasten(a, b, u - .07, u + .07, z1 + .4, 37.2, -.14, 0, 'grau', ohne='uo')
        N.quader(-X, -Y, z1 + .4, X, Y, 37.2, 'glas', ohne='uo')
        N.quader(-PX - .25, -PY - .25, 37.2, PX + .25, PY + .25, 37.6, 'grau')
        for s in 'senw' if st < 2 else ():
            a, b = seite(-PX, -PY, PX, PY, s)
            L = math.dist(a, b)
            P = B.lage(a, b)
            N.flaeche([P(0, 37.6, 0), P(L, 37.6, 0), P(L, 38.8, 0), P(0, 38.8, 0)], 'gelaender', uv=[(0, 0), (L / 1.2, 0), (L / 1.2, 1), (0, 1)])
        # Aufbau: Maschinenraum, zwei Wendeltreppen, obere Terrasse
        N.quader(-4.4, -2.4, 37.6, 4.4, 2.4, 41.2, 'grau', ohne='u')
        N.quader(-5.6, -3.4, 41.2, 5.6, 3.4, 41.5, 'grau')
        for s in 'senw' if st < 2 else ():
            a, b = seite(-5.6, -3.4, 5.6, 3.4, s)
            L = math.dist(a, b)
            P = B.lage(a, b)
            if st == 0:
                for q in range(3):
                    tafel(B, *seite(-4.4, -2.4, 4.4, 2.4, s), (q + .5) * (L - 2.3) / 3 + .1, 38.5, .9, 1.7, 'glas', .03)
            N.flaeche([P(0, 41.5, 0), P(L, 41.5, 0), P(L, 42.7, 0), P(0, 42.7, 0)], 'gelaender', uv=[(0, 0), (L / 1.2, 0), (L / 1.2, 1), (0, 1)])
        for x in (-6.3, 6.3):
            N.dreh([(.95, 37.6), (.95, 42.6), (1.1, 42.7), (.75, 43.5), (0, 43.9)], 'grau', n=(14, 8, 5)[st], mitte=(x, 4.4 if x < 0 else -4.4), zu=False)
        for x in (-5.4, 5.4) if st == 0 else ():                  # Lampen
            for y in (-3.2, 3.2):
                N.quader(x - .05, y - .05, 41.5, x + .05, y + .05, 44.4, 'grau', ohne='u')
                N.dreh([(0, 44.3), (.22, 44.5), (.24, 44.8), (0, 45.)], 'weiss', n=6, mitte=(x, y), zu=False)
        # Steg zum Largo do Carmo
        x0, x1 = -33., -PX
        N.quader(x0, -1.6, 32.6, x1, 1.6, 33.4, 'grau')
        for y in (-1.6, 1.6):
            q = [(x0, y, 33.4), (x1, y, 33.4), (x1, y, 34.7), (x0, y, 34.7)]
            N.flaeche(q if y < 0 else q[::-1], 'gelaender' if st < 2 else 'grau', uv=[(0, 0), (21, 0), (21, 1), (0, 1)] if y < 0 else [(0, 1), (21, 1), (21, 0), (0, 0)])
            for i in range(9) if st == 0 else ():
                x = x0 + .2 + i * (x1 - x0 - .4) / 8
                N.quader(x - .06, y - .06, 33.4, x + .06, y + .06, 36., 'grau', ohne='uo')
        N.quader(x0 - .3, -1.9, 36., x1, 1.9, 36.2, 'grau')
        N.quader(-26.6, -1.5, F - 4, -25.4, 1.5, 32.6, 'stein', ohne='uo')
        return [N]
    abschluss(M, netze, (.1, .4, 1.2))
    la, lo = 38.712117, -9.139375
    w = welt(la, lo, -16.)
    M.fertig(la, lo, -16., name_lokal='Elevador de Santa Justa', wikidata='Q168001', sicht=3000, front=74., grund=[w(*p) for p in rechteck(-8, -5, 8, 5)])


# ---------- Convento do Carmo ----------
def mauerkrone(N, a, b, z0, hoehen, dick, mat, saat=3):
    """Freistehende Ruinenmauer a -> b mit ungleicher Oberkante hoehen [(u, z), ...]; beidseitig, mit Krone"""
    L = math.dist(a, b)
    dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    P = lambda u, z, v: (a[0] + dx * u + dy * v, a[1] + dy * u - dx * v, z)
    for (u0, h0), (u1, h1) in zip(hoehen, hoehen[1:]):
        if u1 - u0 > .01:
            N.flaeche([P(u0, z0, 0), P(u1, z0, 0), P(u1, h1, 0), P(u0, h0, 0)], mat)
            N.flaeche([P(u1, z0, -dick), P(u0, z0, -dick), P(u0, h0, -dick), P(u1, h1, -dick)], mat)
            N.flaeche([P(u0, h0, 0), P(u1, h1, 0), P(u1, h1, -dick), P(u0, h0, -dick)], mat)
        else:
            q = [P(u0, h0, 0), P(u0, h0, -dick), P(u1, h1, -dick), P(u1, h1, 0)]
            N.flaeche(q if h1 > h0 else q[::-1], mat)
    for u, s in ((0, 1), (L, -1)):
        h = hoehen[0][1] if s > 0 else hoehen[-1][1]
        N.flaeche([P(u, z0, 0), P(u, h, 0), P(u, h, -dick), P(u, z0, -dick)][::1 if s > 0 else -1], mat)


def spitzbogen(N, m, ax, w, zs, dick, breit, mat, steil=.95, n=8, unten=None):
    """Freier Spitzbogen: Mitte m, ax Richtung der Spannweite (1, 0) oder (0, 1), lichte Weite w, Ansatz zs"""
    hw, sp = w / 2, steil * w
    r = (hw * hw + sp * sp) / (2 * hw)
    e = math.asin(min(1., sp / r))
    inn = [(-hw + r - r * math.cos(e * k / n), zs + r * math.sin(e * k / n)) for k in range(n + 1)]
    out = [(-hw + r - (r + dick) * math.cos(e * k / n), zs + (r + dick) * math.sin(e * k / n)) for k in range(n + 1)]
    out[-1] = (0., out[-1][1] + dick * .25)
    inn += [(-u, z) for u, z in reversed(inn[:-1])]
    out += [(-u, z) for u, z in reversed(out[:-1])]
    qx, qy = ax[1], -ax[0]
    P = lambda u, z, v: (m[0] + ax[0] * u + qx * v, m[1] + ax[1] * u + qy * v, z)
    for (a, b), (c, d) in zip(zip(inn, inn[1:]), zip(out, out[1:])):
        for v, s in ((breit / 2, 1), (-breit / 2, -1)):
            f = [P(*a, v), P(*b, v), P(*d, v), P(*c, v)]
            N.flaeche(f if s > 0 else f[::-1], mat)
        N.flaeche([P(*a, -breit / 2), P(*b, -breit / 2), P(*b, breit / 2), P(*a, breit / 2)], mat)
        N.flaeche([P(*c, breit / 2), P(*d, breit / 2), P(*d, -breit / 2), P(*c, -breit / 2)], mat)


def carmo(lib, aus):
    """Ruine der Karmeliterkirche: Westfront mit Stufenportal unter Wimperg und runder Fensteröffnung, dahinter Pfeiler und freie Spitzbögen unter offenem Himmel, Chor mit Dach. x nach Osten zum Chor (Ost-Nordost), nord -24,5"""
    M = Mal('igreja-do-carmo-ruinas', lib, aus, name='Convento do Carmo', gross=1.4, orm=True, atlas=(2048, 1024, 512))
    stoffe(M)
    M.foto('quader', 'sandstone_blocks_05', 2.4, einfarbig=True, hell=.42, farbe=(1.08, 1., .82), schmutz=.5, var=.16, streifen=.4, patina=.25, dreck=(.20, .18, .14))

    def netze(st):
        B = Bau(M, 'carmo%d' % st, st)
        N = B.N
        x0, x1, ys, yn = -40.6, 8., -13., 10.8
        m, U = -1., F - 3.
        # Westfront: Mittelteil vorgezogen, zwei stumpfe Seitenteile, Strebepfeiler
        a, b = (x0 - 1.1, 4.9), (x0 - 1.1, -6.9)
        L = math.dist(a, b)
        B.wand(a, b, 17.6, 'quader', [dict(u=L / 2, z=U, b=3.4, h=4.2 - U, bogen='spitz', steil=.8, fuell='tuer', tief=1.1, gewaende='stein', rahmen=.45), dict(u=L / 2, z=11.6, b=4.6, h=0, bogen='kreis', fuell=None, tief=1.3, gewaende='stein', rahmen=.4)], z0=U, lai='stein', sockel=False)
        N.wand((x0 + .3, -6.9), (x0 + .3, 4.9), U, 17.6, 'quader', [dict(u=L / 2, z=11.6, b=4.6, h=0, bogen='kreis', fuell=None, tief=.02)] if st == 0 else ())
        N.flaeche([(x0 - 1.1, 4.9, 17.6), (x0 - 1.1, -6.9, 17.6), (x0 + .3, -6.9, 17.6), (x0 + .3, 4.9, 17.6)], 'quader')
        if st < 2:                                               # Archivolten: gestaffelte Spitzbögen, darüber der Wimperg
            for i in range(4 if st == 0 else 2):
                k = i * (1 if st == 0 else 2)
                spitzbogen(N, (x0 - 1.15 - .16 * (4 - k), m), (0, 1), 3.6 + k * .75, 4.2, .34, .36, 'stein', .8, 6 if st == 0 else 3)
                for s in (-1, 1):
                    y = m + s * (1.8 + k * .375 + .17)
                    N.dreh([(.2, U), (.2, .5), (.13, .7), (.13, 3.8), (.2, 4.2)], 'stein', n=6 if st == 0 else 4, mitte=(x0 - 1.15 - .16 * (4 - k), y), zu=False)
            P = B.lage(a, b)
            c = L / 2
            for s in (-1, 1):                                    # Wimperg: schräge Bänder bis unter das Rundfenster
                q = [(c + s * 4.1, 5.2), (c + s * 3.5, 5.2), (c, 10.6), (c, 11.3)]
                f = [P(u, z, .55) for u, z in q]
                N.flaeche(f if s < 0 else f[::-1], 'stein')
                f = [P(c + s * 4.1, 5.2, 0), P(c + s * 4.1, 5.2, .55), P(c, 11.3, .55), P(c, 11.3, 0)]
                N.flaeche(f[::-1] if s < 0 else f, 'stein')
            B.kasten(a, b, 0, L, 17.2, 17.7, 0, .25, 'stein')
        for y0, y1 in ((4.9, yn), (ys, -6.9)):
            a, b = (x0, y1), (x0, y0)
            L = y1 - y0
            B.wand(a, b, 13.4, 'quader', [dict(u=L / 2, z=6.4, b=1.1, h=2.4, bogen='spitz', fuell='dunkel', gewaende='stein', rahmen=.25)], z0=U, lai='stein', sockel=False)
            N.flaeche([(x0, y1, 13.4), (x0, y0, 13.4), (x0 + 1.4, y0, 13.4), (x0 + 1.4, y1, 13.4)], 'quader')
            N.flaeche([(x0 + 1.4, y0, U), (x0 + 1.4, y1, U), (x0 + 1.4, y1, 13.4), (x0 + 1.4, y0, 13.4)], 'quader')
            if st < 2:
                B.kasten(a, b, 0, L, 13., 13.45, 0, .25, 'stein')
        for y in (4.9, -6.9, yn - .2, ys + .2):                   # Strebepfeiler
            h = 15.2 if abs(y - m) < 7 else 11.4
            N.quader(x0 - 2.3, y - .65, U, x0, y + .65, h * .62, 'quader', ohne='ue')
            N.quader(x0 - 1.8, y - .6, h * .62, x0, y + .6, h, 'quader', ohne='ue')
            N.schraeg([(x0 - 1.85, y - .65, h), (x0 - 1.85, y + .65, h), (x0, y + .65, h + 1.4), (x0, y - .65, h + 1.4)][::-1], 'stein')
        # Seitenschiffwände: ausgebrochene Krone, Fensteröffnungen als dunkle Spitzbögen
        r = zufall(11)
        for y, s in ((ys, 1), (yn, -1)):
            hs = [(0., 13.2)]
            u = 0.
            while u < x1 - x0 - 3:
                u += float(r.uniform(2.2, 4.5)) if st < 2 else 9.
                h = hs[-1][1]
                hs += [(u, h), (u, 10.6 + float(r.uniform(-1.1, 1.8)))]
            hs.append((x1 - x0, hs[-1][1]))
            a, b = ((x0, y), (x1, y)) if s > 0 else ((x1, y), (x0, y))
            mauerkrone(N, a, b, U, hs, 1.1, 'quader')
            for i in range(5) if st < 2 else ():
                u = 5. + i * 9.2
                P = B.lage(a, b)
                q = [(-.8, 4.6), (.8, 4.6), (.8, 7.6), (.45, 8.6), (0, 9.2), (-.45, 8.6), (-.8, 7.6)]
                N.flaeche([P(u + e, z, .04) for e, z in q], 'dunkel')
                B.kasten(a, b, u + 3.4, u + 4.8, U, 9.4, 0, 1.3, 'quader', ohne='u', fase=1.2)
        # Mittelschiff: Bündelpfeiler, Arkadenbögen, vier freie Querbögen
        for i in range(5):
            x = x0 + 9.2 * (i + 1)
            for y in (m - 5.1, m + 5.1):
                if st < 2:
                    N.dreh([(1.05, U), (1.05, .9), (.72, 1.2), (.72, 9.2), (1., 9.9)], 'stein', n=8 if st == 0 else 5, mitte=(x, y), zu=False)
                    N.quader(x - .5, y - .5, 9.8, x + .5, y + .5, 14.6, 'quader', ohne='u')
                else:
                    N.quader(x - .7, y - .7, U, x + .7, y + .7, 14.6, 'quader', ohne='u')
                if i < 4 and st < 2:
                    spitzbogen(N, (x + 4.6, y), (1, 0), 7.4, 9.9, .8, .8, 'quader', .62, 6 if st == 0 else 3)
            if i < 4:
                spitzbogen(N, (x, m), (0, 1), 9.2, 14.4, .8, .8, 'stein', .7, 9 if st == 0 else 4)
        # Querhaus und Chor: stehen noch, der Chor trägt ein Dach
        for q in ((x1, -17.8, x1 + 9.5, 19.2, 12.8), (x1 + 9.5, -7.6, 34., 6.9, 17.8)):
            X0, Y0, X1, Y1, h = q
            for s in 'senw':
                a, b = seite(X0, Y0, X1, Y1, s)
                L = math.dist(a, b)
                n = max(1, round(L / 7))
                front(B, a, b, U, h, 'quader', n, lambda i, u: dict(u=u, z=5., b=1.5, h=max(2., h - 9.5), bogen='spitz', fuell='dunkel', gewaende='stein', rahmen=.25, masswerk='stein'), sockel=False)
                if st < 2:
                    B.kasten(a, b, 0, L, h - .5, h, 0, .3, 'stein')
            walm(B, X0 - .3, Y0 - .3, X1 + .3, Y1 + .3, h, h + 2.6, 4.)
        return [N]
    abschluss(M, netze, (.1, .4, 1.5))
    la, lo = 38.712156, -9.14022
    w = welt(la, lo, -24.5)
    M.fertig(la, lo, -24.5, name_lokal='Convento do Carmo', wikidata='Q1470414', sicht=2500, front=245.5, hoehe=49.5, deckt=['carmo-convent'],
             grund=[w(*p) for p in ((-43.5, -14.5), (7, -19), (18.5, -19), (18.5, -8.5), (35, -8.5), (37.5, 5), (18.5, 20), (7, 20), (7, 12), (-43.5, 12))], eben=[dict(ring=[w(*p) for p in rechteck(-44, -13, 10, 11)], hoehe=49.5, rand=1., saum=10.)])


# ---------- Sé de Lisboa ----------
def se(lib, aus):
    """Romanische Kathedrale: zwei zinnenbekrönte Türme, dazwischen tiefes Portal und Rosette, niedriges Langhaus mit Zinnen. Westfront bei x -64,6, Achse y 4, nord -8"""
    M = Mal('lisbon-cathedral', lib, aus, name='Sé de Lisboa', gross=1.6, orm=True, atlas=(2048, 1024, 512))
    stoffe(M)
    M.foto('quader', 'sandstone_blocks_05', 2.2, einfarbig=True, hell=.36, farbe=(1.16, 1., .70), schmutz=.5, var=.17, streifen=.4, patina=.22, dreck=(.17, .145, .10))

    def netze(st):
        B = Bau(M, 'se%d' % st, st)
        N = B.N
        m, W, U = 4., -64.6, F - 3.
        rb = lambda u, z, b, h, **k: rund(u, z, b, h, **{'fuell': 'dunkel', 'gewaende': 'quader', 'rahmen': .3, 'tief': .7, **k})
        for s in (-1, 1):                                        # Türme 9 x 9 m, 27 m hoch, Strebepfeiler an den Ecken
            y0, y1 = sorted((m + s * 5.2, m + s * 14.2))
            for q in 'senw':
                a, b = seite(W, y0, W + 9, y1, q)
                L = 9.
                B.wand(a, b, 26., 'quader', [rb(4.5, 13., .55, 1.7, tief=.4), rb(4.5, 19.6, 1.9, 2.4, tief=1.1, rahmen=.55)], z0=U, lai='quader', sockel=False)
                if st < 2:
                    for u0 in (0, L - 1.5):
                        B.kasten(a, b, u0, u0 + 1.5, U, 23.6, 0, .55, 'quader', ohne='u', fase=.7)
                    B.kasten(a, b, 0, L, 17.6, 18., 0, .3, 'quader')
                    if st == 0:
                        for d, v in ((.55, .12), (1.1, .22)):     # gestufte Bogenrahmen um die Schallöffnung
                            P = B.lage(a, b)
                            k = [(math.cos(math.pi * i / 8), math.sin(math.pi * i / 8)) for i in range(9)]
                            for (c0, s0), (c1, s1) in zip(k, k[1:]):
                                ri, ro = .95 + d, .95 + d + .3
                                N.flaeche([P(4.5 + c0 * ri, 22. + s0 * ri, v), P(4.5 + c0 * ro, 22. + s0 * ro, v), P(4.5 + c1 * ro, 22. + s1 * ro, v), P(4.5 + c1 * ri, 22. + s1 * ri, v)], 'quader')
                zinnen(B, a, b, 26., 'quader', .95, .65, 1.25, .6, .35)
            N.flaeche([(W, y0, 26.), (W + 9, y0, 26.), (W + 9, y1, 26.), (W, y1, 26.)], 'quader')
        # Mittelteil: großer Bogen mit Vorhalle, Rosette darüber, Zinnen
        a, b = (W + 1.6, m + 5.2), (W + 1.6, m - 5.2)
        B.wand(a, b, 18., 'quader', [dict(u=5.2, z=U, b=6., h=5.6 - U, bogen='rund', fuell='dunkel', tief=3.6 if st == 0 else 1.2, gewaende='quader', rahmen=.6), dict(u=5.2, z=13.2, b=4.6, h=0, bogen='kreis', fuell='glas', tief=.8, gewaende='quader', rahmen=.55, masswerk='stein', speichen=12)], z0=U, lai='quader', sockel=False)
        zinnen(B, a, b, 18., 'quader', .85, .6, 1.1, .6, .3)
        if st < 2:
            B.kasten(a, b, 0, 10.4, 10., 10.4, 0, .35, 'quader')
        N.quader(W + 1.6, m - 5.2, 17., W + 9, m + 5.2, 18., 'quader', ohne='uwsn')
        for i in range(5) if st < 2 else ():                      # Freitreppe
            N.quader(W - 2.2 + i * .4, m - 7. + i * .1, U, W + 1.6, m + 7. - i * .1, .16 * (i + 1), 'stein', ohne='ue')
        # Langhaus, Querhaus, Chor mit Kapellenkranz, Kreuzgang
        def schiff(x0, y0, x1, y1, h, fen, dach=True, zin=True):
            for q in 'senw':
                a, b = seite(x0, y0, x1, y1, q)
                L = math.dist(a, b)
                n = max(1, round(L / 7.5))
                front(B, a, b, U, h, 'quader', n, (lambda i, u: rb(u, h * .52, 1.05, h * .2)) if fen else None, sockel=False)
                if st < 2:
                    for i in range(n + 1) if st == 0 else ():
                        u = min(max(.5, L * i / n), L - .5)
                        B.kasten(a, b, u - .5, u + .5, U, h - 1.2, 0, .6, 'quader', ohne='u', fase=.6)
                    B.kasten(a, b, 0, L, h - .45, h, 0, .3, 'quader')
                if zin and st == 0:
                    zinnen(B, a, b, h, 'quader', .8, .7, .9, .5)
            if dach:
                walm(B, x0 + .3, y0 + .3, x1 - .3, y1 - .3, h, h + 3.4, 6.5)
        schiff(W + 9, m - 13., -16., m + 13., 10.5, True)
        schiff(W + 9, m - 5.6, -16., m + 5.6, 16.5, True)
        schiff(-22., m - 17., -10., m + 17., 16.5, True)
        schiff(-20., m - 5., -12., m + 5., 21.5, True)             # Vierungsturm
        schiff(-10., m - 12., 12., m + 12., 13.5, True)
        schiff(12., m - 26., 52., m + 22., 9.5, True, True, False)  # Kreuzgang: niedriger Block
        return [N]
    abschluss(M, netze, (.12, .5, 1.6))
    la, lo = 38.709841, -9.132525
    w = welt(la, lo, -8.)
    import json
    ring = [w(*p) for p in ((-67.5, 20), (-67.5, -12), (-40, -20), (0, -16), (13, -24), (54, -24), (54, 27), (8, 29), (-22, 23))]
    M.fertig(la, lo, -8., name_lokal='Sé de Lisboa', wikidata='Q432290', sicht=3500, front=262., hoehe=33.5, grund=ring, eben=[dict(ring=[w(*p) for p in ((-74, 16), (-74, -9), (-14, -13), (-14, 21))], hoehe=33.5, rand=1., saum=12.)])


# ---------- Castelo de São Jorge ----------
KASTELL = [(-42, -31), (-40.4, -22), (-37, -22.6), (-35.5, -12), (-38.4, -11.7), (-37.9, -6.7), (-35.1, -7), (-34.4, 2.4), (-38.8, 2.9), (-38.3, 7.2), (-33.9, 6.7), (-30.9, 21.1), (-34.7, 22.2), (-33.4, 26.4), (-29.6, 25.2),
           (-19.5, 36.4), (-21, 40), (-15.8, 42.2), (-13.9, 37.9), (-.1, 36.4), (1, 41.3), (7.3, 39.9), (6.4, 35.5), (27.2, 29.8), (27.3, 35), (34.7, 35), (34.6, 25.8), (35.3, -7.7), (38.4, -30.6), (20.6, -32.8), (4.7, -34.4), (.9, -36.3), (-9.1, -36.4), (-33.5, -29.9)]
TUERME = [(-42, -31.5, -34, -22.5, 14.5), (-38.5, -12, -31, -6.5, 13.), (-39, 2.5, -31.5, 7.3, 13.), (-35, 20.5, -27.5, 27, 14.), (-21, 33, -13.5, 42, 15.), (0, 32.5, 7, 41, 14.), (27, 26.5, 35, 35, 15.5), (30.5, -31, 38.5, -23, 14.5), (14.5, -34.5, 21.5, -26.5, 13.5), (-9.5, -36.6, 1, -28, 16.5), (-4., -2.5, 4.5, 5, 13.)]


def kastell(lib, aus):
    """Maurische Burg auf dem höchsten Hügel: Ringmauer mit elf rechteckigen Zinnentürmen aus hellem Bruchstein, Zwischenmauer im Hof. Genordet; z = 0 Hof auf 90 m, die Mauern reichen am Hang tief hinunter"""
    M = Mal('castle-of-saint-george', lib, aus, name='Castelo de São Jorge', gross=2., orm=True, atlas=(2048, 1024, 512))
    M.foto('bruch', 'castle_wall_slates', 3.2, einfarbig=True, hell=.34, farbe=(1.17, 1., .70), schmutz=.45, var=.18, streifen=.35, patina=.2, dreck=(.18, .15, .10))
    M.foto('eck', 'sandstone_blocks_05', 2.4, einfarbig=True, hell=.40, farbe=(1.12, 1., .74), schmutz=.4, var=.14, streifen=.3, patina=.15, dreck=(.2, .17, .12))
    M.farbton('dunkel', (.016, .015, .014), rau=.9)
    M.farbton('rot', (.40, .02, .015), rau=.7)
    M.farbton('gruen', (.02, .16, .04), rau=.7)

    def netze(st):
        B = Bau(M, 'kastell%d' % st, st)
        N, U = B.N, -22.
        for a, b in list(zip(KASTELL, KASTELL[1:] + KASTELL[:1])):  # Ring läuft im Uhrzeigersinn: außen rechts heißt b -> a
            a, b = b, a
            L = math.dist(a, b)
            if L < .5:
                continue
            P = B.lage(a, b)
            N.flaeche([P(0, U, 0), P(L, U, 0), P(L, 8., 0), P(0, 8., 0)], 'bruch')
            if L > 9:
                N.flaeche([P(L, -5, -2.4), P(0, -5, -2.4), P(0, 6.8, -2.4), P(L, 6.8, -2.4)], 'bruch')
                N.flaeche([P(0, 6.8, 0), P(L, 6.8, 0), P(L, 6.8, -2.4), P(0, 6.8, -2.4)], 'eck')
                zinnen(B, a, b, 7.95, 'bruch', 1.15, .75, .95, .55)
                if st == 0:
                    N.flaeche([P(L, 6.8, -.55), P(0, 6.8, -.55), P(0, 8., -.55), P(L, 8., -.55)], 'bruch')
                    for i in range(int(L / 7)):
                        tafel(B, a, b, 3.5 + i * 7., 4.6, .16, 1.1, 'dunkel', .03)
        for x0, y0, x1, y1, h in TUERME:
            for s in 'senw':
                a, b = seite(x0, y0, x1, y1, s)
                L = math.dist(a, b)
                B.N.wand(a, b, U, h, 'bruch', plan=M.plan((b[1] - a[1], a[0] - b[0], 0.)))
                zinnen(B, a, b, h, 'bruch', 1.15, .75, 1.05, .55)
                if st == 0:
                    for u in (.35, L - .35):                       # Eckquader
                        B.kasten(a, b, u - .35, u + .35, U, h, 0, .05, 'eck', ohne='uo')
                    tafel(B, a, b, L / 2, h - 4.2, .8, 1.5, 'dunkel', .03)
                    tafel(B, a, b, L / 2, h - 8.6, .18, 1.2, 'dunkel', .03)
            N.flaeche([(x, y, h) for x, y in rechteck(x0, y0, x1, y1)], 'eck')
        a, b = (2., -30.), (2.2, 34.)                             # Mauer zwischen den beiden Höfen
        mauerkrone(N, a, b, -5., [(0, 8.), (64., 8.)], 1.8, 'bruch')
        if st < 2:                                               # Fahne auf dem Südturm
            N.dreh([(.07, 16.5), (.05, 26.)], 'eck', n=5, mitte=(-4, -32), zu=False)
            for x0, x1, mat in ((-4., -2.9, 'gruen'), (-2.9, -1.2, 'rot')):
                f = [(x0, -32, 24.), (x1, -32.2, 24.), (x1, -32.2, 25.8), (x0, -32, 25.8)]
                N.flaeche(f, mat)
                N.flaeche([(x, y + .02, z) for x, y, z in f[::-1]], mat)
        return [N]
    abschluss(M, netze, (.12, .6, 2.))
    la, lo = 38.713902, -9.133474
    w = welt(la, lo, 0.)
    M.fertig(la, lo, 0., name_lokal='Castelo de São Jorge', wikidata='Q636780', sicht=7000, hoehe=90., grund=[w(x * 1.03, y * 1.03) for x, y in KASTELL], eben=[dict(ring=[w(x * .9, y * .9) for x, y in KASTELL[::2]], hoehe=90., rand=0., saum=5.)])


# ---------- Tramwagen der Linie 28 ----------
def tram(lib, aus):
    """Zweiachsiger Triebwagen (Umbau der 1930er), gelb unten, elfenbeinfarben oben, Holzfenster, Stangenstromabnehmer. Ohne Marke und Werbung. Längsachse y, 8,4 x 2,35 m"""
    M = Mal('tram-lissabon', lib, aus, name='Tramwagen Linie 28', gross=.5, orm=True, atlas=(1024, 512, 256))
    M.farbton('gelb', (.70, .36, .012), rau=.28, schmutz=.25, var=.05, streifen=.25, kante=.004, dichte=1.5)
    M.farbton('creme', (.66, .60, .46), rau=.32, schmutz=.25, var=.05, streifen=.25, dichte=1.5)
    M.farbton('holz', (.16, .065, .028), rau=.45, dichte=1.5)
    M.farbton('glas', (.030, .038, .042), rau=.05, glanz=1.)
    M.farbton('schwarz', (.018, .018, .019), rau=.6)
    M.farbton('dach', (.33, .33, .31), rau=.7, schmutz=.5)
    M.farbton('metall', (.42, .41, .38), rau=.35)
    M.farbton('licht', (.80, .77, .66), rau=.2, glanz=1.)

    def netze(st):
        B = Bau(M, 'tram%d' % st, st)
        N = B.N
        # Grundriss mit abgerundeten Stirnen: gerader Teil bis y 3,3, Bug bei 4,2
        bug = [(1.17, 3.2), (1.05, 3.72), (.72, 4.08), (0, 4.2), (-.72, 4.08), (-1.05, 3.72), (-1.17, 3.2)] if st < 2 else [(1.17, 3.4), (.7, 4.15), (-.7, 4.15), (-1.17, 3.4)]
        um = bug + [(-x, -y) for x, y in bug]
        n = len(um)
        def ring(z0, z1, mat, k=1., k1=None):
            k1 = k1 or k
            for i in range(n):
                (ax, ay), (bx, by) = um[i], um[(i + 1) % n]
                N.flaeche([(ax * k, ay * k, z0), (bx * k, by * k, z0), (bx * k1, by * k1, z1), (ax * k1, ay * k1, z1)], mat)
        ring(.42, .56, 'schwarz', .97)
        N.flaeche([(x * .97, y * .97, .42) for x, y in um[::-1]], 'schwarz')
        ring(.56, 1.42, 'gelb')
        ring(1.42, 1.44, 'creme', 1., 1.012)
        ring(1.44, 1.50, 'creme', 1.012, .985)
        ring(1.50, 2.42, 'holz' if st == 0 else 'glas', .985)
        ring(2.42, 2.44, 'creme', .985, 1.)
        ring(2.44, 2.72, 'creme', 1.0)
        ring(2.72, 2.80, 'creme', 1., 1.04)
        # Fensterscheiben: neun je Seite, drei je Stirn; Dachform mit Lüfteraufbau
        for s in (-1, 1):
            a, b = ((1.17, -3.2), (1.17, 3.2)) if s > 0 else ((-1.17, 3.2), (-1.17, -3.2))
            if st == 0:
                w = 6.4 / 8
                for i in range(8):
                    u = (i + .5) * w
                    for z0, z1 in ((1.56, 2.06), (2.10, 2.38)):
                        tafel(B, a, b, u, z0, w - .11, z1 - z0, 'glas', -.004)
                B.kasten(a, b, 0, 6.4, .50, .56, 0, .03, 'schwarz')
                for u in (.45, 5.95):                              # Türen: dunkle Fugen, Griffstange, Trittbrett
                    for d in (-.42, 0, .42):
                        B.kasten(a, b, u + d - .012, u + d + .012, .56, 2.4, 0, .008, 'schwarz')
                    B.kasten(a, b, u - .42, u + .42, .30, .35, 0, .22, 'schwarz')
                    B.kasten(a, b, u + .47, u + .50, .85, 1.75, .03, .06, 'metall')
                B.kasten(a, b, 1.6, 4.8, .80, .815, 0, .006, 'schwarz')
                B.kasten(a, b, 1.6, 4.8, 1.24, 1.255, 0, .006, 'schwarz')
            y = s * 4.21
            q = lambda x, z, d=.0: (x, y + s * d, z)
            def platte(x0, x1, z0, z1, mat, d=0.):
                f = [q(x0, z0, d), q(x1, z0, d), q(x1, z1, d), q(x0, z1, d)]
                N.flaeche(f if s < 0 else f[::-1], mat)
            if st == 0:
                k = bug if s > 0 else [(-x, -y) for x, y in bug]
                for i in range(1, 5):                             # Frontscheiben auf den Bugflächen
                    (ax, ay), (bx, by) = k[i], k[i + 1]
                    P, L = B.lage((ax, ay), (bx, by)), math.dist((ax, ay), (bx, by))
                    N.flaeche([P(.06, 1.56, 0.), P(L - .06, 1.56, 0.), P(L - .06, 2.38, 0.), P(.06, 2.38, 0.)], 'glas')
                platte(-.34, .34, 2.46, 2.68, 'schwarz', .02)       # Zielschild mit der Nummer 28
                for zx, seg in ((-.13, 'abged'), (.05, 'abcdefg')):
                    sx = zx if s < 0 else -zx - .08
                    o = {'a': (0, .13, .08, .145), 'g': (0, .065, .08, .08), 'd': (0, 0, .08, .015), 'f': (0, .07, .015, .14), 'b': (.065, .07, .08, .14), 'e': (0, .005, .015, .07), 'c': (.065, .005, .08, .07)}
                    for c in seg:
                        x0, z0, x1, z1 = o[c]
                        if s > 0:
                            x0, x1 = .08 - x1, .08 - x0
                        platte(sx + x0, sx + x1, 2.497 + z0, 2.497 + z1, 'licht', .03)
                m = N.marke()                                     # eine runde Lampe in der Mitte
                N.dreh([(0, 0), (.12, 0), (.15, .05), (.15, .12)], 'metall', n=12, zu=False)
                N.dreh([(.13, .115), (0, .14)], 'licht', n=12, zu=False)
                N.v[m:] = [(x, y + s * (-.02 + z), 1.12 - yy * s) for x, yy, z in N.v[m:]]
                B.kasten((s * .75, y), (-s * .75, y), 0, 1.5, .44, .62, 0, .1, 'schwarz')   # Stoßbalken und Fanggitter
                B.kasten((s * .9, y - s * .3), (-s * .9, y - s * .3), 0, 1.8, .16, .30, 0, .1, 'schwarz')
        dach = [(1.04, 2.80), (.96, 2.93), (.80, 3.00)]
        for (k0, z0), (k1, z1) in zip(dach, dach[1:]):
            ring(z0, z1, 'dach', k0, k1)
        N.flaeche([(x * .8, y * .8, 3.) for x, y in um], 'dach')
        if st < 2:
            N.quader(-.62, -2.7, 3., .62, 2.7, 3.16, 'creme', ohne='u')
            N.quader(-.70, -2.8, 3.16, .70, 2.8, 3.21, 'dach')
        # Fahrgestell: Räder, Rahmen
        for y in (-1.3, 1.3):
            for s in (-1, 1):
                m = N.marke()
                N.dreh([(0, -.07), (.1, -.07), (.36, -.05), (.36, .05), (.1, .07), (0, .07)], 'schwarz', n=(16, 8, 5)[st], zu=False)
                N.v[m:] = [(s * .78 + z, y + x, .36 - yy) for yy, x, z in N.v[m:]]
        N.quader(-.85, -2., .28, .85, 2., .5, 'schwarz', ohne='o')
        if st < 2:                                               # Stangenstromabnehmer nach hinten geneigt
            N.quader(-.2, -.3, 3.2, .2, .3, 3.36, 'schwarz', ohne='u')
            a0, a1, d = (0, 0, 3.34), (0, -3.9, 5.3), .025
            for (u0, v0), (u1, v1) in zip(((-d, -d), (d, -d), (d, d), (-d, d)), ((d, -d), (d, d), (-d, d), (-d, -d))):
                N.flaeche([(a0[0] + u0, a0[1], a0[2] + v0), (a0[0] + u1, a0[1], a0[2] + v1), (a1[0] + u1, a1[1], a1[2] + v1), (a1[0] + u0, a1[1], a1[2] + v0)], 'schwarz')
        return [N]
    abschluss(M, netze, (.02, .06, .2))
    orte = TRAMORTE
    (la, lo, nord) = orte[0][1:]
    um = lambda la, lo, nord: [welt(la, lo, nord)(*p) for p in rechteck(-1.5, -4.6, 1.5, 4.6)]
    M.fertig(la, lo, nord, sicht=900, grund=um(la, lo, nord), auch=[{'id': 'tram-lissabon-' + k, 'name': 'Tramwagen Linie 28', 'lat': a, 'lon': o, 'nord': n, 'grund': um(a, o, n)} for k, a, o, n in orte[1:]])


# Haltestellen an der Strecke, Richtung vom Gleis der Karte. Auf der Praça 4,5 m neben dem Gleis am Platzrand: der Verkehr der Welt kennt Wahrzeichen nicht als Hindernis und führe hindurch (Santa Luzia entfiel deshalb)
TRAMORTE = [('praca', 38.708167, -9.136612, 73.), ('figueira', 38.713418, -9.137338, 73.)]


if __name__ == '__main__':
    a = argumente()
    for name in (a[2].split(',') if len(a) > 2 else ['rua_augusta_arch', 'praca_do_comercio', 'statue_jose', 'column_of_pedro', 'rossio_brunnen', 'teatro', 'santa_justa', 'carmo', 'se', 'kastell', 'tram']):
        globals()[name](a[0], a[1])
