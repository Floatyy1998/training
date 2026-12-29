# Hunde: Fellfarben und Felllängen je Rasse. Alles hängt nur an der Stelle im Körper, nicht an der Textur, deshalb gibt es an den Nähten keine Sprünge.
# Farben hier als sRGB 0..1, wie im fertigen Bild. K trägt je Punkt: P Lage, N Normale, G Zugehörigkeit zu Körperteilen (0..1), teil Art der Fläche
import numpy as np

hexf = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
stufe = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def rausch(P, f, saat=0):
    """Weiches Rauschen im Raum, etwa -1..1"""
    Q = P * f + saat * 17.3; i = np.floor(Q).astype(np.int64); u = Q - i; u = u * u * (3 - 2 * u); w = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                h = (i[:, 0] + a) * 374761393 + (i[:, 1] + b) * 668265263 + (i[:, 2] + c) * 2147483647 + saat * 1274126177; h = (h ^ (h >> 13)) * 1274126177; h = (h ^ (h >> 16)) & 0xffff
                w = w + h / 65535 * (u[:, 0] if a else 1 - u[:, 0]) * (u[:, 1] if b else 1 - u[:, 1]) * (u[:, 2] if c else 1 - u[:, 2])
    return w * 2 - 1


class Ort:
    """Lage eines Punktes in Körpermaßen: Höhe, vorn/hinten, Kopfmaße, Beinanteile"""
    def __init__(s, h, P, N, G):
        H, K = h.H, h.r['kopf']; s.h, s.P, s.N, s.G = h, P, N, G; s.y = P[:, 1] / H; s.z = (P[:, 2] - h.hz) / (h.vz - h.hz); s.ax = np.abs(P[:, 0]) / h.r['breit']; s.links = P[:, 0] > 0
        q = P - h.ko; s.kx = np.abs(q[:, 0]) / K['W']; s.ku = (q @ h.ku) / K['HO']; s.kf = (q @ h.kv) / K['L']; s.stopp = 1 - K['F'] / K['L']
        g = lambda *n: sum(G.get(k, 0) for k in n) + 0 * s.y
        s.kopf = g('Kopf', 'OhrL', 'OhrR'); s.ohr = g('OhrL', 'OhrR'); s.hals = g('Hals1', 'Hals2'); s.rute = g(*['Schwanz%d' % i for i in range(1, 6)])
        s.unterarm = g('UnterarmL', 'UnterarmR'); s.vfuss = g('MittelhandL', 'MittelhandR', 'ZehenVL', 'ZehenVR'); s.unterschenkel = g('UnterschenkelL', 'UnterschenkelR'); s.hfuss = g('MittelfussL', 'MittelfussR', 'ZehenHL', 'ZehenHR')
        s.zehen = g('ZehenVL', 'ZehenVR', 'ZehenHL', 'ZehenHR'); s.oberarm = g('OberarmL', 'OberarmR'); s.schenkel = g('OberschenkelL', 'OberschenkelR'); s.lauf = np.clip(s.unterarm + s.vfuss + s.unterschenkel * .7 + s.hfuss, 0, 1)
        s.rumpf = np.clip(1 - s.kopf - s.hals - s.rute - s.lauf, 0, 1); s.fang = s.kopf * (1 - s.ohr) * stufe(s.stopp - .04, s.stopp + .10, s.kf); s.oben = N[:, 1]


def misch(a, b, m):
    m = np.asarray(m)[:, None]; return a * (1 - m) + b * m


