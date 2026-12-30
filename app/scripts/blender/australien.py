# Strandvororte von Sydney (Bondi, Tamarama, Bronte, Coogee), fünf Spielarten aus einem Backgang (Bildsatz "australien", Modell australien.glb):
#   australien_deco      Miethaus der 1930er, 2 bis 4 Geschosse: heller Putz oder orangeroter Ziegel, runde Balkone mit Zierstreifen, gestufte Blende mit Hausnamen, Flachdach hinter Brüstung
#   australien_fed       Miethaus und Wohnhaus unter rotem Ziegeldach (Walm und Giebel): Leberziegel, weiße Schiebefenster, polygonale Vorbauten, Sandsteinsockel
#   australien_haus      Bungalow, 1 bis 2 Geschosse: Ziegeldach, Veranda auf weißen Pfosten
#   australien_laden     Ladenzeile: Vordach an Zugstangen über dem Gehweg, darüber Putzfassade mit Brüstung
#   australien_pavillon  Strandpavillon und Rettungsschwimmer-Haus: weiße Bogenhalle unter flachem Ziegeldach
# Aufruf: blender -b --factory-startup --threads 3 -P australien.py -- <Texturensammlung> <Ausgabeordner> [Vorschau.png]
# Umgebung wie bei ostasien.py: OSTASIEN_ROH (nur Vorschau), RAMPE_SCHNELL, OSTASIEN_BOGEN, OSTASIEN_REIHE. Alle Laden- und Hausnamen sind erfunden.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ostasien_hilfen as oh
from ostasien_hilfen import *
from rampe import argumente
from ostasien_auslagen import lin as L_

a = argumente()
PNG = a[2] if len(a) > 2 else None
HE, OG, BW = 3.3, 3.0, 3.0
X, PB = BW / 2, .16
XI = X - PB
oh.SCHRIFT.update({'pop': '../Poppins-SemiBold.ttf', 'deco': '../Limelight-Regular.ttf', 'play': '../PlayfairDisplaySC-Bold.ttf'})
oh.QUELLE.update({k: 'https://github.com/google/fonts/tree/main/ofl' for k in ('../Poppins', '../Limelight', '../PlayfairDisplaySC')})

# Kürzel, Name, zweite Zeile, Stube, Grund, Schrift, Schriftart, Tür
LAEDEN = [
    ('kiosk', 'ROCKPOOL KIOSK', 'ice cream · cold drinks', 'kiosk', '#1f7f9a', '#ffffff', 'pop', 'l'), ('cafe', 'Gull & Grain', 'espresso · brunch', 'cafe', '#2b2f33', '#f0e6d0', 'play', 'm'),
    ('fisch', 'BLUE SWELL', 'fish & chips', 'cafe', '#f4f1e8', '#1c4f8f', 'deco', 'r'), ('back', 'SALTBUSH BAKERY', 'bread · pies · coffee', 'gebaeck', '#e9d9b8', '#5a3018', 'play', 'l'),
    ('apo', 'HEADLAND CHEMIST', 'prescriptions', 'drogerie', '#ffffff', '#1f7a4a', 'pop', 'm'), ('obst', 'PIPI FRUIT & VEG', 'fresh every day', 'obst', '#2f7a3f', '#ffffff', 'pop', 'r'),
    ('blumen', 'Paper Daisy', 'florist', 'blumen', '#f2e6ea', '#7a2a50', 'play', 'l'), ('friseur', 'CUTTLEFISH', 'barber', 'friseur', '#1c1c20', '#e8e4d8', 'deco', 'm'),
    ('wasch', 'LOW TIDE LAUNDRY', 'wash · dry · iron', 'waesche', '#6fb7c9', '#ffffff', 'pop', 'r'), ('buch', 'Banksia Books', 'new & second-hand', 'buch', '#23382c', '#ecd9a8', 'play', 'l'),
    ('brille', 'CLEARWATER OPTICAL', 'eye tests', 'brille', '#f4f4f0', '#1f3f7a', 'pop', 'm'), ('eisen', 'BOWER HARDWARE', 'keys · paint · tools', 'eisen', '#c0281c', '#ffffff', 'pop', 'r')]
SW_, SH_ = 2.6, .46
HAUS = ['SEASPRAY', 'WAVECREST', 'CORAL COURT', 'THE PINES', 'MIRAMAR', 'KOOKABURRA']
NUMMERN = (4, 9, 15, 22, 27, 38, 51, 64, 83)


def zeile_(B, s, cx, cy, h, farbe, schrift, breite=None, fett=0.):
    jh.Bogen.text(B, s, cx, cy, h / .72, farbe, schrift, fett, breite)


def male(B):
    for i, (k, w, nb, _, gr, fa, sch, _) in enumerate(LAEDEN):
        B.feld('s_' + k, SW_, SH_, gr)
        zeile_(B, w, SW_ / 2, SH_ * .62, SH_ * .46, fa, sch, SW_ * .92)
        zeile_(B, nb, SW_ / 2, SH_ * .20, SH_ * .18, fa, 'pop', SW_ * .8)
    for i, w in enumerate(HAUS):
        B.feld('haus%d' % i, 1.9, .30, '#ffffff')
        zeile_(B, w, .95, .15, .19, '#33383c' if i % 2 else '#5a2a1c', 'deco' if i % 3 else 'play', 1.7)
    for n in NUMMERN:
        B.feld('nr_%d' % n, .24, .18, '#23282c')
        zeile_(B, str(n), .12, .09, .11, '#f4f1e6', 'pop')


K = oh.beginne('australien', a[0], a[1], male, sorted({l[3] for l in LAEDEN}), ('pop', 'deco', 'play'), seite=12.)
druck = oh.druck

