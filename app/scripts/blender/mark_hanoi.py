# Wahrzeichen Hanoi: Flaggenturm, Ho-Chi-Minh-Mausoleum, Schildkrötenturm, Jadeberg-Tempel mit der roten Huc-Brücke, Lenin-Denkmal, Einsäulenpagode und Nationalversammlung.
# Grundrisse und Lage aus der Karte (OpenStreetMap), Höhen nach veröffentlichten Maßen und Fotos. Meter, x nach Osten, y nach Norden (gedreht um nord)
# Aufruf: blender -b --factory-startup -P mark_hanoi.py -- <Texturensammlung> <Ausgabeordner> [Funktion,…]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_asien import UNTEN, Dach, Gestellt, MalA, arbeite, bildfeld, giebelwand, kanten, quaderz, rahmen, ring, treppe, welt  # noqa: E402


def _farben(M):
    M.foto('putz', 'plastered_wall', 2.6, einfarbig=True, hell=.42, farbe=(1.04, 1., .86), schmutz=.55, var=.12, streifen=.60, patina=.10, moos=.10, kante=.02, dreck=(.06, .06, .05))
    M.foto('stein', 'Granite002B', 1.8, einfarbig=True, hell=.24, farbe=(1.02, 1., .95), schmutz=.35, var=.10, streifen=.25, kante=.01, nk=.6)
    M.foto('ziegelstein', 'asien_mauer', 2.6, einfarbig=True, hell=.25, farbe=(1.22, 1., .74), schmutz=.45, var=.16, streifen=.45, patina=.15, moos=.08, kante=.02, dichte=.7, dreck=(.07, .065, .05))
    M.foto('dach', 'asien_jhingati', 1.7, hell=.17, farbe=(1.05, .92, .84), schmutz=.4, var=.16, streifen=.25, patina=0., kante=0, dichte=.6, moos=.15, dreck=(.05, .05, .035))
    M.farbton('first', (.40, .36, .29), rau=.9, schmutz=.5, var=.12, streifen=.2, kante=.004, dichte=1., dreck=(.07, .065, .05))
    M.farbton('rand', (.17, .075, .050), rau=.9, schmutz=.4, var=.16, streifen=.1, kante=.004, dichte=1., dreck=(.05, .05, .035))
    M.foto('sparren', 'asien_sparren', 1.28, einfarbig=True, dichte=.35, hell=.060, farbe=(1.6, .80, .50), schmutz=.25, var=.10, streifen=0., patina=0., kante=.006)
    M.foto('koepfe', 'asien_sparren', 1.28, einfarbig=True, dichte=.4, hell=.060, farbe=(1.6, .80, .50), schmutz=.25, var=.10, streifen=0., patina=0., kante=.006)
    M.farbton('rot', (.42, .030, .018), rau=.55, schmutz=.25, var=.08, streifen=.10, kante=.004, dichte=1.)
    M.foto('holz', 'PaintedWood009C', 1.6, nk=.5, rau=1., einfarbig=True, hell=.060, farbe=(1.6, .80, .50), schmutz=.25, var=.10, streifen=.10, patina=0., kante=.006)
    M.farbton('dunkel', (.020, .020, .018), rau=.95, schmutz=0, var=.1, streifen=0, kante=0, dichte=.25)
    M.farbton('gelb', (.78, .50, .03), rau=.7, schmutz=.1, var=.05, streifen=0, kante=0, dichte=.8)
    M.farbton('fahne', (.60, .012, .010), rau=.8, schmutz=.08, var=.06, streifen=0, kante=0, dichte=1.)
    M.farbton('mast', (.52, .53, .53), rau=.4, schmutz=.2, var=.05, streifen=.1, kante=0, dichte=.8)
    M.foto('gras', 'Grass001', 2., hell=.14, farbe=(1., 1., .8), schmutz=.2, var=.25, streifen=0, patina=0, kante=0, dichte=.7)
    M.foto('fels', 'Rock051', 2.2, hell=.20, farbe=(1.02, 1., .92), schmutz=.5, var=.2, streifen=.2, moos=.3, kante=0, dichte=.7)


def auf(grund, hoehe, saum=8., ring_=None, boden=None):
    """Baugrund: Umriss und ebener Boden darunter auf hoehe Metern über dem Meer (die Höhendaten sind in der Stadt um ein, zwei Meter unruhig)"""
    return dict(grund=grund, hoehe=hoehe, eben=dict(ring=ring_ or grund, hoehe=boden or hoehe, rand=1., saum=saum))


def _kasten(N, x, y, z0, z1, mat, oben=None, dx=0., dy=0., boe=0., ring_=True):
    """Geböschter Block um (dx, dy): halbe Maße x, y oben, unten um boe breiter; Sockel unter den Boden"""
    for p, q, a, b in zip(ring(x + boe, y + boe), ring(x + boe, y + boe)[1:] + ring(x + boe, y + boe)[:1], ring(x, y), ring(x, y)[1:] + ring(x, y)[:1]):
        F, L = rahmen(p, q)
        pl = N.mal.plan((F[2], F[3], 0))
        if z0 <= 0:
            N.flaeche([(p[0] + dx, p[1] + dy, UNTEN), (q[0] + dx, q[1] + dy, UNTEN), (q[0] + dx, q[1] + dy, z0), (p[0] + dx, p[1] + dy, z0)], mat, plan=pl)
        N.flaeche([(p[0] + dx, p[1] + dy, z0), (q[0] + dx, q[1] + dy, z0), (b[0] + dx, b[1] + dy, z1), (a[0] + dx, a[1] + dy, z1)], mat, plan=pl)
    N.flaeche([(p[0] + dx, p[1] + dy, z1) for p in ring(x, y)], oben or mat)


def _fahne(N, x, y, z, b, h, st, dreh=0.):
    """Wehende rote Fahne mit gelbem Stern, beidseitig"""
    G = Gestellt(N, x, y, dreh, z)
    n = (12, 6, 2)[st]
    welle = lambda u: .16 * b * math.sin(u * 5.2) * u ** .7
    fall = lambda u: -.10 * h * u * u
    P = lambda u, v, d=0.: (u * b, welle(u) + d, v * h + fall(u))
    for i in range(n):
        q = [P(i / n, 0), P((i + 1) / n, 0), P((i + 1) / n, 1), P(i / n, 1)]
        G.flaeche(q, 'fahne'), G.flaeche(q[::-1], 'fahne')
    if st < 2:  # Stern in schmalen Streifen, damit er der Welle folgt
        r, m = .30 * h, []
        for k in range(10):
            a, l = math.pi / 2 + k * math.pi / 5, r * (1 if k % 2 == 0 else .382)
            m.append((.5 + l * math.cos(a) / b, .5 + l * math.sin(a) / h))
        for s in (-1, 1):
            for k in range(10):
                q = [P(.5, .5, s * .035), P(*m[k], s * .035), P(*m[(k + 1) % 10], s * .035)]
                G.flaeche(q if s < 0 else q[::-1], 'gelb')


# ---------- Flaggenturm ----------
FLAGGE = (21.032591, 105.839825)


def _bogentuer(N, F, b, h, st, tafel=True):
    quaderz(N, F, -b / 2 - .5, b / 2 + .5, -.05, .22, -.3, h + .9, 'putz', 'uh')
    n = (10, 5, 3)[st]
    x, y, nx, ny = F
    P = lambda u, z: (x - ny * u + nx * .24, y + nx * u + ny * .24, z)
    r = b / 2
    um = [(-r, -.2), (r, -.2)] + [(r * math.cos(math.pi * k / n), h - r + r * math.sin(math.pi * k / n)) for k in range(n + 1)]
    N.flaeche([P(*p) for p in um], 'dunkel')
    if tafel and st < 2:
        quaderz(N, F, -.9, .9, .2, .32, h + .1, h + .7, 'stein', 'h')


