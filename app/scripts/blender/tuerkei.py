# Türkei, fünf Spielarten aus einem Backgang (Bildsatz "tuerkei", Modell tuerkei.glb):
#   tuerkei_stein  Beyoğlu, Galata, Karaköy: Stadthaus um 1900, 4 bis 6 Geschosse, blasser Putz und Stein, geschlossene Erker (cumba), Eisenbalkone, Läden
#   tuerkei_holz   Sultanahmet, Zeyrek, Balat: osmanisches Holzhaus, 2 bis 3 Geschosse, vorkragende Obergeschosse auf Holzstreben, schmale hohe Schiebefenster, Ziegeldach mit breiter Traufe
#   tuerkei_balat  schmales Reihenhaus in Balat und Fener: farbiger Putz, Erker über der Haustür
#   tuerkei_beton  Wohnblock ab 1960: Beton mit Anstrich, Balkone mit Eisengeländer oder verglast, Läden unten; so sieht der Rest von Istanbul und jede türkische Stadt aus
#   tuerkei_han    Markthalle und Han: Mauerwerk im Wechsel aus Stein und Ziegel, Bogenläden, Zahnschnitt aus Ziegeln, Bleikuppeln
# Aufruf: blender -b --factory-startup --threads 3 -P tuerkei.py -- <Texturensammlung> <Ausgabeordner> [Vorschau.png]
# Umgebung wie bei ostasien.py: OSTASIEN_ROH (nur Vorschau), RAMPE_SCHNELL, OSTASIEN_BOGEN, OSTASIEN_REIHE. Alle Laden- und Hausnamen sind erfunden oder reine Gattungswörter.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ostasien_hilfen as oh
from ostasien_hilfen import *
from rampe import argumente, nach_srgb, schreibe, halb
from ostasien_auslagen import lin as L_

a = argumente()
PNG = a[2] if len(a) > 2 else None
HE, OG, BW = 3.7, 3.2, 2.8
X, PB = BW / 2, .14
XI = X - PB
oh.SCHRIFT.update({'pop': '../Poppins-SemiBold.ttf', 'play': '../PlayfairDisplaySC-Bold.ttf', 'anton': '../tuerkei/anton-Anton-Regular.ttf', 'lob': '../tuerkei/lobster-Lobster-Regular.ttf'})
oh.QUELLE.update({'../Poppins': 'https://github.com/google/fonts/tree/main/ofl/poppins', '../Playfair': 'https://github.com/google/fonts/tree/main/ofl/playfairdisplaysc', '../tuerkei/anton': 'https://github.com/google/fonts/tree/main/ofl/anton', '../tuerkei/lobster': 'https://github.com/google/fonts/tree/main/ofl/lobster'})

# Kürzel, Name, zweite Zeile, Stube, Grund, Schrift, Schriftart, Tür, Art der Front (0 Holz, 1 Metall)
LAEDEN = [
    ('bufe', 'KIRLANGIÇ BÜFE', 'tost · ayran · çay', 'kiosk', '#c0281c', '#ffffff', 'anton', 'l', 1), ('lokanta', 'Çınaraltı Lokantası', 'ev yemekleri', 'lokal', '#5a2418', '#f4e2b8', 'lob', 'm', 0),
    ('tatli', 'NAR ÇİÇEĞİ', 'baklava · lokum', 'gebaeck', '#1f3f36', '#ecd39a', 'play', 'r', 0), ('kahve', 'Yakamoz Kahvesi', 'türk kahvesi · çay', 'cafe', '#2b2420', '#ecd9b0', 'lob', 'l', 0),
    ('firin', 'İNCİR FIRINI', 'simit · poğaça · ekmek', 'gebaeck', '#e8a32a', '#4a2410', 'anton', 'm', 1), ('eczane', 'POYRAZ ECZANESİ', 'nöbetçi eczane listesi kapıda', 'drogerie', '#f6f6f2', '#c0181c', 'pop', 'r', 1),
    ('cicek', 'Erguvan Çiçekçilik', 'buket · saksı', 'blumen', '#f2e6ec', '#7a2a62', 'lob', 'l', 0), ('berber', 'LODOS BERBER', 'saç · sakal', 'friseur', '#1c2a44', '#ffffff', 'play', 'm', 1),
    ('kitap', 'SARNIÇ KİTABEVİ', 'yeni ve eski kitap', 'buch', '#6a1f1c', '#f0dfb8', 'play', 'r', 0), ('optik', 'ÇİY OPTİK', 'gözlük · lens', 'brille', '#ffffff', '#1f4f9a', 'pop', 'l', 1),
    ('nalbur', 'KÖŞEBAŞI NALBURİYE', 'boya · anahtar · vida', 'eisen', '#f2c81e', '#1c1c1c', 'anton', 'm', 1), ('kumas', 'İPEK YUMAĞI', 'kumaş · tuhafiye', 'stoff', '#e9dfc8', '#5a2a3a', 'play', 'r', 0),
    ('hali', 'KANDİL HALI', 'halı · kilim', 'stoff', '#4a1a18', '#e8c678', 'play', 'l', 0), ('manav', 'DUT AĞACI MANAV', 'taze meyve · sebze', 'obst', '#2f7a34', '#ffffff', 'anton', 'm', 1),
    ('doner', 'TURNA DÖNER', 'döner · pide · lahmacun', 'lokal', '#d8301c', '#ffe88a', 'anton', 'r', 1), ('cam', 'Üç Kuyu Hediyelik', 'çini · cam · bakır', 'kunst', '#1c5f78', '#ffffff', 'lob', 'l', 0)]
SW_, SH_ = 2.44, .50
# Läden im Han: Kürzel, Name, Stube
BASAR = [('baharat', 'YEDİ DAĞ BAHARAT', 'obst'), ('bakir', 'BAKIRCILAR', 'kunst'), ('kuru', 'KURU YEMİŞ', 'gebaeck'), ('dokuma', 'EL DOKUMASI', 'stoff'), ('caylik', 'ÇAY OCAĞI', 'tee')]
HAUS = ['LALE APT.', 'HUZUR APT.', 'GÜNEŞ APT.', 'ÇINAR APT.']
NUMMERN = (3, 8, 11, 17, 24, 29, 36, 42, 55, 70)


def zeile_(B, s, cx, cy, h, farbe, schrift, breite=None, fett=0.):
    jh.Bogen.text(B, s, cx, cy, h / .72, farbe, schrift, fett, breite)


def male(B):
    for i, (k, w, nb, _, gr, fa, sch, _, _) in enumerate(LAEDEN):
        B.feld('s_' + k, SW_, SH_, gr)
        if i % 4 == 0:
            B.recht(.03, .03, SW_ - .06, .012, fa); B.recht(.03, SH_ - .042, SW_ - .06, .012, fa)
        zeile_(B, w, SW_ / 2, SH_ * .61, SH_ * .44, fa, sch, SW_ * .90)
        zeile_(B, nb, SW_ / 2, SH_ * .19, SH_ * .16, fa, 'pop', SW_ * .8)
    for k, w, _ in BASAR:
        B.feld('b_' + k, 1.7, .30, '#3a2416')
        zeile_(B, w, .85, .15, .17, '#e8c678', 'play', 1.54)
    for i, w in enumerate(HAUS):
        B.feld('haus%d' % i, 1.1, .20, ('#f2efe6', '#2b2f33')[i % 2])
        zeile_(B, w, .55, .10, .12, ('#23282c', '#e8dfc8')[i % 2], 'pop', .98)
    for n in NUMMERN:          # rote Nummernschilder von Istanbul
        B.feld('nr_%d' % n, .24, .16, '#b0201c')
        zeile_(B, str(n), .12, .08, .10, '#ffffff', 'pop')


K = oh.beginne('tuerkei', a[0], a[1], male, sorted({l[3] for l in LAEDEN} | {l[2] for l in BASAR}), ('pop', 'play', 'anton', 'lob'), seite=12.)
druck = oh.druck

# ---------- Materialien ----------
K.eisen('eisen')
K.farbton('daemmer', (.10, .095, .085), rau=.9, schmutz=.3, var=.2, dichte=.3)
K.farbton('metall', (.40, .40, .39), rau=.45, schmutz=.5, var=.1)
K.farbton('weiss', (.70, .69, .65), rau=.5, schmutz=.45, var=.05, dichte=.6)
K.farbton('pvc', (.76, .76, .74), rau=.35, schmutz=.3, var=.04, dichte=.6)
K.farbton('alu', (.10, .095, .085), rau=.4, schmutz=.35, var=.06, dichte=.6)
K.farbton('messing', (.42, .28, .09), rau=.35, schmutz=.4, var=.1, dichte=.5)
K.farbton('klima', (.66, .65, .61), rau=.5, schmutz=.6, var=.06)
K.farbton('luefter', (.07, .075, .08), rau=.5, schmutz=.2, var=.1)
K.farbton('marmor', (.60, .58, .54), rau=.45, schmutz=.6, var=.08, dichte=.6)
K.farbton('kaminz', (.36, .15, .08), rau=.9, schmutz=.5, var=.25, dichte=.4)
K.farbton('tank', (.16, .30, .48), rau=.5, schmutz=.4, var=.08, dichte=.4)
K.farbton('blei', (.27, .28, .29), rau=.6, schmutz=.6, var=.14, dichte=.4)
K.glas('glas', vorhang=.6)
K.glas('glas_b', vorhang=.12, farbe=(.028, .040, .046))
K.foto('putz_w', 'Plaster001', 2.2, tint='wand', hell=.82, schmutz=.55, var=.08, streifen=.45, dichte=.45)
K.foto('stuck', 'Plaster001', 2.2, hell=.62, farbe=(1.03, 1., .93), schmutz=.75, var=.08, streifen=.5, relief=.4, dichte=.6)
K.foto('beton', 'Plaster001', 2.4, hell=.42, schmutz=.6, var=.12, streifen=.5, dichte=.4)
K.foto('kalk', 'eu_glatt', 2.4, hell=.46, farbe=(1.05, 1., .90), schmutz=.7, var=.10, streifen=.4, dichte=.5)
ziegelstein('ziegel', (.36, .15, .09), .24, .055, .014, (.46, .42, .36), .22, dichte=.7)
K.lack('lack', 'PaintedWood006A', 1.0, tint='akzent', hell=.62)
K.lack('brett_w', 'PaintedWood009C', 1.1, tint='wand', hell=.66, lamellen=.15)
K.lack('streben', 'PaintedWood009C', 1.1, tint='akzent', hell=.55)
K.farbton('dunkelholz', (.085, .045, .024), rau=.6, schmutz=.4, var=.22, dichte=.45)
K.farbton('rollo', (.34, .35, .36), rau=.45, schmutz=.6, var=.08, dichte=.5)


def loch(w, h, y0=0., art='gerade', **kw):
    return bogen(art, -w / 2, w / 2, y0, h, **kw)