# ---------- Materialien ----------
K.eisen('eisen')
K.farbton('dunkel', (.045, .042, .038), rau=.9, schmutz=0, var=.3, dichte=.25)
K.farbton('daemmer', (.10, .095, .085), rau=.9, schmutz=.3, var=.2, dichte=.3)
K.farbton('metall', (.40, .40, .39), rau=.45, schmutz=.5, var=.1)
K.farbton('weiss', (.72, .71, .67), rau=.5, schmutz=.35, var=.05, dichte=.6)
K.farbton('alu', (.10, .105, .11), rau=.4, schmutz=.35, var=.06, dichte=.6)
K.farbton('edelstahl', (.50, .51, .51), rau=.3, schmutz=.4, var=.06, dichte=.5)
K.farbton('klima', (.66, .65, .61), rau=.5, schmutz=.5, var=.06)
K.farbton('luefter', (.07, .075, .08), rau=.5, schmutz=.2, var=.1)
K.farbton('terrakotta', (.42, .13, .06), rau=.75, schmutz=.5, var=.2)
K.farbton('blech', (.55, .55, .52), rau=.5, schmutz=.5, var=.06, dichte=.4)
blattwerk('blatt', (.045, .105, .028))
blattwerk('blatt_h', (.085, .15, .04))
K.farbton('blatt_d', (.012, .025, .010), rau=.8, schmutz=0, var=.2, dichte=.3)
K.glas('glas', vorhang=.55)
K.glas('glas_b', vorhang=.15, farbe=(.030, .045, .052))
K.foto('putz_w', 'Plaster001', 2.2, tint='wand', hell=.84, schmutz=.35, var=.06, streifen=.30, dichte=.45)
K.foto('beton', 'Plaster001', 2.4, hell=.46, schmutz=.5, var=.10, streifen=.4, dichte=.4)
K.foto('stein', 'sandstone_blocks_05', 1.6, hell=.46, farbe=(1.08, .98, .82), schmutz=.5, var=.1, streifen=.2, dichte=.45)
ziegelstein('ziegel_w', (.62, .62, .62), .23, .076, .010, (.52, .49, .45), .18, tint='wand', dichte=.7)
K.lack('holztuer', 'PaintedWood006A', 1.0, tint='akzent', hell=.62)
K.foto('blende', 'Plaster001', 3.0, tint='akzent', hell=.72, relief=.1, schmutz=.4, var=.06, streifen=.25, dichte=.35)


def loch(w, h, y0=0., art='gerade', **kw):
    return bogen(art, -w / 2, w / 2, y0, h, **kw)


def zug(b, pfad, prof, mat):
    """Querschnitt [(Versatz nach außen, y), ...] von unten nach oben entlang eines Grundrisswegs [(x, z), ...], der von links nach rechts vor der Wand läuft"""
    n = len(pfad)
    r = lambda p, q: (lambda d, l: (-d[1] / l, d[0] / l))((q[0] - p[0], q[1] - p[1]), math.hypot(q[0] - p[0], q[1] - p[1]) or 1)
    aus = []
    for i in range(n):
        e = [r(pfad[j], pfad[j + 1]) for j in (i - 1, i) if 0 <= j < n - 1]
        s = (sum(q[0] for q in e), sum(q[1] for q in e))
        k = max(.4, (s[0] * e[0][0] + s[1] * e[0][1]))
        aus.append((s[0] / k, s[1] / k))
    o, t = b._insel(), 0.
    for (d0, y0), (d1, y1) in zip(prof, prof[1:]):
        h, s = math.hypot(d1 - d0, y1 - y0), 0.
        for i in range(n - 1):
            l = math.hypot(pfad[i + 1][0] - pfad[i][0], pfad[i + 1][1] - pfad[i][1])
            p = lambda j, d, y: (pfad[j][0] + aus[j][0] * d, y, pfad[j][1] + aus[j][1] * d)
            b.viereck(p(i, d0, y0), p(i + 1, d0, y0), p(i + 1, d1, y1), p(i, d1, y1), mat, [(o + s, t), (o + s + l, t), (o + s + l, t + h), (o + s, t + h)])
            s += l
        t += h


def rund(bx, t, r, n=4):
    """Balkongrundriss mit runden Ecken"""
    ecke = lambda cx, sx: [(cx + sx * r * math.sin(R(90 * i / n)), t - r + r * math.cos(R(90 * i / n))) for i in range(n + 1)]
    return [(-bx, 0)] + ecke(-bx + r, -1)[::-1] + ecke(bx - r, 1) + [(bx, 0)]


def flach(b, pfad, y, mat, oben):
    p = [(x, y, z) for x, z in pfad]
    Q(b, p if oben else p[::-1], mat)


def facette(b, p, q, h, f, wandm, key):
    """Wandstück von p nach q (Grundriss) mit einem Schiebefenster f = (Breite, Unterkante, Oberkante)"""
    l = math.hypot(q[0] - p[0], q[1] - p[1])
    e, n = ((q[0] - p[0]) / l, (q[1] - p[1]) / l), (-(q[1] - p[1]) / l, (q[0] - p[0]) / l)
    o = lambda u, v, w: (p[0] + e[0] * u + n[0] * w, v, p[1] + e[1] * u + n[1] * w)
    fl = lambda u0, v0, u1, v1, w, m, k: Q(b, [o(u0, v0, w), o(u1, v0, w), o(u1, v1, w), o(u0, v1, w)], m, k)
    w, v0, v1 = f
    u0, u1 = (l - w) / 2, (l + w) / 2
    fl(0, 0, l, v0, 0, wandm, key + 'u')
    fl(0, v1, l, h, 0, wandm, key + 'o')
    fl(0, v0, u0, v1, 0, wandm, key + 'l')
    fl(u1, v0, l, v1, 0, wandm, key + 'r')
    t, d = -.07, .06
    for a_, b_ in ((u0, 1), (u1, -1)):          # Laibung
        Q(b, [o(a_, v0, 0), o(a_, v0, t), o(a_, v1, t), o(a_, v1, 0)][::b_], 'weiss', key + 'lb')
    Q(b, [o(u0, v0, 0), o(u1, v0, 0), o(u1, v0, t), o(u0, v0, t)], 'weiss', key + 'lu')
    Q(b, [o(u0, v1, t), o(u1, v1, t), o(u1, v1, 0), o(u0, v1, 0)], 'weiss', key + 'lo')
    fl(u0, v0, u1, v1, t - .02, 'glas', key + 'g')
    vm = (v0 + v1) / 2
    for r_ in ((u0, v0, u0 + d, v1), (u1 - d, v0, u1, v1), (u0 + d, v0, u1 - d, v0 + d), (u0 + d, v1 - d, u1 - d, v1), (u0 + d, vm - .03, u1 - d, vm + .03)):
        fl(*r_, t, 'weiss', key + 'ra')
    Q(b, [o(u0 - .06, v0, .07), o(u1 + .06, v0, .07), o(u1 + .06, v0, 0), o(u0 - .06, v0, 0)], 'stein', key + 'bo')          # Fensterbank
    fl(u0 - .06, v0 - .07, u1 + .06, v0, .07, 'stein', key + 'bv')
    Q(b, [o(u0 - .06, v0 - .07, 0), o(u1 + .06, v0 - .07, 0), o(u1 + .06, v0 - .07, .07), o(u0 - .06, v0 - .07, .07)], 'stein', key + 'bu')


# ---------- Läden ----------
VOLL = dict(loch=[(-X, 0), (X, 0), (X, HE), (-X, HE)], voll=1, breite=BW, boden=1, bank=0)