def _flaggenturm(M, st):
    """Drei gestufte Ziegelterrassen, darauf der achteckige, sich verjüngende Turm mit Fächerfenstern, achteckiger Ausguck und Fahnenmast"""
    N = M.netz('flagge%d' % st)
    stufen = [(20.6, 3.1), (13.5, 6.8), (6.4, 11.9)]
    z = 0.
    for i, (r, zo) in enumerate(stufen):
        _kasten(N, r, r, z, zo, 'ziegelstein', 'stein', boe=.35)
        for p, q in kanten(ring(r, r)):  # Brüstung mit Gitterfeldern
            F, L = rahmen(p, q)
            if st == 2:
                quaderz(N, F, -L / 2, L / 2, -.35, 0., zo, zo + .95, 'ziegelstein', 'u')
                continue
            quaderz(N, F, -L / 2, L / 2, -.35, .06, zo, zo + .22, 'putz', 'u'), quaderz(N, F, -L / 2, L / 2, -.38, .10, zo + .8, zo + .98, 'putz', '')
            n = round(L / 2.7)
            for k in range(n + 1):
                u = -L / 2 + L * k / n
                quaderz(N, F, max(-L / 2, u - .25), min(L / 2, u + .25), -.36, .08, zo + .2, zo + .82, 'putz', 'uo')
            quaderz(N, F, -L / 2, L / 2, -.24, -.10, zo + .2, zo + .82, 'ziegelstein', 'uolr')
            if st == 0:
                for k in range(n):  # dunkle Durchbrüche
                    for j in range(3):
                        u = -L / 2 + L * (k + (j + 1) / 4) / n
                        quaderz(N, F, u - .13, u + .13, -.12, -.08, zo + .34, zo + .68, 'dunkel', 'h')
            quaderz(N, F, -L / 2 - .1, L / 2 + .1, -.1, .12, zo - .34, zo - .12, 'putz', 'h')
        z = zo
    # Freitreppen zur ersten Terrasse, Bogentüren in den oberen beiden
    if st < 2:
        for s in (-1, 1):
            treppe(N, (s * 9., -20.6, 0., -1.), 1.6, 5.2, 0., 3.1, st, mat='stein', wange=.35)
            quaderz(N, (s * 9., -20.6, 0., -1.), -1.5, 1.5, -.5, .3, 3.0, 4.2, 'dunkel', 'hu') if False else None
    for s, (p, q) in enumerate(kanten(ring(13.6, 13.6))):
        F, L = rahmen(p, q)
        _bogentuer(N, F, 1.9, 2.7 + 3.1, st) if False else None
        _bogentuer(Gestellt(N, 0., 0., 0., 3.1), F, 1.9, 2.6, st)
    for s, (p, q) in enumerate(kanten(ring(6.5, 6.5))):
        F, L = rahmen(p, q)
        _bogentuer(Gestellt(N, 0., 0., 0., 6.8), F, 1.7, 2.7, st)
    # Achteckturm
    n8 = lambda r, a0=22.5: [(r * math.cos(math.radians(a0 + 45 * k)), r * math.sin(math.radians(a0 + 45 * k))) for k in range(8)]
    def mantel(r0, r1, z0, z1, mat, zu=False):
        a, b = n8(r0), n8(r1)
        for k in range(8):
            j = (k + 1) % 8
            F, L = rahmen(a[k], a[j])
            N.flaeche([(*a[k], z0), (*a[j], z0), (*b[j], z1), (*b[k], z1)], mat, plan=N.mal.plan((F[2], F[3], 0)))
        if zu:
            N.flaeche([(*p, z1) for p in b], mat)
    zt, zk = 11.9, 27.6
    mantel(3.9, 3.7, zt, zt + 1.4, 'putz'), mantel(3.7, 3.7, zt + 1.4, zt + 1.45, 'putz', True)
    mantel(3.4, 2.55, zt + 1.4, zk, 'ziegelstein')
    if st < 2:
        for k in range(8):  # Fächer- und Rundfenster an den Seiten übereinander
            a = math.radians(45 * k)
            for i, t in enumerate((.12, .28, .44, .60, .76, .90)):
                if (k + i) % 2 and st:
                    continue
                r = (3.4 + (2.55 - 3.4) * t) * math.cos(math.pi / 8)
                F = (r * math.cos(a), r * math.sin(a), math.cos(a), math.sin(a))
                zz = zt + 1.4 + (zk - zt - 1.4) * t
                m = 6 if st == 0 else 3
                x, y, nx, ny = F
                P = lambda u, v, z_: (x - ny * u + nx * v, y + nx * u + ny * v, z_)
                for g, v, mat in ((1.25, .05, 'putz'), (1., .09, 'dunkel')):
                    um = [(-.16 * g, -.06 * (g > 1)), (.16 * g, -.06 * (g > 1))] + [(.46 * g * math.sin(w), .52 * g * math.cos(w)) for w in [math.radians(52 - 104 * j / m) for j in range(m + 1)]]
                    N.flaeche([P(u, v, zz + z_) for u, z_ in um], mat)
            if st == 0:
                e = (3.4 * .985 * math.cos(a + math.pi / 8), 3.4 * .985 * math.sin(a + math.pi / 8))
    mantel(2.9, 2.9, zk - .1, zk + .35, 'putz', True), mantel(2.55, 2.9, zk - .5, zk - .1, 'putz')
    mantel(2.45, 2.4, zk + .35, zk + 3.6, 'putz')
    for k in range(8):  # Ausguck: acht Fenster
        a = math.radians(45 * k)
        r = 2.43 * math.cos(math.pi / 8)
        _w = Gestellt(N, 0., 0., 0., zk + .35)
        quaderz(_w, (r * math.cos(a), r * math.sin(a), math.cos(a), math.sin(a)), -.48, .48, -.05, .04, 1.0, 2.5, 'dunkel', 'h')
    mantel(2.95, 2.95, zk + 3.6, zk + 3.95, 'putz', True), mantel(2.45, 2.95, zk + 3.3, zk + 3.6, 'putz')
    mantel(2.0, .5, zk + 3.95, zk + 4.7, 'putz', True)
    zm = zk + 4.6
    N.dreh([(.16, zm), (.10, zm + 7.9), (0., zm + 8.05)], 'mast', n=(10, 6, 4)[st])
    _fahne(N, .10, 0., zm + 3.7, 6., 4., st, dreh=-38.)
    return N


def flaggenturm(lib, aus):
    M = MalA('flag-tower-of-hanoi', lib, aus, name='Flaggenturm von Hanoi', gross=2., atlas=(2048, 1024, 512))
    _farben(M)
    for st in (0, 1, 2):
        M.stufe(st, _flaggenturm(M, st), kaefig=(.06, .3, .7)[st])
    w = welt(*FLAGGE, 7.)
    M.fertig(*FLAGGE, 7., name_lokal='Cột cờ Hà Nội', deckt=['flag-tower-of-hanoi', 'hanoi-flag-tower'], sicht=5000, **auf([w(x, y) for x, y in ((-21.2, -26.5), (21.2, -26.5), (21.2, 21.2), (-21.2, 21.2))], 16.4))