def facette(b, p, q, h, fenster, wandm, key, rm='weiss', gl='glas', deck=.10, dm=None, quer=(.62,), y0=0.):
    """Wandstück von p nach q (Grundriss) mit Schiebefenstern [(Mitte, Breite, Unterkante, Oberkante), ...]"""
    l = math.hypot(q[0] - p[0], q[1] - p[1])
    e, n = ((q[0] - p[0]) / l, (q[1] - p[1]) / l), (-(q[1] - p[1]) / l, (q[0] - p[0]) / l)
    if n[1] < 0 or abs(n[1]) < 1e-6 and n[0] * (p[0] + q[0]) < 0:
        n = (-n[0], -n[1])
    o = lambda u, v, w: (p[0] + e[0] * u + n[0] * w, v, p[1] + e[1] * u + n[1] * w)
    def fl(u0, v0, u1, v1, w, m, k):
        r = [o(u0, v0, w), o(u1, v0, w), o(u1, v1, w), o(u0, v1, w)]
        c = np.cross(np.subtract(r[1], r[0]), np.subtract(r[3], r[0]))
        Q(b, r if c[0] * n[0] + c[2] * n[1] > 0 else r[::-1], m, k)
    dm = dm or rm
    x = 0.
    for i, (m_, w, v0, v1) in enumerate(sorted(fenster)):
        u0, u1 = m_ - w / 2, m_ + w / 2
        fl(x, y0, u0, h, 0, wandm, key + 'z')
        x = u1
        fl(u0, y0, u1, v0, 0, wandm, key + 'u')
        fl(u0, v1, u1, h, 0, wandm, key + 'o')
        t, d = -.05, .055
        fl(u0, v0, u1, v1, t - .02, gl, key + 'g')
        for r_ in ((u0, v0, u0 + d, v1), (u1 - d, v0, u1, v1), (u0 + d, v0, u1 - d, v0 + d), (u0 + d, v1 - d, u1 - d, v1), *((u0 + d, v0 + (v1 - v0) * z - .025, u1 - d, v0 + (v1 - v0) * z + .025) for z in quer), *(((u0 + u1) / 2 - .018, v0 + d, (u0 + u1) / 2 + .018, v1 - d),) * (w > .55)):
            fl(*r_, t, rm, key + 'ra')
        for r_ in ((u0 - deck, v0 - .02, u0, v1 + deck), (u1, v0 - .02, u1 + deck, v1 + deck), (u0, v1, u1, v1 + deck)):          # Deckbretter
            fl(*r_, .022, dm, key + 'de')
        fl(u0 - deck - .03, v0 - .08, u1 + deck + .03, v0, .06, dm, key + 'ba')
        z = [o(u0 - deck - .03, v0, .06), o(u1 + deck + .03, v0, .06), o(u1 + deck + .03, v0, -.05), o(u0 - deck - .03, v0, -.05)]
        c = np.cross(np.subtract(z[1], z[0]), np.subtract(z[3], z[0]))
        Q(b, z if c[1] > 0 else z[::-1], dm, key + 'bo')
    fl(x, y0, l, h, 0, wandm, key + 'z')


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


def flach(b, pfad, y, mat, oben):
    p = [(x, y, z) for x, z in pfad]
    c = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0]))
    Q(b, p if (c[1] > 0) == oben else p[::-1], mat)


def gelaender(b, x0, x1, z, y0, h, n, bauch=0., mat='eisen', d=.018, zier=False):
    """Eisengeländer: Stäbe vorn und an den Seiten, unten und oben ein Holm; zier: Ringe in der Mitte"""
    for y in (y0 + .04, y0 + h):
        qk(b, x0, y - .016, z - .016, x1, y + .016, z + .016, mat, 'h', 'holm')
        for x, s in ((x0, -1), (x1, 1)):
            qk(b, x - .016, y - .016, .0, x + .016, y + .016, z - .016, mat, 'hv', 'holms')
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        if bauch and 0 < i < n:
            duennstab(b, (x, y0 + .05, z), (x, y0 + h * .22, z + bauch), d, mat)
            duennstab(b, (x, y0 + h * .22, z + bauch), (x, y0 + h * .55, z), d, mat)
            duennstab(b, (x, y0 + h * .55, z), (x, y0 + h, z), d, mat)
        else:
            duennstab(b, (x, y0 + .05, z), (x, y0 + h, z), d, mat)
    if zier:
        for i in range(n):
            x = x0 + (x1 - x0) * (i + .5) / n
            r = (x1 - x0) / n * .40
            for q in range(6):
                t0, t1 = R(60 * q), R(60 * q + 60)
                duennstab(b, (x + r * math.cos(t0), y0 + h * .78 + r * math.sin(t0), z), (x + r * math.cos(t1), y0 + h * .78 + r * math.sin(t1), z), .012, mat)
    m = max(2, int(z / .16))
    for x in (x0, x1):
        for i in range(1, m):
            seitstab(b, x, y0 + .05, y0 + h, z * i / m, d, mat)


# ---------- Läden ----------
VOLL = dict(loch=[(-X, 0), (X, 0), (X, HE), (-X, HE)], voll=1, breite=BW, boden=1, bank=0)


def laden(key, wort, stube, tuer, nr, metall):
    b = K.teil('eg_' + key, 'eg', art='laden', gewicht=1, wort=wort, vorn=1, **VOLL)
    fm = 'alu' if metall else 'lack'
    for s in (-1, 1):
        x0, x1 = (XI, X) if s > 0 else (-X, -XI)
        vorn(b, x0, 0, x1, 2.95, 0, 'stuck', 'pf%d' % s)
        seite(b, XI * s, 0, 2.95, -.30, 0, 'stuck', -s, 'pfi%d' % s)
    zg, tb = -.16, .90
    t0 = {'l': -XI + .02, 'm': -tb / 2, 'r': XI - .02 - tb}[tuer]
    t1 = t0 + tb
    vorn(b, -XI, .0, XI, 2.95, zg - .10, stubenglas(stube, 0., .0, mass=1.12), 'stube_%s_%d' % (stube, nr))
    sock = .32 if metall else .62
    for u, v in ((-XI, t0), (t1, XI)):
        if v - u > .1:
            qk(b, u, 0, zg - .02, v, sock, zg + .06, 'marmor' if metall else 'lack', 'hulr', 'brust%d%d' % (v - u > 1.2, metall))
            qk(b, u, sock, zg - .02, v, sock + .05, zg + .09, fm, 'hlr', 'brustk')
            for x in ([u, v - .05] if v - u < 1.3 else [u, (u + v) / 2 - .025, v - .05]):
                qk(b, x, sock + .05, zg, x + .05, 2.95, zg + .05, fm, 'hou', 'pfosten%s%d' % (fm, metall))
    rahmen(b, t0, .03, t1, 2.15, zg - .03, zg + .02, .07, fm, key='tfl' + fm)
    if not metall:
        qk(b, t0 + .07, .10, zg - .03, t1 - .07, .72, zg - .005, 'lack', 'hulr', 'tuerfuell')
    qk(b, -XI, 2.15, zg, XI, 2.22, zg + .055, fm, 'hlr', 'kaempfer' + fm)
    b.stab((t1 - .14, .85, zg + .07), (t1 - .14, 1.35, zg + .07), .025, 'messing')
    liegt(b, -XI, XI, .012, zg - .10, 0, 'marmor', 1, 'schwelle')
    if metall:          # Rollladenkasten über der Scheibe
        qk(b, -XI, 2.70, zg - .02, XI, 2.95, -.015, 'rollo', 'hlr', 'rollk')
        for y in (2.76, 2.82, 2.88):
            qk(b, -XI, y, -.015, XI, y + .008, -.008, 'metall', 'hlr', 'rollr')
    else:
        qk(b, -XI, 2.87, zg, XI, 2.95, zg + .06, fm, 'hlr', 'oben' + fm)
    liegt(b, -XI, XI, 2.95, zg - .10, 0, 'stuck', -1, 'sturzu')
    vorn(b, -X, 2.95, X, HE, 0, 'stuck', 'sturz')
    schildkasten(b, 's_' + key, -SW_ / 2, 3.02, SW_ / 2, 3.02 + SH_, .0, .08 + .006 * (nr % 3), dichte=1.05)
    return b


for nr, (key, wort, _, stube, _, _, _, tuer, met) in enumerate(LAEDEN):
    laden(key, wort, stube, tuer, nr, met)
ALLE = ['eg_' + l[0] for l in LAEDEN]
for i in range(2):          # geschlossener Rollladen: ohne Aufschrift, darf sich wiederholen
    b = K.teil('eg_rollladen' + ('', '_b')[i], 'eg', art='laden', gewicht=1.1, neutral=1, wort='', vorn=1, **VOLL)
    for s in (-1, 1):
        x0, x1 = (XI, X) if s > 0 else (-X, -XI)
        vorn(b, x0, 0, x1, 2.95, 0, 'stuck', 'pf%d' % s)
        seite(b, XI * s, 0, 2.95, -.30, 0, 'stuck', -s, 'pfi%d' % s)
    y = .06
    while y < 2.6:
        qk(b, -XI, y, -.14, XI, y + .105, -.10, 'rollo', 'hlru', 'lam')
        vorn(b, -XI, y + .105, XI, y + .13, -.135, 'metall', 'lamf')
        y += .13
    qk(b, -XI, 0, -.14, XI, .06, -.085, 'metall', 'hlr', 'lamu')
    qk(b, -XI, y, -.14, XI, 2.95, -.02, 'rollo', 'hlr', 'lamk')
    vorn(b, -X, 2.95, X, HE, 0, 'stuck', 'sturz')
    if i:
        qk(b, -SW_ / 2, 3.02, 0, SW_ / 2, 3.52, .08, 'lack', 'h', 'leerschild')