def laden(key, wort, stube, tuer, nr, gewicht=1):
    b = K.teil('eg_' + key, 'eg', art='laden', gewicht=gewicht, wort=wort, vorn=1, **VOLL)
    fm = ('weiss', 'alu', 'holztuer')[nr % 3]
    for s in (-1, 1):
        x0, x1 = (XI, X) if s > 0 else (-X, -XI)
        vorn(b, x0, 0, x1, 2.55, 0, 'putz_w', 'pf%d' % s)
        seite(b, XI * s, 0, 2.55, -.30, 0, 'putz_w', -s, 'pfi%d' % s)
    zg, tb = -.18, .95
    t0 = {'l': -XI + .02, 'm': -tb / 2, 'r': XI - .02 - tb}[tuer]
    t1 = t0 + tb
    vorn(b, -XI, .0, XI, 2.55, zg - .10, stubenglas(stube, 0., .0, mass=1.12), 'stube_%s_%d' % (stube, nr))
    for u, v in ((-XI, t0), (t1, XI)):          # Brüstung mit Fliesen, darüber Scheibe
        if v - u > .1:
            qk(b, u, 0, zg - .02, v, .55, zg + .06, 'blende', 'hulr', 'brust%d' % (v - u > 1.2))
            qk(b, u, .55, zg - .02, v, .61, zg + .09, fm, 'hlr', 'brustk')
            for x in ([u, v - .05] if v - u < 1.3 else [u, (u + v) / 2 - .025, v - .05]):
                qk(b, x, .61, zg, x + .05, 2.55, zg + .05, fm, 'hou', 'pfosten%s' % fm)
    rahmen(b, t0, .03, t1, 2.12, zg - .03, zg + .02, .07, fm, key='tfl' + fm)
    qk(b, t0, 2.12, zg, t1, 2.19, zg + .05, fm, 'hlr', 'kaempfer' + fm)
    b.stab((t1 - .14, .85, zg + .07), (t1 - .14, 1.35, zg + .07), .025, 'edelstahl')
    liegt(b, -XI, XI, .012, zg - .10, 0, 'beton', 1, 'schwelle')
    qk(b, -XI, 2.49, zg, XI, 2.55, zg + .05, fm, 'hlr', 'oben' + fm)
    liegt(b, -XI, XI, 2.55, zg - .10, 0, 'putz_w', -1, 'sturzu')
    vorn(b, -X, 2.55, X, HE, 0, 'putz_w', 'sturz')
    schildkasten(b, 's_' + key, -SW_ / 2, 2.60, SW_ / 2, 2.60 + SH_, .0, .07 + .006 * (nr % 3), dichte=1.05)
    return b


for nr, (key, wort, _, stube, _, _, _, tuer) in enumerate(LAEDEN):
    laden(key, wort, stube, tuer, nr)
ALLE = ['eg_' + l[0] for l in LAEDEN]

# ---------- Haustüren ----------
for i in range(3):          # Deco: abgetreppte Laibung, Glastür mit Holzrahmen, rundes Vordach, Hausname
    W, H = 1.30, 2.25
    LO = loch(W, H)
    b = K.teil('eg_tuer_deco' + ('', '_b', '_c')[i], 'eg', art='tuer', loch=LO, sitz=.12, gewicht=1.4, boden=1, breit=1, bank=0, wort=HAUS[i])
    b.laibung(LO, .45, 'putz_w', unten=False)
    liegt(b, -W / 2, W / 2, .003, -.45, 0, 'terrakotta', 1, 'tboden')
    for q, (e, z) in enumerate(((.30, .05), (.18, .10))):
        for s in (-1, 1):
            b.quader(min(s * W / 2, s * (W / 2 + e)), 0, 0, max(s * W / 2, s * (W / 2 + e)), H + e, z, 'putz_w', ohne='hu')
        b.quader(-W / 2, H, 0, W / 2, H + e, z, 'putz_w', ohne='hlr')
    vorn(b, -W / 2, 0, W / 2, H, -.43, 'glas_b', 'htglas')
    for x in (-W / 2, -.05, W / 2 - .10):
        b.quader(x, 0, -.43, x + .10, H, -.38, 'holztuer', ohne='hou')
    for y, t in ((0, .32), (1.02, .07), (H - .10, .10)):
        b.quader(-W / 2 + .10, y, -.43, W / 2 - .10, y + t, -.385, 'holztuer', ohne='hlr')
    zug(b, rund(1.12, .95, .40), [(0, H + .34), (.0, H + .40), (.03, H + .40), (.03, H + .46), (0, H + .46), (0, H + .54)], 'putz_w')
    flach(b, rund(1.12, .95, .40), H + .34, 'putz_w', False)
    flach(b, rund(1.12, .95, .40), H + .54, 'beton', True)
    vorn(b, -.62, H + .02, .62, H + .02 + .196, .104, druck('haus%d' % i, 'x', -.62, .62, H + .02, H + .216, rau=.6, dichte=1.1), 'hname%d' % i)
    b.quader(-W / 2 - .2, -.15, -.2, W / 2 + .2, 0, .45, 'stein', ohne='hu')
for i in range(2):          # Federation: Ziegelbogen, Holztür mit Bleiglas
    W = 1.35
    LO = loch(W, 2.15)
    b = K.teil('eg_tuer_fed' + ('', '_b')[i], 'eg', art='tuer', loch=LO, sitz=.18, gewicht=1.6, boden=1, breit=1, bank=0, **({'waende': ['ziegel', 'ziegel_d']} if not i else {}))
    m = 'putz_w' if i else 'ziegel_w'
    b.laibung(LO, .30, m, unten=False)
    for s in (-1, 1):
        b.quader(s * (W / 2 + .14) - .14, 0, 0, s * (W / 2 + .14) + .14, 2.15, .06, m, ohne='hu')
    b.quader(-W / 2 - .28, 2.15, 0, W / 2 + .28, 2.42, .06, 'putz_w', ohne='h')
    vorn(b, -W / 2, 0, W / 2, 2.15, -.28, 'holztuer', 'fedtuer')
    for x in (-W / 2 + .01, -W / 2 + .24, W / 2 - .29, W / 2 - .06):
        b.quader(x, 0, -.28, x + .05, 2.15, -.235, 'weiss', ohne='hou')
    b.quader(-.38, 1.25, -.28, .38, 1.85, -.262, 'weiss', ohne='h')
    vorn(b, -.32, 1.31, .32, 1.79, -.258, 'glas_b', 'blei')
    for s in (-1, 1):
        vorn(b, min(s * .44, s * .615), .9, max(s * .44, s * .615), 2.05, -.262, 'glas_b', 'seitlicht')
    for y in (.25, .72):
        rahmen(b, -.34, y, .34, y + .38, -.28, -.262, .03, 'holztuer', key='fuell')
    b.quader(-W / 2 - .3, -.18, -.2, W / 2 + .3, 0, .55, 'stein', ohne='hu')
    b.quader(-W / 2 - .55, 2.62, 0, W / 2 + .55, 2.70, .9, 'weiss', ohne='h')          # Vordach auf Konsolen
    for s in (-1, 1):
        b.quader(s * (W / 2 + .35) - .04, 2.30, 0, s * (W / 2 + .35) + .04, 2.62, .10, 'weiss', ohne='ho')
        b.quader(s * (W / 2 + .35) - .04, 2.52, .10, s * (W / 2 + .35) + .04, 2.62, .8, 'weiss', ohne='ho')