# ---------- Mausoleum ----------
def _mausoleum(M, st):
    """Grauer Granit in sichtbaren Platten: breiter Unterbau in Stufen, darauf die Pfeilerhalle mit rotbraunen Feldern, das nach außen geneigte Gesims und die flache Deckstufe.
    Maße an Fotos abgenommen (Gesamthöhe 21,6 m, Unterbau 41,2 m breit). Schauseite -y (Platz im Osten), ohne Schrift"""
    N = M.netz('mausoleum%d' % st)
    TIEF = -6.  # das Gelände fällt nach Süden bis zu 2 m ab: die Tribünen reichen so weit in den Boden
    for x, y, z0, z1, mat in ((20.6, 18.1, 0., 1.5, 'granit'), (18.9, 16.6, 1.5, 6.3, 'granit'), (14.2, 13.0, 6.3, 7.8, 'granit'), (11.6, 11.2, 7.8, 9.2, 'granit')):
        _kasten(N, x, y, z0, z1, mat, 'hell')
        if st < 2:  # vorstehende Deckplatte
            for p, q in kanten(ring(x, y)):
                F, L = rahmen(p, q)
                quaderz(N, F, -L / 2 - .10, L / 2 + .10, -.3, .10, z1 - .26, z1 + .02, 'hell', 'hlr')  # die Enden deckt die Nachbarseite
    X, Y, z0, z1 = 9.5, 9.1, 9.2, 16.8
    _kasten(N, X - 1.5, Y - 1.5, z0, z1, 'rotstein')
    for s, (p, q) in enumerate(kanten(ring(X, Y))):  # quadratische Pfeiler, dazwischen Felder aus rotem Marmor
        F, L = rahmen(p, q)
        n = 5 if s % 2 == 0 else 6
        for k in range(n + 1):
            u = -L / 2 + .65 + (L - 1.3) * k / n
            if k == n:
                continue  # die Ecke gehört zur nächsten Seite
            quaderz(N, F, u - .65, u + .65, -1.3, 0., z0, z1, 'granit', 'uo')
            if st == 0:  # Kannelur: zwei schmale Kanten je Pfeiler
                for v in (-.42, .42):
                    quaderz(N, F, u + v - .07, u + v + .07, 0., .07, z0 + .35, z1 - .2, 'hell', 'h')
        quaderz(N, F, -L / 2 - .12, L / 2 + .12, -1.6, .12, z0, z0 + .35, 'hell', 'hulr')
        if st < 2:
            for k in range(n):  # schmale helle Fuge in jedem Feld
                u = -L / 2 + .65 + (L - 1.3) * (k + .5) / n
                quaderz(N, F, u - .05, u + .05, -1.5, -1.44, z0 + .3, z1, 'rotdunkel', 'huo')
    # Gesims: dunkles Band, darüber die schräg nach außen steigende Blende
    g0, g1, g2 = z1, z1 + .55, 20.2
    _kasten(N, X + .15, Y + .15, g0, g1, 'dunkelgranit')
    r0, r1 = ring(X + .3, Y + .3), ring(X + 1.5, Y + 1.5)
    N.flaeche([(*p, g0) for p in ring(X + .15, Y + .15)][::-1], 'dunkelgranit')
    N.flaeche([(*p, g1) for p in r0][::-1], 'dunkelgranit')
    for (p, q), (c, d) in zip(kanten(r0), kanten(r1)):
        F, L = rahmen(p, q)
        N.flaeche([(*p, g1), (*q, g1), (*d, g2 - .5), (*c, g2 - .5)], 'granit', plan=N.mal.plan((F[2], F[3], 0)))
    _kasten(N, X + 1.6, Y + 1.6, g2 - .5, g2, 'hell')
    N.flaeche([(*p, g2 - .5) for p in ring(X + 1.6, Y + 1.6)][::-1], 'hell')
    _kasten(N, 7.0, 6.7, g2, 21.6, 'granit', 'hell')
    # Eingang im Unterbau, Treppe
    F = (0., -16.6, 0., -1.)
    quaderz(N, F, -4.6, 4.6, .0, .12, 1.5, 5.6, 'dunkel', 'hu')
    if st < 2:
        quaderz(N, F, -5.0, 5.0, .0, .30, 5.3, 5.75, 'hell', 'h')
        for s in (-1, 1):
            quaderz(N, F, s * 4.8 - .22, s * 4.8 + .22, 0., .30, 1.5, 5.3, 'hell', 'huo')
        quaderz(N, F, -1.7, 1.7, .12, .16, 1.5, 4.8, 'rotstein', 'hu')
        treppe(N, (0., -18.1, 0., -1.), 5.2, 2.6, 0., 1.5, st, mat='hell', wange=.4)
        for s in (-1, 1):  # Ehrentribünen zu beiden Seiten
            for i in range(4):
                N.quader(s * 23. - (0 if s > 0 else 34.), -14. + i * 1.6, TIEF, s * 23. + (34. if s > 0 else 0), 0. if i == 3 else -12.4 + i * 1.6, 1.0 + i * .55, 'granit', ohne='u' if i == 3 else 'un')
    else:
        for s in (-1, 1):
            N.quader(s * 23. - (0 if s > 0 else 34.), -12., TIEF, s * 23. + (34. if s > 0 else 0), 0., 2.2, 'granit', ohne='u')
    return N


def mausoleum(lib, aus):
    M = MalA('ho-chi-minh-mausoleum', lib, aus, name='Ho-Chi-Minh-Mausoleum', gross=2.2, atlas=(2048, 1024, 512))
    _farben(M)
    M.foto('granit', 've_masegni', 6.4, einfarbig=True, hell=.170, farbe=(.98, 1., 1.), schmutz=.35, var=.10, streifen=.35, kante=.01)
    M.foto('hell', 'Granite002B', 2.4, einfarbig=True, hell=.24, farbe=(1.01, 1., .97), schmutz=.30, var=.08, streifen=.18, kante=.01, nk=.5)
    M.foto('dunkelgranit', 'Granite002B', 2., einfarbig=True, hell=.075, farbe=(1., 1., 1.), schmutz=.1, var=.06, streifen=.05, kante=0, nk=.4)
    M.foto('rotstein', 'Granite002B', 2., einfarbig=True, hell=.17, farbe=(1.75, .78, .52), schmutz=.15, var=.08, streifen=.12, kante=0, nk=.4)
    M.farbton('rotdunkel', (.075, .032, .022), rau=.6, schmutz=.1, var=.05, streifen=0, kante=0, dichte=.5)
    for st in (0, 1, 2):
        M.stufe(st, _mausoleum(M, st), kaefig=(.06, .3, .7)[st])
    p = (21.036779, 105.834695)
    w = welt(*p, 281.)
    M.fertig(*p, 281., name_lokal='Lăng Chủ tịch Hồ Chí Minh', deckt=['ho-chi-minh-mausoleum'], sicht=3000, front=101., **auf([w(x, y) for x, y in ((-20.8, -21.), (20.8, -21.), (20.8, 18.3), (-20.8, 18.3))], 17., 14., [w(x, y) for x, y in ((-58., -22.), (58., -22.), (58., 2.), (21.5, 2.), (21.5, 19.), (-21.5, 19.), (-21.5, 2.), (-58., 2.))]),
             weg=[[w(x, y) for x, y in ((s * 23., -14.2), (s * 57., -14.2), (s * 57., .2), (s * 23., .2))] for s in (-1, 1)])


