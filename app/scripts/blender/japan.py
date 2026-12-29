# Bausatz Japan: Wohn- und Geschäftsstraßen der Gegenwart. Schmale Häuser mit Kleinmosaik, Schiebefenster aus Aluminium,
# Balkonreihen mit Wäschestangen und Futons, Klimageräte, senkrechte Leuchtschilder, Getränkeautomaten, Rollläden, Zähler.
# Aus einem Backgang entstehen zwei Sätze, die sich Teilebild und flache Fernstufe teilen:
#   japan       Geschosshäuser und Ladenstraßen (Flachdach mit Brüstung, Wassertank, Klimageräte)
#   japan_haus  frei stehende Wohnhäuser (Plattenverkleidung, flaches Walmdach mit dunklen Ziegeln, Antenne)
# Aufruf: blender -b --factory-startup -P japan.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
# Umgebung: RAMPE_SCHNELL=1 halbe Auflösung zum Ausprobieren, JAPAN_MITTEL=1 volle Auflösung mit einem Viertel der Proben,
#           JAPAN_CPU=1 auf dem Prozessor statt auf der Grafikkarte backen, JAPAN_BOGEN=1 nur den Schilderbogen malen, RAMPE_BILANZ=1 nur die Flächenbilanz ausgeben
import bpy, math, os, sys, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import japan_hilfen as jh   # vor dem ersten Bausatz: Packen und Backen laufen über die Hülle
from japan_hilfen import kopie
from rampe import Bausatz, argumente, bogen, schreibe_glb, lade, schreibe, halb, von_srgb, nach_srgb

a = argumente()
SCHNELL = bool(os.environ.get('RAMPE_SCHNELL'))
os.makedirs(a[1], exist_ok=True)


def male_bogen(pfad, lib):
    sd = os.path.join(lib, 'schrift')
    B = jh.Bogen(pfad, {'maru': os.path.join(sd, 'KosugiMaru-Regular.ttf'), 'eck': os.path.join(sd, 'Kosugi-Regular.ttf'), 'pinsel': os.path.join(sd, 'YujiSyuku-Regular.ttf')}, seite=14.4, px=3072 if SCHNELL else 7168)
    rnd = random.Random(7)
    W, S, R, BL, GE, GR = '#f1efe8', '#1a1a1c', '#b3261e', '#1d4f91', '#f0c419', '#1f5a3c'

    # Außengerät einer Klimaanlage: Lüftergitter links, Lamellen rechts
    B.feld('ac', .78, .55, '#d5d2c7')
    B.kreis(.29, .275, .225, '#2a2c2e')
    for r in (.20, .16, .12, .08):
        B.kreis(.29, .275, r, '#6a6d70', r - .007)
    B.recht(.07, .269, .44, .012, '#6a6d70')
    B.recht(.284, .055, .012, .44, '#6a6d70')
    B.kreis(.29, .275, .045, '#8c8f91')
    for i in range(11):
        B.recht(.58, .10 + i * .036, .15, .012, '#8a887f')
    B.recht(.58, .035, .09, .035, '#eeeeea')
    B.recht(.0, .0, .78, .018, '#aaa79c')

    # Getränkeautomaten: Auslage mit drei Reihen Flaschen und Dosen, Preisleiste mit blauen (kalt) und roten (warm) Tasten
    def automat(name, korpus, feld, wort, wortfarbe):
        B.feld(name, 1.0, 1.83, korpus)
        B.recht(.05, .90, .90, .86, '#2b2d30')
        B.recht(.065, .915, .87, .83, '#e8ebea')
        sorten = ['#3f7d3a', '#2f6b2c', '#c9a227', '#5a3a22', '#1c1c1e', '#d9d9d4', '#7fb6d9', '#c8442c', '#e7dfc4', '#8a5a2b', '#3a5ea8', '#e9b3bf']
        for r in range(3):
            y = 1.50 - r * .275
            for i in range(9):
                x, f, hoch = .085 + i * .094, rnd.choice(sorten), rnd.random() < .55
                B.recht(x, y, .066, .175 if hoch else .125, f)
                B.recht(x, y + .04, .066, .05, rnd.choice(['#f3f1ea', '#e8d9a0', '#f3f1ea', '#d94f38', '#28452a']))
                if hoch:
                    B.recht(x + .02, y + .175, .026, .022, '#f3f3f0')
                B.recht(x + .012, y - .052, .042, .026, BL if (r * 9 + i) % 27 < 19 else R)
            B.recht(.065, y - .062, .87, .008, '#b9bcbd')
        B.recht(.05, .56, .55, .30, feld)
        B.text(wort, .325, .71, .15, wortfarbe, 'maru', .012, breite=.48)
        B.recht(.64, .56, .31, .30, '#33363a')
        B.recht(.68, .78, .13, .05, '#55664a')
        B.recht(.86, .77, .05, .012, '#c9cbcc')
        B.recht(.68, .66, .11, .022, '#111214')
        B.kreis(.88, .65, .028, '#9a9c9e')
        B.recht(.07, .21, .86, .26, '#17181b')
        B.recht(.09, .23, .82, .20, '#2b2f35')
        B.recht(0, 0, 1.0, .13, '#85888a')
    automat('automat_a', '#e9e8e2', BL, 'つめたい', W)
    automat('automat_b', '#b9322a', '#f2efe6', '100円', R)

    # Senkrechte Leuchtschilder mehrerer Mieter: jedes Schild andere Mieter, andere Länge
    def mieter(name, felder, h1):
        h, H = h1, h1 * len(felder)
        B.feld(name, .5, H, '#2a2a2c')
        for i, (wort, grund, farbe, stock) in enumerate(felder):
            y = H - (i + 1) * h
            B.recht(.02, y + .02, .46, h - .04, grund)
            n = len(wort)
            g = min(.34, (h - .22) / (n * 1.04))
            B.text(wort, .25, y + h / 2 + .05, g, farbe, 'maru', .012, senkrecht=True, zeile=.96)
            B.text(stock, .25, y + .085, .085, farbe, 'eck', .01)
    LI, OR, TU = '#6a2f6e', '#d9731a', '#1c6d78'
    for i, (h1, felder) in enumerate(SCHILDER):
        mieter('schild_%d' % (i + 1), [(w, {'W': W, 'S': S, 'R': R, 'B': BL, 'G': GE, 'N': GR, 'L': LI, 'O': OR, 'T': TU}[g], {'W': W, 'S': S, 'R': R, 'B': BL, 'G': GE, 'N': GR, 'L': LI, 'O': OR, 'T': TU}[f], st) for w, g, f, st in felder], h1)

    # Aushänge im Fenster des Maklers: Blätter mit Grundriss, ein paar Zeilen und dem Preis in Rot
    B.feld('aushang', .96, 1.3, '#1d2226')
    for i in range(3):
        for j in range(4):
            x, y = .02 + i * .315, .02 + j * .32
            B.recht(x, y, .29, .295, '#f4f2ea')
            B.recht(x, y + .255, .29, .04, rnd.choice([R, BL, GR, '#e07b1a']))
            B.recht(x + .02, y + .10, .13, .13, '#3a3d40')
            B.recht(x + .028, y + .108, .114, .114, '#f4f2ea')
            B.recht(x + .028 + rnd.choice([.04, .06, .075]), y + .108, .008, .114, '#3a3d40')
            B.recht(x + .028, y + .15 + rnd.choice([0, .02]), .06, .008, '#3a3d40')
            for q in range(3):
                B.recht(x + .17, y + .21 - q * .035, .07 + .03 * ((i + j + q) % 2), .012, '#6a6c6e')
            B.recht(x + .17, y + .10, .10, .028, R)
            B.recht(x + .02, y + .03, .25, .012, '#8a8c8e')
            B.recht(x + .02, y + .055, .19, .012, '#8a8c8e')

    # Ladenschilder quer über der Tür
    B.feld('laden_a', 2.3, .42, W)
    B.recht(0, 0, 2.3, .05, BL)
    B.recht(0, .37, 2.3, .05, BL)
    B.text('クリーニング', 1.15, .21, .25, BL, 'maru', .014, breite=2.0)
    B.feld('laden_b', 2.3, .42, GR)
    B.text('青果', .62, .21, .30, W, 'maru', .016)
    B.text('やさい・くだもの', 1.58, .21, .14, GE, 'maru', .012, breite=1.25)
    B.feld('laden_c', 2.3, .42, R)
    B.text('中華そば', .92, .21, .29, W, 'maru', .016, breite=1.5)
    B.recht(1.74, .06, .46, .30, GE)
    B.text('定食', 1.97, .21, .19, R, 'maru', .014)
    B.feld('laden_d', 2.3, .42, '#d8d2bf')
    B.text('文具・書籍', 1.15, .21, .26, '#5a4a3a', 'eck', .012, breite=1.9)
    B.feld('laden_e', 2.3, .42, '#ece7d8')
    B.recht(.07, .06, .30, .30, GR)
    B.text('住', .22, .21, .21, W, 'maru', .016)
    B.text('不動産', 1.02, .21, .27, '#1c3f7a', 'maru', .016)
    B.text('賃貸・売買', 1.83, .21, .12, R, 'maru', .012, breite=.8)
    B.feld('laden_f', 2.3, .42, W)
    for i, f in enumerate((R, W, BL)):
        B.recht(i * .07, 0, .07, .42, f)
        B.recht(2.09 + i * .07, 0, .07, .42, f)
    B.text('理容', .86, .21, .28, BL, 'maru', .016)
    B.text('カット', 1.60, .21, .16, R, 'maru', .012, breite=.7)
    B.feld('laden_g', 2.3, .42, '#e9efe6')
    B.recht(.0, .0, .42, .42, GR)
    B.recht(.17, .08, .08, .26, W)
    B.recht(.08, .17, .26, .08, W)
    B.text('薬局', .92, .21, .29, GR, 'maru', .016)
    B.text('処方せん受付', 1.72, .21, .13, S, 'maru', .012, breite=.95)
    B.feld('laden_h', 2.3, .42, '#6b4329')
    B.text('手づくりパン', 1.15, .21, .25, '#f0e2c2', 'maru', .014, breite=1.9)
    B.feld('laden_i', 2.3, .42, '#f0ebdc')
    B.text('生花', .58, .21, .29, '#a8345c', 'maru', .016)
    B.text('花束・鉢植え', 1.58, .21, .14, GR, 'maru', .012, breite=1.2)
    B.feld('laden_j', 2.3, .42, '#2d3a4a')
    B.text('金物・工具', 1.15, .21, .26, '#e8dfc6', 'eck', .012, breite=1.9)
    B.feld('laden_k', 2.3, .42, '#241d19')
    B.text('焼鳥', .60, .21, .31, '#e9c87a', 'pinsel', .014)
    B.text('居酒屋', 1.62, .21, .25, W, 'pinsel', .014)
    B.feld('laden_l', 2.3, .42, '#b08a5e')
    B.text('手打ちそば', 1.15, .21, .29, '#1c1512', 'pinsel', .014, breite=1.9)
    # weitere Namen auf bekannten Bauformen: in einer Ladenstraße hängt dasselbe Schild erst nach 60 m wieder
    for feld_, grund, wort, xw, gr, farbe, schrift, klein, fk in (
            ('m', '#f3efe6', '洋品店', .70, .26, '#7a2f3f', 'maru', '婦人服・紳士服', '#5a4a3a'), ('n', '#2f4a3c', '喫茶', .55, .29, '#f0e6cf', 'maru', 'コーヒー・軽食', '#e3c98a'), ('o', '#e7e2d2', '時計・メガネ', .84, .22, '#1c3f7a', 'maru', '修理', R),
            ('p', '#7a2f2a', '靴・かばん', .80, .23, '#f3ead6', 'maru', '修理・合かぎ', GE), ('q', '#efe6cf', '和菓子', .72, .28, '#4a2a1e', 'pinsel', '団子・大福', '#8a3a2a'), ('r', '#f4e9ee', '美容室', .70, .26, '#8a3f63', 'maru', 'カット・パーマ', '#6b5a62'),
            ('s', '#d9dfdc', '日用品', .70, .26, '#23525a', 'maru', '荒物・金物', '#3a3f42'), ('t', '#22304a', 'うどん', .70, .29, W, 'pinsel', '手打ち', '#e8c25a'), ('u', '#c9a676', '寿司', .55, .31, '#1c1512', 'pinsel', '出前承ります', '#7a1f1a'),
            ('v', '#d8472f', 'くだもの', .80, .25, W, 'maru', '贈答用', '#ffe9a0')):
        B.feld('laden_' + feld_, 2.3, .42, grund)
        B.text(wort, xw, .21, gr, farbe, schrift, .014, breite=1.3)
        B.text(klein, 1.83, .21, .12, fk, 'maru', .010, breite=.8)
    B.feld('noren_u', 1.56, .52, '#e9e2cf')
    for j, z in enumerate('うどん'):
        B.text(z, .26 + j * .52, .24, .36, '#7a2f2a', 'pinsel', .014)
    B.feld('noren_i', 1.56, .52, '#27345a')
    for j, z in enumerate('居酒屋'):
        B.text(z, .26 + j * .52, .24, .34, '#ece6d6', 'pinsel', .014)
    B.feld('noren_s', 1.56, .52, '#e4dcc6')
    for j, z in enumerate('そば処'):
        B.text(z, .26 + j * .52, .24, .36, '#27345a', 'pinsel', .014)
    B.feld('noren_r', 1.56, .52, '#a3241c')        # Nudelküche: rot mit weißem Mäanderband
    for i in range(13):
        x = .012 + i * .12
        for q in ((0, 0, .09, .012), (0, 0, .012, .06), (0, .048, .066, .012), (.054, .024, .012, .036), (.03, .024, .036, .012)):
            B.recht(x + q[0], .42 + q[1], q[2], q[3], W)
    for j, z in enumerate('中華'):
        B.text(z, .26 + j * 1.04, .20, .30, W, 'maru', .016)
    B.kreis(.78, .20, .13, W, .115)
    B.vieleck([(.70, .20), (.86, .20), (.835, .135), (.80, .115), (.76, .115), (.725, .135)], W)
    for x in (.75, .78, .81):
        B.recht(x - .004, .215, .008, .05, W)

    # Plakate in den Scheiben: kurzer Text, ein einfaches Bild
    def plakat(nr, grund, band, farbe, kopf, fuss, gross=.10):
        B.feld('plakat_%d' % nr, .42, .59, grund)
        B.recht(0, .44, .42, .15, band)
        B.text(kopf, .21, .515, gross, farbe, 'maru', .016, breite=.38)
        B.text(fuss, .21, .055, .042, S if grund != S else W, 'maru', .010, breite=.38)
    plakat(1, '#f6d23a', R, W, 'セール', '一部商品 三割引')
    B.text('30%', .21, .30, .15, R, 'eck', .018, breite=.38)
    B.text('引き', .21, .15, .09, R, 'maru', .016)
    plakat(2, '#dfeef4', BL, W, '新発売', '数量限定')
    B.vieleck([(.15, .11), (.27, .11), (.285, .34), (.135, .34)], '#3f8a5a')
    B.vieleck([(.138, .29), (.282, .29), (.285, .34), (.135, .34)], '#f6f4ee')
    B.recht(.20, .34, .012, .07, '#d3402f')
    B.kreis(.21, .21, .035, '#f0c419')
    plakat(3, '#fbf6ea', '#7a3d1c', '#f6e7c8', '本日のおすすめ', '売り切れ次第終了', .075)
    B.kreis(.21, .25, .145, '#e9e4d8')
    B.kreis(.21, .25, .115, '#c8752c')
    for x, y, r, c_ in ((.17, .28, .035, '#e8c25a'), (.25, .27, .03, '#4f8a3c'), (.21, .20, .04, '#a8391f'), (.27, .21, .022, '#f1ead8')):
        B.kreis(x, y, r, c_)
    plakat(4, W, GR, W, 'スタッフ募集', '詳しくは店長まで', .085)
    B.text('時給', .10, .35, .055, S, 'maru', .012)
    B.text('1250円', .24, .27, .10, R, 'maru', .016, breite=.34)
    B.text('週二日から', .21, .15, .06, S, 'maru', .012)
    plakat(5, '#16264a', '#16264a', '#f2d9a0', '夏まつり', '商店街', .11)
    for x, y in ((.09, .32), (.21, .27), (.33, .32)):
        B.kreis(x, y, .05, '#c8301f')
        B.recht(x - .022, y + .046, .044, .012, S)
        B.recht(x - .022, y - .058, .044, .012, S)
    B.recht(0, .395, .42, .006, '#8a8c8e')
    B.recht(0, .0, .42, .10, '#16264a')
    B.text('八月十五日', .21, .15, .05, W, 'maru', .012)
    B.text('午後五時から', .21, .055, .045, W, 'maru', .010)
    plakat(6, '#fdeef0', '#d4577a', W, 'ポイント', '毎週水曜日')
    B.text('2倍', .21, .27, .19, '#c22f58', 'maru', .018)
    plakat(7, '#f2efe6', R, '#f0c419', '大売出し', '今月末まで')
    for i, c_ in enumerate((R, BL, GE, GR)):
        B.recht(.05 + i * .085, .12, .065, .10 + .045 * (i % 3), c_)
        B.recht(.05 + i * .085, .15, .065, .03, W)
    plakat(8, S, '#d9731a', W, '学生割引', '学生証をご提示ください')
    B.text('半額', .21, .29, .16, GE, 'maru', .018)
    B.text('平日のみ', .21, .16, .055, W, 'maru', .012)

    # Blick durch Schaufenster: Raum im Dunkeln, davor beleuchtete Ware
    def raum(name, wand_, boden_):
        B.feld(name, 1.92, 1.62, wand_)
        B.recht(0, 1.40, 1.92, .22, '#3a3a38')
        for x in (.22, .86, 1.50):
            B.recht(x, 1.46, .22, .05, '#f3eccf')
        B.recht(0, 0, 1.92, .30, boden_)
    raum('innen_a', '#8f9296', '#5a5c5e')          # Reinigung: Kleider in Folie an der Stange, Tresen
    B.recht(.02, 1.27, 1.88, .02, '#c9cbcc')
    for i in range(17):
        x, f, l = .05 + i * .108, rnd.choice(['#2b3245', '#d8d6cf', '#6b5a4a', '#8aa0b8', '#3a3a3c', '#a89a86', '#7a2f38', '#4a5a48']), rnd.choice([.62, .78, .92])
        B.vieleck([(x, 1.27 - l), (x + .092, 1.27 - l), (x + .092, 1.20), (x + .052, 1.26), (x + .040, 1.26), (x, 1.20)], f)
        B.recht(x + .030, 1.06, .022, .05, '#f0eee6')
    B.recht(.95, .0, .97, .42, '#d9d2c2')
    B.recht(.95, .40, .97, .035, '#8a6a48')
    B.recht(1.45, .435, .20, .16, '#33363a')
    raum('innen_g', '#dfe5de', '#a9ada8')          # Apotheke: Regale mit kleinen Packungen
    for r in range(4):
        y = .34 + r * .27
        B.recht(.02, y - .02, 1.88, .02, '#8f948f')
        x = .03
        while x < 1.84:
            w, h = rnd.choice([.05, .07, .09]), rnd.choice([.09, .13, .17])
            f = rnd.choice(['#f2f1ea', '#2f6fae', '#d3402f', '#e7b93a', '#3f8a5a', '#e88ba0', '#7ab4cf', '#e07b1a'])
            B.recht(x, y, w, h, f)
            B.recht(x + .008, y + h * .45, w - .016, h * .22, '#f6f4ee' if f != '#f2f1ea' else '#2f6fae')
            x += w + .012
    raum('innen_h', '#b9824c', '#5c3c26')          # Bäcker: Bleche mit Broten
    for r in range(4):
        y = .30 + r * .28
        B.recht(.02, y - .03, 1.88, .03, '#6b4327')
        B.recht(.02, y, 1.88, .02, '#e9dcc0')
        x, art = .06, r
        while x < 1.80:
            f = ['#c8853e', '#b26a2c', '#dba85e', '#a45a24'][(art + int(x * 3)) % 4]
            if (art + int(x * 2.2)) % 2:
                B.kreis(x + .055, y + .055, .052, f, n=20)
                B.kreis(x + .045, y + .068, .020, '#e2b878', n=14)
                x += .118
            else:
                B.vieleck([(x, y + .02), (x + .17, y + .02), (x + .185, y + .06), (x + .165, y + .105), (x + .02, y + .105), (x - .012, y + .06)], f)
                for q in range(3):
                    B.recht(x + .03 + q * .045, y + .062, .024, .03, '#e6c08a')
                x += .205
    raum('innen_f', '#ece9e1', '#b7a78e')          # Friseur: drei Spiegel, davor Stühle, Handtücher im Regal
    for x in (.14, .74, 1.34):
        B.recht(x, .66, .42, .62, '#8c6a4a')
        B.recht(x + .02, .68, .38, .58, '#b9c9cd')
        B.vieleck([(x + .05, .68), (x + .17, .68), (x + .36, 1.26), (x + .24, 1.26)], '#d3dfe1')
        B.recht(x - .03, .60, .48, .035, '#f6f4ee')
        for q, c_ in enumerate(('#2f6fae', '#d3402f', '#f0eee6')):
            B.recht(x + .02 + q * .05, .635, .03, .08, c_)
        B.vieleck([(x + .08, .28), (x + .34, .28), (x + .36, .56), (x + .06, .56)], '#26282b')
        B.recht(x + .06, .24, .30, .06, '#3a3d40')
        B.recht(x + .19, .06, .04, .18, '#a9adae')
        B.recht(x + .10, .04, .22, .025, '#8c9092')
    for q in range(6):
        B.recht(1.80, .70 + q * .09, .11, .07, ['#f4f2ea', '#8fb7cf', '#e8b7bf'][q % 3])
    raum('innen_j', '#8d8a80', '#4f4c46')          # Eisenwaren: Lochwand mit Werkzeug, Kästen
    B.recht(.02, .72, 1.88, .66, '#c2b692')
    for i in range(16):
        x, f = .07 + i * .115, rnd.choice(['#b3261e', '#2b2d30', '#d9a21f', '#2a5b8a'])
        l = rnd.choice([.20, .26, .32])
        B.recht(x, 1.32 - l, .026, l, f)
        if i % 3 == 0:
            B.recht(x - .035, 1.27, .096, .045, '#6d7073')
        elif i % 3 == 1:
            B.kreis(x + .013, 1.32 - l, .036, '#85898c', .018, 18)
        else:
            B.vieleck([(x - .02, 1.32 - l), (x + .046, 1.32 - l), (x + .013, 1.32 - l - .10)], '#7b7f82')
    for i in range(12):
        for j in range(2):
            B.recht(.03 + i * .156, .33 + j * .18, .145, .165, ['#3d6b9a', '#a83a2c', '#5a5f62'][(i + j) % 3])
            B.recht(.05 + i * .156, .345 + j * .18, .105, .045, '#eceae0')
    B.feld('obst', 1.84, .30, '#7a5a38')             # Kisten beim Gemüsehändler, von schräg oben gesehen
    B.feld('obst2', 1.84, .30, '#7a5a38')
    for name, sorten in (('obst', ['#c9402c', '#e08a24', '#6f8f35', '#e9c64a', '#7a3557']), ('obst2', ['#4d7a35', '#d9d2b8', '#d9622c', '#8fae4a', '#5a2f4a'])):
        o = B.f[name]
        B.o = (o[0], o[1])
        for i, f in enumerate(sorten):
            x = .01 + i * .366
            B.recht(x, .01, .352, .28, '#b99663')
            B.recht(x + .014, .024, .324, .252, '#3a2c1e')
            hell = '#%02x%02x%02x' % tuple(min(255, int(int(f[q:q + 2], 16) * 1.28 + 12)) for q in (1, 3, 5))
            for a_ in range(7):
                for b_ in range(5):
                    cx, cy = x + .036 + a_ * .047 + (b_ % 2) * .012, .046 + b_ * .050
                    B.kreis(cx, cy, .027, f, n=16)
                    B.kreis(cx - .006, cy + .008, .012, hell, n=12)
            B.recht(x + .11, .225, .13, .062, '#f4f0e4')
            B.recht(x + .125, .245, .10, .014, R)

    for i, wort in enumerate(LATERNEN):       # Schrift der roten Laternen: schwarz auf Weiß, das Rot kommt vom Papier
        B.feld('lat_%d' % (i + 1), .20, .32, '#ffffff')
        B.text(wort, .10, .16, min(.105, .26 / len(wort)), '#100c0a', 'pinsel', .006, senkrecht=True, zeile=.94)
    # Großstadt: alles in halber Größe gemalt, das ist noch feiner als der Atlas
    F = {'W': W, 'S': S, 'R': R, 'B': BL, 'G': GE, 'N': GR, 'L': LI, 'O': OR, 'T': TU, 'P': '#c23a78', 'K': '#5a3420', 'H': '#e9dcc0'}
    for i, felder in enumerate(HOCH):       # Schilderturm über sieben Geschosse, Mieter von oben
        H = .40 * len(felder)
        B.feld('hoch_%d' % (i + 1), .30, H, '#2a2a2c')
        for q, (wort, grund, farbe) in enumerate(felder):
            y = H - (q + 1) * .40
            B.recht(.01, y + .008, .28, .384, F[grund])
            B.text(wort, .15, y + .225, min(.12, .27 / (len(wort) * 1.04)) if len(wort) > 2 else .125, F[farbe], 'maru', .008, senkrecht=True, zeile=.96)
            B.text('%dF' % (len(felder) + 1 - q), .15, y + .048, .05, F[farbe], 'eck', .006)
    for i, (wort, klein, grund, farbe, leiste) in enumerate(FRONT):      # Leuchtkasten über die ganze Ladenbreite
        B.feld('front_%d' % (i + 1), 1.35, .36, F[grund])
        B.recht(0, 0, 1.35, .035, F[leiste])
        B.text(wort, .675, .225 if klein else .19, .19 if klein else .22, F[farbe], 'maru', .012, breite=1.15)
        if klein:
            B.text(klein, .675, .083, .062, F[farbe], 'eck', .007, breite=1.1)
    for i, (wort, grund, farbe) in enumerate(ETAGE):       # Schild eines Etagenmieters auf der Brüstung
        B.feld('etage_%d' % (i + 1), 1.10, .27, F[grund])
        B.text(wort, .55, .135, .17, F[farbe], 'maru', .010, breite=.98)
    for i, (wort, grund, farbe) in enumerate(HAUS):          # Hausname über dem Eingang
        B.feld('haus_%d' % (i + 1), 1.10, .26, F[grund])
        B.text(wort, .55, .13, .15, F[farbe], 'maru', .008, breite=.98)
    for i, (haus, mieter) in enumerate(MIETER):               # Mietertafel, oberstes Geschoss zuerst
        B.feld('mieter_%d' % (i + 1), .36, .62, '#e9e6dc')
        B.recht(0, .555, .36, .065, '#2c3036')
        B.text(haus, .18, .587, .040, W, 'maru', .004, breite=.32)
        h = .545 / len(mieter)
        for q, wort in enumerate(mieter):
            y = .545 - (q + 1) * h
            B.recht(.012, y + .008, .336, h - .012, [W, '#f4f1e6'][q % 2])
            B.recht(.012, y + .008, .058, h - .012, ['#1d4f91', '#1f5a3c', '#7a2f2a', '#1c6d78', '#5a4030', '#3a3f6b'][i % 6])
            B.text('%dF' % (len(mieter) + 1 - q), .041, y + h / 2, .030, W, 'eck', .003)
            B.text(wort, .205, y + h / 2, .040, S, 'maru', .003, breite=.24)
    for i, (wort, klein, grund, farbe) in enumerate(DACHTAFEL):
        B.feld('dachtafel_%d' % (i + 1), 1.40, .62, F[grund])
        B.text(wort, .70, .37, .28, F[farbe], 'maru', .014, breite=1.26)
        B.text(klein, .70, .12, .10, F[farbe], 'eck', .008, breite=1.2)
    raum('innen_c', '#5b4433', '#3a2a1f')          # Café: Theke, Lampen, Tafel, Gäste an kleinen Tischen
    for x in (.30, .72, 1.14, 1.56):
        B.recht(x + .055, 1.18, .008, .24, '#1b1512')
        B.vieleck([(x, 1.10), (x + .12, 1.10), (x + .085, 1.18), (x + .035, 1.18)], '#f6dfa6')
    B.recht(.95, .22, .95, .42, '#8a5f3c')
    B.recht(.92, .62, 1.0, .035, '#c79a68')
    B.recht(1.05, .80, .80, .26, '#22201e')
    for q in range(4):
        B.recht(1.10, 1.00 - q * .055, .30 + .08 * (q % 2), .014, '#d8d2c2')
        B.recht(1.68, 1.00 - q * .055, .10, .014, '#d8d2c2')
    for x in (.14, .52):
        B.recht(x, .44, .24, .022, '#c79a68')
        B.recht(x + .11, .12, .02, .32, '#1b1512')
        B.recht(x + .05, .465, .035, .05, '#eee9dd')
        B.kreis(x + .02, .78, .052, '#2a211c')
        B.vieleck([(x - .055, .34), (x + .09, .34), (x + .075, .70), (x - .035, .70)], ['#39465a', '#7d3b34'][x > .3])
    raum('innen_s', '#e4e1da', '#b8b2a6')          # Schuhe und Taschen auf weißen Borden
    for q in range(4):
        y = .34 + q * .26
        B.recht(.04, y - .02, 1.84, .02, '#a9a59b')
        for i in range(9):
            x, f = .07 + i * .205, rnd.choice(['#1d1d1f', '#6b4226', '#b98a55', '#7a2f2a', '#e9e6df', '#2b3a55', '#3f4a3a'])
            if (i + q) % 4 == 0:
                B.recht(x + .02, y, .12, .10, f)
                B.recht(x + .045, y + .10, .07, .012, f)
            else:
                B.vieleck([(x, y), (x + .15, y), (x + .155, y + .03), (x + .09, y + .05), (x + .06, y + .085), (x, y + .085)], f)
    raum('innen_m', '#eef0ee', '#c9ccca')          # Brillen auf schmalen Leuchtborden, davor ein Tisch mit Spiegeln
    for q in range(5):
        y = .50 + q * .19
        B.recht(.06, y - .035, 1.80, .014, '#b9bebd')
        for i in range(9):
            x, f = .10 + i * .20, rnd.choice(['#1d1d1f', '#5a3a26', '#8a2f2a', '#2b3a55', '#77797c', '#b08a4a'])
            for dx in (0, .062):
                B.kreis(x + .026 + dx, y + .02, .027, f, n=14)
                B.kreis(x + .026 + dx, y + .02, .020, '#f7f9f8', n=14)
            B.recht(x + .046, y + .022, .022, .006, f)
    B.recht(.20, .30, 1.50, .03, '#a98a68')
    for x in (.34, .90, 1.46):
        B.recht(x + .045, .33, .012, .06, '#77797c')
        B.recht(x, .38, .10, .09, '#c4d0d3')
    raum('innen_k', '#2c2540', '#241d2c')          # Karaoke: Empfang mit Bildschirmen, Leuchtstreifen und Mikrofonen
    B.recht(.02, 1.30, 1.88, .03, '#d24a8c')
    B.recht(.02, .98, 1.88, .012, '#4a8fd0')
    for i, f in enumerate(('#3c6fb0', '#b0557c', '#4c9a78', '#c08a3c')):
        x = .10 + i * .45
        B.recht(x, 1.03, .38, .23, '#101014')
        B.recht(x + .015, 1.045, .35, .20, f)
        B.recht(x + .06, 1.075, .26, .02, '#f2f0ea')
        B.recht(x + .10, 1.115, .18, .014, '#f2f0ea')
        B.kreis(x + .19, 1.18, .035, '#f0d9b8', n=16)
    B.recht(.30, .22, 1.32, .46, '#d9d3c8')
    B.recht(.26, .68, 1.40, .04, '#f4f1ea')
    B.recht(.30, .40, 1.32, .02, '#d24a8c')
    for x in (.42, .52, .62):
        B.recht(x + .008, .72, .012, .09, '#1a1a1c')
        B.kreis(x + .014, .825, .020, '#8b8e92', n=12)
    B.recht(1.16, .72, .22, .16, '#17171a')
    B.kreis(.94, .92, .055, '#2a211c')
    B.vieleck([(.84, .72), (1.04, .72), (1.02, .86), (.86, .86)], '#1f2a44')
    raum('innen_y', '#3c2a20', '#2a1d16')          # Yakiniku: Tische mit Grill, Abzugsrohre von der Decke, Speisetäfelchen
    for i in range(12):
        B.recht(.05 + i * .155, 1.14, .09, .22, '#e6d6b0')
        for q in range(3):
            B.recht(.085 + i * .155, 1.17 + q * .06, .02, .035, '#2a211c')
    for x in (.36, .98, 1.60):
        B.recht(x - .035, .78, .07, .66, '#9a9da0')
        B.recht(x - .020, .78, .012, .66, '#c9cccd')
        B.vieleck([(x - .10, .70), (x + .10, .70), (x + .035, .80), (x - .035, .80)], '#a9acae')
        B.recht(x - .26, .42, .52, .035, '#8a5f3c')
        B.recht(x - .02, .12, .04, .30, '#17120f')
        B.recht(x - .09, .455, .18, .022, '#1b1b1d')
        B.recht(x - .07, .477, .14, .010, '#e07a34')
        for d, f in ((-.21, '#5b3230'), (.21, '#3a4152')):
            B.vieleck([(x + d - .07, .30), (x + d + .07, .30), (x + d + .055, .62), (x + d - .055, .62)], f)
            B.kreis(x + d, .685, .048, '#2a211c')
            B.recht(x + d * .55 - .02, .457, .04, .012, '#efe9dc')
    raum('innen_i', '#d9cdb8', '#8a6a4c')          # Musikladen: Gitarren an der Wand, Verstärker, Trommel
    for i, f in enumerate(('#b5722e', '#1d1d20', '#a3352c', '#d8b070', '#2f4f7a', '#6b3a1e')):
        x = .19 + i * .31
        B.recht(x - .013, .98, .026, .32, '#3a261a')
        B.recht(x - .024, 1.28, .048, .075, '#2a1b13')
        B.kreis(x, .92, .062, f, n=20)
        B.kreis(x, .78, .088, f, n=22)
        B.kreis(x, .86, .024, '#17120f', n=14)
        B.recht(x - .034, .745, .068, .014, '#17120f')
        for d in (-.007, 0, .007):
            B.recht(x + d - .001, .75, .002, .55, '#cfcac0')
    for x, b_, h in ((.10, .34, .30), (.50, .26, .24), (1.46, .36, .34)):
        B.recht(x, .22, b_, h, '#1c1c1e')
        B.recht(x + .02, .24, b_ - .04, h - .09, '#4a4843')
        for q in range(5):
            B.kreis(x + .05 + q * (b_ - .1) / 4, .22 + h - .035, .010, '#cfd0d0', n=10)
    B.kreis(1.12, .40, .17, '#8f2f2a', n=26)
    B.kreis(1.12, .40, .145, '#efece2', n=26)
    # Fensterbeschriftung der Etagenmieter: jedes Zeichen auf seiner Scheibe
    for i, (wort, grund, farbe) in enumerate(FILME):
        B.feld('film_%d' % (i + 1), 2.1, .44, grund)
        for j, z in enumerate(wort):
            B.text(z, .2625 + j * .525, .22, .33, farbe, 'maru', .016)

    # Kleinkram an der Wand
    B.feld('parken', .9, .6, W)
    B.recht(0, .44, .9, .16, BL)
    B.text('月極駐車場', .45, .30, .15, BL, 'maru', .016, breite=.8)
    B.text('空あり', .45, .11, .13, R, 'maru', .016)
    B.text('契約者以外駐車禁止', .45, .52, .07, W, 'eck', .01, breite=.82)
    B.feld('loescher', .22, .5, R)
    B.text('消火器', .11, .25, .13, W, 'maru', .016, senkrecht=True, zeile=.98)
    B.feld('name', .8, .15, '#3a3b3d')
    B.text('ハイツみどり', .4, .075, .085, '#cfd1d2', 'maru', .012, breite=.7)
    B.feld('name2', .8, .15, '#8a7355')
    B.text('メゾン青葉', .4, .075, .085, '#f1ead8', 'maru', .012, breite=.7)
    B.feld('name3', .8, .15, '#d9d5ca')
    B.text('コーポさくら', .4, .075, .085, '#5a2f2a', 'maru', .012, breite=.7)
    B.feld('name4', .8, .15, '#2f4a3c')
    B.text('グリーンハイム', .4, .075, .08, '#eef0e4', 'maru', .012, breite=.7)
    B.feld('familie', .24, .09, '#e6e2d6')
    B.text('佐藤', .12, .045, .06, S, 'eck', .012)
    B.feld('familie2', .24, .09, '#3a3734')
    B.text('高橋', .12, .045, .06, W, 'eck', .012)
    B.feld('speise', .42, .56, '#f3efe2')
    B.recht(.0, .46, .42, .10, '#3b2a1e')
    B.text('お品書き', .21, .51, .06, '#f3efe2', 'maru', .012)
    for i in range(6):
        B.recht(.04, .37 - i * .062, .20 + .06 * ((i * 7) % 3), .018, '#3a3a3a')
        B.recht(.31, .37 - i * .062, .07, .018, R)
    B.feld('offen', .34, .13, '#6a4a2c')
    B.text('営業中', .17, .065, .085, '#f1ead6', 'maru', .014)
    B.feld('zaehler', .2, .3, '#9da0a0')
    B.kreis(.1, .19, .075, '#d7dadb')
    B.kreis(.1, .19, .062, '#2b2d30')
    B.recht(.055, .175, .09, .03, '#e8e8e2')
    B.recht(.04, .04, .12, .05, '#6f7273')
    B.feld('kessel', .42, .56, '#e2e0d8')
    for i in range(7):
        B.recht(.06, .40 + i * .017, .30, .007, '#77787a')
    B.recht(.06, .08, .14, .07, '#c9c8c0')
    B.recht(.0, .0, .42, .02, '#b0aea5')
    B.feld('pol', .14, .5, W)      # Drehsäule des Friseurs
    for i in range(3):
        for f, o in ((R, 0.), (BL, .06)):
            y = .01 + i * .12 + o
            B._netz([(0, y), (.14, y + .10), (.14, y + .14), (0, y + .04)], [(0, 1, 2, 3)], f)
    B.feld('post', .5, .34, '#b4b6b7')
    for i in range(3):
        for j in range(2):
            B.recht(.012 + i * .163, .012 + j * .163, .15, .15, '#c6c8c9')
            B.recht(.03 + i * .163, .115 + j * .163, .115, .014, '#2a2b2d')
    B.render()
    return B.f, B.S


