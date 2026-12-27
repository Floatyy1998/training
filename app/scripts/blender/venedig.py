# Bausatz Venedig: hohe schmale Fenster mit weißem istrischem Stein und dunklen Lamellenläden, Kielbögen, kleine Steinbalkone,
# schwere Holztüren, vergitterte Fenster im Erdgeschoss, Traufgesims auf Konsolen, Glockenkamine.
# Aufruf: blender -b --factory-startup -P venedig.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rampe import Bausatz, argumente, bogen

a = argumente()
K = Bausatz('venedig', a[0], a[1])

# ---------- Materialien ----------
K.foto('stein', 'Marble005', 1.6, hell=.66, farbe=(1., .97, .91), schmutz=.85, var=.14, streifen=.6, relief=.5, kante=.006, rau_fest=.72, patina=.5)
K.foto('steinfuss', 'Marble005', 1.6, hell=.60, farbe=(1., .97, .90), schmutz=.9, var=.15, streifen=.6, moos=.75, relief=.5, kante=.008, rau_fest=.78, patina=.6)
K.foto('putz', 'Plaster003', 2.2, tint='wand', hell=.80, schmutz=.6, var=.08, streifen=.3, relief=.8, kante=.004, dichte=.6)
K.foto('ziegel', 'Bricks094', 1.8, schmutz=.6, var=.1, streifen=.3, relief=1.2, kante=.004, dichte=.6)
K.foto('pfanne', 'RoofingTiles006', 3.2, schmutz=.4, var=.1, streifen=.1, relief=1.5, kante=0, dichte=.6)
K.lack('lamellen', 'PaintedWood009C', 1.1, lamellen=.052)
K.lack('lack', 'PaintedWood009C', 1.1)
K.lack('tuer', 'PaintedWood009C', 1.1, hell=.52, bretter=.16, abrieb=.7, dichte=.7)
K.lack('rahmen', 'PaintedWood009C', 1.1, tint=None, hell=.62, schmutz=.6, abrieb=.3)
K.glas('glas')
K.eisen('eisen')
K.farbton('stoff', (.62, .60, .56), rau=.85, tint='akzent', schmutz=.5, var=.12)

GEW = [(.13, 0), (.13, .028), (0, .028), (0, -.20)]  # Gewände: 13 cm breit, knapp 3 cm vor der Wand, läuft 20 cm in die Laibung


def bank(b, w, y=0., aus=.085, ueber=.17):
    """Fensterbank aus Stein mit Tropfkante"""
    b.profil([(0, y - .13), (aus - .025, y - .13), (aus, y - .10), (aus, y - .012), (0, y + .012)], -w / 2 - ueber, w / 2 + ueber, 'stein', enden=True)


def laden(b, x0, x1, y0, y1, z0=.032):
    """Ein Flügel eines Lamellenladens, flach vor der Wand"""
    d = .034
    b.quader(x0, y0, z0, x1, y1, z0 + d, 'lack', ohne='hv')   # nur der Rand: vorn liegen Rahmen und Lamellen als flache Felder, das spart je Flügel 28 Dreiecke
    r = .055
    for xa, xb in ((x0, x0 + r), (x1 - r, x1)):
        b.viereck((xa, y0, z0 + d), (xb, y0, z0 + d), (xb, y1, z0 + d), (xa, y1, z0 + d), 'lack')
    m = (y0 + y1) / 2
    for ya, yb in ((y0, y0 + r * 1.3), (m - r * .6, m + r * .6), (y1 - r, y1)):
        b.viereck((x0 + r, ya, z0 + d), (x1 - r, ya, z0 + d), (x1 - r, yb, z0 + d), (x0 + r, yb, z0 + d), 'lack')
    for ya, yb in ((y0 + r * 1.3, m - r * .6), (m + r * .6, y1 - r)):
        b.viereck((x0 + r, ya, z0 + d * .62), (x1 - r, ya, z0 + d * .62), (x1 - r, yb, z0 + d * .62), (x0 + r, yb, z0 + d * .62), 'lamellen')


# ---------- Obergeschoss ----------
W, H = .96, 1.78
L = bogen('gerade', -W / 2, W / 2, 0, H)