def farbe(id, variante, o):
    """Grundfarbe des Fells je Punkt, noch ohne einzelne Haare"""
    n = len(o.y); C = lambda h: np.tile(hexf(h), (n, 1)); P = o.P / o.h.H * .6; r1, r2, r3 = rausch(P, 9, 1), rausch(P, 26, 2), rausch(P, 70, 3); wob = r1 * .5 + r2 * .35 + r3 * .25; J = o.h
    if id == 'golden':
        d, m, l = ('#b67f45', '#d2a469', '#ecd2a8') if variante == 'gold' else ('#d0ae80', '#e6cfac', '#f5ecda')
        c = misch(C(m), C(d), stufe(.80, .98, o.y + wob * .05) * .55 * (1 - o.kopf)); c = misch(c, C(l), np.clip(stufe(.66, .50, o.y + wob * .04) * o.rumpf + o.rute * stufe(.1, -.5, o.oben) + o.schenkel * stufe(.2, -.1, o.z) * .8 + o.hals * stufe(.2, -.4, o.oben) * .6, 0, 1) * .85)
        c = misch(c, C(l), o.fang * .55 + o.lauf * .22); return misch(c, C(d), o.ohr * .75)
    if id == 'schaefer':
        tan, hell, sw = C('#a8713d'), C('#cfa878'), C('#1b1816'); c = misch(tan, hell, np.clip(stufe(.58, .44, o.y) * o.rumpf + o.lauf * .35 + o.schenkel * stufe(.15, -.1, o.z) * .7, 0, 1))
        # Sattel: Rücken und Flanken, vorn zum Hals hochgezogen, dazu Nacken, Oberseite der Rute und die Maske
        grenze = .74 + .05 * np.sin(o.z * 5) - .05 * stufe(.6, 1.0, o.z) + .10 * stufe(.15, -.15, o.z); sat = stufe(grenze - .05, grenze + .05, o.y + wob * .06) * o.rumpf; nack = o.hals * stufe(-.15, .35, o.oben + wob * .25); c = misch(c, sw, np.clip(sat + nack * .92 + o.rute * stufe(-.35, .35, o.oben + wob * .3) * .9, 0, 1) * .96)
        gesicht = o.kopf * (1 - o.ohr); c = misch(c, tan * 1.05, gesicht); c = misch(c, sw, np.clip(o.fang * stufe(-.55, -.05, o.ku + .25 + wob * .1) * .96 + gesicht * stufe(.24, .42, o.ku + wob * .08) * .55 + gesicht * stufe(.10, .0, np.hypot(o.kx - .25, (o.kf - o.stopp) * 1.3)) * .5, 0, 1)); c = misch(c, sw, o.ohr * .82)
        return c
    if id == 'husky':
        gr, dk, we = C('#6b6c70') if variante == 'grau' else C('#8a5836'), C('#33343a') if variante == 'grau' else C('#6b3d22'), C('#ebe7e0')
        c = misch(we, gr, stufe(.58, .74, o.y + wob * .05 - .04 * stufe(.5, 1, o.z)) * o.rumpf); c = misch(c, dk, stufe(.80, .95, o.y + wob * .06) * o.rumpf * .85)
        c = misch(c, gr, o.hals * stufe(-.25, .15, o.oben + wob * .2)); c = misch(c, dk, o.hals * stufe(.15, .7, o.oben + wob * .2) * .8); c = misch(c, dk, o.rute * stufe(-.1, .6, np.abs(o.oben) + wob * .3) * .55 + o.rute * .15)
        # Maske: dunkle Stirn mit Zacke zur Nase, helle Punkte über den Augen, weißes Gesicht
        k = o.kopf * (1 - o.ohr); stirn = stufe(.10, .26, o.ku - o.kx * .35 + wob * .05); zacke = stufe(.13, .05, o.kx + wob * .03) * stufe(o.stopp + .32, o.stopp + .02, o.kf); seite = stufe(.36, .46, o.kx + wob * .03) * stufe(-.20, .05, o.ku); braue = stufe(.085, .045, np.hypot((o.kx - .20), (o.ku - .33) * .8, ) ) * stufe(o.stopp - .30, o.stopp - .1, o.kf)
        m = np.clip(stirn * stufe(o.stopp + .10, o.stopp - .04, o.kf) + zacke * .9 + seite * .7, 0, 1) * (1 - braue); c = misch(c, we, k); c = misch(c, misch(gr, dk, np.full(n, .75)), k * m); return misch(c, dk, o.ohr * .85)
    if id == 'jack':
        we, br, dk = C('#efebe4'), C('#8d5229'), C('#5f3318'); c = we; k = o.kopf
        kopf = k * np.clip(stufe(-.42, -.22, o.ku + wob * .08) * stufe(.07, .15, o.kx + wob * .05 + stufe(o.stopp - .30, o.stopp - .45, o.kf) * .2) * stufe(o.stopp + .14, o.stopp + .02, o.kf + wob * .02), 0, 1); c = misch(c, br, np.clip(kopf + o.ohr, 0, 1)); c = misch(c, dk, o.ohr * .55)
        fleck = lambda x, y, z, rad: stufe(rad * 1.1, rad * .8, np.sqrt(((o.P - np.array([x * J.r['breit'], y * J.H, J.hz + z * (J.vz - J.hz)])) ** 2 * np.array([.5, 1, 1])).sum(1)) / J.H + wob * .035)
        return misch(c, br, np.clip(np.maximum(fleck(.2, .95, -.30, .20), fleck(-.9, .78, .55, .14)) * np.clip(o.rumpf + o.rute + o.schenkel, 0, 1), 0, 1))
    if id == 'dackel':
        if variante == 'rot': c = misch(C('#8f4a22'), C('#6d3315'), stufe(.70, .98, o.y + wob * .06) * .7); return misch(misch(c, C('#a5623a'), o.lauf * .5 + o.fang * .3), C('#5a2a12'), o.ohr * .7)
        sw, lo = C('#1a1614'), C('#a05a2a'); c = sw; k = o.kopf * (1 - o.ohr); braue = stufe(.07, .04, np.hypot(o.kx - .20, (o.ku - .34) * .8)) * stufe(o.stopp - .28, o.stopp - .1, o.kf)
        m = np.clip(o.fang * stufe(.02, -.12, o.ku - .05 + (o.kx < .12) * .4 + wob * .05) + k * stufe(-.18, -.32, o.ku + wob * .06) + k * braue, 0, 1); brust = stufe(.30, .12, np.abs(o.ax - .45) + wob * .05) * stufe(.95, 1.10, o.z) * stufe(.80, .66, o.y) * (1 - o.kopf); return misch(c, lo, np.clip(m + (o.vfuss + o.hfuss) * .95 + o.unterarm * stufe(.36, .24, o.y + wob * .04) + brust * o.rumpf, 0, 1))
    # Mischling: braun gestromt, dunkler Rücken, heller Latz und helle Pfoten
    br, dk, we = C('#80552f'), C('#3b2819'), C('#e5dccb'); strom = .5 + .5 * np.sin(o.P[:, 2] / o.h.H * 62 + r1 * 5 + r2 * 2 + o.P[:, 1] / o.h.H * 14); c = misch(br, dk, np.clip(stufe(.70, .95, o.y + wob * .07) * .75 + strom * .38 * np.clip(o.rumpf + o.schenkel, 0, 1), 0, 1))
    c = misch(c, dk, o.ohr * .8 + o.fang * .55 * stufe(-.5, 0, o.ku + .2)); latz = np.clip(o.rumpf + o.hals, 0, 1) * stufe(.95, 1.10, o.z + wob * .05) * stufe(.55, .35, o.ax + wob * .08) * stufe(.1, -.1, o.oben - .15); return misch(c, we, np.clip(latz + o.zehen * .95 + (o.vfuss + o.hfuss) * stufe(.13, .09, o.y + wob * .02), 0, 1))