SCHILDER = [   # Höhe je Mieter, Mieter von oben: Wort, Grund, Schrift, Geschoss. Nur Wörter ohne Dehnungsstrich: der müsste senkrecht gedreht werden
    (.77, [('学習塾', 'B', 'W', '4F'), ('麻雀', 'G', 'S', '3F'), ('居酒屋', 'W', 'R', '2F')]),
    (.82, [('カラオケ', 'R', 'G', '4F'), ('美容室', 'W', 'L', '3F'), ('歯科', 'N', 'W', '2F')]),
    (.74, [('税理士', 'W', 'S', '3F'), ('焼鳥', 'S', 'G', '2F')]),
    (.72, [('囲碁', 'W', 'S', '4F'), ('整体', 'T', 'W', '3F'), ('喫茶', 'O', 'W', '2F')]),
    (.80, [('旅行', 'B', 'W', '3F'), ('寿司', 'W', 'B', '2F')]),
    (.70, [('音楽教室', 'L', 'W', '5F'), ('眼科', 'W', 'N', '4F'), ('質屋', 'G', 'R', '3F'), ('中華', 'R', 'W', '2F')]),
    (.78, [('不動産', 'N', 'W', '3F'), ('ヨガ', 'W', 'T', '2F')]),
    (.75, [('内科', 'W', 'B', '4F'), ('写真館', 'S', 'W', '3F'), ('スナック', 'L', 'G', '2F')]),
    (.76, [('印刷', 'T', 'W', '3F'), ('鍼灸', 'W', 'N', '2F')]),
    (.76, [('耳鼻科', 'W', 'N', '4F'), ('書道', 'S', 'G', '3F'), ('蕎麦', 'W', 'S', '2F')]),
    (.80, [('法律相談', 'N', 'W', '3F'), ('和食', 'R', 'W', '2F')]),
    (.74, [('英会話', 'B', 'G', '4F'), ('接骨院', 'W', 'R', '3F'), ('洋食', 'O', 'W', '2F')]),
]
LATERNEN = ['中華', '焼鳥', 'そば', 'うどん', '寿司', '焼肉']       # Wörter, die schon auf den Schildern derselben Lokale stehen
FILME = [('英会話塾', '#f1efe8', '#1d4f91'), ('鍼灸治療', '#f1efe8', '#1f5a3c'), ('囲碁将棋', '#1f5a3c', '#f1efe8'), ('法律相談', '#f1efe8', '#1a1a1c'),
         ('学習教室', '#f0c419', '#b3261e'), ('歯科医院', '#e9f0f2', '#1c6d78'), ('建築設計', '#2a2a2c', '#f1efe8'), ('書道教室', '#b3261e', '#f1efe8'), ('税務会計', '#1d4f91', '#f1efe8')]


# Großstadt (Satz japan_city). Senkrecht nur Wörter ohne Dehnungsstrich und ohne kleine Kana
HOCH = [
    [('個室居酒屋', 'R', 'W'), ('麻雀', 'G', 'S'), ('美容室', 'W', 'P'), ('歯科', 'B', 'W'), ('占い', 'L', 'G'), ('焼肉', 'S', 'R'), ('古着', 'H', 'K')],
    [('カラオケ', 'G', 'R'), ('カラオケ', 'G', 'R'), ('ヨガ', 'W', 'T'), ('整体', 'N', 'W'), ('貸会議室', 'W', 'S'), ('寿司', 'W', 'B'), ('喫茶', 'K', 'H')],
    [('眼科', 'W', 'B'), ('皮膚科', 'W', 'N'), ('内科', 'W', 'R'), ('英会話', 'B', 'W'), ('音楽教室', 'O', 'W'), ('鍋料理', 'S', 'G'), ('薬局', 'N', 'W')],
    [('漫画喫茶', 'B', 'G'), ('漫画喫茶', 'B', 'G'), ('写真館', 'S', 'W'), ('質屋', 'G', 'R'), ('鉄板焼', 'S', 'O'), ('焼鳥', 'R', 'W'), ('楽器', 'W', 'S')],
    [('学習塾', 'B', 'W'), ('囲碁', 'W', 'S'), ('接骨院', 'W', 'R'), ('税理士', 'N', 'W'), ('旅行', 'O', 'W'), ('和食', 'S', 'G'), ('蕎麦', 'H', 'K')],
    [('居酒屋', 'S', 'R'), ('居酒屋', 'S', 'R'), ('書道', 'W', 'S'), ('耳鼻科', 'W', 'T'), ('不動産', 'G', 'S'), ('中華', 'R', 'G'), ('洋食', 'K', 'H')],
]
FRONT = [('カラオケ', '個室完備・学生割引', 'R', 'G', 'G'), ('薬・化粧品', '処方せん受付', 'G', 'R', 'R'), ('珈琲', '自家焙煎', 'K', 'H', 'H'), ('焼肉', '炭火・個室', 'S', 'R', 'R'),
         ('古着', '買取・販売', 'W', 'S', 'O'), ('楽器', '修理・買取', 'B', 'W', 'G'), ('メガネ', '視力検査無料', 'W', 'B', 'B'), ('靴・かばん', '', 'W', 'K', 'K'), ('金券・切手', '買取・販売', 'N', 'W', 'G')]
ETAGE = [('居酒屋', 'S', 'G'), ('美容室', 'W', 'S'), ('カラオケ', 'R', 'G'), ('ダーツ', 'B', 'W'), ('貸会議室', 'W', 'B'), ('ネイルサロン', 'P', 'W'), ('イタリア料理', 'N', 'W'), ('歯科・矯正', 'W', 'T')]
DACHTAFEL = [('カラオケ', '朝まで営業', 'R', 'W'), ('ホテル', '空室あり', 'B', 'W'), ('学習塾', '生徒募集中', 'W', 'R'), ('質屋', '高価買取', 'G', 'R'), ('不動産', '賃貸・売買', 'N', 'W'), ('サウナ', '24時間営業', 'K', 'H')]
HAUS = [('青葉ビル', 'S', 'H'), ('第二山田ビル', 'W', 'S'), ('中央会館', 'K', 'H'), ('みどりビル', 'T', 'W'), ('本町ビル', 'H', 'K'), ('第一中村ビル', 'B', 'W'), ('昭和ビル', 'N', 'W'), ('南口ビル', 'W', 'B')]
MIETER = [('青葉ビル', ['税理士事務所', '法律事務所', '歯科医院', '美容室', '貸会議室', '喫茶店']), ('第二山田ビル', ['音楽教室', '英会話教室', '眼科', '旅行会社', '居酒屋']), ('中央会館', ['会議室', '囲碁クラブ', '書道教室', '整体院', '管理事務所']),
          ('みどりビル', ['設計事務所', '接骨院', '料理教室', '皮膚科', '洋食店']), ('本町ビル', ['会計事務所', '英会話教室', '写真館', '耳鼻咽喉科', '和食店']), ('第一中村ビル', ['出版社', '法律事務所', '学習塾', '美容室', '居酒屋']),
          ('昭和ビル', ['司法書士事務所', '音楽教室', '整骨院', '写真館', '定食屋']), ('南口ビル', ['デザイン事務所', '歯科医院', '料理教室', '旅行会社', '喫茶店']),
          ('フロア案内', ['会計事務所', '接骨院', '書道教室', '眼科', '和食店']), ('フロア案内', ['貸会議室', '設計事務所', '美容室', '英会話教室', '洋食店'])]
BOGEN = os.path.join(a[1], '_bogen.png')
FELD, BS = male_bogen(BOGEN, a[0])
if os.environ.get('JAPAN_BOGEN'):      # nur den Schilderbogen malen und ansehen
    sys.exit(0)

# ====================================================================================================
K = Bausatz('japan', a[0], a[1])
if os.environ.get('JAPAN_MITTEL'):      # volle Auflösung, aber nur ein Viertel der Proben: für Zeiten, in denen sich viele die Grafikkarte teilen
    K.schnell = True
if os.environ.get('JAPAN_CPU'):         # auf dem Prozessor backen: bei diesen kleinen Teilen kaum langsamer, und unabhängig von einer überfüllten Grafikkarte
    K.sc.cycles.device = 'CPU'
druck = jh.Druck(K, BOGEN, FELD, BS)

# ---------- Materialien ----------
K.foto('bruest', 'white_stucco_02', 1.1, tint='wand', hell=.86, schmutz=.6, var=.05, streifen=.6, relief=.4, kante=.004, dichte=.7)     # gestrichener Putz in der Hausfarbe: Brüstungen, Wandscheiben
K.foto('bruest_f', 'white_stucco_02', 1.1, tint='wand', hell=.86, schmutz=.5, var=.05, streifen=.5, relief=.5, kante=.005, dichte=.22)   # dasselbe für große Flächen auf dem Dach
K.foto('platte', 'exterior_wall_cladding_03', 1.96, tint='wand', hell=.88, schmutz=.5, var=.04, streifen=.45, relief=.9, kante=.003, dichte=.75)   # Fassadenplatten der Wohnhäuser
K.foto('beton', 'concrete_wall_001', 1.5, hell=.56, farbe=(1., .99, .96), schmutz=.75, var=.08, streifen=.7, relief=.6, kante=.005, dichte=.5)   # gestrichener Beton: Deckenstirn, Sockel
K.foto('beton_f', 'concrete_wall_001', 1.5, hell=.56, farbe=(1., .99, .96), schmutz=.7, var=.08, streifen=.5, relief=.6, kante=.006, dichte=.18)  # dasselbe für große Flächen auf dem Dach
K.foto('innen', 'concrete_wall_001', 1.5, hell=.60, farbe=(1., .98, .94), schmutz=.55, var=.06, streifen=.3, relief=.4, kante=.004, dichte=.22)  # Rückwand, Decke und Boden der Balkone
K.foto('rolltor', 'painted_metal_shutter', 2.6, hell=.58, farbe=(.98, .97, .93), schmutz=.6, var=.06, streifen=.5, relief=1.2, kante=.003, dichte=1.0)
K.foto('holz', 'Wood051', .8, hell=.16, farbe=(1., .82, .66), schmutz=.4, var=.08, streifen=.15, relief=.6, kante=.004, dichte=.65)
K.farbton('untersicht', (.52, .51, .48), rau=.85, schmutz=.12, var=.03, dichte=.25)   # gestrichene Unterseiten von Balkonen und Decken: glatt, das Betonfoto gab dort dunkle Sprenkel
K.farbton('stahltuer', (.40, .43, .41), rau=.45, schmutz=.3, var=.04, dichte=.6)    # grau gestrichene Stahltür
K.foto('block', 'concrete_wall_001', 1.2, hell=.36, farbe=(1., .985, .95), schmutz=.8, var=.08, streifen=.8, relief=.8, kante=.004, dichte=.55)   # Betonsteine der Gartenmauern: grau und verwittert, nicht weiß
K.farbton('fuge', (.17, .165, .155), rau=.95, schmutz=.3, var=.05, dichte=.3)
K.farbton('laub', (.05, .115, .03), rau=.85, schmutz=.1, var=.3, dichte=.6)
LAUB = jh.laubkachel(K, a[1], blatt=.07, lagen=5.)                                   # dichtes Laub aus einzelnen Blattfotos: Sträucher und Hecken sind geschlossene Körper, keine losen Blattkarten
jh.laub(K, 'busch', LAUB, dichte=.7)                             # Azalee, rund geschnitten
jh.laub(K, 'busch_h', LAUB, farbe=(1.30, 1.16, .80), dichte=.7)  # Buchs und Spindelstrauch: heller, gelber
jh.laub(K, 'busch_d', LAUB, farbe=(.72, .80, .78), dichte=.7)    # Kamelie, Glanzmispel: dunkel, bläulich
K.farbton('erde', (.085, .062, .042), rau=.95, schmutz=.2, var=.25, dichte=.25)
K.farbton('ton', (.40, .17, .09), rau=.85, schmutz=.3, var=.15, dichte=.4)           # Blumentöpfe aus gebranntem Ton
K.farbton('rinde', (.11, .075, .05), rau=.95, schmutz=.2, var=.3, dichte=.4)         # Stamm der Gartenkiefer
K.farbton('rahmen', (.05, .15, .30), rau=.4, schmutz=.3, var=.05, dichte=.4)         # Fahrradrahmen
K.farbton('blume_r', (.55, .06, .10), rau=.7, schmutz=.05, var=.25, dichte=.6)
K.farbton('blume_w', (.78, .74, .62), rau=.7, schmutz=.05, var=.15, dichte=.6)
K.farbton('blume_g', (.75, .45, .05), rau=.7, schmutz=.05, var=.2, dichte=.6)
K.farbton('stoff', (.80, .78, .73), rau=.9, schmutz=.2, var=.05, dichte=.45)       # Bettzeug, Handtücher
K.farbton('stoff_b', (.40, .55, .72), rau=.9, schmutz=.2, var=.06, dichte=.45)
K.farbton('stoff_r', (.66, .40, .38), rau=.9, schmutz=.2, var=.06, dichte=.45)
K.farbton('stoff_n', (.075, .10, .17), rau=.9, schmutz=.2, var=.08, dichte=.45)
K.farbton('stoff_g', (.42, .50, .36), rau=.9, schmutz=.2, var=.06, dichte=.45)
K.farbton('alu', (.80, .80, .80), rau=.36, tint='akzent', schmutz=.35, var=.04, dichte=.5)
K.farbton('stahl', (.74, .74, .72), rau=.5, tint='akzent', schmutz=.5, var=.06, dichte=.3)     # gestrichener Stahl der Fluchttreppe
K.farbton('blech', (.60, .62, .64), rau=.38, schmutz=.4, var=.06, dichte=.4)      # verzinkter Stahl, Edelstahl: Stangen, Halter, Rohre
K.farbton('kunst', (.80, .78, .71), rau=.55, schmutz=.6, var=.06, dichte=.5)      # Kunststoff und Blech der Geräte, Rohrkanäle
K.farbton('gummi', (.035, .035, .035), rau=.8, schmutz=.2, var=.05, dichte=.35)
K.farbton('dunkel', (.07, .075, .08), rau=.6, schmutz=.3, var=.06, dichte=.35)     # dunkles Blech: Vordächer, Lüftungsschlitze
K.farbton('weiss', (.80, .80, .78), rau=.45, schmutz=.5, var=.05, dichte=.4)
K.farbton('rot', (.50, .05, .04), rau=.45, schmutz=.5, var=.06, dichte=.4)
K.farbton('raum_w', (.60, .59, .55), rau=.85, schmutz=.1, var=.03, dichte=.2)       # Ladenraum hinter der Front: Wände und Decke
K.farbton('raum_b', (.27, .26, .24), rau=.55, schmutz=.25, var=.08, dichte=.2)      # sein Boden
K.farbton('raum_h', (.40, .26, .15), rau=.6, schmutz=.2, var=.10, dichte=.3)        # Theken, Borde, Stühle aus Holz
K.farbton('licht', (1.0, .97, .88), rau=.5, schmutz=0., var=0., dichte=.2)          # Leuchtröhren unter der Decke
K.farbton('gast', (.46, .36, .23), rau=.42, schmutz=.3, var=.12, dichte=.3)         # Milchglas vor dem beleuchteten Gastraum, hinter den Holzstäben der Lokale
K.farbton('brot', (.50, .28, .09), rau=.7, schmutz=.1, var=.3, dichte=.5)
K.farbton('ware_g', (.80, .58, .08), rau=.5, schmutz=.1, var=.2, dichte=.4)         # Packungen in Gelb und Blau
K.farbton('ware_b', (.10, .24, .52), rau=.5, schmutz=.1, var=.2, dichte=.4)
K.eisen('eisen')


