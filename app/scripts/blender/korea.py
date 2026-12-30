# Südkoreas Straßen, vier Spielarten aus einem Backgang (ein Bildsatz "korea", ein Modell korea.glb):
#   korea_villa  Mehrfamilienhaus ("Villa"), 2 bis 6 Geschosse: Ziegel in Rot, Beige und Grau, Granitplatten, Parkplatz unter dem Haus auf Stützen, offene Außentreppe, weiße Schiebefenster, Dachtanks
#   korea_laden  schmales Geschäftshaus: Laden an Laden, auf jedem Geschoss ein Schild, Schildertürme quer zur Straße, Buchstaben auf den Scheiben (Hangul)
#   korea_hang   Hanghaus in Busan: bunt gestrichener Putz, kleine Fenster, blaue Tanks, Blechtor
#   korea_apt    Wohnscheibe (Apateu): weiß gestrichener Beton, verglaste Balkone über die ganze Breite, Hausnummer am Haus
# Aufruf: blender -b --factory-startup --threads 3 -P korea.py -- <Texturensammlung> <Ausgabeordner> [Vorschau.png]
# Umgebung wie bei ostasien.py: OSTASIEN_ROH (nur Vorschau), RAMPE_SCHNELL, OSTASIEN_BOGEN, OSTASIEN_REIHE. Alle Namen auf den Schildern sind erfunden oder reine Gattungswörter.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ostasien_hilfen as oh
from ostasien_hilfen import *
from rampe import argumente
from ostasien_auslagen import lin as L_

a = argumente()
PNG = a[2] if len(a) > 2 else None
HE, OG, BW = 3.6, 2.95, 3.2
X, PB = BW / 2, .13
XI = X - PB
AW, AG = 3.8, 2.8          # Wohnscheibe: Feld und Geschoss
AX = AW / 2

# Kürzel, Name, zweite Zeile, Stube, Grund, Schrift, Schriftart, Tür
LAEDEN = [
    ('markt', '햇살마트', '음료 과자 생필품', 'kiosk', '#1f7a4a', '#ffffff', 'kr_b', 'l'), ('snack', '골목분식', '떡볶이 김밥 순대', 'lokal', '#e8641b', '#ffffff', 'kr_b', 'm'),
    ('kaffee', '카페 마당', 'COFFEE', 'cafe', '#efe9dc', '#2b2725', 'kr_d', 'l'), ('suppe', '언덕국밥', '순대국 설렁탕', 'lokal', '#7a1d18', '#ffeccb', 'kr_s', 'r'),
    ('huhn', '달빛치킨', '치킨 맥주', 'lokal', '#f0c22c', '#a5161b', 'kr_b', 'm'), ('drogerie', '새봄약국', '처방 조제', 'drogerie', '#f4f4f0', '#c0281c', 'kr', 'r'),
    ('friseur', '은하미용실', '커트 펌 염색', 'friseur', '#c2306a', '#ffffff', 'kr_d', 'l'), ('back', '솔방울빵집', '매일 굽는 빵', 'gebaeck', '#5a3018', '#f6e2b8', 'kr_d', 'm'),
    ('buch', '글샘책방', '책 문구 복사', 'buch', '#1f4fa0', '#ffffff', 'kr', 'r'), ('nudel', '바다칼국수', '칼국수 만두', 'lokal', '#f4f0e2', '#1c4f8f', 'kr_b', 'l'),
    ('brille', '맑은안경', '시력검사', 'brille', '#1d6fb8', '#ffffff', 'kr', 'm'), ('wasch', '하얀세탁', '드라이 수선', 'waesche', '#2f8fc4', '#ffffff', 'kr_b', 'r'),
    ('blumen', '꽃피는집', '꽃다발 화분', 'blumen', '#2c4034', '#f2e6e0', 'kr_d', 'l'), ('eisen', '대문철물', '열쇠 전기 수도', 'eisen', '#f2d21e', '#1c1c1c', 'kr_b', 'm'),
    ('obst', '싱싱과일', '과일 채소', 'obst', '#2f9a3f', '#fff36b', 'kr_b', 'r'), ('fisch', '등대횟집', '활어회 매운탕', 'lokal', '#1c3f7a', '#ffffff', 'kr_b', 'l'),
    ('tee', '다락찻집', '대추차 쌍화차', 'tee', '#3a2c20', '#ecd9a8', 'kr_s', 'm'), ('fleisch', '연탄고기집', '삼겹살 갈비', 'lokal', '#c0281c', '#ffffff', 'kr_b', 'r')]
SW_, SH_ = 3.0, .74
# Betriebe in den Obergeschossen: Leuchtkasten über den Fenstern
OBEN = [('가온치과의원', '#ffffff', '#1f6fb0'), ('별빛영어학원', '#f2c21e', '#1c2f6a'), ('소리피아노', '#ffffff', '#c2306a'), ('구구당구장', '#1f7a4a', '#ffffff'), ('메아리노래방', '#5a2a8a', '#ffe58a'), ('본래한의원', '#f3ead4', '#5a2a1c'),
        ('봄날네일', '#f2c4d0', '#7a1f4a'), ('튼튼헬스', '#1c1c20', '#f2d21e'), ('늘푸른독서실', '#1f5f3a', '#ffffff'), ('바른태권도', '#1f3f8a', '#ffffff'), ('정직세무사', '#ffffff', '#1c1c1c'), ('찰칵사진관', '#d8281c', '#ffffff')]
OW, OH = 2.7, .56
# Schilderturm quer zur Straße: je Mieter ein Kasten, von oben nach unten
TUERME = [[('치과', '#ffffff', '#1f6fb0'), ('영어', '#f2c21e', '#1c2f6a'), ('피아노', '#ffffff', '#c2306a'), ('약국', '#d8281c', '#ffffff')],
          [('노래방', '#5a2a8a', '#ffe58a'), ('당구장', '#1f7a4a', '#ffffff'), ('호프', '#f0c22c', '#a5161b')],
          [('한의원', '#f3ead4', '#5a2a1c'), ('안경', '#1d6fb8', '#ffffff'), ('카페', '#2b2725', '#efe2c4'), ('네일', '#f2c4d0', '#7a1f4a')],
          [('독서실', '#1f5f3a', '#ffffff'), ('학원', '#ffffff', '#d8281c'), ('분식', '#e8641b', '#ffffff')],
          [('헬스', '#1c1c20', '#f2d21e'), ('요가', '#d9e6d0', '#2f5a3a'), ('미용실', '#c2306a', '#ffffff'), ('빵', '#5a3018', '#f6e2b8')],
          [('모텔', '#8a1c5a', '#ffffff'), ('사우나', '#d8281c', '#ffffff'), ('식당', '#ffffff', '#1c1c1c')],
          [('횟집', '#1c3f7a', '#ffffff'), ('노래방', '#c0281c', '#ffe58a'), ('민박', '#f2d21e', '#1c1c1c')]]