# Felllänge in Metern: Rücken, Hals und Kragen, Bauch und Brust, Hosen (hinten am Schenkel), Läufe, Kopf, Backen, Ohr, Rute
LANG = {
    'golden': (.026, .044, .046, .052, .0075, .0065, .012, .022, .045), 'schaefer': (.026, .040, .032, .042, .0075, .0065, .018, .008, .046), 'husky': (.034, .050, .038, .046, .0095, .0080, .026, .010, .062),
    'jack': (.0075, .0080, .0065, .0080, .0045, .0040, .0045, .0040, .0085), 'dackel': (.0055, .0060, .0050, .0060, .0040, .0035, .0040, .0045, .0055), 'misch': (.021, .026, .024, .026, .0130, .0110, .017, .014, .034),
}


def laenge(id, o):
    rk, ha, ba, ho, la, ko, bk, oh, ru = LANG[id]; unten = stufe(.1, -.6, o.oben); hinten = stufe(-.2, -.8, o.N[:, 2])
    r = rk + (ba - rk) * unten + (ha - rk) * stufe(.80, 1.0, o.z); s = rk * .9 + (ho - rk * .9) * hinten
    kopf = ko + (bk - ko) * stufe(.30, .05, o.kf) + (bk - ko) * stufe(-.05, -.35, o.ku) * stufe(o.stopp - .05, o.stopp - .25, o.kf); kopf = kopf * (1 - .55 * stufe(o.stopp - .02, o.stopp + .15, o.kf))
    if id == 'misch': kopf = kopf + .012 * o.fang * stufe(-.25, -.55, o.ku)                              # Bart
    nacken = ha * (1 - .45 * stufe(-.55, -.05, o.kf))  # hinter dem Kopf kürzer, sonst entsteht ein Buckel
    w = o.rumpf * r + o.hals * nacken + o.rute * ru + o.lauf * la; w = w * (1 - o.schenkel) + o.schenkel * s; w = w * (1 - o.kopf) + (o.kopf - o.ohr) * kopf + o.ohr * oh
    w = w * (1 - o.zehen * .55); innen = np.clip(-np.sign(o.P[:, 0]) * o.N[:, 0], 0, 1) * np.clip(o.lauf + o.schenkel + o.oberarm, 0, 1); return np.maximum(w * (1 - .5 * innen), .0015)


AUGE = {'golden': '#371f0d', 'schaefer': '#4a2b10', 'husky': '#86b4dc', 'jack': '#3a2110', 'dackel': '#3a2110', 'misch': '#7a4a1a'}
VARIANTEN = {'golden': [('gold', 'Goldbraun'), ('creme', 'Creme')], 'schaefer': [('schwarzbraun', 'Schwarz und Braun')], 'husky': [('grau', 'Grau und Weiß'), ('rot', 'Rotbraun und Weiß')], 'jack': [('braunweiss', 'Weiß mit braunen Flecken')], 'dackel': [('schwarzrot', 'Schwarz mit roten Abzeichen'), ('rot', 'Rotbraun')], 'misch': [('gestromt', 'Braun gestromt')]}
