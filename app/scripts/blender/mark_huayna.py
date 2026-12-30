# Huayna Picchu hinter Machu Picchu: steiler, dunkelgrüner Kegel (2693 m) mit Granitwänden, links davor der kleine Huchuy Picchu (2479 m).
# Warum ein eigenes Modell: Das Geländemodell der Welt kappt den Gipfel um rund 230 m und malt ihn als hellen Fels. Form aus den Höhen der Welt, den beiden Gipfeln der Karte (OpenStreetMap, ODbL) und Umrissen von Fotos.
# Achsen: Nord nach +y, z oben, Meter, Nullpunkt 13,1642 S 72,5452 W, z = 0 auf 2300 m. Aufruf: blender -b --factory-startup -P mark_huayna.py -- <Texturensammlung> <Ausgabeordner>
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'huayna.json'), encoding='utf-8'))
ORT, NULL = tuple(D['ort']), 2300.
HH = np.array(D['h'], float).reshape(D['ny'], D['nx'])
KASTEN = (-440., 330., 262., 1230.)
MITTE = (-55., 746.)
GIPFEL = (-85., 836., 2693.)
KLEIN = (-164., 358., 2479.)
GRAT = ((25., 905., 2585.), (120., 935., 2545.), (215., 930., 2480.))  # Schulter rechts hinter dem Gipfel, nach Süden eine Wand
# Halbe Breite je Höhe unter dem Gipfel, von Fotos vom Haus des Wächters: Gipfel rund, darunter 45 Grad, dann Wände um 65 Grad
TIEF = np.array([0., 5., 14., 36., 71., 105., 160., 200., 260., 320., 700.])
WEST = np.array([0., 17., 30., 46., 72., 98., 126., 141., 160., 185., 380.])
OST = np.array([0., 13., 24., 40., 68., 92., 112., 128., 156., 190., 390.])


def gelaende(x, y):
    a, b = np.clip((x - D['x0']) / D['schritt'], 0, D['nx'] - 1.001), np.clip((y - D['y0']) / D['schritt'], 0, D['ny'] - 1.001)
    i, j = a.astype(int), b.astype(int)
    a, b = a - i, b - j
    return (HH[j, i] * (1 - a) + HH[j, i + 1] * a) * (1 - b) + (HH[j + 1, i] * (1 - a) + HH[j + 1, i + 1] * a) * b


def rausch(x, y, weite, saat):
    """Glattes Rauschen von -1 bis 1"""
    T = np.random.RandomState(saat).rand(64, 64) * 2 - 1
    a, b = x / weite + 500., y / weite + 500.
    i, j = np.floor(a).astype(int), np.floor(b).astype(int)
    a, b = a - i, b - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    q = lambda u, v: T[(j + v) % 64, (i + u) % 64]
    return (q(0, 0) * (1 - a) + q(1, 0) * a) * (1 - b) + (q(0, 1) * (1 - a) + q(1, 1) * a) * b