# ---------- Haustüren ----------
for i in range(2):          # Stadthaus: Bogentür aus Eisen und Glas in profiliertem Stein, Marmorstufe
    W, H = 1.40, 2.95
    LO = loch(W, H, art='rund' if not i else 'segment')
    b = K.teil('eg_s_tuer' + ('', '_b')[i], 'eg', art='tuer', loch=LO, sitz=.14, gewicht=1.6, boden=1, breit=1, bank=0)
    b.zug([(.24, 0), (.24, .05), (.17, .05), (.15, .09), (.03, .09), (0, .05), (0, -.30)], LO, 'stuck')
    b.scheibe(LO, -.26, 'glas_b')
    yk = 2.05
    for x in (-W / 2, -.035, W / 2 - .07):
        b.quader(x, 0, -.26, x + .07, yk, -.20, 'lack', ohne='hou')
    for y, t in ((0, .45), (yk, .10), (1.02, .06)):
        b.quader(-W / 2, y, -.255, W / 2, y + t, -.19 if y == yk else -.21, 'lack', ohne='hlr')
    for s in (-1, 1):          # Eisenranken vor dem Glas
        for q in range(3):
            x = s * (.14 + q * .20)
            duennstab(b, (x, .45, -.215), (x, yk, -.215), .016, 'eisen')
        for y in (.75, 1.35, 1.75):
            for q in range(8):
                t0, t1 = R(45 * q), R(45 * q + 45)
                duennstab(b, (s * .34 + .13 * math.cos(t0), y + .13 * math.sin(t0), -.21), (s * .34 + .13 * math.cos(t1), y + .13 * math.sin(t1), -.21), .014, 'eisen')
    for t in (30, 60, 90, 120, 150):
        r_ = min(H - yk - .08, W / 2 - .03) if not i else .55
        duennstab(b, (.10 * math.cos(R(t)), yk + .10 + .05 * math.sin(R(t)), -.22), (r_ * math.cos(R(t)), yk + .10 + (r_ - .12) * math.sin(R(t)), -.22), .016, 'eisen')
    b.quader(-.13, H - .04, 0, .13, H + .32, .14, 'stuck', ohne='h')          # Schlussstein
    b.profil([(0, H + .30), (.06, H + .30), (.16, H + .40), (.16, H + .46), (0, H + .50)], -W / 2 - .34, W / 2 + .34, 'stuck', enden=True)
    b.quader(-W / 2 - .28, -.16, -.30, W / 2 + .28, 0, .34, 'marmor', ohne='hu')
for i in range(2):          # Holzhaus: zweiflügelige Kassettentür mit Oberlicht, Marmorstufen
    W, H = 1.25, 2.55
    LO = loch(W, H)
    b = K.teil('eg_h_tuer' + ('', '_b')[i], 'eg', art='tuer', loch=LO, sitz=.30, gewicht=1.6, boden=1, breit=1, bank=0)
    m = ('weiss', 'lack')[i]
    b.zug([(.15, 0), (.15, .035), (0, .035), (0, -.16)], LO, m)
    b.quader(-W / 2 - .22, H + .12, 0, W / 2 + .22, H + .20, .14, m, ohne='h')
    vorn(b, -W / 2, 0, W / 2, 2.0, -.14, 'lack', 'htuer')
    for s in (-1, 1):
        for y0, y1 in ((.12, .78), (.90, 1.15), (1.27, 1.90)):
            rahmen(b, min(s * .06, s * .56), y0, max(s * .06, s * .56), y1, -.14, -.115, .035, 'lack', key='kass')
    b.quader(-.03, 0, -.14, .03, 2.0, -.105, 'lack', ohne='huo')
    b.dreh([(.0, .0), (.035, 0), (.035, .02), (0, .02)], .10, -.09, 8, 'messing', y0=1.02)
    b.quader(-W / 2, 2.0, -.16, W / 2, 2.08, -.08, m, ohne='hlr')
    vorn(b, -W / 2, 2.08, W / 2, H, -.13, 'glas_b', 'oberl')
    for q in range(1, 5):
        x = -W / 2 + W * q / 5
        b.quader(x - .012, 2.08, -.13, x + .012, H, -.10, m, ohne='hou')
    b.quader(-W / 2 - .22, -.15, -.16, W / 2 + .22, 0, .62, 'marmor', ohne='hu')
    b.quader(-W / 2 - .32, -.30, 0, W / 2 + .32, -.15, .94, 'marmor', ohne='hu')
for i in range(4):          # Wohnblock: Tür aus Aluminium und Glas unter kleinem Vordach, Name des Hauses
    W, H = 1.50, 2.35
    LO = loch(W, H)
    b = K.teil('eg_p_tuer_%d' % i, 'eg', art='tuer', loch=LO, sitz=.16, gewicht=1.1, boden=1, breit=1, bank=0, wort=HAUS[i])
    b.laibung(LO, .22, 'marmor', unten=False)
    for s in (-1, 1):
        b.quader(s * (W / 2 + .11) - .11, 0, 0, s * (W / 2 + .11) + .11, H + .22, .025, 'marmor', ohne='hu')
    b.quader(-W / 2, H, 0, W / 2, H + .22, .025, 'marmor', ohne='hlr')
    m = ('alu', 'pvc')[i % 2]
    vorn(b, -W / 2, 0, W / 2, H, -.20, 'glas_b', 'ptglas')
    for x in (-W / 2, .22, W / 2 - .07):
        b.quader(x, 0, -.20, x + .07, H, -.15, m, ohne='hou')
    for y, t in ((0, .28), (1.0, .08), (2.02, .07), (H - .06, .06)):
        b.quader(-W / 2, y, -.198, W / 2, y + t, -.155, m, ohne='hlr')
    b.stab((.14, .85, -.11), (.14, 1.40, -.11), .03, 'messing')
    vorn(b, -.55, H + .01, .55, H + .21, .035, druck('haus%d' % i, 'x', -.55, .55, H + .01, H + .21, rau=.5, dichte=1.1), 'hname%d' % i)
    b.quader(-W / 2 - .25, H + .30, 0, W / 2 + .25, H + .40, .85, 'beton', ohne='h')
    b.quader(-W / 2 - .22, -.17, -.22, W / 2 + .22, 0, .45, 'marmor', ohne='hu')
b = K.teil('eg_garage', 'eg', art='tor', loch=loch(2.4, 2.35), sitz=.04, gewicht=.6, boden=1, bank=0, vorn=1)
b.laibung(loch(2.4, 2.35), .20, 'putz_w', unten=False)
vorn(b, -1.2, 0, 1.2, 2.35, -.18, 'rollo', 'gar')
for q in range(15):
    b.quader(-1.2, .10 + q * .15, -.18, 1.2, .115 + q * .15, -.168, 'metall', ohne='hlr')


# ---------- Fenster ----------
def gitterstaebe(b, W, H, z=.03, n=7):
    for i in range(n + 1):
        x = -W / 2 + W * i / n
        duennstab(b, (x, .02, z), (x, H - .02, z), .018, 'eisen')
    for y in (.12, H / 2, H - .12):
        b.quader(-W / 2 - .04, y - .012, z - .01, W / 2 + .04, y + .012, z + .01, 'eisen', ohne='h')


def fluegel(b, LO, W, H, t, rm, gl, art):
    """Rahmen und Sprossen. art: 'dreh' zwei Flügel mit Oberlicht, 'schieb' Schiebefenster, 'pvc' zwei ungleiche Flügel"""
    b.fenster(LO, t, rm, gl, nx=1 if art == 'schieb' and W < .7 else 2, ny=1, rb=.06 if art != 'pvc' else .055)
    for y in {'dreh': (H * .70,), 'schieb': (H * .5, H * .25, H * .75), 'pvc': ()}[art]:
        d = .032 if y in (H * .70, H * .5) else .012
        b.quader(-W / 2 + .03, y - d, -t - .03, W / 2 - .03, y + d, -t + .015, rm, ohne='hlr')


def f_stein(name, W, H, form, sitz, gewicht, fam, krone=0, rm='lack', rolle='og', bank=1, **meta):
    LO = loch(W, H, art=form)
    b = K.teil(name, rolle, loch=LO, sitz=sitz, gewicht=gewicht, **({'familie': fam} if fam else {}), **meta)
    b.zug([(.17, 0), (.17, .045), (.12, .045), (.10, .025), (.05, .025), (.03, .06), (0, .06), (0, -.18)], LO, 'stuck')
    fluegel(b, LO, W, H, .12, rm, 'glas', 'dreh')
    if bank:
        b.profil([(0, -.16), (.05, -.16), (.13, -.08), (.13, 0), (-.14, .01)], -W / 2 - .22, W / 2 + .22, 'stuck', enden=True)
        for s in (-1, 1):
            b.quader(s * (W / 2 + .08) - .06, -.38, 0, s * (W / 2 + .08) + .06, -.14, .09, 'stuck', ohne='ho')
    y = H + (.17 if form == 'gerade' else .22)
    if krone:          # gerade Verdachung, darüber flacher Giebel oder Bogen
        b.profil([(0, y + .08), (.05, y + .08), (.17, y + .17), (.17, y + .23), (0, y + .26)], -W / 2 - .27, W / 2 + .27, 'stuck', enden=True)
        for s in (-1, 1):
            b.quader(s * (W / 2 + .13) - .055, y - .16, 0, s * (W / 2 + .13) + .055, y + .08, .11, 'stuck', ohne='ho')
    if krone > 1:
        n = 8 if krone == 3 else 2
        g = lambda x, h_: y + .24 + h_ * ((1 - (2 * x / (W + .5)) ** 2) if krone == 3 else (1 - abs(2 * x / (W + .5))))
        xs = [-(W + .5) / 2 + (W + .5) * i / n for i in range(n + 1)]
        for xa, xb in zip(xs, xs[1:]):
            Q(b, [(xa, y + .22, .05), (xb, y + .22, .05), (xb, g(xb, .22), .05), (xa, g(xa, .22), .05)], 'stuck')
            Q(b, [(xa, g(xa, .22), .15), (xb, g(xb, .22), .15), (xb, g(xb, .30) + .02, .15), (xa, g(xa, .30) + .02, .15)], 'stuck')
            Q(b, [(xa, g(xa, .30) + .02, .15), (xb, g(xb, .30) + .02, .15), (xb, g(xb, .30) + .02, 0), (xa, g(xa, .30) + .02, 0)], 'stuck')
            Q(b, [(xa, g(xa, .22), .05), (xb, g(xb, .22), .05), (xb, g(xb, .22), .15), (xa, g(xa, .22), .15)][::1], 'stuck')
    return b


