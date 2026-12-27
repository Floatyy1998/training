# Bausatz Probe: kein Baustil, sondern ein Prüfstück. Jedes Teil übt eine Rolle oder Regel des Bausatzsystems, damit man sie
# in der Werkstatt sieht: Kronen (Treppengiebel, Glockengiebel, Fachwerkgiebel, Attika), Eckquader, Ladenfront über das ganze Feld,
# Läufe (Vordach, Balkonband, Schilderband), Laubengang, Freitreppe und Kellerfenster, Erker, Vorkragung, Gauben, Dachaufbauten,
# Anbauten an allen Plätzen, mehrere Wandarten. Bewusst schlicht und billig; als Vorlage für eigene Teile gedacht.
# Aufruf: blender -b --factory-startup -P probe.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rampe import Bausatz, argumente, bogen

a = argumente()
K = Bausatz('probe', a[0], a[1], atlas=1024, flach=1024)

# ---------- Materialien ----------
K.foto('stein', 'Travertine009', 1.6, hell=.62, farbe=(1., .97, .92), schmutz=.7, var=.12, streifen=.5, relief=.4, kante=.006, rau_fest=.75)
K.foto('putz', 'Plaster003', 2.2, tint='wand', hell=.80, schmutz=.5, var=.08, streifen=.3, relief=.8, kante=.004, dichte=.6)
K.foto('ziegel', 'Bricks094', 1.8, schmutz=.6, var=.1, streifen=.3, relief=1.2, kante=.004, dichte=.6)
K.foto('pfanne', 'RoofingTiles006', 3.2, schmutz=.4, var=.1, streifen=.1, relief=1.5, kante=0, dichte=.6)
K.foto('balken', 'Wood051', 1.2, schmutz=.5, var=.12, streifen=.2, relief=.6, kante=.006, dichte=.7)
K.lack('holz', 'PaintedWood009C', 1.1)
K.lack('rahmen', 'PaintedWood009C', 1.1, tint=None, hell=.62, schmutz=.6, abrieb=.3)
K.glas('glas')
K.eisen('eisen')
K.farbton('blech', (.45, .47, .49), rau=.45, schmutz=.5)
K.farbton('tafel', (.80, .78, .72), rau=.7, tint='akzent', schmutz=.4, var=.1)
K.farbton('tuch', (.82, .80, .76), rau=.9, schmutz=.3, var=.15)

GEW = [(.12, 0), (.12, .028), (0, .028), (0, -.18)]


def fen(b, L, nx=2, ny=2, tiefe=.13):
    b.zug(GEW, L, 'stein')
    b.fenster(L, tiefe, 'rahmen', 'glas', nx=nx, ny=ny)


def bank(b, w, aus=.08, ueber=.14):
    b.profil([(0, -.11), (aus - .02, -.11), (aus, -.09), (aus, -.01), (0, .012)], -w / 2 - ueber, w / 2 + ueber, 'stein', enden=True)


# ---------- Öffnungen ----------
W, H = .95, 1.6
L = bogen('gerade', -W / 2, W / 2, 0, H)
b = K.teil('og_a', 'og', loch=L, sitz=.95, gewicht=5, familie='f')
fen(b, L, 2, 3)
bank(b, W)
LS = bogen('segment', -W / 2, W / 2, 0, H - .1, .14, n=6)
b = K.teil('og_b', 'og', loch=LS, sitz=.95, gewicht=2, familie='f')
fen(b, LS, 2, 2)
bank(b, W)

# Fenstertür für das Geschoss hinter dem Balkonband: Familie 'tuer' mit winzigem Gewicht, damit kein Haus sie als Hausfamilie zieht
WT, HT = 1.0, 2.3
LT = bogen('gerade', -WT / 2, WT / 2, 0, HT)
b = K.teil('og_tuer', 'og', loch=LT, sitz=.05, gewicht=.001, familie='tuer')
fen(b, LT, 2, 4)