b = K.teil('og_a', 'og', loch=L, sitz=.92, gewicht=5, familie='laden')
b.zug(GEW, L, 'stein')
bank(b, W)
b.fenster(L, .14, 'rahmen', 'glas', nx=2, ny=3)
laden(b, -W / 2 - .50, -W / 2 - .02, .03, H - .02)
laden(b, W / 2 + .02, W / 2 + .50, .03, H - .02)

b = K.teil('og_zu', 'og', loch=L, sitz=.92, gewicht=2, familie='laden')  # Läden geschlossen
b.zug(GEW, L, 'stein')
bank(b, W)
b.scheibe(L, -.10, 'glas')
laden(b, -W / 2 + .005, -.004, .01, H - .01, z0=-.075)
laden(b, .004, W / 2 - .005, .01, H - .01, z0=-.075)

b = K.teil('og_halb', 'og', loch=L, sitz=.92, gewicht=2, familie='laden')  # ein Flügel zu, einer offen
b.zug(GEW, L, 'stein')
bank(b, W)
b.fenster(L, .14, 'rahmen', 'glas', nx=2, ny=3)
laden(b, -W / 2 + .005, -.004, .01, H - .01, z0=-.075)
laden(b, W / 2 + .02, W / 2 + .50, .03, H - .02)

# Kielbogenfenster der Gotik: weißer Stein folgt dem Bogen, Knauf auf der Spitze, kleine Kapitelle am Kämpfer
WB, HK, ST = .98, 1.42, .78
LB = bogen('kiel', -WB / 2, WB / 2, 0, HK, ST, n=12)
b = K.teil('og_bogen', 'og', loch=LB, sitz=.90, gewicht=1.5, edel=1)
b.zug([(.17, 0), (.17, .03), (.12, .055), (.03, .055), (0, .03), (0, -.22)], LB, 'stein')
bank(b, WB, aus=.11, ueber=.22)
b.fenster(LB, .16, 'rahmen', 'glas', nx=2, ny=3)
for s in (-1, 1):
    x = s * (WB / 2 + .085)
    b.quader(x - .11, HK - .07, 0, x + .11, HK + .05, .075, 'stein', ohne='h')
b.dreh([(.0, 0), (.055, .04), (.07, .10), (.045, .17), (.0, .22)], 0, .05, 6, 'stein', y0=HK + ST + .12)

# Fenstertür mit kleinem Steinbalkon auf Konsolen
WT, HT = .98, 2.42
LT = bogen('gerade', -WT / 2, WT / 2, 0, HT)
b = K.teil('og_balkon', 'og', loch=LT, sitz=.06, gewicht=.9, balkon=1)
b.zug(GEW, LT, 'stein')
b.fenster(LT, .14, 'rahmen', 'glas', nx=2, ny=4)
laden(b, -WT / 2 - .50, -WT / 2 - .02, .03, HT - .02)
laden(b, WT / 2 + .02, WT / 2 + .50, .03, HT - .02)
BX, BZ = .95, .58
b.profil([(0, -.16), (BZ - .03, -.16), (BZ, -.13), (BZ, -.03), (BZ - .02, 0), (0, 0)], -BX, BX, 'stein', enden=True)
for x in (-BX + .22, BX - .22):  # Konsolen
    b.flaeche([(x - .07, -.16, 0), (x - .07, -.16, BZ - .12), (x - .07, -.30, BZ - .30), (x - .07, -.52, .06), (x - .07, -.52, 0)][::-1], 'stein')
    b.flaeche([(x + .07, -.16, 0), (x + .07, -.16, BZ - .12), (x + .07, -.30, BZ - .30), (x + .07, -.52, .06), (x + .07, -.52, 0)], 'stein')
    b.viereck((x - .07, -.52, .06), (x + .07, -.52, .06), (x + .07, -.30, BZ - .30), (x - .07, -.30, BZ - .30), 'stein')
    b.viereck((x - .07, -.30, BZ - .30), (x + .07, -.30, BZ - .30), (x + .07, -.16, BZ - .12), (x - .07, -.16, BZ - .12), 'stein')