f_stein('og_s_fenster', 1.02, 2.05, 'gerade', .62, 3, 'stein', 1, passhoehe=2.9)
f_stein('og_s_giebel', 1.02, 1.95, 'gerade', .62, 1.6, 'stein', 2, passhoehe=2.9)
f_stein('og_s_bogen', 1.02, 1.95, 'gerade', .62, 1.2, 'stein', 3, passhoehe=2.9)
f_stein('og_s_schmal', .68, 1.95, 'gerade', .62, 1, 'stein', 0)
f_stein('og_b_fenster', 1.05, 2.05, 'segment', .62, 3, 'bogen', 0)
f_stein('og_b_rund', 1.02, 2.15, 'rund', .60, 1.2, 'bogen', 0)
f_stein('og_b_schmal', .68, 1.95, 'segment', .62, 1, 'bogen', 0)
for i, (fam, art, zier) in enumerate((('stein', 'gerade', True), ('bogen', 'segment', False), ('stein', 'gerade', False))):          # französisches Fenster mit Eisenbalkon auf Konsolen
    W, H = 1.12, 2.55
    LO = loch(W, H, art=art)
    b = K.teil('og_s_balkon' + ('', '_b', '_c')[i], 'og', art='balkontuer', loch=LO, sitz=.07, gewicht=(2.0, 2.4, 1.2)[i], familie=fam, bank=0, passhoehe=2.75, korb=[-1.05, -.16, 1.05, 1.0, .82])
    b.zug([(.17, 0), (.17, .045), (.12, .045), (.10, .025), (.05, .025), (.03, .06), (0, .06), (0, -.18)], LO, 'stuck')
    fluegel(b, LO, W, H, .12, 'lack', 'glas', 'dreh')
    b.quader(-W / 2 + .06, 0, -.13, W / 2 - .06, .55, -.10, 'lack', ohne='hu')
    b.profil([(0, -.20), (.70, -.20), (.78, -.12), (.82, -.05), (.82, 0), (0, 0)], -1.05, 1.05, 'marmor', enden=True)
    for x in (-.80, .80):          # geschwungene Konsole
        pr = [(0, -.75), (.10, -.72), (.16, -.60), (.22, -.42), (.42, -.32), (.60, -.20), (0, -.20)]
        for (za, ya), (zb, yb) in zip(pr[:-2], pr[1:-1]):
            Q(b, [(x - .08, ya, za), (x + .08, ya, za), (x + .08, yb, zb), (x - .08, yb, zb)], 'stuck', 'kons%d' % round(ya * 100))
        for s in (-1, 1):
            f = [(x + s * .08, y_, z_) for z_, y_ in pr]
            Q(b, f if s < 0 else f[::-1], 'stuck', 'konss%d' % s)
    gelaender(b, -1.0, 1.0, .76, 0, .95, 14, bauch=.10 if i == 0 else 0., zier=zier)

# Holzhaus: hohe schmale Schiebefenster, dicht nebeneinander
for name, W, H, m, gewicht, fam in (('og_h_fenster', .82, 1.75, 'weiss', 3, 'holz'), ('og_h_fenster_d', .82, 1.75, 'lack', 3, 'dunkel'), ('og_h_schmal', .62, 1.70, 'weiss', 1, 'holz'), ('og_h_schmal_d', .62, 1.70, 'lack', 1, 'dunkel')):
    LO = loch(W, H)
    b = K.teil(name, 'og', loch=LO, sitz=.62, gewicht=gewicht, familie=fam)
    b.zug([(.12, 0), (.12, .03), (0, .03), (0, -.10)], LO, m)
    fluegel(b, LO, W, H, .06, m, 'glas', 'schieb')
    b.quader(-W / 2 - .18, -.09, 0, W / 2 + .18, 0, .10, m, ohne='h')
    b.quader(-W / 2 - .17, H + .12, 0, W / 2 + .17, H + .19, .09, m, ohne='h')
for i, m in enumerate(('weiss', 'lack')):          # Fensterpaar; das zweite mit Holzgitter (kafes) vor der unteren Hälfte
    W, H = 1.86, 1.75
    LO = loch(W, H)
    b = K.teil('og_h_paar' + ('', '_d')[i], 'og', loch=LO, sitz=.62, gewicht=2.4, familie=('holz', 'dunkel')[i])
    b.zug([(.12, 0), (.12, .03), (0, .03), (0, -.10)], LO, m)
    b.fenster(LO, .06, m, 'glas', nx=2, ny=1, rb=.05)
    b.quader(-.08, 0, -.09, .08, H, .03, m, ohne='huo')
    for y, d in ((H / 2, .03), (H / 4, .012), (H * .75, .012)):
        for s in (-1, 1):
            b.quader(min(s * .08, s * (W / 2 - .03)), y - d, -.09, max(s * .08, s * (W / 2 - .03)), y + d, -.045, m, ohne='hlr')
    if i:
        for s in (-1, 1):
            xa, xb = min(s * .10, s * (W / 2)), max(s * .10, s * (W / 2))
            for q in range(9):
                x = xa + (xb - xa) * (q + .5) / 9
                vorn(b, x - .012, .02, x + .012, H * .52, .012, m, 'kaf')
            for q in range(9):
                y = .03 + q * (H * .52 - .06) / 8
                vorn(b, xa, y - .012, xb, y + .012, .016, m, 'kafq')
    b.quader(-W / 2 - .18, -.09, 0, W / 2 + .18, 0, .10, m, ohne='h')
    b.quader(-W / 2 - .17, H + .12, 0, W / 2 + .17, H + .19, .09, m, ohne='h')

# Wohnblock: weiße Kunststofffenster
for name, W, H, nx, sitz, gewicht in (('og_p_fenster', 1.45, 1.35, 2, .92, 3), ('og_p_breit', 2.05, 1.35, 3, .92, 1.6), ('og_p_klein', .62, .80, 1, 1.45, .7)):
    LO = loch(W, H)
    b = K.teil(name, 'og', loch=LO, sitz=sitz, gewicht=gewicht, familie='beton')
    b.laibung(LO, .12, 'putz_w', unten=False)
    b.fenster(LO, .08, 'pvc', 'glas', nx=nx, ny=1, rb=.07, sb=.04)
    b.quader(-W / 2 - .06, -.05, -.10, W / 2 + .06, 0, .06, 'marmor', ohne='h')
for i in range(3):          # Balkone: Eisenstäbe, gemauerte Brüstung in der Hausfarbe, mit Aluminium zugebaut
    W, H = 1.95, 2.25
    LO = loch(W, H)
    b = K.teil('og_p_balkon' + ('', '_b', '_zu')[i], 'og', art='balkontuer', loch=LO, sitz=.06, gewicht=(3.2, 1.6, 1.6)[i], familie='beton', bank=0, passhoehe=2.45, korb=[-1.32, -.16, 1.32, (1.0, 1.0, 2.5)[i], 1.12])
    b.laibung(LO, .12, 'putz_w', unten=False)
    b.fenster(LO, .08, 'pvc', 'glas', nx=2, ny=1, rb=.07, sb=.04)
    b.quader(0, 0, -.12, W / 2, .92, -.04, 'putz_w', ohne='hu')          # links Tür, rechts Fenster über der Brüstung
    b.quader(-1.32, -.16, 0, 1.32, 0, 1.10, 'putz_w', ohne='h')
    if i == 0:
        gelaender(b, -1.28, 1.28, 1.05, 0, .98, 17, d=.016)
    elif i == 1:
        b.quader(-1.32, 0, 1.0, 1.32, .92, 1.10, 'putz_w', ohne='u')
        for s in (-1, 1):
            b.quader(s * 1.27 - .05, 0, 0, s * 1.27 + .05, .92, 1.0, 'putz_w', ohne='huv')
        b.quader(-1.36, .92, .97, 1.36, .97, 1.14, 'marmor', ohne='u')
    else:
        b.quader(-1.32, 0, 1.02, 1.32, .90, 1.10, 'putz_w', ohne='uo')
        vorn(b, -1.30, .90, 1.30, 2.46, 1.05, 'glas_b', 'bzu')
        for s in (-1, 1):
            b.quader(s * 1.28 - .04, 0, 0, s * 1.28 + .04, .90, 1.02, 'putz_w', ohne='huvo')
            seite(b, s * 1.30, .90, 2.46, 0, 1.06, 'glas_b', s, 'bzus')
            b.quader(s * 1.29 - .025, .90, 1.02, s * 1.29 + .025, 2.46, 1.09, 'pvc', ohne='uo')
        for x in (-.65, 0, .65):
            b.quader(x - .025, .90, 1.04, x + .025, 2.46, 1.08, 'pvc', ohne='uoh')
        b.quader(-1.32, .90, 1.02, 1.32, .96, 1.11, 'pvc', ohne='hu')
        b.quader(-1.32, 2.46, 0, 1.32, 2.54, 1.11, 'pvc', ohne='h')

# Erdgeschoss
b = f_stein('eg_s_fenster', 1.05, 1.85, 'segment', .95, 1.4, None, 0, rolle='eg', art='fenster')
gitterstaebe(b, 1.05, 1.80)
for i, m in enumerate(('weiss', 'lack')):
    W, H = .85, 1.40
    LO = loch(W, H)
    b = K.teil('eg_h_fenster' + ('', '_d')[i], 'eg', art='fenster', loch=LO, sitz=1.05, gewicht=2)
    b.zug([(.12, 0), (.12, .03), (0, .03), (0, -.12)], LO, m)
    fluegel(b, LO, W, H, .08, m, 'glas', 'schieb')
    b.quader(-W / 2 - .17, -.08, 0, W / 2 + .17, 0, .09, m, ohne='h')
    gitterstaebe(b, W, H, .05, 6)
W, H = 1.40, 1.30
b = K.teil('eg_p_fenster', 'eg', art='fenster', loch=loch(W, H), sitz=1.10, gewicht=2)
b.laibung(loch(W, H), .12, 'putz_w', unten=False)
b.fenster(loch(W, H), .08, 'pvc', 'glas', nx=2, ny=1, rb=.07, sb=.04)
b.quader(-W / 2 - .06, -.05, -.10, W / 2 + .06, 0, .06, 'marmor', ohne='h')
gitterstaebe(b, W, H, .04, 9)
b = K.teil('eg_klein', 'eg', art='fenster', loch=loch(.60, .60), sitz=1.55, gewicht=.7)
b.laibung(loch(.60, .60), .12, 'putz_w', unten=False)
b.fenster(loch(.60, .60), .08, 'pvc', 'glas', nx=1, ny=1, rb=.06)
gitterstaebe(b, .60, .60, .03, 3)

# ---------- Erker (cumba) ----------
TE = .78
VP = [(-1.12, 0), (-1.12, TE), (1.12, TE), (1.12, 0)]
VM = [(-1.12, 0), (-.80, TE), (.80, TE), (1.12, 0)]
for fam, waende_, wm, rm, dm, sims_ in (('putz', ['putz', 'bunt', 'stein'], 'putz_w', 'lack', 'stuck', 'stuck'), ('lack', ['putz', 'bunt', 'stein'], 'lack', 'lack', 'lack', 'lack'), ('holz', ['holz', 'rohholz'], 'brett_w', 'weiss', 'weiss', 'weiss')):
    h = OG
    P = VM if fam == 'lack' else VP
    b = K.teil('erker_%s' % fam, 'erker', art='og', breite=BW, loch=[(-X, 0), (X, 0), (X, h), (-X, h)], waende=waende_, gewicht={'putz': 1.6, 'lack': 1., 'holz': 1.}[fam])
    wand_ = 'brett_w' if fam == 'holz' else 'putz_w'
    lang = math.hypot(P[1][0] - P[0][0], TE)
    seitf = [(lang / 2, .44, .72, 2.45)]
    br = P[2][0] - P[1][0]
    vf = [(br * .29, .66, .72, 2.45), (br * .71, .66, .72, 2.45)] if fam != 'lack' else [(br / 2, 1.10, .72, 2.45)]
    for i in range(3):
        facette(b, P[i], P[i + 1], h, vf if i == 1 else seitf, wm, 'erk%s%d' % (fam, i), rm, 'glas', .08, dm, (.62,) if fam != 'holz' else (.5,))
    for s in (-1, 1):
        x0, x1 = (1.12, X) if s > 0 else (-X, -1.12)
        vorn(b, x0, 0, x1, h, 0, wand_, 'erw')
        if fam != 'lack':          # Eckbretter oder Lisenen
            b.quader(s * 1.10 - .07, 0, TE - .06, s * 1.10 + .07, h, TE + .03, sims_, ohne='uoh')
    zug(b, P, [(0, h - .30), (.03, h - .30), (.03, h - .24), (.07, h - .16), (.07, h - .10), (0, h - .10)], sims_)
    zug(b, P, [(0, .0), (.05, .0), (.05, .16), (0, .20)], sims_)
    if fam == 'lack':          # Füllungen unter den Fenstern
        rahmen(b, -.62, .24, .62, .60, TE, TE + .02, .05, 'lack', key='erf')