# ---------- Schildkrötenturm ----------
def _schwungdach(N, st, X, Y, z, h, ue, auf=.5, art='irimoya', dg=None, dick=.12, haut='dach'):
    D = Dach(N, st, X, Y, z, h, art, ue=ue, hohl=.30, auf=auf, lauf=min(X, Y) * .8, weit=.12, dick=dick, haut=haut, **({'dg': dg, 'ein': .2} if art == 'irimoya' else {}))
    D.decke()
    D.traufe(leiste='first', koepfe='rot', holz='rot', unter='rot', spitze='rot', sp=.34, echt=(), rund=False)
    if art == 'irimoya':
        w = Y - dg
        giebelwand(D, -w * .97, w * .97, D.P(0, 0., dg, -.2)[2], 'first', x=X - dg - .06)
    for s in range(4):
        t = D.D - .05 if art == 'zelt' else min(D.D, dg or D.D) - .05
        k = (5, 3, 1)[st]
        D.grat([D._ecke(s, t + (.06 - t) * i / k) for i in range(k + 1)], .20, .20, .05, mat='first', kappe='first')
    return D


def _turmdach(N, st, x, y, z):
    """Oberstes Dach des Schildkrötenturms: Ziegelwalm mit hellen Graten, in den Ecken aufgerollte Drachen, in der Mitte die Perle"""
    n = (4, 2, 1)[st]
    prof = lambda t: (1.22 - .62 * t, 1.22 - .95 * t, .62 * t + .10 * (1 - t) ** 2)
    for i in range(n):
        (a0, b0, z0), (a1, b1, z1) = prof(i / n), prof((i + 1) / n)
        for (p, q), (c, d) in zip(kanten(ring(x * a0, y * b0)), kanten(ring(x * a1, y * b1))):
            N.flaeche([(*p, z + z0), (*q, z + z0), (*d, z + z1), (*c, z + z1)], 'dach')
    r = ring(x * 1.22, y * 1.22)
    for p, q in kanten(r):
        F, L = rahmen(p, q)
        quaderz(N, F, -L / 2 - .03, L / 2 + .03, -.25, .03, z - .06, z + .12, 'putz', 'hlr')
    N.quader(-x * .60, -.13, z + .55, x * .60, .13, z + .86, 'putz', ohne='u')
    N.dreh([(.10, z + .8), (.22, z + .98), (.20, z + 1.12), (.08, z + 1.22), (0., z + 1.42)], 'putz', n=(8, 6, 4)[st])
    bogen = [(1.10, .02, .20), (1.22, .30, .17), (1.20, .62, .14), (1.02, .80, .11), (.86, .66, .08), (.92, .50, .04)] if st == 0 else [(1.10, .02, .20), (1.22, .42, .16), (1.02, .80, .06)]
    for sx in (-1, 1):  # Drachen: aufgerollte Bänder über den vier Ecken
        for sy in (-1, 1):
            for (a, za, wa), (b, zb, wb) in zip(bogen, bogen[1:]):
                P = lambda f, zz, v: (sx * x * f, sy * (y * 1.08 + v), z + zz)
                e = [(a - wa / x / 2, za), (a + wa / x / 2, za), (b + wb / x / 2, zb), (b - wb / x / 2, zb)]
                w = sx * sy * (1 if zb > za else -1)  # nach unten laufende Stücke drehen die Laufrichtung noch einmal um

                def setze(q, dreh):
                    N.flaeche(q[::-1] if dreh else q, 'putz')
                for v in (.08, -.08):  # Vorder- und Rückseite; die Laufrichtung kehrt sich mit sx, sy und v um
                    setze([P(*c, v) for c in e], w * v > 0)
                setze([P(*e[1], .08), P(*e[1], -.08), P(*e[2], -.08), P(*e[2], .08)], w > 0)
                setze([P(*e[0], .08), P(*e[0], -.08), P(*e[3], -.08), P(*e[3], .08)], w < 0)


INSEL = 1.0  # Rasen der Schildkröteninsel über dem Seespiegel


def _inselrand(a):
    """Rand der Schildkröteninsel in Richtung a: abgerundetes Rechteck mit leicht unruhigem Ufer"""
    c, q, w = math.cos(a), math.sin(a), 1 + .015 * math.sin(5 * a + 1.) + .012 * math.sin(9 * a + .4)
    return 13.3 * w * math.copysign(abs(c) ** .72, c), 15.5 * w * math.copysign(abs(q) ** .72, q)