def hoehe(x, y):
    """Oberfläche in Metern über dem Meer: Gelände der Welt, darüber die beiden Gipfel"""
    wx = x + 13 * rausch(x, y, 62., 1) + 5 * rausch(x, y, 23., 2)
    wy = y + 13 * rausch(x, y, 62., 3) + 5 * rausch(x, y, 23., 4)
    dx, dy = wx - GIPFEL[0], wy - GIPFEL[1]
    o = .5 + .5 * np.clip(dx / (np.abs(dx) + np.abs(dy) * .6 + 1e-6), -1, 1)
    r = np.hypot(dx, np.where(dy > 0, dy / 1.3, dy / .95))
    gross = GIPFEL[2] - (np.interp(r, WEST, TIEF) * (1 - o) + np.interp(r, OST, TIEF) * o)
    # Wände: Rippen und Rinnen laufen den Hang hinunter
    w = np.arctan2(dy, dx)
    gross += np.clip((r - 30) / 90, 0, 1) * (15 * rausch(w * 60, r * .18, 9., 5) + 7 * rausch(w * 60, r * .3, 3.6, 6))
    k = np.hypot(wx - KLEIN[0], (wy - KLEIN[1]) / 1.15)
    klein = KLEIN[2] - np.interp(k * 1.45, OST, TIEF) + np.clip(k / 40, 0, 1) * 5 * rausch(x, y, 17., 7)
    # Schulter: Abstand zum Grat, seine Höhe an der nächsten Stelle, nach Süden steil, nach Norden flacher
    schulter = np.full_like(x, -1e9)
    for a, b in zip(GRAT, GRAT[1:]):
        ex, ey = b[0] - a[0], b[1] - a[1]
        t = np.clip(((wx - a[0]) * ex + (wy - a[1]) * ey) / (ex * ex + ey * ey), 0, 1)
        qx, qy = wx - a[0] - ex * t, wy - a[1] - ey * t
        e = np.hypot(qx, np.where(qy > 0, qy / 1.5, qy))
        schulter = np.maximum(schulter, a[2] + (b[2] - a[2]) * t - np.interp(e * 1.5, OST, TIEF))
    gross = np.maximum(gross, schulter + 6 * rausch(x, y * .4, 14., 9))
    g = gelaende(x, y) + 5. + 2.5 * rausch(x, y, 31., 8)
    m = np.maximum(gross, klein)
    s = 16.  # weicher Übergang in den Hang
    h = np.clip((m - g) / s * .5 + .5, 0, 1)
    z = g + (m - g) * h + s * h * (1 - h)
    # Rand taucht ins Gelände der Welt
    rand = np.minimum(np.minimum(x - KASTEN[0], KASTEN[1] - x), np.minimum(y - KASTEN[2], KASTEN[3] - y))
    # und nach Süden früher, damit er nicht über den Häusern der Oberstadt steht
    return z - 13. * np.clip(1 - rand / 45., 0, 1) ** 1.5


def kronen(x, y, z, weit, saat):
    """Baumkronen des Nebelwalds: je Zelle eine Kuppel; gibt 0 am Rand bis 1 in der Mitte"""
    b = np.zeros_like(x)
    a, c = np.floor(x / weit).astype(int), np.floor((y + z * .7) / weit).astype(int)
    T = np.random.RandomState(saat).rand(97, 89, 3)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            t = T[(a + i) % 97, (c + j) % 89]
            px, py = (a + i + .15 + .7 * t[..., 0]) * weit, (c + j + .15 + .7 * t[..., 1]) * weit
            R = weit * (.52 + .3 * t[..., 2])
            d = np.hypot(x - px, y + z * .7 - py) / R
            b = np.maximum(b, np.sqrt(np.clip(1 - d * d, 0, 1)) * (.6 + .4 * t[..., 2]))
    return b