BAL = [(.034, 0), (.03, .12), (.062, .30), (.03, .52), (.034, .66)]   # Baluster mit vier Seiten: aus Straßensicht nicht von runden zu unterscheiden
for i in range(7):
    b.dreh(BAL, -BX + .09 + i * (2 * BX - .18) / 6, BZ - .09, 4, 'stein', y0=.0)
for s in (-1, 1):
    for j in range(2):
        b.dreh(BAL, s * (BX - .09), .12 + j * (BZ - .30), 4, 'stein', y0=.0)
b.quader(-BX, .66, BZ - .17, BX, .75, BZ, 'stein')
for s in (-1, 1):
    b.quader(s * BX - .08 if s > 0 else -BX, .66, 0, s * BX if s > 0 else -BX + .08, .75, BZ - .17, 'stein', ohne='hv')

# ---------- Dachgeschoss: kleines Fenster unter der Traufe ----------
WD, HD = .78, .92
LD = bogen('gerade', -WD / 2, WD / 2, 0, HD)
b = K.teil('dg_a', 'dg', loch=LD, sitz=1.05, gewicht=3)
b.zug([(.11, 0), (.11, .025), (0, .025), (0, -.20)], LD, 'stein')
bank(b, WD, aus=.07, ueber=.13)
b.fenster(LD, .14, 'rahmen', 'glas', nx=2, ny=2)
laden(b, -WD / 2 - .41, -WD / 2 - .02, .03, HD - .02)
laden(b, WD / 2 + .02, WD / 2 + .41, .03, HD - .02)

# ---------- Erdgeschoss ----------
WU, HU = 1.12, 2.30
LU = bogen('segment', -WU / 2, WU / 2, 0, HU, .14, n=6)
b = K.teil('eg_tuer', 'eg', art='tuer', loch=LU, sitz=.16, gewicht=1, boden=1)
b.zug([(.19, 0), (.19, .04), (.14, .06), (0, .06), (0, -.24)], LU, 'stein')
b.scheibe(LU, -.20, 'tuer')
b.quader(-.012, 0, -.20, .012, HU, -.185, 'tuer', ohne='hou')  # Schlagleiste zwischen den Flügeln
for x in (-.13, .13):  # Türknäufe
    b.dreh([(.0, 0), (.035, .0), (.045, .03), (.03, .06), (.0, .07)], x, -.20, 6, 'eisen', y0=1.02)
b.quader(-WU / 2 - .26, -.16, 0, WU / 2 + .26, 0, .34, 'steinfuss', ohne='hu')  # Stufe

WG, HG = .82, 1.12
LG = bogen('gerade', -WG / 2, WG / 2, 0, HG)
b = K.teil('eg_fenster', 'eg', art='fenster', loch=LG, sitz=1.45, gewicht=4)
b.zug(GEW, LG, 'stein')
bank(b, WG)
b.fenster(LG, .16, 'rahmen', 'glas', nx=2, ny=2)
b.gitter(-WG / 2, 0, WG / 2, HG, -.045, 6, 4, 'eisen')

# Laden mit Schaufenster und Markise
WS, HS = 2.0, 2.55
LS = bogen('gerade', -WS / 2, WS / 2, 0, HS)
b = K.teil('eg_laden', 'eg', art='laden', loch=LS, sitz=.10, gewicht=1.2, boden=1, breit=1)
b.zug([(.16, 0), (.16, .035), (0, .035), (0, -.22)], LS, 'stein')
b.quader(-WS / 2, 0, -.19, WS / 2, .55, -.15, 'tuer', ohne='hlru')  # Brüstung aus Holz
b.quader(-WS / 2, .55, -.19, WS / 2, .61, -.13, 'tuer', ohne='hlr')
b.scheibe([(-WS / 2, .61), (WS / 2, .61), (WS / 2, HS), (-WS / 2, HS)], -.17, 'glas')
for x in (-WS / 2 + .03, -.30, .30, WS / 2 - .03):
    b.quader(x - .035, .61, -.17, x + .035, HS, -.13, 'tuer', ohne='hou')