b = K.teil('eg_garage', 'eg', art='tor', loch=loch(2.5, 2.2), sitz=.04, gewicht=.8, boden=1, bank=0, vorn=1)
b.laibung(loch(2.5, 2.2), .22, 'putz_w', unten=False)
vorn(b, -1.25, 0, 1.25, 2.2, -.20, 'blech', 'gar')
for y in (.52, 1.08, 1.64):
    b.quader(-1.25, y, -.20, 1.25, y + .03, -.185, 'metall', ohne='hlr')
b.quader(-1.35, 2.2, 0, 1.35, 2.42, .05, 'putz_w', ohne='h')


# ---------- Fenster ----------
def fenster(name, rolle, W, H, sitz, gewicht, nx=2, glas='glas', m='weiss', bank_='putz_w', quer=1, **meta):
    LO = loch(W, H)
    b = K.teil(name, rolle, loch=LO, sitz=sitz, gewicht=gewicht, **meta)
    b.laibung(LO, .10, 'putz_w', unten=False)
    b.quader(-W / 2 - .08, -.09, -.10, W / 2 + .08, 0, .08, bank_, ohne='h')
    b.fenster(LO, .06, m, glas, nx=nx, ny=1, rb=.05)
    for q in range(quer):          # Schiebeflügel: Querholz in der Mitte
        y = H * (q + 1) / (quer + 1)
        b.quader(-W / 2, y - .03, -.09, W / 2, y + .03, -.045, m, ohne='hlr')
    return b


ZI = {'waende': ['ziegel', 'ziegel_d']}
fenster('eg_fenster', 'eg', 1.60, 1.50, .85, 2, art='fenster', bank_='stein')
fenster('eg_fenster_k', 'eg', .80, 1.10, 1.20, 1, nx=1, art='fenster', bank_='stein')
fenster('eg_fenster_d', 'eg', 2.20, 1.50, .85, 1.4, nx=3, art='fenster', quer=2)
fenster('og_schieb', 'og', 1.60, 1.50, .85, 3, familie='schieb', bank_='stein')
fenster('og_schieb_b', 'og', 1.60, 1.50, .85, 1.5, glas='glas_b', familie='schieb', bank_='stein')
fenster('og_schieb_k', 'og', .80, 1.10, 1.20, 1.2, nx=1, familie='schieb', bank_='stein')
b = fenster('og_erkerlos', 'og', 2.20, 1.55, .80, 1.6, nx=3, familie='schieb', bank_='stein')          # breites Wohnzimmerfenster mit Oberlichtern
b.quader(-1.1, 1.10, -.09, 1.1, 1.15, -.04, 'weiss', ohne='hlr')
fenster('og_deco', 'og', 1.90, 1.45, .85, 3, nx=3, quer=3, familie='deco')          # Stahlfenster mit liegenden Scheiben
b = fenster('og_deco_g', 'og', 1.90, 1.45, .85, 1.2, nx=3, glas='glas_b', quer=1, familie='deco')
b.quader(-1.15, 1.56, 0, 1.15, 1.64, .45, 'putz_w', ohne='h')          # Sonnenblende
LO = [(.42 * math.cos(R(t)), .42 + .42 * math.sin(R(t))) for t in range(0, 360, 24)]
b = K.teil('og_bullauge', 'og', loch=LO, sitz=1.15, gewicht=.5, familie='deco')
b.zug([(.10, 0), (.10, .05), (0, .05), (0, -.12)], LO, 'putz_w')
b.scheibe(LO, -.08, 'glas_b')
b.quader(-.42, .40, -.08, .42, .44, -.05, 'weiss', ohne='hlr')
b.quader(-.02, 0, -.08, .02, .84, -.05, 'weiss', ohne='hou')


def tuerglas(b, W, H, nx=3, m='weiss'):
    LO = loch(W, H)
    b.laibung(LO, .12, 'putz_w', unten=False)
    b.fenster(LO, .08, m, 'glas', nx=nx, ny=1, rb=.06)
    b.quader(-W / 2, 2.0, -.11, W / 2, 2.05, -.06, m, ohne='hlr')


for i in range(2):          # Balkon mit runden Ecken und drei Zierstreifen
    b = K.teil('og_balkon_rund' + ('', '_b')[i], 'og', art='balkontuer', loch=loch(2.0, 2.3), sitz=.10, gewicht=2.4, familie=('deco', 'schieb')[i], bank=0, passhoehe=2.4, korb=[-1.36, -.24, 1.36, .92, 1.15])
    tuerglas(b, 2.0, 2.3)
    P = rund(1.30, 1.12, .42 if not i else .10, 4 if not i else 1)
    m = 'putz_w' if not i else 'ziegel_w'
    st = [(.0, -.26), (.0, .22), (.035, .22), (.035, .30), (0, .30), (0, .42), (.035, .42), (.035, .50), (0, .50), (0, .62), (.035, .62), (.035, .70), (0, .70), (0, .86), (.03, .86), (.03, .92), (-.10, .92)] if not i else [(0, -.26), (0, .84), (.04, .84), (.04, .92), (-.12, .92)]
    zug(b, P, st, m)
    zug(b, [(x * .925, z * .92) for x, z in P][::-1], [(0, -.08), (0, .92)], 'putz_w')
    flach(b, P, -.26, 'putz_w', False)
    flach(b, [(x * .925, z * .92) for x, z in P], -.08, 'beton', True)
b = K.teil('og_balkon_holz', 'og', art='balkontuer', loch=loch(1.8, 2.3), sitz=.10, gewicht=1.8, familie='schieb', bank=0, passhoehe=2.4, korb=[-1.32, -.2, 1.32, 1.0, 1.2])          # Balkon mit weißem Holzgeländer und Pfosten
tuerglas(b, 1.8, 2.3, 2)
b.quader(-1.32, -.22, 0, 1.32, -.06, 1.2, 'weiss', ohne='h')
for s in (-1, 1):
    b.quader(s * 1.26 - .05, -.06, 1.08, s * 1.26 + .05, 2.62, 1.18, 'weiss', ohne='uo')
    b.quader(s * 1.26 - .03, .92, 0, s * 1.26 + .03, 1.0, 1.08, 'weiss', ohne='h')
    for q in range(4):
        z = .16 + q * .25
        seitstab(b, s * 1.26, -.06, .92, z, .035, 'weiss')
b.quader(-1.21, .92, 1.10, 1.21, 1.0, 1.17, 'weiss', ohne='lr')
for q in range(13):
    b.stab((-1.12 + q * 2.24 / 12, -.06, 1.135), (-1.12 + q * 2.24 / 12, .92, 1.135), .035, 'weiss')
