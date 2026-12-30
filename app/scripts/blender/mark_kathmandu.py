# Wahrzeichen Kathmandu: Pagodentempel, Königspalast und Kumari-Haus am Durbar-Platz, Kasthamandap; Swayambhunath mit Stupa, Schreinen, Shikharas, Gebetsfahnen und der langen Treppe, auf der die Strecke läuft.
# Grundrisse und Lage aus der Karte (OpenStreetMap), Höhen nach veröffentlichten Maßen und Fotos. Achsen der Bauten am Durbar-Platz: +y zeigt nach Kompass 11,6 Grad (Achse des Palasts). Meter
# Aufruf: blender -b --factory-startup -P mark_kathmandu.py -- <Texturensammlung> <Ausgabeordner> [Funktion,…]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_asien import UNTEN, Dach, Gestellt, MalA, arbeite, bildfeld, feld, kanten, quaderz, rahmen, ring, saeule, treppe, welt  # noqa: E402

FENSTER, FRIES = (.5, 1.), (.25, .5)
NORD = 11.6
PLATZ = (27.7041, 85.3065)


def ort(x, y, um=PLATZ):
    """Meter ab dem Bezugspunkt (Ost, Nord) -> (lat, lon)"""
    lon, lat = welt(*um, 0.)(x, y)
    return lat, lon


def _farben(M):
    holz = dict(einfarbig=True, schmutz=.25, var=.10, streifen=.10, patina=0., kante=.006, dreck=(.03, .018, .012))
    M.foto('ziegel', 'asien_jhingati', 1.6, hell=.155, farbe=(1., 1., 1.), schmutz=.35, var=.16, streifen=.25, patina=0., kante=0, dichte=.5, moos=.12, dreck=(.06, .05, .035))
    M.farbton('first', (.155, .062, .038), rau=.9, schmutz=.35, var=.16, streifen=.1, kante=.004, dichte=1., dreck=(.06, .045, .03))
    M.farbton('rand', (.17, .066, .040), rau=.9, schmutz=.35, var=.16, streifen=.1, kante=.004, dichte=1., dreck=(.06, .045, .03))
    M.foto('backstein', 'asien_mauer', 2.5, einfarbig=True, hell=.150, farbe=(1.95, .74, .46), patina=.05, kante=.01, dichte=.6, schmutz=.30, var=.13, streifen=.22, dreck=(.07, .045, .035))
    M.foto('stufe', 'asien_mauer', 2.5, einfarbig=True, hell=.165, farbe=(1.75, .80, .55), patina=.10, kante=.02, dichte=.7, schmutz=.35, var=.14, streifen=.15, dreck=(.07, .05, .04))
    M.foto('holz', 'PaintedWood009C', 1.6, nk=.5, rau=1., hell=.060, farbe=(1.55, .92, .62), **holz)
    M.foto('sparren', 'asien_sparren', 1.28, dichte=.35, hell=.055, farbe=(1.55, .92, .62), **{**holz, 'streifen': 0.})
    M.foto('koepfe', 'asien_sparren', 1.28, dichte=.4, hell=.060, farbe=(1.55, .92, .62), **{**holz, 'streifen': 0.})
    M.foto('schnitz', 'asien_newar', 1., rau=1., bild=True, schmutz=.12, var=.05, streifen=.05, patina=0, kante=0, dichte=.6)
    M.farbton('gold', (.62, .37, .10), rau=.38, schmutz=.45, var=.12, streifen=.1, kante=.004, dichte=1.4, dreck=(.10, .06, .03))
    M.farbton('dunkel', (.022, .013, .010), rau=.95, schmutz=0, var=.1, streifen=0, kante=0, dichte=.25)
    M.foto('stein', 'Granite002B', 1.6, einfarbig=True, hell=.20, farbe=(1.04, 1., .92), schmutz=.4, var=.14, streifen=.2, moos=.06, kante=.012, nk=.6)
    M.foto('weiss', 'plastered_wall', 2.5, einfarbig=True, hell=.62, farbe=(1.03, 1., .93), schmutz=.35, var=.05, streifen=.35, patina=.05, kante=.004, dreck=(.26, .22, .17))
    M.farbton('rot', (.40, .035, .022), rau=.8, schmutz=.2, var=.08, streifen=.05, kante=0, dichte=.8)


def _wandbild(N, F, u0, u1, z0, z1, uv, v=.06, mat='schnitz', rand=True):
    """Geschnitztes Feld vor der Wand, mit Seitenflächen"""
    x, y, nx, ny = F
    P = lambda u, w, z: (x - ny * u + nx * w, y + nx * u + ny * w, z)
    bildfeld(N, [P(u0, v, z0), P(u1, v, z0), P(u1, v, z1), P(u0, v, z1)], mat, uv)
    if rand:
        quaderz(N, F, u0, u1, -.05, v, z0, z1, 'holz', 'vh')


def _fries(N, a, b, z0, z1, v=.10):
    """Geschnitztes Band entlang einer Wand, 4 m breite Kachel auf die Höhe gestreckt"""
    F, L = rahmen(a, b)
    w = L / max(2.2, (z1 - z0) * 4.)
    _wandbild(N, F, -L / 2 - v, L / 2 + v, z0, z1, (0, w, *FRIES), v)


def _fenster(N, F, u, z, b, h, st, ohren=True, feld_=0):
    """Newarisches Gitterfenster: geschnitztes Feld, darüber und darunter weit ausladende Balken"""
    _wandbild(N, F, u - b / 2, u + b / 2, z, z + h, (feld_ / 4, (feld_ + 1) / 4, *FENSTER), .10, rand=st == 0)
    if st == 0 and ohren:
        for za, zb, w, v in ((z + h, z + h + .16, .42, .20), (z - .14, z, .30, .18)):
            quaderz(N, F, u - b / 2 - w, u + b / 2 + w, -.03, v, za, zb, 'holz', 'h')


def _tuer(N, F, u, z, b, h, st):
    """Dreiteilige Tür: dunkle Öffnung in der Mitte, geschnitzte Pfosten, breiter Sturz"""
    _wandbild(N, F, u - b / 2, u + b / 2, z, z + h, (0, max(1, round(b / 1.6)) / 4, *FENSTER), .09, rand=st == 0)
    quaderz(N, F, u - b * .16, u + b * .16, .0, .13, z, z + h * .80, 'dunkel', 'hu')
    if st < 2:
        quaderz(N, F, u - b * .78, u + b * .78, -.03, .26, z + h, z + h + .24, 'holz', 'h')
        if st == 0:
            for s in (-1, 1):
                quaderz(N, F, u + s * b * .20 - .07, u + s * b * .20 + .07, .0, .20, z, z + h, 'holz', 'hu')
            quaderz(N, F, u - b * .62, u + b * .62, -.03, .20, z - .16, z, 'stein', 'h')


def _gajur(N, x, y, z, h, st, mat='gold'):
    """Vergoldete Turmbekrönung: Glocke, Wulst, Spitze"""
    p = [(.50, 0.), (.52, .08), (.36, .12), (.40, .30), (.34, .48), (.16, .56), (.24, .62), (.16, .70), (.07, .78), (.05, .92), (0., 1.)]
    N.dreh([(r * h * .62, z + t * h) for r, t in (p if st == 0 else p[::2] + [(0., 1.)])], mat, n=(12, 7, 4)[st], mitte=(x, y))