b.quader(-WS / 2, 2.02, -.17, WS / 2, 2.10, -.13, 'tuer', ohne='hlr')
b.quader(-.30, 0, -.16, .30, .61, -.14, 'tuer', ohne='hou')  # Türblatt unten
# Markise: schräges Tuch mit Volant
MY, MZ = HS + .05, 1.05
b.viereck((-WS / 2 - .1, MY - .45, MZ), (WS / 2 + .1, MY - .45, MZ), (WS / 2 + .1, MY, .04), (-WS / 2 - .1, MY, .04), 'stoff')
b.viereck((WS / 2 + .1, MY - .45, MZ), (-WS / 2 - .1, MY - .45, MZ), (-WS / 2 - .1, MY, .04), (WS / 2 + .1, MY, .04), 'stoff')
b.viereck((-WS / 2 - .1, MY - .63, MZ), (WS / 2 + .1, MY - .63, MZ), (WS / 2 + .1, MY - .45, MZ), (-WS / 2 - .1, MY - .45, MZ), 'stoff')
b.viereck((WS / 2 + .1, MY - .63, MZ), (-WS / 2 - .1, MY - .63, MZ), (-WS / 2 - .1, MY - .45, MZ), (WS / 2 + .1, MY - .45, MZ), 'stoff')
for x in (-WS / 2 - .08, WS / 2 + .08):
    b.quader(x - .012, MY - .46, .04, x + .012, MY - .44, MZ, 'eisen', ohne='hv')

# Rundbogentor mit Gitter im Bogenfeld
WP, HP = 1.5, 2.05
LP = bogen('rund', -WP / 2, WP / 2, 0, HP, n=10)
b = K.teil('eg_tor', 'eg', art='tor', loch=LP, sitz=.12, gewicht=.5, boden=1, breit=1)
b.zug([(.22, 0), (.22, .05), (.16, .075), (0, .075), (0, -.28)], LP, 'stein')
b.scheibe(bogen('gerade', -WP / 2, WP / 2, 0, HP), -.24, 'tuer')
b.scheibe([(WP / 2 * math.cos(t * math.pi / 10), HP + WP / 2 * math.sin(t * math.pi / 10)) for t in range(11)], -.26, 'glas')
b.quader(-WP / 2, HP - .05, -.24, WP / 2, HP + .05, -.19, 'tuer', ohne='hlr')
b.quader(-.014, 0, -.24, .014, HP, -.22, 'tuer', ohne='hou')
for i in range(-3, 4):
    x = i * .19
    h = (max(0, (WP / 2) ** 2 - x * x)) ** .5
    b.quader(x - .009, HP + .05, -.235, x + .009, HP + h - .02, -.218, 'eisen', ohne='hou')
b.quader(-WP / 2 - .30, -.12, 0, WP / 2 + .30, 0, .36, 'steinfuss', ohne='hu')
b.quader(-.05, HP + WP / 2 - .02, .04, .05, HP + WP / 2 + .22, .11, 'stein', ohne='h')  # Schlussstein

# ---------- Bänder: laufen die ganze Wand entlang ----------
b = K.teil('sims', 'sims', breite=1.2)  # Traufgesims auf kleinen Steinkonsolen, Oberkante = Wandkrone
b.profil([(0, -.14), (.24, -.14), (.30, -.09), (.30, -.02), (.26, 0), (0, 0)], 0, 1.2, 'stein')
for i in range(3):
    x = .2 + i * .4
    b.flaeche([(x - .05, -.14, 0), (x - .05, -.14, .22), (x - .05, -.22, .20), (x - .05, -.33, .05), (x - .05, -.33, 0)][::-1], 'stein')
    b.flaeche([(x + .05, -.14, 0), (x + .05, -.14, .22), (x + .05, -.22, .20), (x + .05, -.33, .05), (x + .05, -.33, 0)], 'stein')
    b.viereck((x - .05, -.33, .05), (x + .05, -.33, .05), (x + .05, -.22, .20), (x - .05, -.22, .20), 'stein')
    b.viereck((x - .05, -.22, .20), (x + .05, -.22, .20), (x + .05, -.14, .22), (x - .05, -.14, .22), 'stein')

b = K.teil('sockel', 'sockel', breite=2.0, boden=1)  # Sockel aus istrischem Stein, unten grün und feucht
b.profil([(0, 0), (.05, 0), (.05, .50), (.035, .56), (0, .56)], 0, 2.0, 'steinfuss')