def _schildkroete(M, st):
    """Tháp Rùa nach Fotos vermessen (Breite unten 6,28 m, Höhe 9,1 m): Sockel mit Stufen, zwei Geschosse mit Spitzbögen (vorn drei, der mittlere breiter, seitlich zwei) und Brüstung,
    kleiner Aufsatz mit rundem Fenster unter einem Ziegelkranz, Laterne mit Drachendach. Flache Grasinsel.
    +y zeigt nach Osten: die Seiten mit drei Bögen schauen nach Osten und Westen (Karte: 5,1 x 6,2 m, längs von Nord nach Süd)"""
    N = M.netz('thaprua%d' % st)
    # Insel nach dem Umriss der Karte (22 x 27 m, längs von Nord nach Süd), ringsum gut 1 m größer, damit das Ufer der Karte darunter verschwindet
    n = (44, 22, 14)[st]

    def P(k, f, z):
        x, y = _inselrand(2 * math.pi * k / n)
        return (.95 - y * f, -.35 + x * f, z)  # Modell steht mit +y nach Osten
    for k in range(n):
        k1 = (k + 1) % n
        N.flaeche([P(k, 1.10, -4.), P(k1, 1.10, -4.), P(k1, 1.03, -.75), P(k, 1.03, -.75)], 'fels')
        N.flaeche([P(k, 1.03, -.75), P(k1, 1.03, -.75), P(k1, .93, -.20), P(k, .93, -.20)], 'gras')
        N.flaeche([P(k, .93, -.20), P(k1, .93, -.20), P(k1, .50, 0.), P(k, .50, 0.)], 'gras')
    N.flaeche([P(k, .50, 0.) for k in range(n)], 'gras')
    _kasten(N, 3.45, 2.60, 0., .66, 'putz')
    if st < 2:  # vier Stufen vor dem mittleren Bogen, auf beiden Langseiten
        for s in (-1, 1):
            for i in range(3):
                quaderz(N, (0., s * 2.60, 0., s), -.62, .62, i * .26, (i + 1) * .26, -.1, .62 - i * .2, 'putz', 'uh')

    def geschoss(x, y, z0, h, vorn, seite, bruest, feld):
        """Wände mit Bögen von z0 bis z0 + h, darüber Gesims und Brüstung der Höhe bruest"""
        zt = z0 + h + bruest
        for s, (p, q) in enumerate(kanten(ring(x, y))):
            F, L = rahmen(p, q)
            oeff = vorn if s % 2 == 0 else seite
            if st == 2:
                N.flaeche([(*p, z0), (*q, z0), (*q, zt), (*p, zt)], 'putz')
                for u, b, hb, k in oeff:
                    quaderz(N, F, u - b * .45, u + b * .45, 0., .04, z0 + .04, z0 + hb + b * k * .55, 'dunkel', 'hulro')
                quaderz(N, F, -L / 2 + .3, L / 2 - .3, 0., .04, z0 + h + .10, zt - .14, feld, 'hulro')
                quaderz(N, F, -L / 2 - .17, L / 2 + .17, -.28, .17, zt - .12, zt, 'putz', 'hlr')
                continue
            N.wand(p, q, z0, z0 + h, 'putz', [dict(u=L / 2 + u, z=z0 + .04, b=b, h=hb, bogen='spitz', fuell='dunkel', tief=.55, steil=k) for u, b, hb, k in oeff], tiefe=.55)
            m = [-L / 2 + .17] + [(oeff[i][0] + oeff[i][1] / 2 + oeff[i + 1][0] - oeff[i + 1][1] / 2) / 2 for i in range(len(oeff) - 1)] + [L / 2 - .17]
            for u in m:  # Wandpfeiler, durch die Brüstung bis zur Zipfelhöhe
                quaderz(N, F, u - .17, u + .17, 0., .08, z0, z0 + h - .12, 'putz', 'huo')
                quaderz(N, F, u - .17, u + .17, -.30, .15, z0 + h + .06, zt + .10, 'putz', 'u')
            for za, zb, v in ((z0 + h - .12, z0 + h + .08, .20), (zt - .12, zt, .17)):
                quaderz(N, F, -L / 2 - v, L / 2 + v, -.28, v, za, zb, 'putz', 'hlr')
            quaderz(N, F, -L / 2, L / 2, -.22, .04, z0 + h + .08, zt - .12, feld, 'uoh')
            if feld == 'dunkel' and st == 0:  # Baluster vor dem dunklen Grund
                for i in range(round(L / .24)):
                    u = -L / 2 + (i + .5) * L / round(L / .24)
                    quaderz(N, F, u - .05, u + .05, .03, .10, z0 + h + .08, zt - .12, 'putz', 'uoh')
        N.flaeche([(*p, z0 + h + .06) for p in ring(x - .2, y - .2)], 'putz')
        return zt

    z = geschoss(3.14, 2.30, .66, 2.27, [(-2.02, .78, .97, .85), (0., 1.32, .73, .75), (2.02, .78, .97, .85)], [(-.95, .80, .96, .85), (.95, .80, .96, .85)], .76, 'ziegel')
    z = geschoss(2.90, 2.08, z - .02, 1.70, [(-1.86, .62, .68, .85), (0., 1.0, .53, .75), (1.86, .62, .68, .85)], [(-.88, .64, .67, .85), (.88, .64, .67, .85)], .56, 'dunkel')
    # Aufsatz mit rundem Fenster
    x, y, z0, z1 = 1.62, 1.22, z - .56, z + .86
    for s, (p, q) in enumerate(kanten(ring(x, y))):
        F, L = rahmen(p, q)
        if st == 2:
            N.flaeche([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], 'putz')
        else:
            N.wand(p, q, z0, z1, 'putz', [dict(u=L / 2, z=z + .06, b=.62, h=0., bogen='kreis', fuell='dunkel', tief=.35)] if s % 2 == 0 else [dict(u=L / 2, z=z + .0, b=.55, h=.42, bogen='spitz', fuell='dunkel', tief=.35, steil=.6)], tiefe=.35)
            for u in (-L / 2 + .14, L / 2 - .14):
                quaderz(N, F, u - .14, u + .14, 0., .06, z0, z1 - .06, 'putz', 'huo')
        if st == 2 and s % 2 == 0:
            quaderz(N, F, -.28, .28, 0., .04, z + .12, z + .62, 'dunkel', 'hulro')
    for (p, q), (c, d) in zip(kanten(ring(x + .16, y + .16)), kanten(ring(1.30, .92))):  # Ziegelkranz
        F, L = rahmen(p, q)
        N.flaeche([(*p, z1 + .04), (*q, z1 + .04), (*d, z1 + .46), (*c, z1 + .46)], 'dach')
        quaderz(N, F, -L / 2 - .03, L / 2 + .03, -.3, .03, z1 - .08, z1 + .05, 'putz', 'hlr')
    if st < 2:
        for a, b in ring(x + .08, y + .08):  # Zipfel auf den Ecken des Kranzes
            N.quader(a - .09, b - .09, z1 + .02, a + .09, b + .09, z1 + .34, 'putz', ohne='u')
    z2 = z1 + .46
    _kasten(N, 1.26, .88, z2 - .1, z2 + .62, 'putz')
    if st == 0:
        for p, q in kanten(ring(1.26, .88)):
            F, L = rahmen(p, q)
            quaderz(N, F, -L / 2 + .25, L / 2 - .25, 0., .05, z2 + .10, z2 + .46, 'first', 'h')
    _turmdach(N, st, 1.26, .90, z2 + .62)
    return N


def schildkroete(lib, aus):
    M = MalA('turtle-tower', lib, aus, name='Schildkrötenturm', gross=1.4, atlas=(1024, 1024, 512))
    _farben(M)
    M.foto('putz', 'plastered_wall', 2.6, einfarbig=True, hell=.46, farbe=(1.03, 1., .88), schmutz=.70, var=.16, streifen=.85, patina=.10, moos=.12, kante=.02, dreck=(.055, .055, .05))
    M.farbton('ziegel', (.26, .13, .085), rau=.9, schmutz=.5, var=.2, streifen=.4, kante=0, dichte=1.)
    for st in (0, 1, 2):
        M.stufe(st, _schildkroete(M, st), kaefig=(.05, .2, .5)[st])
    p = (21.027873, 105.852293)
    w = welt(*p, 90.)
    M.fertig(*p, 90., name_lokal='Tháp Rùa', deckt=['turtle-tower'], sicht=2500, **auf([w(x, y) for x, y in ((-14.6, -13.8), (16.6, -13.8), (16.6, 13.1), (-14.6, 13.1))], SEE + .4, 6.,
             # ebener Boden nur unter der Insel und knapp unter Wasser, sonst schauen seine Ecken neben der Insel heraus
             [w(.95 - .84 * _inselrand(math.radians(a))[1], -.35 + .84 * _inselrand(math.radians(a))[0]) for a in range(0, 360, 24)], SEE - .3))