for fam, waende_, m in (('putz', ['putz', 'bunt', 'stein'], 'stuck'), ('holz', ['holz', 'rohholz'], 'weiss')):
    b = K.teil('erkerdach_' + fam, 'erkerdach', breite=BW, waende=waende_)
    zug(b, VP, [(0, 0), (.05, .0), (.05, .06), (.20, .16), (.20, .24), (.02, .30)], m)
    flach(b, [(x * 1.01, z * 1.02) for x, z in VP], .30, 'blei', True)
    if fam == 'putz':          # kleine Balustrade
        for y in (.30, .86):
            zug(b, [(x * .97, z * .94) for x, z in VP], [(0, y), (0, y + .07), (-.07, y + .07)], m)
        for q in range(11):
            x = -1.02 + q * .204
            b.dreh([(.045, 0), (.03, .08), (.055, .24), (.03, .42), (.045, .50)], x, TE * .94 - .05, 5, m, y0=.36)
    b = K.teil('erkerfuss_' + fam, 'erkerfuss', breite=BW, waende=waende_)
    if fam == 'putz':          # gekehlter Fuß auf zwei Konsolen
        zug(b, VP, [(-.55, -.62), (-.50, -.50), (-.30, -.30), (-.10, -.16), (0, -.10), (.04, -.10), (.04, 0)], 'stuck')
    else:          # schräge Holzstreben (eliböğründe) unter Bohlen
        flach(b, VP, -.10, 'streben', False)
        zug(b, VP, [(0, -.10), (.03, -.10), (.03, 0)], 'streben')
        for x in (-1.0, -.34, .34, 1.0):
            pr = [(0, -.92), (.10, -.80), (TE - .08, -.20), (TE - .04, -.10), (TE - .20, -.10), (0, -.66)]
            for (za, ya), (zb, yb) in zip(pr[:3], pr[1:4]):
                Q(b, [(x - .05, ya, za), (x + .05, ya, za), (x + .05, yb, zb), (x - .05, yb, zb)], 'streben', 'str%d' % round(ya * 100))
            for s in (-1, 1):
                f = [(x + s * .05, y_, z_) for z_, y_ in pr]
                Q(b, f if s < 0 else f[::-1], 'streben', 'strs%d' % s)

# Unterseite des vorkragenden Geschosses: beim Holzhaus Balken auf Streben, beim Wohnblock eine Betonkante
b = K.teil('kragband', 'kragband', breite=1.4)
b.quader(0, -.14, 0, 1.4, .10, .62, 'streben', ohne='hlr')
pr = [(0, -.95), (.09, -.84), (.50, -.26), (.54, -.14), (.36, -.14), (0, -.70)]
for (za, ya), (zb, yb) in zip(pr[:3], pr[1:4]):
    Q(b, [(.65, ya, za), (.75, ya, za), (.75, yb, zb), (.65, yb, zb)], 'streben', 'krs%d' % round(ya * 100))
for s in (-1, 1):
    f = [(.70 + s * .05, y_, z_) for z_, y_ in pr]
    Q(b, f if s < 0 else f[::-1], 'streben', 'krss%d' % s)
b = K.teil('kragband_p', 'kragband', breite=2.0)
b.quader(0, -.12, 0, 2.0, .04, 1.02, 'putz_w', ohne='hlr')