TW_, TH_ = .72, .92
FILM = [('어학원', '#1f4fa0', '#ffffff'), ('치과', '#f4f4f0', '#1f6fb0'), ('태권도', '#d8281c', '#ffffff')]          # Buchstaben auf Folie, einer je Scheibe
NUMMERN = (3, 7, 12, 18, 24, 31, 45, 56, 67)
DONG = (101, 102, 103, 105, 107)
HAUS = ('햇살빌라', '은빛빌라', '솔숲빌라')


def male(B):
    for k, w, nb, _, gr, fa, sch, _ in LAEDEN:
        B.schild('s_' + k, SW_, SH_, w, gr, fa, sch, gross=.70 if len(w) < 5 else .62, neben=nb, nschrift='kr_m', lage='rechts' if len(w) < 5 else 'unten')
    for i, (w, gr, fa) in enumerate(OBEN):
        B.schild('o_%d' % i, OW, OH, w, gr, fa, ('kr', 'kr_b', 'kr_d')[i % 3], gross=.80)
    for i, tu in enumerate(TUERME):
        n = len(tu)
        B.feld('t_%d' % i, TW_, TH_ * n, '#3a3b3c')
        for q, (w, gr, fa) in enumerate(tu):
            y = TH_ * (n - 1 - q)
            B.recht(.015, y + .02, TW_ - .03, TH_ - .04, gr)
            z = .0
            if len(w) == 1:
                B.text(w, TW_ / 2, y + TH_ * .5, .56, fa, 'kr_b')
            elif len(w) == 2:
                for j, c in enumerate(w):
                    B.text(c, TW_ / 2, y + TH_ * (.72 - .43 * j), .37, fa, 'kr_b' if q % 2 else 'kr')
            else:
                for j, c in enumerate(w):
                    B.text(c, TW_ / 2, y + TH_ * (.80 - .30 * j), .27, fa, 'kr_b' if q % 2 else 'kr')
    for i, (w, gr, fa) in enumerate(FILM):
        for j, c in enumerate(w):
            B.feld('f_%d%d' % (i, j), .56, .56, gr)
            B.text(c, .28, .28, .44, fa, 'kr')
    for i, w in enumerate(HAUS):
        B.feld('haus%d' % i, .90, .24, ('#4a4640', '#8a1c18', '#1f3f5a')[i])
        B.text(w, .45, .12, .17, '#f0ece0', 'kr_m')
    for n in NUMMERN:          # Hausnummer der neuen Straßenadressen: blaues Schild mit weißer Zahl
        B.feld('nr_%d' % n, .28, .20, '#1d4f9a')
        B.text(str(n), .14, .10, .125, '#f6f4ec', 'kr_m')
    for n in DONG:
        B.feld('dong_%d' % n, 2.0, 1.5, '#ffffff')
        B.text(str(n), 1.0, .78, .62, '#2f5a86', 'kr', .012, breite=1.8)
    B.feld('park', .80, .24, '#f2d21e')
    B.text('주차금지', .40, .12, .17, '#1c1c1c', 'kr_m')


K = oh.beginne('korea', a[0], a[1], male, sorted({l[3] for l in LAEDEN}), ('kr', 'kr_m', 'kr_s', 'kr_d', 'kr_b'), seite=16.)
druck = oh.druck

# ---------- Materialien ----------
K.eisen('eisen')
K.farbton('dunkel', (.045, .042, .038), rau=.9, schmutz=0, var=.3, dichte=.25)
K.farbton('daemmer', (.085, .085, .080), rau=.9, schmutz=.3, var=.2, dichte=.3)
K.farbton('metall', (.40, .40, .39), rau=.45, schmutz=.5, var=.1)
K.farbton('alu', (.42, .43, .44), rau=.38, schmutz=.45, var=.06, dichte=.6)
K.farbton('pvc', (.68, .68, .66), rau=.45, schmutz=.45, var=.05, dichte=.6)
K.farbton('edelstahl', (.50, .51, .51), rau=.3, schmutz=.45, var=.06, dichte=.5)
K.farbton('klima', (.62, .61, .58), rau=.5, schmutz=.6, var=.06)
K.farbton('luefter', (.07, .075, .08), rau=.5, schmutz=.2, var=.1)
K.farbton('ton', (.17, .085, .05), rau=.6, schmutz=.5, var=.2)
K.farbton('kabel', (.02, .02, .022), rau=.7, schmutz=.2, var=.1, dichte=.3)
K.farbton('gasgelb', (.55, .37, .05), rau=.5, schmutz=.4, var=.08)
K.farbton('warngelb', (.72, .50, .03), rau=.5, schmutz=.5, var=.08)
K.farbton('warnschwarz', (.03, .03, .03), rau=.6, schmutz=.4, var=.08)
blattwerk('blatt', (.045, .105, .028))
blattwerk('blatt_h', (.085, .15, .04))
K.farbton('blatt_d', (.012, .025, .010), rau=.8, schmutz=0, var=.2, dichte=.3)
K.glas('glas', vorhang=.45)
K.glas('glas_b', vorhang=.20, farbe=(.030, .050, .052))
K.glas('glas_v', vorhang=.85, farbe=(.040, .048, .052))
K.foto('beton', 'Plaster001', 2.4, hell=.42, farbe=(1.02, 1., .96), schmutz=.6, var=.10, streifen=.45, moos=.04, dichte=.45)
K.foto('laib', 'Plaster001', 2.0, tint='wand', hell=.80, schmutz=.5, var=.08, streifen=.35, dichte=.45)
K.foto('huettenwand', 'Plaster001', 2.4, tint='wand', hell=.74, schmutz=.6, var=.1, streifen=.5, dichte=.22)
K.foto('granit', 'Granite002B', .45, schmutz=.45, var=.10, streifen=.2, relief=.6, kante=.01, farbe=(1.06, 1.03, .98), dichte=.5)
ziegelstein('wandstein', (.62, .62, .62), .20, .067, .010, (.53, .52, .49), .13, tint='wand', dichte=.7)
K.lack('stahltuer', 'PaintedMetal012', 1.2, tint='akzent', hell=.62)
K.foto('blende', 'Plaster001', 3.0, tint='akzent', hell=.72, relief=.1, schmutz=.45, var=.06, streifen=.3, dichte=.35)
K.foto('rollo', 'painted_metal_shutter', 1.6, hell=.52, schmutz=.6, dichte=.6)
PF = 'granit'


def loch(w, h, y0=0.):
    return bogen('gerade', -w / 2, w / 2, y0, h)


VOLL = dict(loch=[(-X, 0), (X, 0), (X, HE), (-X, HE)], voll=1, breite=BW, boden=1, bank=0)