# ---------- Jadeberg-Tempel und Huc-Brücke ----------
def _halle(N, st, x, y, z, X, Y, h, dh, dreh=0., offen=False, zwei=False, wand='gelbputz'):
    """Vietnamesische Tempelhalle: rote Säulen, Ziegeldach mit geschwungenen Ecken"""
    G = Gestellt(N, x, y, dreh, z)
    _kasten(G, X + .8, Y + .8, 0., .45, 'stein')
    if not offen:
        for i, (p, q) in enumerate(kanten(ring(X - .9, Y - .9))):
            F, L = rahmen(p, q)
            G.flaeche([(*p, .45), (*q, .45), (*q, h + .4), (*p, h + .4)], wand)
            if st < 2 and i % 2 == 0:
                for k in range(3):
                    quaderz(G, F, (k - 1) * L * .3 - L * .11, (k - 1) * L * .3 + L * .11, 0., .05, .45, h * .8, 'rot', 'hu')
    r = .15
    n = (max(2, round(X * 2 / 2.4)), max(1, round(Y * 2 / 2.6)))
    if st < 2:
        for i in range(n[0] + 1):
            for j in range(n[1] + 1):
                if 0 < i < n[0] and 0 < j < n[1]:
                    continue
                a, b = -X + 2 * X * i / n[0], -Y + 2 * Y * j / n[1]
                G.dreh([(r, .45), (r, h + .1)], 'rot', n=(8, 5)[st], mitte=(a, b), zu=False)
        for p, q in kanten(ring(X + .1, Y + .1)):
            F, L = rahmen(p, q)
            quaderz(G, F, -L / 2, L / 2, -.22, 0., h - .35, h, 'rot', '')
    if zwei:  # zweites Dach
        D = Dach(G, st, X + 1.1, Y + 1.1, h, 1.0, 'rock', tief=1.9, ue=1.1, hohl=.3, auf=.42, lauf=1.6, weit=.1, dick=.12, haut='dach')
        D.decke(), D.traufe(leiste='first', koepfe='rot', holz='rot', unter='rot', spitze='rot', sp=.34, echt=(), rund=False)
        for s in range(4):
            D.grat([D._ecke(s, D.D - .05), D._ecke(s, D.D * .4), D._ecke(s, .06)], .18, .18, .05, mat='first', kappe='first')
        G.quader(-X + .75, -Y + .75, h + .5, X - .75, Y - .75, h + 1.75, 'rot', ohne='uo')
        X, Y, h = X - .75, Y - .75, h + 1.6
    D = _schwungdach(G, st, X + 1.1, Y + 1.1, h, dh, 1.1, dg=(Y + 1.1) * .62)
    D.firste(.24, .34, .20, .20, mat='first') if False else None
    zf = D.P(0, 0., D.D, .02)[2]
    b = X + 1.1 - (Y + 1.1) * .62
    D.grat([(-b, 0., zf), (b, 0., zf)], .24, .36, mat='first')
    if st < 2:
        for s in (-1, 1):  # Drachenenden
            q = [(s * b, zf + .3), (s * (b + .25), zf + .55), (s * (b + .05), zf + .95), (s * (b - .3), zf + .4)]
            for v in (-1, 1):
                f = [(a, v * .08, c) for a, c in q]
                G.flaeche(f if v * s < 0 else f[::-1], 'first')
    return G


def _huc(N, st, a, b, z0, bogen, B=1.35):
    """Rote Holzbrücke im flachen Bogen auf Pfahlpaaren, mit Geländer"""
    L = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    P = lambda t, q, dz=0.: (a[0] + ux * L * t + uy * q, a[1] + uy * L * t - ux * q, z0 + bogen * (1 - (2 * t - 1) ** 2) + dz)
    n = (30, 15, 6)[st]
    for i in range(n):
        t, u = i / n, (i + 1) / n
        N.flaeche([P(t, B), P(u, B), P(u, -B), P(t, -B)], 'bruecke')
        N.flaeche([P(t, -B, -.28), P(u, -B, -.28), P(u, B, -.28), P(t, B, -.28)], 'bruecke')
        for s in (-1, 1):
            for d0, d1, w in ((-.28, .04, .06), (.94, 1.06, .06), (.28, .36, .04)) if st < 2 else ((-.28, 1.06, .06),):
                q = [P(t, s * (B + w), d0), P(u, s * (B + w), d0), P(u, s * (B + w), d1), P(t, s * (B + w), d1)]
                N.flaeche(q if s > 0 else q[::-1], 'bruecke')
                q = [P(t, s * (B - w), d0), P(u, s * (B - w), d0), P(u, s * (B - w), d1), P(t, s * (B - w), d1)]
                N.flaeche(q[::-1] if s > 0 else q, 'bruecke')
                q = [P(t, s * B - w, d1), P(u, s * B - w, d1), P(u, s * B + w, d1), P(t, s * B + w, d1)]
                N.flaeche(q[::-1], 'bruecke')
    if st == 1:  # aus der Ferne trägt eine geschlossene Füllung das Geländer, sonst zerfällt es in Striche
        for i in range(n):
            for s in (-1, 1):
                q = [P(i / n, s * B, .0), P((i + 1) / n, s * B, .0), P((i + 1) / n, s * B, .98), P(i / n, s * B, .98)]
                N.flaeche(q, 'bruecke'), N.flaeche(q[::-1], 'bruecke')
    m = (32, 16, 0)[st]
    for i in range(m + 1 if m else 0):
        for s in (-1, 1):
            p = P(i / m, s * B)
            N.quader(p[0] - .07, p[1] - .07, p[2] - .2, p[0] + .07, p[1] + .07, p[2] + 1.22, 'bruecke', ohne='u')
            if st == 0 and i < m:  # Andreaskreuz in jedem Feld
                for z_a, z_b in ((.36, .94), (.94, .36)):
                    for r in (-1, 1):
                        q = [P(i / m, s * B + r * .025, z_a - .04), P((i + 1) / m, s * B + r * .025, z_b - .04), P((i + 1) / m, s * B + r * .025, z_b + .04), P(i / m, s * B + r * .025, z_a + .04)]
                        N.flaeche(q if r > 0 else q[::-1], 'bruecke')
    k = 16
    for i in range(1, k):
        for s in (-1, 1):
            p = P(i / k, s * (B - .1), -.2)
            if st == 2:
                N.quader(p[0] - .13, p[1] - .13, -4.5, p[0] + .13, p[1] + .13, p[2], 'bruecke', ohne='uo')
            else:
                N.dreh([(.14, -4.5), (.14, p[2])], 'bruecke', n=(8, 5)[st], mitte=p[:2], zu=False)
        if st < 2:
            p, q = P(i / k, -B, -.4), P(i / k, B, -.4)
            F, l = rahmen(p[:2], q[:2])
            quaderz(N, F, -l / 2 - .2, l / 2 + .2, -.12, .12, p[2] - .12, p[2] + .13, 'bruecke', '')


UFER = 1.1  # Weg auf der Insel über dem Seespiegel


def _ngocson(M, st):
    N = M.netz('ngocson%d' % st)
    um = [(-39., 6.), (-32., -4.), (-19., -11.), (-7., -12.), (5., -9.), (12., 3.), (15.5, 14.), (15.5, 27.), (12.5, 38.), (4., 44.5), (-7., 47.), (-21., 45.5), (-32., 40.), (-38., 29.), (-41., 17.)]
    for p, q in zip(um, um[1:] + um[:1]):  # Ufermauer
        F, L = rahmen(p, q)
        N.flaeche([(*p, -4.5), (*q, -4.5), (*q, 0.), (*p, 0.)], 'fels', plan=N.mal.plan((F[2], F[3], 0)))
        quaderz(N, F, -L / 2 - .1, L / 2 + .1, -.35, .08, 0., .30, 'fels', 'u')
    mx, my = -13., 17.
    inn = [(mx + (x - mx) * .84, my + (y - my) * .84) for x, y in um]
    for (p, q), (c, d) in zip(zip(um, um[1:] + um[:1]), zip(inn, inn[1:] + inn[:1])):
        N.flaeche([(*p, 0.), (*q, 0.), (*d, 0.), (*c, 0.)], 'gras')
    N.flaeche([(*p, 0.) for p in inn], 'platten')
    # Tempel: Vorhalle und Haupthalle hintereinander (Schauseite Süden), Pavillon der Wellenabwehr davor
    _halle(N, st, -12.9, 17.4, 0., 8.2, 3.6, 3.4, 2.9)
    _halle(N, st, -12.9, 26.6, 0., 8.2, 4.6, 3.9, 3.5)
    _halle(N, st, -12.9, 35., 0., 5.6, 2.6, 3.2, 2.4)
    _halle(N, st, -7.5, -1.1, 0., 3.3, 2.9, 3.0, 2.0, offen=True, zwei=True)
    # Dac-Nguyet-Lau: Tor am Kopf der Brücke, unten gemauert mit Bogen, oben der Pavillon
    G = Gestellt(N, 9.6, 31.9, 85.)
    G.quader(-2.4, -1.5, UNTEN, 2.4, 1.5, 3.6, 'putz', ohne='u')
    for s in (-1, 1):
        F = (0., s * 1.5, 0., s)
        quaderz(G, F, -.85, .85, 0., .04, 0., 2.6, 'dunkel', 'hu')
        for v in (-1, 1):
            quaderz(G, (v * 1.6, s * 1.5, 0., s), -.35, .35, 0., .05, 1.2, 2.6, 'platten', 'h')
    H = Gestellt(G, 0., 0., 0., 3.3)
    _halle(H, st, 0., 0., 0., 1.9, 1.25, 2.3, 1.4, wand='putz')
    _huc(N, st, (11., 32.1), (57., 27.9), .45, 1.9)
    return N