# Dachgeschoss: bei der Mansarde steht dieses Teil senkrecht vor der steilen Dachfläche, also als Gaube mit Wangen gebaut
WD, HD = .85, 1.15
LD = bogen('gerade', -WD / 2, WD / 2, 0, HD)
b = K.teil('dg_gaube', 'dg', loch=LD, sitz=.55, gewicht=1)
b.fenster(LD, .10, 'rahmen', 'glas', nx=2, ny=2)
for s in (-1, 1):   # Wangen laufen 1,1 m zurück in die Dachfläche
    x = s * (WD / 2 + .10)
    b.viereck(*((x, -.12, .04), (x, -.12, -1.1), (x, HD + .1, -1.1), (x, HD + .1, .04))[::s], 'holz')
b.quader(-WD / 2 - .10, -.12, 0, WD / 2 + .10, 0, .04, 'holz', ohne='hu')
b.quader(-WD / 2 - .10, 0, 0, -WD / 2, HD, .04, 'holz', ohne='hou')
b.quader(WD / 2, 0, 0, WD / 2 + .10, HD, .04, 'holz', ohne='hou')
FY = HD + .45   # kleines Satteldach über der Gaube
b.flaeche([(-WD / 2 - .10, HD, .04), (WD / 2 + .10, HD, .04), (0, FY, .04)], 'holz')
b.viereck((-WD / 2 - .22, HD - .06, .14), (0, FY + .05, .14), (0, FY + .05, -1.1), (-WD / 2 - .22, HD - .06, -1.1), 'pfanne')
b.viereck((0, FY + .05, .14), (WD / 2 + .22, HD - .06, .14), (WD / 2 + .22, HD - .06, -1.1), (0, FY + .05, -1.1), 'pfanne')

# ---------- Erdgeschoss ----------
WU, HU = 1.05, 2.25
LU = bogen('gerade', -WU / 2, WU / 2, 0, HU)
b = K.teil('eg_tuer', 'eg', art='tuer', loch=LU, sitz=.14, gewicht=1, boden=1)
b.zug([(.16, 0), (.16, .04), (0, .04), (0, -.22)], LU, 'stein')
b.scheibe(LU, -.18, 'holz')
b.quader(-.3, 1.3, -.18, .3, 1.9, -.165, 'glas', ohne='hlrou')
b.quader(-WU / 2 - .2, -.14, 0, WU / 2 + .2, 0, .32, 'stein', ohne='hu')

WG, HG = .95, 1.45
LG = bogen('gerade', -WG / 2, WG / 2, 0, HG)
b = K.teil('eg_fenster', 'eg', art='fenster', loch=LG, sitz=1.1, gewicht=3)
fen(b, LG, 2, 2)
bank(b, WG)

# Ladenfront über das ganze Feld (voll=1): wird auf Feldbreite und Geschosshöhe gedehnt, dahinter steht keine Wand
BV, HV = 2.8, 3.6
b = K.teil('eg_laden', 'eg', art='laden', voll=1, breite=BV, gewicht=2, boden=1)
b.quader(-BV / 2, 0, -.12, -BV / 2 + .22, HV, .03, 'stein', ohne='hlou')            # Pfeiler links und rechts
b.quader(BV / 2 - .22, 0, -.12, BV / 2, HV, .03, 'stein', ohne='hrou')
b.viereck((-BV / 2 + .22, 0, .03), (-BV / 2 + .22, 0, -.12), (-BV / 2 + .22, HV, -.12), (-BV / 2 + .22, HV, .03), 'stein')
b.viereck((BV / 2 - .22, 0, -.12), (BV / 2 - .22, 0, .03), (BV / 2 - .22, HV, .03), (BV / 2 - .22, HV, -.12), 'stein')
b.quader(-BV / 2 + .22, 2.75, -.12, BV / 2 - .22, HV, .05, 'tafel', ohne='hlro')     # Schriftfeld
b.quader(-BV / 2 + .22, 0, -.14, BV / 2 - .22, .5, -.08, 'holz', ohne='hlru')        # Brüstung
b.scheibe([(-BV / 2 + .22, .5), (BV / 2 - .22, .5), (BV / 2 - .22, 2.75), (-BV / 2 + .22, 2.75)], -.12, 'glas')
for x in (-.55, .55):
    b.quader(x - .035, .5, -.12, x + .035, 2.75, -.07, 'holz', ohne='hou')