def scheibe(name, versatz, anteil=.75, vorhang=.6, tuch=(.44, .43, .40), farbe=(.035, .045, .055)):
    """Fensterglas mit Gardine hinter einem Teil der Scheiben; versatz verschiebt das Muster, damit nicht alle Fenster gleich aussehen"""
    k = K._neu(name, None, .36)
    c = k.mix(k.spanne(k.rauschen(.8, 2, versatz=versatz), .3, .7), farbe, tuple(x * 1.9 for x in farbe))
    if vorhang:
        falten = k.spanne(k.rauschen(11, 2, sx=1, sy=.04, versatz=versatz + 2.2), .3, .7, .62, 1.)
        s = .5 + (.5 - anteil) * .5
        da = k.spanne(k.rauschen(.5, 1, sx=1, sy=.2, versatz=versatz + 5.5), s - .02, s + .02, 0, vorhang)
        c = k.mix(da, c, k.farbmal(tuch, k.vek(falten, falten, falten)))
    k.fertig(c, .06, None, glas=1.)


scheibe('glas_a', 1.3)
scheibe('glas_b', 7.9, anteil=.55, vorhang=.7, tuch=(.50, .47, .40))
scheibe('glas_c', 4.1, anteil=.2, vorhang=.35, farbe=(.05, .06, .065))      # Läden und Büros: dunkler Raum, kaum Gardinen

k = K._neu('milch', None, .36)   # Ornamentglas: hell, trüb, nur matt spiegelnd
k.fertig(k.mix(k.spanne(k.rauschen(1.1, 2, versatz=3.3), .3, .7), (.36, .40, .40), (.50, .54, .53)), .32, k.relief(k.rauschen(60, 2, versatz=1.), .4, .002), glas=.45)

k = K._neu('jalousie', None, .4)   # Lamellenvorhang hinter Glas
s = k.spanne(k.math('FRACT', k.math('DIVIDE', k.y, .032)), 0, .5, .55, 1., weich=True)
k.fertig(k.farbmal((.56, .56, .53), k.vek(s, s, s)), .35, None, glas=.5)

k = K._neu('koshi', None, .75)   # Schiebetür aus Holzstäben vor hellem Papier
s = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .052)), .5)), .20, .25, 1, 0)
c = k.mix(s, (.50, .46, .36), k.farbmal(k.bild(K._tex('Wood051', 'color'), .8), (2.2, 1.9, 1.6)))
c, r, nrm = K._altern(k, c, .7, .45, .06, .15, 0, (.10, .085, .07), .003, 0, None)
k.fertig(c, r, k.relief(k.mal(s, .012), 1., 1., nrm))

k = K._neu('markise', None, .5)   # Zeltdach über dem Laden: grün-weiß gestreift, ausgeblichen
s = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .30)), .5)), .24, .26, 0, 1)
c, r, nrm = K._altern(k, k.mix(s, (.62, .60, .54), (.07, .20, .13)), .8, .5, .12, .35, 0, (.10, .085, .07), .003, 0, None)
k.fertig(c, r, nrm)

k = K._neu('stoff_s', None, .45)   # gestreiftes Handtuch
s = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, .11)), .5)), .24, .26, 0, 1)
c, r, nrm = K._altern(k, k.mix(s, (.80, .78, .73), (.20, .36, .52)), .9, .2, .05, .1, 0, (.10, .085, .07), .003, 0, None)
k.fertig(c, r, nrm)

k = K._neu('laterne', None, .6)   # rote Papierlaterne mit Rippen
s = k.math('FRACT', k.math('DIVIDE', k.y, .032))
c, r, nrm = K._altern(k, k.farbmal((.62, .045, .03), k.vek(*[k.spanne(s, 0, .3, .5, 1., weich=True)] * 3)), .6, .35, .08, .1, 0, (.10, .085, .07), 0, 0, None)
k.fertig(c, r, k.relief(k.mal(s, .02), 1., 1., nrm))


def laternenstoff(nr, cx, y0):
    """Papier der roten Laterne: Rippen und schwarze Pinselschrift nach vorn. Die Schrift liegt als Bild quer durch den Körper, an den Seiten ist nur Rot"""
    name = 'laterne_%d_%d_%d' % (nr, round(cx * 100), round(y0 * 100))
    if name not in K.mats:
        k = K._neu(name, None, 1.5)
        s = k.math('FRACT', k.math('DIVIDE', k.y, .032))
        t = druck.farbe(k, 'lat_%d' % nr, k.spanne(k.x, cx - .10, cx + .10, 0, 1), k.spanne(k.y, y0 + .03, y0 + .35, 0, 1))
        rot = k.farbmal((.62, .045, .03), k.vek(*[k.spanne(s, 0, .3, .5, 1., weich=True)] * 3))
        c, r, nrm = K._altern(k, k.mix(1., rot, t, 'MULTIPLY'), .6, .35, .08, .1, 0, (.10, .085, .07), 0, 0, None)
        k.fertig(c, r, k.relief(k.mal(s, .02), 1., 1., nrm))
    return name


def raster(name, farbe, weite, fuge, rau, glas=0., dichte=.25):
    """Glatte Fläche mit Fugenraster (Wassertank aus Platten, Sonnenkollektor)"""
    k = K._neu(name, None, dichte)
    f = None
    for ko in (k.x, k.y, k.z):
        l = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.plus(ko, weite / 2), weite)), .5)), .5 - fuge / weite, .5 - fuge / weite * .5, 0, 1)
        f = l if f is None else k.math('MAXIMUM', f, l)
    c, r, nrm = K._altern(k, k.mix(f, farbe, tuple(x * .45 for x in farbe)), rau, .6, .07, .5, 0, (.10, .085, .07), .004, 0, None)
    k.fertig(c, r, k.relief(k.mal(f, -.006), 1., 1., nrm), glas=glas)


raster('tank', (.66, .64, .55), .5, .022, .5)
raster('kollektor', (.02, .03, .06), .33, .016, .12, glas=.7, dichte=.35)

def auslage(feld, x0, x1, y0, y1, dichte=.85):
    """Blick durch eine Schaufensterscheibe: der gemalte, beleuchtete Raum, davor spiegelt das Glas"""
    name = 'druck_%s_%d' % (feld, round((x1 - x0) * 100))
    if name not in K.mats:
        k = K._neu(name, None, dichte)
        c = druck.farbe(k, feld, k.spanne(k.x, x0, x1, 0, 1), k.spanne(k.y, y0, y1, 0, 1))
        l = k.spanne(k.y, y0, y1, .84, 1.12)
        k.fertig(k.farbmal(c, k.vek(l, l, l)), .07, None, glas=.75)
    return name


def bettzeug(name, grund, muster, groesse):
    """Bezug eines Futons: heller Baumwollstoff mit lockerem Blütenmuster"""
    k = K._neu(name, None, .6)
    v = k.n('ShaderNodeTexVoronoi', voronoi_dimensions='3D')
    k.setze(v.inputs['Vector'], k.vek(k.x, k.mal(k.y, 1.0), k.mal(k.z, .8)))
    v.inputs['Scale'].default_value = 1 / groesse
    c = k.mix(k.spanne(v.outputs['Distance'], .20, .26, 1, 0), grund, muster)
    f = k.spanne(k.rauschen(4, 3, versatz=9.), .3, .7, .84, 1.05)
    c, r, nrm = K._altern(k, k.farbmal(c, k.vek(f, f, f)), .95, .15, .03, .05, 0, (.10, .085, .07), 0, 0, None)
    k.fertig(c, r, nrm)


bettzeug('bett_a', (.72, .69, .62), (.44, .50, .60), .085)
bettzeug('bett_b', (.62, .66, .70), (.80, .78, .72), .11)
bettzeug('bett_c', (.70, .60, .52), (.56, .30, .28), .075)
k = K._neu('bett_k', None, .6)     # kariert
s1 = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .10)), .5)), .30, .32, 0, 1)
s2 = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, .10)), .5)), .30, .32, 0, 1)
c, r, nrm = K._altern(k, k.mix(k.mal(k.plus(s1, s2), .5), (.70, .68, .60), (.26, .33, .24)), .95, .15, .04, .05, 0, (.10, .085, .07), 0, 0, None)
k.fertig(c, r, nrm)


# ---------- kleine Helfer fürs Bauen: einzelne Flächen nach ihrer Blickrichtung ----------
def vorn(b, x0, y0, x1, y1, z, m):
    b.viereck((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), m)


def hinten(b, x0, y0, x1, y1, z, m):
    b.viereck((x1, y0, z), (x0, y0, z), (x0, y1, z), (x1, y1, z), m)


def oben(b, x0, z0, x1, z1, y, m):
    b.viereck((x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0), m)


def unten(b, x0, z0, x1, z1, y, m):
    b.viereck((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), m)


def rechts(b, x, y0, z0, y1, z1, m):
    b.viereck((x, y0, z1), (x, y0, z0), (x, y1, z0), (x, y1, z1), m)


def links(b, x, y0, z0, y1, z1, m):
    b.viereck((x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0), m)


def beidseitig(b, x0, y0, x1, y1, z, m):
    vorn(b, x0, y0, x1, y1, z, m)
    hinten(b, x0, y0, x1, y1, z - .004, m)      # an derselben Stelle verdunkeln sich beide Seiten beim Backen gegenseitig (Tarnmuster)


def tafel(b, feld, x0, y0, x1, y1, z, **kw):
    """Bedruckte Fläche in der Wandebene"""
    vorn(b, x0, y0, x1, y1, z, druck(feld, 'x', x0, x1, y0, y1, **kw))


def plakat(b, nr, x, y, z):
    """Plakat innen an der Scheibe, x und y sind seine Mitte"""
    tafel(b, 'plakat_%d' % nr, x - .19, y - .267, x + .19, y + .267, z, rau=.5, schmutz=.08, dichte=.95)


def tafel_quer(b, feld, x, z0, z1, y0, y1, seite, **kw):
    """Bedruckte Fläche quer zur Wand. seite +1: schaut nach rechts, -1: nach links; die Schrift bleibt beide Male lesbar"""
    o, w, h = jh.platz(b, 'quer_' + feld), z1 - z0, y1 - y0      # beide Seiten tragen dasselbe Bild und teilen sich den Platz im Atlas
    uv = [(o, 0), (o + w, 0), (o + w, h), (o, h)]
    if seite > 0:
        b.viereck((x, y0, z1), (x, y0, z0), (x, y1, z0), (x, y1, z1), druck(feld, 'z', z1, z0, y0, y1, **kw), uv)
    else:
        b.viereck((x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0), druck(feld, 'z', z0, z1, y0, y1, **kw), uv)


def rohr(b, p, q, d, m, n=3):
    """Dünnes Rohr von p nach q in beliebiger Richtung mit n Seiten"""
    ax = [q[i] - p[i] for i in range(3)]
    l = math.sqrt(sum(v * v for v in ax)) or 1
    ax = [v / l for v in ax]
    h = (0, 1, 0) if abs(ax[1]) < .9 else (1, 0, 0)
    u = [ax[1] * h[2] - ax[2] * h[1], ax[2] * h[0] - ax[0] * h[2], ax[0] * h[1] - ax[1] * h[0]]
    lu = math.sqrt(sum(v * v for v in u))
    u = [v / lu for v in u]
    w = [ax[1] * u[2] - ax[2] * u[1], ax[2] * u[0] - ax[0] * u[2], ax[0] * u[1] - ax[1] * u[0]]
    r, o, s = d / 2, b._insel(), 2 * d * math.sin(math.pi / n)
    pt = lambda c, i: tuple(c[j] + r * (math.cos(2 * math.pi * i / n) * u[j] + math.sin(2 * math.pi * i / n) * w[j]) for j in range(3))
    for i in range(n):
        b.viereck(pt(p, i), pt(p, i + 1), pt(q, i + 1), pt(q, i), m, [(o + i * s, 0), (o + (i + 1) * s, 0), (o + (i + 1) * s, l), (o + i * s, l)])


def reifen(b, cx, cy, z, r, m, n=10, dick=.035, tief=.05):
    """Rad eines Fahrrads in der Ebene der Wand: Lauffläche und beide Flanken"""
    P = lambda rr, i, zz: (cx + rr * math.cos(2 * math.pi * i / n), cy + rr * math.sin(2 * math.pi * i / n), zz)
    for i in range(n):
        b.viereck(P(r, i, z + dick / 2), P(r, i, z - dick / 2), P(r, i + 1, z - dick / 2), P(r, i + 1, z + dick / 2), m)
        b.viereck(P(r - tief, i, z + dick / 2), P(r, i, z + dick / 2), P(r, i + 1, z + dick / 2), P(r - tief, i + 1, z + dick / 2), m)
        b.viereck(P(r, i, z - dick / 2), P(r - tief, i, z - dick / 2), P(r - tief, i + 1, z - dick / 2), P(r, i + 1, z - dick / 2), m)




def insel_fuer(b, m, g):
    """gemeinsamer Platz im Atlas für gleich große Blüten derselben Farbe"""
    return jh.platz(b, (m, round(g, 3)))


# ---------- wiederkehrende Bauteile ----------
FW, FH, FS, FT = 1.69, 1.17, .90, .07      # Schiebefenster 1690 x 1170, Brüstungshöhe, Einbautiefe
LF = bogen('gerade', -FW / 2, FW / 2, 0, FH)


def rahmen(b, L, t=FT, mat='alu'):
    """Aluminiumrahmen: schmaler Flansch auf der Wand (deckt die Schnittkante), Laibung, Rahmenfläche"""
    b.zug([(.026, .012), (0, .012), (0, -t), (-.034, -t), (-.034, -t - .022)], L, mat)


def schiebefenster(b, W=FW, H=FH, glas='glas_a', frost=False, t=FT, y0=0., zu=0.):
    """Zweiflügeliges Schiebefenster. frost: untere Scheibe aus Ornamentglas mit Quersprosse. zu: Anteil, den ein Rollladen von oben verdeckt"""
    rahmen(b, bogen('gerade', -W / 2, W / 2, y0, y0 + H), t)
    zg = -t - .022
    ym = y0 + H * .42
    if zu < 1:
        if frost:
            vorn(b, -W / 2, y0, W / 2, ym, zg, 'milch')
            vorn(b, -W / 2, ym, W / 2, y0 + H, zg, glas)
            vorn(b, -W / 2 + .034, ym - .017, W / 2 - .034, ym + .017, zg + .012, 'alu')
        else:
            vorn(b, -W / 2, y0, W / 2, y0 + H, zg, glas)
        b.quader(-.028, y0 + .034, zg, .028, y0 + H - .034, zg + .02, 'alu', ohne='hou')   # Mittelstoß der beiden Flügel
    if zu:
        vorn(b, -W / 2 + .034, y0 + H * (1 - zu) + (.034 if zu == 1 else 0), W / 2 - .034, y0 + H - .034, zg + .034, 'rolltor')
        if zu < 1:
            b.quader(-W / 2 + .034, y0 + H * (1 - zu) - .03, zg, W / 2 - .034, y0 + H * (1 - zu), zg + .04, 'alu', ohne='hlro')


def bank(b, W, y=0.):
    """Wasserblech unter dem Fenster"""
    b.profil([(0, y - .052), (.05, y - .06), (.05, y - .044), (0, y - .026)], -W / 2 - .03, W / 2 + .03, 'alu')


def klima(b, x, y, z, halter=False, kanal=0., seite=1, dichte=.7):
    """Außengerät 78 x 55 x 29 cm. x = Mitte, y = Unterkante, z = Rückseite. halter: auf Wandkonsolen. kanal: so hoch führt der Rohrkanal an der Wand hinauf"""
    w, h, d = .78, .55, .29
    b.quader(x - w / 2, y, z, x + w / 2, y + h, z + d, 'kunst', ohne='vh' if halter else 'vhu')
    tafel(b, 'ac', x - w / 2, y, x + w / 2, y + h, z + d, dichte=dichte)
    if halter:
        for s in (-1, 1):
            b.stab((x + s * .27, y - .015, 0), (x + s * .27, y - .015, z + d), .03, 'blech')
            rohr(b, (x + s * .27, y - .32, .015), (x + s * .27, y - .03, z + d - .04), .025, 'blech')
    else:
        for s in (-1, 1):
            b.quader(x + s * .27 - .05, y - .09, z + .02, x + s * .27 + .05, y, z + d - .02, 'kunst', ohne='ou')
    if kanal:
        xk = x + seite * (w / 2 + .07)
        b.quader(xk - .035, y + .18, 0, xk + .035, y + kanal, .06, 'kunst', ohne='hu')
        b.quader(xk - .05, y + kanal - .02, 0, xk + .05, y + kanal + .08, .085, 'kunst', ohne='h')      # Kappe über der Wanddurchführung
        b.quader(min(xk, x + seite * w / 2), y + .18, z + .04, max(xk, x + seite * w / 2), y + .25, z + .10, 'kunst', ohne='lr')


def stange(b, x0, x1, y, z, m='blech'):
    b.stab((x0, y, z), (x1, y, z), .032, m)


def tuch(b, x, y, z, w, h, m):
    """Handtuch oder Laken über der Stange: zwei Bahnen mit leichter Welle"""
    for i in range(2):
        xa, xb = x - w / 2 + i * w / 2, x + i * w / 2
        za, zb = (z + .015, z + .042) if i == 0 else (z + .042, z + .018)
        b.viereck((xa, y - h - .012 * i, za), (xb, y - h - .012 * (1 - i), zb), (xb, y + .014, z + .02), (xa, y + .014, z + .02), m)      # nur eine Lage: eine zweite dicht dahinter sticht bei der Welle durch und wird schwarz gebacken


def hemd(b, x, y, z, m, g=1.):
    """T-Shirt auf dem Bügel"""
    p = [(-.20, -.62), (.20, -.62), (.20, -.22), (.27, -.28), (.34, -.16), (.17, -.03), (.06, -.02), (0, -.05), (-.06, -.02), (-.17, -.03), (-.34, -.16), (-.27, -.28), (-.20, -.22)]
    q = [(x + u * g, y + v * g, z + .02 + .015 * math.sin(u * 9 + x * 7)) for u, v in p]
    b.flaeche(q, m)
    vorn(b, x - .004, y - .05 * g, x + .004, y + .01, z + .018, 'blech')


def futon(b, x0, x1, y, zi, za, h=.62, m='bett_a', saat=0):
    """Bettzeug zum Lüften über Brüstung oder Geländer gehängt: weich, mit runden Kanten, ungleich lang. y = Oberkante, zi/za = innere und äußere Seite der Brüstung"""
    n = 5
    def prof(i):
        t = i / n
        l = h + .035 * math.sin(t * 5.1 + saat * 1.7)
        a_ = .012 * math.sin(t * 7.3 + saat) + (.0 if 0 < i < n else -.022)      # Ränder dünner
        return [(za + .004, y - l + .012), (za + .040 + a_, y - l), (za + .064 + a_, y - l + .04), (za + .058 + a_, y - l * .5), (za + .052 + a_, y - .03), (za + .022, y + .040 + a_), ((za + zi) / 2, y + .056 + a_),
                (zi - .022, y + .040 + a_), (zi - .055 - a_, y - .04), (zi - .05 - a_, y - h * .55)]
    P = [prof(i) for i in range(n + 1)]
    w, o = (x1 - x0) / n, b._insel()
    t = [0.]
    for (z0, y0), (z1, y1) in zip(P[0], P[0][1:]):
        t.append(t[-1] + math.hypot(z1 - z0, y1 - y0))
    for i in range(n):
        for q in range(len(P[0]) - 1):
            A, B_, C, D = P[i][q], P[i + 1][q], P[i + 1][q + 1], P[i][q + 1]
            b.viereck((x0 + i * w, A[1], A[0]), (x0 + (i + 1) * w, B_[1], B_[0]), (x0 + (i + 1) * w, C[1], C[0]), (x0 + i * w, D[1], D[0]), m, [(o + i * w, t[q]), (o + (i + 1) * w, t[q]), (o + (i + 1) * w, t[q + 1]), (o + i * w, t[q + 1])])
    for x, p, d in ((x0, P[0], 1), (x1, P[n], -1)):      # Stirnseiten: vorderer und hinterer Lappen getrennt, sonst schlösse die Fläche die Brüstung ein
        v = [(x, y_, z_) for z_, y_ in p[:5]] + [(x, y - .03, za + .006)]
        b.flaeche(v[::d], m)
        v = [(x, y_, z_) for z_, y_ in p[4:9]]
        b.flaeche(v[::d], m)


def rohr_wand(b, x, y0, y1, z=.03, d=.026):
    """Rohr, das oben mit einem Bogen in der Wand verschwindet"""
    b.stab((x, y0, z), (x, y1, z), d, 'blech')
    b.quader(x - .028, y1 - .01, 0, x + .028, y1 + .045, z + d * .7, 'blech', ohne='h')


# ====================================================================================================
# Obergeschoss, Familie "fenster": Lochfassade mit Schiebefenstern
# ====================================================================================================
b = K.teil('og_f_a', 'og', loch=LF, sitz=FS, gewicht=4, familie='fenster', gh=3, bis=5)      # bis fünf Geschosse; höhere Häuser haben Balkone, Laubengänge oder Büros
schiebefenster(b, glas='glas_a')
bank(b, FW)

b = K.teil('og_f_b', 'og', loch=LF, sitz=FS, gewicht=2.5, familie='fenster', gh=3)   # untere Scheibe aus Ornamentglas
schiebefenster(b, glas='glas_b', frost=True)
bank(b, FW)

b = K.teil('og_f_zu', 'og', loch=LF, sitz=FS, gewicht=.8, familie='fenster', gh=1.6)   # Rollladen halb unten
schiebefenster(b, glas='glas_b', zu=.55)
bank(b, FW)

b = K.teil('og_f_ac', 'og', loch=LF, sitz=FS, gewicht=1.0, familie='fenster', gh=0)   # Klimagerät auf Konsolen unter dem Fenster
schiebefenster(b, glas='glas_b')
bank(b, FW)
klima(b, -.485, -.74, .05, halter=True, kanal=1.62, seite=-1)

b = K.teil('og_f_stange', 'og', loch=LF, sitz=FS, gewicht=1.0, familie='fenster', gh=.5)   # Wäschestangen auf Auslegern vor dem Fenster
schiebefenster(b, glas='glas_a', frost=True)
bank(b, FW)
for s in (-1, 1):
    x = s * (FW / 2 + .14)
    b.stab((x, .50, 0), (x, .50, .56), .028, 'blech')
    rohr(b, (x, .18, .012), (x, .49, .50), .022, 'blech')
stange(b, -FW / 2 - .30, FW / 2 + .26, .535, .30)
stange(b, -FW / 2 - .26, FW / 2 + .30, .535, .50)
leer = b
b = kopie(leer, 'og_f_waesche', gewicht=.55, gh=.35)
tuch(b, -.62, .535, .50, .34, .72, 'stoff')
hemd(b, -.16, .53, .50, 'stoff_n')
hemd(b, .38, .53, .50, 'stoff')
tuch(b, .55, .535, .30, .4, .46, 'stoff_s')
b = kopie(leer, 'og_f_waesche2', gewicht=.55, gh=.35)
hemd(b, -.58, .53, .50, 'stoff_g')
tuch(b, -.08, .535, .50, .46, .58, 'stoff_b')
tuch(b, .56, .535, .50, .32, .80, 'stoff_r')

b = K.teil('og_f_gelaender', 'og', loch=LF, sitz=FS, gewicht=1.6, familie='fenster', gh=1.6)   # Fenstergeländer; bei einigen hängt Bettzeug darüber
schiebefenster(b, glas='glas_a')
bank(b, FW)
for y in (.10, .36, .62):
    b.stab((-FW / 2 + .02, y, .12), (FW / 2 - .02, y, .12), .026, 'alu')
for s in (-1, 1):
    b.stab((s * (FW / 2 - .02), .10, .12), (s * (FW / 2 - .02), .62, .12), .026, 'alu')
    b.stab((s * (FW / 2 - .02), .62, 0), (s * (FW / 2 - .02), .62, .12), .026, 'alu')
    b.stab((s * (FW / 2 - .02), .10, 0), (s * (FW / 2 - .02), .10, .12), .026, 'alu')
leer = b
b = kopie(leer, 'og_f_futon', gewicht=.35, gh=.3)
futon(b, -.72, .22, .633, .107, .133, h=.60, m='bett_a', saat=1)
b = kopie(leer, 'og_f_futon2', gewicht=.35, gh=.3)
futon(b, -.10, .74, .633, .107, .133, h=.52, m='bett_k', saat=3)

# kleines Fenster von Bad oder Küche, daneben Durchlauferhitzer und Abluft
KW, KH = .74, .57
LK = bogen('gerade', -KW / 2, KW / 2, 0, KH)
b = K.teil('og_klein', 'og', loch=LK, sitz=1.42, gewicht=.9, familie='fenster', gh=1.7)
schiebefenster(b, KW, KH, glas='milch')
bank(b, KW)
b.quader(.62, .12, 0, .80, .30, .09, 'blech', ohne='h')     # Wetterhaube der Abluft
b.quader(.64, .08, .0, .78, .12, .07, 'dunkel', ohne='ho')


def erhitzer(b, unten_):
    """Durchlauferhitzer links neben dem Fenster. unten_: so tief führen die Rohre; None = kurze Bögen in die Wand"""
    b.quader(-1.02, -.62, .03, -.60, -.06, .25, 'kunst', ohne='vh')
    tafel(b, 'kessel', -1.02, -.62, -.60, -.06, .25)
    for x in (-.92, -.81, -.70):
        if unten_ is None:
            b.stab((x, -.76, .08), (x, -.62, .08), .03, 'blech')
            b.quader(x - .022, -.80, 0, x + .022, -.755, .10, 'blech', ohne='h')
        else:
            b.stab((x, unten_, .08), (x, -.62, .08), .03, 'blech')


klein = b
b = kopie(klein, 'og_klein_therme', gewicht=.7, gh=0, satz='block')
erhitzer(b, None)
b = kopie(klein, 'eg_h_klein', gewicht=1.4, satz='haus', art='fenster', sitz=1.42)     # Bad im Erdgeschoss des Wohnhauses
b.rolle = 'eg'
b.meta.pop('familie')
erhitzer(b, -1.42)