b.quader(-1.38, 2.62, 0, 1.38, 2.70, 1.25, 'weiss', ohne='h')
b = K.teil('og_balkon_glas', 'og', art='balkontuer', loch=loch(2.3, 2.3), sitz=.10, gewicht=1.4, familie='deco', bank=0, passhoehe=2.4, korb=[-1.36, -.2, 1.36, 1.0, 1.25])          # erneuerter Balkon mit Glasbrüstung
tuerglas(b, 2.3, 2.3, 3, 'alu')
b.quader(-1.36, -.24, 0, 1.36, -.06, 1.25, 'putz_w', ohne='h')
K.farbton('brglas', (.20, .30, .32), rau=.12, schmutz=.2, var=.05, dichte=.4)
b.quader(-1.32, -.02, 1.19, 1.32, .96, 1.205, 'brglas', ohne='uo')
for s in (-1, 1):
    b.quader(s * 1.31 - .008, -.02, .05, s * 1.31 + .008, .96, 1.19, 'brglas', ohne='uo')
b.quader(-1.34, .96, 1.17, 1.34, 1.0, 1.225, 'edelstahl', ohne='')

# ---------- Vorbau über alle Geschosse, drei Seiten mit Schiebefenstern ----------
VP = [(-1.42, 0), (-.92, .72), (.92, .72), (1.42, 0)]
for art, h in (('eg', HE), ('og', OG)):
    for m, w_ in (('ziegel_w', ['ziegel', 'ziegel_d']), ('putz_w', ['putz'])):
        b = K.teil('erker_%s_%s' % (art, m[:-2]), 'erker', art=art, breite=BW, loch=[(-X, 0), (X, 0), (X, h), (-X, h)], waende=w_)
        for i in range(3):
            facette(b, VP[i], VP[i + 1], h, ((.52, .85, 2.35), (1.42, .85, 2.35), (.52, .85, 2.35))[i], m, 'fac%s%d%s' % (art, i % 2, m))
        for s in (-1, 1):          # Rest der Wand neben dem Vorbau
            x0, x1 = (1.42, X) if s > 0 else (-X, -1.42)
            vorn(b, x0, 0, x1, h, 0, m, 'fwand')
        for s in (-1, 1):          # senkrechte Ziegelrippen an den Kanten
            x = s * .92
            b.quader(x - .06, 0, .70, x + .06, h, .79, m, ohne='uoh')
        if art == 'eg':
            zug(b, VP, [(.05, 0), (.05, .5), (0, .53)], 'stein')
b = K.teil('erkerdach', 'erkerdach', breite=BW)
zug(b, VP, [(0, 0), (.10, .0), (.10, .14), (.04, .14), (.04, .20)], 'putz_w')
p = [(x * 1.03, .20, z * 1.05) for x, z in VP]
Q(b, p, 'beton')

# ---------- Veranda und Vordächer ----------
b = K.teil('lauf_veranda', 'lauf', breite=2.4, ebene=[1], anteil=.95, vorn=1, boden=1, gruppe='vor', korb=[0, -.32, 2.4, .1, 2.0], kernton='#a4553a', ecke=0, bank=0)          # Pultdach aus Blech auf weißen Pfosten
Q(b, [(0, -.12, 2.0), (2.4, -.12, 2.0), (2.4, .32, 0), (0, .32, 0)], 'terrakotta')
Q(b, [(0, .24, 0), (2.4, .24, 0), (2.4, -.20, 2.0), (0, -.20, 2.0)], 'weiss')
b.quader(0, -.34, 1.86, 2.4, -.16, 1.98, 'weiss', ohne='lr')
b.quader(1.14, -3.2, 1.86, 1.26, -.34, 1.98, 'weiss', ohne='uo')
for s in (-1, 1):
    Q(b, [(1.2 + s * .06, -.34, 1.95), (1.2 + s * .5, -.34, 1.95), (1.2 + s * .06, -.75, 1.95)][::-s], 'weiss', 'zwickel%d' % s)
b.quader(0, -2.35, 1.90, 2.4, -2.28, 1.95, 'weiss', ohne='lr')
for q in range(9):
    b.quader(.10 + q * .27, -3.05, 1.905, .145 + q * .27, -2.35, 1.945, 'weiss', ohne='ouh')
b.quader(0, -3.2, 0, 2.4, -3.08, 2.0, 'stein', ohne='uhlr')
b = K.teil('lauf_vordach', 'lauf', breite=3.0, ebene=[1], anteil=1, vorn=1, gruppe='vor', korb=[0, -.36, 3.0, .04, 2.5], kernton='#d8d4ca', ecke=0, fern=1)          # Vordach über dem Gehweg, an Zugstangen aufgehängt
liegt(b, 0, 3.0, .0, 0, 2.5, 'blech', 1, 'vdo')
liegt(b, 0, 3.0, -.10, 0, 2.5, 'weiss', -1, 'vdu')
vorn(b, 0, -.38, 3.0, .04, 2.5, 'blende', 'vdv')
Q(b, [(3.0, -.38, 2.46), (0, -.38, 2.46), (0, -.10, 2.46), (3.0, -.10, 2.46)], 'weiss', 'vdh')
liegt(b, 0, 3.0, -.38, 2.46, 2.5, 'weiss', -1, 'vdk')
liegt(b, 0, 3.0, .04, 2.40, 2.5, 'metall', 1, 'vdr')
duennstab(b, (1.5, .02, 2.2), (1.5, 1.9, .02), .035, 'eisen')
b.quader(1.4, 1.82, 0, 1.6, 1.98, .04, 'eisen', ohne='h')

# ---------- Bogenhalle des Pavillons ----------
LB = bogen('rund', -X + .22, X - .22, 0, 2.35)
b = K.teil('arkade', 'arkade', breite=BW, loch=LB, gewicht=1, boden=1, voll=1)
HA = 4.0
ob = [q for q in LB if q[1] >= 2.3]
ob = sorted(ob, key=lambda q: q[0])
for (xa, ya), (xb, yb) in zip(ob, ob[1:]):          # Wand über dem Bogen und Untersicht
    Q(b, [(xa, ya, 0), (xb, yb, 0), (xb, HA, 0), (xa, HA, 0)], 'putz_w')
    Q(b, [(xa, ya, -.40), (xb, yb, -.40), (xb, yb, 0), (xa, ya, 0)], 'putz_w')
for s in (-1, 1):
    x0, x1 = (X - .22, X) if s > 0 else (-X, -X + .22)
    vorn(b, x0, 2.35, x1, HA, 0, 'putz_w', 'arkw')
    b.quader(x0, 2.18, -.42, x1, 2.35, .04, 'putz_w')
    b.quader(x0, 0, -.40, x1, .14, .03, 'putz_w', ohne='u')
    cx = s * (X - .001)
    n = 8          # halbe Säule: die andere Hälfte steht im Nachbarfeld
    for q in range(n):
        t0, t1 = R(-90 + 180 * q / n), R(-90 + 180 * (q + 1) / n)
        p = lambda t, y, r_: (cx - s * r_ * math.cos(t), y, -.19 + r_ * math.sin(t) * -s * -1)
        f = [p(t0, .14, .17), p(t1, .14, .17), p(t1, 2.18, .145), p(t0, 2.18, .145)]
        Q(b, f if s < 0 else f[::-1], 'putz_w')