b.quader(-.55, 2.1, -.12, .55, 2.17, -.07, 'holz', ohne='hlr')

# ---------- Bänder der alten Art ----------
b = K.teil('sims', 'sims', breite=1.2)
b.profil([(0, -.16), (.14, -.16), (.22, -.08), (.22, -.02), (.18, 0), (0, 0)], 0, 1.2, 'stein')
b = K.teil('sockel', 'sockel', breite=2.0, boden=1)
b.profil([(0, 0), (.05, 0), (.05, .50), (.03, .55), (0, .55)], 0, 2.0, 'stein')
b = K.teil('band', 'band', breite=2.0)
b.profil([(0, -.06), (.04, -.06), (.05, -.03), (.05, .04), (.03, .06), (0, .06)], 0, 2.0, 'stein')

# ---------- Ecke: Eckquader, ein Geschoss hoch, wird auf die Geschosshöhe gedehnt ----------
b = K.teil('ecke', 'ecke')
for i in range(6):
    w = .55 if i % 2 == 0 else .34
    b.quader(-.275, i * .5 + .02, 0, -.275 + w, i * .5 + .48, .045, 'stein', ohne='h')

# ---------- Kronen: Ursprung links unten auf der Wandkrone, werden auf die Fassadenbreite gedehnt; gleich=1 dehnt die Höhe mit ----------
BK = 7.
b = K.teil('krone_stufe', 'krone', breite=BK, gleich=1, gewicht=1)     # Treppengiebel
n, sh = 5, .9
for i in range(n):
    x0, x1 = i * BK / (2 * n), BK - i * BK / (2 * n)
    b.quader(x0, i * sh, -.32, x1, (i + 1) * sh, 0, 'putz', ohne='u' if i else 'u')
    for xa, xb in ((x0 - .05, x0 + BK / (2 * n) + .05), (x1 - BK / (2 * n) - .05, x1 + .05)) if i < n - 1 else ((x0 - .05, x1 + .05),):
        b.quader(xa, (i + 1) * sh, -.36, xb, (i + 1) * sh + .08, .04, 'stein')
b.zug(GEW, [(BK / 2 - .4, 1.0), (BK / 2 + .4, 1.0), (BK / 2 + .4, 2.3), (BK / 2 - .4, 2.3)], 'stein')   # Blendfenster
b.scheibe([(BK / 2 - .4, 1.0), (BK / 2 + .4, 1.0), (BK / 2 + .4, 2.3), (BK / 2 - .4, 2.3)], .005, 'holz')

b = K.teil('krone_glocke', 'krone', breite=BK, gleich=1, gewicht=1)    # Glockengiebel: geschwungener Umriss aus waagrechten Streifen
HKr = 4.6
def halb(t):   # halbe Breite über der Höhe t = 0..1: unten breit, Einzug, oben ein runder Kopf
    return BK / 2 * (1 - .62 * t ** .55) * (1 - .25 * max(0, t - .8) / .2) if t < 1 else BK / 2 * .1
m = 12
for j in range(m):
    t0, t1 = j / m, (j + 1) / m
    w0, w1, y0, y1 = halb(t0), halb(t1), t0 * HKr, t1 * HKr
    b.viereck((BK / 2 - w0, y0, 0), (BK / 2 + w0, y0, 0), (BK / 2 + w1, y1, 0), (BK / 2 - w1, y1, 0), 'putz')
    for s in (-1, 1):   # Steinkante und Seitenfläche
        b.viereck(*((BK / 2 + s * w0, y0, .05), (BK / 2 + s * w0, y0, -.3), (BK / 2 + s * w1, y1, -.3), (BK / 2 + s * w1, y1, .05))[::s], 'stein')
        b.viereck(*((BK / 2 + s * (w0 - .22), y0, .05), (BK / 2 + s * w0, y0, .05), (BK / 2 + s * w1, y1, .05), (BK / 2 + s * (w1 - .22), y1, .05))[::s], 'stein')