def gitter(schritt):
    x, y = np.meshgrid(np.arange(KASTEN[0], KASTEN[1] + .1, schritt), np.arange(KASTEN[2], KASTEN[3] + .1, schritt))
    z = hoehe(x, y)
    gy, gx = np.gradient(z, schritt)
    n = np.stack([-gx, -gy, np.ones_like(z)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    # nackter Granit: steile Wände, in Rinnen und mit unregelmäßigem Rand; auf Absätzen hält sich der Wald
    fels = (1 - n[..., 2]) * 1.55 + .20 * rausch(x, y + z, 38., 11) + .16 * rausch(x * 1.6, y + z * .5, 13., 12) - .95
    fels += np.where(z > 2660, -.4, 0) + np.where(z < 2440, -.12, 0)
    return x, y, z, n, fels


def huayna(lib, aus):
    import bpy
    from mark_teile_asien import MalA, welt
    M = MalA('huayna-picchu', lib, aus, glatt=40., name='Huayna Picchu', gross=2.4, atlas=(2048, 1024, 512))
    M.winkel = 75.
    M.rund = True

    def gruen(k, c):
        hell = k.spanne(k.rauschen(.018, 5, .62, versatz=11.), .42, .72, 0, .70, weich=True)
        gelb = k.spanne(k.rauschen(.055, 4, .6, versatz=17.), .56, .80, 0, .55, weich=True)
        return k.mix(gelb, k.mix(hell, c, (.052, .078, .026)), (.105, .108, .040))

    def grau(k, c):
        dunkel = k.spanne(k.rauschen(.05, 5, .65, versatz=27.), .42, .70, 0, .75, weich=True)
        moos = k.spanne(k.rauschen(.09, 4, .6, versatz=33.), .50, .70, 0, .65, weich=True)
        return k.mix(moos, k.mix(dunkel, c, (.060, .058, .052)), (.055, .066, .032))
    S = dict(kante=0., patina=0., streifen=0., dreck=(.03, .032, .02), schmutz=.2, var=.15)
    M.foto('wald', 'Moss002', 16., einfarbig=True, hell=.040, farbe=(.74, 1.14, .42), rau=1.6, streu=True, dichte=.2, mehr=gruen, **S)
    M.foto('fels', 'marble_cliff_01', 34., einfarbig=True, hell=.115, farbe=(1.04, 1., .90), rau=1.2, dichte=.3, mehr=grau, **{**S, 'streifen': .5, 'schmutz': .45})
    x, y, z, n, fels = gitter(2.2)
    ba = np.clip((.02 - fels) / .08, 0, 1)
    kr = kronen(x, y, z, 11., 3) * 5.2 + kronen(x + 40, y, z, 6., 4) * 2.
    q = np.stack([x, y, z], -1) + n * ((kr - 3.) * ba + (1 - ba) * (3.2 * rausch(x, y * .4 + z * 1.2, 9., 14) + 1.6 * rausch(x, y + z, 4.2, 15) - 2.))[..., None]
    ny, nx = x.shape
    i = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None, :]).ravel()
    F = np.stack([i, i + 1, i + nx + 1, i + nx], -1)
    me = bpy.data.meshes.new('urbild')
    P = q.reshape(-1, 3) - np.array([MITTE[0], MITTE[1], NULL])
    me.from_pydata(P.tolist(), [], F.tolist())
    me.update()
    ur = bpy.data.objects.new('urbild', me)
    bpy.context.scene.collection.objects.link(ur)
    for name in sorted(M.mats, key=lambda m: M.mats[m]['i']):
        me.materials.append(M.mats[name]['mat'])
    ff = fels.ravel()[F].mean(1)
    me.polygons.foreach_set('material_index', np.where(ff > .02, M.mats['fels']['i'], M.mats['wald']['i']).astype(np.int32))
    me.polygons.foreach_set('use_smooth', [True] * len(F))
    # Grundkörper ohne Kronen, für die Umrisslinie mit halber Kronenhöhe
    me2 = bpy.data.meshes.new('grob')
    x2, y2, z2, n2, f2 = gitter(5.)
    k2 = kronen(x2, y2, z2, 11., 3) * 5.2 - 3.
    q2 = np.stack([x2, y2, z2], -1) + n2 * (k2 * .9 * np.clip((.02 - f2) / .08, 0, 1))[..., None] - np.array([MITTE[0], MITTE[1], NULL])
    m2, m1 = x2.shape
    i = (np.arange(m2 - 1)[:, None] * m1 + np.arange(m1 - 1)[None, :]).ravel()
    me2.from_pydata(q2.reshape(-1, 3).tolist(), [], np.stack([i, i + 1, i + m1 + 1, i + m1], -1).tolist())
    me2.update()
    grob = bpy.data.objects.new('grob', me2)
    bpy.context.scene.collection.objects.link(grob)
    for st, ziel in enumerate((15000, 4600, 1500)):
        ob = M.dezimiere(grob, ziel, 'st%d' % st)
        N = M.netz('huayna%d' % st)
        me = ob.data
        me.calc_loop_triangles()
        co = np.array([v.co[:] for v in me.vertices])
        ex, ey = np.clip(((co[:, 0] + MITTE[0] - KASTEN[0]) / 5.).round().astype(int), 0, m1 - 1), np.clip(((co[:, 1] + MITTE[1] - KASTEN[2]) / 5.).round().astype(int), 0, m2 - 1)
        fe = f2[ey, ex]
        for t in me.loop_triangles:
            k = list(t.vertices)
            N.flaeche([tuple(co[p]) for p in k], 'fels' if fe[k].mean() > .02 else 'wald')
        M.stufe(st, [N], quelle=[ur], kaefig=(7., 12., 22.)[st])
    w = welt(*ORT, 0.)
    lon, lat = w(*MITTE)
    ring = [(-420., 280.), (-180., 280.), (20., 330.), (310., 330.), (310., 1210.), (-420., 1210.)]
    M.fertig(lat, lon, licht=[.72, .78, .92], sicht=4200, ao=1., hoehe=NULL, wikidata='Q1140386', name_lokal='Wayna Pikchu', grund=[w(*p) for p in ring], quelle_daten='Höhen der Welt, Gipfel und Lage: OpenStreetMap (ODbL)')


if __name__ == '__main__':
    from mark import argumente
    from mark_teile_asien import arbeite
    arbeite({'huayna': huayna}, argumente())