def ngocson(lib, aus):
    M = MalA('ngoc-son-temple', lib, aus, name='Jadeberg-Tempel und Huc-Brücke', gross=1.8, atlas=(2048, 1024, 512))
    _farben(M)
    M.farbton('bruecke', (.56, .028, .026), rau=.5, schmutz=.15, var=.06, streifen=.06, kante=.004, dichte=1.)
    M.foto('gelbputz', 'plastered_wall', 2.6, einfarbig=True, hell=.42, farbe=(1.25, 1., .55), schmutz=.4, var=.08, streifen=.35, patina=.05, kante=.01)
    M.foto('platten', 'asien_mauerboden', 2.2, einfarbig=True, hell=.24, farbe=(1.05, 1., .88), schmutz=.35, var=.12, streifen=0, moos=.1, patina=0., kante=0)
    for st in (0, 1, 2):
        M.stufe(st, _ngocson(M, st), kaefig=(.05, .25, .6)[st])
    p = (21.0305, 105.8525)
    w = welt(*p, 0.)
    M.fertig(*p, 0., name_lokal='Đền Ngọc Sơn', deckt=['ngoc-son-temple', 'the-huc-bridge', 'temple-of-the-jade-mountain'], sicht=2500, **auf([w(x, y) for x, y in ((-36., 4.), (-20., -6.), (5., -5.), (15., 14.), (12., 35.), (-12., 40.), (-36., 27.))], SEE + 1.15, 12., None, SEE + .1))


# ---------- Lenin-Denkmal ----------
def _lenin(M, st):
    """Standbild auf dem Granitblock: Mantel offen, rechte Hand am Revers, linker Arm hängt"""
    from mark_figuren_asien import haut_netz
    N = M.netz('lenin%d' % st)
    N.quader(-6.5, -5.5, UNTEN, 6.5, 5.5, .45, 'stein', ohne='u'), N.quader(-4.2, -3.6, .4, 4.2, 3.6, .8, 'stein', ohne='u')
    _kasten(N, 1.45, 1.25, .8, 3.5, 'stein', boe=.12)
    ab = N.marke()
    # Figur in Kopfhöhen: Höhe 1, schaut nach -y
    e, k = (lambda m, r: ('e', m, r)), (lambda a, b, r, s: ('k', a, b, r, s))
    T = [.030,
         k((.055, 0., .05), (.052, .0, .27), .036, .044), k((-.055, .02, .05), (-.052, .01, .27), .036, .044), k((.052, 0., .27), (.045, .005, .48), .046, .060), k((-.052, .01, .27), (-.045, .005, .48), .046, .060),  # Beine
         e((.058, -.035, .022), (.036, .072, .024)), e((-.058, -.01, .022), (.036, .072, .024)),  # Schuhe
         e((0., .01, .53), (.098, .070, .085)), e((0., 0., .66), (.112, .074, .125)), e((0., .012, .76), (.132, .062, .055)),  # Rumpf
         k((.0, .058, .74), (.0, .070, .36), .100, .100), k((.095, .025, .72), (.115, .030, .34), .040, .052), k((-.095, .025, .72), (-.115, .030, .34), .040, .052),  # Mantel hinten und an den Seiten
         k((.135, .01, .765), (.172, .015, .60), .044, .038), k((.172, .015, .60), (.160, -.015, .45), .036, .028), e((.158, -.022, .425), (.024, .028, .036)),  # linker Arm
         k((-.135, .01, .765), (-.180, -.01, .635), .044, .038), k((-.180, -.01, .635), (-.085, -.088, .700), .036, .028), e((-.075, -.092, .712), (.026, .024, .028)),  # rechter Arm am Revers
         .010, k((0., .0, .79), (0., -.004, .855), .038, .036), e((0., -.004, .905), (.044, .054, .060)), e((0., .010, .925), (.046, .052, .046)), e((0., -.034, .872), (.026, .024, .026)), e((0., -.060, .898), (.009, .013, .013)),
         e((0., -.050, .884), (.018, .010, .006)), k((0., -.046, .858), (0., -.052, .842), .012, .006), e((.045, .002, .900), (.007, .012, .016)), e((-.045, .002, .900), (.007, .012, .016)),
         k((.030, -.070, .78), (.055, -.066, .60), .012, .014), k((-.030, -.070, .78), (-.055, -.066, .60), .012, .014)]
    haut_netz(N, T, (.0120, .0195, .040)[st], .012, 'figur')
    N.strecke(5.2, 5.2, 5.2, ab=ab)
    N.schiebe(0., .05, 3.48, ab=ab)
    return N


def lenin(lib, aus):
    M = MalA('lenin-monument-hanoi', lib, aus, name='Lenin-Denkmal', gross=1.2, atlas=(1024, 512, 256))
    _farben(M)
    M.farbton('figur', (.105, .110, .098), rau=.6, schmutz=.45, var=.12, streifen=.35, kante=.01, dichte=1.6, dreck=(.03, .03, .025))
    M.rund = True
    M.winkel = 80.
    for st in (0, 1, 2):
        M.stufe(st, _lenin(M, st), kaefig=(.03, .10, .3)[st])
    p = (21.031696, 105.839388)
    w = welt(*p, 225.)
    M.fertig(*p, 225., name_lokal='Tượng đài Lê-nin', sicht=900, front=45., **auf([w(x, y) for x, y in ring(6.6, 5.6)], 17.3))