b.quader(BK / 2 - halb(1) - .25, HKr, -.3, BK / 2 + halb(1) + .25, HKr + .16, .08, 'stein')
b.viereck((BK / 2 - halb(.999), HKr, -.3), (BK / 2 + halb(.999), HKr, -.3), (BK / 2 + halb(0), 0, -.3), (BK / 2 - halb(0), 0, -.3), 'putz')   # grobe Rückseite

b = K.teil('krone_fachwerk', 'krone', breite=BK, gleich=1, gewicht=1)  # Fachwerkgiebel: Dreieck mit Balken, deckt den Dachgiebel dahinter
HF = BK / 2 * math.tan(math.radians(44))
b.flaeche([(0, 0, .02), (BK, 0, .02), (BK / 2, HF, .02)], 'putz')
d = .16
for s in (-1, 1):   # Sparren am Rand
    xa, xb = (0, BK / 2) if s < 0 else (BK, BK / 2)
    b.viereck(*((xa, 0, .06), (xa - s * d * 1.3, 0, .06), (xb, HF - d * 1.4, .06), (xb, HF, .06))[::-s], 'balken')
b.quader(0, 0, .02, BK, d, .06, 'balken', ohne='h')                                    # Schwelle
b.quader(BK * .2, HF * .42, .02, BK * .8, HF * .42 + d, .06, 'balken', ohne='h')       # Kehlbalken
for x in (BK * .3, BK * .5, BK * .7):
    b.quader(x - d / 2, d, .02, x + d / 2, (HF * .42 if x != BK * .5 else HF - d * 1.5), .06, 'balken', ohne='hou')
for s in (-1, 1):   # Streben
    x = BK / 2 + s * BK * .12
    b.viereck(*((x, d, .055), (x + s * d * 1.2, d, .055), (x + s * (BK * .17 + d), HF * .42, .055), (x + s * BK * .17, HF * .42, .055))[::s], 'balken')

b = K.teil('krone_attika', 'krone', breite=6., gewicht=1)               # Blendfassade mit erhöhter Mitte, nur in der Breite gedehnt
b.quader(0, 0, -.25, 6, 1.0, 0, 'putz', ohne='u')
b.quader(1.9, 1.0, -.25, 4.1, 1.7, 0, 'putz', ohne='u')
b.quader(-.05, 1.0, -.3, 1.95, 1.08, .05, 'stein')
b.quader(4.05, 1.0, -.3, 6.05, 1.08, .05, 'stein')
b.quader(1.85, 1.7, -.3, 4.15, 1.8, .05, 'stein')
b.quader(2.3, 1.1, 0, 3.7, 1.55, .03, 'tafel', ohne='h')

# ---------- Läufe: beliebig viele Bänder, jedes an seinen Geschossgrenzen ----------
b = K.teil('lauf_vordach', 'lauf', breite=2.0, ebene=[1], anteil=.45)   # Pultvordach über dem Erdgeschoss (japanisches Hisashi)
b.viereck((0, -.05, 1.05), (2, -.05, 1.05), (2, .5, 0), (0, .5, 0), 'pfanne', [(0, 0), (2, 0), (2, 1.2), (0, 1.2)])
b.viereck((2, -.05, 1.05), (0, -.05, 1.05), (0, .42, 0), (2, .42, 0), 'balken')
b.quader(0, -.13, 1.0, 2, -.05, 1.07, 'balken', ohne='h')
for x in (.25, 1.0, 1.75):
    b.quader(x - .04, -.12, 0, x + .04, -.04, 1.0, 'balken', ohne='hv')

b = K.teil('lauf_balkon', 'lauf', breite=2.0, ebene=[2], anteil=.6, reihe='tuer')   # durchlaufender Eisenbalkon, dahinter Fenstertüren
b.quader(0, -.1, 0, 2, 0, .72, 'stein', ohne='h')
b.quader(0, .98, .66, 2, 1.02, .70, 'eisen', ohne='lr')
b.quader(0, .08, .67, 2, .11, .69, 'eisen', ohne='lr')
for i in range(12):
    x = (i + .5) * 2 / 12
    b.stab((x, .1, .68), (x, .98, .68), .018, 'eisen')