# ---------- Läden ----------
def laden(key, wort, stube, tuer, nr, grund=None, gewicht=1):
    """Ladenfeld mit Granitpfeilern und Leuchtkasten; grund: statt der Stube, dann ohne Aufschrift"""
    b = K.teil('eg_' + key, 'eg', art='laden', gewicht=gewicht, wort=wort, familie='laden', **VOLL)
    for s in (-1, 1):
        x0, x1 = (XI, X) if s > 0 else (-X, -XI)
        vorn(b, x0, 0, x1, 2.72, 0, PF, 'pf%d' % s)
        seite(b, XI * s, 0, 2.72, -.16, 0, PF, -s, 'pfi%d' % s)
    qk(b, -XI, 0, -.16, XI, .10, .0, PF, 'hlru', 'schwelle')
    zg, yk = -.12, 2.72
    vorn(b, -XI, .10, XI, yk, zg, grund or stubenglas(stube, 0., .10, mass=1.165), 'stube_%s_%s%d' % (stube, tuer, nr % 3 > 0))
    tb = 1.0 if tuer != 'm' else 1.5
    t0 = {'l': -XI + .05, 'm': -tb / 2, 'r': XI - .05 - tb}[tuer]
    t1, m = t0 + tb, 'alu' if nr % 3 else 'edelstahl'
    fl = lambda x0, y0, x1, y1, z1=.03, ohne='hou': qk(b, x0, y0, zg, x1, y1, zg + z1, m, ohne, 'pfosten')
    for x in sorted({round(x, 4) for x in (-XI, t0 - .05, t1, XI - .05)}):
        fl(x, .10, x + .05, yk, .05)
    for f0, f1 in ((-XI + .05, t0 - .05), (t1 + .05, XI - .05)):
        if f1 - f0 > .1:
            fl(f0, .10, f1, .20, .04, 'hulr')
            n = max(1, round((f1 - f0) / 1.1))
            for i in range(1, n):
                fl(f0 + (f1 - f0) * i / n - .02, .20, f0 + (f1 - f0) * i / n + .02, yk, .035)
    fl(t0, 2.12, t1, 2.18, .045, 'hlr')
    for i in range(1 if tb < 1.2 else 2):
        n = 1 if tb < 1.2 else 2
        u, v = t0 + i * tb / n + .005, t0 + (i + 1) * tb / n - .005
        rahmen(b, u, .10, v, 2.12, zg, zg + .03, .05, m, key='tfl')
        xg = v - .11 if (i == 0 and n == 2) or tuer == 'l' else u + .11
        b.stab((xg, .85, zg + .07), (xg, 1.45, zg + .07), .025, 'edelstahl')
    vorn(b, -X, 2.72, X, HE, .0, 'blende' if nr % 2 or grund else PF, 'sturz%d' % (nr % 2))
    if grund:
        b.quader(-SW_ / 2, 2.78, .0, SW_ / 2, 2.78 + SH_, .08, 'blende', ohne='h')
    else:
        schildkasten(b, 's_' + key, -SW_ / 2, 2.78, SW_ / 2, 2.78 + SH_, .0, .16 + .01 * (nr % 3))
    return b


for nr, (key, wort, _, stube, _, _, _, tuer) in enumerate(LAEDEN):
    laden(key, wort, stube, tuer, nr)
ALLE = ['eg_' + l[0] for l in LAEDEN]
_f = (-XI, .10, XI, 2.72)
gitterstoff('jalousie', _f, [(_f[0], y, _f[2], y) for y in np.arange(.78, _f[3], .062)], .044, flaechen=[(x, .76, x + .012, _f[3]) for x in np.arange(-1.2, 1.3, .60)], grund='glas', farbe=(.55, .55, .52), tint=None, dichte=.5, relief=.006)
laden('buero', 0, 'leer', 'r', 1, 'jalousie', .5)
b = K.teil('eg_rollladen', 'eg', art='laden', gewicht=.5, wort=0, familie='laden', **VOLL)
for s in (-1, 1):
    x0, x1 = (XI, X) if s > 0 else (-X, -XI)
    vorn(b, x0, 0, x1, 2.72, 0, PF, 'pf%d' % s)
    seite(b, XI * s, 0, 2.72, -.16, 0, PF, -s, 'pfi%d' % s)
vorn(b, -XI, 0, XI, 2.60, -.10, 'rollo', 'rollladen')
qk(b, -XI, 2.60, -.16, XI, 2.72, .03, 'rollo', 'hlr', 'kasten')
vorn(b, -X, 2.72, X, HE, .0, PF, 'sturz0')

# ---------- Erdgeschoss der Villa: Stellplatz unter dem Haus, Hauseingang, Fenster mit Gitter ----------
for i in range(2):
    PT = 2.6          # so tief steht das Erdgeschoss zurück
    b = K.teil('eg_stellplatz' + ('', '_b')[i], 'eg', art='tor', gewicht=(2.2, 1.6)[i], familie='villa', einmal=0, vorn=1, **VOLL)
    yd = 2.95          # Unterkante der Decke
    for s in (-1, 1):          # Stützen, unten gelb-schwarz gestreift
        x0, x1 = (X - .22, X) if s > 0 else (-X, -X + .22)
        for y0, y1, m in ((0, .24, 'warngelb'), (.24, .48, 'warnschwarz'), (.48, .72, 'warngelb'), (.72, .96, 'warnschwarz'), (.96, yd, PF)):
            vorn(b, x0, y0, x1, y1, 0, m, 'st%d%s' % (s, m))
            seite(b, s * (X - .22), y0, y1, -.40, 0, m, -s, 'sti%s' % m)
        seite(b, s * (X - .001), 0, yd, -PT, -.40, 'beton', -s, 'pseite')
    liegt(b, -X, X, .012, -PT, 0, 'beton', 1, 'pboden')
    liegt(b, -X, X, yd, -PT, 0, 'beton', -1, 'pdecke')
    vorn(b, -X, yd, X, HE, 0, 'laib', 'psturz')
    vorn(b, -X, .012, X, yd, -PT, 'beton', 'pwand')
    for x in (-1.28, 1.22):          # weiße Linien des Stellplatzes
        liegt(b, x, x + .07, .018, -PT + .2, -.05, 'pvc', 1, 'linie')
    b.quader(-.85, .012, -PT + .45, .85, .13, -PT + .60, 'warngelb', ohne='uh')          # Radstopper
    b.quader(-.45, yd - .07, -1.35, .45, yd - .005, -1.18, 'pvc', ohne='o')          # Leuchte
    if i:          # Tür zum Treppenhaus ganz hinten, Schild am Sturz
        b.quader(-.50, .012, -PT, .50, 2.12, -PT + .03, 'alu', ohne='hu')
        vorn(b, -.44, .06, .44, 2.06, -PT + .034, 'glas_b', 'ptuer')
        b.quader(-.41, yd + .19, 0, .41, yd + .45, .03, 'metall', ohne='hv')
        vorn(b, -.40, yd + .20, .40, yd + .44, .03, druck('park', 'x', -.40, .40, yd + .20, yd + .44, rau=.4, dichte=.8), 'park')
    else:          # Roller-Bügel und Mülltonnen an der Rückwand
        for x, m in ((-.95, 'stahltuer'), (-.35, 'metall')):
            b.quader(x - .24, .05, -PT + .05, x + .24, .92, -PT + .42, m, ohne='uh')