# ====================================================================================================
# Obergeschoss, Familie "mansion": das ganze Feld ist ein Balkon zwischen Wandscheiben und Deckenplatten
# ====================================================================================================
BW, BH, BT, BP, SL, PF, BR = 2.7, 2.85, .9, .22, .17, .10, 1.08   # Breite, Höhe, Tiefe hinter der Wandebene, Überstand, Deckenstärke, halbe Wandscheibe, Brüstungshöhe
LB = bogen('gerade', -BW / 2, BW / 2, 0, BH)


def nische(b, tief, vor, pf):
    """Zurückgesetztes Feld zwischen Wandscheiben: Deckenstirn, Decke, Boden, Seiten, Rückwand"""
    x0, x1, yc = -BW / 2, BW / 2, BH - SL
    vorn(b, x0, yc, x1, BH, vor, 'beton')                      # Stirn der Decke
    unten(b, x0, -tief, x1, vor, yc, 'untersicht')
    if vor > .01:
        oben(b, x0, 0, x1, vor, BH, 'beton')
        unten(b, x0, 0, x1, vor, 0, 'untersicht')
        links(b, x0, yc, 0, BH, vor, 'beton')
        rechts(b, x1, yc, 0, BH, vor, 'beton')
    oben(b, x0 + pf, -tief, x1 - pf, max(vor - .12, 0), .004, 'innen')
    for s in (-1, 1):                                          # Wandscheiben zwischen den Wohnungen
        vorn(b, min(s * BW / 2, s * (BW / 2 - pf)), 0, max(s * BW / 2, s * (BW / 2 - pf)), yc, 0, 'bruest')
    rechts(b, x0 + pf, 0, -tief, yc, 0, 'innen')
    links(b, x1 - pf, 0, -tief, yc, 0, 'innen')
    vorn(b, x0 + pf, 0, x1 - pf, yc, -tief, 'innen')           # Rückwand
    return x0, x1, yc


def balkonfeld(name, gewicht, art, glas, tuer=-.22, **meta):
    # nur zur Straße: an zwei Wänden derselben Hausecke steckten die tiefen Balkone ineinander, ihre Decken flimmerten. Giebel haben auch in echt nur kleine Fenster
    b = K.teil(name, 'og', loch=LB, voll=1, breite=BW, gewicht=gewicht, familie='mansion', satz='block', **{'vorn': 1, **meta})
    x0, x1, yc = nische(b, BT, BP, PF)
    LD = bogen('gerade', tuer - .85, tuer + .85, .06, 2.04)
    b.zug([(0, -BT), (0, -BT + .035), (-.04, -BT + .035)], LD, 'alu')
    vorn(b, tuer - .81, .10, tuer + .81, 2.0, -BT + .012, glas)
    vorn(b, tuer - .03, .10, tuer + .03, 2.0, -BT + .036, 'alu')
    b.stab((x1 - PF - .09, 0, -BT + .09), (x1 - PF - .09, yc, -BT + .09), .075, 'kunst')   # Fallrohr
    if art == 'fest':       # geschlossene Brüstung in der Hausfarbe, obenauf ein Handlauf
        vorn(b, x0, 0, x1, BR, BP, 'bruest')
        links(b, x0, 0, 0, BR, BP, 'bruest')
        rechts(b, x1, 0, 0, BR, BP, 'bruest')
        hinten(b, x0 + PF, 0, x1 - PF, BR, BP - .12, 'innen')
        b.quader(x0, BR, BP - .14, x1, BR + .04, BP + .015, 'alu', ohne='u')
    else:                   # Aufkantung aus Beton, darüber Rahmen aus Aluminium mit trüben Tafeln
        vorn(b, x0, 0, x1, .20, BP, 'beton')        # Aufkantung bis an den unteren Holm: kein Lichtschlitz über dem Boden
        links(b, x0, 0, 0, .20, BP, 'beton')
        rechts(b, x1, 0, 0, .20, BP, 'beton')
        oben(b, x0, BP - .12, x1, BP, .20, 'beton')
        hinten(b, x0 + PF, 0, x1 - PF, .20, BP - .12, 'innen')
        zt = BP - .05
        b.quader(x0, BR, zt - .03, x1, BR + .045, zt + .03, 'alu', ohne='u')
        b.quader(x0, .20, zt - .02, x1, .24, zt + .02, 'alu', ohne='h')
        for i in range(4):
            x = x0 + .03 + i * (BW - .06) / 3
            b.quader(x - .025, .24, zt - .02, x + .025, BR, zt + .02, 'alu', ohne='ou')
        for i in range(3):
            xa = x0 + .03 + i * (BW - .06) / 3
            beidseitig(b, xa + .025, .24, xa + (BW - .06) / 3 - .025, BR, zt, 'milch')
        for s in (-1, 1):       # seitlicher Abschluss zwischen Geländer und Wandscheibe
            (links if s < 0 else rechts)(b, s * BW / 2, .20, 0, BR, zt - .02, 'milch')      # bis an den Holm, nicht in ihn hinein
    return b


def waeschestange(b):
    for x in (-.95, .95):
        b.stab((x, BH - SL - .42, -.12), (x, BH - SL, -.12), .022, 'blech')
    stange(b, -1.12, 1.12, BH - SL - .42, -.12)


YW = BH - SL - .42
fest = balkonfeld('og_bk_a', 4.2, 'fest', 'glas_a', achse='bk_fest')
waeschestange(fest)
glasb = balkonfeld('og_bk_b', 2.6, 'tafel', 'glas_b', tuer=.2, achse='bk_tafel')
klima(glasb, -.72, .095, -BT + .06)      # Füße auf dem Boden: ragt etwas unter null, hebt das Haussystem den ganzen Balkon an und darunter klafft ein Spalt
waeschestange(glasb)
b = balkonfeld('og_bk_c', 1.8, 'fest', 'glas_b', tuer=.1)      # Klimagerät auf dem Balkonboden, dahinter Rohrkanal zur Decke
klima(b, -.86, .095, -BT + .06, kanal=.0)
b.quader(-1.20, .15, -BT, -1.13, BH - SL, -BT + .06, 'kunst', ohne='hou')
waeschestange(b)
# je Wäsche und Bettzeug eigene Zusammenstellungen; zusammen hängt an etwa jedem fünften Balkon etwas
b = kopie(fest, 'og_bk_a1', gewicht=.42)
futon(b, -1.08, -.02, BR + .04, BP - .14, BP + .015, h=.60, m='bett_a', saat=2)
tuch(b, .55, YW, -.12, .34, .55, 'stoff')
b = kopie(fest, 'og_bk_a2', gewicht=.42)
for x, m in ((-.78, 'stoff_n'), (-.20, 'stoff'), (.34, 'stoff_g')):
    hemd(b, x, YW, -.12, m)
tuch(b, .82, YW, -.12, .34, .70, 'stoff_s')
b = kopie(fest, 'og_bk_a3', gewicht=.36)
futon(b, .10, .98, BR + .04, BP - .14, BP + .015, h=.50, m='bett_c', saat=5)
b = kopie(fest, 'og_bk_a4', gewicht=.36)
tuch(b, -.55, YW, -.12, 1.0, .85, 'bett_b')
hemd(b, .50, YW, -.12, 'stoff_r')
b = kopie(glasb, 'og_bk_b1', gewicht=.42)
tuch(b, .30, YW, -.12, .44, .62, 'stoff_b')
tuch(b, .80, YW, -.12, .30, .50, 'stoff')
b = kopie(glasb, 'og_bk_b2', gewicht=.36)
futon(b, -.30, .62, BR + .045, BP - .08, BP - .02, h=.56, m='bett_k', saat=8)

# ====================================================================================================
# Obergeschoss, Familie "gang": offener Laubengang vor den Wohnungstüren (Stahltür, Küchenfenster mit Gitter, Zählerschrank)
# ====================================================================================================
GT = 1.25


def gangfeld(name, gewicht, art, sp=1):
    b = K.teil(name, 'og', loch=LB, voll=1, breite=BW, gewicht=gewicht, familie='gang', satz='block', vorn=1)
    x0, x1, yc = nische(b, GT, 0, .08)
    zr = -GT
    xt, xf, xz = sp * -.62, sp * .52, sp * -1.17
    vorn(b, xt - .47, 0, xt + .47, 2.06, zr + .006, 'blech')            # Zarge und Türblatt
    vorn(b, xt - .41, .03, xt + .41, 2.0, zr + .014, 'alu')
    vorn(b, xt - .14, 1.02, xt + .14, 1.06, zr + .018, 'blech')
    b.quader(xt + sp * .27, .95, zr + .014, xt + sp * .34, 1.07, zr + .07, 'blech', ohne='h')
    vorn(b, xz - .10, .25, xz + .10, 1.95, zr + .01, 'kunst')            # Zählerschrank
    tafel(b, 'zaehler', xz - .08, 1.35, xz + .08, 1.59, zr + .014, rau=.3, dichte=.8)
    vorn(b, xf - .50, 1.08, xf + .50, 1.88, zr + .006, 'alu')            # Küchenfenster mit Gitter
    vorn(b, xf - .46, 1.12, xf + .46, 1.84, zr + .012, 'milch')
    for i in range(7):
        x = xf - .42 + i * .14
        vorn(b, x - .011, 1.06, x + .011, 1.90, zr + .07, 'alu')
    for y in (1.14, 1.80):
        vorn(b, xf - .52, y, xf + .52, y + .022, zr + .075, 'alu')
    if art == 'fest':       # geschlossene Brüstung
        vorn(b, x0, 0, x1, 1.15, .02, 'bruest')
        hinten(b, x0 + .08, 0, x1 - .08, 1.15, -.13, 'innen')
        b.quader(x0, 1.15, -.15, x1, 1.19, .02, 'alu', ohne='u')
    else:                   # Aufkantung, darüber Geländer aus Flachstäben
        vorn(b, x0, 0, x1, .14, .02, 'beton')
        oben(b, x0, -.12, x1, .02, .14, 'beton')
        b.quader(x0, 1.12, -.08, x1, 1.16, -.02, 'alu', ohne='u')
        beidseitig(b, x0, .22, x1, .26, -.05, 'alu')
        for i in range(19):
            x = x0 + .075 + i * (BW - .15) / 18
            beidseitig(b, x - .012, .26, x + .012, 1.12, -.05, 'alu')
    return b


b = gangfeld('og_gang_a', 2.6, 'fest')
b = gangfeld('og_gang_b', 1.6, 'stab', -1)
b.quader(.55, .004, -GT + .05, .85, .30, -GT + .20, 'kunst', ohne='hu')     # Gaszähler am Boden

# ====================================================================================================
# Treppenhaus: offene Fluchttreppe aus Stahl in einer Spalte der Schauseite (Regel "erker"), je Geschoss ein Stück
# ====================================================================================================
TT, PL, STB = 1.9, .55, .88      # Tiefe des Schachts, Podestbreite, Laufbreite
b = K.teil('erker_treppe', 'erker', loch=LB, breite=BW, satz='block')
x0, x1 = -BW / 2, BW / 2
vorn(b, x0, 0, x1, BH, -TT, 'innen')
rechts(b, x0 + .005, 0, -TT, BH, 0, 'innen')      # 5 mm vor der Laibung, die das Haussystem um die Öffnung mauert
links(b, x1 - .005, 0, -TT, BH, 0, 'innen')


def lauf(b, xa, ya, xb, yb, za, zb, n=8, gel=True, bis=None):
    """Treppenlauf von (xa, ya) hinauf nach (xb, yb) zwischen za (hinten) und zb (vorn): Stufen, Untersicht, Wange vorn, Geländer"""
    d, tr, st = (1 if xb > xa else -1), abs(xb - xa) / n, (yb - ya) / n
    for i in range(n):
        x, y = xa + d * i * tr, ya + i * st
        (links if d > 0 else rechts)(b, x, y, za, y + st, zb, 'stahl')
        oben(b, min(x, x + d * tr), za, max(x, x + d * tr), zb, y + st, 'stahl')
    u, kl = .17, lambda y: min(max(y, 0.), BH)      # nichts darf über das Geschoss hinausragen: das Teil wird auf die Geschosshöhe gedehnt
    q = [(xa, kl(ya - u), za), (xb, yb - u, za), (xb, yb - u, zb), (xa, kl(ya - u), zb)]
    b.viereck(*(q if d > 0 else q[::-1]), 'stahl')
    (xl, yl), (xr, yr) = sorted(((xa, ya), (xb, yb)))
    b.viereck((xl, kl(yl - u), zb), (xr, kl(yr - u), zb), (xr, kl(yr + st + .04), zb), (xl, kl(yl + st + .04), zb), 'stahl')     # Wange
    if gel:
        ho = .95 + st
        t = 1. if bis is None else max(0., min(1., (bis - (yl if d > 0 else yr) - ho - .05) / abs(yr - yl)))
        if d > 0:
            xr, yr = xl + (xr - xl) * t, yl + (yr - yl) * t
        else:
            xl, yl = xr + (xl - xr) * t, yr + (yl - yr) * t
        b.viereck((xl, yl + ho, zb), (xr, yr + ho, zb), (xr, yr + ho + .05, zb), (xl, yl + ho + .05, zb), 'stahl')
        m = max(1, round(abs(xr - xl) / .2))
        for i in range(m + 1):
            x = xl + (xr - xl) * i / m
            y = yl + (yr - yl) * i / m
            b.viereck((x - .012, y + st + .04, zb), (x + .012, y + st + .04, zb), (x + .012, y + ho, zb), (x - .012, y + ho, zb), 'stahl')


def gelaender(b, xa, xb, y, z):
    vorn(b, xa, y + .95, xb, y + 1.0, z, 'stahl')
    m = max(1, round((xb - xa) / .14))
    for i in range(m + 1):
        x = xa + (xb - xa) * i / m
        vorn(b, x - .012, y, x + .012, y + .95, z, 'stahl')


ym = BH / 2
lauf(b, x0 + PL, 0, x1 - PL, ym, -.04 - STB, -.04)                       # vorderer Lauf: vom Geschoss zum Zwischenpodest
lauf(b, x1 - PL, ym, x0 + PL, BH, -TT + .04, -TT + .04 + STB, bis=BH)    # hinterer Lauf: weiter zum nächsten Geschoss
oben(b, x1 - PL, -TT, x1, 0, ym, 'stahl')                                  # Zwischenpodest rechts
unten(b, x1 - PL, -TT, x1, 0, ym - .12, 'stahl')
vorn(b, x1 - PL, ym - .12, x1, ym, 0, 'stahl')
links(b, x1 - PL, ym - .12, -TT, ym, 0, 'stahl')
gelaender(b, x1 - PL, x1, ym, -.02)
oben(b, x0, -TT, x0 + PL, 0, .004, 'stahl')                                # Podest am Geschoss links, von unten das des nächsten Geschosses
unten(b, x0, -TT, x0 + PL, 0, BH - .12, 'stahl')
unten(b, x0 + PL, -TT, x1, 0, BH - .006, 'innen')                          # verputzte Decke: sonst läuft das Mosaik der Hauswand über die Untersicht
vorn(b, x0, BH - .12, x0 + PL, BH, 0, 'stahl')
rechts(b, x0 + PL, BH - .12, -TT, BH, 0, 'stahl')
gelaender(b, x0, x0 + PL, .004, -.02)

# ====================================================================================================
# Obergeschoss, Familie "zakkyo": Mieterhaus mit breiten Fenstern, Jalousien und Schrift im Fenster
# ====================================================================================================
ZW, ZH, ZS = 2.1, 1.38, .78
LZ = bogen('gerade', -ZW / 2, ZW / 2, 0, ZH)


def breitfenster(name, gewicht, **meta):
    b = K.teil(name, 'og', loch=LZ, sitz=ZS, gewicht=gewicht, familie='zakkyo', satz='block', **meta)
    rahmen(b, LZ)
    zg = -FT - .022
    vorn(b, -ZW / 2, 0, ZW / 2, ZH, zg, 'glas_c')
    for x in (-ZW / 4, 0, ZW / 4):
        b.quader(x - .024, .034, zg, x + .024, ZH - .034, zg + .02, 'alu', ohne='hou')
    bank(b, ZW)
    return b, zg


b, zg = breitfenster('og_bu_a', 2.5)
vorn(b, -ZW / 2 + .034, ZH * .45, -.024, ZH - .034, zg + .006, 'jalousie')
vorn(b, ZW / 4 + .024, ZH * .2, ZW / 2 - .034, ZH - .034, zg + .006, 'jalousie')

b, zg = breitfenster('og_bu_b', 1.8)
vorn(b, .024, ZH * .62, ZW / 2 - .034, ZH - .034, zg + .006, 'jalousie')
vorn(b, -ZW / 4 + .024, ZH * .35, -.024, ZH - .034, zg + .006, 'jalousie')

b, zg = breitfenster('og_bu_c', 1.2)
vorn(b, -ZW / 2 + .034, ZH * .75, ZW / 2 - .034, ZH - .034, zg + .006, 'jalousie')
klima(b, .55, -.66, .05, halter=True, kanal=.5, seite=1)

for i in range(len(FILME)):       # jede Beschriftung ist ein eigenes, seltenes Stück: ein Büro, ein Fenster
    b = K.teil('anbau_film%d' % (i + 1), 'anbau', platz='fenster', an=['zakkyo'], hoehe=0, anteil=.035, geschosse='og', satz='block')
    y0 = (.05, .86)[i % 2]
    m = druck('film_%d' % (i + 1), 'x', -1.05, 1.05, y0, y0 + .44, rau=.25, schmutz=.1, dichte=.8)
    for j in range(4):
        xa = -1.05 + j * .525
        vorn(b, xa + (.036 if j == 0 else .026), y0, xa + .525 - (.036 if j == 3 else .026), y0 + .44, zg + .012, m)

# ====================================================================================================
# Erdgeschoss
# ====================================================================================================
# Hauseingang: zurückgesetzte Glastür im Aluminiumrahmen, daneben die Briefkästen, darüber der Hausname
TW, TH = 1.9, 2.1
LT = bogen('gerade', -TW / 2, TW / 2, 0, TH)
b = K.teil('eg_tuer', 'eg', art='tuer', loch=LT, sitz=.03, gewicht=2, boden=1, satz='block')
b.laibung(LT, .42, 'bruest', unten=False)
oben(b, -TW / 2, -.42, TW / 2, 0, 0, 'beton')
vorn(b, -TW / 2, 0, TW / 2, TH, -.42, 'glas_c')
b.zug([(0, -.405), (-.045, -.405)], LT, 'alu')
for x in (-.42, .52):
    b.quader(x - .025, .045, -.42, x + .025, TH - .045, -.40, 'alu', ohne='hou')
b.quader(-.42, 1.02, -.42, .52, 1.10, -.39, 'alu', ohne='hlr')
b.stab((.40, .85, -.36), (.40, 1.30, -.36), .03, 'blech')
b.quader(.56, .95, -.41, .93, 1.33, -.33, 'blech', ohne='hv')
tafel(b, 'post', .56, .95, .93, 1.33, -.33, rau=.3)
b.quader(.45, TH + .11, 0, .62, TH + .22, .11, 'kunst', ohne='h')      # Lampe über der Tür
kopie(b, 'eg_tuer_c', gewicht=1.4)        # ohne Namen: für alle Häuser, in deren Nähe die Namen schon vergeben sind
tafel(kopie(b, 'eg_tuer_d', gewicht=1.1), 'name3', -.6, TH + .10, .2, TH + .25, .012, rau=.3)
tafel(b, 'name', -.6, TH + .10, .2, TH + .25, .012, rau=.3)

# zweiter Hauseingang: flache Nische in der Hausfarbe. Links die Glastür im Aluminiumrahmen mit Oberlicht, Trittblech und Stoßgriff, rechts Briefkastenanlage und Klingeltafel, Leuchte in der Decke, Betonvordach
NT = .36
b = K.teil('eg_tuer_b', 'eg', art='tuer', loch=LT, sitz=.03, gewicht=1.6, boden=1, satz='block')
b.laibung(LT, NT, 'bruest', unten=False)
oben(b, -TW / 2, -NT, TW / 2, 0, 0, 'beton')
TA, TB = -TW / 2, .16
vorn(b, TB, 0, TW / 2, TH, -NT, 'bruest')
for x in (TA, TB - .06):                                                         # Rahmen
    b.quader(x, 0, -NT, x + .06, TH, -NT + .05, 'alu', ohne='hou')
for y in (TH - .06, TH - .36):                                                   # Kopf und Kämpfer
    b.quader(TA + .06, y, -NT, TB - .06, y + .06, -NT + .05, 'alu', ohne='hlr')
vorn(b, TA + .06, TH - .30, TB - .06, TH - .06, -NT + .012, 'glas_c')            # Oberlicht
vorn(b, TA + .13, .24, TB - .13, TH - .43, -NT + .012, 'glas_c')                 # Türblatt: Glas im Aluminiumrahmen
for x in (TA + .06, TB - .13):
    b.quader(x, 0, -NT, x + .07, TH - .36, -NT + .035, 'alu', ohne='hou')
b.quader(TA + .13, 0, -NT, TB - .13, .24, -NT + .035, 'alu', ohne='hlru')        # Trittblech
b.quader(TA + .13, TH - .43, -NT, TB - .13, TH - .36, -NT + .035, 'alu', ohne='hlro')
b.stab((TB - .22, .80, -NT + .09), (TB - .22, 1.42, -NT + .09), .032, 'blech')   # Stoßgriff auf zwei Haltern
for y in (.88, 1.34):
    b.stab((TB - .22, y, -NT + .03), (TB - .22, y, -NT + .09), .02, 'blech')
b.quader(.38, .93, -NT, .84, 1.40, -NT + .10, 'blech', ohne='hv')                # Briefkastenanlage, die Stirn ist das Bild der Kästen
tafel(b, 'post', .38, .93, .84, 1.40, -NT + .10, rau=.3)
b.quader(.22, 1.20, -NT, .32, 1.44, -NT + .03, 'kunst', ohne='h')                # Klingeltafel mit Sprechgitter und Taster
vorn(b, .235, 1.35, .305, 1.42, -NT + .032, 'dunkel')
vorn(b, .25, 1.24, .29, 1.28, -NT + .032, 'blech')
b.quader(-.55, TH - .03, -NT + .08, -.25, TH - .002, -NT + .28, 'licht', ohne='o')
b.quader(-1.10, TH + .02, 0, 1.10, TH + .13, .55, 'beton', ohne='h')
kopie(b, 'eg_tuer_e', gewicht=1.2)
tafel(kopie(b, 'eg_tuer_f', gewicht=1.0), 'name4', -.4, TH + .17, .4, TH + .32, .012, rau=.4)
tafel(b, 'name2', -.4, TH + .17, .4, TH + .32, .012, rau=.4)

# Nebeneingang: gestrichene Stahltür mit Zarge, Drücker, Briefschlitz, Spion und Lampe; der Zähler daneben hängt an Rohren bis zum Boden
SW, SH = .86, 2.0
LS2 = bogen('gerade', -SW / 2, SW / 2, 0, SH)
b = K.teil('eg_stahl', 'eg', art='tuer', loch=LS2, sitz=.04, gewicht=1, boden=1, gh=.3)
b.zug([(.045, .02), (0, .02), (0, -.05), (-.04, -.05), (-.04, -.085)], LS2, 'blech')
vorn(b, -SW / 2 + .02, .02, SW / 2 - .02, SH - .02, -.080, 'stahltuer')
for y0, y1 in ((.16, .92), (1.16, 1.84)):       # geprägte Felder
    b.zug([(.0, 0.), (-.012, .006), (-.024, 0.)], [(-.29, y0), (.29, y0), (.29, y1), (-.29, y1)], 'stahltuer')
b.f = [(i, m, uv) for i, m, uv in b.f]
b.v = [(x, y, z - .080) if abs(z) <= .0061 and abs(x) < .30 and .1 < y < 1.9 else (x, y, z) for x, y, z in b.v]
vorn(b, -.15, 1.00, .15, 1.07, -.076, 'blech')
vorn(b, -.13, 1.03, .13, 1.045, -.074, 'dunkel')
vorn(b, .24, .93, .33, 1.11, -.075, 'blech')
b.quader(.20, 1.00, -.05, .32, 1.02, -.03, 'blech')
b.quader(.29, 1.00, -.075, .31, 1.02, -.03, 'blech', ohne='h')
vorn(b, -.02, 1.50, .02, 1.54, -.076, 'dunkel')
b.quader(-.09, SH + .10, 0, .09, SH + .26, .10, 'milch', ohne='h')
b.quader(-.62, -.04, 0, .62, -.004, .34, 'beton', ohne='hu')
b.quader(SW / 2 + .16, 1.35, 0, SW / 2 + .36, 1.65, .09, 'blech', ohne='hv')
tafel(b, 'zaehler', SW / 2 + .16, 1.35, SW / 2 + .36, 1.65, .09, rau=.3)
b.stab((SW / 2 + .26, 0, .04), (SW / 2 + .26, 1.35, .04), .03, 'blech')
rohr_wand(b, SW / 2 + .26, 1.65, 2.02)

# Läden: Glasfront aus Schiebetüren im Aluminiumrahmen, darüber das Schild
LW, LH = 2.0, 1.95
LL = bogen('gerade', -LW / 2, LW / 2, 0, LH)


def ladenschild(b, feld, y=LH + .05):
    b.quader(-1.15, y, 0, 1.15, y + .42, .09, 'dunkel', ohne='hv')
    tafel(b, feld, -1.15, y, 1.15, y + .42, .09, dichte=1.45)


def glasfront(b, glas='glas_c', scheibe=True):
    """scheibe=False: der Laden bekommt einen echten Raum (ladenraum), die Scheibe bleibt weg, weil Bausatzteile undurchsichtig sind"""
    rahmen(b, LL, .11)
    zg = -.132
    if scheibe:
        vorn(b, -LW / 2, 0, LW / 2, LH, zg, glas)
    for x in (-LW / 4, 0, LW / 4):
        b.quader(x - .028, .034, zg, x + .028, LH - .034, zg + .022, 'alu', ohne='hou')
    vorn(b, -LW / 2 + .034, .034, LW / 2 - .034, .26, zg + .01, 'alu')         # Sockelblech der Türen
    vorn(b, -LW / 2 + .034, .92, LW / 2 - .034, .98, zg + .01, 'alu')
    return zg


def kiste(b, x0, y0, z0, x1, y1, z1, m):
    """Schachtel oder Korpus im Laden: ohne Boden und ohne die Seite, die von der Straße wegzeigt"""
    b.quader(x0, y0, z0, x1, y1, z1, m, ohne='uh')