for x in (.5, 1.5):   # Konsolen
    b.flaeche([(x - .05, -.1, 0), (x - .05, -.1, .6), (x - .05, -.42, 0)][::-1], 'stein')
    b.flaeche([(x + .05, -.1, 0), (x + .05, -.1, .6), (x + .05, -.42, 0)], 'stein')
    b.viereck((x - .05, -.42, 0), (x + .05, -.42, 0), (x + .05, -.1, .6), (x - .05, -.1, .6), 'stein')

b = K.teil('lauf_schild', 'lauf', breite=3.0, ebene=[1], anteil=.5, vorn=1)   # Schilderband unter der Geschossgrenze, nur an der Schauseite
b.quader(0, -.78, 0, 3, -.16, .07, 'tafel', ohne='h')
b.quader(0, -.82, 0, 3, -.78, .10, 'blech', ohne='h')
b.quader(0, -.16, 0, 3, -.12, .10, 'blech', ohne='h')

# ---------- Laubengang: ein Feld Bogen auf zwei halben Pfeilern, wird auf Feldbreite und Erdgeschosshöhe gedehnt ----------
BA, HA, TA = 2.8, 3.6, .5
LA = bogen('rund', -BA / 2 + .3, BA / 2 - .3, 0, 2.05, n=10)
b = K.teil('arkade', 'arkade', breite=BA, loch=LA, boden=1)
b.quader(-BA / 2, 0, -TA, -BA / 2 + .3, 2.05, 0, 'putz', ohne='hlou')
b.quader(BA / 2 - .3, 0, -TA, BA / 2, 2.05, 0, 'putz', ohne='hrou')
bo = LA[2:]   # Bogenpunkte von rechts nach links
for (xa, ya), (xb, yb) in zip(bo, bo[1:]):
    b.viereck((xb, yb, 0), (xa, ya, 0), (xa, HA, 0), (xb, HA, 0), 'putz')
b.viereck((BA / 2 - .3, 2.05, 0), (BA / 2, 2.05, 0), (BA / 2, HA, 0), (BA / 2 - .3, HA, 0), 'putz')
b.viereck((-BA / 2, 2.05, 0), (-BA / 2 + .3, 2.05, 0), (-BA / 2 + .3, HA, 0), (-BA / 2, HA, 0), 'putz')
b.laibung(LA, TA, 'putz', unten=False)
for s in (-1, 1):   # Kämpferplatte
    x = s * (BA / 2 - .15)
    b.quader(x - .19, 2.0, -TA - .02, x + .19, 2.1, .04, 'stein')

# ---------- Hochparterre: Freitreppe vor der Tür (wird in der Höhe gedehnt) und Kellerfenster im Sockel ----------
b = K.teil('treppe', 'treppe', breite=1.7, boden=1)
st = 5
for i in range(st):
    b.quader(-.8, i * .2, 0, .8, (i + 1) * .2, 1.5 - i * .26, 'stein', ohne='hu')
for s in (-1, 1):   # Wangen
    b.quader(s * .8 - (.14 if s < 0 else 0), 0, 0, s * .8 + (.14 if s > 0 else 0), 1.12, 1.56, 'stein', ohne='hu')
WK, HK2 = .7, .36
LK = bogen('gerade', -WK / 2, WK / 2, 0, HK2)
b = K.teil('keller', 'keller', loch=LK, sitz=.14)
b.zug([(.07, 0), (.07, .02), (0, .02), (0, -.16)], LK, 'stein')
b.scheibe(LK, -.14, 'glas')
b.gitter(-WK / 2, 0, WK / 2, HK2, -.04, 4, 1, 'eisen')