for i in range(3):
    W, H = ((1.35, 2.25), (1.50, 2.25), (1.10, 2.20))[i]
    LO = loch(W, H)
    b = K.teil('eg_haustuer' + ('', '_b', '_c')[i], 'eg', art='tuer', loch=LO, sitz=.15, gewicht=2, boden=1, breit=1, bank=0)
    b.quader(-W / 2 - .25, -.15, -.30, W / 2 + .25, 0, .36, PF, ohne='hu')
    b.laibung(LO, .24, PF, unten=False)
    vorn(b, -W / 2, 0, W / 2, H, -.24, 'daemmer')
    for s in (-1, 1):
        b.quader(s * (W / 2 + .13) - .13, 0, 0, s * (W / 2 + .13) + .13, H + .30, .06, PF, ohne='hu')
    b.quader(-W / 2, H, 0, W / 2, H + .30, .06, PF, ohne='hlr')
    m = ('edelstahl', 'eisen', 'stahltuer')[i]
    if i < 2:
        vorn(b, -W / 2, 0, W / 2, H, -.18, 'glas_b', 'htglas')
        for x in (-W / 2, -.03, W / 2 - .06):
            b.quader(x, 0, -.18, x + .06, H, -.13, m, ohne='hou')
        b.quader(-W / 2 + .06, 0, -.18, W / 2 - .06, .12, -.14, m, ohne='hulr')
        b.stab((.09, .85, -.11), (.09, 1.35, -.11), .025, 'edelstahl')
        vorn(b, -.45, H + .03, .45, H + .27, .064, druck('haus%d' % i, 'x', -.45, .45, H + .03, H + .27, rau=.4, dichte=.9), 'name')
        b.quader(-W / 2 - .40, H + .42, 0, W / 2 + .40, H + .56, .85, 'laib', ohne='h')
    else:          # Blechtor des Hanghauses mit Ziegeldächlein
        vorn(b, -W / 2, 0, W / 2, H, -.14, 'stahltuer', 'tor')
        for q in range(2):
            u = -W / 2 + q * W / 2
            rahmen(b, u + .01, .02, u + W / 2 - .01, H - .02, -.14, -.10, .05, 'stahltuer', key='torr')
            for y in (.75, 1.45):
                b.quader(u + .06, y, -.14, u + W / 2 - .06, y + .05, -.105, 'stahltuer', ohne='hlr')
        b.quader(-W / 2 - .30, H + .34, 0, W / 2 + .30, H + .42, .55, 'stahltuer', ohne='h')


def fenster(name, rolle, W, H, sitz, gewicht, rahmen_='pvc', glas='glas', nx=2, bank_=PF, **meta):
    LO = loch(W, H)
    b = K.teil(name, rolle, loch=LO, sitz=sitz, gewicht=gewicht, **meta)
    b.laibung(LO, .12, 'laib', unten=False)
    b.quader(-W / 2 - .06, -.07, -.12, W / 2 + .06, 0, .06, bank_, ohne='h')
    b.fenster(LO, .08, rahmen_, glas, nx=nx, ny=1, rb=.05)
    return b


b = fenster('eg_fenster', 'eg', 1.50, 1.35, 1.05, 1.6, art='fenster')
b.gitter(-.75, 0, .75, 1.35, -.02, 11, 2, 'edelstahl', d=.014)
b = fenster('eg_fenster_k', 'eg', .80, .80, 1.55, 1.0, nx=1, art='fenster')
b.gitter(-.40, 0, .40, .80, -.02, 6, 1, 'edelstahl', d=.014)

# ---------- Obergeschosse ----------
# Villa: Schiebefenster, Bad, tiefes Fenster mit Geländer, verglaste Loggia
fenster('og_fenster', 'og', 1.80, 1.35, .90, 3, familie='villa')
fenster('og_fenster_v', 'og', 1.80, 1.35, .90, 1.6, glas='glas_v', familie='villa')
fenster('og_klein', 'og', .75, .60, 1.55, .9, nx=1, familie='villa')
b = fenster('og_gelaender', 'og', 1.70, 1.75, .45, 1.4, familie='villa')
for y in (.08, .62):
    b.stab((-.85, y, .07), (.85, y, .07), .03, 'edelstahl')
for i in range(11):
    b.stab((-.78 + i * 1.56 / 10, .08, .07), (-.78 + i * 1.56 / 10, .62, .07), .014, 'edelstahl')
b = fenster('og_loggia', 'og', 2.55, 1.75, .55, 2.2, glas='glas_v', nx=4, familie='villa')
b.quader(-1.275, .52, -.112, 1.275, .57, -.074, 'pvc', ohne='hlr')
# Hanghaus: kleine Fenster, eins mit Blechdächlein
fenster('og_hang', 'og', 1.40, 1.10, 1.0, 2, familie='hang')
fenster('og_hang_k', 'og', .70, .60, 1.5, 1, nx=1, familie='hang')
b = fenster('og_hang_d', 'og', 1.40, 1.10, 1.0, 1.4, 'alu', familie='hang')
b.quader(-.90, 1.22, 0, .90, 1.27, .42, 'stahltuer', ohne='h')
b.gitter(-.70, 0, .70, 1.10, -.02, 9, 1, 'edelstahl', d=.014)
# Geschäftshaus: breites Fensterband, Buchstaben auf den Scheiben
for i in range(5):
    W, H = 2.70, 1.45
    b = fenster('og_breit' + ('', '_b', '_f0', '_f1', '_f2')[i], 'og', W, H, .72, (2.2, 1.6, .5, .5, .5)[i], 'alu', ('glas', 'glas_b', 'glas_b', 'glas_b', 'glas_b')[i], nx=3, familie='breit', **({} if i < 2 else {'wort': 'film%d' % (i - 2), 'vorn': 1, 'fern': 1}))
    b.quader(-W / 2, .40, -.112, W / 2, .44, -.074, 'alu', ohne='hlr')
    if i > 1:
        w = FILM[i - 2][0]
        for j in range(len(w)):
            cx = (j - 1) * W / 3 if len(w) == 3 else (j - .5) * W / 3 * 2
            vorn(b, cx - .28, .62, cx + .28, 1.18, -.100, druck('f_%d%d' % (i - 2, j), 'x', cx - .28, cx + .28, .62, 1.18, rau=.3, schmutz=.1, dichte=.8), 'film%d%d' % (i, j))