def moebel(b, art, x0, x1, zr, zg, saat=1):
    """Was im Ladenraum steht, alles echte Körper: Theke mit Kasse, davor die Ware des Ladens"""
    rnd, W = random.Random(saat), x1 - x0

    def theke(xa, xb, z, m='raum_h', tief=.40, h=.90):
        kiste(b, xa, 0, z - tief, xb, h, z, m)
        b.quader(xa - .02, h, z - tief - .02, xb + .02, h + .03, z + .03, 'weiss', ohne='h')
        kiste(b, xb - .38, h + .03, z - tief + .06, xb - .12, h + .26, z - .08, 'dunkel')       # Kasse

    def ware(xa, xb, y, z, tief, farben, hoch=(.10, .22), breit=1.):
        x = xa
        while x < xb - .05:
            w = min(rnd.choice((.09, .12, .15, .19)) * breit, xb - x)
            kiste(b, x, y, z - tief * rnd.uniform(.6, 1.), x + w, y + rnd.uniform(*hoch), z, rnd.choice(farben))
            x += w + rnd.choice((.008, .015, .04))

    def stuhl(cx, zm, m='dunkel'):
        kiste(b, cx - .21, .40, zm - .20, cx + .21, .48, zm + .20, m)
        kiste(b, cx - .21, .48, zm + .14, cx + .21, .95, zm + .20, m)
        b.stab((cx, 0, zm), (cx, .40, zm), .07, 'blech')

    if art == 'reinigung':          # Theke, daneben fertige Kleider an der Stange
        theke(x0 + W * .46, x1 - .08, zg - .34, 'weiss')
        stange(b, x0 + .05, x0 + W * .42, 1.60, zg - .46)
        for i, m in enumerate(('stoff_n', 'stoff', 'stoff_r', 'stoff_b')):
            hemd(b, x0 + .16 + i * .185, 1.60, zg - .46, m, 1.1)
    elif art == 'apotheke':         # Theke, davor ein niedriger Tisch voller Packungen
        theke(x0 + W * .50, x1 - .08, zg - .40, 'weiss')
        ware(x0 + W * .52, x1 - .50, .93, zg - .42, .22, ('weiss', 'rot', 'ware_b', 'ware_g', 'stoff_g'), (.08, .16))
        kiste(b, x0 + .08, 0, zg - .62, x0 + W * .42, .72, zg - .22, 'weiss')
        ware(x0 + .10, x0 + W * .42 - .02, .72, zg - .24, .30, ('weiss', 'rot', 'ware_b', 'ware_g', 'stoff_g', 'stoff_r'))
    elif art == 'eisen':            # Stufenregal mit Kästen, Eimer, Besen in der Ecke
        for j in range(3):
            kiste(b, x0 + .06, 0, zr + .05, x0 + W * .52, .36 + j * .36, zg - .26 - j * .19, 'raum_h')
            ware(x0 + .08, x0 + W * .52 - .02, .36 + j * .36, zg - .28 - j * .19, .15, ('rot', 'ware_b', 'dunkel', 'ware_g', 'blech'), (.10, .17), 1.8)
        for i, m in enumerate(('blech', 'ware_b')):
            b.dreh([(.10, 0), (.135, .27), (.12, .27), (0, .23)], x1 - .62 + i * .30, zg - .30 - i * .12, 9, m)
        for i in range(3):
            xa = x1 - .30 + i * .09
            rohr(b, (xa, .07, zg - .48), (xa + .03, 1.42, zr + .07), .028, 'raum_h', 4)
            kiste(b, xa - .12, 0, zg - .52, xa + .12, .09 - i * .012, zg - .44 - i * .008, ('ware_g', 'stoff_g', 'rot')[i])     # jeder Besenkopf etwas niedriger und weiter hinten: sie überlappen sich
    elif art == 'friseur':          # zwei Stühle vor den Spiegeln, Rollwagen
        for cx in (x0 + W * .28, x0 + W * .66):
            stuhl(cx, zg - .48)
        kiste(b, x1 - .34, 0, zr + .10, x1 - .06, .78, zr + .46, 'weiss')
        ware(x1 - .32, x1 - .08, .78, zr + .44, .2, ('stoff', 'stoff_b', 'dunkel'), (.06, .14))
    elif art == 'cafe':             # Theke hinten, ein Tisch mit zwei Stühlen am Fenster
        theke(x0 + .08, x0 + W * .46, zr + .52)
        cx = x0 + W * .72
        b.dreh([(.03, 0), (.03, .70), (.30, .70), (.30, .735), (0, .735)], cx, zg - .46, 8, 'raum_h')
        for s_ in (-1, 1):
            kiste(b, cx + s_ * .50 - .17, .40, zg - .62, cx + s_ * .50 + .17, .46, zg - .30, 'raum_h')
            kiste(b, cx + s_ * (.50 + .14) - .03, .46, zg - .62, cx + s_ * (.50 + .14) + .03, .86, zg - .30, 'raum_h')
            b.stab((cx + s_ * .50, 0, zg - .46), (cx + s_ * .50, .40, zg - .46), .05, 'dunkel')
    elif art == 'baecker':          # Theke in zwei Stufen dicht hinter der Scheibe, darauf Brote
        for j in range(2):
            kiste(b, x0 + .06, 0, zr + .08, x1 - .06, .62 + j * .30, zg - .10 - j * .26, 'raum_h')
            ware(x0 + .09, x1 - .09, .62 + j * .30, zg - .12 - j * .26, .20, ('brot', 'brot', 'ware_g'), (.07, .12))
    elif art == 'theke':            # Empfang
        theke(x0 + W * .30, x1 - .10, zg - .44, 'dunkel')
    else:                           # zwei Tische mit ausgelegter Ware
        for xa, xb, m in ((x0 + .08, x0 + W * .44, 'weiss'), (x0 + W * .56, x1 - .08, 'raum_h')):
            kiste(b, xa, 0, zg - .62, xb, .74, zg - .22, m)
            ware(xa + .04, xb - .04, .74, zg - .26, .28, ('dunkel', 'raum_h', 'rot', 'weiss', 'stoff_b'), (.07, .13))


RAUMART = {'innen_a': 'reinigung', 'innen_g': 'apotheke', 'innen_j': 'eisen', 'innen_f': 'friseur', 'innen_c': 'cafe', 'innen_y': 'cafe', 'innen_h': 'baecker', 'innen_k': 'theke'}


def ladenraum(b, innen, zg, x0=-LW / 2 + .034, x1=LW / 2 - .034, y1=LH - .034, T=.92, bild=None, saat=1):
    """Raum hinter der Ladenfront mit echter Tiefe: Boden, Wände, Decke mit Leuchten; das gemalte Regal hängt an der Rückwand, davor stehen Theke und Ware als Körper.
    Rahmen, Sprossen und Sockelblech der Front stehen davor; eine Scheibe gibt es nicht"""
    zr = zg - T
    u0, u1, v0, v1 = bild or (-.966, .966, .26, LH - .034)
    vorn(b, x0, 0, x1, y1, zr, druck(innen, 'x', u0, u1, v0, v1, rau=.8, schmutz=.05, dichte=.5))
    links(b, x1, 0, zr, y1, zg, 'raum_w')
    rechts(b, x0, 0, zr, y1, zg, 'raum_w')
    oben(b, x0, zr, x1, zg, .004, 'raum_b')
    unten(b, x0, zr, x1, zg, y1, 'raum_w')
    for x in (x0 + (x1 - x0) * .28, x0 + (x1 - x0) * .72):
        b.quader(x - .06, y1 - .04, zr + .14, x + .06, y1 - .002, zg - .14, 'licht', ohne='o')
    moebel(b, RAUMART.get(innen, 'tisch'), x0, x1, zr, zg, saat)


b = K.teil('eg_laden_a', 'eg', art='laden', loch=LL, sitz=.04, gewicht=1.0, boden=1, breit=1, satz='block')
zg = glasfront(b, scheibe=False)
ladenraum(b, 'innen_a', zg, saat=1)
ladenschild(b, 'laden_a')
tafel(b, 'offen', .12, 1.30, .46, 1.43, zg + .024, rau=.5)
plakat(b, 4, -.264, 1.35, zg + .012)

b = K.teil('eg_laden_b', 'eg', art='laden', loch=LL, sitz=.04, gewicht=1.1, boden=1, breit=1, satz='block')   # mit Zeltdach
def offener_laden(b, T=.75):
    """Front ganz offen: Boden, Wände und Decke des Raums, Rollladenkasten unter dem Sturz"""
    b.zug([(.03, .012), (0, .012), (0, -.12)], LL, 'blech')
    vorn(b, -LW / 2, 0, LW / 2, LH, -T, 'weiss')
    links(b, LW / 2, 0, -T, LH, -.12, 'weiss')
    rechts(b, -LW / 2, 0, -T, LH, -.12, 'weiss')
    oben(b, -LW / 2, -T, LW / 2, 0, .004, 'beton')
    unten(b, -LW / 2, -T, LW / 2, -.12, LH, 'untersicht')
    b.quader(-LW / 2, LH - .14, -.12, LW / 2, LH, -.02, 'blech', ohne='hlro')


offener_laden(b)
for (y0, z0, y1, z1), f in (((.42, .34, .62, -.12), 'obst'), ((.80, -.16, .98, -.52), 'obst2')):     # Kisten schräg gestellt, davor Bretter und Füße
    b.flaeche([(-.92, y0, z0), (.92, y0, z0), (.92, y1, z1), (-.92, y1, z1)], druck(f, 'x', -.92, .92, y0, y1, rau=.6, schmutz=.1, dichte=1.2))
    b.quader(-.94, y0 - .16, z0, .94, y0 + .03, z0 + .02, 'holz', ohne='hu')
    for s in (-1, 1):
        x = s * .93
        (rechts if s > 0 else links)(b, x, y0 - .16, z1, y0 + .03, z0, 'holz')
b.quader(-.92, 0, .28, -.86, .26, .34, 'holz', ohne='ou')
b.quader(.86, 0, .28, .92, .26, .34, 'holz', ohne='ou')
vorn(b, -.92, .55, .92, .66, -.145, 'holz')
for i in range(5):       # Kartons an der Rückwand
    b.quader(-.90 + i * .37, 1.12, -.74, -.58 + i * .37, 1.34 + .05 * (i % 2), -.56, ['holz', 'kunst', 'block'][i % 3], ohne='hu')
b.quader(-LW / 2, 1.08, -.75, LW / 2, 1.12, -.54, 'holz', ohne='hlr')
MY, MZ = LH + .03, .95
b.viereck((-1.15, MY - .34, MZ), (1.15, MY - .34, MZ), (1.15, MY, .1), (-1.15, MY, .1), 'markise')
b.viereck((1.15, MY - .35, MZ), (-1.15, MY - .35, MZ), (-1.15, MY - .01, .1), (1.15, MY - .01, .1), 'markise')
beidseitig(b, -1.15, MY - .52, 1.15, MY - .34, MZ, 'markise')
for x in (-1.13, 1.13):
    rohr(b, (x, MY - .36, .1), (x, MY - .36, MZ), .022, 'blech')
ladenschild(kopie(b, 'eg_laden_p', gewicht=.6), 'laden_v')
ladenschild(b, 'laden_b')

b = K.teil('eg_laden_zu', 'eg', art='laden', loch=LL, sitz=.04, gewicht=.8, boden=1, breit=1, satz='block')   # Rollladen unten
rahmen(b, LL, .08, 'blech')
vorn(b, -LW / 2, 0, LW / 2, LH, -.10, 'rolltor')
b.quader(-LW / 2 + .034, .0, -.10, LW / 2 - .034, .07, -.07, 'blech', ohne='hlru')
kopie(b, 'eg_laden_zu3', gewicht=.3)       # aufgegeben, ohne Schild
ladenschild(kopie(b, 'eg_laden_zu2', gewicht=.5), 'laden_l')
ladenschild(b, 'laden_d')

b = K.teil('eg_laden_c', 'eg', art='laden', loch=LL, sitz=.04, gewicht=0.8, boden=1, breit=1, satz='block')   # Makler: das Fenster voller Aushänge
zg = glasfront(b)
ladenschild(b, 'laden_e')
tafel(b, 'aushang', -.955, .30, -.045, 1.62, zg + .008, rau=.5, dichte=.7)
tafel(b, 'aushang', .045, .30, .955, 1.62, zg + .008, rau=.5, dichte=.7)

b = K.teil('eg_laden_d', 'eg', art='laden', loch=LL, sitz=.04, gewicht=0.8, boden=1, breit=1, satz='block')   # Friseur mit Drehsäule
zg = glasfront(b, scheibe=False)
ladenraum(b, 'innen_f', zg, saat=2)
ladenschild(b, 'laden_f')
b.quader(.87, .90, .03, 1.03, .96, .19, 'weiss', ohne='h')
b.quader(.87, 1.46, .03, 1.03, 1.52, .19, 'weiss', ohne='h')
tafel(b, 'pol', .88, .96, 1.02, 1.46, .18, rau=.3)
tafel_quer(b, 'pol', 1.02, .04, .18, .96, 1.46, 1, rau=.3)
tafel_quer(b, 'pol', .88, .04, .18, .96, 1.46, -1, rau=.3)

b = K.teil('eg_laden_e', 'eg', art='laden', loch=LL, sitz=.04, gewicht=.9, boden=1, breit=1, satz='block')   # Apotheke
zg = glasfront(b, scheibe=False)
ladenraum(b, 'innen_g', zg, saat=3)
ladenschild(b, 'laden_g')
plakat(b, 2, .264, 1.30, zg + .012)
b.quader(-1.13, 2.52, .10, -1.07, 2.86, .44, 'weiss', ohne='h')     # grünes Kreuz quer zur Wand
for s in (-1, 1):
    x = -1.10 + s * .032
    for y0, y1, z0, z1 in ((2.64, 2.74, .13, .41), (2.55, 2.64, .22, .32), (2.74, 2.83, .22, .32)):
        (rechts if s > 0 else links)(b, x, y0, z0, y1, z1, 'laub')
b.stab((-1.10, 2.69, 0), (-1.10, 2.69, .10), .03, 'blech')

b = K.teil('eg_laden_f', 'eg', art='laden', loch=LL, sitz=.04, gewicht=.9, boden=1, breit=1, satz='block')   # Bäcker: Holzrahmen, Streifenmarkise in Creme
b.zug([(.06, .02), (0, .02), (0, -.10), (-.06, -.10), (-.06, -.14)], LL, 'holz')
ladenraum(b, 'innen_h', -.128, x0=-LW / 2 + .05, x1=LW / 2 - .05, y1=LH - .05, T=.80, bild=(-.95, .95, .52, LH - .05), saat=4)
vorn(b, -LW / 2 + .05, 0, LW / 2 - .05, .55, -.11, 'holz')
for x in (-.32, .32):
    b.quader(x - .03, .0, -.13, x + .03, LH - .05, -.09, 'holz', ohne='hou')
b.quader(-LW / 2 + .05, .52, -.13, LW / 2 - .05, .58, -.06, 'holz', ohne='hlr')
ladenschild(kopie(b, 'eg_laden_m', gewicht=.7), 'laden_q')       # Süßwaren in derselben Holzfront
ladenschild(b, 'laden_h')

b = K.teil('eg_laden_g', 'eg', art='laden', loch=LL, sitz=.04, gewicht=.8, boden=1, breit=1, satz='block')   # Blumenladen: Eimer mit Schnittblumen auf Stufen
offener_laden(b, .8)
b.quader(-.92, .0, -.78, .92, .62, -.46, 'holz', ohne='hu')
b.quader(-.92, .0, -.46, .92, .30, -.10, 'holz', ohne='hu')
rnd = random.Random(4)
for x, y0, z, r, bl in ((-.70, 0, .22, .13, 'blume_r'), (-.32, 0, .26, .12, 'blume_w'), (.10, 0, .20, .14, 'blume_g'), (.62, 0, .24, .13, 'laub'), (-.62, .30, -.28, .11, 'blume_g'), (-.20, .30, -.28, .12, 'blume_r'),
                         (.26, .30, -.28, .11, 'laub'), (.70, .30, -.28, .12, 'blume_w'), (-.50, .62, -.62, .12, 'blume_w'), (.02, .62, -.62, .13, 'blume_r'), (.55, .62, -.62, .12, 'blume_g')):
    b.dreh([(r * .72, 0), (r, r * 2.0), (r * .9, r * 2.0), (0, r * 1.8)], x, z, 9, 'blech', y0=y0)
    for i in range(13):
        w, q, h = i * 2.4, r * 1.25 * math.sqrt((i + .5) / 13), r * 2.0 + .10 + .16 * rnd.random()
        cx, cy, cz, g = x + q * math.sin(w), y0 + h - q * .35, z + q * math.cos(w), r * (.34 if i % 3 else .46)
        n_ = (math.sin(w) * .8, .9, math.cos(w) * .8 + .5)
        ln = math.sqrt(sum(v * v for v in n_))
        n_ = [v / ln for v in n_]
        u = (n_[2], 0, -n_[0])
        lu = math.hypot(u[0], u[2]) or 1
        u = (u[0] / lu, 0, u[2] / lu)
        v = (n_[1] * u[2] - n_[2] * u[1], n_[2] * u[0] - n_[0] * u[2], n_[0] * u[1] - n_[1] * u[0])
        if v[1] < 0:
            v = tuple(-t_ for t_ in v)
        p = [tuple((cx, cy, cz)[t_] + g * (math.cos(R_) * u[t_] + math.sin(R_) * v[t_]) for t_ in range(3)) for R_ in (0, 1.05, 2.09, 3.14, 4.19, 5.24)]
        b.flaeche(p, bl if i % 3 else 'laub', jh.eben(p, insel_fuer(b, bl if i % 3 else 'laub', g)))
ladenschild(b, 'laden_i')

b = K.teil('eg_laden_h', 'eg', art='laden', loch=LL, sitz=.04, gewicht=.7, boden=1, breit=1, satz='block')   # Eisenwaren
zg = glasfront(b, scheibe=False)
ladenraum(b, 'innen_j', zg, saat=5)
ladenschild(b, 'laden_j')
plakat(b, 7, .264, 1.36, zg + .012)
for i, x in enumerate((-.86, -.66, -.46)):       # Eimer und Besen vor der Tür
    b.dreh([(.09, 0), (.125, .25), (.11, .25), (0, .21)], x, .26, 12, ['blech', 'rot', 'kunst'][i])


def schauladen(name, gewicht, feld, innen, plakate=()):
    b = K.teil(name, 'eg', art='laden', loch=LL, sitz=.04, gewicht=gewicht, boden=1, breit=1, satz='block')
    zg = glasfront(b, scheibe=False)
    ladenraum(b, innen, zg, saat=len(name) * 7 + ord(name[-1]))
    ladenschild(b, feld)
    for nr, x, y in plakate:
        plakat(b, nr, x, y, zg + .012)
    return b


schauladen('eg_laden_i', .8, 'laden_m', 'innen_a', ((1, .264, 1.35),))
b = schauladen('eg_laden_j', .8, 'laden_n', 'innen_c', ((3, -.264, 1.32),))      # Café mit Speisetafel auf dem Gehweg
b.quader(.66, 0, .14, 1.04, .80, .18, 'holz', ohne='u')
tafel(b, 'speise', .69, .08, 1.01, .76, .184, rau=.6)
schauladen('eg_laden_k', .7, 'laden_o', 'innen_m')
schauladen('eg_laden_l', .7, 'laden_p', 'innen_s', ((7, .264, 1.35),))
schauladen('eg_laden_n', .8, 'laden_r', 'innen_f', ((4, -.264, 1.32),))
b = schauladen('eg_laden_o', .7, 'laden_s', 'innen_j')
for i, x in enumerate((.50, .72, .94)):          # Eimer und Besenständer vor der Tür
    b.dreh([(.09, 0), (.125, .25), (.11, .25), (0, .21)], x, .26, 12, ['rot', 'blech', 'holz'][i])

# Gaststätten: Schiebetür aus Holzstäben, kleines Vordach, rote Laterne
GW, GH = 1.7, 1.92
LG = bogen('gerade', -GW / 2, GW / 2, 0, GH)
def lokal(name, gewicht, tafel_, noren, seite, innen, lat=0):
    b = K.teil(name, 'eg', art='laden', loch=LG, sitz=.04, gewicht=gewicht, boden=1, breit=1, satz='block')
    b.zug([(.07, .03), (0, .03), (0, -.10), (-.05, -.10), (-.05, -.12)], LG, 'holz')
    vorn(b, -GW / 2, .58, GW / 2, GH - .04, -.136, 'gast')       # Milchglas vor dem Gastraum, davor echte Holzstäbe. Ein gemalter Raum verschmierte hinter den Stäben zu hellen Flecken
    vorn(b, -GW / 2, 0, GW / 2, .66, -.114, 'holz')
    for i in range(22):
        x = -GW / 2 + .06 + i * (GW - .12) / 21
        if abs(x) > .045:
            b.quader(x - .009, .66, -.13, x + .009, GH - .05, -.112, 'holz', ohne='hou')
    for y in (.05, .62, GH - .09):
        vorn(b, -GW / 2 + .05, y, GW / 2 - .05, y + .07, -.108, 'holz')
    b.quader(-.035, .05, -.12, .035, GH - .05, -.10, 'holz', ohne='hou')
    ladenschild(b, tafel_, GH + .1)
    b.viereck((-1.15, GH - .02, .62), (1.15, GH - .02, .62), (1.15, GH + .1, .09), (-1.15, GH + .1, .09), 'dunkel')
    b.viereck((1.15, GH - .05, .62), (-1.15, GH - .05, .62), (-1.15, GH + .07, .09), (1.15, GH + .07, .09), 'holz')
    vorn(b, -1.15, GH - .05, 1.15, GH - .02, .62, 'dunkel')
    if noren:       # kurzer Noren in drei Bahnen
        b.stab((-GW / 2 + .02, GH - .06, .05), (GW / 2 - .02, GH - .06, .05), .024, 'holz')
        m = druck(noren, 'x', -.78, .78, GH - .57, GH - .05, rau=.95, schmutz=.2, dichte=1.6, tex='Fabric062', breite=.4, streifen=0, falten=.2)
        ym = GH - .29
        for i in range(3):          # jede Bahn hängt oben glatt an der Stange und schwingt unten in zwei Wellen aus; zwischen den Bahnen ein Schlitz
            xa, xb = -.78 + i * .52 + (.007 if i else 0), -.78 + (i + 1) * .52 - (.007 if i < 2 else 0)
            w = lambda x_, t_: .058 + t_ * (.022 * math.sin(x_ * 23 + i * 1.7) + .010 * math.sin(x_ * 51 + i))
            for q in range(4):
                ua, ub = xa + (xb - xa) * q / 4, xa + (xb - xa) * (q + 1) / 4
                b.viereck((ua, ym, w(ua, .45)), (ub, ym, w(ub, .45)), (ub, GH - .05, .058), (ua, GH - .05, .058), m)      # eine Lage, siehe tuch()
                b.viereck((ua, GH - .57 + .012 * math.sin(ua * 9), w(ua, 1.)), (ub, GH - .57 + .012 * math.sin(ub * 9), w(ub, 1.)), (ub, ym, w(ub, .45)), (ua, ym, w(ua, .45)), m)
    xl = seite * (GW / 2 + .22)
    b.dreh([(.05, 0), (.11, .045), (.145, .12), (.155, .19), (.145, .26), (.11, .335), (.05, .38)], xl, .30, 12, laternenstoff(lat, xl, 1.18) if lat else 'laterne', y0=1.18)
    b.dreh([(.0, -.03), (.06, -.03), (.06, 0)], xl, .30, 12, 'eisen', y0=1.18)
    b.dreh([(.06, .38), (.06, .41), (.0, .41)], xl, .30, 12, 'eisen', y0=1.18)
    b.stab((xl, 1.59, .30), (xl, 1.86, .30), .012, 'eisen')
    b.stab((xl, 1.86, 0), (xl, 1.86, .32), .02, 'eisen')


lokal('eg_lokal', .9, 'laden_c', 'noren_r', 1, 'innen_c', 1)
lokal('eg_lokal2', .9, 'laden_k', 'noren_i', -1, 'innen_y', 2)
lokal('eg_lokal3', .7, 'laden_l', 'noren_s', 1, 'innen_c', 3)
lokal('eg_lokal4', .7, 'laden_t', 'noren_u', -1, 'innen_y', 4)
lokal('eg_lokal5', .7, 'laden_u', None, 1, 'innen_c', 5)

# Zwei Getränkeautomaten vor glatter Wand
b = K.teil('eg_automat', 'eg', art='automat', vorn=1, einmal=1, sitz=0, gewicht=.9, boden=1, breit=1, satz='block')      # nur zur Straße, nie im Hof
for x, feld, farbe in ((-.52, 'automat_a', 'weiss'), (.52, 'automat_b', 'rot')):
    b.quader(x - .5, .03, .04, x + .5, 1.83, .74, farbe, ohne='vhu')
    tafel(b, feld, x - .5, .03, x + .5, 1.83, .74, rau=.3, dichte=1.0)
    b.quader(x - .5, 1.76, .74, x + .5, 1.83, .79, farbe, ohne='h')
    b.quader(x - .46, 0, .08, x + .46, .03, .70, 'dunkel', ohne='hou')
    oben(b, x - .5, .04, x + .5, .74, 1.83, farbe)

# Glatte Wand mit dem, was sich an Hauswänden sammelt: Klimagerät, Zähler, Rohre, Schild vom Parkplatz
b = K.teil('eg_wand', 'eg', art='fenster', sitz=0, gewicht=1.5, boden=1, satz='block', gh=1.4)
klima(b, -.55, .10, .06, kanal=2.2, seite=-1)
b.quader(.30, 1.32, 0, .50, 1.62, .10, 'blech', ohne='hv')
tafel(b, 'zaehler', .30, 1.32, .50, 1.62, .10, rau=.3)
rohr_wand(b, .40, 1.62, 2.2)
b.stab((.40, 0, .04), (.40, 1.32, .04), .03, 'blech')
b.quader(.62, .42, .03, .94, .72, .20, 'blech', ohne='h')      # Gaszähler auf seinen Rohren
b.stab((.70, 0, .11), (.70, .42, .11), .03, 'blech')
b.stab((.86, 0, .11), (.86, .42, .11), .03, 'blech')
b = kopie(b, 'eg_h_wand', satz='haus')
b.profil([(.035, 0), (.035, .40), (0, .425)], -1.02, .96, 'beton')      # der Sockel läuft hinter den Geräten weiter; das Haussystem lässt ihn an diesem Teil aus
K.teile[-2].profil([(.012, 0), (.012, .17), (0, .18)], -1.02, .96, 'fuge')

b = K.teil('eg_parken', 'eg', art='fenster', sitz=0, gewicht=.7, boden=1, satz='block')   # Schild des Monatsparkplatzes, Feuerlöscher
tafel(b, 'parken', -.45, 1.25, .45, 1.85, .025, rau=.4)
b.quader(-.45, 1.25, 0, .45, 1.85, .025, 'blech', ohne='hv')
tafel(b, 'loescher', .72, .40, .94, .90, .15, rau=.4)
b.quader(.72, .40, 0, .94, .90, .15, 'rot', ohne='hv')