b.quader(-X, 3.05, 0, X, 3.12, .04, 'putz_w', ohne='hlr')
b = K.teil('eg_halle', 'eg', art='tuer', loch=loch(1.7, 2.4), sitz=.03, gewicht=2, boden=1, bank=0)          # dunkelblaue Fenstertüren in der Halle
b.laibung(loch(1.7, 2.4), .14, 'putz_w', unten=False)
b.fenster(loch(1.7, 2.4), .10, 'holztuer', 'glas_b', nx=2, ny=5, rb=.08, sb=.03)
b.quader(-.78, 0, -.13, .78, .42, -.09, 'holztuer', ohne='hu')
b = fenster('eg_halle_f', 'eg', 1.5, 1.3, 1.0, 1.2, nx=3, m='holztuer', glas='glas_b', quer=2, art='fenster')

# ---------- Krone, Gesimse, Sockel ----------
for i in range(2):          # gestufte Blende mit Hausnamen
    b = K.teil('krone_deco' + ('', '_b')[i], 'krone', breite=5.0, nur='flach')          # Bondi: beginnt bei x = 0 wie alle Kronen, sonst ragt sie halb über die Hausecke; nur in der Breite gestreckt
    m = 'putz_w'
    for x0, x1, h in ((-2.5, -1.5, .45), (-1.5, 1.5, .95), (1.5, 2.5, .45)):
        b.quader(x0 + 2.5, 0, -.18, x1 + 2.5, h, .05, m, ohne='u')
    for q in range(3 if i else 5):
        x = 2.5 + (q - (1 if i else 2)) * (.9 if i else .22)
        if i:
            b.quader(x - .05, .0, .05, x + .05, 1.25, .12, m, ohne='uh')
        else:
            b.quader(x - .05, .52, .05, x + .05, 1.15, .11, m, ohne='h')
    if not i:
        vorn(b, 1.55, .12, 3.45, .42, .054, druck('haus3', 'x', 1.55, 3.45, .12, .42, rau=.7, dichte=.8), 'kname')
b = K.teil('sims', 'sims', breite=2.0)
b.profil([(0, -.52), (.04, -.52), (.04, -.46), (0, -.46), (0, -.32), (.04, -.32), (.04, -.26), (0, -.26), (0, -.10), (.08, -.10), (.08, .02), (0, .02)], 0, 2.0, 'putz_w')
b = K.teil('sims_traufe', 'sims', breite=2.0, traufe=1)
b.profil([(0, -.16), (.05, -.16), (.05, -.02), (0, -.02)], 0, 2.0, 'weiss')
b = K.teil('band', 'band', breite=2.0)
b.profil([(0, -.14), (.04, -.14), (.04, -.06), (0, -.06), (0, .02), (.04, .02), (.04, .10), (0, .10)], 0, 2.0, 'putz_w')
b = K.teil('sockel', 'sockel', breite=2.0, boden=1)
b.profil([(.05, 0), (.05, .58), (0, .60)], 0, 2.0, 'stein')

# ---------- Anbauten ----------
for n in NUMMERN:
    b = K.teil('anbau_schild_nr_%d' % n, 'anbau', platz='mitte', an=['tuer'], hoehe=1.7, anteil=.5, einmal=1, vorn=1, beiLaden=0, wort=0)
    vorn(b, -1.30, 0, -1.06, .18, .015, druck('nr_%d' % n, 'x', -1.30, -1.06, 0, .18, rau=.4, schmutz=.2, dichte=1.3))
    b.quader(-1.30, 0, 0, -1.06, .18, .0148, 'metall', ohne='hv')
b = K.teil('anbau_klima', 'anbau', platz='fenster', hoehe=-.85, anteil=.14, geschosse='og')
klima(b, .10, 0)
b = K.teil('anbau_rohr', 'anbau', platz='rand', dehnen=1, anteil=.7)
b.stab((0, 0, .08), (0, 6., .08), .09, 'weiss')
for y in (.6, 2.4, 4.2, 5.8):
    b.quader(-.06, y, 0, .06, y + .05, .14, 'weiss', ohne='h')
for i in range(2):          # Sträucher im Vorgarten
    b = K.teil('anbau_strauch' + ('', '_b')[i], 'anbau', platz='mitte', an=['fenster'], hoehe=0, anteil=(.34, .26)[i], vorn=1)
    for q, x in enumerate((-.75, .05, .80) if i else (-.45, .50)):
        strauch(b, x, (.38, .46, .34)[q], .55, (.36, .42, .32)[q], 30, 'blatt' if (q + i) % 2 else 'blatt_h', 7 * i + q, 1.05)
b = K.teil('anbau_briefkasten', 'anbau', platz='grenze', hoehe=.75, anteil=.12, geschosse='eg', einmal=1, vorn=1)          # Briefkastenanlage
for q in range(4):
    for r_ in range(2):
        b.quader(-.42 + q * .21, r_ * .19, 0, -.42 + q * .21 + .19, r_ * .19 + .17, .22, 'metall', ohne='h')

# ---------- Dach ----------
b = K.teil('dach_kamin', 'dach', art='kamin', nur='schraeg', gewicht=1, kern=[[-.42, -1.2], [.42, -1.2], [.42, 1.35], [-.42, 1.35]], kernton='#a4553a')
K.farbton('kaminziegel', (.34, .10, .05), rau=.9, schmutz=.5, var=.25, dichte=.4)
b.quader(-.40, -1.2, -.28, .40, 1.05, .28, 'kaminziegel', ohne='uo')
b.quader(-.46, 1.05, -.34, .46, 1.20, .34, 'beton')
for x in (-.18, .18):
    b.dreh([(.11, 0), (.10, .30), (.13, .33), (.13, .38), (.08, .38), (.08, .10), (0, .10)], x, 0, 8, 'terrakotta', y0=1.20)
b = K.teil('dach_solar', 'dach', art='liegend', neigung=26, nur='schraeg', gewicht=.5)
K.farbton('solar', (.012, .018, .045), rau=.2, schmutz=.15, var=.1, dichte=.4)
for q in range(3):
    b.quader(-1.55 + q * 1.04, .06, -.85, -1.55 + q * 1.04 + 1.0, .10, .85, 'solar')