# ---------- Erker: ein Geschoss, wird auf Feldbreite und Geschosshöhe gedehnt; Dach und Fuß dazu ----------
BE, HE, VE, FE = 2.8, 3.0, .75, .8   # Feldbreite, Höhe, Ausladung, halbe Frontbreite
E = [(-BE / 2 + .25, 0), (-FE, VE), (FE, VE), (BE / 2 - .25, 0)]
b = K.teil('erker', 'erker', breite=BE)
for (xa, za), (xb, zb) in zip(E, E[1:]):
    l = math.hypot(xb - xa, zb - za)
    ex, ez = (xb - xa) / l, (zb - za) / l
    P = lambda t, y, o=0: (xa + ex * t - ez * o, y, za + ez * t + ex * o)   # o: nach außen
    b.viereck(P(0, 0), P(l, 0), P(l, .85), P(0, .85), 'putz')                 # Brüstung
    b.viereck(P(0, 2.55), P(l, 2.55), P(l, HE), P(0, HE), 'putz')             # Sturz
    b.viereck(P(0, .85), P(.12, .85), P(.12, 2.55), P(0, 2.55), 'rahmen')
    b.viereck(P(l - .12, .85), P(l, .85), P(l, 2.55), P(l - .12, 2.55), 'rahmen')
    b.viereck(P(.12, .85, -.05), P(l - .12, .85, -.05), P(l - .12, 2.55, -.05), P(.12, 2.55, -.05), 'glas')
    b.viereck(P(.12, 1.95, -.03), P(l - .12, 1.95, -.03), P(l - .12, 2.01, -.03), P(.12, 2.01, -.03), 'rahmen')
    b.viereck(P(-.03, .83, .06), P(l + .03, .83, .06), P(l + .03, .9, .06), P(-.03, .9, .06), 'stein')
for xa, xb in ((-BE / 2, -BE / 2 + .25), (BE / 2 - .25, BE / 2)):   # Wandstreifen links und rechts im Feld
    b.viereck((xa, 0, 0), (xb, 0, 0), (xb, HE, 0), (xa, HE, 0), 'putz')
b = K.teil('erkerdach', 'erkerdach', breite=BE)
b.flaeche([(E[0][0] - .1, 0, 0), (E[1][0] - .08, 0, VE + .1), (E[1][0] * .5, .6, .0)], 'blech')
b.viereck((E[1][0] - .08, 0, VE + .1), (E[2][0] + .08, 0, VE + .1), (E[2][0] * .5, .6, 0), (E[1][0] * .5, .6, 0), 'blech')
b.flaeche([(E[2][0] + .08, 0, VE + .1), (E[3][0] + .1, 0, 0), (E[2][0] * .5, .6, 0)], 'blech')
b = K.teil('erkerfuss', 'erkerfuss', breite=BE)
b.flaeche([(E[0][0], 0, 0), (E[1][0] * .4, -.8, 0), (E[1][0], 0, VE)], 'stein')
b.viereck((E[1][0], 0, VE), (E[1][0] * .4, -.8, 0), (E[2][0] * .4, -.8, 0), (E[2][0], 0, VE), 'stein')
b.flaeche([(E[2][0], 0, VE), (E[2][0] * .4, -.8, 0), (E[3][0], 0, 0)], 'stein')

# ---------- Vorkragung: Balkenlage unter dem vortretenden Geschoss, Ursprung auf der unteren Wandebene an der Geschossgrenze ----------
b = K.teil('kragband', 'kragband', breite=1.2)
b.quader(0, -.2, 0, 1.2, 0, .37, 'balken', ohne='h')
for x in (.3, .9):
    b.quader(x - .07, -.42, 0, x + .07, -.2, .3, 'balken', ohne='ho')

# ---------- Dach ----------
b = K.teil('dach_kamin', 'dach', art='kamin', nur='schraeg', gewicht=1)
b.quader(-.25, -.6, -.25, .25, 1.3, .25, 'ziegel', ohne='uo')
b.quader(-.3, 1.3, -.3, .3, 1.4, .3, 'stein')
b = K.teil('dach_tank', 'dach', nur='flach', gewicht=2)            # Wassertank auf Stahlbeinen
b.dreh([(1.0, 1.0), (1.0, 2.9), (.0, 3.4)], 0, 0, 10, 'balken')
b.dreh([(1.02, 1.5), (1.02, 1.56)], 0, 0, 10, 'eisen')
for x, z in ((-.7, -.7), (.7, -.7), (.7, .7), (-.7, .7)):
    b.stab((x, 0, z), (x, 1.0, z), .08, 'eisen')