# Fenster im Erdgeschoss mit Gitter aus Aluminiumstäben, Ornamentglas
EH = .97
LE = bogen('gerade', -FW / 2, FW / 2, 0, EH)
b = K.teil('eg_fenster', 'eg', art='fenster', loch=LE, sitz=1.05, gewicht=3, gh=3)
schiebefenster(b, FW, EH, glas='milch')
bank(b, FW)
for i in range(9):
    x = -FW / 2 + .05 + i * (FW - .1) / 8
    b.stab((x, -.02, .055), (x, EH + .02, .055), .018, 'alu')
for y in (.10, EH - .10):
    b.stab((-FW / 2 - .03, y, .035), (FW / 2 + .03, y, .035), .022, 'alu')

# ---------- nur Wohnhaus ----------
# Haustür mit gefliestem Podest, Vordach, Briefkasten und Lampe
HW, HH = 1.26, 1.98
LH2 = bogen('gerade', -HW / 2, HW / 2, 0, HH)
b = K.teil('eg_h_tuer', 'eg', art='tuer', loch=LH2, sitz=.16, gewicht=.8, boden=1, satz='haus')
b.zug([(.03, .014), (0, .014), (0, -.16), (-.04, -.16)], LH2, 'alu')
vorn(b, -HW / 2 + .04, .04, .30, HH - .04, -.18, 'holz')            # Türblatt
vorn(b, .30, .04, HW / 2 - .04, HH - .04, -.18, 'milch')            # festes Seitenteil aus Ornamentglas
b.quader(.27, .04, -.18, .33, HH - .04, -.155, 'alu', ohne='hou')
vorn(b, -.20, .50, -.10, 1.75, -.176, 'milch')                      # Lichtschlitz im Türblatt
b.stab((.14, .75, -.13), (.14, 1.45, -.13), .03, 'blech')           # Stoßgriff
def dachplatte(b, q, d, oben_, unten_, rand, kanten):
    """Dünne Platte: q = Ecken der Oberseite (von oben gesehen gegen den Uhrzeigersinn), d = Stärke nach unten, kanten = welche Kanten einen Rand bekommen"""
    u = [(x, y - d, z) for x, y, z in q]
    b.flaeche(q, oben_)
    b.flaeche(u[::-1], unten_)
    for i in kanten:
        j = (i + 1) % len(q)
        b.viereck(u[i], u[j], q[j], q[i], rand)


def zugang(b, feld, seite=-1, art='flach'):
    """Gefliestes Podest, Vordach, daneben die Torsäule (Monchu) mit Briefkasten, Namensschild und Lampe. art: 'flach' = Platte auf zwei schlanken Stützen,
    'giebel' = kleines Satteldach auf zwei Pfosten mit dem Giebel zur Straße, 'krag' = dünnes Blechdach an zwei Zugstäben, daneben ein Sichtschutz aus Holzlamellen"""
    b.quader(-.95, -.16, 0, .95, -.004, 1.0, 'beton', ohne='hu')
    b.quader(-.55, -.16, 1.0, .55, -.08, 1.30, 'beton', ohne='hu')
    if art == 'flach':
        b.quader(-1.0, HH + .16, 0, 1.0, HH + .26, 1.05, 'alu', ohne='hu')
        unten(b, -1.0, 0, 1.0, 1.05, HH + .16, 'untersicht')
        for x in (-.90, .90):
            b.quader(x - .035, 0, .90, x + .035, HH + .16, .97, 'alu', ohne='ou')
    elif art == 'giebel':
        yt, yf, T = HH + .16, HH + .60, 1.12
        dachplatte(b, [(-1.10, yt, 0), (-1.10, yt, T), (0, yf, T), (0, yf, 0)], .05, 'dunkel', 'untersicht', 'dunkel', (0, 1))
        dachplatte(b, [(0, yf, 0), (0, yf, T), (1.10, yt, T), (1.10, yt, 0)], .05, 'dunkel', 'untersicht', 'dunkel', (1, 2))
        b.flaeche([(-.96, yt - .04, T - .07), (.96, yt - .04, T - .07), (0, yf - .10, T - .07)], 'platte')       # Giebelfeld in der Hausfarbe
        b.quader(-1.0, yt - .16, T - .13, 1.0, yt - .04, T - .01, 'alu')                                        # Sturz und Pfosten
        for x in (-.92, .92):
            b.quader(x - .06, 0, T - .13, x + .06, yt - .16, T - .01, 'alu', ohne='ou')
            b.quader(x - .05, yt - .16, 0, x + .05, yt - .06, T - .13, 'alu', ohne='hv')
    else:
        dachplatte(b, [(-.88, HH + .32, 0), (-.88, HH + .21, .96), (.88, HH + .21, .96), (.88, HH + .32, 0)], .035, 'dunkel', 'dunkel', 'dunkel', (0, 1, 2))
        for x in (-.76, .76):
            rohr(b, (x, HH + .80, .01), (x, HH + .23, .86), .022, 'blech')
        x = -seite * .88       # Sichtschutz auf der Seite ohne Torsäule: stehende Latten zwischen zwei Riegeln
        for z in (.09, .23, .37, .51, .65, .79):
            b.quader(x - .018, .04, z, x + .018, HH + .06, z + .075, 'holz', ohne='ou')
        for y in (0., HH + .06):
            b.quader(x - .028, y, .05, x + .028, y + .05, .90, 'holz', ohne='h')
    x = seite * 1.22
    b.quader(x - .16, -.16, .72, x + .16, 1.26, .86, 'platte', ohne='u')
    b.quader(x - .13, .86, .86, x + .13, 1.04, .90, 'blech', ohne='h')
    vorn(b, x - .10, .985, x + .10, 1.005, .902, 'dunkel')
    tafel(b, feld, x - .12, 1.09, x + .12, 1.18, .863, rau=.4)
    b.quader(x - .04, .70, .86, x + .04, .80, .875, 'dunkel', ohne='h')
    b.quader(HW / 2 + .10, 1.72, 0, HW / 2 + .20, 1.94, .10, 'milch', ohne='h')      # Wandlampe


zugang(b, 'familie')

# zweite Haustür: breite Schiebetür mit Sprossen (Hikido) wie an älteren Häusern
b = K.teil('eg_h_tuer2', 'eg', art='tuer', loch=LH2, sitz=.16, gewicht=.7, boden=1, satz='haus')
b.zug([(.05, .02), (0, .02), (0, -.14), (-.04, -.14), (-.04, -.18)], LH2, 'holz')
vorn(b, -HW / 2 + .02, .02, HW / 2 - .02, HH - .02, -.17, 'milch')
for x in (-HW / 2 + .06, -.03, .03, HW / 2 - .06):
    b.quader(x - .03, .02, -.17, x + .03, HH - .02, -.136, 'holz', ohne='hou')
for y in (.06, .56, 1.06, 1.50, HH - .06):
    b.quader(-HW / 2 + .04, y - .02, -.17, HW / 2 - .04, y + .02, -.145, 'holz', ohne='hlr')
vorn(b, -HW / 2 + .06, .08, HW / 2 - .06, .54, -.165, 'holz')
zugang(b, 'familie2', 1, 'krag')

# dritte Haustür: neueres Haus. Blatt aus Aluminium in der Rahmenfarbe mit drei kleinen Scheiben, langer Griff, Seitenteil links; davor das kleine Satteldach
b = K.teil('eg_h_tuer3', 'eg', art='tuer', loch=LH2, sitz=.16, gewicht=.9, boden=1, satz='haus')
b.zug([(.03, .014), (0, .014), (0, -.16), (-.04, -.16)], LH2, 'alu')
vorn(b, -.30, .04, HW / 2 - .04, HH - .04, -.18, 'alu')
vorn(b, -HW / 2 + .04, .04, -.30, HH - .04, -.18, 'milch')
b.quader(-.33, .04, -.18, -.27, HH - .04, -.155, 'alu', ohne='hou')
for y in (1.52, 1.22, .92):
    vorn(b, .22, y, .40, y + .18, -.176, 'milch')
b.stab((-.16, .70, -.13), (-.16, 1.50, -.13), .03, 'blech')
for y in (.74, 1.46):
    b.stab((-.16, y, -.18), (-.16, y, -.13), .02, 'blech')
zugang(b, 'familie', -1, 'giebel')

# vierte Haustür: der Eingang steht als niedriger Vorbau (Genkan) einen Meter vor der Wand, mit eigenem Pultdach. Die Tür sitzt vorn im Vorbau, daneben Briefschlitz, Namensschild und Lampe.
# Das ist die zweite Körperform des Wohnhauses: das Haussystem kennt nur den Grundriss der Karte, der niedrige Flügel kommt deshalb als Teil
GB, GT, GY, GD = 2.2, 1.0, 2.36, -.14       # Breite, Tiefe, Wandhöhe vorn, Mitte der Tür
b = K.teil('eg_h_tuer4', 'eg', art='tuer', loch=LH2, sitz=.16, gewicht=.85, boden=1, satz='haus')
dl, dr = GD - HW / 2, GD + HW / 2
b.flaeche([(-GB / 2, -.16, 0), (-GB / 2, -.16, GT), (-GB / 2, GY, GT), (-GB / 2, GY + .30, 0)], 'platte')
b.flaeche([(GB / 2, -.16, GT), (GB / 2, -.16, 0), (GB / 2, GY + .30, 0), (GB / 2, GY, GT)], 'platte')
vorn(b, -GB / 2, -.16, dl, GY, GT, 'platte')
vorn(b, dr, -.16, GB / 2, GY, GT, 'platte')
vorn(b, dl, HH, dr, GY, GT, 'platte')
vorn(b, dl, -.16, dr, 0, GT, 'beton')
rechts(b, dl, 0, GT - .12, HH, GT, 'alu')
links(b, dr, 0, GT - .12, HH, GT, 'alu')
unten(b, dl, GT - .12, dr, GT, HH, 'alu')
oben(b, dl, GT - .12, dr, GT, 0, 'beton')
vorn(b, dl, 0, dr - .32, HH, GT - .12, 'holz')                       # Türblatt aus Holz, daneben Ornamentglas
vorn(b, dr - .32, 0, dr, HH, GT - .12, 'milch')
b.quader(dr - .35, 0, GT - .12, dr - .29, HH, GT - .095, 'alu', ohne='hou')
vorn(b, dl + .16, .50, dl + .26, 1.75, GT - .116, 'milch')
b.stab((dr - .48, .75, GT - .07), (dr - .48, 1.45, GT - .07), .03, 'blech')
dachplatte(b, [(-GB / 2 - .14, GY + .36, 0), (-GB / 2 - .14, GY - .03, GT + .30), (GB / 2 + .14, GY - .03, GT + .30), (GB / 2 + .14, GY + .36, 0)], .05, 'dunkel', 'untersicht', 'dunkel', (0, 1, 2))
b.quader(-.80, -.16, GT, .52, -.004, GT + .42, 'beton', ohne='hu')   # Stufe
x = dr + .30
b.quader(x - .13, .86, GT, x + .13, 1.04, GT + .04, 'blech', ohne='h')
vorn(b, x - .10, .985, x + .10, 1.005, GT + .042, 'dunkel')
tafel(b, 'familie2', x - .12, 1.12, x + .12, 1.21, GT + .003, rau=.4)
b.quader(x - .05, 1.72, GT, x + .05, 1.94, GT + .10, 'milch', ohne='h')
vorn(b, -GB / 2 + .16, 1.30, dl - .16, 1.78, GT + .004, 'milch')      # schmales Fenster neben der Tür
for x_ in (-GB / 2 + .14, dl - .18):
    b.quader(x_, 1.30, GT, x_ + .04, 1.78, GT + .02, 'alu', ohne='hou')
for y_ in (1.26, 1.78):
    b.quader(-GB / 2 + .14, y_, GT, dl - .14, y_ + .04, GT + .02, 'alu', ohne='h')

# Terrassentür im Erdgeschoss: bodentiefes Schiebefenster über dem Sockel, Rollladen ein Stück herunter, davor ein Trittstein
PH = 1.75
LP = bogen('gerade', -FW / 2, FW / 2, 0, PH)
b = K.teil('eg_h_terrasse', 'eg', art='fenster', loch=LP, sitz=.46, gewicht=2.2, satz='haus')
schiebefenster(b, FW, PH, glas='glas_a', zu=.22)
bank(b, FW)
b.quader(-.45, -.46, 0, .45, -.26, .40, 'beton', ohne='hu')
b = kopie(b, 'eg_h_terrasse2', gewicht=1.1)       # mit lichtem Terrassendach auf zwei Stützen
b.viereck((-1.1, PH + .22, 1.05), (1.1, PH + .22, 1.05), (1.1, PH + .40, .02), (-1.1, PH + .40, .02), 'milch')
b.viereck((1.1, PH + .212, 1.05), (-1.1, PH + .212, 1.05), (-1.1, PH + .392, .02), (1.1, PH + .392, .02), 'milch')
for x in (-1.08, -.36, .36, 1.08):
    for s in (-1, 1):
        q = [(x + s * .02, PH + .17, 1.05), (x + s * .02, PH + .35, .02), (x + s * .02, PH + .39, .02), (x + s * .02, PH + .21, 1.05)]
        b.flaeche(q if s > 0 else q[::-1], 'alu')
b.quader(-1.12, PH + .14, 1.03, 1.12, PH + .24, 1.09, 'alu')
for x in (-1.05, 1.05):
    b.quader(x - .03, -.46, 1.02, x + .03, PH + .14, 1.08, 'alu', ohne='ou')

# Balkon des Wohnhauses: Kasten mit Plattenverkleidung, Handlauf, Stangen für die Wäsche, Bettzeug über der Brüstung
HB, HT = 2.0, .92      # seitlich mindestens 40 cm Abstand zum Nachbarfenster
LD2 = bogen('gerade', -FW / 2, FW / 2, 0, 1.95)
b = K.teil('og_h_balkon', 'og', loch=LD2, sitz=.06, gewicht=1.4, balkon=1, satz='haus')
schiebefenster(b, FW, 1.95, glas='glas_b')
x0, x1 = -HB / 2, HB / 2
vorn(b, x0, -.22, x1, 1.0, HT, 'platte')
links(b, x0, -.22, 0, 1.0, HT, 'platte')
rechts(b, x1, -.22, 0, 1.0, HT, 'platte')
unten(b, x0, 0, x1, HT, -.22, 'innen')
hinten(b, x0 + .1, -.06, x1 - .1, 1.0, HT - .1, 'innen')
rechts(b, x0 + .1, -.06, 0, 1.0, HT - .1, 'innen')
links(b, x1 - .1, -.06, 0, 1.0, HT - .1, 'innen')
oben(b, x0 + .1, 0, x1 - .1, HT - .1, -.06, 'innen')
for (xa, za, xb, zb) in ((x0 - .012, HT - .112, x1 + .012, HT + .012), (x0 - .012, 0, x0 + .112, HT - .112), (x1 - .112, 0, x1 + .012, HT - .112)):
    b.quader(xa, 1.0, za, xb, 1.04, zb, 'alu', ohne='u')
for x in (x0 + .25, x1 - .25):
    b.stab((x, 1.04, HT - .16), (x, 1.78, HT - .16), .028, 'blech')
stange(b, x0 + .08, x1 - .08, 1.74, HT - .16)
leer = b
b = kopie(leer, 'og_h_balkon2', gewicht=.8)
tuch(b, .55, 1.74, HT - .16, .42, .6, 'stoff_b')
hemd(b, .02, 1.74, HT - .16, 'stoff')
hemd(b, -.50, 1.74, HT - .16, 'stoff_r')
b = kopie(leer, 'og_h_balkon3', gewicht=.3)
futon(b, -.88, -.04, 1.04, HT - .112, HT + .012, h=.58, m='bett_b', saat=4)
b = kopie(leer, 'og_h_balkon4', gewicht=.5)
tuch(b, -.30, 1.74, HT - .16, .9, .62, 'bett_c')
tuch(b, .55, 1.74, HT - .16, .30, .55, 'stoff_s')

# ====================================================================================================
# Bänder
# ====================================================================================================
ATT = .55   # Brüstung des Flachdachs, wie in den Regeln
b = K.teil('sims', 'sims', breite=2.0, satz='block')        # Blechabdeckung der Dachbrüstung
b.profil([(0, ATT - .05), (.028, ATT - .05), (.028, ATT + .014), (-.05, ATT + .014)], 0, 2.0, 'blech')
b = K.teil('sims_h', 'sims', breite=2.0, satz='haus', nur='traufe')       # Traufe des Wohnhauses: Stirnbrett, Untersicht, Dachrinne; am Giebel keine
vorn(b, 0, -.315, 2.0, -.185, .505, 'alu')
unten(b, 0, 0, 2.0, .505, -.315, 'untersicht')
b.profil([(.505, -.262), (.53, -.285), (.575, -.285), (.60, -.258), (.60, -.212)], 0, 2.0, 'kunst')
b.meta['kasten'] = [0, -.315, 0, 2.0, -.185, .505]       # läuft um die Ecke genau bis zum Stirnbrett der Nachbarseite, nicht darüber hinaus
b = K.teil('sockel', 'sockel', breite=2.0, boden=1, satz='block')
b.profil([(.008, 0), (.008, .17), (0, .18)], 0, 2.0, 'fuge')       # 4 mm hinter den Leisten der Läden (.012), sonst liegen beide in einer Ebene
b = K.teil('sockel_h', 'sockel', breite=2.0, boden=1, satz='haus')   # Streifenfundament mit Lüftungsschlitz
b.profil([(.035, 0), (.035, .40), (0, .425)], 0, 2.0, 'beton')
vorn(b, .82, .20, 1.18, .30, .037, 'dunkel')
b = K.teil('band', 'band', breite=2.0, satz='block')        # Deckenstirn als schmaler Streifen
b.profil([(0, -.075), (.016, -.075), (.016, .065), (0, .075)], 0, 2.0, 'beton')

# ====================================================================================================
# Großstadt (Satz japan_city): schmale Geschäftshäuser mit Glas- und Bandfassaden, Schild je Etage, Läden über die volle Breite
# ====================================================================================================
CB, CH = 2.6, 3.3
CL = bogen('gerade', -CB / 2, CB / 2, 0, CH)
K.farbton('stein_d', (.115, .118, .125), rau=.32, schmutz=.2, var=.16, dichte=.4)      # polierter Granit am Hauseingang: dunkel, hell, braun
K.farbton('stein_h', (.50, .49, .46), rau=.45, schmutz=.3, var=.12, dichte=.4)
K.farbton('stein_b', (.23, .135, .095), rau=.4, schmutz=.25, var=.16, dichte=.4)
K.farbton('paneel', (.80, .80, .80), rau=.34, tint='wand', schmutz=.35, var=.03, dichte=.3)       # einbrennlackiertes Blech in der Hausfarbe
scheibe('glas_s', 2.7, anteil=.1, vorhang=.15, farbe=(.030, .042, .050))                           # Bürofassade: dunkel, fast ohne Gardinen


def stadtfeld(name, familie, gewicht, **meta):
    return K.teil(name, 'og', loch=CL, voll=1, breite=CB, gewicht=gewicht, familie=familie, vorn=1, satz='city', **meta)


def glasfeld(name, gewicht, jal=(), **meta):
    """Vorhangfassade: Brüstungsfeld aus dunklem Glas, darüber Fensterglas, davor durchlaufende Pfosten und Riegel"""
    b = stadtfeld(name, 'c_glas', gewicht, **meta)
    vorn(b, -CB / 2, 0, CB / 2, .80, .0, 'dunkel')
    zu = dict(jal)
    for i in range(2):                                            # hinter einer Jalousie liegt kein Glas: ihr gebackener Schatten säße sonst auch in den Feldern ohne Jalousie
        vorn(b, -CB / 2 + i * CB / 2, .80, -CB / 2 + (i + 1) * CB / 2, 2.85 - zu.get(i, 0), .0, 'glas_s')
    vorn(b, -CB / 2, 2.85, CB / 2, CH, .0, 'dunkel')
    for i, t in jal:
        xa = -CB / 2 + i * CB / 2
        vorn(b, xa, 2.85 - t, xa + CB / 2, 2.85, 0, 'jalousie')
    for x in (-CB / 2, 0):
        b.quader(x - .03, 0, 0, x + .03, CH, .085, 'alu', ohne='hou')
    for y in (.77, 2.82):
        b.quader(-CB / 2 + .03, y, 0, CB / 2 - .03, y + .06, .05, 'alu', ohne='hlr')
    return b


glasfeld('og_c_glas_a', 3.2)
glasfeld('og_c_glas_b', 1.8, ((0, 1.15), (1, .45)))
glasfeld('og_c_glas_c', 1.6, ((1, 2.0),))


def bandfeld(name, gewicht, jal=(), glas='glas_c', familie='c_band', **meta):
    """Fensterband: Brüstung und Sturz in der Hausfarbe, dazwischen Scheiben über die ganze Breite, zwölf Zentimeter zurückgesetzt"""
    b = stadtfeld(name, familie, gewicht, **meta)
    vorn(b, -CB / 2, 0, CB / 2, .90, .0, 'paneel')
    vorn(b, -CB / 2, 2.50, CB / 2, CH, .0, 'paneel')
    b.quader(-CB / 2, .90, -.12, CB / 2, .93, .03, 'alu', ohne='hlru')
    unten(b, -CB / 2, -.12, CB / 2, 0, 2.50, 'paneel')
    zu = dict(jal)
    for i in range(3):
        xa, t = -CB / 2 + i * CB / 3, zu.get(i, 0)
        vorn(b, xa, .93, xa + CB / 3, 2.50 - t, -.12, glas)
        if t:
            vorn(b, xa, 2.50 - t, xa + CB / 3, 2.50, -.12, 'jalousie')
    for i in range(3):
        x = -CB / 2 + i * CB / 3
        b.quader(x - .028, .93, -.12, x + .028, 2.50, -.07, 'alu', ohne='hou')
    b.quader(-CB / 2 - .006, 0, 0, -CB / 2 + .006, .90, .004, 'dunkel', ohne='hlrou')      # Fuge zwischen den Tafeln
    b.quader(-CB / 2 - .006, 2.50, 0, -CB / 2 + .006, CH, .004, 'dunkel', ohne='hlrou')
    return b


bandfeld('og_c_band_a', 3.0)
bandfeld('og_c_band_b', 1.8, ((0, .8), (2, 1.4)))
bandfeld('og_c_band_c', 1.4, ((1, .5),), 'glas_b')
for i in range(len(ETAGE)):       # Leuchtschild eines Etagenmieters auf der Brüstung: als Anbau, damit nicht jedes Geschoss dasselbe trägt; dehnt sich mit seinem Feld
    b = K.teil('anbau_etage%d' % (i + 1), 'anbau', platz='mitte', an=['c_band'], geschosse='og', anteil=.05, vorn=1, hoehe=0, dehnen=1, bis=7, fern=1, satz='city')
    b.quader(-1.12, .20, 0, 1.12, .75, .13, 'weiss', ohne='hv')
    tafel(b, 'etage_%d' % (i + 1), -1.12, .20, 1.12, .75, .13, rau=.25, dichte=.8)

# Rückseite und Seiten: kleine trübe Fenster, Abluft, Klimageräte
b = K.teil('og_c_hinten', 'og', loch=LK, sitz=1.35, gewicht=1.1, familie='hinten', vorn=-1, satz='city')
schiebefenster(b, KW, KH, glas='milch')
bank(b, KW)
b = K.teil('og_c_hinten2', 'og', loch=LK, sitz=1.35, gewicht=.4, familie='hinten', vorn=-1, satz='city')
schiebefenster(b, KW, KH, glas='milch')
bank(b, KW)
klima(b, 0, -1.05, .05, halter=True, kanal=.3, seite=1)

EGH = 3.9


def stadtladen(name, gewicht, feld, innen=None, offen=False, noren=None, **meta):
    """Laden über das ganze Feld: Leuchtkasten bis unter die Decke, darunter Glas oder offene Front, Pfeiler in dunklem Blech"""
    b = K.teil(name, 'eg', art='laden', loch=bogen('gerade', -CB / 2, CB / 2, 0, EGH), voll=1, breite=CB, gewicht=gewicht, boden=1, vorn=1, satz='city', **meta)
    x0, x1, yk, t = -CB / 2 + .10, CB / 2 - .10, 2.72, .85 if offen else .32
    for xa, xb in ((-CB / 2, x0), (x1, CB / 2)):
        vorn(b, xa, 0, xb, yk, 0, 'dunkel')
    rechts(b, x0, 0, -t, yk, 0, 'dunkel')
    links(b, x1, 0, -t, yk, 0, 'dunkel')
    unten(b, x0, -t, x1, 0, yk, 'untersicht')
    oben(b, x0, -t, x1, 0, .02, 'beton')
    vorn(b, -CB / 2, EGH - .42, CB / 2, EGH, 0, 'paneel')
    b.quader(-CB / 2 + .02, yk, 0, CB / 2 - .02, yk + .72, .26, 'dunkel', ohne='hv')
    tafel(b, feld, -CB / 2 + .02, yk, CB / 2 - .02, yk + .72, .26, rau=.22, dichte=1.1)
    if innen and not offen:     # hinter der Glasfront ein Raum mit Tiefe
        ladenraum(b, innen, -t, x0=x0, x1=x1, y1=yk, T=.95, bild=(x0, x1, .10, yk), saat=len(name) * 5 + ord(name[-1]))
    elif innen:
        o = jh.platz(b, 'innen_' + innen)
        b.viereck((x0, .10, -t), (x1, .10, -t), (x1, yk, -t), (x0, yk, -t), auslage(innen, x0, x1, .10, yk, .55), [(o, 0), (o + x1 - x0, 0), (o + x1 - x0, yk - .10), (o, yk - .10)])
    if innen:
        b.quader(x0, 0, -t, x1, .10, -t + .05, 'alu', ohne='hlru')
        if not offen:
            for x in (x0 + .03, -.42, .42, x1 - .03):
                b.quader(x - .025, .10, -t, x + .025, yk, -t + .05, 'alu', ohne='hou')
            b.quader(x0, 2.18, -t, x1, 2.23, -t + .045, 'alu', ohne='hlr')
    return b


b = stadtladen('eg_c_karaoke', .8, 'front_1', 'innen_k')
plakat(b, 8, .74, 1.42, -.305)
b.quader(-1.05, 0, .06, -.55, 1.55, .12, 'dunkel', ohne='hvu')       # Preistafel vor der Tür
tafel(b, 'speise', -1.05, .05, -.55, 1.55, .12, rau=.3)
b = stadtladen('eg_c_droge', 1.1, 'front_2', 'innen_g', offen=True)        # Drogerie: offene Front, Drehständer und Körbe auf dem Gehweg
for i, (x, h) in enumerate(((-.86, .95), (-.30, .78), (.30, .78), (.86, .95))):
    b.quader(x - .25, .06, -.34, x + .25, h, .02, 'weiss', ohne='hu')
    for q in range(2):
        for j in range(3):
            xa = x - .22 + j * .15
            b.quader(xa, h - .02 - q * .0, -.30 + q * .16, xa + .13, h + .16 - q * .05, -.18 + q * .16, ['rot', 'stoff_b', 'laub', 'weiss', 'blume_g'][(i * 2 + j + q) % 5], ohne='hu')
