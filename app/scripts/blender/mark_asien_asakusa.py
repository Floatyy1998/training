# Wahrzeichen Asakusa: Hof der Pagode (Toin) am Senso-ji: rote Flügelbauten rings um die Pagode, Torhalle und Vorhalle nach Osten zum Weg. Bauteile in mark_teile_asien.py
# Eigene Achsen wie die Pagode: x nach Osten, y nach Norden (5 Grad gedreht), z oben, Meter. Aufruf: blender -b --factory-startup -P mark_asien_asakusa.py -- <Texturensammlung> <Ausgabeordner> [Funktion,...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import R, argumente  # noqa: E402
from mark_teile_asien import (UNTEN, Dach, Gestellt, MalA, arbeite, boden, farben, feld, froschbein, kanten, quaderz, rahmen, riegel, ring, saeule, staebe, giebelwand, treppe, welt)  # noqa: E402


def wandreihe(N, st, a, b, z0, z1, joche, voll=True, fenster=(1.15, 3.05), tuer=(), offen=(), putz=.62):
    """Rote Wand von a nach b mit Rundpfosten, dunklen Stabfenstern und weißem Putzstreifen unter dem Dach. tuer, offen: Joche mit Tür oder dunkler Öffnung; voll=False: schlichte Rückseite"""
    F, L = rahmen(a, b)
    feld(N, a, b, UNTEN, z1 + .4, 'lack')
    if not voll or st == 2:
        return
    e = lambda u: (F[0] - F[3] * u, F[1] + F[2] * u)
    feld(N, a, b, z1 - putz - .22, z1 - .22, 'weiss', vor=.03)
    riegel(N, a, b, z1 - .22, z1, .30, 'lack', ohne='o')
    riegel(N, a, b, z1 - putz - .46, z1 - putz - .20, .26, 'lack')
    riegel(N, a, b, 0., .34, .30, 'stein', ohne='u')
    riegel(N, a, b, .34, .54, .22, 'lack')
    t = L / joche
    for k in range(joche + 1):
        u = -L / 2 + t * k
        x, y = e(u)
        saeule(N, x, y, .1, z1 - .2, .20, st, mat='lack', fuss=None, n=(8, 5)[st], kissen=False)
        if st == 0:  # Sattelholz mit weißer Stirn
            quaderz(N, F, u - .62, u + .62, .02, .26, z1 - .44, z1 - .22, 'lack', 'h')
            quaderz(N, F, u - .10, u + .10, .2, .72, z1 - .42, z1 - .20, 'lack', 'h')
            quaderz(N, F, u - .11, u + .11, .72, .74, z1 - .43, z1 - .19, 'weiss', 'h')
    zo = z1 - putz - .46
    for k in range(joche):
        u, w = -L / 2 + t * (k + .5), t / 2 - .42
        if k in offen:
            quaderz(N, F, u - w, u + w, 0, .03, .54, zo, 'dunkel', 'h')
            for s in (-1, 1):
                quaderz(N, F, u + s * w - .07, u + s * w + .07, 0, .10, .54, zo, 'lack', 'h')
        elif k in tuer:
            quaderz(N, F, u - w, u + w, 0, .06, .54, zo - .3, 'tuerholz', 'h')
            quaderz(N, F, u - .03, u + .03, .06, .08, .54, zo - .3, 'dunkel', 'h')
        elif w > .3:
            z_, zz = fenster
            quaderz(N, F, u - w - .08, u + w + .08, 0, .08, z_ - .12, zz + .12, 'lack', 'h')
            staebe(N, (e(u - w)[0] + F[2] * .1, e(u - w)[1] + F[3] * .1), (e(u + w)[0] + F[2] * .1, e(u + w)[1] + F[3] * .1), z_, zz, 'tuerholz', st, t=.17, d=.05, vor=.05, dahinter='dunkel', tief=0.)


def flachdach(N, st, cx, cy, grad, A, B, z0, hoch, art, ue, **kw):
    """Ziegeldach eines Flügels: Mitte, Drehung des Firsts, halbe Länge und Breite der Traufe"""
    G = Gestellt(N, cx, cy, grad)
    gk, rund = {k: kw.pop(k) for k in ('brett', 'zier') if k in kw}, kw.pop('rund', None)
    D = Dach(G, st, A, B, z0, hoch, art, ue=ue, hohl=kw.pop('hohl', .26), auf=kw.pop('auf', .28), dick=.09, weit=.06, **kw)
    D.decke().traufe(sp=.36, fl=.42, n1=.10, n2=.24, echt=(), spitze='weiss', rund=rund)
    if art in ('irimoya', 'kirizuma'):
        D.giebel(brett=gk.get('brett', .42), zier=gk.get('zier', 'weiss'))
    D.firste(hb=.36, hh=.42, gb=.25, gh=.20, ende=.16)
    return D


