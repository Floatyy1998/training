# Bautyp Mastaba: Grabbauten aus Kalkstein, wie sie heute in Gizeh stehen: schräge Wände in Steinlagen, stellenweise ausgebrochen, die Oberseite eingesunken und voller Schutt,
# am Fuß angewehter Sand. Drei Größen, jede wird für viele Gräber gestreckt und gedreht. Vorlage: Ostfriedhof, Mastabas G 7050 bis 7070 (Wikimedia Commons, gemeinfrei).
# Aufruf: blender -b --factory-startup -P typ_mastaba.py -- <Texturensammlung> <Ausgabeordner> [klein,mittel,gross]
import os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mark_ruine as U  # noqa: E402
from mark import Mal, argumente, zufall  # noqa: E402

# Breite, Tiefe, Höhe, Gitterweite, Steinlage, Blocklänge, Dreiecke je Stufe, Sandbreite, lose Blöcke, Saat
ART = {'klein': (9., 6.4, 1.9, .10, .42, 1.0, (1900, 420, 90), 1.9, 7, 21), 'mittel': (20., 11., 3.1, .15, .58, 1.35, (3300, 700, 120), 2.6, 10, 34), 'gross': (38., 17., 4.4, .22, .80, 1.8, (5200, 1000, 140), 3.4, 14, 47)}


def koerper(b, t, hoehe, h, lage, block, saat):
    ring = [(-b / 2, -t / 2), (b / 2, -t / 2), (b / 2, t / 2), (-b / 2, t / 2)]
    innen = lambda X, Y: U.abstand(X, Y, ring)
    k = max(3.2, t * .45)
    zerfall = lambda X, Y: np.clip(.25 + 1.5 * U.fbm(X / k, Y / k, 2.5, saat, 2), 0, 1)

    def hoch(X, Y):  # am Rand steht die Mauer unterschiedlich hoch, zur Mitte hin fehlt sie
        rand = hoehe * np.clip(1.02 - .85 * zerfall(X, Y) + .3 * U.rausch(X / 1.9, Y / 1.9, 7., saat), .22, 1.08)
        return np.where(innen(X, Y) > 1.1 + hoehe * .28, np.minimum(rand, hoehe * .4), rand)

    def fuellung(X, Y):  # Schutt: innen eingesunken, an den Brüchen rutscht er über die Mauer hinaus bis auf den Boden
        d, z = innen(X, Y), zerfall(X, Y)
        mulde = hoehe * (.50 + .30 * U.fbm(X / (k * .8), Y / (k * .8), 1., saat + 5, 2)) + .16 * U.fbm(X / .7, Y / .7, 0., saat + 6, 3) - .10 * hoehe * np.clip(d / (t * .4), 0, 1)
        drin = mulde - np.clip(1.15 - d, 0, 9) * (1.5 - .75 * z)
        kegel = hoehe * .62 * np.clip(z * 1.7 - .75, 0, 1) - np.clip(-d, 0, 9) * .62 + .14 * U.fbm(X / .6, Y / .6, 4., saat + 9, 3)
        return np.maximum(drin, np.where(d > -hoehe * 1.2, kegel - np.clip(d, 0, 9) * .3, -9.))
    lagen = [-1.4] + [lage * i for i in range(int(hoehe * 1.15 / lage) + 2)]
    rand = 1.2 + hoehe * .5
    D, u = U.mauerwerk((-b / 2 - rand, -t / 2 - rand, -1.4, b / 2 + rand, t / 2 + rand, hoehe * 1.2 + .8), h, innen, hoch, lagen, (block, block * .8), saat,
                       luecken=.13, tiefe=.10 + .035 * hoehe, fuge=.075 + .018 * hoehe, zahn=.10 + .03 * hoehe, rund=.10 + .03 * hoehe, boeschung=.17, verfall=zerfall)
    return U.ohne_boden(*U.haut(U.schutt(D, u, h, fuellung), u, h), -1.), ring


def stoff(hoehe):
    return lambda p, n: 'schutt' if n[2] > .62 and p[2] < hoehe * .8 else 'fels'


def mastaba(art, lib, aus):
    b, t, hoehe, h, lage, block, ziel, breit, steine, saat = ART[art]
    M = Mal('mastaba_' + art, lib, aus, name='Mastaba (%s)' % art, art='typ', atlas=(1024, 512, 256), gross=1.2, glatt=50., ao_weite=1.2)
    U.stoffe(M)
    M.winkel, M.rund = 70., True
    (p, f), ring = koerper(b, t, hoehe, h, lage, block, saat)
    print('Mastaba %s: %d Vierecke, hoch %.2f' % (art, len(f), p[:, 2].max()))
    voll = M.material(U.objekt(p, f, 'voll'), stoff(hoehe))
    for st in (0, 1, 2):
        N = M.netz('m%d' % st)
        N.aus(M.dezimiere(voll, ziel[st], 'k%d' % st), stoff(hoehe))
        r = zufall(saat + 3)
        if st < 2:
            U.sandsaum(M, N, ring, breit, .16 * hoehe + .18, saat, fein=(1.6, 3.5)[st] * (.6 + .1 * hoehe), reihen=(1., .72, .46, .24, .08) if st == 0 else (1., .5, .1))
        for _ in range(steine if st == 0 else steine // 2 if st == 1 else 0):  # verstürzte Blöcke, ein Viertel bis ein Drittel steckt im Sand
            w, ab, g = r.uniform(-1, 1), .2 + r.exponential(.9), float(np.clip(r.lognormal(-.75, .4), .22, .5 + .16 * hoehe))
            laengs, seite = r.random() < b / (b + t), r.choice((-1, 1))
            x, y = (w * b / 2, seite * (t / 2 + ab)) if laengs else (seite * (b / 2 + ab), w * t / 2)
            hz = g * r.uniform(.55, .85)
            U.findling(N, r, x, y, -.32 * hz, g * r.uniform(1., 1.7), g * r.uniform(.8, 1.2), hz)
        M.stufe(st, N, kaefig=(.12, .3, .8)[st])
    # Der Körper wird aus der vollen Form gebacken, Sand und lose Steine aus sich selbst: beide stehen als Urbild da
    beiwerk = M.netz('beiwerk')
    marke = M.stufen[0]['netze'][0]
    fremd = {i for i, q in enumerate(marke.f) if q[1] in ('sand', 'lose')}
    beiwerk.v, beiwerk.f = list(marke.v), [q for i, q in enumerate(marke.f) if i in fremd]
    urbild = [voll, M.objekt(beiwerk, 'beiwerk')]
    for st in (0, 1, 2):
        M.stufen[st]['quelle'] = urbild
    M.fertig(b=b, t=t, h=round(hoehe, 2), gleich=False, dehnbar={'b': [.45, 1.6], 't': [.45, 1.6], 'h': [.5, 1.5]}, vorn='-y', hinweis='b liegt längs (x). Darf um 180 Grad gedreht werden. Steht auch am Hang: Place.hang')


if __name__ == '__main__':
    a = argumente()
    for w in (a[2].split(',') if len(a) > 2 else ART):
        mastaba(w, a[0], a[1])
