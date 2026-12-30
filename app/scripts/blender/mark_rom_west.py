# Wahrzeichen Rom, Westhälfte der Strecke (ab Meter 3250): stellt Engelsburg, Engelsbrücke, Petersdom und Petersplatz zusammen und passt Farbe und Baugrund an.
# Formen aus mark_rom3 (Engelsburg), mark_rom5 (Engel), mark_rom6 (Petersdom), mark_rom7 (Obelisk, Kolonnaden, Brunnen). Hier neu:
#   pflaster  helle Travertinbänder im Oval des Petersplatzes: zwei Ringe, acht Strahlenpaare (13 m breite Gassen), Bogen am Rand; Maße aus dem Foto von der Kuppel (Brunnenabstand 119 m)
#   lampe     Bautyp lampenobelisk (Via della Conciliazione), 28 feste Plätze nach der Karte in models/typ/stellen/N41E012.json (S/romwest/stellen.mjs)
#   dazu vier siebenarmige Kandelaber am Obelisken und Laternen auf der Engelsbrücke
# Achsen: x Osten, y Norden, z hoch, 0 = Pflaster, wo nichts anderes steht.
# Aufruf: blender -b --factory-startup -P mark_rom_west.py -- <Texturensammlung> <Ausgabeordner> [burg,engel_sued,engel_mitte,engel_nord,dom,obelisk,brunnen,kolonnaden,pflaster,lampe]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mark_rom3, mark_rom5, mark_rom6, mark_rom7  # noqa: E402
from mark import Mal, argumente  # noqa: E402
from mark_bau import welt  # noqa: E402
from mark_teile_sued import MalS, Teile  # noqa: E402

PLATZ = mark_rom7.LAT, mark_rom7.LON  # Obelisk, Mitte des Petersplatzes
WP = welt(*PLATZ, 0.)
HP = 19.  # Höhe des Platzes; Streckenband davor: 17,8 m bei x 155, 18,9 m bei x 55
TRAV = dict(hell=.62, farbe=(1.10, 1., .84), schmutz=.4, var=.10, streifen=.4)

# Farbe je Bauwerk: am Foto gemessen (Ziegel R/G 1,59 B/G 0,50; Travertin R/G 1,17 B/G 0,83)
TON = {
    'castel-sant-angelo': {
        'ziegel': dict(tex='ro_ziegelalt', breite=6.4, hell=.34, farbe=(1.68, 1., .50), schmutz=.35, var=.14, streifen=.35),
        'tuff': dict(hell=.33, farbe=(1.42, 1., .62), schmutz=.5),
        'putz': dict(farbe=(1.24, 1., .72), hell=.42, schmutz=.6),
        'platten': dict(farbe=(1.4, 1., .72))},
    'st-peter-s-basilica': {
        'hell': dict(hell=.66, farbe=(1.09, 1., .84), schmutz=.35), 'warm': dict(hell=.50, farbe=(1.24, 1., .70), schmutz=.35), 'stufe': dict(hell=.58), 'platten': dict(hell=.46),
        'blei': dict(hell=.40, schmutz=.3), 'rippe': dict(hell=.50, schmutz=.35), 'figur': dict(hell=.56, schmutz=.5), 'gelaender': dict(hell=.60)},
    'vatican-obelisk': {'trav': TRAV, 'granit': dict(hell=.30, farbe=(1.36, 1., .78)), 'sockel': dict(hell=.38, farbe=(1.18, 1., .86))},
    'fountains-of-st-peter-s-square': {'trav': {**TRAV, 'schmutz': .55}},
    'colonnade-in-st-peter-s-square-vatican-city': {'trav': TRAV, 'figur': dict(hell=.58, farbe=(1.09, 1., .86), schmutz=.5), 'gelaender': dict(hell=.58), 'boden': dict(hell=.40)},
    **{k: {'trav': dict(hell=.50, schmutz=.55), 'marmor': dict(hell=.60, farbe=(1.10, 1., .83), schmutz=.4, streifen=.45), 'figur': dict(hell=.68, farbe=(1.11, 1., .82), schmutz=.45, streifen=.35, dreck=(.22, .185, .14))}
       for k in ('ponte-sant-angelo-sued', 'ponte-sant-angelo', 'ponte-sant-angelo-nord')}}


def feld_eben(w, x0, y0, x1, y1, hoehe, rand, saum):
    return dict(ring=[list(w(*p)) for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], hoehe=hoehe, rand=rand, saum=saum)