# Umriss der Karte (Modellachsen)
HOF = [(-11.2, 11.9), (-11.1, 22.2), (21., 21.7), (20.9, 7.5), (22.8, 7.7), (22.8, -7.9), (20.8, -8.), (20.7, -12.4), (31.5, -12.4), (31.3, -11.), (39.6, -11.2), (39.7, -22.9), (31.5, -23.1), (31.8, -21.6), (20.1, -21.3), (20., -31.), (-20.9, -30.8), (-20.7, -1.6), (-11.4, -1.7), (-11.6, -21.2), (10.8, -21.1), (11.2, 12.)]


def _toin(M, st):
    N = M.netz('toin%d' % st)
    w = lambda a, b, n, z1=4.35, **kw: wandreihe(N, st, a, b, 0., z1, n, **kw)
    # Ostflügel (Schauseite zum Weg), Nord-, Süd- und Westflügel
    w((21., 8.), (21., 21.7), 5)
    w((21., -12.4), (21., -8.), 2)
    w((21., 21.7), (-11.1, 21.7), 11, voll=st == 0)
    w((-11.1, 21.7), (-11.1, 12.), 1, voll=False)
    w((-11.1, 12.), (11., 12.), 1, voll=False)
    w((11., 12.), (11., -21.2), 1, voll=False)
    w((11., -21.2), (-11.5, -21.2), 1, voll=False)
    w((-11.5, -21.2), (-11.5, -1.6), 1, voll=False)
    w((-11.5, -1.6), (-20.8, -1.6), 1, voll=False)
    w((-20.8, -1.6), (-20.8, -30.9), 1, voll=False)
    w((-20.8, -30.9), (20., -30.9), 12)
    w((20., -30.9), (20., -21.5), 3)
    d = lambda *a, **kw: flachdach(N, st, *a, **kw)
    d(16., .2, 90, 22.8, 6.4, 4.55, 3.0, 'walm', 1.35)
    d(0., 17., 0, 12.4, 6.3, 4.5, 2.95, 'walm', 1.35, rund=False)
    d(-1., -26., 0, 22.2, 6.3, 4.5, 2.95, 'walm', 1.35, rund=False)
    flachdach(N, max(st, 1), -16.2, -16., 90, 15.8, 6.0, 4.45, 2.9, 'walm', 1.35)
    # Verbindung zur Vorhalle
    w((20.4, -21.5), (31.6, -21.5), 4, 4.1)
    w((31.6, -12.5), (20.4, -12.5), 4, 4.1, tuer=(1,))
    d(26., -17., 0, 7.6, 5.7, 4.25, 2.75, 'kirizuma', 1.2, ein=.3)
    # Vorhalle: Satteldach mit Giebeln nach Norden und Süden, großer Eingang
    x0, x1, y0, y1 = 31.6, 39.6, -23., -11.2
    w((x0, y0), (x1, y0), 3, 4.45, offen=(1,), putz=.7)
    w((x1, y0), (x1, y1), 4, 4.45, putz=.7)
    w((x1, y1), (x0, y1), 3, 4.45, offen=(1,), putz=.7)
    w((x0, y1), (x0, y0), 1, 4.45, voll=False)
    D = d((x0 + x1) / 2, (y0 + y1) / 2, 90, 7.3, 5.5, 4.75, 3.7, 'kirizuma', 1.45, ein=1.4, auf=.45, brett=.5, zier='gold', hohl=.34)
    giebelwand(D, -4., 4., 4.3, 'weiss', x=5.92, holz='lack', balken=((.12, 4.), (1.15, 2.35)))
    if st == 0:
        for s in (-1, 1):
            for u in (-2.2, 2.2):
                froschbein(D.N, (s * 5.92, u * s, s, 0), 1.9, .72, 4.62, 'lack', 'weiss')
    # Torhalle vor der Pagode: vier Säulen, drei Joche, dunkle Türen mit goldenen Beschlägen, großes Walmdach
    ys = (-6.75, -2.68, 2.68, 6.75)
    N.quader(20.5, -8.2, UNTEN, 23.4, 8.2, .42, 'stein', ohne='u')
    treppe(N, (23.4, 0., 1, 0), 3.1, .7, 0., .42, st, wange=.2)
    H = 5.25
    for y in ys:
        saeule(N, 22.4, y, .42, H, .27, st, mat='lack', fuss='bronze' if st == 0 else None, n=(14, 7, 4)[st])
    a, b = (22.4, -8.), (22.4, 8.)
    if st < 2:
        riegel(N, a, b, H - .34, H, .32, 'lack', lang=.4)
        riegel(N, a, b, H - 1.12, H - .84, .28, 'lack', lang=.3)
        riegel(N, a, b, H + .62, H + .90, .30, 'lack', lang=.5)
        for p, q in ((a, b), (b, a)):
            feld(N, p, q, H - .06, H + .66, 'weiss', vor=.04)
        for y in ys:
            quaderz(N, (22.4, y, 1, 0), -.72, .72, -.2, .24, H + .34, H + .62, 'lack')
            quaderz(N, (22.4, y, 1, 0), -.17, .17, -.3, .30, H, H + .36, 'lack')
        feld(N, a, b, H + .6, H + 1.75, 'lack')
        froschbein(N, (22.45, 0., 1, 0), 2.3, .62, H, 'lack', 'gruen')
        for s in (-1, 1):  # Seiten der Vorhalle, Decke
            riegel(N, *(((20.9, s * 6.75), (22.4, s * 6.75))[::s]), H - .34, H, .26, 'lack')
    N.flaeche([(20.9, 8., H + .6), (24., 8., H + .6), (24., -8., H + .6), (20.9, -8., H + .6)], 'rot')
    feld(N, (20.95, -8.), (20.95, 8.), .42, H + 2.4, 'lack')
    for s in (-1, 1):
        q = [(20.95, s * 8.), (11., s * 8.)]
        feld(N, *(q if s > 0 else q[::-1]), 4., H + 2.1, 'weiss')
        q = [(22.4, s * 7.9), (20.9, s * 7.9)]
        for r in (q, q[::-1]):
            feld(N, *r, H + .2, H + 1.6, 'weiss')
    if st < 2:
        F = (20.95, 0., 1, 0)
        quaderz(N, F, -2.35, 2.35, .0, .14, .5, 4.3, 'weiss', 'h')
        for s in (-1, 1):
            m = s * 1.06
            quaderz(N, F, m - 1.04, m + 1.04, .14, .20, .5, 4.15, 'tuerholz', 'h')
            for z in (.85, 1.7, 2.55, 3.4, 3.95) if st == 0 else ():
                for k in range(6):
                    quaderz(N, F, m - .88 + .352 * k - .05, m - .88 + .352 * k + .05, .20, .24, z - .05, z + .05, 'gold', 'h')
            u = s * 4.75
            quaderz(N, F, u - 1.55, u + 1.55, .0, .10, 1.0, 4.1, 'weiss', 'h')
            staebe(N, (21.06, u - 1.35), (21.06, u + 1.35), 1.2, 3.9, 'tuerholz', st, t=.17, d=.05, vor=.06, dahinter='dunkel', tief=0.)
        riegel(N, (20.95, -8.), (20.95, 8.), 4.42, 4.72, .3, 'lack')
    d(16., 0., 90, 10.2, 8.9, 6.45, 4.7, 'irimoya', 1.95, dg=2.6, ein=.8, auf=.5, hohl=.30)
    return N


TOIN = (35.714102, 139.796035, 5.2)


def toin(lib, aus):
    M = MalA('senso-ji-toin', lib, aus, name='Pagodenhof des Sensō-ji', gross=1.6, atlas=(2048, 1024, 512))
    farben(M, rot=(.37, .030, .016), zhell=.17, reihe=.30)
    M.farbton('tuerholz', (.055, .026, .020), rau=.6, schmutz=.2, var=.1, streifen=.1, kante=.004, dichte=.6)
    for st in (0, 1, 2):
        M.stufe(st, _toin(M, st), kaefig=(.1, .4, 1.)[st])
    w = welt(*TOIN)
    M.fertig(*TOIN, name_lokal='塔院', deckt=[], sicht=1500, **boden(w, ((-22, -32), (41, -32), (41, -10), (25, 23), (-22, 23)), 10.2, 1., 12.), grund=[w(x, y) for x, y in HOF])


if __name__ == '__main__':
    arbeite(globals(), argumente())