b = K.teil('band', 'band', breite=2.0)  # schmales Gurtgesims zwischen den Geschossen
b.profil([(0, -.07), (.035, -.07), (.05, -.04), (.05, .04), (.03, .07), (0, .07)], 0, 2.0, 'stein')

# ---------- Dach ----------
b = K.teil('dach_kamin', 'dach', art='kamin', gewicht=2)  # Glockenkamin: Schaft aus Ziegel, darüber der umgekehrte Kegel
b.quader(-.27, -.6, -.27, .27, 1.55, .27, 'ziegel', ohne='uo')
b.quader(-.31, 1.55, -.31, .31, 1.66, .31, 'stein')
b.dreh([(.30, 1.66), (.36, 1.80), (.62, 2.42), (.64, 2.50), (.58, 2.56), (.20, 2.62), (.0, 2.62)], 0, 0, 10, 'putz')
b = K.teil('dach_kamin_b', 'dach', art='kamin', gewicht=1)  # schlichter Kamin mit Ziegeldeckel
b.quader(-.24, -.6, -.24, .24, 1.25, .24, 'putz', ohne='uo')
b.quader(-.29, 1.25, -.29, .29, 1.33, .29, 'ziegel')
b.viereck((-.33, 1.33, .33), (.33, 1.33, .33), (.33, 1.52, 0), (-.33, 1.52, 0), 'pfanne')
b.viereck((.33, 1.33, -.33), (-.33, 1.33, -.33), (-.33, 1.52, 0), (.33, 1.52, 0), 'pfanne')

# ---------- Anbauten ----------
b = K.teil('anbau_lampe', 'anbau', hoehe=2.9, anteil=.06)  # Wandlaterne an schmiedeeisernem Arm
b.quader(-.012, 0, 0, .012, .03, .42, 'eisen', ohne='h')
b.quader(-.012, -.22, 0, .012, -.19, .03, 'eisen', ohne='h')
b.flaeche([(-.012, -.19, .03), (-.012, -.21, .03), (-.012, 0, .40), (-.012, .0, .37)][::-1], 'eisen')
b.flaeche([(.012, -.19, .03), (.012, -.21, .03), (.012, 0, .40), (.012, .0, .37)], 'eisen')
b.dreh([(.0, -.34), (.07, -.32), (.10, -.10), (.11, -.08), (.03, -.02), (.0, -.02)], 0, .40, 6, 'glas')
b.dreh([(.11, -.08), (.12, -.07), (.04, .0), (.0, .0)], 0, .40, 6, 'eisen')

# ---------- Kachelbare Flächen: Wandputz, Ziegel unter abgeplatztem Putz, Dach ----------
K.kachel('wand', 'red_plaster_weathered', 2.0, hell=.82)   # streifig verwitterter Putz, auf farblos gestellt: die Hausfarbe kommt von der Seite
K.kachel('mauer', 'Bricks094', 1.8)
K.kachel('dach', 'RoofingTiles006', 3.2, orm=True)

# ---------- Regeln für das Aufstellen ----------
K.regeln = {
    'feld': [2.3, 3.1], 'geschoss': 3.15, 'erdgeschoss': 3.5, 'rand': .45,
    'wand': {'kachel': 'wand', 'mauer': 'mauer', 'abplatzen': .55, 'feucht': .85, 'algen': .6, 'flecken': .9},
    'farben': {'wand': ['#c98a5a', '#d9a066', '#c4704a', '#e0b98a', '#d8c7a8', '#b5654a', '#e3c9a0', '#c9a37a', '#d4937a'], 'akzent': ['#1f3a2c', '#24402f', '#3a2a1c', '#2b3b33', '#4a3424', '#1c3328']},
    'dach': {'form': 'walm', 'neigung': 22, 'ueberstand': .35, 'kachel': 'dach', 'farbe': '#ffffff', 'kamine': .5},
    'haus': {'breite': [5, 11], 'traufsprung': .9},
    'balkon': .36, 'balkonGeschosse': [1, 2], 'edel': .25, 'band': .3, 'dg': .6, 'symmetrie': .35, 'tueren': {'abstand': 9, 'mitte': .5, 'wand': 2.4},
}
K.fertig(a[2] if len(a) > 2 else None)