# Boden: Die Höhendaten führen Dächer als Gelände (24,5 statt 19 m am Platz). Der Vorplatz im Osten fällt mit der Strecke, sonst steht neben ihr eine Böschung
WB, WD = welt(41.903074, 12.466347, -3.3), welt(mark_rom6.LAT, mark_rom6.LON, mark_rom6.NORD)
BODEN = {
    'castel-sant-angelo': dict(hoehe=16., eben=[feld_eben(WB, -63, -62, 65, 62, 16., 12, 52)], front=176.7),
    'st-peter-s-basilica': dict(hoehe=HP, eben=[feld_eben(WD, -80, -34, 80, 218, HP, 15, 75)], front=89.45, licht=[2.1, 1.98, 1.8]),
    'colonnade-in-st-peter-s-square-vatican-city': dict(licht=[2.1, 1.98, 1.8], hoehe=HP, eben=[feld_eben(WP, -180, -118, 70, 118, HP, 4, 55), feld_eben(WP, 75, -125, 160, 125, [18.65, 17.8, 17.8, 18.65], 6, 45)],
        # Die Karte führt die Dächer der Kolonnade als einzelne Teile. grund sperrt nur den Südbogen: ohne weg wird jedes Teil des Nordbogens (Fläche 1) ein Wohnhaus in den Säulen.
        # Dazu das ganze Bogendach, der gerade Arm und das Gelenk dazwischen, deren Mitten neben dem Bogen liegen
        weg=lambda k: [k['eigen'][1]] + [[WP(x - r, y - r), WP(x + r, y - r), WP(x + r, y + r), WP(x - r, y + r)] for x, y, r in ((-11, 76, 4), (-135, 53, 25), (-73, 54, 4))]),
    'vatican-obelisk': dict(hoehe=HP, licht=[1.7, 1.55, 1.35]), 'fountains-of-st-peter-s-square': dict(hoehe=HP), 'piazza-san-pietro': dict(hoehe=HP),
    'ponte-sant-angelo-sued': dict(hoehe=14.6), 'ponte-sant-angelo': dict(hoehe=15.2), 'ponte-sant-angelo-nord': dict(hoehe=15.8)}


class West(MalS):
    zusatz = None

    def __init__(self, kennung, *a, **k):
        self.wer = kennung
        super().__init__(kennung, *a, **k)

    def foto(self, name, tex, breite, **k):
        t = dict(TON.get(self.wer, {}).get(name, {}))
        return super().foto(name, t.pop('tex', tex), t.pop('breite', breite), **{**k, **t})

    def stufe(self, i, netze, **k):
        if West.zusatz:
            West.zusatz(self, netze, i)
        return super().stufe(i, netze, **k)

    def fertig(self, *a, **k):
        b = {n: v(k) if callable(v) else v for n, v in BODEN.get(self.wer, {}).items()}
        return super().fertig(*a, **{**k, **b})


for m in (mark_rom3, mark_rom5, mark_rom6, mark_rom7):
    m.MalS = West


def mit(fn, zusatz=None):
    def lauf(lib, aus):
        West.zusatz = zusatz
        try:
            fn(lib, aus)
        finally:
            West.zusatz = None
    return lauf


# ---------- Laternen ----------
def glas_laterne(N, x, y, z, h, st, eisen, glas, ecken=6, r0=.17, r1=.30):
    """Nach oben breiter werdende Laterne mit Haube und Zierspitze, h = Höhe des Glaskörpers"""
    n = ecken if st < 2 else 4
    P = lambda r, i, zz: (x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), zz)
    for i in range(n):
        N.flaeche([P(r0, i, z), P(r0, i + 1, z), P(r1, i + 1, z + h), P(r1, i, z + h)], glas)
        if st == 0:  # Eckstäbe
            a = 2 * math.pi * i / n
            for da in (-.09, .09):
                N.flaeche([(x + (r + .02) * math.cos(a + o), y + (r + .02) * math.sin(a + o), zz) for r, zz, o in ((r0, z, min(0, da)), (r0, z, max(0, da)), (r1, z + h, max(0, da)), (r1, z + h, min(0, da)))], eisen)
    N.dreh([(0, z - .12), (r0 + .05, z - .06), (r0 + .05, z + .03)], eisen, n=n, mitte=(x, y), zu=False)
    N.dreh([(r1 - .01, z + h - .02), (r1 + .07, z + h), (r1 + .07, z + h + .07), (r1 * .55, z + h + .28), (r1 * .5, z + h + .36), (0, z + h + .5)] if st == 0 else [(r1 + .06, z + h), (r1 * .5, z + h + .3), (0, z + h + .5)], eisen, n=n, mitte=(x, y), zu=False)