# ---------- Wohnscheibe ----------
AVOLL = dict(voll=1, breite=AW, loch=[(-AX, 0), (AX, 0), (AX, AG), (-AX, AG)], bank=0)
for i in range(3):          # verglaster Balkon über die ganze Feldbreite
    b = K.teil('og_apt' + ('', '_b', '_c')[i], 'og', art='fenster', gewicht=(2.4, 1.6, .9)[i], familie='apt', **AVOLL)
    g = ('glas', 'glas_v', 'glas_b')[i]
    for s in (-1, 1):          # Schotten zwischen den Wohnungen
        x0, x1 = (AX - .11, AX) if s > 0 else (-AX, -AX + .11)
        vorn(b, x0, 0, x1, AG, .10, 'laib', 'aschott')
        seite(b, s * (AX - .11), 0, AG, -.16, .10, 'laib', -s, 'aschotti')
        seite(b, s * AX, 0, AG, 0, .10, 'laib', s, 'aschotta')
    vorn(b, -AX + .11, -.0, AX - .11, .42, 0, 'laib', 'abrust')
    liegt(b, -AX + .11, AX - .11, .42, -.16, 0, 'laib', 1, 'abank')
    vorn(b, -AX + .11, 2.56, AX - .11, AG, 0, 'laib', 'asturz')
    liegt(b, -AX + .11, AX - .11, 2.56, -.16, 0, 'laib', -1, 'asturzu')
    vorn(b, -AX + .11, .42, AX - .11, 2.56, -.13, g, 'aglas%d' % i)
    for q in range(5):
        x = -AX + .11 + q * (2 * AX - .22 - .055) / 4
        qk(b, x, .42, -.13, x + .055, 2.56, -.08, 'pvc', 'hou', 'aprof')
    for y, t in ((.42, .06), (1.18, .045), (2.50, .06)):
        qk(b, -AX + .11, y, -.13, AX - .11, y + t, -.085, 'pvc', 'hlr', 'aquer')
    if i != 1:          # Geländer vor den Scheiben
        b.stab((-AX + .11, 1.22, .03), (AX - .11, 1.22, .03), .04, 'edelstahl')
        for q in range(7):
            x = -AX + .30 + q * (2 * AX - .60) / 6
            b.stab((x, .42, .03), (x, 1.22, .03), .022, 'edelstahl')
b = fenster('og_apt_seite', 'og', 1.40, 1.30, .95, 1.5, bank_='laib', familie='aptseite', vorn=-1)
b = fenster('og_apt_seite_k', 'og', .80, .70, 1.45, 1, nx=1, bank_='laib', familie='aptseite', vorn=-1)
b = K.teil('eg_apt_tuer', 'eg', art='tuer', loch=loch(2.2, 2.4), sitz=.10, gewicht=2, boden=1, breit=1, bank=0)          # Hauseingang mit breitem Vordach
b.laibung(loch(2.2, 2.4), .4, 'laib', unten=False)
vorn(b, -1.1, 0, 1.1, 2.4, -.36, 'glas_b', 'aptglas')
for x in (-1.1, -.56, -.03, .50, 1.04):
    b.quader(x, 0, -.36, x + .06, 2.4, -.31, 'alu', ohne='hou')
b.quader(-1.04, 2.05, -.36, 1.04, 2.11, -.315, 'alu', ohne='hlr')
b.quader(-1.55, 2.62, 0, 1.55, 2.86, 1.5, 'laib', ohne='h')
b.quader(-1.45, -.10, 0, 1.45, .0, 1.4, PF, ohne='hu')
for s in (-1, 1):
    b.quader(s * 1.38 - .11, 0, 1.18, s * 1.38 + .11, 2.62, 1.40, 'laib', ohne='ou')
b = fenster('eg_apt_fenster', 'eg', 2.6, 1.45, .95, 2.5, nx=4, bank_='laib', art='fenster')
b = fenster('eg_apt_fenster_k', 'eg', 1.40, 1.30, .95, 1.2, bank_='laib', art='fenster', glas='glas_v')

# ---------- Außentreppe: offene Betontreppe in einer Spalte der Schauseite ----------
ET = 1.25


def treppenhaus(name, art, h, tuer=0):
    b = K.teil(name, 'erker', art=art, breite=BW, loch=[(-X, 0), (X, 0), (X, h), (-X, h)], kern=0, **({'tuer': 1} if tuer else {}))
    d = .14
    # Rückwand mit Wohnungstür, Seitenwangen, Podest
    vorn(b, -X, 0, X, h, .02, 'laib', 'trueck%d' % tuer)
    if not tuer:
        b.quader(X - 1.20, .0, .02, X - .30, 2.05, .05, 'stahltuer', ohne='hu')
    for s in (-1, 1):
        x0, x1 = (X - .16, X) if s > 0 else (-X, -X + .16)
        b.quader(x0, 0, ET - .16, x1, h, ET, 'laib', ohne='ou')
    if not tuer:
        b.quader(-X + .001, -d, .02, X - .001, 0, ET, 'beton', ohne='h')
        vorn(b, -X + .16, 0, X - .16, .98, ET - .02, 'laib', 'tbrust')          # gemauerte Brüstung zur Straße
        Q(b, [(X - .16, 0, ET - .12), (-X + .16, 0, ET - .12), (-X + .16, .98, ET - .12), (X - .16, .98, ET - .12)], 'laib', 'tbrusth')
        liegt(b, -X + .16, X - .16, .98, ET - .12, ET - .02, PF, 1, 'tkrone')
    # Lauf: schräge Platte mit Stufen darüber
    n = 9
    x0, x1, y1 = -X + .25, X - .55, h - d
    for q in range(n):
        u, v = x0 + (x1 - x0) * q / n, x0 + (x1 - x0) * (q + 1) / n
        y = y1 * (q + 1) / n
        vorn_ = [(u, y - .30, .92), (v, y - .30 + y1 / n, .92), (v, y, .92), (u, y, .92)]
        Q(b, vorn_, 'beton', 'tstufe')
        liegt(b, u, v, y, .10, .92, 'beton', 1, 'ttritt')
    Q(b, [(x0, y1 / n - .30, .92), (x0, y1 / n - .30, .10), (x1, y1 / n - .30 + y1, .10), (x1, y1 / n - .30 + y1, .92)], 'beton', 'tunter')
    for q in range(5):          # Handlauf
        x = x0 + (x1 - x0) * q / 4
        y = y1 * (q + .5) / 4.6
        b.stab((x, y, .90), (x, min(h - .05, y + .85), .90), .025, 'edelstahl')
    g = lambda t: min(h - .05, y1 * (4 * t + .5) / 4.6 + .85)
    for q in range(4):
        duennstab(b, (x0 + (x1 - x0) * q / 4, g(q / 4), .90), (x0 + (x1 - x0) * (q + 1) / 4, g((q + 1) / 4), .90), .04, 'edelstahl')
    return b


treppenhaus('erker_treppe', 'og', OG)
treppenhaus('erker_treppe_eg', 'eg', HE, 1)
b = K.teil('erkerdach_treppe', 'erkerdach', breite=BW)
b.quader(-X - .08, 0, 0, X + .08, .16, ET + .12, 'beton', ohne='h')

# ---------- Gesimse, Sockel ----------
b = K.teil('sims', 'sims', breite=2.0)
b.profil([(0, -.16), (.06, -.16), (.06, .02), (0, .02)], 0, 2.0, PF)
b = K.teil('band', 'band', breite=2.0)
b.profil([(0, -.12), (.035, -.12), (.035, .10), (0, .10)], 0, 2.0, 'laib')
b = K.teil('sockel', 'sockel', breite=2.0, boden=1)
b.profil([(.04, 0), (.04, .62), (0, .64)], 0, 2.0, PF)