b = K.teil('dach_klima', 'dach', nur='flach', gewicht=2)           # Lüftungsgerät
b.quader(-1.1, 0, -.6, 1.1, 1.0, .6, 'blech', ohne='u')
b.dreh([(.35, 1.0), (.35, 1.12), (.0, 1.12)], -.5, 0, 8, 'eisen')
b.dreh([(.35, 1.0), (.35, 1.12), (.0, 1.12)], .5, 0, 8, 'eisen')
b = K.teil('dach_antenne', 'dach', nur='flach', gewicht=1)
b.stab((0, 0, 0), (0, 3.2, 0), .05, 'eisen')
for y in (2.2, 2.6, 3.0):
    b.stab((-.5, y, 0), (.5, y, 0), .025, 'eisen')
# Gaube fürs geneigte Dach: Ursprung auf der Dachfläche, z zur Straße, der Körper läuft 2,5 m zurück ins Dach
WGa, HGa = 1.1, 1.25
b = K.teil('dach_gaube', 'dach', art='gaube')
LGa = bogen('gerade', -WGa / 2, WGa / 2, .25, .25 + HGa)
b.quader(-WGa / 2 - .12, -.6, -2.5, WGa / 2 + .12, .25 + HGa + .08, 0, 'putz', ohne='hou')
b.fenster(LGa, .0, 'rahmen', 'glas', nx=2, ny=2)
FG = .25 + HGa + .55
b.flaeche([(-WGa / 2 - .12, .25 + HGa + .08, 0), (WGa / 2 + .12, .25 + HGa + .08, 0), (0, FG, 0)], 'putz')
b.viereck((-WGa / 2 - .28, .25 + HGa, .15), (0, FG + .07, .15), (0, FG + .07, -2.5), (-WGa / 2 - .28, .25 + HGa, -2.5), 'pfanne')
b.viereck((0, FG + .07, .15), (WGa / 2 + .28, .25 + HGa, .15), (WGa / 2 + .28, .25 + HGa, -2.5), (0, FG + .07, -2.5), 'pfanne')

# ---------- Anbauten ----------
b = K.teil('anbau_lampe', 'anbau', hoehe=2.9, anteil=.08)                                  # alte Art: zwischen zwei Feldern im Erdgeschoss
b.quader(-.012, 0, 0, .012, .03, .4, 'eisen', ohne='h')
b.dreh([(.0, -.32), (.07, -.30), (.10, -.08), (.03, -.02), (.0, -.02)], 0, .38, 6, 'glas')
b = K.teil('anbau_klima', 'anbau', platz='fenster', hoehe=-.66, geschosse='og', anteil=.3)   # Klimagerät unter der Fensterbank
b.quader(-.4, 0, .02, .4, .52, .32, 'blech', ohne='h')
b.dreh([(.0, .26), (.19, .26)], 0, .321, 10, 'eisen')
b.quader(-.36, -.04, 0, -.32, 0, .34, 'eisen', ohne='h')
b.quader(.32, -.04, 0, .36, 0, .34, 'eisen', ohne='h')
b = K.teil('anbau_schild', 'anbau', platz='mitte', hoehe=2.85, geschosse='eg', anteil=.4, fern=1)   # Ladenschild über der Tür oder dem Fenster
b.quader(-.85, 0, 0, .85, .5, .06, 'tafel', ohne='h')
b.quader(-.89, -.03, 0, .89, 0, .08, 'blech', ohne='h')
b.quader(-.89, .5, 0, .89, .53, .08, 'blech', ohne='h')
b = K.teil('anbau_markise', 'anbau', platz='fenster', hoehe=1.62, geschosse='og', anteil=.18, fern=1)   # Markise über dem Fenster
b.viereck((-.62, -.32, .7), (.62, -.32, .7), (.62, .08, .02), (-.62, .08, .02), 'tuch')
b.viereck((.62, -.32, .7), (-.62, -.32, .7), (-.62, .08, .02), (.62, .08, .02), 'tuch')
b.viereck((-.62, -.44, .7), (.62, -.44, .7), (.62, -.32, .7), (-.62, -.32, .7), 'tuch')
b = K.teil('anbau_waesche', 'anbau', platz='fenster', hoehe=-.28, geschosse='og', anteil=.14)   # Wäschestange vor dem Fenster
b.stab((-.55, 0, 0), (-.55, 0, .5), .02, 'eisen')
b.stab((.55, 0, 0), (.55, 0, .5), .02, 'eisen')
b.stab((-.6, 0, .48), (.6, 0, .48), .015, 'eisen')
b.viereck((-.45, -.55, .48), (-.05, -.55, .48), (-.05, 0, .48), (-.45, 0, .48), 'tuch')
b.viereck((-.05, -.55, .485), (-.45, -.55, .485), (-.45, 0, .485), (-.05, 0, .485), 'tuch')
b.viereck((.08, -.4, .48), (.42, -.4, .48), (.42, 0, .48), (.08, 0, .48), 'tafel')
b.viereck((.42, -.4, .485), (.08, -.4, .485), (.08, 0, .485), (.42, 0, .485), 'tafel')
b = K.teil('anbau_rohr', 'anbau', platz='rand', dehnen=1, anteil=.7)                         # Fallrohr über die ganze Wandhöhe
b.dreh([(.05, 0), (.05, 3.0)], 0, .07, 6, 'blech')
for y in (.5, 1.5, 2.5):
    b.quader(-.07, y, 0, .07, y + .03, .13, 'eisen', ohne='h')