def stab(N, p, q, r, mat, n=5):
    d = [b - a for a, b in zip(p, q)]
    l = math.hypot(*d)
    d = [v / l for v in d]
    e = (0., 0., 1.) if abs(d[2]) < .9 else (1., 0., 0.)
    u = (d[1] * e[2] - d[2] * e[1], d[2] * e[0] - d[0] * e[2], d[0] * e[1] - d[1] * e[0])
    k = math.hypot(*u)
    u = [v / k for v in u]
    v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
    g = lambda o, i: tuple(o[j] + r * (math.cos(2 * math.pi * i / n) * u[j] + math.sin(2 * math.pi * i / n) * v[j]) for j in range(3))
    for i in range(n):
        N.flaeche([g(p, i), g(p, i + 1), g(q, i + 1), g(q, i)], mat)


def laternenstoff(M):
    M.farbton('eisen', (.035, .045, .040), rau=.55, schmutz=.35, var=.12, streifen=.3, kante=0)
    M.farbton('milch', (.62, .60, .52), rau=.3, schmutz=.25, var=.08, streifen=.2, kante=0)


def kandelaber(M, N, st):
    """Vier siebenarmige Kandelaber im Quadrat um den Obelisken (Karte: 17 m nach Ost und Nord)"""
    if st == 0:
        laternenstoff(M)
    n = (10, 6, 4)[st]
    for x, y in ((-16., -17.4), (17., -16.4), (16.2, 17.), (-17.5, 16.5)):
        N.dreh([(1.35, 0), (1.35, .28), (1., .3), (1., .62), (.62, .7), (.62, 1.5), (.7, 1.6)] if st < 2 else [(1.2, 0), (.62, .7), (.62, 1.6)], 'sockel', n=8 if st < 2 else 4, mitte=(x, y), zu=False)
        N.dreh([(.7, 1.6), (.5, 1.75), (.34, 2.3), (.42, 2.45), (.2, 2.7), (.16, 4.4), (.24, 4.55), (.13, 4.75), (.11, 6.5), (.2, 6.62), (.08, 6.8), (.06, 7.6)] if st == 0 else [(.6, 1.6), (.3, 2.5), (.12, 6.6), (.06, 7.6)], 'eisen', n=n, mitte=(x, y), zu=False)
        for k in range(6) if st < 2 else ():
            w = math.pi * k / 3
            o = lambda r, z: (x + r * math.cos(w), y + r * math.sin(w), z)
            p = [o(.1, 5.7), o(.62, 5.35), o(1.12, 5.62), o(1.18, 6.1)] if st == 0 else [o(.1, 5.6), o(1.18, 6.1)]
            for a, b in zip(p, p[1:]):
                stab(N, a, b, .045, 'eisen', 4 if st == 0 else 3)
            glas_laterne(N, *o(1.18, 0)[:2], 6.2, .55, 0 if st == 0 else 2, 'eisen', 'milch')
        glas_laterne(N, x, y, 7.65, .62, st, 'eisen', 'milch')


def bruecken_laternen(von, bis):
    """Gusseiserne Laternen auf der Brüstung, je auf halbem Weg zwischen zwei Engeln"""
    def zusatz(M, N, st):
        if st == 0:
            laternenstoff(M)
        for y in (-50.3, -25.2, 0., 25.2, 48.):
            if not von <= y < bis:
                continue
            y -= mark_rom5.STUECKE[{-65.: 'sued', -38.: 'mitte', 13.: 'nord'}[von]][1]
            for e in (-1, 1):
                x = e * 5.15
                N.quader(x - .42, y - .42, -1., x + .42, y + .42, 1.3, 'marmor', ohne='u')
                if st < 2:
                    N.quader(x - .48, y - .48, 1.3, x + .48, y + .48, 1.42, 'marmor', ohne='u')
                n = (8, 5, 3)[st]
                N.dreh([(.34, 1.42), (.34, 1.6), (.2, 1.75), (.24, 1.95), (.12, 2.25), (.15, 2.4), (.08, 2.6), (.06, 4.3), (.12, 4.4), (.05, 4.55)] if st == 0 else [(.3, 1.3), (.1, 2.2), (.06, 4.55)], 'eisen', n=n, mitte=(x, y), zu=False)
                glas_laterne(N, x, y, 4.68, .72, st, 'eisen', 'milch', r0=.16, r1=.29)
    return zusatz