b = K.teil('dach_aufgang', 'dach', art='aufgang', nur='flach', gewicht=.7)
b.quader(-1.3, 0, -1.2, 1.3, 2.3, 1.2, 'putz_w', ohne='uo')
b.quader(-1.42, 2.3, -1.32, 1.42, 2.44, 1.32, 'beton')
b.quader(-.9, 0, 1.2, 0, 2.0, 1.23, 'metall', ohne='hu')
b = K.teil('dach_klima', 'dach', art='klima', nur='flach', gewicht=1.4)
for q in range(2):
    b.quader(-.95 + q * 1.0, .10, -.18, -.95 + q * 1.0 + .85, .82, .18, 'klima')
    b.dreh([(0, 0), (.24, 0), (.24, .012), (0, .012)], -.95 + q + .32, .20, 12, 'luefter', y0=.45)
b = K.teil('dach_antenne', 'dach', art='antenne', gewicht=.6, kern=0)
b.stab((0, -.6, 0), (0, 2.2, 0), .035, 'metall')
for i in range(6):
    b.stab((-.30 + .025 * i, 2.1, -.4 + i * .15), (.30 - .025 * i, 2.1, -.4 + i * .15), .012, 'metall')
b.stab((0, 2.1, -.45), (0, 2.1, .4), .018, 'metall')

# ---------- Flächen und Regeln ----------
ziegelkachel('ziegel', 'australien_ziegel', 1.84, 8, 24, (.62, .62, .62), (.46, .44, .40), .010, .20, glatt=.84, wolke=.08, relief=.6, streu_ton=(.20, (.44, .40, .42)))
fotokachel('putz', 'australien_putz', 'plastered_wall', 2.6, hell=.80, grau=.8, relief=.6)
fotokachel('stein', 'australien_stein', 'sandstone_blocks_05', 2.4, hell=.50, farbe=(1.06, .98, .84))
fotokachel('dach', 'australien_dach', 'clay_roof_tiles_03', 2.6, hell=.24, farbe=(1.12, .92, .86), orm=True)
fotokachel('flach', 'australien_flach', 'clean_asphalt', 4.0, hell=.58, grau=1.)
CREME = ['#f4efe0', '#f8f6f0', '#ece2c8', '#f0e6d2', '#e8ddc6', '#f6f2e6', '#dfe4e2', '#ecd9c4']
ORANGE, LEBER = ['#d09880', '#c88c70', '#dcb08e', '#c4836a'], ['#a8826f', '#987261', '#b8937c', '#8c6a5c']
AKZ = ['#27364a', '#254a40', '#5a2a22', '#3a3a3c', '#2f6a7a', '#6a4a2c']
sauber = {'abplatzen': 0, 'feucht': .2, 'algen': .02, 'flecken': .10, 'laufspuren': .35}
W_putz = {'name': 'putz', 'kachel': 'putz', **sauber, 'gewicht': 3, 'farben': CREME}
W_zie = {'name': 'ziegel', 'kachel': 'ziegel', **sauber, 'gewicht': 1.6, 'farben': ORANGE, 'familien': ['schieb']}
W_zied = {'name': 'ziegel_d', 'kachel': 'ziegel', **sauber, 'gewicht': 1.2, 'farben': LEBER, 'familien': ['schieb']}
GEMEIN = {'edel': 0, 'dg': 0, 'balkon': 0, 'glas': {'spiegel': .3}, 'hof': {'fenster': .7}, 'brandwand': {'farbe': '#cfc8ba', 'art': 'putz'}}
FLACHD = {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'flach', 'kamine': 1.4, 'attika': .8, 'rand': '#e8e2d4', 'farbe': '#c9c6be', 'farben': ['#c9c6be', '#b4b2ac', '#d6d2c8']}
ZIEGELD = {'form': 'walm', 'formen': [['walm', 5], ['sattel', .5], ['giebel', .5]], 'neigung': 22, 'ueberstand': .55, 'ortgang': .35, 'giebelfenster': .5, 'kachel': 'dach', 'farbe': '#ffffff', 'farben': ['#ffffff', '#f2dcd0', '#e4c8bc', '#fff0e4', '#d8bcb0'], 'rand': '#e8e4da', 'unten': '#d8d2c6', 'rinne': '#e4e0d6', 'flecken': .12, 'flechten': .03, 'kamine': 1.1}
FE = {'feld': [2.7, 3.4], 'geschoss': OG, 'erdgeschoss': HE, 'rand': .4}
R_DECO = {**FE, 'wand': W_putz, 'waende': [{**W_zie, 'gewicht': .8}, {**W_zied, 'gewicht': .4}], 'farben': {'wand': CREME, 'akzent': AKZ}, 'dach': FLACHD, 'haus': {'breite': [11, 17], 'traufsprung': 1.2}, 'symmetrie': .6, 'band': .5, 'krone': .6,
          'tueren': {'abstand': 15, 'mitte': .7, 'wand': 3.4}, 'erker': {'anteil': .3, 'von': 0, 'bis': 9, 'spalte': 'seite'}, **GEMEIN}
R_FED = {**FE, 'wand': {**W_zie, 'gewicht': 1.6}, 'waende': [{**W_zied, 'gewicht': 1.2}, {**W_putz, 'gewicht': 3.4}], 'farben': {'wand': ORANGE, 'akzent': AKZ}, 'dach': ZIEGELD, 'haus': {'breite': [11, 18], 'traufsprung': .9}, 'symmetrie': .5, 'band': .3, 'krone': 0,
         'tueren': {'abstand': 15, 'mitte': .6, 'wand': 3.4}, 'erker': {'anteil': .45, 'von': 0, 'bis': 9, 'spalte': 'seite'}, **GEMEIN}
R_HAUS = {**R_FED, 'erdgeschoss': 3.2, 'dach': {**ZIEGELD, 'neigung': 24, 'formen': [['walm', 5], ['giebel', .7], ['sattel', .3]]}, 'balkon': .6, 'balkonGeschosse': [1], 'haus': {'breite': [9, 14], 'traufsprung': .5}, 'erker': {'anteil': .35, 'von': 0, 'bis': 1, 'spalte': 'seite'}, 'band': 0, 'tueren': {'abstand': 13, 'mitte': .4, 'wand': 3.2}}
R_LADEN = {**FE, 'erdgeschoss': 3.6, 'rand': .15, 'wand': W_putz, 'waende': [{**W_zied, 'gewicht': .8}, {**W_zie, 'gewicht': .6}], 'farben': {'wand': CREME, 'akzent': AKZ}, 'dach': {**FLACHD, 'attika': 1.1}, 'haus': {'breite': [6, 9.5], 'traufsprung': 1.0}, 'symmetrie': .7, 'band': 0, 'krone': .7,
           'tueren': {'abstand': 26, 'mitte': 0, 'wand': 3.2, 'anteil': .35}, 'doppel': 0, **GEMEIN}