b = stadtladen('eg_c_kaffee', .9, 'front_3', 'innen_c')
plakat(b, 3, -.74, 1.36, -.305)
b.quader(.62, 0, .16, 1.02, .82, .20, 'holz', ohne='u')              # Aufsteller
tafel(b, 'speise', .65, .08, .99, .78, .204, rau=.6)
b = stadtladen('eg_c_fleisch', .9, 'front_4', 'innen_y')
for x in (-1.0, 1.0):
    b.dreh([(.05, 0), (.11, .045), (.145, .12), (.155, .19), (.145, .26), (.11, .335), (.05, .38)], x, .24, 12, laternenstoff(6, x, 2.18), y0=2.18)
b = stadtladen('eg_c_kleider', 1.0, 'front_5', 'innen_a', offen=True)      # Kleiderständer in der offenen Front
for x0_, m in ((-1.0, ('stoff_n', 'stoff', 'stoff_r', 'stoff_g', 'stoff_b')), (.16, ('stoff_g', 'stoff_n', 'stoff_s', 'stoff_r', 'stoff'))):
    b.stab((x0_, 1.42, -.10), (x0_ + .84, 1.42, -.10), .03, 'blech')
    for x in (x0_ + .02, x0_ + .82):
        b.stab((x, 0, -.10), (x, 1.405, -.10), .03, 'blech')
    for q in range(5):
        hemd(b, x0_ + .12 + q * .15, 1.40, -.10 + .02 * (q % 2), m[q], .8)
plakat(stadtladen('eg_c_musik', .7, 'front_6', 'innen_i'), 5, .74, 1.42, -.305)
plakat(stadtladen('eg_c_brille', .8, 'front_7', 'innen_m'), 6, -.74, 1.42, -.305)
b = stadtladen('eg_c_schuhe', .9, 'front_8', 'innen_s')
plakat(b, 1, -.74, 1.50, -.305)
plakat(b, 1, .74, 1.50, -.305)
b = stadtladen('eg_c_karten', .6, 'front_9')                 # Kartenladen: Schalter mit Aushängen
vorn(b, -CB / 2 + .10, 0, CB / 2 - .10, .95, -.20, 'weiss')
b.quader(-CB / 2 + .10, .95, -.32, CB / 2 - .10, 1.0, -.10, 'alu', ohne='hlr')
vorn(b, -CB / 2 + .10, 1.0, CB / 2 - .10, 2.72, -.32, 'glas_c')
for x in (-.98, -.10):
    tafel(b, 'aushang', x, 1.18, x + .86, 2.34, -.30, rau=.5, dichte=.6)

def hausflur(nr, stein, gewicht, tief, tuer):
    """Eingang des Geschäftshauses: Nische in Steinplatten, Glastür, daneben die beleuchtete Mietertafel, darüber der Hausname"""
    b = K.teil('eg_c_flur%d' % nr, 'eg', art='tuer', loch=bogen('gerade', -CB / 2, CB / 2, 0, EGH), voll=1, breite=CB, gewicht=gewicht, boden=1, vorn=1, satz='city')
    x0, x1, yt = -CB / 2 + .34, CB / 2 - .34, 2.62
    n = 5
    for q in range(n):                                            # Platten mit Fuge
        y0, y1 = EGH * q / n, EGH * (q + 1) / n
        for xa, xb in ((-CB / 2 + .004, x0), (x1, CB / 2 - .004)):
            vorn(b, xa, y0 + .004, xb, min(y1, EGH) - .004, 0, stein)
    vorn(b, x0, yt, x1, EGH - .004, 0, stein)
    rechts(b, x0, 0, -tief, yt, 0, stein)
    links(b, x1, 0, -tief, yt, 0, stein)
    unten(b, x0, -tief, x1, 0, yt, 'untersicht')
    oben(b, x0, -tief, x1, 0, .02, 'beton')
    xt = x0 + (x1 - x0) * tuer
    vorn(b, x0, .02, xt, yt, -tief, 'glas_c')
    for x in (x0 + .03, (x0 + xt) / 2, xt - .03):
        b.quader(x - .028, .02, -tief, x + .028, yt, -tief + .05, 'alu', ohne='hou')
    b.quader(x0, 2.14, -tief, xt, 2.20, -tief + .045, 'alu', ohne='hlr')
    b.stab(((x0 + xt) / 2 + .10, .85, -tief + .08), ((x0 + xt) / 2 + .10, 1.35, -tief + .08), .03, 'blech')
    vorn(b, xt, .02, x1, yt, -tief, stein)
    b.quader(xt + .06, .95, -tief, x1 - .06, 2.10, -tief + .06, 'weiss', ohne='hv')
    tafel(b, 'mieter_%d' % nr, xt + .06, .95, x1 - .06, 2.10, -tief + .06, rau=.25, dichte=1.0)
    if nr <= len(HAUS):
        b.quader(x0 + .10, yt + .22, 0, x1 - .10, yt + .62, .05, 'dunkel', ohne='hv')
        tafel(b, 'haus_%d' % nr, x0 + .10, yt + .22, x1 - .10, yt + .62, .05, rau=.3, dichte=.7)
    b.quader(-CB / 2, EGH - .06, 0, CB / 2, EGH, .07, 'dunkel', ohne='hlr')


for i in range(len(MIETER)):    # drei Bauarten mit acht Hausnamen; die letzten beiden ohne Namen, für Straßen, in denen alle Namen schon hängen
    hausflur(i + 1, *(('stein_d', .5, .70, .60), ('stein_h', .5, 1.10, .56), ('stein_b', .4, .50, .62))[i % 3])

def stadtfenster(name, gewicht, stein, innen=None, plakate=()):
    """Schaufenster ohne Tür über steinernem Sockel. Am Hang setzt das Haussystem solche Felder dorthin, wo eine Tür über oder unter dem Gehweg läge; ohne sie stand dort eine Reihe von Automaten"""
    b = K.teil(name, 'eg', art='fenster', loch=bogen('gerade', -CB / 2, CB / 2, 0, EGH), voll=1, breite=CB, gewicht=gewicht, boden=1, vorn=1, satz='city')
    x0, x1, yu, yo, t = -CB / 2 + .16, CB / 2 - .16, .78, 2.86, .24
    for xa, xb in ((-CB / 2 + .004, -.004), (.004, CB / 2 - .004)):
        vorn(b, xa, 0, xb, yu - .004, 0, stein)
    for xa, xb in ((-CB / 2 + .004, x0), (x1, CB / 2 - .004)):
        vorn(b, xa, yu, xb, yo, 0, stein)
    vorn(b, -CB / 2 + .004, yo, CB / 2 - .004, EGH - .06, 0, 'paneel')
    b.quader(-CB / 2, EGH - .06, 0, CB / 2, EGH, .07, 'dunkel', ohne='hlr')
    rechts(b, x0, yu, -t, yo, 0, stein)
    links(b, x1, yu, -t, yo, 0, stein)
    unten(b, x0, -t, x1, 0, yo, 'untersicht')
    b.quader(x0, yu - .03, -t, x1, yu + .02, .035, 'alu', ohne='hu')
    if innen:
        o = jh.platz(b, 'innen_' + innen)
        b.viereck((x0, yu + .02, -t), (x1, yu + .02, -t), (x1, yo, -t), (x0, yo, -t), auslage('innen_' + innen, x0, x1, yu + .02, yo, .55), [(o, 0), (o + x1 - x0, 0), (o + x1 - x0, yo - yu - .02), (o, yo - yu - .02)])
    else:                    # Büro: unten Ornamentglas, oben klar mit Gardine
        vorn(b, x0, yu + .02, x1, 1.72, -t, 'milch')
        vorn(b, x0, 1.72, x1, yo, -t, 'glas_b')
        b.quader(x0, 1.69, -t, x1, 1.75, -t + .045, 'alu', ohne='hlr')
    for x in (x0 + .03, 0, x1 - .03):
        b.quader(x - .025, yu + .02, -t, x + .025, yo, -t + .05, 'alu', ohne='hou')
    b.quader(x0, yo - .05, -t, x1, yo, -t + .054, 'alu', ohne='hlro')
    for nr, x, y in plakate:
        plakat(b, nr, x, y, -t + .012)
    return b


stadtfenster('eg_c_fenster1', .5, 'stein_d', 'a', ((7, .72, 1.45),))
stadtfenster('eg_c_fenster2', .5, 'stein_h', 's', ((1, -.72, 1.45),))
stadtfenster('eg_c_fenster3', .4, 'stein_b')

# ====================================================================================================
# Dach
# ====================================================================================================
for i in range(len(DACHTAFEL)):      # Werbetafel auf Stahlgestell, auf beiden Seiten bedruckt
    b = K.teil('dach_tafel%d' % (i + 1), 'dach', art='kamin', gewicht=.10, satz='city', kernton='#d8d3c8')
    for z, d in ((.10, 1), (-.10, -1)):
        q = [(-2.1, 1.0, z), (2.1, 1.0, z), (2.1, 2.86, z), (-2.1, 2.86, z)]
        m = druck('dachtafel_%d' % (i + 1), 'x', -2.1 * d, 2.1 * d, 1.0, 2.86, rau=.3, schmutz=.35, dichte=.4)
        o = jh.platz(b, 'dachtafel_%d' % (i + 1))
        b.viereck(*(q if d > 0 else [q[1], q[0], q[3], q[2]]), m, [(o, 0), (o + 4.2, 0), (o + 4.2, 1.86), (o, 1.86)])
    b.quader(-2.13, .97, -.10, 2.13, 2.89, .10, 'blech', ohne='hv')
    for x in (-1.7, -.57, .57, 1.7):
        b.stab((x, -.3, 0), (x, 1.0, 0), .09, 'blech')
    b.stab((-1.7, .45, 0), (1.7, .45, 0), .06, 'blech')
b = K.teil('dach_tank', 'dach', art='kamin', gewicht=1, satz='block', kernton='#dcd9cc')     # Wassertank aus Platten auf Stahlgestell, Leiter
b.quader(-1.0, 1.0, -1.0, 1.0, 2.5, 1.0, 'tank')
for x in (-.9, .9):
    for z in (-.9, .9):
        b.stab((x, -.3, z), (x, 1.0, z), .07, 'blech')
for z in (-.9, .9):
    b.stab((-.9, .55, z), (.9, .55, z), .05, 'blech')
for x in (.25, .65):
    b.stab((x, 0, 1.05), (x, 2.6, 1.05), .03, 'blech')
for i in range(8):
    beidseitig(b, .25, .3 + i * .3, .65, .325 + i * .3, 1.05, 'blech')

b = K.teil('dach_turm', 'dach', art='kamin', gewicht=1.4, satz='block', kernton='#c4c2ba')   # Aufbau von Treppe und Aufzug mit Stahltür
b.quader(-1.5, -.3, -1.3, 1.5, 2.5, 1.3, 'bruest_f', ohne='ou')
b.quader(-1.56, 2.5, -1.36, 1.56, 2.62, 1.36, 'beton_f')
vorn(b, -.2, .1, .65, 2.05, 1.305, 'alu')
b.quader(-.25, 2.12, 1.3, .7, 2.17, 1.55, 'beton', ohne='h')
b.stab((-1.2, 2.62, -1.0), (-1.2, 4.6, -1.0), .04, 'blech')

b = K.teil('dach_klima', 'dach', art='kamin', gewicht=2, satz='block', kernton='#d0cec7')    # Reihe von Außengeräten auf Betonstreifen
for z in (-.25, .25):
    b.quader(-1.3, -.3, z - .08, 1.3, .12, z + .08, 'beton_f', ohne='u')
for x in (-.82, 0, .82):
    klima(b, x, .12, -.145, dichte=.5)
    hinten(b, x - .39, .12, x + .39, .67, -.145, 'kunst')
b.stab((-1.2, .30, -.30), (1.25, .30, -.30), .06, 'kunst')

b = K.teil('dach_antenne', 'dach', art='kamin', gewicht=3, satz='haus')   # Fernsehantenne am Mast
b.stab((0, -.3, 0), (0, 2.4, 0), .035, 'blech')
b.stab((-.75, 2.25, 0), (.75, 2.25, 0), .025, 'blech')
for i in range(7):
    x, l = -.7 + i * .22, .26 - i * .018
    b.viereck((x - .008, 2.262, -l), (x + .008, 2.262, -l), (x + .008, 2.262, l), (x - .008, 2.262, l), 'blech')
    b.viereck((x + .008, 2.262, -l), (x - .008, 2.262, -l), (x - .008, 2.262, l), (x + .008, 2.262, l), 'blech')
b.stab((-.3, 1.75, 0), (.3, 1.75, 0), .02, 'blech')
for x in (-.3, 0, .3):
    b.stab((x, 1.75, -.3), (x, 1.75, .3), .014, 'blech')

NG = 24     # Dachneigung des Wohnhauses, wie in den Regeln: der Kollektor liegt auf der Dachfläche
t = math.tan(math.radians(NG))
b = K.teil('dach_sonne', 'dach', art='kamin', gewicht=1.2, satz='haus')   # Warmwasserkollektor mit liegendem Speicher
c, s = math.cos(math.radians(NG)), math.sin(math.radians(NG))
P = lambda x, l, h: (x, -l * s + h * c, l * c + h * s)      # l = Weg die Dachfläche hinab, h = Höhe über der Dachfläche
for (la, lb) in ((-.3, 1.5),):
    b.viereck(P(-1.0, lb, .10), P(1.0, lb, .10), P(1.0, la, .10), P(-1.0, la, .10), 'kollektor')
    b.viereck(P(-1.0, lb, .02), P(1.0, lb, .02), P(1.0, lb, .10), P(-1.0, lb, .10), 'blech')
    b.viereck(P(-1.0, la, .02), P(-1.0, lb, .02), P(-1.0, lb, .10), P(-1.0, la, .10), 'blech')
    b.viereck(P(1.0, lb, .02), P(1.0, la, .02), P(1.0, la, .10), P(1.0, lb, .10), 'blech')
n = 8
for i in range(n):      # Speicher: liegender Zylinder am oberen Rand
    a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
    Q = lambda x, w: P(x, -.52 + .2 * math.cos(w), .26 + .2 * math.sin(w))
    b.viereck(Q(-1.05, a0), Q(1.05, a0), Q(1.05, a1), Q(-1.05, a1), 'blech')
b.flaeche([Q(1.05, 2 * math.pi * i / n) for i in range(n)][::-1], 'blech')
b.flaeche([Q(-1.05, 2 * math.pi * i / n) for i in range(n)], 'blech')

# ====================================================================================================
# Anbauten an den Feldgrenzen
# ====================================================================================================
UNTEN = (3.55, 3.45, 3.70, 3.50, 3.85, 3.40, 3.75, 3.60, 3.50, 3.65, 3.80, 3.45)
for i, (h1, mieter_) in enumerate(SCHILDER):      # neun verschiedene Schildertürme, nur an Mieterhäusern ab drei Geschossen, je Hausecke höchstens einer
    H, n = h1 * len(mieter_), len(SCHILDER)
    an = (.7 / n) / (1 - i * .7 / n)
    b = K.teil('anbau_schild%d' % (i + 1), 'anbau', platz='rand', vorn=1, hoehe=0, anteil=round(an, 4), familien=['zakkyo'], ab=3, satz='block')
    y0 = UNTEN[i]
    b.quader(-.07, y0, .14, .07, y0 + H, .64, 'dunkel', ohne='lr')
    tafel_quer(b, 'schild_%d' % (i + 1), .07, .14, .64, y0, y0 + H, 1, rau=.3, dichte=.8)
    tafel_quer(b, 'schild_%d' % (i + 1), -.07, .14, .64, y0, y0 + H, -1, rau=.3, dichte=.8)
    for y in (y0 + .3, y0 + H - .3):
        b.stab((0, y, 0), (0, y, .14), .04, 'blech')

for i in range(len(HOCH)):       # Großstadt: Schilderturm fast bis unters Dach
    b = K.teil('anbau_hoch%d' % (i + 1), 'anbau', platz='rand', vorn=1, hoehe=0, anteil=round((.8 / len(HOCH)) / (1 - i * .8 / len(HOCH)), 4), beiLaden=0, ab=6, satz='city')
    y0, H = 4.25, .92 * len(HOCH[i])
    b.quader(-.09, y0, .16, .09, y0 + H, .85, 'dunkel', ohne='lr')
    tafel_quer(b, 'hoch_%d' % (i + 1), .09, .16, .85, y0, y0 + H, 1, rau=.25, dichte=.55)
    tafel_quer(b, 'hoch_%d' % (i + 1), -.09, .16, .85, y0, y0 + H, -1, rau=.25, dichte=.55)
    for q in range(4):
        y = y0 + .3 + q * (H - .6) / 3
        b.stab((0, y, 0), (0, y, .16), .05, 'blech')

b = K.teil('anbau_ac', 'anbau', hoehe=.42, anteil=.06, geschosse='og', familien=['fenster'], satz='block')   # Klimagerät auf Konsolen; nie an Balkonen und Gängen, dort ist an der Feldgrenze keine Wand
klima(b, 0, 0, .05, halter=True, kanal=1.5, seite=1)

b = K.teil('anbau_zaehler', 'anbau', hoehe=0, anteil=.10, geschosse='eg', ah=.22, einmal=1)   # Stromzähler, Gaszähler, Warmwassergerät
b.quader(-.10, 1.35, 0, .10, 1.65, .10, 'blech', ohne='hv')
tafel(b, 'zaehler', -.10, 1.35, .10, 1.65, .10, rau=.3)
rohr_wand(b, 0, 1.65, 2.2)
b.stab((0, .70, .04), (0, 1.35, .04), .03, 'blech')
b.quader(-.16, .40, .03, .16, .70, .20, 'blech', ohne='h')
b.stab((-.08, 0, .11), (-.08, .40, .11), .03, 'blech')
b.stab((.08, 0, .11), (.08, .40, .11), .03, 'blech')

b = K.teil('anbau_rad', 'anbau', hoehe=0, anteil=.06, geschosse='eg', ah=.16, einmal=1)   # Fahrrad mit Korb, an die Wand gestellt
ZR, RR = .30, .33
reifen(b, -.55, RR, ZR, RR, 'gummi')
reifen(b, .55, RR, ZR, RR, 'gummi')
sattel, lenker, tret = (-.22, .86, ZR), (.42, .98, ZR), (-.08, .30, ZR)
for p, q in (((-.55, RR, ZR), tret), (tret, (-.20, .80, ZR)), (tret, (.36, .70, ZR)), ((-.55, RR, ZR), (-.20, .70, ZR)), ((.36, .70, ZR), (-.20, .62, ZR)), ((.55, RR, ZR), lenker)):
    rohr(b, p, q, .03, 'blech')
b.stab((.42, .98, ZR - .24), (.42, .98, ZR + .24), .024, 'blech')
b.quader(-.33, .84, ZR - .08, -.10, .90, ZR + .08, 'gummi')
b.quader(.50, .62, ZR - .17, .80, .86, ZR + .17, 'blech', ohne='o')

b = K.teil('anbau_rohr', 'anbau', platz='rand', dehnen=1, hoehe=0, anteil=.35, ah=.45)   # Fallrohr an den Hausecken, wird auf die Wandhöhe gedehnt
rohr(b, (0, 0, .075), (0, 3.0, .075), .08, 'kunst', n=5)
for y in (.5, 1.5, 2.5):
    b.quader(-.055, y, 0, .055, y + .03, .12, 'blech', ohne='h')

b = K.teil('vor_beet', 'anbau', platz='mitte', vorn=1, hoehe=0, anteil=.24, geschosse='eg', satz='haus')     # Vorgarten: niedrige Mauer aus Betonsteinen, dahinter Sträucher
for x0_, z0_, x1_, z1_ in ((-1.05, .70, 1.05, .80), (-1.05, .0, -.95, .70), (.95, .0, 1.05, .70)):
    b.quader(x0_, 0, z0_, x1_, .56, z1_, 'block', ohne='u' if z0_ > .5 else 'uv')
for i in range(1, 3):       # Lagerfugen
    vorn(b, -1.05, i * .19 - .004, 1.05, i * .19 + .004, .803, 'fuge')
    rechts(b, 1.053, i * .19 - .004, 0, i * .19 + .004, .80, 'fuge')
    links(b, -1.053, i * .19 - .004, 0, i * .19 + .004, .80, 'fuge')
for j in range(3):
    for i in range(5 + (j % 2)):
        x = -1.05 + (i + (.5 if j % 2 == 0 else 0)) * .40
        if abs(x) < 1.04:
            vorn(b, x - .004, j * .19, x + .004, min(.56, (j + 1) * .19), .803, 'fuge')
b.quader(-1.07, .56, .68, 1.07, .60, .82, 'beton', ohne='')
oben(b, -.95, 0, .95, .70, .30, 'erde')
for x, z, r, h_, saat, m_ in ((-.62, .36, .30, .60, 1, 'busch'), (-.05, .37, .33, .74, 2, 'busch_h'), (.56, .36, .31, .56, 3, 'busch')):      # rund geschnittene Azaleen, dazwischen ein hellerer Buchs
    jh.klumpen(b, x, .30, z, r, h_, saat, m_, n=10, tief=.86)

b = K.teil('vor_hecke', 'anbau', platz='mitte', vorn=1, hoehe=0, anteil=.16, geschosse='eg', satz='haus')     # geschnittene Hecke auf Betonkante
b.quader(-1.0, 0, .30, 1.0, .12, .74, 'beton', ohne='u')
jh.heckenkoerper(b, -.96, .12, .33, .96, .96, .73, 5, 'busch_h')
b = K.teil('vor_hecke2', 'anbau', platz='mitte', vorn=1, hoehe=0, anteil=.13, geschosse='eg', satz='haus')    # hohe dunkle Hecke (Kamelie) hinter niedriger Mauer aus Betonsteinen
b.quader(-1.0, 0, .58, 1.0, .40, .70, 'block', ohne='u')
jh.heckenkoerper(b, -.97, .0, .20, .97, 1.38, .58, 8, 'busch_d')

b = K.teil('vor_toepfe', 'anbau', platz='mitte', vorn=1, hoehe=0, anteil=.34, geschosse='eg', satz='haus')     # Topfpflanzen in einer Reihe an der Hauswand, auf einer Lage Betonsteine
b.quader(-.95, 0, .08, .95, .10, .42, 'block', ohne='u')
for i, x in enumerate((-.76, -.40, -.02, .36, .74)):
    r_ = (.11, .13, .10, .14, .11)[i]
    b.dreh([(r_ * .72, 0), (r_, r_ * 1.5), (r_ * .86, r_ * 1.5), (0, r_ * 1.3)], x, .25, 7, ('ton', 'kunst', 'ton', 'dunkel', 'ton')[i], y0=.10)
    jh.klumpen(b, x, .10 + r_ * 1.3, .25, r_ * (1.5, 1.2, 1.9, 1.3, 1.6)[i], r_ * (3.2, 2.0, 4.6, 2.4, 3.0)[i], 20 + i, ('busch', 'busch_h', 'busch_d', 'busch', 'busch_h')[i], n=7, fuss=.35, triebe=6, grob=True)

b = K.teil('vor_kiefer', 'anbau', platz='mitte', vorn=1, hoehe=0, anteil=.14, geschosse='eg', einmal=1, satz='haus')     # Gartenkiefer hinter niedriger Mauer: schräger Stamm, das Laub in flachen Polstern geschnitten
b.quader(-1.0, 0, .62, 1.0, .40, .74, 'block', ohne='u')
st = [(-.30, 0, .30), (-.18, .75, .36), (.10, 1.35, .30), (.02, 1.95, .34)]
for p_, q_, d_ in zip(st, st[1:], (.11, .09, .07)):
    rohr(b, p_, q_, d_, 'rinde', 5)
rohr(b, st[1], (-.62, 1.05, .34), .05, 'rinde', 4)
rohr(b, st[2], (.62, 1.50, .32), .05, 'rinde', 4)
for x, y, z, r_, h_, s_ in ((-.66, 1.00, .34, .34, .26, 31), (.66, 1.45, .32, .36, .28, 32), (.04, 1.90, .34, .40, .34, 33), (.30, .88, .36, .26, .22, 34)):
    jh.klumpen(b, x, y, z, r_, h_, s_, 'busch_d', n=8, tief=.8, fuss=.55, triebe=8, grob=True, boden=True)

b = K.teil('vor_rad', 'anbau', platz='mitte', vorn=1, hoehe=0, anteil=.30, geschosse='eg', einmal=1, satz='haus')        # Fahrrad mit Korb an der Hauswand
ZF = .30
for cx in (-.52, .52):
    reifen(b, cx, .33, ZF, .33, 'gummi')
def R_(p, q, d=.03, m='rahmen'):
    rohr(b, (p[0], p[1], ZF), (q[0], q[1], ZF), d, m, 4)
tret, sitz_, lenk = (-.08, .30), (-.22, .86), (.36, .92)
for p_, q_, d_ in ((tret, sitz_, .03), (tret, lenk, .03), (sitz_, lenk, .028), ((-.52, .33), tret, .026), ((-.52, .33), sitz_, .022), (lenk, (.52, .33), .028)):
    R_(p_, q_, d_)
R_(sitz_, (-.25, .98), .025, 'blech')
R_(lenk, (.33, 1.08), .025, 'blech')
b.quader(-.36, .97, ZF - .06, -.12, 1.02, ZF + .08, 'gummi', ohne='u')            # Sattel
rohr(b, (.33, 1.08, ZF - .24), (.33, 1.08, ZF + .24), .025, 'blech', 4)           # Lenker
b.quader(.42, .80, ZF - .15, .72, 1.02, ZF + .15, 'dunkel', ohne='o')             # Korb
rohr(b, (-.20, .30, ZF), (-.34, .02, ZF + .16), .02, 'blech', 3)                  # Ständer

b = K.teil('vor_parken', 'anbau', platz='mitte', vorn=1, hoehe=0, anteil=.32, geschosse='eg', einmal=1, satz='haus')     # Stellplatz vor dem Haus: zwei Pfosten mit Kette, Radanschläge aus Beton
for x in (-.95, .95):
    b.stab((x, 0, .92), (x, .72, .92), .06, 'blech')
    b.quader(x - .05, .72, .87, x + .05, .76, .97, 'rot', ohne='u')
pk = [(-.95 + 1.9 * i / 6, .66 - .16 * math.sin(math.pi * i / 6), .92) for i in range(7)]
for p_, q_ in zip(pk, pk[1:]):
    rohr(b, p_, q_, .022, 'blech', 3)
for x in (-.55, .55):
    b.quader(x - .28, 0, .22, x + .28, .10, .36, 'beton', ohne='u')