# ---------- Kachelbare Flächen: die Hauptwand und drei weitere Wandarten ----------
K.kachel('wand', 'red_plaster_weathered', 2.0, hell=.82)
K.kachel('mauer', 'Bricks094', 1.8)
K.kachel('dach', 'RoofingTiles006', 3.2, orm=True)
K.kachel('ziegelwand', 'Bricks076A', 1.6)
K.kachel('holzwand', 'weathered_planks', 2.0)
K.kachel('steinwand', 'sandstone_blocks_05', 3.0)
K.kachel('beton', 'concrete_wall_001', 3.0)

# ---------- Regeln: nüchterne Grundstellung; die Werkstatt überschreibt sie je Bild mit &r={...} ----------
K.regeln = {
    'feld': [2.4, 3.2], 'geschoss': 3.0, 'erdgeschoss': 3.6, 'rand': .45,
    'wand': {'kachel': 'wand', 'mauer': 'mauer', 'abplatzen': .3, 'feucht': .5, 'algen': .3, 'flecken': .7, 'gewicht': 3},
    'waende': [
        {'name': 'ziegel', 'kachel': 'ziegelwand', 'flecken': .4, 'feucht': .3, 'gewicht': 1.5, 'farben': ['#ffffff', '#e8d8d0']},
        {'name': 'holz', 'kachel': 'holzwand', 'flecken': .3, 'gewicht': 1.5, 'farben': ['#ffffff', '#d9c4a8'], 'eg': 'stein', 'egAnteil': .8},
        {'name': 'stein', 'kachel': 'steinwand', 'flecken': .5, 'feucht': .6, 'algen': .4, 'farben': ['#ffffff'], 'nur': 'eg'},
        {'name': 'beton', 'kachel': 'beton', 'flecken': .8, 'feucht': .4, 'gewicht': 1, 'farben': ['#ffffff', '#e6e2da']},
    ],
    'farben': {'wand': ['#d9c9a8', '#c9b08a', '#e3d6bd', '#b9a98f', '#cdb9a0', '#d6cbb8'], 'akzent': ['#3a4a3c', '#5a3326', '#2f3f52', '#4a4338', '#6b2c2c']},
    'dach': {'form': 'walm', 'neigung': 30, 'ueberstand': .4, 'kachel': 'dach', 'farbe': '#ffffff', 'kamine': 1.2, 'attika': .7},
    'haus': {'breite': [6, 11], 'traufsprung': 1.2},
    'balkon': 0, 'edel': 0, 'band': .3, 'dg': 0, 'krone': 0, 'symmetrie': .3, 'tueren': {'abstand': 10, 'mitte': .5, 'wand': 2.4},
    'hof': {'fenster': .75}, 'brandwand': {'farbe': '#8d8a84'},
}
K.fertig(a[2] if len(a) > 2 else None)