# ---------- Einsäulenpagode ----------
def _einsaeule(M, st):
    """Holzpagode auf einer Säule im Lotosteich, Treppe von Süden, durchbrochene Einfassung"""
    N = M.netz('einsaeule%d' % st)
    X, Y = 8.8, 8.2
    N.flaeche([(*p, .16) for p in ring(X, Y)], 'wasser')
    for i, (p, q) in enumerate(kanten(ring(X, Y))):
        F, L = rahmen(p, q)
        teile = [(-L / 2, L / 2)] if i else [(-L / 2, -1.4), (1.4, L / 2)]
        for a, b in teile:
            quaderz(N, F, a - .2, b + .2, -.35, .1, UNTEN, .3, 'putz', 'u'), quaderz(N, F, a, b, -.25, .0, .3, .8, 'gitter', 'uo'), quaderz(N, F, a - .2, b + .2, -.35, .1, .8, .95, 'putz', '')
            if st < 2:
                n = max(1, round((b - a) / 2.2))
                for k in range(n + 1):
                    u = a + (b - a) * k / n
                    quaderz(N, F, u - .18, u + .18, -.33, .08, .3, 1.12, 'putz', 'u')
    N.dreh([(.62, -1.6), (.60, 3.0)], 'stein', n=(16, 9, 6)[st], zu=False)
    # Tragwerk: acht geschwungene Arme
    for k in range(4):
        G = Gestellt(N, 0., 0., 45. + 90. * k)
        G.quader(.4, -.12, 1.4, 1.0, .12, 1.7, 'holz')
        pf = [(.5, 1.5), (1.1, 1.8), (1.7, 2.35), (2.0, 3.05)]
        for (a, z0), (b, z1) in zip(pf, pf[1:]) if st < 2 else ((pf[0], pf[-1]),):
            for s in (-1, 1):
                q = [(a, s * .12, z0 - .16), (b, s * .12, z1 - .16), (b, s * .12, z1 + .1), (a, s * .12, z0 + .1)]
                G.flaeche(q if s < 0 else q[::-1], 'holz')
            G.flaeche([(b, -.12, z1 - .16), (a, -.12, z0 - .16), (a, .12, z0 - .16), (b, .12, z1 - .16)], 'holz')
            G.flaeche([(a, -.12, z0 + .1), (b, -.12, z1 + .1), (b, .12, z1 + .1), (a, .12, z0 + .1)], 'holz')
    N.quader(-2.1, -2.1, 2.95, 2.1, 2.1, 3.25, 'holz')
    for s, (p, q) in enumerate(kanten(ring(1.5, 1.5))):
        F, L = rahmen(p, q)
        N.flaeche([(*p, 3.25), (*q, 3.25), (*q, 5.3), (*p, 5.3)], 'holz')
        quaderz(N, F, -.6, .6, 0., .05, 3.25, 5.0, 'rot' if s else 'dunkel', 'hu')
    if st < 2:
        for p, q in kanten(ring(2.0, 2.0)):
            F, L = rahmen(p, q)
            for k in range(5):
                u = -L / 2 + L * k / 4
                quaderz(N, F, u - .06, u + .06, -.12, 0., 3.25, 5.3 if k in (0, 4) else 4.1, 'holz', 'u')
            for z in (3.5, 4.0):
                quaderz(N, F, -L / 2, L / 2, -.1, -.02, z, z + .1, 'holz', 'lr')
    _schwungdach(N, st, 2.75, 2.75, 5.25, 2.0, 1.2, auf=.65, dg=1.75)
    zf = 7.35
    N.quader(-1.05, -.12, 7.1, 1.05, .12, 7.5, 'first')
    if st < 2:  # Drachen und Mondscheibe auf dem First
        N.dreh([(.0, 7.5), (.2, 7.55), (.26, 7.75), (.2, 7.95), (0., 8.0)], 'first', n=8)
        for s in (-1, 1):
            q = [(s * .35, 7.5), (s * 1.05, 7.5), (s * 1.25, 7.85), (s * .95, 7.75), (s * .55, 7.85)]
            for v in (-1, 1):
                f = [(a, v * .07, b) for a, b in q]
                N.flaeche(f if v * s < 0 else f[::-1], 'first')
    treppe(N, (0., -2.1, 0., -1.), .85, 6.3, 0., 3.25, min(st, 1), mat='ziegelstein', wange=.35) if st < 2 else N.schraeg([(-1.1, -8.4, 0.), (1.1, -8.4, 0.), (1.1, -2.1, 3.25), (-1.1, -2.1, 3.25)], 'ziegelstein')
    return N


def einsaeule(lib, aus):
    M = MalA('one-pillar-pagoda', lib, aus, name='Einsäulenpagode', gross=1.3, atlas=(1024, 1024, 512))
    _farben(M)
    M.farbton('wasser', (.030, .050, .030), rau=.10, schmutz=0, var=.1, streifen=0, kante=0, dichte=.5)
    M.farbton('gitter', (.10, .20, .12), rau=.5, schmutz=.4, var=.2, streifen=.2, kante=0, dichte=1.)
    for st in (0, 1, 2):
        M.stufe(st, _einsaeule(M, st), kaefig=(.05, .2, .5)[st])
    p = (21.035856, 105.833614)
    w = welt(*p, 0.)
    M.fertig(*p, 0., name_lokal='Chùa Một Cột', deckt=['one-pillar-pagoda'], sicht=900, **auf([w(x, y) for x, y in ring(9.2, 8.6)], 10.6))


# ---------- Nationalversammlung ----------
def _parlament(M, st):
    """Quadratischer Bau mit dichter Lamellenfassade, weit auskragendem Dach und dem runden Saal, der aus der Mitte ragt"""
    N = M.netz('parlament%d' % st)
    _kasten(N, 51., 51., 0., 5.2, 'sandstein')
    R, z0, z1 = 46., 5.2, 27.
    for p, q in kanten(ring(R, R)):
        F, L = rahmen(p, q)
        N.flaeche([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], 'glas')
        n = (30, 15, 8)[st]
        for k in range(n + 1):
            u = -L / 2 + L * k / n
            b = .55 if st < 2 else 1.4
            quaderz(N, F, max(-L / 2, u - b), min(L / 2, u + b), 0., 2.0, z0, z1, 'sandstein', 'huo')
        if st < 2:
            for z in (10.4, 15.8, 21.2):
                quaderz(N, F, -L / 2, L / 2, 0., .6, z, z + 1.1, 'sandstein', 'hlr')
        quaderz(N, F, -11., 11., .0, 2.3, z0, z0 + 12., 'glas', 'hu')
    N.quader(-50.5, -50.5, z1, 50.5, 50.5, z1 + 3.2, 'sandstein')
    N.quader(-44., -44., z1 + 3.2, 44., 44., z1 + 4.6, 'dachgrau', ohne='u')
    n = (40, 24, 12)[st]
    N.dreh([(20., z1 + 4.), (24.5, z1 + 10.5), (24.5, z1 + 12.), (22.5, z1 + 12.)], 'sandstein', n=n)
    if st < 2:
        for k in range(24):
            a = 2 * math.pi * k / 24
            F = (22.4 * math.cos(a), 22.4 * math.sin(a), math.cos(a), math.sin(a))
            quaderz(N, F, -1.4, 1.4, -.4, .5, z1 + 5.4, z1 + 9., 'glas', 'h')
    return N


def parlament(lib, aus):
    M = MalA('national-assembly-building-of-vietnam', lib, aus, name='Nationalversammlung', gross=3., atlas=(1024, 512, 256))
    _farben(M)
    M.foto('sandstein', 'Travertine009', 3., einfarbig=True, hell=.46, farbe=(1.08, 1., .84), schmutz=.2, var=.05, streifen=.15, patina=0., kante=.01)
    M.farbton('glas', (.050, .062, .066), rau=.15, schmutz=.1, var=.08, streifen=0, kante=0, dichte=.6)
    M.farbton('dachgrau', (.26, .25, .23), rau=.9, schmutz=.3, var=.1, streifen=0, kante=0, dichte=.4)
    for st in (0, 1, 2):
        M.stufe(st, _parlament(M, st), kaefig=(.10, .5, 1.)[st])
    p = (21.037112, 105.837519)
    w = welt(*p, 11.)
    M.fertig(*p, 11., name_lokal='Tòa nhà Quốc hội', deckt=['national-assembly-building-of-vietnam'], sicht=4000, front=281., **auf([w(x, y) for x, y in ring(51.5, 51.5)], 18.6, 14.))


SEE = 12.75  # Spiegel des Hoan-Kiem-Sees in der Welt, gemessen mit welt-kachel.ts
ALLE = dict(flaggenturm=flaggenturm, mausoleum=mausoleum, schildkroete=schildkroete, ngocson=ngocson, lenin=lenin, einsaeule=einsaeule, parlament=parlament)
if __name__ == '__main__':
    arbeite(ALLE, argumente())