# ---------- Travertinbänder im Oval ----------
def pflaster(lib, aus):
    M = West('piazza-san-pietro', lib, aus, name='Piazza San Pietro', gross=8., atlas=(1024, 512, 256))
    M.foto('band', 'ro_travertin', 4., hell=.56, farbe=(1.04, 1., .90), schmutz=.5, var=.12, streifen=0, kante=0, streu=True, lose=2, kaefig=.05)
    z = .10
    def rand(w):  # Oval: zwei Kreise vor den Säulengängen, dazwischen flache Bögen
        c, s = math.cos(w), math.sin(w)
        t = -70 * abs(c) + math.sqrt((70 * c) ** 2 + 140 ** 2 - 70 ** 2)
        if abs(t * s) < 52:
            return t
        return 27 * abs(s) + math.sqrt((27 * s) ** 2 + 66 ** 2 - 27 ** 2)
    for st in (0, 1, 2):
        N = M.netz('pflaster%d' % st)
        weit, b = (5., 9., 24.)[st], (.45, .45, .5)[st]
        def band(p, q):
            L = math.dist(p, q)
            n = max(1, math.ceil(L / weit))
            nx, ny = -(q[1] - p[1]) / L * b, (q[0] - p[0]) / L * b
            o = [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for i in range(n + 1)]
            for a, c in zip(o, o[1:]):
                N.flaeche([(a[0] - nx, a[1] - ny, z), (c[0] - nx, c[1] - ny, z), (c[0] + nx, c[1] + ny, z), (a[0] + nx, a[1] + ny, z)], 'band')
        def bogen(r, w0, w1, n):
            w = [w0 + (w1 - w0) * i / n for i in range(n + 1)]
            P = lambda a, d: ((r(a) + d) * math.cos(a), (r(a) + d) * math.sin(a), z)
            for a, c in zip(w, w[1:]):
                N.flaeche([P(a, -b), P(a, b), P(c, b), P(c, -b)], 'band')
        for r in (20., 25.6):
            bogen(lambda _: r, 0, 2 * math.pi, (72, 48, 24)[st])
        g = 6.5  # halbe Breite der Gassen
        for k in range(8):
            w = math.pi * k / 4
            c, s = math.cos(w), math.sin(w)
            o = lambda u, v: (u * c - v * s, u * s + v * c)
            band(o(4.4, 0), o(19.5, 0))
            enden = []
            for e in (-1, 1):  # Schnitt der Gassenlinie mit dem Oval
                u = 30.
                for _ in range(40):
                    p = o(u, e * g)
                    u += (rand(math.atan2(p[1], p[0])) - math.hypot(*p)) * .8
                band(o(math.sqrt(25.6 ** 2 - g * g) + .4, e * g), o(u, e * g))
                p = o(u, e * g)
                enden.append(math.atan2(p[1], p[0]))
            w1 = w + math.pi / 4  # Bogen bis zur nächsten Gasse, gespiegelt an der Winkelhalbierenden der Achsen
            u = 30.
            c1, s1 = math.cos(w1), math.sin(w1)
            for _ in range(40):
                p = (u * c1 + g * s1, u * s1 - g * c1)
                u += (rand(math.atan2(p[1], p[0])) - math.hypot(*p)) * .8
            a0, a1 = enden[1], math.atan2(u * s1 - g * c1, u * c1 + g * s1)
            while a1 < a0:
                a1 += 2 * math.pi
            bogen(rand, a0, a1, (12, 8, 4)[st])
        band((73.5, -52.), (73.5, 52.))  # Schwelle zwischen den Enden der Säulengänge
        M.stufe(st, N, kaefig=.05)
    ring = [WP((rand(2 * math.pi * i / 24) - 1.) * math.cos(2 * math.pi * i / 24), (rand(2 * math.pi * i / 24) - 1.) * math.sin(2 * math.pi * i / 24)) for i in range(24)]
    M.fertig(*PLATZ, 0., name_lokal='Piazza San Pietro', sicht=900., grund=ring)