# ---------- Schilder ----------
for i, (w, _, _) in enumerate(OBEN):
    b = K.teil('anbau_schild_oben_%d' % i, 'anbau', platz='mitte', an=['breit'], geschosse='og', hoehe=2.28, anteil=.17, einmal=1, vorn=1, beiLaden=1, fern=1, wort=w)
    schildkasten(b, 'o_%d' % i, -OW / 2, 0, OW / 2, OH, .0, .16 + .008 * (i % 4), dichte=.8)
for i, tu in enumerate(TUERME):
    n = len(tu)
    b = K.teil('anbau_ausleger_turm_%d' % i, 'anbau', platz='rand', hoehe=0, anteil=round(1 / (len(TUERME) - i) * .95, 3), einmal=1, vorn=1, beiLaden=1, ab=2 if n < 4 else 3, wort='turm%d' % i, gruppe='turm')
    y0 = 3.75 + .06 * (i % 3)
    nasenschild(b, 't_%d' % i, .20, .20 + TW_, y0, y0 + TH_ * n, .16)
for n in NUMMERN:
    b = K.teil('anbau_schild_nr_%d' % n, 'anbau', platz='mitte', an=['tuer'], hoehe=1.95, anteil=.5, einmal=1, vorn=1, beiLaden=0, wort=0)
    vorn(b, -1.28, 0, -1.0, .20, .012, druck('nr_%d' % n, 'x', -1.28, -1.0, 0, .20, rau=.3, schmutz=.25, dichte=1.3))
    b.quader(-1.28, 0, 0, -1.0, .20, .0118, 'metall', ohne='hv')
for i, n in enumerate(DONG):          # Nummer der Wohnscheibe, aufgemalt
    b = K.teil('anbau_schild_dong_%d' % n, 'anbau', platz='grenze', geschosse='og', hoehe=.85, anteil=.8, ab=5, einmal=1, vorn=-1, beiLaden=0, fern=1, wort='dong%d' % n)
    k = K._neu('dong%d' % n, 'wand', .5)
    k.fertig(druck.farbe(k, 'dong_%d' % n, k.spanne(k.x, -1., 1., 0, 1), k.spanne(k.y, 0, 1.5, 0, 1)), .8, None)
    vorn(b, -1., 0, 1., 1.5, .012, 'dong%d' % n)

# ---------- Was sonst an der Wand hängt ----------
b = K.teil('anbau_klima', 'anbau', platz='fenster', hoehe=-.80, anteil=.30, geschosse='og')
klima(b, .10, 0)
b.stab((-.36, .30, .03), (-.36, .78, .03), .035, 'pvc')
b = K.teil('anbau_rohr', 'anbau', platz='rand', dehnen=1, anteil=.7)
b.stab((0, 0, .09), (0, 6., .09), .10, 'pvc')
for y in (.6, 2.4, 4.2, 5.8):
    b.quader(-.065, y, 0, .065, y + .05, .15, 'pvc', ohne='h')
b = K.teil('anbau_gasrohr', 'anbau', platz='grenze', geschosse='alle', hoehe=0, anteil=.14, vorn=0)          # gelbe Gasleitung mit Zähler
b.stab((0, .0, .10), (0, 2.9, .10), .04, 'gasgelb')
for y in (.5, 2.3):
    b.quader(-.04, y, 0, .04, y + .03, .13, 'eisen', ohne='h')
b.quader(.05, 1.1, .03, .27, 1.38, .19, 'klima', ohne='h')
b.stab((.0, 1.44, .10), (.16, 1.44, .10), .028, 'gasgelb')
b = K.teil('lauf_kabel', 'lauf', breite=3.2, ebene=[1], anteil=.5, ab=2, ecke=0, kern=0, vorn=1)
for i, (y, d) in enumerate(((.10, .022), (.045, .016), (.15, .014))):
    p = [(3.2 * q / 4, y - .05 * math.sin(math.pi * q / 4) * (1 + i), .05 + .012 * i) for q in range(5)]
    for u, v in zip(p, p[1:]):
        b.stab(u, v, d, 'kabel')
b = K.teil('anbau_topf', 'anbau', platz='mitte', an=['tuer', 'fenster', 'eg_kaffee', 'eg_blumen', 'eg_tee'], hoehe=0, anteil=.25)
b.dreh([(.095, 0), (.13, .20), (.142, .235), (.115, .235), (.11, .20), (0, .20)], -1.22, .30, 8, 'ton')
strauch(b, -1.22, .42, .30, .20, 30, 'blatt_h', 3, 1.1)
alltag(ALLE, ['tuer'], .14, klima_seite=.4)

# ---------- Dach ----------
def huette(name, art, w, t, h, wand, dachm, gewicht):
    """Dachhütte: Treppenaufgang oder kleine Dachwohnung (Oktap)"""
    b = K.teil(name, 'dach', art=art, nur='flach', gewicht=gewicht)
    b.quader(-w / 2, 0, -t / 2, w / 2, h, t / 2, wand, ohne='uo')
    b.quader(-w / 2 - .2, h, -t / 2 - .2, w / 2 + .2, h + .14, t / 2 + .2, dachm)
    b.quader(-w / 2 + .35, 0, t / 2, -w / 2 + 1.25, 2.02, t / 2 + .03, 'metall', ohne='hu')
    vorn(b, -w / 2 + .42, .06, -w / 2 + 1.18, 1.95, t / 2 + .034, 'stahltuer')
    if w > 3:
        b.quader(w / 2 - 1.9, .85, t / 2, w / 2 - .45, 2.0, t / 2 + .04, 'pvc', ohne='h')
        for q in range(2):
            vorn(b, w / 2 - 1.84 + q * .69, .91, w / 2 - 1.24 + q * .69, 1.94, t / 2 + .045, 'glas', 'huettenglas')
    return b


huette('dach_aufgang', 'aufgang', 2.8, 2.6, 2.4, 'huettenwand', 'beton', 1.2)
huette('dach_oktap', 'aufbau', 4.4, 3.4, 2.45, 'huettenwand', 'beton', .7)
for nm, f_, gw in (('gelb', (.60, .38, .04), 1.5), ('blau', (.05, .18, .42), 1.8)):          # Wassertank aus Kunststoff auf Betonsockel
    K.farbton('tank_' + nm, f_, rau=.5, schmutz=.5, var=.1)
    b = K.teil('dach_tank_' + nm, 'dach', art='tank', nur='flach', gewicht=gw, kernton='#c08a1c' if nm == 'gelb' else '#2a6aa8')
    b.quader(-.85, 0, -.85, .85, .30, .85, 'beton', ohne='u')
    b.dreh([(.70, 0)] + [(r, y) for i in range(3) for r, y in ((.70, .36 * i + .12), (.74, .36 * i + .17), (.74, .36 * i + .30), (.70, .36 * i + .35))] + [(.70, 1.18), (.52, 1.36), (.22, 1.42), (.22, 1.50), (0, 1.50)], 0, 0, 14, 'tank_' + nm, y0=.30)