b = K.teil('anbau_stand', 'anbau', hoehe=0, anteil=.035, geschosse='eg', satz='block')   # Aufsteller vor dem Laden
b.quader(-.06, .10, .30, .06, 1.12, .72, 'kunst', ohne='lr')
tafel_quer(b, 'speise', .06, .30, .72, .16, 1.08, 1, rau=.3)
tafel_quer(b, 'speise', -.06, .30, .72, .16, 1.08, -1, rau=.3)
for z in (.34, .68):
    b.quader(-.16, 0, z - .02, .16, .10, z + .02, 'dunkel', ohne='u')

# ====================================================================================================
# Kachelbare Flächen: Wand und Dach je Satz, unter eigenem Namen abgelegt (andere Bausätze nutzen dieselben Fotos anders eingestellt)
# ====================================================================================================
def kachel(schluessel, tex, breite, hell=None, kontrast=1., **kw):
    """Kachelbare Fläche unter eigenem Namen. kontrast < 1 dämpft die Unterschiede zwischen einzelnen Fliesen oder Ziegeln"""
    e = K.kachel(schluessel, tex, breite, hell=hell, **kw)
    if kontrast != 1:
        lin = von_srgb(lade(K._tex(tex, 'color'), 1024)[:, :, :3])
        m = np.maximum(lin.reshape(-1, 3).mean(0), .02)
        c = nach_srgb((1 + (lin / m - 1) * kontrast) * (hell or float(m.mean())))
        schreibe(os.path.join(a[1], tex + '_c.webp'), c, 88)
        schreibe(os.path.join(a[1], tex + '_c_k.webp'), halb(c), 86)
    for k2, v in list(e.items()):
        if isinstance(v, str) and v.endswith('.webp'):
            neu = 'japan_k_' + schluessel + v[len(tex):]
            os.replace(os.path.join(a[1], v), os.path.join(a[1], neu))
            e[k2] = neu
    return e


kachel('wand', 'rounded_square_tiled_wall', 1.0, hell=.66, kontrast=.3)     # Kleinmosaik 22 mm, farblos: die Hausfarbe kommt von der Seite. Doppelt so groß und mit stärkeren Tonsprüngen las es sich aus 6 m wie Mauerziegel
kachel('band', 'rectangular_facade_tiles_02', 2.11, hell=.62, kontrast=.6)  # liegende Riemchen 100 x 50 mm mit dunklen und hellen Streifen
kachel('putz', 'white_stucco_02', 1.1, hell=.78)                            # Spritzputz auf Beton oder Mörtel


def dachhaut(schluessel, breite, art, hell, n=1024, saat=1):
    """Flachdach in Japan. bahn: Kunststoffbahnen von gut einem Meter mit überlappten Nähten, dazu Schmutzränder alter Pfützen. estrich: Schutzbeton mit Dehnfugen im Dreimeterraster.
    Selbst gerechnet und nahtlos: das Betonfoto von früher sah gekachelt wie grüner Marmor aus"""
    rg = np.random.default_rng(saat)
    fy, fx = np.fft.fftfreq(n)[:, None] * n, np.fft.fftfreq(n)[None, :] * n

    def wolke(von, bis, steil=1.6):      # Rauschen nur aus Wellen, die in die Kachel passen
        w = np.hypot(fy, fx)
        sp = np.where((w >= von) & (w <= bis), 1 / np.maximum(w, 1) ** steil, 0) * np.exp(2j * np.pi * rg.random((n, n)))
        a_ = np.real(np.fft.ifft2(sp))
        return ((a_ - a_.mean()) / a_.std()).astype(np.float32)
    m = np.arange(n, dtype=np.float32) / n * breite
    X, Y = np.meshgrid(m, m)
    grob, mittel, korn = wolke(1, 5), wolke(4, 40), wolke(60, 500, .6)
    c = 1 + .020 * grob + .022 * mittel + .028 * korn
    hoehe = korn * .0004
    if art == 'bahn':
        w = 1.05
        d = np.mod(X + .004 * mittel, w)                 # Abstand zur Naht
        q = np.mod(Y + np.floor(X / w) * 2.3, breite)       # Stoß der Bahnen, je Bahn versetzt
        hoehe = hoehe + np.where(d < .06, .0022, 0) + np.where(q < .06, .0022, 0)
        c *= 1 - .10 * np.exp(-((d - .062) / .012) ** 2) - .07 * np.exp(-np.clip(d - .06, 0, None) / .10) * (.6 + .4 * np.clip(mittel, -1, 1)) * (d > .06)
        c *= 1 + .035 * (d < .06) - .09 * np.exp(-((q - .062) / .012) ** 2)
        p = wolke(1, 7, 1.9)                                # Pfützen: innen eine Spur dunkler, am Rand ein feiner Schmutzsaum
        c *= 1 - .055 * np.clip((p - .75) * 3, 0, 1) - .07 * np.exp(-((p - .75) / .05) ** 2)
    else:
        w = breite / 2
        dx, dy = np.abs(np.mod(X + w / 2, w) - w / 2), np.abs(np.mod(Y + w / 2, w) - w / 2)
        d = np.minimum(dx, dy)
        platte = (np.floor(X / w) * 2 + np.floor(Y / w)).astype(int) % 4
        c *= np.array([1., .965, 1.03, .985], np.float32)[platte] * (1 + .03 * grob + .03 * mittel)
        c *= 1 - .62 * np.exp(-(d / .012) ** 4) - .10 * np.exp(-d / .09)
        hoehe = hoehe - .004 * np.exp(-(d / .012) ** 4)
        ri = np.abs(wolke(2, 22, 1.4))
        c *= 1 - .16 * np.exp(-(ri / .012) ** 2) * np.clip(wolke(1, 6), 0, 1)      # feine Risse, nur stellenweise
    ton = np.stack([1 + .012 * mittel, np.ones_like(c), 1 - .018 * mittel], 2)
    c = nach_srgb(np.clip(c[:, :, None] * ton * hell, 0, 1).astype(np.float32))
    g = breite / n
    nx, ny = (np.roll(hoehe, 1, 1) - np.roll(hoehe, -1, 1)) / (2 * g), (np.roll(hoehe, 1, 0) - np.roll(hoehe, -1, 0)) / (2 * g)
    l = np.sqrt(nx * nx + ny * ny + 1)
    no = np.stack([nx / l * .5 + .5, ny / l * .5 + .5, 1 / l * .5 + .5], 2).astype(np.float32)
    st = 'japan_k_' + schluessel
    schreibe(os.path.join(a[1], st + '_c.webp'), c, 88)
    schreibe(os.path.join(a[1], st + '_c_k.webp'), halb(c), 86)
    schreibe(os.path.join(a[1], st + '_n.webp'), no, 90)
    K.kacheln[schluessel] = {'c': st + '_c.webp', 'c_k': st + '_c_k.webp', 'breite': breite, 'n': st + '_n.webp'}


dachhaut('dach', 4.2, 'bahn', .5, saat=3)
dachhaut('estrich', 6.0, 'estrich', .5, saat=8)
kachel('wandh', 'exterior_wall_cladding_03', 1.96, hell=.72)                # Fassadenplatten mit waagrechten Fugen
kachel('dachh', 'roof_09', 2.55, hell=.5, kontrast=.45, orm=True)           # gewellte Dachziegel, farblos: wird dunkelgrau eingefärbt. 2,55 m: ein Ziegel ist rund 30 cm breit (bei 3,4 m waren es 40)
for f_ in ('japan_k_dachh_orm.webp', 'japan_k_dachh_orm_k.webp'):            # das Foto hat spiegelglatte Stellen (.04): in tiefer Sonne glänzten sie wie nasser Lack
    f_ = os.path.join(a[1], f_)
    if os.path.exists(f_):
        o_ = lade(f_)[:, :, :3].copy()
        o_[:, :, 1] = np.maximum(o_[:, :, 1], .58)
        schreibe(f_, o_, 92)

# ====================================================================================================
# Regeln
# ====================================================================================================
AKZENT = ['#40342c', '#2c2c2e', '#c4c6c7', '#eeeeea', '#5f4a39', '#9a9d9f', '#33302d']   # Aluminium: bronze, schwarz, silbern, weiß, braun
GRAU = ['#a6a8a7', '#b4b5b2', '#989b9b', '#bdbab2', '#8b8f90', '#c6c5c0']
# Bahnen in Grau, seltener der verblichene grüne Anstrich, dazu Schutzbeton. Aufbauten nach Dachfläche: Aufzug, Klimageräte, Wassertank
FLACHDACH = {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'dach', 'farbe': GRAU[0], 'farben': GRAU, 'flecken': .10, 'flechten': 0, 'raster': 0, 'kamine': 1.3, 'jeQm': .016, 'attika': ATT,
             'kacheln': [{'kachel': 'estrich', 'gewicht': .55, 'farben': ['#b2aea5', '#a5a29a', '#bfbbb1', '#98968f']}, {'kachel': 'dach', 'gewicht': .07, 'farben': ['#97a59b', '#a0aba2', '#8e9b92']}]}
K.regeln = {
    'feld': [2.45, 3.1], 'geschoss': 2.85, 'erdgeschoss': 3.2, 'rand': .35,
    'wand': {'kachel': 'wand', 'abplatzen': 0, 'feucht': .22, 'algen': .08, 'flecken': .25, 'gewicht': 1},
    'waende': [
        {'name': 'band', 'kachel': 'band', 'abplatzen': 0, 'feucht': .12, 'algen': .06, 'flecken': .2, 'gewicht': .8, 'farben': ['#9a7564', '#836253', '#b39d86', '#6e574c', '#c6b9a6', '#8e908e', '#766353', '#94705a']},
        {'name': 'putz', 'kachel': 'putz', 'abplatzen': 0, 'feucht': .4, 'algen': .15, 'flecken': .35, 'gewicht': .9, 'farben': ['#e9e4d6', '#ddd6c6', '#cfc9bc', '#bdb7aa', '#ecdfc6', '#dccdb6', '#c9d0d0', '#f1efe8', '#d2c1ac', '#dcc5b5', '#e3dcc0']},
    ],
    'brandwand': {'farbe': '#aaa79f', 'art': 'putz'},
    'erker': {'anteil': .3, 'von': 0, 'bis': 99, 'spalte': 'seite'},
    'farben': {'wand': ['#e9e4d8', '#d9cfba', '#c8baa0', '#b5a68d', '#a08a70', '#8d7460', '#bcbfc0', '#8f9497', '#dccdbf', '#c9d0d2', '#efeee9', '#6f5a4b', '#9c7458', '#d8d0b6'], 'akzent': AKZENT},
    'dach': FLACHDACH,
    'haus': {'breite': [5.5, 13], 'traufsprung': 3.2},
    'balkon': 0, 'edel': 0, 'band': .45, 'baender': 'alle', 'dg': 0, 'krone': 0, 'symmetrie': 0, 'tueren': {'abstand': 14, 'mitte': .3, 'wand': 2.6},
}
# Wohnhaus: je Haus eine von drei Dachformen und eine von fünf Wänden, damit in einer Straße nicht zwölfmal derselbe Würfel steht. Fliesen (Ziegeloptik) am ganzen Haus
# oder nur am Erdgeschoss unter hellem Putz bzw. hellen Platten. Am Giebel keine Traufe (sims_h trägt nur='traufe')
FLIESE = ['#8a6a58', '#74574a', '#a58a74', '#b9a892', '#5f5650', '#8f8f8b', '#6d5e52', '#c2b49f']
HELL = ['#efece2', '#e6dfcf', '#d9d2c2', '#e9e1d0', '#f3f1ea', '#d8c9b4', '#e4dccb']
REGELN_HAUS = {
    'feld': [2.3, 3.2], 'geschoss': 2.7, 'erdgeschoss': 2.85, 'rand': .5,
    'wand': {'name': 'platte', 'kachel': 'wand', 'abplatzen': 0, 'feucht': .05, 'algen': .06, 'flecken': .12, 'gewicht': 1},
    'waende': [
        {'name': 'putz', 'kachel': 'putz', 'abplatzen': 0, 'feucht': .08, 'algen': .08, 'flecken': .18, 'gewicht': .7, 'farben': HELL + ['#cfcabd', '#c9c4b8', '#b9b6ad']},
        {'name': 'fliese', 'kachel': 'band', 'abplatzen': 0, 'feucht': .06, 'algen': .05, 'flecken': .14, 'gewicht': .55, 'farben': FLIESE},
        {'name': 'putz_f', 'kachel': 'putz', 'abplatzen': 0, 'feucht': .08, 'algen': .08, 'flecken': .18, 'gewicht': .75, 'farben': HELL, 'eg': 'fliese'},
        {'name': 'platte_f', 'kachel': 'wand', 'abplatzen': 0, 'feucht': .05, 'algen': .06, 'flecken': .12, 'gewicht': .45, 'farben': ['#e8e1d2', '#dccfb7', '#ebe9e3', '#d8c6b2', '#f0eadd'], 'eg': 'fliese'},
    ],
    'farben': {'wand': ['#e8e1d2', '#dccfb7', '#cdbb97', '#c1b9aa', '#a9a196', '#ebe9e3', '#8e7d6c', '#6c7076', '#d8c6b2', '#baa78c', '#4d525a', '#f0eadd', '#b9b3a2'], 'akzent': AKZENT},
    'dach': {'form': 'walm', 'formen': [['walm', 1.1], ['sattel', 2.2], ['giebel', 1.4]], 'neigung': NG, 'ueberstand': .5, 'ortgang': .32, 'giebelfenster': 0, 'unten': '#b9b2a6', 'kachel': 'dach', 'farbe': '#666b72',
             'farben': ['#666b72', '#5a5e64', '#767a7e', '#6b625c', '#4f565e', '#7a5f52', '#5b6b78'], 'flecken': .15, 'flechten': .04, 'kamine': .75},
    'balkon': .6, 'balkonGeschosse': [1], 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .1, 'tueren': {'abstand': 30, 'mitte': .3, 'wand': 3},
}

# Großstadt: schmal und hoch, jedes Haus mit eigener Fassade. Rückwände und Seiten sind verputzt und fast leer
REGELN_CITY = {
    'feld': [2.3, 3.1], 'geschoss': 3.35, 'erdgeschoss': 3.9, 'rand': .22,
    'wand': {'kachel': 'putz', 'abplatzen': 0, 'feucht': .22, 'algen': .04, 'flecken': .22, 'gewicht': 1, 'familien': ['c_band', 'c_glas']},
    'waende': [
        {'name': 'band', 'kachel': 'band', 'abplatzen': 0, 'feucht': .10, 'algen': .04, 'flecken': .18, 'gewicht': .4, 'familien': ['zakkyo'], 'farben': ['#9a7564', '#a98a74', '#b9a58f', '#cfc4b3', '#a3a4a1', '#8a6a5a']},
        {'name': 'mosaik', 'kachel': 'wand', 'abplatzen': 0, 'feucht': .12, 'algen': .04, 'flecken': .2, 'gewicht': 1.1, 'familien': ['zakkyo', 'c_band'], 'farben': ['#f0eee8', '#e6e2d8', '#d6d8d9', '#c9c5ba', '#f2f1ed', '#b4b8ba']},
    ],
    'brandwand': {'farbe': '#b3b1aa', 'art': 'putz'},
    'erker': {'anteil': .16, 'von': 1, 'bis': 8, 'spalte': 'seite'},
    'farben': {'wand': ['#f1f0ed', '#e6e6e3', '#d3d6d7', '#bcc0c2', '#9a9fa2', '#595d61', '#efece4', '#e2dccf', '#d0c5b1', '#b19d86', '#e9e6dc', '#dde1e2'], 'akzent': ['#2c2c2e', '#40342c', '#c4c6c7', '#e6e6e3', '#1f2123', '#8b8e90']},
    'dach': {**FLACHDACH, 'attika': ATT, 'jeQm': .024},
    'haus': {'breite': [5, 9], 'traufsprung': 7},
    'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': 0, 'tueren': {'abstand': 9, 'mitte': .1, 'wand': 2.2},
}
# Teile aus dem Bestand, die auch in der Großstadt stehen, mit eigenem Gewicht und eigener Seite
WORT = {'eg_tuer': 'ハイツみどり', 'eg_tuer_b': 'メゾン青葉', 'eg_tuer_d': 'コーポさくら', 'eg_tuer_f': 'グリーンハイム', 'eg_laden_zu': '文具・書籍', 'eg_laden_zu2': '手打ちそば', 'eg_lokal3': '手打ちそば',      # dasselbe Wort hängt auf einer Straßenseite erst nach 60 m wieder
        **{'eg_c_flur%d' % (i + 1): h[0] for i, h in enumerate(HAUS)}, **{'anbau_film%d' % (i + 1): f[0] for i, f in enumerate(FILME)}, **{'anbau_etage%d' % (i + 1): e[0] for i, e in enumerate(ETAGE)},
        **{'anbau_hoch%d' % (i + 1): 'hoch%d' % (i + 1) for i in range(len(HOCH))}, **{'anbau_schild%d' % (i + 1): 'schild%d' % (i + 1) for i in range(len(SCHILDER))}}
CITY = {'og_bu_a': {'gewicht': 2.5, 'vorn': 1}, 'og_bu_b': {'gewicht': 1.8, 'vorn': 1}, 'og_bu_c': {'gewicht': .8, 'vorn': 1}, 'eg_tuer': {'gewicht': .35}, 'eg_tuer_b': {'gewicht': .35}, 'eg_tuer_c': {'gewicht': .3}, 'eg_tuer_e': {'gewicht': .3}, 'eg_stahl': {'gewicht': 1, 'vorn': -1},
        'eg_wand': {'vorn': -1}, 'eg_fenster': {'vorn': -1, 'gewicht': 1.5}, 'eg_laden_c': {'gewicht': .35, 'vorn': 1}, 'eg_laden_zu': {'gewicht': .3, 'vorn': 1}, 'eg_laden_zu3': {'gewicht': .2, 'vorn': 1}, 'eg_lokal': {'gewicht': .35, 'vorn': 1}, 'eg_lokal2': {'gewicht': .45, 'vorn': 1},
        'eg_lokal3': {'gewicht': .3, 'vorn': 1}, 'eg_lokal4': {'gewicht': .3, 'vorn': 1}, 'eg_lokal5': {'gewicht': .3, 'vorn': 1}, 'eg_automat': {'gewicht': .3}, 'erker_treppe': {}, 'sims': {}, 'sockel': {}, 'dach_tank': {'gewicht': 1.4}, 'dach_turm': {'gewicht': 1.8}, 'dach_klima': {'gewicht': 3}, 'anbau_rohr': {'vorn': -1},
        'anbau_stand': {'anteil': .06},
        **{'anbau_schild%d' % (i + 1): {'familien': ['zakkyo', 'c_band', 'c_glas'], 'bis': 5, 'beiLaden': 0} for i in range(len(SCHILDER))}, **{'anbau_film%d' % (i + 1): {'anteil': .05} for i in range(len(FILME))}}

SEITE = {'og_bu_a': 2.6, 'og_bu_b': 2.2, 'og_bu_c': .4}

jh.ordne(K)
jh.bilanz(K)
K.fertig(None)
jh.fern_hell(K, akzent=AKZENT, nah=True)      # Stufe 0: alle Rahmen im mittleren Aluminiumgrau

# ====================================================================================================
# Drei Sätze aus einem Backgang: Teile und Regeln aufteilen. Eigene Angaben (satz, gh, ah) fallen dabei heraus
# ====================================================================================================
pj = os.path.join(a[1], 'japan.json')
js = json.load(open(pj, encoding='utf-8'))
js['quellen'].append({'id': 'YujiSyuku', 'quelle': 'https://github.com/google/fonts/tree/main/ofl/yujisyuku', 'lizenz': 'SIL OFL 1.1 (Pinselschrift auf Noren und Holzschildern, nur als Bild eingebacken)'})
js['quellen'].append({'id': 'KosugiMaru', 'quelle': 'https://github.com/google/fonts/tree/main/apache/kosugimaru', 'lizenz': 'Apache License 2.0 (Schrift der Schilder, nur als Bild eingebacken)'})
netze = {b.name: K._netz(b) for b in K.teile}


def satz(name, wer, regeln, kacheln):
    teile = []
    for e in js['teile']:
        e = dict(e)
        if e['name'] in WORT:
            e['wort'] = WORT[e['name']]
        nur, gh, ah = e.pop('satz', None), e.pop('gh', None), e.pop('ah', None)
        if wer == 'city' and e['name'] in CITY:
            e.update(CITY[e['name']])
        elif nur != wer and (wer == 'city' or nur is not None):
            continue
        if wer == 'haus' and gh is not None:
            e['gewicht'] = gh
        if wer == 'haus' and ah is not None:
            e['anteil'] = ah
        teile.append(e)
    if wer == 'city':      # Seiten und Rückwände stehen in der Großstadt oft an der nächsten Straße: gewöhnliche Bürofenster in Reihen, trübe Scheiben nur dazwischen
        teile += [{**e, 'familie': 'hinten', 'vorn': -1, 'gewicht': SEITE[e['name']]} for e in teile if e['name'] in SEITE]
    json.dump({**js, 'name': name, 'regeln': regeln, 'kacheln': kacheln, 'teile': teile}, open(os.path.join(a[1], name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    schreibe_glb(os.path.join(a[1], name + '.glb'), [netze[n] for n in dict.fromkeys(e['name'] for e in teile)])
    print('Satz %s: %d Teile, %d Dreiecke' % (name, len(teile), sum(e['dreiecke'] for e in teile)))


satz('japan', 'block', K.regeln, {k2: js['kacheln'][k2] for k2 in ('wand', 'band', 'putz', 'dach', 'estrich')})
satz('japan_city', 'city', REGELN_CITY, {k2: js['kacheln'][k2] for k2 in ('wand', 'band', 'putz', 'dach', 'estrich')})
satz('japan_haus', 'haus', REGELN_HAUS, {'wand': js['kacheln']['wandh'], 'putz': js['kacheln']['putz'], 'band': js['kacheln']['band'], 'dach': js['kacheln']['dachh']})
os.remove(BOGEN)
for f_ in LAUB:
    if os.path.exists(f_):
        os.remove(f_)
for b in K.teile:
    print('  %-16s %4d Dreiecke' % (b.name, len(netze[b.name]['idx']) // 3))

# ---------- Vorschau: alle Teile an einer Probewand, Dachaufbauten und Anbauten obenauf ----------
if len(a) > 2:
    reihen = [['eg_tuer', 'eg_laden_a', 'eg_laden_b', 'eg_lokal2', 'eg_laden_e', 'eg_laden_f', 'eg_laden_g', 'eg_laden_h', 'eg_laden_c', 'eg_tuer_b'],
              ['og_f_a', 'og_f_waesche', 'og_f_waesche2', 'og_f_ac', 'og_f_futon', 'og_f_futon2', 'og_klein_therme', 'og_bu_a', 'og_gang_a', 'og_gang_b'],
              ['og_bk_a1', 'og_bk_b1', 'og_bk_a2', 'og_bk_a3', 'og_bk_b2', 'og_bk_c', 'og_bu_c', 'og_h_balkon2', 'og_h_balkon3', 'og_gang_a'],
              ['eg_stahl', 'eg_automat', 'eg_h_tuer', 'eg_h_terrasse2', 'erker_treppe', 'erker_treppe', 'eg_h_tuer2', 'eg_lokal3', 'eg_h_klein', 'eg_h_wand']]
    if os.environ.get('JAPAN_STADT'):
        reihen = [['eg_c_karaoke', 'eg_c_droge', 'eg_c_kaffee', 'eg_c_fleisch', 'eg_c_kleider', 'eg_c_musik', 'eg_c_brille', 'eg_c_schuhe', 'eg_c_karten', 'eg_tuer_b'], ['eg_c_flur1', 'eg_c_flur2', 'eg_c_fenster1', 'eg_c_fenster2', 'eg_c_fenster3', 'og_c_band_c', 'og_c_band_a', 'og_c_band_b'], ['og_c_glas_a', 'og_c_glas_b', 'og_c_glas_c', 'og_c_band_c', 'og_bu_a', 'og_bu_b', 'og_bu_c', 'og_c_hinten', 'og_c_hinten2', 'og_c_glas_a']]
    K.vorschau(a[2], reihen=reihen, wand=(.62, .56, .46), akzent=(.05, .04, .035), feld=BW)
    sc, cam = K.sc, K.sc.camera
    vm = bpy.data.materials['vorschau']
    tints = [m['tint'] for m in sorted(K.mats.values(), key=lambda m: m['i'])]
    lose = [t for t in K.teile if t.rolle in ('dach', 'anbau')]
    nd = na = 0
    for i, t in enumerate(lose):
        o = bpy.data.objects.new('l_' + t.name, t.ob.data.copy())
        me = o.data
        ca = me.color_attributes.new('maske', 'BYTE_COLOR', 'CORNER')
        for p in t.ob.data.polygons:
            tt = tints[p.material_index]
            for li in range(p.loop_start, p.loop_start + p.loop_total):
                ca.data[li].color = (1 if tt == 'wand' else 0, 1 if tt == 'akzent' else 0, 0, 1)
        me.materials.clear()
        me.materials.append(vm)
        for p in me.polygons:
            p.material_index = 0
        o.location = (4 + nd * 3.4, -9.5, .3) if t.rolle == 'dach' else (5 + na * 2.2, -5.5, 0)
        nd, na = nd + (t.rolle == 'dach'), na + (t.rolle == 'anbau')
        sc.collection.objects.link(o)

    def bild(pfad, ort, ziel, brennweite=24):
        cam.location, cam.data.lens = ort, brennweite
        d = [ziel[i] - ort[i] for i in range(3)]
        cam.rotation_euler = (math.atan2(math.hypot(d[0], d[1]), -d[2]), 0, math.atan2(d[1], d[0]) - math.pi / 2)
        sc.render.filepath = pfad
        bpy.ops.render.render(write_still=True)
    stamm = a[2][:-4]
    bild(stamm + '-eg1.png', (4.5, -6.5, 1.6), (5.2, 0, 1.7))
    bild(stamm + '-eg2.png', (16, -6.5, 1.6), (16.4, 0, 1.7))
    bild(stamm + '-og1.png', (5, -7, 4.6), (5.4, 0, 4.6))
    bild(stamm + '-og2.png', (16, -7, 4.6), (16.2, 0, 4.6))
    bild(stamm + '-bk.png', (6, -8, 7.2), (6.6, 0, 7.4))
    bild(stamm + '-og3.png', (16.5, -7, 7.4), (16.2, 0, 7.4))
    bild(stamm + '-haus.png', (7.5, -8, 9.6), (5.4, 0, 9.9))
    bild(stamm + '-lose.png', (11.5, -21, 3.2), (11.5, -7, 1.4), 28)
    bild(stamm + '-eg3.png', (23.5, -6.5, 1.6), (23.5, 0, 1.8))
    bild(stamm + '-gang.png', (22, -7.5, 1.7), (23.8, 0, 6.2))
    bild(stamm + '-treppe.png', (11, -9, 1.7), (13.8, 0, 10.2))