R_PAV = {'feld': [2.8, 3.4], 'geschoss': 3.2, 'erdgeschoss': 4.0, 'rand': .3, 'wand': {**W_putz, 'farben': ['#f8f6f0', '#f4efe0', '#f6f2e6']}, 'waende': [], 'farben': {'wand': ['#f8f6f0', '#f4efe0', '#f6f2e6'], 'akzent': ['#1f2f4a', '#254a5a']}, 'dach': {**ZIEGELD, 'formen': [['walm', 1]], 'neigung': 20, 'ueberstand': .4, 'kamine': 0},
         'haus': {'breite': [30, 60], 'traufsprung': 0}, 'symmetrie': .8, 'band': 0, 'krone': 0, 'arkade': {'anteil': 1, 'tiefe': 2.4, 'rundum': 1}, 'tueren': {'abstand': 9, 'mitte': .8, 'wand': 3}, **GEMEIN}
# Bondi: Balkone stehen übereinander in einer Achse statt verstreut
R_FED.update(balkon=.85, balkonGeschosse=[1, 2, 3, 4]); R_DECO.update(balkon=.8, balkonGeschosse=[1, 2, 3, 4, 5, 6]); R_HAUS.update(balkon=.6)
SAEULE = {'balkon': 1}
K.regeln = R_DECO
kw = dict(wand=L_('#f4efe0'), akzent=L_(AKZ[0]), feld=BW, eg=HE, og=OG)
schluss(AKZ, [
    ([['eg_tuer_deco', 'eg_fenster_d', 'erker_eg_putz', 'eg_garage', 'eg_fenster', 'eg_tuer_deco_b'], ['og_deco', 'og_balkon_rund', 'erker_og_putz', 'og_balkon_glas', 'og_bullauge', 'og_deco_g'], ['og_balkon_rund', 'og_deco', 'erker_og_putz', 'og_deco_g', 'og_balkon_rund', 'og_deco']], {**kw, 'hoehe': 900, 'blick': .2}),
    ([['eg_tuer_fed', 'eg_fenster', 'erker_eg_ziegel', 'eg_fenster_k', 'eg_tuer_fed_b'], ['og_schieb', 'og_erkerlos', 'erker_og_ziegel', 'og_balkon_holz', 'og_balkon_rund_b'], ['og_balkon_holz', 'og_schieb_b', 'erker_og_ziegel', 'og_schieb', 'og_schieb_k']], {**kw, 'wand': L_('#c8694a'), 'hoehe': 900, 'blick': .2}),
    ([ALLE[:6]], {**kw, 'hoehe': 460}), ([ALLE[6:]], {**kw, 'hoehe': 460}),
    ([['eg_halle', 'eg_halle_f', 'eg_halle'], ['arkade', 'arkade', 'arkade']], {**kw, 'eg': 3.4, 'og': 4.0})], PNG, grund=.74)
if os.environ.get('OSTASIEN_ROH'):
    sys.exit()

# ---------- Fünf Spielarten aus einem Backgang ----------
pj = os.path.join(a[1], 'australien.json')
txt = open(pj, encoding='utf-8').read().replace('ostasien_australien_', 'australien_k_').replace('"../', '"')
for f in os.listdir(a[1]):
    if f.startswith('ostasien_australien_'):
        os.replace(os.path.join(a[1], f), os.path.join(a[1], f.replace('ostasien_australien_', 'australien_k_')))
js = json.loads(txt)
NR = {'anbau_schild_nr_%d' % n for n in NUMMERN}
BASIS = NR | {'sockel', 'anbau_rohr', 'anbau_klima', 'dach_antenne', 'eg_fenster', 'eg_fenster_k'}
SCH = {'og_schieb', 'og_schieb_b', 'og_schieb_k', 'og_erkerlos', 'og_balkon_rund_b', 'og_balkon_holz'}
DEC = {'og_deco', 'og_deco_g', 'og_bullauge', 'og_balkon_rund', 'og_balkon_glas'}
ERK = {'erker_eg_ziegel', 'erker_og_ziegel', 'erker_eg_putz', 'erker_og_putz', 'erkerdach'}
TD, TF = {'eg_tuer_deco', 'eg_tuer_deco_b', 'eg_tuer_deco_c'}, {'eg_tuer_fed', 'eg_tuer_fed_b'}
FD = {'dach_aufgang', 'dach_klima'}
SATZ = {'australien_deco': (R_DECO, BASIS | (SCH - {'og_balkon_rund_b', 'og_balkon_holz'}) | DEC | ERK | TD | FD | {'eg_fenster_d', 'eg_garage', 'krone_deco_b', 'sims', 'band', 'anbau_briefkasten'}, {'og_balkon_rund': SAEULE, 'og_balkon_glas': {'gewicht': .4}}),
        'australien_fed': (R_FED, BASIS | (SCH - {'og_balkon_holz'}) | ERK | TF | {'eg_garage', 'sims_traufe', 'sims', 'band', 'anbau_briefkasten', 'dach_kamin', 'dach_solar'}, {'sims': {'nur': 'giebel'}, 'og_balkon_rund_b': SAEULE}),
        'australien_haus': (R_HAUS, BASIS | (SCH - {'og_balkon_rund_b'}) | ERK | TF | {'eg_garage', 'sims_traufe', 'lauf_veranda', 'dach_kamin', 'dach_solar'}, {'og_balkon_holz': {**SAEULE, 'passhoehe': 2.8}}),
        'australien_laden': (R_LADEN, BASIS | {'og_schieb', 'og_schieb_b', 'og_erkerlos', 'og_deco'} | TD | FD | set(ALLE) | {'lauf_vordach', 'krone_deco_b', 'sims'}, {'eg_tuer_deco': {'gewicht': .4}, 'eg_tuer_deco_b': {'gewicht': .4}, 'eg_tuer_deco_c': {'gewicht': .4}, 'eg_fenster': {'vorn': -1}, 'eg_fenster_k': {'vorn': -1}, 'anbau_klima': {'vorn': -1}}),
        'australien_pavillon': (R_PAV, {'arkade', 'eg_halle', 'eg_halle_f', 'og_schieb', 'sims_traufe', 'sockel', 'anbau_rohr'}, {})}
for name, (regeln, namen, eigen) in SATZ.items():
    teile = [{**e, **eigen.get(e['name'], {})} for e in js['teile'] if e['name'] in namen]
    fehlt = namen - {e['name'] for e in teile}
    if fehlt:
        print('FEHLT in', name, fehlt)
    stoffe_ = {regeln['wand']['kachel'], *(w['kachel'] for w in regeln['waende']), regeln['dach']['kachel'], 'putz'}
    json.dump({**js, 'name': name, 'glb': 'australien', 'regeln': regeln, 'kacheln': {k2: v for k2, v in js['kacheln'].items() if k2 in stoffe_}, 'teile': teile}, open(os.path.join(a[1], name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(teile), sum(e['dreiecke'] for e in teile)))
os.remove(pj)