b = K.teil('dach_tank', 'dach', art='tank', nur='flach', gewicht=.5)
b.dreh([(.02, 0), (.55, .04), (.55, 1.25), (.42, 1.42), (.10, 1.48), (0, 1.50)], 0, 0, 14, 'edelstahl', y0=.75)
for sx in (-1, 1):
    for sz in (-1, 1):
        b.stab((sx * .42, 0, sz * .42), (sx * .42, .8, sz * .42), .05, 'edelstahl')
b = K.teil('dach_klima', 'dach', art='klima', nur='flach', gewicht=1.2)
for q in range(3):
    b.quader(-1.3 + q * .95, .10, -.18, -1.3 + q * .95 + .78, .92, .18, 'klima')
    b.dreh([(0, 0), (.24, 0), (.24, .012), (0, .012)], -1.3 + q * .95 + .30, .20, 12, 'luefter', y0=.5)
b = K.teil('dach_antenne', 'dach', art='antenne', nur='flach', gewicht=.5, kern=0)
b.stab((0, 0, 0), (0, 2.4, 0), .035, 'metall')
for i in range(6):
    b.stab((-.28 + .02 * i, 2.3, -.4 + i * .15), (.28 - .02 * i, 2.3, -.4 + i * .15), .012, 'metall')
b = K.teil('dach_apt', 'dach', art='aufgang', nur='flach', gewicht=1)          # Aufzugsturm der Wohnscheibe
b.quader(-2.4, 0, -2.2, 2.4, 3.6, 2.2, 'huettenwand', ohne='uo')
b.quader(-2.6, 3.6, -2.4, 2.6, 3.85, 2.4, 'laib')

# ---------- Flächen und Regeln ----------
ziegelkachel('ziegel', 'korea_ziegel', 2.0, 10, 30, (.60, .60, .60), (.43, .42, .39), .010, .14, glatt=.82, wolke=.08, relief=.6, streu_ton=(.12, (.50, .49, .49)))
ziegelkachel('platte', 'korea_platte', 2.4, 4, 6, (.62, .61, .59), (.32, .31, .30), .006, .04, versatz=.5, glatt=.6, wolke=.05, relief=.25)
fotokachel('putz', 'korea_putz', 'plastered_wall', 2.8, hell=.78, grau=.7)
fotokachel('dach', 'korea_dach', 'clean_asphalt', 4.0, hell=.62, grau=1.)
AKZ = ['#3a3834', '#4a3a30', '#2f4438', '#5a5650', '#6a3a2c', '#2c3844']
DACH = {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'dach', 'kamine': 2, 'jeQm': .02, 'attika': .95, 'rand': '#b4b0a8', 'farbe': '#5f8f74', 'farben': ['#5a8c70', '#6a9a80', '#4f8468', '#9a9c94', '#7f9a88']}
sauber = {'abplatzen': 0, 'feucht': .3, 'algen': .03, 'flecken': .10, 'laufspuren': .4}
ROT, BEIGE, GRAU = ['#a8624a', '#9a5644', '#b0705a', '#8c5244'], ['#c8a684', '#bd9a7a', '#d2b394', '#c4a890'], ['#8f8a86', '#7d7a78']
STEIN = ['#e2ddd2', '#d3cec4', '#ece6da', '#c8c4bc']
W_ziegel = {'name': 'ziegel', 'kachel': 'ziegel', **sauber, 'gewicht': 1.7, 'farben': ROT, 'eg': 'platte', 'egAnteil': .5}
W_beige = {'name': 'ziegel_b', 'kachel': 'ziegel', **sauber, 'gewicht': 1.6, 'farben': BEIGE + GRAU, 'eg': 'platte', 'egAnteil': .5}
W_stein = {'name': 'platte', 'kachel': 'platte', **sauber, 'gewicht': 1.8, 'farben': STEIN}
W_putz = {'name': 'putz', 'kachel': 'putz', **sauber, 'gewicht': 1.0, 'farben': ['#ebe7dc', '#dcd6c8', '#e6dcc4', '#d2d2ce'], 'eg': 'platte', 'egAnteil': .5}
GEMEIN = {'edel': 0, 'dg': 0, 'krone': 0, 'balkon': 0, 'glas': {'spiegel': .25}, 'hof': {'fenster': .7}, 'brandwand': {'farbe': '#b8b4aa', 'art': 'putz'}}
R_VILLA = {'feld': [2.8, 3.5], 'geschoss': OG, 'erdgeschoss': HE, 'rand': .4, 'wand': W_ziegel, 'waende': [W_beige, W_stein, W_putz], 'farben': {'wand': ROT, 'akzent': AKZ}, 'dach': DACH, 'haus': {'breite': [9, 14], 'traufsprung': .9},
           'symmetrie': .2, 'band': .3, 'tueren': {'abstand': 12, 'mitte': .3, 'wand': 3.2}, 'erker': {'anteil': .38, 'von': 0, 'bis': 9, 'spalte': 'seite'}, **GEMEIN}
R_LADEN = {'feld': [2.8, 3.6], 'geschoss': OG, 'erdgeschoss': HE, 'rand': .12, 'wand': {**W_stein, 'gewicht': 2.0}, 'waende': [{**W_ziegel, 'gewicht': .9, 'eg': 'platte', 'egAnteil': 1}, {**W_beige, 'gewicht': 1.}, {**W_putz, 'gewicht': 1.5, 'farben': ['#f0eee8', '#dcd6c8', '#c9ccce', '#8a8f94', '#e6dcc4']}],
           'farben': {'wand': STEIN, 'akzent': AKZ}, 'dach': DACH, 'haus': {'breite': [5.6, 9.5], 'traufsprung': 3.4}, 'symmetrie': 0, 'band': .15, 'tueren': {'abstand': 26, 'mitte': 0, 'wand': 3.2, 'anteil': .4}, **GEMEIN}
BUNT = ['#a9cfd6', '#f0d98a', '#e9b7a6', '#b9d8b4', '#8fb4d2', '#f2e6cc', '#d98f7a', '#e8c4d0', '#f4f1e8', '#9ccabc']
R_HANG = {'feld': [2.5, 3.3], 'geschoss': 2.8, 'erdgeschoss': 2.9, 'rand': .4, 'wand': {'name': 'putz', 'kachel': 'putz', 'abplatzen': 0, 'feucht': .45, 'algen': .10, 'flecken': .22, 'laufspuren': .6, 'gewicht': 4, 'farben': BUNT}, 'waende': [{**W_ziegel, 'gewicht': .5, 'egAnteil': 0}],
          'farben': {'wand': BUNT, 'akzent': ['#2f6a9a', '#3f7a5a', '#9a3a2c', '#4a4a48', '#c07a2c']}, 'dach': {**DACH, 'jeQm': .026, 'attika': .7, 'farben': ['#5a9a7a', '#4f8f6f', '#6fa88a', '#8aa89a']}, 'haus': {'breite': [6, 10], 'traufsprung': 1.6},
          'symmetrie': 0, 'band': 0, 'tueren': {'abstand': 9, 'mitte': .2, 'wand': 2.6}, **GEMEIN}
