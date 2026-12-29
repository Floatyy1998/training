# Bautyp torii: zinnoberrotes Shintō-Tor im Myōjin-Stil. Zwei leicht nach innen geneigte Rundpfosten auf Steinsockeln mit schwarzem Fuß,
# Riegel (Nuki) mit Keilen, Mittelstütze mit Schrifttafel, darüber Shimaki und der an den Enden aufgebogene Kasagi mit dunkler Abdeckung.
# Achsen: x quer (der Balken), y Durchgangsrichtung, z oben. Nennmaß: 4,2 m lichte Weite zwischen den Pfosten, 5,5 m hoch.
# Aufruf: blender -b --factory-startup -P typ_torii.py -- <Texturensammlung> <Ausgabeordner>
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente, R  # noqa: E402

WEITE, DICK, HOCH = 4.2, .44, 4.55  # lichte Weite, Pfostendurchmesser unten, Oberkante der Pfosten
NEIG = math.tan(R(2.6))  # Pfosten neigen sich nach innen
AUF = .34  # so weit biegen sich die Enden des oberen Balkens auf


def stange(N, ringe, mat, kappen=True):
    """Körper aus Ringen (Listen gleich vieler Punkte, gegen den Uhrzeigersinn in Laufrichtung gesehen ... von vorn im Uhrzeigersinn)"""
    idx = [[N.punkt(p) for p in r] for r in ringe]
    m = len(idx[0])
    for a, b in zip(idx, idx[1:]):
        for i in range(m):
            j = (i + 1) % m
            N.flaeche([a[i], a[j], b[j], b[i]], mat)
    if kappen:
        N.flaeche(list(reversed(idx[0])), mat)
        N.flaeche(idx[-1], mat)


def pfosten(N, seite, n, mat_fuss='schwarz'):
    """Rundpfosten: unten Steinsockel, schwarzer Fuß, dann Rot, nach oben etwas schlanker und nach innen geneigt"""
    x0 = seite * (WEITE + DICK) / 2
    ring = lambda z, r: [(x0 - seite * NEIG * z + r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for k in range(n)]
    r0, r1 = DICK / 2, DICK / 2 * .9
    rz = lambda z: r0 + (r1 - r0) * z / HOCH
    stange(N, [ring(-1.6, .46), ring(.0, .46), ring(.1, .44), ring(.2, .36), ring(.24, rz(.24) + .03)], 'stein', kappen=False)  # Sockel (Kamebara), reicht unter den Boden
    stange(N, [ring(.22, rz(.22) + .012), ring(.74, rz(.74) + .012), ring(.76, rz(.76))], mat_fuss, kappen=False)
    stange(N, [ring(.76, rz(.76))] + [ring(z, rz(z)) for z in (1.6, 2.6, 3.6, HOCH + .12)], 'rot', kappen=False)
    if n > 6:  # Daiwa: Ring auf dem Pfosten, auf dem der Balken aufliegt; er folgt dessen Schwung und steckt oben in ihm
        stange(N, [ring(HOCH - .16, r1 + .01), ring(HOCH - .14, r1 + .055), ring(HOCH + .03, r1 + .055), ring(HOCH + .05, r1 + .01)], 'schwarz', kappen=True)


def balken(N, laenge, z0, hoch, tief, mat, st, schraeg=0., dach=None, auf=0.):
    """Liegender Balken quer über das Tor. schraeg: die Enden sind oben so viel länger als unten. dach: (Material, Überstand, Firsthöhe) = Abdeckung.
    auf: die Enden biegen sich nach oben."""
    xs = [-1 + 2 * i / st for i in range(st + 1)]
    bieg = lambda f: auf * abs(f) ** 2.6
    def ring(f, y, z, oben):  # f = -1..1 entlang des Balkens
        ende = (schraeg * (z - z0) / hoch) if abs(f) == 1 else 0.
        return ((laenge / 2 + ende) * f, y, z + bieg(f))
    quer = [(-tief / 2, z0), (tief / 2, z0), (tief / 2, z0 + hoch), (-tief / 2, z0 + hoch)]
    stange(N, [[ring(f, y, z, 0) for y, z in quer] for f in xs], mat)
    if dach:
        dm, ue, fh = dach
        q2 = [(-tief / 2 - ue, z0 + hoch - .02), (tief / 2 + ue, z0 + hoch - .02), (tief / 2 + ue, z0 + hoch + .05), (0., z0 + hoch + .05 + fh), (-tief / 2 - ue, z0 + hoch + .05)]
        stange(N, [[((laenge / 2 + schraeg + ue * (1 if abs(f) == 1 else 0)) * f if abs(f) == 1 else laenge / 2 * f, y, z + bieg(f)) for y, z in q2] for f in xs], dm)


def torii(M, name, st):
    N = M.netz(name)
    n = (18, 10, 6)[st]
    for s in (-1, 1):
        pfosten(N, s, n)
    xo = (WEITE + DICK) / 2 - NEIG * 3.5  # Pfostenmitte in Höhe des Riegels
    balken(N, 2 * xo + 1.5, 3.32, .36, .22, 'rot', 1)  # Nuki
    if st < 2:
        for s in (-1, 1):  # Keile beiderseits der Pfosten
            for k in (-1, 1):
                x = s * xo + k * (DICK / 2 + .05)
                N.quader(x - .05, -.15, 3.68, x + .05, .15, 3.80, 'rot', ohne='u')
    N.quader(-.15, -.11, 3.68, .15, .11, HOCH + .02, 'rot', ohne='uo')  # Gakuzuka
    if st < 2:  # Schrifttafel davor
        N.quader(-.36, -.20, 3.60, .36, -.12, 4.62, 'schwarz')
        N.flaeche([(-.29, -.203, 3.67), (.29, -.203, 3.67), (.29, -.203, 4.55), (-.29, -.203, 4.55)], 'gold')
    lang = 2 * xo + 2.2
    balken(N, lang, HOCH, .30, .34, 'rot', (12, 6, 2)[st], schraeg=.10, auf=AUF)  # Shimaki
    balken(N, lang + .2, HOCH + .30, .30, .40, 'rot', (12, 6, 2)[st], schraeg=.16, dach=('schwarz', .06, .09), auf=AUF)  # Kasagi mit Abdeckung
    return N


def main(lib, aus):
    M = Mal('torii', lib, aus, name='Torii', art='typ', atlas=(1024, 512, 256), gross=.6, glatt=40.)
    M.farbton('rot', (.56, .050, .024), rau=.42, schmutz=.45, var=.10, streifen=.30, kante=.006, dichte=1.)
    M.farbton('schwarz', (.014, .014, .016), rau=.5, schmutz=.3, var=.1, streifen=.1, kante=.006, dichte=.8)
    M.farbton('gold', (.72, .50, .13), rau=.35, schmutz=.3, var=.08, streifen=.1, kante=0, dichte=1.2)
    M.foto('stein', 'Granite002B', 1.2, kachel=False, hell=.30, schmutz=.5, var=.1, streifen=.2, moos=.5, kante=.01, dichte=.7)
    for st in (0, 1, 2):
        M.stufe(st, torii(M, 'torii%d' % st, st), kaefig=(.03, .08, .16)[st])
    M.fertig(b=WEITE, t=.5, h=5.5, gleich=True, dehnbar={'b': [.6, 4.5]}, vorn='y', hinweis='w = lichte Weite zwischen den Pfosten; Balken liegt quer (x)')


if __name__ == '__main__':
    a = argumente()
    main(a[0], a[1])