# ---------- Han und Markthalle ----------
def bogenwand(b, xw, yk, hh, z0, z1, mat, vb='ziegel', n=12):
    """Wand über einem Rundbogen der halben Breite xw mit Kämpfer yk bis zur Höhe hh, Laibung und Ziegelbogen"""
    pk = [(-xw * math.cos(math.pi * i / n), yk + xw * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for (xa, ya), (xb, yb) in zip(pk, pk[1:]):
        Q(b, [(xa, ya, z1), (xb, yb, z1), (xb, hh, z1), (xa, hh, z1)], mat)
        Q(b, [(xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1)], mat)
        f = (xw + .24) / xw
        g = lambda x, y: (x * f, yk + (y - yk) * f)
        Q(b, [(xa, ya, z1 + .025), (xb, yb, z1 + .025), (*g(xb, yb), z1 + .025), (*g(xa, ya), z1 + .025)], vb)
        Q(b, [(*g(xa, ya), z1 + .025), (*g(xb, yb), z1 + .025), (*g(xb, yb), z1), (*g(xa, ya), z1)], vb)


for nr, (key, wort, stube) in enumerate(BASAR):
    b = K.teil('eg_han_' + key, 'eg', art='laden', gewicht=1.4, wort=wort, vorn=1, **VOLL)
    xw, yk = 1.02, 1.95
    for s in (-1, 1):
        x0, x1 = (xw, X) if s > 0 else (-X, -xw)
        vorn(b, x0, 0, x1, yk, 0, 'kalk', 'hpf%d' % s)
        seite(b, xw * s, 0, yk, -.42, 0, 'kalk', -s, 'hpi%d' % s)
        vorn(b, x0, yk, x1, HE, 0, 'kalk', 'hpo%d' % s)
    bogenwand(b, xw, yk, HE, -.42, 0, 'kalk')
    vorn(b, -xw, 0, xw, yk + xw, -.44, stubenglas(stube, 0., .0, mass=1.12, glas=.0), 'hst_%s' % key)
    b.quader(-xw, 1.98, -.40, xw, 2.30, -.34, 'dunkelholz', ohne='hlr')
    vorn(b, -.85, 2.0, .85, 2.28, -.335, druck('b_' + key, 'x', -.85, .85, 1.99, 2.29, rau=.6, dichte=1.1), 'bs_' + key)
    for x in (-xw, xw - .07):
        b.quader(x, 0, -.42, x + .07, 1.98, -.34, 'dunkelholz', ohne='hou')
    b.quader(-xw + .08, 0, -.38, .18, .62, -.02, 'dunkelholz', ohne='hu')          # Ladentisch mit Ware
    for q in range(4):
        x = -xw + .24 + q * .28
        b.dreh([(.11, 0), (.13, .10), (.06, .17), (0, .20)], x, -.20, 7, ('messing', 'kaminz', 'stuck', 'lack')[(q + nr) % 4], y0=.62)
b = K.teil('eg_han_tor', 'eg', art='tuer', gewicht=.9, wort='', **VOLL)          # Durchgang in den Hof: eisenbeschlagenes Tor im hohen Bogen
xw, yk = .95, 2.10
for s in (-1, 1):
    x0, x1 = (xw, X) if s > 0 else (-X, -xw)
    vorn(b, x0, 0, x1, HE, 0, 'kalk', 'htp%d' % s)
    seite(b, xw * s, 0, yk, -.50, 0, 'kalk', -s, 'hti%d' % s)
bogenwand(b, xw, yk, HE, -.50, 0, 'kalk', 'stuck')
vorn(b, -xw, 0, xw, yk + xw, -.48, 'dunkelholz', 'htb')
for q in range(6):
    b.quader(-xw, .25 + q * .36, -.48, xw, .31 + q * .36, -.455, 'eisen', ohne='hlr')
b.quader(-.03, 0, -.48, .03, yk + xw - .1, -.44, 'eisen', ohne='huo')
for i in range(2):
    W, H = .92, 1.55
    LO = loch(W, H, art='rund')
    b = K.teil('og_han_fenster' + ('', '_e')[i], ('og', 'eg')[i], loch=LO, sitz=(.80, 1.05)[i], gewicht=2, **({'familie': 'han'} if not i else {'art': 'fenster'}))
    b.zug([(.22, 0), (.22, .03), (0, .03), (0, -.30)], LO, 'ziegel')
    b.fenster(LO, .24, 'dunkelholz', 'glas_b', nx=2, ny=2, rb=.06)
    b.quader(-W / 2 - .16, -.12, -.25, W / 2 + .16, 0, .06, 'kalk', ohne='h')
    for q in range(1, 6):
        x = -W / 2 + W * q / 6
        duennstab(b, (x, 0, -.10), (x, H - .46 + math.sqrt(max(0, .46 ** 2 - x * x)), -.10), .02, 'eisen')
    for y in (.30, .62, .94):
        b.quader(-W / 2, y - .012, -.115, W / 2, y + .012, -.09, 'eisen', ohne='hlr')
b = K.teil('sims_kirpi', 'sims', breite=1.6)          # Zahnschnitt aus über Eck gestellten Ziegeln (kirpi saçak)
for y0, y1, t in ((-.42, -.36, .05), (-.24, -.18, .14), (-.06, .02, .24)):
    b.quader(0, y0, 0, 1.6, y1, t, 'ziegel', ohne='hlr')
for y0, y1, t0 in ((-.36, -.24, .05), (-.18, -.06, .14)):
    for q in range(8):
        x = .1 + q * .2
        for s in (-1, 1):
            Q(b, [(x - .1, y0, t0 - .04), (x, y0, t0 + .08), (x, y1, t0 + .08), (x - .1, y1, t0 - .04)] if s < 0 else [(x, y0, t0 + .08), (x + .1, y0, t0 - .04), (x + .1, y1, t0 - .04), (x, y1, t0 + .08)], 'ziegel', 'kirpi%d' % s)

# ---------- Gesimse, Gurt, Sockel, Kronen ----------
b = K.teil('sims_stein', 'sims', breite=1.8)
b.profil([(0, -.62), (.05, -.62), (.05, -.54), (.10, -.50), (.10, -.44), (.10, -.24), (.36, -.24), (.42, -.12), (.46, -.02), (.46, .04), (0, .04)], 0, 1.8, 'stuck')
for q in range(4):
    x = .225 + q * .45
    b.quader(x - .07, -.44, .10, x + .07, -.24, .32, 'stuck', ohne='ho')
b = K.teil('sims_holz', 'sims', breite=2.0)
b.profil([(0, -.30), (.03, -.30), (.03, -.10), (.09, -.04), (.09, .02), (0, .02)], 0, 2.0, 'weiss')
b = K.teil('sims_beton', 'sims', breite=2.0)
b.profil([(0, -.16), (.42, -.16), (.42, .02), (0, .02)], 0, 2.0, 'putz_w')
b = K.teil('band_stein', 'band', breite=2.0)
b.profil([(0, -.12), (.05, -.12), (.10, -.03), (.10, .04), (0, .09)], 0, 2.0, 'stuck')
b = K.teil('band_beton', 'band', breite=2.0)
b.profil([(0, -.12), (.03, -.12), (.03, .04), (0, .04)], 0, 2.0, 'putz_w')
b = K.teil('sockel_stein', 'sockel', breite=2.0, boden=1)
b.profil([(.06, 0), (.06, .62), (.02, .68), (0, .68)], 0, 2.0, 'kalk')
b = K.teil('sockel_putz', 'sockel', breite=2.0, boden=1)
b.profil([(.03, 0), (.03, .55), (0, .56)], 0, 2.0, 'marmor')
b = K.teil('krone_stein', 'krone', breite=6.0, nur='flach', gleich=1)          # Brüstung mit Sockeln und flachem Bogengiebel in der Mitte
b.quader(-3, 0, -.20, 3, .14, .06, 'stuck', ohne='u')
for x in (-2.86, -1.45, 1.45, 2.86):
    b.quader(x - .14, .14, -.18, x + .14, .95, .04, 'stuck', ohne='u')
for x0, x1 in ((-2.72, -1.59), (1.59, 2.72)):
    b.quader(x0, .80, -.14, x1, .92, .0, 'stuck', ohne='lr')
    for q in range(5):
        b.dreh([(.06, 0), (.04, .10), (.075, .30), (.04, .52), (.06, .66)], x0 + (x1 - x0) * (q + .5) / 5, -.07, 6, 'stuck', y0=.14)
n = 10
for q in range(n):
    xa, xb = -1.31 + 2.62 * q / n, -1.31 + 2.62 * (q + 1) / n
    g = lambda x: .75 + .62 * (1 - (x / 1.31) ** 2)
    Q(b, [(xa, .14, 0), (xb, .14, 0), (xb, g(xb), 0), (xa, g(xa), 0)], 'stuck')
    Q(b, [(xb, .14, -.16), (xa, .14, -.16), (xa, g(xa), -.16), (xb, g(xb), -.16)], 'stuck')
    Q(b, [(xa, g(xa), .06), (xb, g(xb), .06), (xb, g(xb), -.18), (xa, g(xa), -.18)], 'stuck')
    Q(b, [(xa, g(xa) - .10, .06), (xb, g(xb) - .10, .06), (xb, g(xb), .06), (xa, g(xa), .06)], 'stuck')

# ---------- Anbauten ----------
for n in NUMMERN:
    b = K.teil('anbau_schild_nr_%d' % n, 'anbau', platz='mitte', an=['tuer'], hoehe=2.0, anteil=.6, einmal=1, vorn=1, beiLaden=0, wort=0)
    vorn(b, -1.26, 0, -1.02, .16, .015, druck('nr_%d' % n, 'x', -1.26, -1.02, 0, .16, rau=.35, schmutz=.2, dichte=1.3))
    b.quader(-1.26, 0, 0, -1.02, .16, .0148, 'metall', ohne='hv')
b = K.teil('anbau_klima', 'anbau', platz='fenster', hoehe=-.85, anteil=.22, geschosse='og')
klima(b, .10, 0)
b = K.teil('anbau_schuessel', 'anbau', platz='grenze', hoehe=1.1, anteil=.24, geschosse='og', vorn=0)          # Satellitenschüssel
b.stab((0, 0, 0), (0, .12, .42), .035, 'metall')
sch = [(.40 * math.cos(R(t)), .40 * math.sin(R(t))) for t in range(0, 360, 30)]
for f_, m_ in ((1, 'klima'), (-1, 'metall')):
    r_ = [(x, .22 + y * .95, .50 + y * .28 + (0 if f_ > 0 else -.012)) for x, y in sch]
    Q(b, r_ if f_ > 0 else r_[::-1], m_, 'schuess%d' % f_)
b.stab((0, -.10, .40), (0, .10, .86), .018, 'metall')
b = K.teil('anbau_rohr', 'anbau', platz='rand', dehnen=1, anteil=.7)
b.stab((0, 0, .08), (0, 6., .08), .09, 'klima')
for y in (.6, 2.4, 4.2, 5.8):
    b.quader(-.06, y, 0, .06, y + .05, .14, 'metall', ohne='h')
for i, (fa, fb) in enumerate((((.34, .05, .04), (.62, .58, .50)), ((.05, .16, .12), (.60, .56, .46)))):          # Markise über dem Laden
    stoffbahn('markise%d' % i, fa, muster=(fb, .36))
    b = K.teil('anbau_markise' + ('', '_b')[i], 'anbau', platz='mitte', geschosse='eg', an=['laden'], hoehe=2.92, anteil=.22, vorn=1, fern=1)
    beid(b, [(-1.22, -.45, 1.05), (1.22, -.45, 1.05), (1.22, 0, .06), (-1.22, 0, .06)], 'markise%d' % i)
    beid(b, [(-1.22, -.66, 1.05), (1.22, -.66, 1.05), (1.22, -.45, 1.05), (-1.22, -.45, 1.05)], 'markise%d' % i)
    for x in (-1.16, 1.16):
        b.stab((x, -.70, .02), (x, -.46, 1.03), .025, 'metall')

# ---------- Dach ----------
b = K.teil('dach_kamin', 'dach', art='kamin', nur='schraeg', gewicht=1, kern=[[-.36, -1.2], [.36, -1.2], [.36, 1.20], [-.36, 1.20]], kernton='#b06a4c')
b.quader(-.34, -1.2, -.26, .34, .95, .26, 'kaminz', ohne='uo')
b.quader(-.40, .95, -.32, .40, 1.05, .32, 'beton')
for x in (-.16, .16):
    b.dreh([(.10, 0), (.09, .28), (.0, .28)], x, 0, 7, 'kaminz', y0=1.05)
b = K.teil('dach_tank', 'dach', art='tank', gewicht=1.2, nur='flach', kernton='#5f86ad')          # Wassertank mit Sonnenkollektoren
b.dreh([(0, 0), (.48, 0), (.50, .1), (.50, .95), (.44, 1.05), (0, 1.08)], .75, -.2, 14, 'tank', y0=.35)
for x in (.42, 1.08):
    b.quader(x - .04, 0, -.5, x + .04, .35, .1, 'metall', ohne='u')
K.farbton('kollektor', (.014, .018, .030), rau=.18, schmutz=.2, var=.1, dichte=.4)
Q(b, [(-1.4, .15, .75), (.05, .15, .75), (.05, .95, -.35), (-1.4, .95, -.35)], 'kollektor')
Q(b, [(.05, .13, .76), (-1.4, .13, .76), (-1.4, .93, -.36), (.05, .93, -.36)], 'metall')
for x in (-1.35, 0):
    b.stab((x, 0, -.34), (x, .93, -.34), .04, 'metall')
b = K.teil('dach_aufgang', 'dach', art='aufgang', nur='flach', gewicht=.8, kernton='wand')
b.quader(-1.3, 0, -1.2, 1.3, 2.3, 1.2, 'putz_w', ohne='uo')
b.quader(-1.42, 2.3, -1.32, 1.42, 2.44, 1.32, 'beton')
b.quader(-.9, 0, 1.2, 0, 2.0, 1.23, 'metall', ohne='hu')
b = K.teil('dach_schuesseln', 'dach', art='antenne', gewicht=1.2, kern=0, nur='flach')
for x, z_ in ((-.55, .1), (.35, -.2)):
    b.stab((x, 0, z_), (x, .9, z_), .045, 'metall')
    for f_ in (1, -1):
        r_ = [(x + u * 1.05, 1.0 + v, z_ + .12 + v * .3 + (0 if f_ > 0 else -.014)) for u, v in sch]
        Q(b, r_ if f_ > 0 else r_[::-1], 'klima' if f_ > 0 else 'metall', 'schuess%d' % f_)
b = K.teil('dach_antenne', 'dach', art='antenne', gewicht=.7, kern=0)
b.stab((0, -.6, 0), (0, 2.0, 0), .035, 'metall')
for i in range(5):
    b.stab((-.28 + .025 * i, 1.9, -.4 + i * .18), (.28 - .025 * i, 1.9, -.4 + i * .18), .012, 'metall')
b.stab((0, 1.9, -.45), (0, 1.9, .4), .018, 'metall')
b = K.teil('dach_kuppel', 'dach', art='kuppel', nur='flach', gewicht=3, kernton='#8a8f92')          # Bleikuppel auf niedrigem Tambour
b.dreh([(1.62, 0), (1.62, .42), (1.70, .46), (1.70, .54), (1.52, .56)], 0, 0, 14, 'kalk')
b.dreh([(1.52 * math.cos(R(t)), .56 + 1.35 * math.sin(R(t))) for t in (0, 15, 30, 45, 60, 75, 90)], 0, 0, 14, 'blei')
b.dreh([(.05, 0), (.10, .10), (.04, .20), (.07, .30), (0, .46)], 0, 0, 6, 'messing', y0=1.88)

# ---------- Flächen ----------
def eigene_kachel(schluessel, datei, breite, c, h, rau, relief=1.):
    """Kachelbares Bild aus eigener Rechnung: c linear (n, n, 3), h Höhe 0 bis 1, rau (n, n)"""
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * relief * 2.2, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * relief * 2.2
    l = np.sqrt(gx * gx + gy * gy + 1)
    name = 'ostasien_' + datei
    cs = nach_srgb(np.clip(c, 0, 1).astype(np.float32))
    schreibe(os.path.join(K.aus, name + '_c.webp'), cs, 88)
    schreibe(os.path.join(K.aus, name + '_c_k.webp'), halb(cs), 86)
    schreibe(os.path.join(K.aus, name + '_n.webp'), (np.stack([-gx / l, -gy / l, 1 / l], 2) * .5 + .5).astype(np.float32), 90)
    schreibe(os.path.join(K.aus, name + '_orm.webp'), np.stack([.72 + .28 * np.clip(h * 1.4, 0, 1), np.clip(rau, 0, 1), np.zeros_like(h)], 2).astype(np.float32), 88)
    K.kacheln[schluessel] = {'c': name + '_c.webp', 'c_k': name + '_c_k.webp', 'n': name + '_n.webp', 'orm': name + '_orm.webp', 'breite': breite}
    K.quellen[name] = {'id': name, 'quelle': 'eigene Rechnung (scripts/blender/tuerkei.py)', 'lizenz': 'CC0 1.0'}


def wolken(n, mx, my, seed, stufen=4):
    """Weiches Rauschen, kachelbar, mx mal my Zellen auf der ersten Stufe"""
    r_, z = np.random.default_rng(seed), np.zeros((n, n), np.float32)
    for q in range(stufen):
        a_, b_ = mx * 2 ** q, my * 2 ** q
        g = r_.random((b_, a_), np.float32)
        x, y = np.arange(n) / n * a_, np.arange(n) / n * b_
        x0, y0 = x.astype(int), y.astype(int)
        u, v = x - x0, y - y0
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        z += ((g[y0][:, x0] * (1 - u) + g[y0][:, (x0 + 1) % a_] * u) * (1 - v)[:, None] + (g[(y0 + 1) % b_][:, x0] * (1 - u) + g[(y0 + 1) % b_][:, (x0 + 1) % a_] * u) * v[:, None]) * .5 ** q
    z -= z.mean()
    return z / (np.abs(z).max() or 1)


def bretter(schluessel, datei, breite, reihen, ton, alt, seed):
    """Waagerechte Stülpschalung: jedes Brett steht unten vor, Stöße versetzt. alt 0 bis 1: verwittert, Maserung und Risse"""
    n, rnd = 1024, np.random.default_rng(seed)
    Y = (np.arange(n) + .5) / n * reihen
    rh, f = np.floor(Y).astype(int) % reihen, Y - np.floor(Y)
    stoss = rnd.random(reihen)
    xx = (np.arange(n) + .5) / n
    d = np.abs((xx[None, :] - stoss[rh][:, None] + .5) % 1 - .5) * breite
    fuge = np.clip(1 - d / .003, 0, 1)
    seg = ((xx[None, :] - stoss[rh][:, None]) % 1 < .5).astype(int)
    farbe = 1 + (rnd.random((reihen, 2)) * 2 - 1)[rh][np.arange(n)[:, None], seg] * (.05 + .16 * alt)
    mas = wolken(n, 4, 128, seed + 1, 3)
    gross = wolken(n, 4, 4, seed + 2)
    kante = np.clip((f - .0) / .07, 0, 1)[:, None] * np.ones((1, n))          # unter jedem Brett ein Schatten
    schatten = np.clip((f - .86) / .14, 0, 1)[:, None]
    v = farbe * (1 + mas * (.05 + .30 * alt)) * (1 + gross * (.05 + .12 * alt)) * (1 - .45 * fuge) * (1 - .55 * schatten ** 2)
    c = np.array(ton, np.float32)[None, None, :] * v[:, :, None]
    if alt:
        r_ = np.clip((wolken(n, 6, 96, seed + 3, 3) - .35) / .3, 0, 1) * alt
        c = c * (1 - r_[:, :, None] * .55)
    h = (1 - f)[:, None] * .8 + mas * (.03 + .10 * alt) - fuge * .3 - (1 - kante) * .0
    eigene_kachel(schluessel, datei, breite, c, h, .55 + .30 * alt + mas * .06, .9)


def almasik(schluessel, datei, breite, lagen, seed=9):
    """Osmanisches Wechselmauerwerk: eine Lage Quader, darauf zwei Lagen flache Ziegel in dickem hellem Mörtel"""
    n, rnd = 1024, np.random.default_rng(seed)
    Y = (np.arange(n) + .5) / n * lagen
    lg, f = np.floor(Y).astype(int) % lagen, (Y - np.floor(Y)) * breite / lagen
    H_ = breite / lagen
    xx = (np.arange(n) + .5) / n * breite
    zs, zz = .024, (H_ * .34 - .024 * 2) / 2
    c, h = np.zeros((n, n, 3), np.float32), np.zeros((n, n), np.float32)
    mo = np.array((.50, .46, .39), np.float32)
    fein, gross, rau_ = wolken(n, 90, 90, seed + 1), wolken(n, 3, 3, seed + 2), wolken(n, 60, 60, seed + 3, 2)
    hs = H_ * .66
    st = {l: np.sort((np.arange(4) + rnd.random(4) * .4) * breite / 4) for l in range(lagen)}
    for y in range(n):
        l, t = lg[y], f[y]
        if t < hs:          # Quader
            g = st[l]
            k = (np.searchsorted(g, xx) - 1) % 4
            du = np.min(np.abs((xx[:, None] - g[None, :] + breite / 2) % breite - breite / 2), 1)
            m = np.clip((np.minimum(du, min(t, hs - t)) - .006 + rau_[y] * .004) / .006, 0, 1)
            ton = 1 + ((np.sin(k * 12.9 + l * 78.2) * 43758.5) % 1 - .5) * .24
            farb = np.array((.44, .42, .37), np.float32)[None, :] * (ton * (1 + fein[y] * .22))[:, None]
            h[y] = m * (.7 + fein[y] * .12)
        else:          # zwei Lagen Ziegel
            t2 = (t - hs) % (zz + zs)
            r = int((t - hs) // (zz + zs))
            s = xx / (breite / 8) + .5 * ((r + l) % 2)
            m = np.clip((np.minimum((.5 - np.abs(s - np.floor(s) - .5)) * breite / 8, min(t2, zz - t2)) - .004 + rau_[y] * .003) / .005, 0, 1) if t2 < zz else np.zeros(n)
            ton = 1 + ((np.sin(np.floor(s) % 8 * 91.7 + l * 37.1 + r * 11.3) * 9731.3) % 1 - .5) * .5
            farb = np.array((.34, .14, .085), np.float32)[None, :] * (ton * (1 + fein[y] * .25))[:, None]
            h[y] = m * (.55 + fein[y] * .12)
        c[y] = mo[None, :] * (1 + fein[y] * .15)[:, None] * (1 - m)[:, None] + farb * m[:, None]
    c *= (1 + gross * .16)[:, :, None]
    eigene_kachel(schluessel, datei, breite, c, h, .88 + fein * .06, .8)


fotokachel('putz', 'tuerkei_putz', 'plastered_wall', 2.6, hell=.80, grau=.85, relief=.6)
fotokachel('quader', 'tuerkei_quader', 'eu_quader', 3.2, hell=.62, grau=.5, relief=.7)
bretter('holz', 'tuerkei_holz', 2.1, 14, (.74, .74, .74), .12, 21)
bretter('rohholz', 'tuerkei_rohholz', 2.1, 15, (.47, .44, .41), 1., 33)
almasik('almasik', 'tuerkei_almasik_stein', 2.4, 6)
fotokachel('dach', 'tuerkei_dach', 'clay_roof_tiles_03', 2.6, hell=.26, farbe=(1.06, .95, .90), orm=True)
fotokachel('flach', 'tuerkei_flach', 'clean_asphalt', 4.0, hell=.50, grau=1.)

# ---------- Regeln ----------
STUCK_ = ['#e4dac4', '#d6cdbb', '#d9c69f', '#cac2b2', '#dcc6a8', '#e6e0d3', '#c9b799', '#d2b8a2', '#bfbcb1', '#dccdaa', '#c4a88e', '#b7bdb3']
BUNT = ['#d98a5a', '#c9624a', '#e0b04c', '#6f9fb4', '#8fb39a', '#d9a0a4', '#b4585a', '#e8d9a8', '#7a8fb0', '#dcc0a0', '#a8b870', '#e6e0d0']
PASTELL = ['#e6dcc4', '#dccba4', '#d8d6cc', '#e4c8a8', '#cfd4cc', '#e8dfd0', '#d9b99c', '#c8c4b8', '#dfd2b0', '#c9d0d4', '#e2b8a0', '#ebe6da']
HOLZF = ['#8c3a2c', '#e8dcc0', '#d9b878', '#6f3a28', '#c8ccb8', '#a8583c', '#9fb0b4', '#f0ebe0', '#b08a5c', '#7a8a78']
AKZ = ['#3a2418', '#2a2522', '#4a2a1c', '#24382e', '#5a3422', '#1f2c38', '#e6e0d2']
alt_ = {'abplatzen': .06, 'feucht': .4, 'algen': .05, 'flecken': .35, 'laufspuren': .55}
sauber = {'abplatzen': .02, 'feucht': .3, 'algen': .03, 'flecken': .22, 'laufspuren': .5}
W_putz = {'name': 'putz', 'kachel': 'putz', **alt_, 'gewicht': 3, 'farben': STUCK_, 'familien': ['stein', 'bogen']}
W_quad = {'name': 'stein', 'kachel': 'quader', **alt_, 'abplatzen': 0, 'gewicht': 1.0, 'farben': ['#ffffff', '#f2ead8', '#e4ddd0', '#d8cfc0'], 'familien': ['stein', 'bogen']}
W_bunt = {'name': 'bunt', 'kachel': 'putz', **alt_, 'abplatzen': .10, 'gewicht': 3, 'farben': BUNT}
W_holz = {'name': 'holz', 'kachel': 'holz', **sauber, 'abplatzen': 0, 'gewicht': 3, 'farben': HOLZF, 'familien': ['holz', 'dunkel'], 'eg': 'putz', 'egAnteil': .45, 'bis': 4}
W_roh = {'name': 'rohholz', 'kachel': 'rohholz', **alt_, 'abplatzen': 0, 'gewicht': 1.0, 'farben': ['#ffffff', '#e8d8c4', '#cfc4b8'], 'familien': ['dunkel'], 'eg': 'putz', 'egAnteil': .6, 'bis': 4}
W_hputz = {**W_putz, 'gewicht': .7, 'familien': ['holz', 'dunkel'], 'farben': ['#efe6d4', '#e6d2a8', '#d9c4a8', '#e8dfd0', '#d8a888']}
W_neu = {'name': 'putz', 'kachel': 'putz', **sauber, 'gewicht': 3, 'farben': PASTELL}
W_alm = {'name': 'almasik', 'kachel': 'almasik', **alt_, 'abplatzen': 0, 'gewicht': 3, 'farben': ['#ffffff', '#f4e8dc', '#e6dcd0']}
W_kalk = {'name': 'stein', 'kachel': 'quader', **alt_, 'abplatzen': 0, 'gewicht': 1.4, 'farben': ['#f4ead6', '#e6dcc8', '#fff6e6']}
FLACHD = {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'flach', 'kamine': 1.6, 'attika': .8, 'rand': '#d8d2c4', 'farbe': '#c4beb2', 'farben': ['#c4beb2', '#b0a89c', '#c8a894', '#a8a6a0']}
ZIEGELD = {'form': 'walm', 'neigung': 22, 'ueberstand': .6, 'kachel': 'dach', 'farbe': '#ffffff', 'farben': ['#ffffff', '#f0dcd0', '#e4c4b4', '#d8b4a4', '#fff0e4'], 'rand': '#c8beae', 'unten': '#b8a894', 'rinne': '#9a948a', 'flecken': .3, 'flechten': .06, 'kamine': 1.2, 'giebelfenster': .5}
GEMEIN = {'edel': 0, 'dg': 0, 'glas': {'spiegel': .3}, 'hof': {'fenster': .7}, 'brandwand': {'farbe': '#b8aea0', 'art': 'putz'}}
FE = {'feld': [2.3, 2.95], 'geschoss': 3.25, 'erdgeschoss': HE, 'rand': .3}
R_STEIN = {**FE, 'wand': W_putz, 'waende': [W_quad], 'farben': {'wand': STUCK_, 'akzent': AKZ}, 'dach': {**FLACHD, 'attika': .9}, 'haus': {'breite': [7.5, 13], 'traufsprung': 1.6}, 'symmetrie': .85, 'band': .8, 'krone': .35, 'balkon': .45,
           'tueren': {'abstand': 14, 'mitte': .4, 'wand': 2.6, 'anteil': .75}, 'erker': {'anteil': .55, 'von': 1, 'bis': 9, 'spalte': 'mitte'}, 'doppel': 0, **GEMEIN}
R_BALAT = {**FE, 'geschoss': 3.1, 'erdgeschoss': 3.4, 'wand': W_bunt, 'waende': [{**W_holz, 'gewicht': .6}], 'farben': {'wand': BUNT, 'akzent': AKZ}, 'dach': {**ZIEGELD, 'form': 'sattel', 'neigung': 24, 'ueberstand': .35}, 'haus': {'breite': [4.8, 7], 'traufsprung': .8}, 'symmetrie': .6, 'band': .5, 'krone': 0, 'balkon': .1,
           'tueren': {'abstand': 6, 'mitte': .2, 'wand': 2.4}, 'erker': {'anteil': .75, 'von': 1, 'bis': 2, 'spalte': 'mitte'}, 'doppel': 0, **GEMEIN}
R_HOLZ = {**FE, 'feld': [1.35, 1.75], 'geschoss': 3.05, 'erdgeschoss': 3.2, 'wand': W_holz, 'waende': [W_roh, W_hputz], 'farben': {'wand': HOLZF, 'akzent': AKZ}, 'dach': {**ZIEGELD, 'formen': [['walm', 3], ['sattel', 1.4]], 'ueberstand': .75, 'unten': '#8a6a4c'}, 'haus': {'breite': [7, 12], 'traufsprung': .7}, 'symmetrie': .7, 'band': .7, 'krone': 0, 'balkon': 0,
          'tueren': {'abstand': 11, 'mitte': .5, 'wand': 2.4}, 'vorkrag': {'anteil': .72, 'tiefe': .55, 'ab': 1, 'max': 1}, 'doppel': 0, **GEMEIN}
R_BETON = {**FE, 'rand': .5, 'feld': [2.7, 3.3], 'geschoss': 2.9, 'erdgeschoss': 3.4, 'wand': W_neu, 'waende': [], 'farben': {'wand': PASTELL, 'akzent': ['#4a3a30', '#3a3c40', '#5a2a22', '#2a4a5a', '#6a5a44']}, 'dach': {**FLACHD, 'kamine': 2.6, 'formen': [['flach', 1.3], ['walm', 1]]}, 'haus': {'breite': [9, 16], 'traufsprung': 1.4}, 'symmetrie': .8, 'band': .5, 'krone': 0, 'balkon': .55,
           'tueren': {'abstand': 14, 'mitte': .5, 'wand': 2.8, 'anteil': .8}, 'vorkrag': {'anteil': .62, 'tiefe': .95, 'ab': 1, 'max': 1}, 'doppel': 0, **GEMEIN}
R_HAN = {**FE, 'feld': [2.6, 3.1], 'geschoss': 3.3, 'erdgeschoss': HE, 'wand': W_alm, 'waende': [W_kalk], 'farben': {'wand': ['#ffffff'], 'akzent': AKZ}, 'dach': {**FLACHD, 'kamine': 6, 'attika': .3, 'farben': ['#8e9396', '#9a9c9c'], 'farbe': '#8e9396', 'rand': '#b0683e'}, 'haus': {'breite': [16, 40], 'traufsprung': .4}, 'symmetrie': .9, 'band': .4, 'krone': 0, 'balkon': 0,
         'tueren': {'abstand': 24, 'mitte': .8, 'wand': 2.6, 'anteil': 1}, 'doppel': 0, **{**GEMEIN, 'brandwand': {'farbe': '#c8bca8', 'art': 'stein'}}}
K.regeln = R_STEIN
kw = dict(wand=L_('#ddd2bd'), akzent=L_(AKZ[0]), feld=BW, eg=HE, og=OG)
schluss(AKZ[:4], [
    ([['eg_s_tuer', 'eg_s_fenster', 'eg_kahve', 'eg_eczane', 'eg_s_tuer_b'], ['og_s_fenster', 'og_s_balkon', 'erker_putz', 'og_s_giebel', 'og_s_bogen'], ['og_b_fenster', 'og_s_balkon_b', 'erker_lack', 'og_b_rund', 'og_s_schmal']], {**kw, 'hoehe': 1000, 'blick': .2}),
    ([['eg_h_tuer', 'eg_h_fenster', 'eg_h_fenster_d', 'eg_h_tuer_b'], ['og_h_fenster', 'og_h_paar', 'erker_holz', 'og_h_paar_d', 'og_h_fenster_d']], {**kw, 'wand': L_('#a8583c'), 'hoehe': 760, 'blick': .2}),
    ([['eg_p_tuer_0', 'eg_p_fenster', 'eg_rollladen', 'eg_klein', 'eg_p_tuer_1', 'eg_garage'], ['og_p_fenster', 'og_p_balkon', 'og_p_balkon_b', 'og_p_balkon_zu', 'og_p_breit', 'og_p_klein']], {**kw, 'wand': L_('#e4c8a8'), 'hoehe': 760, 'blick': .2}),
    ([['eg_han_baharat', 'eg_han_bakir', 'eg_han_tor', 'eg_han_dokuma', 'eg_han_caylik'], ['og_han_fenster', 'og_han_fenster', 'og_han_fenster', 'og_han_fenster', 'og_han_fenster']], {**kw, 'wand': L_('#b09a80'), 'hoehe': 760}),
    ([ALLE[:8]], {**kw, 'hoehe': 420}), ([ALLE[8:]], {**kw, 'hoehe': 420})], PNG, grund=.74)
if os.environ.get('OSTASIEN_ROH'):
    sys.exit()

# ---------- Fünf Spielarten aus einem Backgang ----------
pj = os.path.join(a[1], 'tuerkei.json')
txt = open(pj, encoding='utf-8').read().replace('ostasien_tuerkei_', 'tuerkei_k_').replace('"../', '"')
for f in os.listdir(a[1]):
    if f.startswith('ostasien_tuerkei_'):
        os.replace(os.path.join(a[1], f), os.path.join(a[1], f.replace('ostasien_tuerkei_', 'tuerkei_k_')))
js = json.loads(txt)
BASIS = {'anbau_schild_nr_%d' % n for n in NUMMERN} | {'anbau_rohr', 'dach_antenne'}
LAD = set(ALLE) | {'eg_rollladen', 'eg_rollladen_b', 'anbau_markise', 'anbau_markise_b'}
FD = {'dach_tank', 'dach_aufgang', 'dach_schuesseln'}
OGS = {'og_s_fenster', 'og_s_giebel', 'og_s_bogen', 'og_s_schmal', 'og_b_fenster', 'og_b_rund', 'og_b_schmal', 'og_s_balkon', 'og_s_balkon_b', 'og_s_balkon_c'}
OGH = {'og_h_fenster', 'og_h_fenster_d', 'og_h_schmal', 'og_h_schmal_d', 'og_h_paar', 'og_h_paar_d'}
EH = {'eg_h_tuer', 'eg_h_tuer_b', 'eg_h_fenster', 'eg_h_fenster_d'}
EP = {'erker_putz', 'erker_lack', 'erkerdach_putz', 'erkerfuss_putz'}
SATZ = {'tuerkei_stein': (R_STEIN, BASIS | LAD | OGS | EP | FD | {'eg_s_tuer', 'eg_s_tuer_b', 'eg_s_fenster', 'sims_stein', 'band_stein', 'sockel_stein', 'krone_stein', 'anbau_klima'}, {'eg_s_fenster': {'gewicht': 1.0}}),
        'tuerkei_balat': (R_BALAT, BASIS | {'eg_bufe', 'eg_kahve', 'eg_manav', 'eg_kitap', 'eg_berber', 'eg_firin'} | OGH | {'og_b_fenster', 'og_b_schmal', 'og_b_rund', 'og_s_balkon_b'} | EH | EP | {'erker_holz', 'erkerdach_holz', 'erkerfuss_holz', 'band_stein', 'sims_holz', 'sockel_stein', 'dach_kamin'}, {}),
        'tuerkei_holz': (R_HOLZ, BASIS | {'eg_bufe', 'eg_kahve', 'eg_hali', 'eg_kitap', 'eg_cam', 'eg_lokanta'} | OGH | EH | {'kragband', 'sims_holz', 'sockel_stein', 'dach_kamin'}, {}),
        'tuerkei_beton': (R_BETON, BASIS | LAD | FD | {'og_p_fenster', 'og_p_breit', 'og_p_klein', 'og_p_balkon', 'og_p_balkon_b', 'og_p_balkon_zu', 'eg_p_tuer_0', 'eg_p_tuer_1', 'eg_p_tuer_2', 'eg_p_tuer_3', 'eg_p_fenster', 'eg_klein', 'eg_garage', 'sims_beton', 'band_beton', 'sockel_putz', 'kragband_p', 'dach_kamin', 'anbau_klima', 'anbau_schuessel'}, {}),
        'tuerkei_han': (R_HAN, {'eg_han_' + l[0] for l in BASAR} | {'eg_han_tor', 'og_han_fenster', 'og_han_fenster_e', 'sims_kirpi', 'band_stein', 'sockel_stein', 'dach_kuppel', 'anbau_rohr'}, {})}
for name, (regeln, namen, eigen) in SATZ.items():
    teile = [{**e, **eigen.get(e['name'], {})} for e in js['teile'] if e['name'] in namen]
    fehlt = namen - {e['name'] for e in teile}
    if fehlt:
        print('FEHLT in', name, fehlt)
    stoffe_ = {regeln['wand']['kachel'], *(w['kachel'] for w in regeln['waende']), regeln['dach']['kachel'], 'putz', *(('dach',) if regeln['dach'].get('formen') else ())}
    if name == 'tuerkei_beton':          # Walmdächer in Ziegeln
        regeln = {**regeln, 'dach': {**regeln['dach'], 'kacheln': [{'kachel': 'dach', 'gewicht': 60, 'formen': ['walm'], 'farben': ZIEGELD['farben']}]}}
    json.dump({**js, 'name': name, 'glb': 'tuerkei', 'regeln': regeln, 'kacheln': {k2: v for k2, v in js['kacheln'].items() if k2 in stoffe_}, 'teile': teile}, open(os.path.join(a[1], name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(teile), sum(e['dreiecke'] for e in teile)))
os.remove(pj)