R_APT = {'feld': [3.5, 4.2], 'geschoss': AG, 'erdgeschoss': 3.1, 'rand': .25, 'wand': {'name': 'putz', 'kachel': 'putz', **sauber, 'gewicht': 1, 'laufspuren': .25, 'farben': ['#f4f2ec', '#ece8de', '#f0e8da', '#e4e8ea', '#efe6dc']}, 'waende': [],
         'farben': {'wand': ['#f4f2ec', '#ece8de', '#f0e8da', '#e4e8ea', '#efe6dc'], 'akzent': AKZ}, 'dach': {**DACH, 'jeQm': .003, 'attika': 1.1, 'farben': ['#9aa09a', '#8a9a90', '#a8a8a2']}, 'haus': {'breite': [40, 90], 'traufsprung': 0},
         'symmetrie': .5, 'band': 0, 'tueren': {'abstand': 18, 'mitte': .5, 'wand': 6}, **GEMEIN, 'streuung': 0}
K.regeln = R_VILLA
kw = dict(wand=L_('#c8a684'), akzent=L_(AKZ[0]), feld=BW, eg=HE, og=OG)
T = lambda i: '+anbau_schild_oben_%d' % i
netz_vor = None
schluss(AKZ, [
    ([ALLE[:6], ['og_breit' + T(0), 'og_breit_f0', 'og_breit_b' + T(1), 'og_breit_f1', 'og_breit' + T(2), 'og_breit_f2'], ['og_breit' + T(3), 'og_breit_b' + T(4), 'og_breit' + T(5), 'og_breit' + T(6), 'og_breit_b' + T(7), 'og_breit' + T(8)]], {**kw, 'wand': L_('#e2ddd2'), 'hoehe': 800}),
    ([ALLE[6:12]], {**kw, 'hoehe': 460}), ([ALLE[12:18]], {**kw, 'hoehe': 460}),
    ([['eg_haustuer', 'eg_stellplatz', 'eg_stellplatz_b', 'erker_treppe_eg', 'eg_haustuer_b', 'eg_fenster'], ['og_fenster', 'og_loggia', 'og_fenster_v', 'erker_treppe', 'og_gelaender', 'og_klein'], ['og_fenster', 'og_loggia', 'og_fenster_v', 'erker_treppe', 'og_gelaender', 'og_klein']], {**kw, 'blick': .25, 'hoehe': 800}),
    ([['eg_haustuer_c', 'eg_fenster_k', 'eg_rollladen', 'eg_buero'], ['og_hang', 'og_hang_k', 'og_hang_d', 'og_hang']], {**kw, 'wand': L_('#a9cfd6'), 'akzent': L_('#2f6a9a')}),
    ([['eg_apt_tuer', 'eg_apt_fenster', 'eg_apt_fenster_k'], ['og_apt', 'og_apt_b', 'og_apt_c'], ['og_apt_b', 'og_apt', 'og_apt_b']], {**kw, 'wand': L_('#f4f2ec'), 'feld': AW, 'eg': 3.1, 'og': AG})], PNG, grund=.70)
if os.environ.get('OSTASIEN_ROH'):
    sys.exit()

# ---------- Vier Spielarten aus einem Backgang: gleiches Modell, gleiche Bilder, eigene Regeln und Gewichte ----------
pj = os.path.join(a[1], 'korea.json')
js = json.load(open(pj, encoding='utf-8'))
GRUND = {'sims', 'band', 'sockel', 'anbau_rohr', 'anbau_topf', 'dach_antenne'}
NR = {'anbau_schild_nr_%d' % n for n in NUMMERN}
WOHN = {'eg_haustuer', 'eg_haustuer_b', 'eg_fenster', 'eg_fenster_k'}
ALLT = {'anbau_hocker', 'anbau_schirme', 'anbau_klima_seite', 'anbau_klima', 'anbau_gasrohr', 'lauf_kabel'}
DA = {'dach_aufgang', 'dach_oktap', 'dach_tank_gelb', 'dach_tank_blau', 'dach_tank', 'dach_klima'}
SATZ = {
    'korea_villa': (R_VILLA, GRUND | NR | WOHN | ALLT | DA | {'eg_stellplatz', 'eg_stellplatz_b', 'eg_markt', 'eg_wasch', 'eg_friseur', 'eg_buch', 'eg_back', 'eg_kaffee', 'eg_buero', 'og_fenster', 'og_fenster_v', 'og_klein', 'og_gelaender', 'og_loggia', 'erker_treppe', 'erker_treppe_eg', 'erkerdach_treppe'},
                    {**{'eg_' + k: {'gewicht': .16} for k in ('markt', 'wasch', 'friseur', 'buch', 'back', 'kaffee')}, 'eg_buero': {'gewicht': .12}}),
    'korea_laden': (R_LADEN, GRUND | NR | WOHN | ALLT | DA | set(ALLE) | {'eg_buero', 'eg_rollladen', 'og_breit', 'og_breit_b', 'og_breit_f0', 'og_breit_f1', 'og_breit_f2'} | {'anbau_schild_oben_%d' % i for i in range(len(OBEN))} | {'anbau_ausleger_turm_%d' % i for i in range(len(TUERME))},
                    {'eg_haustuer': {'gewicht': .5}, 'eg_haustuer_b': {'gewicht': .5}, 'eg_fenster': {'vorn': -1}, 'eg_fenster_k': {'vorn': -1}, 'anbau_klima': {'vorn': -1}}),
    'korea_hang': (R_HANG, GRUND | NR | ALLT | DA | {'eg_haustuer_c', 'eg_haustuer', 'eg_fenster', 'eg_fenster_k', 'eg_markt', 'eg_snack', 'og_hang', 'og_hang_k', 'og_hang_d'},
                   {'eg_haustuer': {'gewicht': .5}, 'eg_markt': {'gewicht': .08}, 'eg_snack': {'gewicht': .06}, 'dach_oktap': {'gewicht': .4}, 'dach_tank_blau': {'gewicht': 4}}),
    'korea_apt': (R_APT, {'sims', 'sockel', 'eg_apt_tuer', 'eg_apt_fenster', 'eg_apt_fenster_k', 'og_apt', 'og_apt_b', 'og_apt_c', 'og_apt_seite', 'og_apt_seite_k', 'dach_apt', 'dach_antenne'} | {'anbau_schild_dong_%d' % n for n in DONG}, {})}
for name, (regeln, namen, eigen) in SATZ.items():
    teile = []
    for e in js['teile']:
        if e['name'] in namen:
            e = {**e, **eigen.get(e['name'], {})}
            e.pop('familie', None) if e['rolle'] == 'eg' else None
            teile.append(e)
    fehlt = namen - {e['name'] for e in teile}
    if fehlt:
        print('FEHLT in', name, fehlt)
    stoffe_ = {regeln['wand']['kachel'], *(w['kachel'] for w in regeln['waende']), 'dach', 'putz'}
    json.dump({**js, 'name': name, 'glb': 'korea', 'regeln': regeln, 'kacheln': {k2: v for k2, v in js['kacheln'].items() if k2 in stoffe_}, 'teile': teile}, open(os.path.join(a[1], name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(teile), sum(e['dreiecke'] for e in teile)))
os.remove(pj)