# ---------- Lampenobelisk der Via della Conciliazione ----------
def lampe(lib, aus):
    """Travertinobelisk mit eiserner Laterne und zwei Steinbänken, 9,9 m; Vorderseite +y zur Fahrbahn, Bänke längs der Straße"""
    M = MalS('lampenobelisk', lib, aus, name='Lampenobelisk', art='typ', atlas=(1024, 512, 128), gross=1.6)
    M.foto('trav', 'ro_travertin', 5., hell=.56, farbe=(1.07, 1., .88), schmutz=.55, var=.12, streifen=.5, kante=.015, dreck=(.14, .12, .09))
    laternenstoff(M)
    ring = lambda r: [(-r, -r), (r, -r), (r, r), (-r, r)]
    for st in (0, 1, 2):
        B = Teile(M, 'lampe%d' % st, st)
        N = B.N
        N.quader(-1.05, -1.05, -.8, 1.05, 1.05, .22, 'trav', ohne='u')
        B.profil(ring(.72), [(.16, .22), (.16, .5), (.1, .58), (0, .62), (0, 1.55), (.05, 1.6), (.12, 1.72), (.12, 1.84), (0, 1.92), (-.1, 1.95)] if st == 0 else [(.14, .22), (0, .6), (0, 1.6), (.1, 1.8), (-.1, 1.95)] if st == 1 else [(.1, .22), (-.1, 1.95)], 'trav', True)
        hoch = (4, 2, 1)[st]
        for k in range(hoch):  # Schaft in Trommeln
            z0, z1 = 1.95 + 5.75 * k / hoch, 1.95 + 5.75 * (k + 1) / hoch
            r0, r1 = .60 - .20 * k / hoch, .60 - .20 * (k + 1) / hoch
            B.profil(ring(.4), [(r0 - .4, z0), (r1 - .4, z1)], 'trav', True)
        B.profil(ring(.40), [(0, 7.7), (.07, 7.76), (.07, 7.9), (-.12, 8.0), (-.40, 8.02)] if st < 2 else [(0, 7.7), (-.40, 7.95)], 'trav', True)
        if st < 2:
            for e in (-1, 1):
                N.quader(e * 2.0 - .95, -.42, .32, e * 2.0 + .95, .42, .48, 'trav')
                for x in (1.45, 2.6):
                    N.quader(e * x - .14, -.34, -.3, e * x + .14, .34, .32, 'trav', ohne='uo')
        N.dreh([(.16, 7.95), (.1, 8.1), (.2, 8.22)], 'eisen', n=(8, 5, 4)[st], zu=False)
        if st == 0:
            for i in range(4):  # Zierbügel unter der Laterne
                w = math.pi * (i / 2 + .25)
                o = lambda r, z: (r * math.cos(w), r * math.sin(w), z)
                p = [o(.38, 7.95), o(.46, 8.1), o(.36, 8.26), o(.2, 8.3)]
                for a, b in zip(p, p[1:]):
                    stab(N, a, b, .025, 'eisen', 4)
        glas_laterne(N, 0, 0, 8.34, 1.05, st, 'eisen', 'milch', ecken=6, r0=.26, r1=.47)
        if st == 0:  # Zackenkranz auf der Haube
            for i in range(12):
                w = 2 * math.pi * i / 12
                N.dreh([(.045, 9.42), (0, 9.62)], 'eisen', n=3, mitte=(.5 * math.cos(w), .5 * math.sin(w)), zu=False)
        M.stufe(st, N, kaefig=(.03, .08, .2)[st])
    M.fertig(b=5.9, t=2.1, h=9.9, vorn='+y', gleich=True, dehnbar={'b': [.9, 1.1]}, hinweis='Bänke längs der Straße')


ALLE = {
    'burg': mit(mark_rom3.engelsburg), 'dom': mit(mark_rom6.peterskirche), 'obelisk': mit(mark_rom7.obelisk, kandelaber), 'brunnen': mit(mark_rom7.maderno), 'kolonnaden': mit(mark_rom7.kolonnaden),
    'engel_sued': mit(mark_rom5.ALLE['sued'], bruecken_laternen(-65., -38.)), 'engel_mitte': mit(mark_rom5.ALLE['mitte'], bruecken_laternen(-38., 13.)), 'engel_nord': mit(mark_rom5.ALLE['nord'], bruecken_laternen(13., 53.)),
    'pflaster': pflaster, 'lampe': lampe}
globals().update(ALLE)  # Formproben (S/mark/form.py) rufen die Teile beim Namen

if __name__ == '__main__':
    a = argumente()
    for n in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[n](a[0], a[1])