def newdach(N, st, a, w, z, h, oben, n_streben=0, zs=None, ww=None, mat='ziegel', ecke='gold', auf=.12, hohl=.05):
    """Ein Dach der Pagode: Traufe halb a, oben halb w (0 = Spitze), z: Traufkante, h: Anstieg; Streben von der Wand (halb ww, Höhe zs) schräg nach außen unter die Traufe"""
    art = 'zelt' if oben else 'rock'
    ue = a - (ww or w)
    D = Dach(N, st, a, a, z, h, art, tief=None if oben else a - w, ue=min(ue, a * .8), hohl=hohl, auf=auf, lauf=min(a * .30, 1.3), weit=.06, dick=.14, haut=mat)
    D.decke()
    D.traufe(leiste='holz', koepfe='holz', holz='holz', unter='holz', spitze='holz', sp=.30, echt=(), rund=False)
    for s in range(4):  # Eckgrate mit aufgebogener Zunge
        t0, k = (D.D - .05, (4, 2, 1)[st])
        pf = [D._ecke(s, t0 + (.08 - t0) * i / k) for i in range(k + 1)]
        D.grat(pf, .24, .13, .04, mat='first' if mat == 'ziegel' else mat, kappe='rand' if mat == 'ziegel' else mat)
        if st < 2:
            e, i_ = pf[-1], pf[-2]
            dx, dy = e[0] - i_[0], e[1] - i_[1]
            l = math.hypot(dx, dy)
            dx, dy = dx / l, dy / l
            q = [(e[0], e[1], e[2] - .12), (e[0] + dx * .45, e[1] + dy * .45, e[2] + .10), (e[0] + dx * .62, e[1] + dy * .62, e[2] + .48), (e[0] + dx * .25, e[1] + dy * .25, e[2] + .20), (e[0], e[1], e[2] + .16)]
            for v in (-1, 1):
                N.flaeche([(p[0] - dy * .05 * v, p[1] + dx * .05 * v, p[2]) for p in (q if v < 0 else q[::-1])], ecke)
            for (px, py, pz), (rx, ry, rz) in zip(q, q[1:] + q[:1]):  # Schmalseiten
                N.flaeche([(px - dy * .05, py + dx * .05, pz), (px + dy * .05, py - dx * .05, pz), (rx + dy * .05, ry - dx * .05, rz), (rx - dy * .05, ry + dx * .05, rz)], ecke)
    if n_streben and st < 2:  # geschnitzte Streben mit Götterfiguren
        ww, um = ww or w, (a - (ww or w))
        zu = lambda v: z + D.prof(a - ww - v) - .42
        v1 = um * .66
        for s, (p, q) in enumerate(kanten(ring(ww, ww))):
            F, L = rahmen(p, q)
            x, y, nx, ny = F
            P = lambda u, v, zz: (x - ny * u + nx * v, y + nx * u + ny * v, zz)
            n = n_streben if st == 0 else max(2, n_streben // 2 + 1)
            for i in range(n):
                u, b = -L / 2 + L * (i + .5) / n if n > 1 else 0., .15 if st == 0 else .20
                za, zb = zs, zu(v1)
                m = (i + s) % 8 / 8
                vorn = [P(u - b, .10, za), P(u + b, .10, za), P(u + b, v1, zb), P(u - b, v1, zb)]
                bildfeld(N, vorn, 'schnitz', (m, m + .125, 0., .25))
                if st == 0:
                    hint = [P(u - b, -.04, za + .10), P(u + b, -.04, za + .10), P(u + b, v1 - .14, zb + .05), P(u - b, v1 - .14, zb + .05)]
                    N.flaeche([vorn[1], hint[1], hint[2], vorn[2]], 'holz', plan=N.mal.pl((-ny, nx, 0), 'strebe'))
                    N.flaeche([hint[0], vorn[0], vorn[3], hint[3]], 'holz', plan=N.mal.pl((ny, -nx, 0), 'strebe'))
    return D


def terrassen(N, st, r, stufen, mat='stufe', treppen=(0,), b=1.3):
    """Gestufter Sockel: stufen = [(Halbmaß, Oberkante), …] von unten nach oben; Freitreppe auf den genannten Seiten"""
    z = UNTEN
    for i, (h, zo) in enumerate(stufen):
        for p, q in kanten(ring(h, h * r)):
            F, L = rahmen(p, q)
            N.flaeche([(*p, z), (*q, z), (*q, zo), (*p, zo)], mat, plan=N.mal.plan((F[2], F[3], 0)))
            if st < 2:
                quaderz(N, F, -L / 2 - .05, L / 2 + .05, -.3, .05, zo - .14, zo + .01, 'stein', 'h')
        N.flaeche([(-h, -h * r, zo), (h, -h * r, zo), (h, h * r, zo), (-h, h * r, zo)], mat)
        z = zo - .05
    if st < 2:
        for s in treppen:
            ho, zo = stufen[-1]
            hu = stufen[0][0]
            nx, ny = ((0, -1), (1, 0), (0, 1), (-1, 0))[s]
            k = r if s % 2 == 0 else 1.
            treppe(N, (nx * ho * k, ny * ho * k, nx, ny), b, (hu - ho) * k + .35, 0., zo + .01, st, mat='stein', wange=.3, steig=.2)


def pagode(N, st, z, stock, gajur=1.6, tuer=(1.9, 2.2), kleine=False, wand='backstein'):
    """Newarische Pagode auf z. stock: Liste (halbe Wandbreite, Höhe Boden bis Traufkante, halbe Traufbreite, Dachanstieg, Zahl der Streben, Dachstoff)"""
    for i, (w, h, a, dh, ns, mat) in enumerate(stock):
        letzte = i == len(stock) - 1
        ze = z + h
        zo = ze + dh * (a - w) / a * .9 + .1 if letzte else ze + dh
        w2 = 0. if letzte else stock[i + 1][0]
        hoch_an_wand = lambda q: ze + dh * (a - q) / (a - w2) * .97 - .3
        for s, (p, q) in enumerate(kanten(ring(w, w))):
            F, L = rahmen(p, q)
            zt = hoch_an_wand(w)
            N.flaeche([(*p, z - .3), (*q, z - .3), (*q, zt), (*p, zt)], wand, plan=N.mal.plan((F[2], F[3], 0)))
            zs = max(z + h * .42, ze - (a - w) * .85)
            if st < 2:
                _fries(N, p, q, zs - .42, zs - .02)
                if i == 0:
                    _tuer(N, F, 0., z, tuer[0], tuer[1], st)
                    if L > 4.4:
                        for v in (-1, 1):
                            _fenster(N, F, v * L * .355, z + .95, min(1.0, L * .14), 1.15, st, feld_=1)
                elif not kleine:
                    n = 3 if L > 4 else 1
                    for k in range(n):
                        hh = min(.95, zs - .5 - z - .1)
                        if hh > .4:
                            _fenster(N, F, (k - (n - 1) / 2) * L * .30, z + .08, min(.95, L * .22), hh, st, feld_=2)
            else:
                _wandbild(N, F, -.9, .9, z, z + min(2., h * .6), (0, .25, *FENSTER), .05, rand=False)
        newdach(N, st, a, w2, ze, dh, letzte, ns, zs, w, mat)
        z = ze + dh
    _gajur(N, 0., 0., z - .25, gajur, st)
    return z


# ---------- Trailokya Mohan Narayan ----------
def _trailokya(M, st):
    N = M.netz('trailokya%d' % st)
    terrassen(N, st, .955, [(6.55, .6), (5.85, 1.25), (5.4, 1.9), (4.95, 2.5), (4.4, 3.1)], treppen=(0, 1, 2, 3), b=1.0)
    G = Gestellt(N, 0., 0., 0., 3.1)
    if st < 2:  # Säulengang um die Zella
        for p, q in kanten(ring(3.55, 3.55)):
            for k in range(4):
                x, y = p[0] + (q[0] - p[0]) * k / 4, p[1] + (q[1] - p[1]) * k / 4
                G.quader(x - .11, y - .11, 0., x + .11, y + .11, 2.75, 'holz', ohne='uo')
            F, L = rahmen(p, q)
            quaderz(G, F, -L / 2 - .3, L / 2 + .3, -.13, .13, 2.62, 2.9, 'holz', '')
    pagode(G, st, 0., [(2.75, 3.5, 4.75, 1.9, 7, 'ziegel'), (2.05, 2.05, 3.45, 1.45, 5, 'ziegel'), (1.35, 1.75, 2.35, 1.75, 3, 'ziegel')], gajur=1.5, tuer=(1.7, 2.1), wand='weiss')
    return N


def auf(grund, hoehe, saum=6.):
    """Baugrund: Umriss und ebener Boden darunter auf hoehe Metern über dem Meer (die Höhendaten sind zwischen den Häusern um ein, zwei Meter unruhig, der Platz ist eben)"""
    return dict(grund=grund, hoehe=hoehe, eben=dict(ring=grund, hoehe=hoehe, rand=1., saum=saum))


def _setze(M, bau, platz, kaefig=(.06, .25, .6), **meta):
    for st in (0, 1, 2):
        M.stufe(st, bau(M, st), kaefig=kaefig[st])
    M.fertig(*platz, NORD, **meta)


def trailokya(lib, aus):
    M = MalA('trailokya-mohan-narayan', lib, aus, name='Trailokya-Mohan-Narayan-Tempel', gross=1.6, atlas=(2048, 1024, 512))
    _farben(M)
    p = ort(-22.2, -15.7)
    w = welt(*p, NORD)
    _setze(M, _trailokya, p, name_lokal='त्रैलोक्य मोहन नारायण', sicht=1500, **auf([w(x, y) for x, y in ring(6.7, 6.5)], 1312.7))


# ---------- Maju Dega ----------
def _maju(M, st):
    N = M.netz('maju%d' % st)
    n = 9
    terrassen(N, st, 1., [(11.2 - 6.0 * i / (n - 1), .80 * (i + 1)) for i in range(n)] if st < 2 else [(11.2 - 6.0 * i / 2, 2.4 * (i + 1)) for i in range(3)], treppen=(0, 1, 2, 3), b=1.5)
    G = Gestellt(N, 0., 0., 0., 7.2)
    if st < 2:
        for p, q in kanten(ring(4.1, 4.1)):
            for k in range(5):
                x, y = p[0] + (q[0] - p[0]) * k / 5, p[1] + (q[1] - p[1]) * k / 5
                G.quader(x - .13, y - .13, 0., x + .13, y + .13, 3., 'holz', ohne='uo')
            F, L = rahmen(p, q)
            quaderz(G, F, -L / 2 - .3, L / 2 + .3, -.14, .14, 2.85, 3.2, 'holz', '')
    pagode(G, st, 0., [(3.1, 3.9, 5.7, 2.2, 8, 'ziegel'), (2.5, 2.4, 4.2, 1.8, 6, 'ziegel'), (1.75, 2.1, 2.95, 2.2, 4, 'ziegel')], gajur=1.8, tuer=(2.0, 2.3))
    return N


def maju(lib, aus):
    M = MalA('maju-dega', lib, aus, name='Maju Dega', gross=2., atlas=(2048, 1024, 512))
    _farben(M)
    p = ort(-32.2, 18.4)
    w = welt(*p, NORD)
    _setze(M, _maju, p, name_lokal='माजु देग', sicht=2000, **auf([w(x, y) for x, y in ring(11.6, 11.6)], 1311.1))


# ---------- Taleju ----------
def _taleju(M, st):
    N = M.netz('taleju%d' % st)
    terrassen(N, st, 1., [(22., 3.2), (19.5, 5.4), (17., 7.4), (14.2, 9.2), (11.6, 10.8), (9.4, 12.2)], treppen=(0,), b=2.2)
    G = Gestellt(N, 0., 0., 0., 12.2)
    pagode(G, st, 0., [(5.4, 5.4, 8.3, 3.0, 9, 'kupfer'), (4.2, 3.0, 6.3, 2.5, 7, 'kupfer'), (2.9, 2.7, 4.3, 3.0, 5, 'kupfer')], gajur=2.6, tuer=(2.6, 3.0))
    if st < 2:
        for s in (-1, 1):  # kleine Eckschreine auf der Terrasse
            for t in (-1, 1):
                Q = Gestellt(N, s * 15.6, t * 15.6, 0., 7.4)
                pagode(Q, max(1, st), 0., [(1.0, 1.9, 1.8, .9, 2, 'ziegel'), (.65, .8, 1.15, 1.0, 0, 'ziegel')], gajur=.7, tuer=(.8, 1.3), kleine=True)
    return N


def taleju(lib, aus):
    M = MalA('taleju-temple', lib, aus, name='Taleju-Tempel', gross=2.5, atlas=(2048, 1024, 512))
    _farben(M)
    M.foto('kupfer', 'asien_jhingati', 2.2, einfarbig=True, hell=.24, farbe=(1.55, .93, .42), rau=.6, schmutz=.4, var=.14, streifen=.3, patina=0., kante=0, dichte=.5, dreck=(.10, .06, .03))
    p = (27.704902, 85.307958)
    w = welt(*p, NORD)
    _setze(M, _taleju, p, kaefig=(.08, .35, .8), name_lokal='तलेजु भवानी', deckt=['taleju-temple'], sicht=4000, grund=[w(x, y) for x, y in ring(22.6, 22.6)])


# ---------- Kasthamandap ----------
def _loewe(N, x, y, z, h, st, dreh=0., mat='stein'):
    """Sitzender Wächterlöwe auf einem Block (Umriss, Kopf und Mähne aus wenigen Körpern)"""
    from mark_teile_china import wachloewe
    G = Gestellt(N, x, y, dreh)
    G.quader(-h * .30, -h * .48, z - .6, h * .30, h * .48, z + h * .22, mat, ohne='u')
    if st < 2:
        B = G.N0  # der Löwe baut in Weltachsen: erst am Ursprung, dann drehen und an seinen Platz
        ab = B.marke()
        wachloewe(B, 0., 0., 0., h * .95, st + 1, vorn=1, mat=mat)
        B.drehe(180. + G.lage[2], ab=ab)
        B.schiebe(*G.T((0., 0., z + h * .22)), ab=ab)
    else:
        G.quader(-h * .18, -h * .28, z + h * .22, h * .18, h * .28, z + h, mat, ohne='u')


def _kasthamandap(M, st):
    N = M.netz('kastha%d' % st)
    terrassen(N, st, 1., [(10.0, .45), (9.45, .9)], treppen=(), b=1.5)
    G = Gestellt(N, 0., 0., 0., .9)
    # Erdgeschoss offen: vier mächtige Mittelpfosten, Umgang mit Pfosten und Brüstung, Eckräume
    W = 8.9
    for p, q in kanten(ring(W, W)):
        F, L = rahmen(p, q)
        if st < 2:
            for k in range(8):
                u = -L / 2 + L * k / 8
                x, y, nx, ny = F
                quaderz(G, F, u - .13, u + .13, -.26, 0., 0., 3.0, 'holz', 'uo')
                if st == 0:
                    quaderz(G, F, u - .55, u + .55, -.24, -.04, 2.72, 2.95, 'holz', '')
            for a, b in ((-L / 2, -1.6), (1.6, L / 2)):
                quaderz(G, F, a, b, -.24, -.02, .0, .16, 'holz', 'u'), quaderz(G, F, a, b, -.22, -.04, .78, .92, 'holz', '')
                _wandbild(G, (F[0] - F[2] * .16, F[1] - F[3] * .16, F[2], F[3]), a, b, .16, .78, (0, (b - a) / 3.2, *FENSTER), .06, rand=False), quaderz(G, F, a, b, -.16, -.12, .16, .78, 'holz', 'uo')
        quaderz(G, F, -L / 2 - .2, L / 2 + .2, -.3, .06, 2.95, 3.3, 'holz', ''), quaderz(G, F, -L / 2, L / 2, -.2, 0., 3.25, 4.6, 'holz', 'o')
    for p, q in kanten(ring(5.6, 5.6)):
        F, L = rahmen(p, q)
        for u0, u1 in ((-L / 2, -2.0), (2.0, L / 2)):  # Ecken gemauert, Mitte offen
            quaderz(G, F, u0, u1, -.6, 0., 0., 3.4, 'backstein', 'uo')
        if st < 2:
            _fenster(G, F, -3.7, .7, 1.3, 1.5, st), _fenster(G, F, 3.7, .7, 1.3, 1.5, st)
    for s in (-1, 1):
        for t in (-1, 1):
            G.quader(s * 2.2 - .28, t * 2.2 - .28, 0., s * 2.2 + .28, t * 2.2 + .28, 3.4, 'holz', ohne='uo')
    G.flaeche([(-W, W, 3.25), (W, W, 3.25), (W, -W, 3.25), (-W, -W, 3.25)], 'holz')
    D = newdach(G, st, 10.9, 6.1, 3.75, 3.0, False, 11, 2.2, W, auf=.14)
    # Mittelgeschoss: offene Galerie mit schrägem Geländer
    z = 6.75
    for p, q in kanten(ring(5.7, 5.7)):
        F, L = rahmen(p, q)
        N_ = 12 if st == 0 else 6
        G.flaeche([(*p, z - .4), (*q, z - .4), (*q, z + .15), (*p, z + .15)], 'holz')
        if st < 2:
            _wandbild(G, F, -L / 2, L / 2, z + .1, z + .95, (0, L / 3.4, *FENSTER), .22)
            for k in range(N_ + 1):
                u = -L / 2 + L * k / N_
                quaderz(G, F, u - .08, u + .08, -.16, 0., z + .9, z + 2.2, 'holz', 'uo')
        quaderz(G, F, -L / 2, L / 2, -.16, 0., z + 2.1, z + 3., 'holz', 'o')
        i_ = (F[0] - F[2] * .9, F[1] - F[3] * .9, F[2], F[3])
        quaderz(G, i_, -L / 2 + .9, L / 2 - .9, -.1, 0., z - .4, z + 2.4, 'dunkel', 'uoh')
    newdach(G, st, 7.7, 3.6, z + 2.0, 2.5, False, 8, z + .95, 5.7, auf=.13)
    z = 11.25
    for p, q in kanten(ring(3.3, 3.3)):
        F, L = rahmen(p, q)
        G.flaeche([(*p, z - .4), (*q, z - .4), (*q, z + 1.9), (*p, z + 1.9)], 'backstein', plan=G.mal.plan((F[2], F[3], 0)))
        if st < 2:
            _wandbild(G, F, -L / 2, L / 2, z + .0, z + .9, (0, L / 3.4, *FENSTER), .14)
            _fries(G, p, q, z + .92, z + 1.2)
    newdach(G, st, 4.7, 0., z + 1.7, 2.6, True, 5, z + .7, 3.3, auf=.12)
    _gajur(G, 0., 0., z + 4.1, 1.7, st)
    if st < 2:
        for s, t, d in ((-1, -1, 0.), (1, -1, 0.), (-1, 1, 180.), (1, 1, 180.)):
            _loewe(N, s * 2.4, t * 10.7, 0., 1.25, st, d)
    return N


def kasthamandap(lib, aus):
    M = MalA('kasthamandap', lib, aus, name='Kasthamandap', gross=2., atlas=(2048, 1024, 512))
    _farben(M)
    p = ort(-71.1, -18.4)
    w = welt(*p, NORD)
    _setze(M, _kasthamandap, p, name_lokal='काष्ठमण्डप', deckt=['kasthamandap'], sicht=2000, **auf([w(x, y) for x, y in ring(10.5, 10.5)], 1312.))


# ---------- Rasthäuser (Sattal) ----------
def _satteldach(N, st, X, Y, z, h, ue=.9, mat='ziegel'):
    D = Dach(N, st, X, Y, z, h, 'kirizuma', ue=ue, ein=.35, hohl=.06, auf=.05, weit=0., dick=.13, haut=mat)
    D.decke()
    D.traufe(leiste='holz', koepfe='holz', holz='holz', unter='holz', spitze='holz', sp=.30, echt=(), rund=False)
    zf = D.P(0, 0., D.D, .02)[2]
    D.grat([(-X, 0., zf), (X, 0., zf)], .28, .20)
    for v in (-1, 1):  # Ortgang
        q = [(v * X, -Y, z - .28), (v * X, 0., zf - .28), (v * X, 0., zf), (v * X, -Y, z)]
        N.flaeche(q if v > 0 else q[::-1], 'holz')
        q = [(v * X, 0., zf - .28), (v * X, Y, z - .28), (v * X, Y, z), (v * X, 0., zf)]
        N.flaeche(q if v > 0 else q[::-1], 'holz')
        for s in (-1, 1):  # Untersicht am Giebel
            q = [(v * X, s * Y, z - .28), (v * (X - .75), s * Y, z - .28), (v * (X - .75), 0., zf - .28), (v * X, 0., zf - .28)]
            N.flaeche(q if v * s < 0 else q[::-1], 'holz')
    return D


def _streben_gerade(N, a, b, zs, zo, v1, n, st):
    F, L = rahmen(a, b)
    x, y, nx, ny = F
    P = lambda u, v, zz: (x - ny * u + nx * v, y + nx * u + ny * v, zz)
    for i in range(n if st == 0 else n // 2 + 1):
        m = n if st == 0 else n // 2 + 1
        u, w = -L / 2 + L * (i + .5) / m, .14
        q = [P(u - w, .10, zs), P(u + w, .10, zs), P(u + w, v1, zo), P(u - w, v1, zo)]
        bildfeld(N, q, 'schnitz', (i % 8 / 8, (i % 8 + 1) / 8, 0., .25))
        if st == 0:
            h = [P(u - w, 0., zs + .1), P(u + w, 0., zs + .1), P(u + w, v1 - .12, zo + .05), P(u - w, v1 - .12, zo + .05)]
            N.flaeche([q[1], h[1], h[2], q[2]], 'holz'), N.flaeche([h[0], q[0], q[3], h[3]], 'holz')


def _haus(N, st, X, Y, geschosse, z=0., dach=2.6, ue=1.1, offen=False, n=5, seiten=(0, 1, 2, 3)):
    """Newarisches Ziegelhaus mit geschnitzten Fenstern und Satteldach (First entlang x). geschosse: Höhen von unten"""
    zz = z
    H = sum(geschosse)
    for s, (p, q) in enumerate(kanten(ring(X, Y))):
        F, L = rahmen(p, q)
        o = [(*p, UNTEN if z < .1 else z - .3), (*q, UNTEN if z < .1 else z - .3), (*q, z + H), (*p, z + H)]
        if s % 2:
            o = o[:3] + [((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, z + H + dach * Y / (Y + ue) - .1)] + o[3:]
        if not (offen and s == 0):
            N.flaeche(o, 'backstein', plan=N.mal.plan((F[2], F[3], 0)))
        else:
            h = geschosse[0]
            N.flaeche([(*p, z + h - .3), (*q, z + h - .3), (*q, z + H), (*p, z + H)], 'backstein', plan=N.mal.plan((F[2], F[3], 0)))
        if st == 2 and s not in seiten:
            continue
        zz = z
        m = n if s % 2 == 0 else max(2, round(n * Y / X))
        for g, h in enumerate(geschosse):
            if g and st < 2:
                _fries(N, p, q, zz - .16, zz + .08, .09)
            for i in range(m):
                u = -L / 2 + L * (i + .5) / m
                if g == 0 and s == 0 and offen:
                    continue
                if g == 0 and i == m // 2 and s == 0:
                    _tuer(N, F, u, zz + .1, min(2.0, L / m * .75), h * .74, st)
                elif st < 2 or g:
                    b = min(1.5, L / m * .5)
                    _fenster(N, F, u, zz + h * .30, b, min(1.55, h * .5), st, feld_=(i + g) % 4)
            zz += h
    _satteldach(N, st, X + .75, Y + ue, z + H + .15, dach, ue)
    if st < 2:
        for p, q in (kanten(ring(X, Y))[0::2] if isinstance(kanten(ring(X, Y)), list) else list(kanten(ring(X, Y)))[0::2]):
            _streben_gerade(N, p, q, z + H - .95, z + H + .08, ue * .72, n + 1, st)


def _sattal(M, st):
    N = M.netz('sattal%d' % st)
    N.quader(-6.9, -5.2, UNTEN, 6.9, 5.2, .55, 'stufe', ohne='u')
    X, Y = 6.0, 4.0
    G = Gestellt(N, 0., .2, 0., .55)
    _haus(G, st, X, Y, [2.9, 2.6], 0.001 + .1, 2.6, 1.15, offen=True, n=5)
    if st < 2:  # offene Halle vorn
        for i in range(6):
            x = -X + 2 * X * i / 5
            G.quader(x - .13, -Y - .0, 0., x + .13, -Y + .26, 2.7, 'holz', ohne='uo')
            G.quader(x - .5, -Y + .02, 2.42, x + .5, -Y + .24, 2.66, 'holz')
        G.quader(-X, -Y - .06, 2.62, X, -Y + .3, 2.92, 'holz')
    G.flaeche([(-X, 0., 0.), (X, 0., 0.), (X, 0., 2.9), (-X, 0., 2.9)], 'backstein')
    G.flaeche([(-X, 0., 2.7), (X, 0., 2.7), (X, -Y, 2.7), (-X, -Y, 2.7)], 'holz')
    for s in (-1, 1):
        q = [(s * (X - .02), -Y, 0.), (s * (X - .02), 0., 0.), (s * (X - .02), 0., 2.9), (s * (X - .02), -Y, 2.9)]
        G.flaeche(q[::-1] if s > 0 else q, 'backstein')
    return N


def sattal(lib, aus):
    M = MalA('laxmi-narayan-sattal', lib, aus, name='Laxmi-Narayan-Sattal', gross=1.6, atlas=(2048, 1024, 512))
    _farben(M)
    p, q = ort(-46.8, -6.1), ort(-74.7, -51.9)
    w, w2 = welt(*p, NORD + 180.), welt(*q, NORD + 180.)
    for st in (0, 1, 2):
        M.stufe(st, _sattal(M, st), kaefig=(.06, .25, .6)[st])
    r = ring(7., 5.6)
    M.fertig(*p, NORD, name_lokal='लक्ष्मी नारायण सत्तल', sicht=900, **auf([welt(*p, NORD)(x, y) for x, y in r], 1312.),
             auch=[{'id': 'simha-sattal', 'name': 'Simha Sattal', 'lat': q[0], 'lon': q[1], 'nord': NORD + 180., **auf([w2(x, y) for x, y in r], 1312.9)}])


# ---------- Kumari Ghar ----------
def _kumari(M, st):
    """Haus der lebenden Göttin: drei Geschosse Ziegel um einen Hof, Schauseite nach Norden (+y) mit dem dreiteiligen vergoldeten Fenster und weiß bemalten Löwen an der Tür"""
    N = M.netz('kumari%d' % st)
    G = Gestellt(N, 0., 0., 180.)
    _haus(G, st, 11.6, 7.2, [3.5, 3.1, 2.7], 0., 3.0, 1.25, n=7)
    F = (0., -7.2, 0., -1.)
    if st < 2:
        for i, u in enumerate((-1.7, 0., 1.7)):  # Mittelfenster im zweiten Geschoss tritt vor
            x0 = u
            quaderz(G, (x0, -7.2, 0., -1.), -.8, .8, 0., .42, 4.2, 6.3, 'holz', 'h')
            _wandbild(G, (x0, -7.62, 0., -1.), -.72, .72, 4.35, 6.2, (i / 4, (i + 1) / 4, *FENSTER), .03, mat='schnitz', rand=False)
            quaderz(G, (x0, -7.2, 0., -1.), -.62, .62, .43, .50, 6.3, 6.75, 'gold' if i == 1 else 'holz', 'h')
        N.quader(-2.2, 7.2, UNTEN, 2.2, 8.4, .45, 'stein', ohne='u')
        for s in (-1, 1):
            _loewe(N, s * 1.75, 8.9, 0., 1.5, st, 180., mat='weiss')
    return N


def kumari(lib, aus):
    M = MalA('kumari-ghar', lib, aus, name='Kumari Ghar', gross=2., atlas=(2048, 1024, 512))
    _farben(M)
    p = ort(.6, -45.6)
    w = welt(*p, NORD)
    _setze(M, _kumari, p, name_lokal='कुमारी घर', sicht=900, front=NORD, **auf([w(x, y) for x, y in ring(12.4, 8.4)], 1313.4))


# ---------- Basantapur-Turm ----------
def _basantapur(M, st):
    """Neunstöckiger Turm des Palasts: hoher Ziegelschaft mit Fensterreihen, vier Dächer, das dritte über einem auskragenden Holzgeschoss"""
    N = M.netz('basantapur%d' % st)
    X, Y = 6.9, 6.4
    zg = [0., 3.4, 6.5, 9.4, 12.0]
    for s, (p, q) in enumerate(kanten(ring(X, Y))):
        F, L = rahmen(p, q)
        N.flaeche([(*p, UNTEN), (*q, UNTEN), (*q, 12.6), (*p, 12.6)], 'backstein', plan=N.mal.plan((F[2], F[3], 0)))
        for g in range(4):
            if g and st < 2:
                _fries(N, p, q, zg[g] - .18, zg[g] + .10, .10)
            for i in range(5):
                u = -L / 2 + L * (i + .5) / 5
                mitte = i == 2
                if g == 0 and mitte:
                    _tuer(N, F, u, .1, 2.0, 2.5, st)
                elif st < 2 or i % 2 == 0:
                    _fenster(N, F, u, zg[g] + .85, 1.5 if mitte else 1.05, 1.6 if g else 1.2, st, feld_=(i + g) % 4)
    if st < 2:
        _streben_gerade(N, (-X, -Y), (X, -Y), 10.6, 12.5, 1.35, 9, st), _streben_gerade(N, (X, -Y), (X, Y), 10.6, 12.5, 1.35, 8, st)
        _streben_gerade(N, (X, Y), (-X, Y), 10.6, 12.5, 1.35, 9, st), _streben_gerade(N, (-X, Y), (-X, -Y), 10.6, 12.5, 1.35, 8, st)
    newdach(N, st, 8.7, 4.9, 12.7, 2.3, False, 0, 0., 6.6, auf=.12)
    G = Gestellt(N, 0., 0., 0., 15.0)
    pagode_ = [(4.6, 3.3, 6.6, 1.9, 7, 'ziegel')]
    w = 4.6
    for p, q in kanten(ring(w, w)):
        F, L = rahmen(p, q)
        G.flaeche([(*p, -.8), (*q, -.8), (*q, 4.2), (*p, 4.2)], 'backstein', plan=G.mal.plan((F[2], F[3], 0)))
        for i in range(3):
            _fenster(G, F, (i - 1) * 2.7, .35, 1.7 if i == 1 else 1.1, 1.6, st, feld_=i)
        if st < 2:
            _fries(G, p, q, 2.0, 2.3)
    newdach(G, st, 6.5, 3.6, 3.4, 1.7, False, 7, 2.3, w, auf=.12)
    # auskragendes Holzgeschoss mit Gitterfenstern ringsum
    z, w0, w1 = 5.1, 3.5, 4.5
    for p, q, a, b in zip(ring(w0, w0), ring(w0, w0)[1:] + ring(w0, w0)[:1], ring(w1, w1), ring(w1, w1)[1:] + ring(w1, w1)[:1]):
        F, L = rahmen(p, q)
        G.flaeche([(*p, z - .5), (*q, z - .5), (*q, z + .5), (*p, z + .5)], 'backstein')
        bildfeld(G, [(*p, z + .5), (*q, z + .5), (*b, z + 1.7), (*a, z + 1.7)], 'schnitz', (0, L / 3., *FRIES))
        bildfeld(G, [(*a, z + 1.7), (*b, z + 1.7), (*b, z + 3.3), (*a, z + 3.3)], 'schnitz', (0, 1.75, *FENSTER))
    newdach(G, st, 5.9, 2.7, z + 3.4, 1.7, False, 6, z + 2.6, w1, auf=.12)
    z = 10.2
    for p, q in kanten(ring(2.6, 2.6)):
        F, L = rahmen(p, q)
        bildfeld(G, [(*p, z - .5), (*q, z - .5), (*q, z + 1.9), (*p, z + 1.9)], 'schnitz', (0, .75, *FENSTER))
    newdach(G, st, 4.1, 0., z + 1.6, 2.4, True, 4, z + .7, 2.6, auf=.12)
    for x in ((-.9, 0., .9) if st < 2 else (0.,)):
        _gajur(G, x, 0., z + 3.6 - abs(x) * .55, 1.5, st)
    return N


def basantapur(lib, aus):
    M = MalA('hanuman-dhoka', lib, aus, name='Hanuman Dhoka, Basantapur-Turm', gross=2., atlas=(2048, 1024, 512))
    _farben(M)
    p = ort(100., -22.6)
    w = welt(*p, NORD)
    _setze(M, _basantapur, p, name_lokal='वसन्तपुर दरबार', deckt=['hanuman-dhoka'], sicht=3000, front=NORD + 180., **auf([w(x, y) for x, y in ring(7.6, 7.2)], 1313.))


# ---------- Gaddi Baithak ----------
def _gaddi(M, st):
    """Weißer Audienzpalast von 1908: rustiziertes Erdgeschoss, darüber zwei Geschosse mit Kolossalsäulen, Rundbogenfenster, Balustrade. Schauseite Süden (-y), Westflügel nach Norden"""
    N = M.netz('gaddi%d' % st)
    X, Y = 18.9, 5.4
    zs, zk, zo = 4.4, 12.4, 13.7
    def seite(a, b, n, reich):
        F, L = rahmen(a, b)
        x, y, nx, ny = F
        j = L / n
        lu = []
        for i in range(n):
            u = j * (i + .5)
            lu.append(dict(u=u, z=.55 if not (reich and i == n // 2) else .1, b=1.5, h=2.7 if not (reich and i == n // 2) else 3.3, bogen='rund', fuell='laden', tief=.3))
            lu.append(dict(u=u, z=zs + .55, b=1.55, h=4.0, bogen='rund', fuell='laden', tief=.3))
            lu.append(dict(u=u, z=zs + 5.45, b=1.2, h=1.5, bogen='recht', fuell='laden', tief=.25))
        if st == 0 or st == 1 and reich:
            N.wand(a, b, 0., zo, 'weiss', lu, tiefe=.3)
            N.flaeche([(*a, UNTEN), (*b, UNTEN), (*b, 0.), (*a, 0.)], 'weiss')
        else:
            N.flaeche([(*a, UNTEN), (*b, UNTEN), (*b, zo), (*a, zo)], 'weiss', plan=N.mal.plan((nx, ny, 0)))
            for i in range(n):
                for z0, z1, w in ((.6, 3.1, .7), (zs + .6, zs + 4.5, .75)):
                    quaderz(N, F, -L / 2 + j * (i + .5) - w, -L / 2 + j * (i + .5) + w, 0., .03, z0, z1, 'laden', 'hulro')
        baender = ((zs - .35, zs + .1, .38), (zk - .45, zk + .05, .55), (zk + .05, zk + .35, .85), (UNTEN, .45, .16))
        for z0, z1, v in baender:
            quaderz(N, F, -L / 2 - v, L / 2 + v, -.1, v, z0, z1, 'weiss', 'h')
        if st < 2:
            if st == 0:
                for z in (1.1, 1.8, 2.5, 3.2):  # Fugen des Erdgeschosses als Bänder an den Pfeilern
                    for i in range(n + 1):
                        u = -L / 2 + j * i
                        quaderz(N, F, max(-L / 2, u - .62), min(L / 2, u + .62), 0., .10, z - .27, z + .27, 'weiss', 'h')
            for i in range(n + 1):
                u = max(-L / 2 + .55, min(L / 2 - .55, -L / 2 + j * i))
                paar = (-.34, .34) if reich and 0 < i < n else (0.,)
                for d in paar:
                    px, py = x - ny * (u + d) + nx * .30, y + nx * (u + d) + ny * .30
                    r = .27 if len(paar) > 1 else .33
                    N.dreh([(r * 1.3, zs + .1), (r * 1.3, zs + .32), (r, zs + .42), (r * .86, zk - 1.35), (r * 1.0, zk - 1.3)] if st == 0 else [(r * 1.1, zs + .1), (r * .9, zk - 1.3)], 'weiss', n=(12, 6)[st], mitte=(px, py), zu=False)
                    N.dreh([(r * .9, zk - 1.3), (r * 1.25, zk - 1.0), (r * 1.15, zk - .85), (r * 1.7, zk - .55)] if st == 0 else [(r * .9, zk - 1.3), (r * 1.6, zk - .5)], 'zier', n=(8, 6)[st], mitte=(px, py), zu=False)
                    quaderz(N, (px, py, nx, ny), -r * 1.6, r * 1.6, -r * 1.6, r * 1.5, zk - .58, zk - .44, 'weiss', 'h')
            # Balustrade auf der Attika
            n2 = round(L / 2.4)
            for i in range(n2 + 1):
                u = -L / 2 + L * i / n2
                quaderz(N, F, u - .22, u + .22, -.42, .02, zo, zo + 1.15, 'weiss', 'u')
                if i < n2 and st == 0:
                    for k in range(5):
                        t = u + L / n2 * (k + 1) / 6
                        c = (x - ny * t - nx * .2, y + nx * t - ny * .2)
                        N.dreh([(.08, zo + .15), (.12, zo + .38), (.05, zo + .62), (.08, zo + .85)], 'weiss', n=5, mitte=c, zu=False)
            quaderz(N, F, -L / 2, L / 2, -.36, -.04, zo + .85, zo + 1.02, 'weiss', 'lr'), quaderz(N, F, -L / 2, L / 2, -.36, -.04, zo, zo + .15, 'weiss', 'ulr')
            if reich:  # Fensterkränze im Hauptgeschoss, Balkon über dem Eingang
                for i in range(n):
                    u = -L / 2 + j * (i + .5)
                    quaderz(N, F, u - 1.05, u + 1.05, 0., .30, zs + 4.72, zs + 4.92, 'weiss', 'h')
                    quaderz(N, F, u - .95, u + .95, 0., .55, zs + .35, zs + .5, 'weiss', 'h')
                quaderz(N, F, -2.3, 2.3, 0., 1.5, zs - .25, zs, 'weiss', 'h')
                quaderz(N, F, -2.3, 2.3, 1.36, 1.5, zs, zs + .95, 'zier', 'hu')
        else:
            quaderz(N, F, -L / 2, L / 2, -.3, 0., zo, zo + 1.1, 'weiss', 'uh')
    ecke = [(-X, -Y), (X, -Y), (X, Y), (-X + 8.4, Y), (-X + 8.4, 30.), (-X, 30.)]
    for (a, b, n, r) in ((ecke[0], ecke[1], 11, True), (ecke[1], ecke[2], 3, False), (ecke[2], ecke[3], 9, False), (ecke[3], ecke[4], 7, False), (ecke[4], ecke[5], 3, False), (ecke[5], ecke[0], 10, True)):
        seite(a, b, n, r)
    N.flaeche([(*p, zo) for p in (ecke[0], ecke[1], ecke[2], (-X, Y))], 'dach')
    N.flaeche([(*p, zo) for p in ((-X, Y), ecke[3], ecke[4], ecke[5])], 'dach')
    # Giebelaufsatz über der Mitte
    N.quader(-3.4, -Y - .2, zo, 3.4, -Y + .5, zo + 1.5, 'weiss', ohne='u')
    f = [(-3.7, -Y - .3, zo + 1.5), (3.7, -Y - .3, zo + 1.5), (0., -Y - .3, zo + 3.0)]
    N.flaeche(f, 'zier'), N.flaeche([(p[0], -Y + .5, p[2]) for p in f][::-1], 'weiss')
    for a, b in ((f[1], f[2]), (f[2], f[0])):
        N.flaeche([a, (a[0], -Y + .5, a[2]), (b[0], -Y + .5, b[2]), b], 'weiss')
    N.flaeche([f[1], f[0], (f[0][0], -Y + .5, f[0][2]), (f[1][0], -Y + .5, f[1][2])], 'weiss')
    return N


def gaddi(lib, aus):
    M = MalA('gaddi-baithak', lib, aus, name='Gaddi Baithak', gross=2., atlas=(2048, 1024, 512))
    _farben(M)
    M.farbton('laden', (.050, .060, .055), rau=.6, schmutz=.3, var=.1, streifen=.1, kante=.004, dichte=1.)
    M.foto('zier', 'ro_stuck', 1.4, einfarbig=True, hell=.60, farbe=(1.03, 1., .93), schmutz=.35, var=.05, streifen=.2, patina=0., kante=.004, dreck=(.26, .22, .17))
    M.foto('dach', 'plastered_wall', 3., einfarbig=True, hell=.30, farbe=(1.05, 1., .9), schmutz=.5, var=.1, streifen=0.)
    # Ecke der Karte: (5,3|-18) … (42|-25,3); Mitte der Südfront bei (23,6|-21,8)
    c, s = math.cos(math.radians(NORD)), math.sin(math.radians(NORD))
    p = ort(23.6 + s * 5.4, -21.8 + c * 5.4)
    w = welt(*p, NORD)
    _setze(M, _gaddi, p, name_lokal='गद्दी बैठक', deckt=['gaddi-baithak'], sicht=1500, front=NORD + 180., **auf([w(x, y) for x, y in ((-19.8, -6.3), (19.8, -6.3), (19.8, 6.), (-9.8, 6.), (-9.8, 31.), (-19.8, 31.))], 1312.8))


# ---------- Swayambhunath ----------
STUPA = (27.71493, 85.29039)
FLAGGEN = ('fblau', 'fweiss', 'frot', 'fgruen', 'fgelb')
KUPPE = 1407.6


def _swfarben(M):
    _farben(M)
    def flecken(k, c):  # gelbe Bögen aus Safranwasser auf der weißen Kuppel, dunkle Regenspuren
        s = k.spanne(k.rauschen(.45, 3, sx=1, sy=.5, versatz=3.), .52, .66, 0., .42, weich=True)
        return k.mix(s, c, (.62, .43, .14))
    M.foto('kuppel', 'plastered_wall', 3., einfarbig=True, hell=.70, farbe=(1.02, 1., .95), schmutz=.30, var=.05, streifen=.45, patina=0., kante=0, dreck=(.30, .26, .20), mehr=flecken)
    M.foto('augen', 'asien_augen', 1., rau=.55, bild=True, schmutz=.12, var=.05, streifen=.08, patina=0, kante=0, dichte=1.)
    for n, c in zip(FLAGGEN, ((.05, .13, .42), (.62, .62, .58), (.50, .035, .03), (.035, .25, .085), (.70, .48, .04))):
        M.farbton(n, c, rau=.9, schmutz=.15, var=.12, streifen=0, kante=0, dichte=.8)
    M.farbton('seil', (.12, .10, .08), rau=.9, schmutz=0, var=.05, streifen=0, kante=0, dichte=.3)


def _leine(N, a, b, durch, st, abst=.42, saat=0):
    """Gebetsfahnen an einem durchhängenden Seil: beidseitig sichtbare Tücher in der Folge Blau, Weiß, Rot, Grün, Gelb"""
    L = math.dist(a, b)
    n = int(L / (abst * (1 if st == 0 else 2.2)))
    P = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t - durch * 4 * t * (1 - t))
    l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.
    qx, qy = -(b[1] - a[1]) / l, (b[0] - a[0]) / l
    for i in range(n):
        p, q = P(i / n), P((i + .86) / n)
        h, w = .36 * (1 if st == 0 else 1.6), .10 * math.sin(i * 2.3 + saat)
        u, v = (p[0] + qx * w, p[1] + qy * w, p[2] - h), (q[0] + qx * w, q[1] + qy * w, q[2] - h)
        m = FLAGGEN[(i + saat) % 5]
        N.flaeche([u, v, q, p], m), N.flaeche([p, q, v, u], m)


def _schrein(N, x, y, dreh, h, st):
    """Vergoldeter Nischenschrein eines Buddhas am Fuß der Stupa: Pfeiler, Bogen, zwei Dächer, Kettenvorhang"""
    G = Gestellt(N, x, y, dreh)  # Schauseite -y
    b = h * .27
    G.quader(-b * 1.2, -b * .9, UNTEN, b * 1.2, b * 1.4, h * .16, 'stein', ohne='u')
    G.quader(-b, -b * .5, h * .16, b, b * 1.3, h * .62, 'gold', ohne='u')
    F = (0., -b * .5, 0., -1.)
    quaderz(G, F, -b * .55, b * .55, 0., .03, h * .20, h * .52, 'dunkel', 'h')
    if st < 2:
        for s in (-1, 1):
            quaderz(G, F, s * b * .8 - .09, s * b * .8 + .09, 0., .16, h * .16, h * .60, 'gold', 'hu')
        n = 8 if st == 0 else 4
        bo = [(math.cos(math.pi * k / n), math.sin(math.pi * k / n)) for k in range(n + 1)]
        for (c0, s0), (c1, s1) in zip(bo, bo[1:]):  # Torana
            P = lambda r, c, s: (r * c, -b * .5 - .2, h * .50 + r * s * .9)
            G.flaeche([P(b * .55, c0, s0), P(b * .95, c0, s0), P(b * .95, c1, s1), P(b * .55, c1, s1)], 'gold')
        G.quader(-b * .32, -b * .42, h * .22, b * .32, -b * .2, h * .44, 'gold')  # sitzender Buddha im Schatten
    for z, r, hh in ((h * .62, 1.45, .13), (h * .78, .9, .12)):
        p = [(-b * r, -b * r + b * .4), (b * r, -b * r + b * .4), (b * r, b * r + b * .4), (-b * r, b * r + b * .4)]
        q = [(c[0] * .45, (c[1] - b * .4) * .45 + b * .4) for c in p]
        for i in range(4):
            j = (i + 1) % 4
            G.schraeg([(*p[i], z), (*p[j], z), (*q[j], z + h * hh), (*q[i], z + h * hh)], 'gold')
        G.flaeche([(*c, z) for c in p][::-1], 'gold')
    _gajur(G, 0., b * .4, h * .88, h * .16, st)


def _shikhara(N, x, y, st, h=17., b=3.4):
    """Weißer Tempelturm (Anantapur, Pratappur): eingeschnürter Schaft mit Rippen, vier Nischen, vergoldete Spitze"""
    G = Gestellt(N, x, y, 0.)
    G.quader(-b, -b, UNTEN, b, b, 1.2, 'weiss', ohne='u')
    prof = [(.80, .07), (.80, .30), (.72, .33), (.70, .46), (.60, .62), (.46, .76), (.34, .85), (.40, .87), (.30, .90)]
    if st == 2:
        prof = prof[::2]
    def kreuz(r):
        k = .62
        return [(-r * k, -r), (r * k, -r), (r * k, -r * k), (r, -r * k), (r, r * k), (r * k, r * k), (r * k, r), (-r * k, r), (-r * k, r * k), (-r, r * k), (-r, -r * k), (-r * k, -r * k)]
    lagen = [([(px, py) for px, py in (kreuz(r * b) if st < 2 else ring(r * b, r * b))], t * h) for r, t in prof]
    for (p, z0), (q, z1) in zip(lagen, lagen[1:]):
        for i in range(len(p)):
            j = (i + 1) % len(p)
            G.flaeche([(*p[i], z0), (*p[j], z0), (*q[j], z1), (*q[i], z1)], 'weiss')
    G.flaeche([(*c, lagen[-1][1]) for c in lagen[-1][0]], 'weiss')
    if st < 2:
        for i, (nx, ny) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
            F = (nx * b * .8, ny * b * .8, nx, ny)
            quaderz(G, F, -.55, .55, 0., .04, h * .09, h * .22, 'dunkel', 'hu')
            for s in (-1, 1):
                quaderz(G, F, s * .75 - .16, s * .75 + .16, 0., .5, h * .07, h * .235, 'weiss', 'hu')
            quaderz(G, F, -1.05, 1.05, 0., .62, h * .235, h * .26, 'weiss', 'h')
            G.dreh([(.42, h * .26), (.44, h * .30), (.25, h * .35), (0., h * .39)], 'weiss', n=6, mitte=(nx * b * .92, ny * b * .92))
            if st == 0:
                for z in (.40, .48, .56, .64, .72):
                    r = b * (.80 - (z - .30) * .82)
                    quaderz(G, (nx * r, ny * r, nx, ny), -r * .45, r * .45, -.1, .07, h * z, h * z + .10, 'weiss', 'h')
    G.dreh([(b * .34, h * .88), (b * .38, h * .895), (b * .22, h * .915)], 'weiss', n=(12, 8, 5)[st])
    _gajur(G, 0., 0., h * .91, h * .11, st)


def _chaitya(N, x, y, z, h, st, dreh=0., mat='stein'):
    """Kleine Votivstupa: gestufter Sockel mit Nischen, Halbkugel, Würfel und Ringspitze"""
    G = Gestellt(N, x, y, dreh)
    b = h * .30
    for r, z0, z1 in ((1., -1.2, .12), (.82, .12, .22), (.66, .22, .42), (.78, .42, .47)):
        G.quader(-b * r, -b * r, z + z0 * (h if z0 > 0 else 1.), b * r, b * r, z + z1 * h, mat, ohne='u')
    if st == 0:
        for nx, ny in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            quaderz(G, (nx * b * .66, ny * b * .66, nx, ny), -b * .24, b * .24, 0., .03, z + .25 * h, z + .40 * h, 'dunkel', 'h')
    n = (12, 8, 5)[st]
    G.dreh([(b * .62, z + .47 * h), (b * .60, z + .56 * h), (b * .42, z + .64 * h), (b * .15, z + .67 * h)], mat, n=n)
    G.quader(-b * .20, -b * .20, z + .66 * h, b * .20, b * .20, z + .74 * h, mat, ohne='u')
    G.dreh([(b * .24, z + .74 * h), (b * .05, z + .97 * h), (0., z + h)], mat, n=n)


def _stupa(M, st):
    N = M.netz('stupa%d' % st)
    # Kuppel auf niedrigem Rundsockel mit Gebetsmühlen
    n = (48, 24, 12)[st]
    RK = 10.0
    N.dreh([(RK + 1.0, UNTEN), (RK + 1.0, .55), (RK + .5, .55), (RK + .5, 1.55), (RK + .75, 1.62), (RK + .75, 1.85), (RK + .1, 1.9)], 'weiss', n=n, zu=False)
    m = (12, 6, 4)[st]
    prof = [((RK + .1) * math.cos(math.pi / 2 * k / m) ** .86, 1.9 + 8.3 * math.sin(math.pi / 2 * k / m)) for k in range(m)] + [(1.6, 10.25)]
    N.dreh(prof, 'kuppel', n=n, zu=False)
    if st < 2:  # Gebetsmühlen
        k = 72 if st == 0 else 30
        for i in range(k):
            w = 2 * math.pi * i / k
            c = ((RK + .68) * math.cos(w), (RK + .68) * math.sin(w))
            if any(abs((math.degrees(w) - s + 180) % 360 - 180) < 9 for s in range(0, 360, 45)):
                continue
            N.dreh([(.02, .72), (.17, .76), (.17, 1.32), (.02, 1.36)], 'gold', n=6 if st == 0 else 4, mitte=c, zu=False)
    # Harmika: vergoldeter Würfel mit den Augen, darüber vier Schilde
    G = Gestellt(N, 0., 0., 0., 0.)
    b, z0, z1 = 2.35, 9.75, 13.3
    G.quader(-b * 1.12, -b * 1.12, z0 - .3, b * 1.12, b * 1.12, z0 + .35, 'gold', ohne='u')
    for p, q in kanten(ring(b, b)):
        F, L = rahmen(p, q)
        bildfeld(G, [(*p, z0 + .3), (*q, z0 + .3), (*q, z1), (*p, z1)], 'augen', (0., 1., .16, .94), plan=G.mal.plan((F[2], F[3], 0)))
        x, y, nx, ny = F
        P = lambda u, v, z: (x - ny * u + nx * v, y + nx * u + ny * v, z)
        um = [(-1.9, 13.55), (1.9, 13.55), (2.25, 15.1), (0., 17.1), (-2.25, 15.1)]
        vorn = [P(u, .55, z) for u, z in um]
        G.flaeche(vorn, 'gold'), G.flaeche([P(u, .42, z) for u, z in um][::-1], 'gold')
        for i in range(5):
            (u0, a0), (u1, a1) = um[i], um[(i + 1) % 5]
            G.flaeche([P(u0, .42, a0), P(u1, .42, a1), P(u1, .55, a1), P(u0, .55, a0)], 'gold')
        if st < 2:  # fünf Buddhas als Buckel, Fransenbehang in Rot und Blau
            for u, z, r in ((0., 14.9, .52), (-1.15, 14.5, .36), (1.15, 14.5, .36), (-.75, 15.5, .3), (.75, 15.5, .3)):
                quaderz(G, F, u - r * .5, u + r * .5, .55, .70, z - r, z + r * .6, 'gold', 'h')
                quaderz(G, F, u - r * .25, u + r * .25, .55, .74, z + r * .6, z + r * 1.05, 'gold', 'h')
        for za, zb, v, mat in ((13.3, 13.55, .32, 'gold'), (12.85, 13.32, .26, 'frot'), (12.98, 13.33, .30, 'fblau')):
            quaderz(G, F, -L / 2 - v, L / 2 + v, -.1, v, za, zb, mat, 'h')
    # dreizehn vergoldete Ringe, Schirm, Spitze
    z = 14.0
    ringe = 13
    if st < 2:
        pr = [(1.75, 13.6)]
        for i in range(ringe):
            r, h = 1.85 - i * .108, .56
            pr += [(r, z), (r, z + h * .55), (r - .22, z + h * .62), (r - .22, z + h)]
            z += h
        N.dreh(pr if st == 0 else [(1.8, 13.6), (1.85, 14.), (.5, z)], 'gold', n=(20, 12)[st], zu=False)
    else:
        z += .56 * ringe
        N.dreh([(1.8, 13.6), (.5, z)], 'gold', n=7, zu=False)
    N.dreh([(.35, z), (.42, z + .5), (1.35, z + .75), (1.35, z + 1.15), (.5, z + 1.55), (.32, z + 2.2)], 'gold', n=(16, 10, 6)[st], zu=False)
    _gajur(N, 0., 0., z + 2.0, 2.6, st)
    if st < 2:
        for k in range(8):  # Behang unter dem Schirm
            a = k * math.pi / 4
            F = (1.3 * math.cos(a), 1.3 * math.sin(a), math.cos(a), math.sin(a))
            quaderz(N, F, -.4, .4, 0., .04, z + .30, z + .78, FLAGGEN[k % 5], '')
    # neun Schreine: fünf große für die Buddhas, vier kleinere für die Taras
    for w, h in ((270., 5.0), (0., 5.0), (90., 5.0), (74., 4.4), (180., 5.0), (315., 3.6), (45., 3.6), (225., 3.6), (135., 3.6)):
        a = math.radians(w)  # Kompass im Modell
        r = 11.3
        _schrein(N, r * math.sin(a), r * math.cos(a), 180. - w, h, st)
    # Gebetsfahnen von der Spitze zu den Nachbarbauten
    zz = 21.2
    c, s = math.cos(math.radians(NORD)), math.sin(math.radians(NORD))
    T = lambda e, n_: (e * c - n_ * s, e * s + n_ * c)
    if st < 2:
        for i, (x, y, h) in enumerate(((18.8, 6.1, 15.8), (9.3, -19.4, 15.8), (-17.8, 12.8, 8.6), (22.5, 19., 8.), (-20.5, -15., 7.), (-4., 24., 8.), (30.5, -13.5, 8.), (-23.5, 3., 8.), (11., 25., 7.), (-9., -23.5, 7.))):
            x, y = T(x, y)
            if i > 2:
                N.quader(x - .06, y - .06, UNTEN, x + .06, y + .06, h + .15, 'holz', ohne='u')
            for d in (0., 2.1):
                _leine(N, (.3 * (1 if x > 0 else -1), .3 * (1 if y > 0 else -1), zz - d), (x, y, h - d * .8), 2.1 + d * .4, st, saat=i)
    return N


def stupa(lib, aus):
    M = MalA('swayambhunath', lib, aus, name='Swayambhunath', gross=2.2, atlas=(2048, 1024, 512))
    _swfarben(M)
    for st in (0, 1, 2):
        M.stufe(st, _stupa(M, st), kaefig=(.08, .3, .7)[st])
    w = welt(*STUPA, NORD)
    M.fertig(*STUPA, NORD, name_lokal='स्वयम्भूनाथ', deckt=['swayambhunath'], sicht=6000, hoehe=KUPPE, front=NORD + 90.,
             eben=dict(ring=[w(x, y) for x, y in ((-24., -26.), (20., -26.), (29., -12.), (29., 12.), (22., 28.), (-24., 26.))], hoehe=KUPPE, rand=1., saum=12.),
             grund=[w(13.4 * math.cos(a * math.pi / 8), 13.4 * math.sin(a * math.pi / 8)) for a in range(16)])


def _hof(M, st):
    """Bauten auf dem Hügel neben der Stupa: die beiden weißen Shikharas, der Vajra auf seinem Sockel, Hariti-Tempel, Rasthaus und Votivstupas"""
    N = M.netz('hof%d' % st)
    c, s = math.cos(math.radians(NORD)), math.sin(math.radians(NORD))
    T = lambda e, n: (e * c - n * s, e * s + n * c)  # Meter Ost/Nord der Karte -> Modellachsen
    _shikhara(N, *T(18.8, 6.1), st)
    _shikhara(N, *T(9.3, -19.4), st)
    x, y = T(26.2, -9.6)  # Vajra: Mandala-Trommel, Steinsockel, vergoldeter Donnerkeil (liegt nach Osten)
    n = (20, 10, 6)[st]
    N.dreh([(2.0, UNTEN), (2.0, .5), (1.75, .6), (1.6, 1.1), (1.75, 1.35), (1.75, 1.5)], 'stein', n=n, mitte=(x, y))
    G = Gestellt(N, x, y, 0.)
    L = 1.75
    pf = [(-1., .0), (-.82, .30), (-.55, .40), (-.30, .22), (-.12, .12), (0., .24), (.12, .12), (.30, .22), (.55, .40), (.82, .30), (1., .0)]
    m = (10, 6, 4)[st]
    for (t0, r0), (t1, r1) in zip(pf, pf[1:]):
        for k in range(m):
            a, b = 2 * math.pi * k / m, 2 * math.pi * (k + 1) / m
            P = lambda t, r, w: (t * L, r * 1.1 * math.cos(w), 1.95 + r * 1.1 * math.sin(w))
            q = [P(t0, r0, a), P(t1, r1, a), P(t1, r1, b), P(t0, r0, b)]
            q = [p for i, p in enumerate(q) if i == 0 or math.dist(p, q[i - 1]) > 1e-6]
            if math.dist(q[0], q[-1]) < 1e-6:
                q = q[:-1]
            if len(q) > 2:
                N.flaeche([G.T(p) for p in q][::-1], 'gold')
    # Hariti: kleine Pagode mit vergoldeten Dächern
    H = Gestellt(N, *T(-17.8, 12.8))
    H.quader(-3.2, -3.2, UNTEN, 3.2, 3.2, .8, 'stufe', ohne='u')
    pagode(H, st, .8, [(1.9, 2.9, 3.1, 1.2, 5, 'kupfer'), (1.25, 1.35, 2.1, 1.4, 3, 'kupfer')], gajur=1.2, tuer=(1.4, 1.9), kleine=True)
    for i, (e, n_, h) in enumerate(((24.5, 15., 2.6), (27., 1.5, 2.2), (4.5, 19.5, 2.8), (-8., 20., 2.3), (-14., 21., 3.0), (0., -21., 2.4), (-15., -17., 2.6), (16., 20., 2.4), (-22., 2., 2.5), (21.5, -14.5, 2.2), (14., -25., 2.4), (-20., -8., 2.2))):
        _chaitya(N, *T(e, n_), 0., h, st, i * 7., mat=('stein', 'weiss')[i % 3 == 1])
    return N


def hof(lib, aus):
    M = MalA('swayambhunath-hof', lib, aus, name='Swayambhunath, Tempel auf dem Hügel', gross=2., atlas=(2048, 1024, 512))
    _swfarben(M)
    M.foto('kupfer', 'asien_jhingati', 1.8, einfarbig=True, hell=.28, farbe=(1.5, .93, .40), rau=.55, schmutz=.4, var=.12, streifen=.3, patina=0., kante=0, dichte=.5, dreck=(.10, .06, .03))
    for st in (0, 1, 2):
        M.stufe(st, _hof(M, st), kaefig=(.08, .3, .7)[st])
    w0 = welt(*STUPA, 0.)
    r = lambda e, n, b: [w0(e - b, n - b), w0(e + b, n - b), w0(e + b, n + b), w0(e - b, n + b)]
    M.fertig(*STUPA, NORD, sicht=3500, hoehe=KUPPE, grund=r(18.8, 6.1, 4.), weg=[r(9.3, -19.4, 4.4), r(-17.8, 12.8, 3.6), r(26.2, -9., 2.3)])


# Treppe: (Meter Ost, Meter Nord, Höhe) ab der Mitte der Stupa, aus Streckenlinie und Höhendaten geglättet
TREPPE = [(126, -25.4, 1366.00), (121.7, -23.1, 1367.90), (117, -21.4, 1370.00), (112.3, -19.6, 1371.90), (107.6, -17.8, 1373.80), (102.7, -17.2, 1375.90), (97.7, -16.7, 1378.00), (92.8, -15.7, 1380.10), (87.9, -14.7, 1382.00), (82.9, -14, 1383.90), (78, -13.4, 1385.90), (73, -12.9, 1387.90), (68, -12.3, 1390.00), (63, -11.8, 1392.30), (58.1, -11.2, 1394.60), (53.2, -10.2, 1396.95), (48.3, -9.1, 1399.30), (43.3, -8.4, 1401.70), (38.4, -7.9, 1404.10), (33.5, -6.9, 1406.40), (31, -6.35, 1407.60), (28.6, -5.8, 1407.60)]
TMITTE, TNULL = (78., -14.), 1385.
TB = 2.0  # halbe Laufbreite


def _treppe(M, st):
    N = M.netz('treppe%d' % st)
    X0, Y0 = TMITTE
    T = [(x - X0, y - Y0, z - TNULL) for x, y, z in TREPPE]
    d = [0.]
    for a, b in zip(T, T[1:]):
        d.append(d[-1] + math.dist(a[:2], b[:2]))
    import bisect
    def bei(m):
        i = max(0, min(len(T) - 2, bisect.bisect_right(d, m) - 1))
        t = (m - d[i]) / (d[i + 1] - d[i])
        a, b = T[i], T[i + 1]
        l = d[i + 1] - d[i]
        return [a[k] + (b[k] - a[k]) * t for k in range(3)] + [(b[0] - a[0]) / l, (b[1] - a[1]) / l]
    def P(m, q, dz=0.):  # q nach rechts der Laufrichtung
        x, y, z, hx, hy = bei(m)
        e = .6
        _, _, _, ax, ay = bei(max(0., m - e))
        _, _, _, bx, by = bei(min(d[-1], m + e))
        hx, hy = ax + bx, ay + by
        l = math.hypot(hx, hy)
        return (x + hy / l * q, y - hx / l * q, z + dz)
    L = d[-1]
    # Stufen: die Lauflinie geht durch die Mitte der Stufen
    if st == 0:
        m = 0.
        while m < L - .05:
            g = abs(bei(m + .2)[2] - bei(m)[2]) / .2
            t = .36 if g > .3 else .9
            e = min(L, m + t)
            z0, z1 = bei(m)[2], bei(e)[2]
            a, b, c, f = P(m, -TB), P(m, TB), P(e, TB), P(e, -TB)
            s = lambda p, z: (p[0], p[1], z)
            N.flaeche([s(b, z0), s(a, z0), s(a, z1), s(b, z1)][::-1], 'platte', plan=N.mal.pl((1, 0, 0), 'st'))
            N.flaeche([s(a, z1), s(b, z1), s(c, z1), s(f, z1)], 'platte')
            m = e
    else:
        k = (0, 24, 10)[st]
        for i in range(k):
            a, b = L * i / k, L * (i + 1) / k
            N.flaeche([P(a, -TB), P(a, TB), P(b, TB), P(b, -TB)], 'platte')
    # Wangenmauern mit Deckplatte, in Stücken von etwa 3 m; Handlauf in der Mitte neben dem Läufer entfällt
    k = (34, 17, 8)[st]
    for i in range(k):
        a, b = L * i / k, L * (i + 1) / k
        for s in (-1, 1):
            q = [(TB, 0.), (TB, .55), (TB + .45, .55), (TB + .45, -7.)]
            for (u0, h0), (u1, h1) in zip(q, q[1:]):
                f = [P(a, s * u0, h0), P(b, s * u0, h0), P(b, s * u1, h1), P(a, s * u1, h1)]
                N.flaeche(f if s < 0 else f[::-1], 'weiss' if u0 == u1 else 'stein')
    for m, um in ((0., 1), (L, -1)):  # Stirnen der Wangen
        for s in (-1, 1):
            f = [P(m, s * TB, -7.), P(m, s * (TB + .45), -7.), P(m, s * (TB + .45), .55), P(m, s * TB, .55)]
            N.flaeche(f if s * um > 0 else f[::-1], 'weiss')
    # Am Fuß ist der Ausschnitt für den Weg breiter als die Treppe: gepflasterte Böschung daneben
    k = (9, 5, 2)[st]
    for i in range(k):
        a, b = 26. * i / k, 26. * (i + 1) / k
        for s in (-1, 1):
            q = [(TB + .4, -.2), (TB + 3.4, -.75), (TB + 4.6, -3.2)]
            for (u0, h0), (u1, h1) in zip(q, q[1:]):
                f = [P(a, s * u0, h0), P(b, s * u0, h0), P(b, s * u1, h1), P(a, s * u1, h1)]
                N.flaeche(f if s < 0 else f[::-1], 'stein')
    if st < 2:
        # Wächterpaare im oberen Teil, Votivstupas dazwischen, am Fuß die drei großen Buddhas
        for i in range(7):
            m = L - 4. - i * 5.2
            for s in (-1, 1):
                p = P(m, s * (TB + 1.15))
                h = bei(m)[3:]
                w = math.degrees(math.atan2(h[1], h[0])) + 90.
                N.quader(p[0] - .8, p[1] - .8, p[2] - 7., p[0] + .8, p[1] + .8, p[2] + .5, 'weiss', ohne='u')
                if i % 2 == 0:
                    _loewe(N, p[0], p[1], p[2] + .5, 1.35, st, w + 180., mat=('stein', 'loewe')[i % 4 == 0])
                else:
                    _chaitya(N, p[0], p[1], p[2] + .5, 1.7, st, w)
        for i in range(6):
            m = 6. + i * 9.5
            s = -1 if i % 2 else 1
            p = P(m, s * (TB + 2.0))
            _chaitya(N, p[0], p[1], p[2] - .2, 2.3, st, i * 11., mat=('weiss', 'stein')[i % 2])
        for i in range(9):  # Fahnen quer über der Treppe
            m = 5. + i * (L - 10.) / 8
            a, b = P(m, -7.5, 6.2), P(m + 1.5, 7.5, 5.6)
            _leine(N, a, b, 1.1, st, saat=i)
            if i % 2 == 0:
                for p in (a, b):
                    N.quader(p[0] - .05, p[1] - .05, p[2] - 8., p[0] + .05, p[1] + .05, p[2] + .1, 'seil', ohne='u')
    return N


def treppe_(lib, aus):
    M = MalA('swayambhunath-treppe', lib, aus, name='Swayambhunath, die lange Treppe', gross=1.8, atlas=(2048, 1024, 512))
    _swfarben(M)
    M.foto('platte', 'asien_mauerboden', 2.4, einfarbig=True, hell=.21, farbe=(1.06, 1., .90), patina=0., kante=.01, dichte=.6, schmutz=.35, var=.12, streifen=0., dreck=(.07, .06, .045))
    M.farbton('loewe', (.55, .20, .05), rau=.8, schmutz=.35, var=.12, streifen=.1, kante=0, dichte=.8)
    for st in (0, 1, 2):
        M.stufe(st, _treppe(M, st), kaefig=(.06, .25, .6)[st])
    w = welt(*STUPA, 0.)
    lon, lat = w(*TMITTE)
    li = TREPPE
    um = []
    for s in (1, -1):
        r = []
        for i, (x, y, z) in enumerate(li):
            a, b = li[max(0, i - 1)], li[min(len(li) - 1, i + 1)]
            l = math.dist(a[:2], b[:2])
            r.append(w(x + s * (b[1] - a[1]) / l * 2.7, y - s * (b[0] - a[0]) / l * 2.7))
        um += r if s > 0 else r[::-1]
    # Der Hang unter der Treppe kommt knapp unter die Stufen: sonst ragt er am Fuß über den Weg
    boden_, hoch = [], []
    zu = [(157.3, -45.6, 1355.4), (150.4, -44.1, 1357.4), (143.7, -42.1, 1359.4), (137.4, -39.3, 1361.4), (133.2, -33.7, 1363.4), (128.7, -28.4, 1365.3)]  # Zuweg: gleichmäßig hinauf statt eines Walls
    for s in (1, -1):
        r = []
        for i, (x, y, z) in enumerate(zu):
            a, b = zu[max(0, i - 1)], zu[min(len(zu) - 1, i + 1)]
            l = math.dist(a[:2], b[:2])
            r.append((w(x + s * (b[1] - a[1]) / l * 4., y - s * (b[0] - a[0]) / l * 4.), z))
        for i in range(0, len(li) - 1, 2):
            (x, y, z), a, b = li[i], li[max(0, i - 1)], li[min(len(li) - 1, i + 1)]
            l = math.dist(a[:2], b[:2])
            r.append((w(x + s * (b[1] - a[1]) / l * 4., y - s * (b[0] - a[0]) / l * 4.), round(z - .5, 2)))
        r = r if s > 0 else r[::-1]
        boden_ += [q[0] for q in r]
        hoch += [q[1] for q in r]
    M.fertig(lat, lon, 0., name_lokal='स्वयम्भू सिँढी', sicht=1500, hoehe=TNULL, grund=um, eben=dict(ring=boden_, hoehe=hoch, rand=2., saum=14.), bahn=dict(linie=[[*w(x, y), z] for x, y, z in li], breite=TB, anlauf=8))


ALLE = dict(trailokya=trailokya, maju=maju, taleju=taleju, kasthamandap=kasthamandap, sattal=sattal, kumari=kumari, basantapur=basantapur, gaddi=gaddi, stupa=stupa, hof=hof, treppe=treppe_)
if __name__ == '__main__':
    arbeite(ALLE, argumente())
