# Bausatz Mitteleuropa (Deutschland, Österreich, Tschechien, Schweizer Mittelland): verputzte Häuser unter steilen roten Ziegeldächern.
# Drei Lagen in einem Bausatz: Dorf (weiße Sprossenfenster, Klappläden, Geranien), Siedlung und Nachkrieg (Kunststofffenster mit
# Rollladenkasten, Balkone), Gründerzeit (hohe Fenster mit Stuckrahmen, Verdachung oder Giebelchen, gebändertes Erdgeschoss).
# Dazu Haustür mit Ziegelvordach, Portal, Ladenfront, Garagentor, Gesimskasten mit Rinne, Fallrohr, Schleppgaube, Klinkerkamin,
# Dachfenster, Solarfeld, Satellitenschüssel.
# Aufruf: blender -b --factory-startup -P mitteleuropa.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rampe import Bausatz, argumente, bogen, lade, schreibe, halb, von_srgb, nach_srgb

a = argumente()
K = Bausatz('mitteleuropa', a[0], a[1])
NEIG, UEBER = 42, .25                      # Dachneigung und Überstand: Gaube, Dachfenster, Solarfeld und Gesims sind dafür gebaut
TAN, SIN, COS = math.tan(math.radians(NEIG)), math.sin(math.radians(NEIG)), math.cos(math.radians(NEIG))

# ---------- Materialien ----------
K.foto('putzw', 'white_stucco_02', 1.8, tint='wand', hell=.92, schmutz=.5, var=.06, streifen=.3, relief=.7, kante=.004, dichte=.6)        # Putz in der Hausfarbe: Laibungen, Gaube
K.foto('fasche', 'white_stucco_02', 1.8, hell=.80, farbe=(1., .985, .95), schmutz=.6, var=.06, streifen=.45, relief=.5, kante=.004)        # weiß abgesetzte Putzbänder, Gesimse
K.foto('stuck', 'Plaster001', 2.0, hell=.76, farbe=(1., .97, .90), schmutz=.9, var=.1, streifen=.6, relief=.4, kante=.007, patina=.3)      # gestrichener Stuck der Gründerzeit
K.foto('stein', 'Granite002B', 1.0, hell=.46, farbe=(1., .98, .93), schmutz=.8, var=.12, streifen=.5, relief=.5, kante=.006, rau_fest=.8)  # Fensterbänke, Stufen
K.foto('sockel', 'white_stucco_02', 1.8, hell=.30, farbe=(1., .98, .94), schmutz=.85, var=.15, streifen=.5, moos=.5, relief=1., kante=.006, dichte=.7)
K.foto('klinker', 'Bricks085', 1.5, hoehe=.75, schmutz=.6, var=.1, streifen=.3, relief=1.2, kante=.004, dichte=.5)
K.foto('dachz', 'clay_roof_tiles_03', 1.8, schmutz=.4, var=.1, streifen=.15, relief=1.4, kante=0, dichte=.5)
K.foto('beton', 'Concrete034', 2.2, hoehe=1.1, hell=.42, schmutz=.75, var=.12, streifen=.6, relief=.5, kante=.006, dichte=.55)
K.foto('holz', 'Wood051', .8, schmutz=.5, var=.1, streifen=.2, relief=.6, kante=.004, dichte=.6)
K.lack('lamellen', 'PaintedWood009C', 1.1, lamellen=.048)
K.lack('lack', 'PaintedWood009C', 1.1)
K.lack('tuer', 'PaintedWood009C', 1.1, hell=.62, abrieb=.35, dichte=.65)
K.lack('tor', 'PaintedWood009C', 1.1, tint=None, hell=.74, schmutz=.6, abrieb=.15, dichte=.42)   # Garagentor: meist weiß oder hellgrau
K.lack('rahmen', 'PaintedWood009C', 1.1, tint=None, hell=.80, schmutz=.5, abrieb=.2)
K.lack('rollo', 'PaintedWood009C', 1.1, tint=None, hell=.62, lamellen=.045, schmutz=.4, abrieb=0., dichte=.7)
K.farbton('pvc', (.82, .82, .80), rau=.38, schmutz=.5, var=.04, dichte=.7)
K.farbton('alu', (.56, .57, .57), rau=.35, schmutz=.5, var=.08, dichte=.7)
K.farbton('zink', (.33, .36, .38), rau=.42, schmutz=.5, var=.16)
K.farbton('dunkel', (.03, .03, .035), rau=.8, schmutz=0, var=.05, dichte=.25)    # was im Schatten hinter etwas liegt
K.farbton('stoff', (.92, .90, .84), rau=.85, tint='akzent', schmutz=.5, var=.12)
K.glas('glas')
K.eisen('eisen', rost=.2)

k = K._neu('blumen', None, 1.)             # Geranien: dunkles Laub, darin rote und rosa Blütenbüschel
bl = k.spanne(k.plus(k.rauschen(21, 2, .6, versatz=3.3), k.mal(k.rauschen(47, 2, versatz=8.8), .22)), .60, .66, 0, 1)
laub = k.mix(k.spanne(k.rauschen(24, 3, versatz=7.1), .3, .7), (.02, .075, .012), (.09, .24, .04))
rot = k.mix(k.spanne(k.rauschen(1.6, 2, versatz=1.9), .47, .53), (.78, .02, .025), (.86, .17, .34))
k.fertig(k.mix(bl, laub, rot), .7, k.relief(k.rauschen(26, 3, versatz=5.5), 1., .035))

k = K._neu('solar', None, .45)             # Solarzellen: fast schwarz, feines helles Raster
gx = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .157)), .5)), .465, .5, 0, 1)
gy = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, .157 * SIN)), .5)), .465, .5, 0, 1)
k.fertig(k.mix(k.math('MAXIMUM', gx, gy), (.010, .016, .04), (.16, .18, .21)), .14, None, glas=.7)


# ---------- Bausteine ----------
def bank(b, w, t, y=0., aus=.05, dick=.06, ueber=.06, mat='stein'):
    """Fensterbank: außen mit Tropfnase, innen geneigt bis an den Rahmen"""
    b.profil([(0, y - dick), (aus - .012, y - dick), (aus, y - dick + .015), (aus, y - .004), (0, y + .006)], -w / 2 - ueber, w / 2 + ueber, mat, enden=True)
    b.viereck((-w / 2, y + .006, 0), (w / 2, y + .006, 0), (w / 2, y + .03, -t), (-w / 2, y + .03, -t), mat)


def laden(b, x0, x1, y0, y1, z0=.03):
    """Ein Flügel eines Klappladens: Rahmen, Querfries, zwei Lamellenfelder"""
    d = .032
    b.quader(x0, y0, z0, x1, y1, z0 + d, 'lack', ohne='hv')
    r = .058
    for xa, xb in ((x0, x0 + r), (x1 - r, x1)):
        b.viereck((xa, y0, z0 + d), (xb, y0, z0 + d), (xb, y1, z0 + d), (xa, y1, z0 + d), 'lack')
    m = y0 + (y1 - y0) * .42
    for ya, yb in ((y0, y0 + r * 1.3), (m - r * .6, m + r * .6), (y1 - r, y1)):
        b.viereck((x0 + r, ya, z0 + d), (x1 - r, ya, z0 + d), (x1 - r, yb, z0 + d), (x0 + r, yb, z0 + d), 'lack')
    for ya, yb in ((y0 + r * 1.3, m - r * .6), (m + r * .6, y1 - r)):
        b.viereck((x0 + r, ya, z0 + d * .6), (x1 - r, ya, z0 + d * .6), (x1 - r, yb, z0 + d * .6), (x0 + r, yb, z0 + d * .6), 'lamellen')


def blumen(b, x0, x1, y, z, kasten=True):
    """Blumenkasten mit Geranien, die vorn überhängen"""
    if kasten:
        b.quader(x0, y, z - .09, x1, y + .15, z + .08, 'holz', ohne='ho')
    b.profil([(z + .06, y + .0), (z + .16, y + .05), (z + .19, y + .22), (z + .10, y + .37), (z - .05, y + .40), (z - .11, y + .25)], x0 - .04, x1 + .04, 'blumen', enden=True)


def rollladen(b, w, h, t, anteil):
    """Vorbaurollladen: Kasten oben in der Laibung, Führungsschienen, Panzer zu `anteil` herabgelassen"""
    kh = .165
    b.quader(-w / 2, h - kh, -t, w / 2, h, -.03, 'pvc', ohne='hlro')
    for x0, x1, o in ((-w / 2, -w / 2 + .04, 'houl'), (w / 2 - .04, w / 2, 'hour')):
        b.quader(x0, .02, -t, x1, h - kh, -t + .045, 'pvc', ohne=o)
    if anteil > 0:
        yu, z = (h - kh) * (1 - anteil) + .02, -t + .03
        b.viereck((-w / 2 + .04, yu, z), (w / 2 - .04, yu, z), (w / 2 - .04, h - kh, z), (-w / 2 + .04, h - kh, z), 'rollo')
        b.quader(-w / 2 + .04, yu - .03, z - .012, w / 2 - .04, yu, z + .008, 'pvc', ohne='hlro')


def tfenster(b, L, t, rb=.07):
    """Gründerzeitfenster mit Kämpfer: zwei Flügel unten, geteiltes Oberlicht"""
    xs, ys = [p[0] for p in L], [p[1] for p in L]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    b.fenster(L, t, 'rahmen', 'glas', nx=1, ny=1, rb=rb)
    yk, z = y0 + (y1 - y0) * .68, -t
    b.quader(x0 + rb, yk - .045, z - .03, x1 - rb, yk + .045, z + .02, 'rahmen', ohne='hlr')          # Kämpfer, steht etwas vor
    b.quader(-.045, y0 + rb, z - .03, .045, yk - .045, z + .008, 'rahmen', ohne='hou')                # Stulp der beiden Flügel
    b.quader(-.018, yk + .045, z - .03, .018, y1 - rb, z - .008, 'rahmen', ohne='hou')                # Sprosse im Oberlicht


def schraeg(u, v, h=0.):
    """Punkt auf der Dachfläche: u an der Traufe entlang, v die Schräge hinauf, h senkrecht über der Fläche"""
    return (u, v * SIN + h * COS, -v * COS + h * SIN)


def platte(b, u0, v0, u1, v1, h, mat):
    b.viereck(schraeg(u0, v0, h), schraeg(u1, v0, h), schraeg(u1, v1, h), schraeg(u0, v1, h), mat)


def kranz(b, u0, v0, u1, v1, h0, h1, mat):
    """Die vier Seiten eines flachen Kastens auf der Dachfläche"""
    b.viereck(schraeg(u0, v0, h0), schraeg(u1, v0, h0), schraeg(u1, v0, h1), schraeg(u0, v0, h1), mat)
    b.viereck(schraeg(u1, v1, h0), schraeg(u0, v1, h0), schraeg(u0, v1, h1), schraeg(u1, v1, h1), mat)
    b.viereck(schraeg(u1, v0, h0), schraeg(u1, v1, h0), schraeg(u1, v1, h1), schraeg(u1, v0, h1), mat)
    b.viereck(schraeg(u0, v1, h0), schraeg(u0, v0, h0), schraeg(u0, v0, h1), schraeg(u0, v1, h1), mat)


# ---------- Obergeschoss, Familie Dorf: Sprossenfenster mit Klappläden ----------
W, H, T = 1.0, 1.28, .13
L = bogen('gerade', -W / 2, W / 2, 0, H)
LW = W / 2 + .01                           # Breite eines Ladenflügels


def dorffenster(name, gewicht, links, rechts, **meta):
    b = K.teil(name, 'og', loch=L, sitz=.92, gewicht=gewicht, **meta)
    b.laibung(L, T, 'putzw')
    bank(b, W, T)
    if links == 'zu' and rechts == 'zu':
        laden(b, -W / 2 + .004, -.003, .012, H - .008, z0=-.07)
        laden(b, .003, W / 2 - .004, .012, H - .008, z0=-.07)
    else:
        b.fenster(L, T, 'rahmen', 'glas', nx=2, ny=3, rb=.07, sb=.026)
        if links == 'auf':
            laden(b, -W / 2 - LW - .015, -W / 2 - .015, .0, H)
        elif links == 'zu':
            laden(b, -W / 2 + .004, -.003, .012, H - .008, z0=-.07)
        if rechts == 'auf':
            laden(b, W / 2 + .015, W / 2 + LW + .015, .0, H)
    return b


dorffenster('og_dorf_a', 6, 'auf', 'auf', familie='dorf', bis=3)
dorffenster('og_dorf_zu', 1.1, 'zu', 'zu', familie='dorf', bis=3)
dorffenster('og_dorf_halb', .9, 'zu', 'auf', familie='dorf', bis=3)

# ---------- Familie Fasche: dasselbe Fenster ohne Läden, mit weißem Putzband ringsum ----------
FAS = [(.105, 0), (.105, .009), (0, .009), (0, -T)]
b = K.teil('og_fasche_a', 'og', loch=L, sitz=.92, gewicht=6, familie='fasche', bis=3)
b.zug(FAS, L, 'fasche')
bank(b, W, T, ueber=.105)
b.fenster(L, T, 'rahmen', 'glas', nx=2, ny=3, rb=.07, sb=.026)

# ---------- Familie Neu: Kunststofffenster ohne Sprossen, Rollladenkasten, Blechbank ----------
WN, HN, TN = 1.26, 1.30, .17
LN = bogen('gerade', -WN / 2, WN / 2, 0, HN)
for name, gewicht, anteil in (('og_neu_a', 4, .0), ('og_neu_halb', 2.2, .42), ('og_neu_zu', 1, 1.)):
    b = K.teil(name, 'og', loch=LN, sitz=.90, gewicht=gewicht, familie='neu', ab=2, bis=6)
    b.laibung(LN, TN, 'putzw')
    bank(b, WN, TN, aus=.04, dick=.032, ueber=.03, mat='alu')
    if anteil < 1:
        b.fenster(LN, TN, 'pvc', 'glas', nx=2, ny=1, rb=.085)
    rollladen(b, WN, HN, TN, anteil)

# ---------- Familie Gründerzeit: hohes Fenster mit Stuckrahmen, Bank auf Konsolen, Brüstungsfeld, Verdachung ----------
GEW = [(.15, 0), (.15, .04), (.05, .04), (.022, .016), (0, .016), (0, -.16)]


def gruender(name, h, giebel, **meta):
    w = 1.02
    Lg = bogen('gerade', -w / 2, w / 2, 0, h)
    b = K.teil(name, 'og', loch=Lg, sitz=.66, **meta)
    b.zug(GEW, Lg, 'stuck')
    bank(b, w, .16, aus=.11, dick=.09, ueber=.20, mat='stuck')
    for s in (-1, 1):                      # Konsolen unter der Bank
        x = s * (w / 2 + .06)
        b.quader(x - .055, -.27, 0, x + .055, -.09, .08, 'stuck', ohne='ho')
    b.quader(-w / 2 + .10, -.50, 0, w / 2 - .10, -.15, .02, 'stuck', ohne='h')                         # Brüstungsfeld
    tfenster(b, Lg, .16)
    hw, y = w / 2 + .23, h + .15
    if not giebel:                         # Fries und Gesims auf zwei kleinen Konsolen
        b.profil([(0, y), (.036, y), (.036, y + .04), (.10, y + .075), (.15, y + .085), (.15, y + .11), (0, y + .12)], -hw, hw, 'stuck', enden=True)
        for s in (-1, 1):
            x = s * (hw - .075)
            b.quader(x - .04, y - .12, .04, x + .04, y + .04, .095, 'stuck', ohne='ho')
    else:                                  # flaches Dreieck auf einem schmalen Gesims
        b.profil([(0, y), (.06, y), (.13, y + .03), (.13, y + .05), (0, y + .05)], -hw, hw, 'stuck', enden=True)
        yg, st, d = y + .05, .16, .055
        b.flaeche([(-hw + .04, yg, .035), (hw - .04, yg, .035), (0, yg + st - d, .035)], 'stuck')
        for s in (-1, 1):
            A, B, C, D = (s * hw, yg), (0, yg + st - d), (0, yg + st), (s * hw, yg + d)
            q = [(A[0], A[1], .13), (B[0], B[1], .13), (C[0], C[1], .13), (D[0], D[1], .13)]
            b.flaeche(q if s < 0 else q[::-1], 'stuck')                                                  # Stirn der Schräge
            o = [(D[0], D[1], .13), (C[0], C[1], .13), (C[0], C[1], 0), (D[0], D[1], 0)]
            b.flaeche(o if s < 0 else o[::-1], 'stuck')                                                  # Oberseite
            u = [(B[0], B[1], .13), (A[0], A[1], .13), (A[0], A[1], .035), (B[0], B[1], .035)]
            b.flaeche(u if s < 0 else u[::-1], 'stuck')                                                  # Unterseite
    return b


gruender('og_gr_a', 1.56, False, gewicht=4, familie='gruender', ab=3)
gruender('og_gr_giebel', 1.47, True, gewicht=2.2, familie='gruender2', ab=3)

# ---------- Balkonachse: Fenstertür, Betonplatte, Stabgeländer mit Blumenkasten ----------
WT, HT = .92, 2.10
LT = bogen('gerade', -WT / 2, WT / 2, 0, HT)
b = K.teil('og_balkon', 'og', loch=LT, sitz=.08, gewicht=1, balkon=1)
b.laibung(LT, .17, 'putzw')
b.fenster(LT, .17, 'pvc', 'glas', nx=1, ny=1, rb=.085)
BX, BZ, BO = 1.0, .95, -.035               # halbe Breite, Tiefe, Oberkante der Platte
b.profil([(0, BO - .15), (BZ - .02, BO - .15), (BZ, BO - .13), (BZ, BO - .012), (BZ - .012, BO), (0, BO)], -BX, BX, 'beton', enden=True)
GH, GZ = BO + .95, BZ - .045               # Handlauf, Ebene der vorderen Stäbe
b.quader(-BX + .02, GH - .04, GZ - .025, BX - .02, GH, GZ + .025, 'eisen')
b.quader(-BX + .02, BO + .08, GZ - .012, BX - .02, BO + .11, GZ + .012, 'eisen', ohne='lr')
for s in (-1, 1):
    x = s * (BX - .045)
    b.quader(x - .025, GH - .04, .0, x + .025, GH, GZ - .025, 'eisen', ohne='hv')
    b.quader(x - .012, BO + .08, .0, x + .012, BO + .11, GZ - .012, 'eisen', ohne='hv')
    b.quader(x - .02, BO, GZ - .02, x + .02, GH - .04, GZ + .02, 'eisen', ohne='ou')                    # Eckpfosten
    for i in range(1, 6):                  # seitliche Flachstäbe
        z = i * (GZ - .02) / 6
        q = [(x, BO + .11, z - .016), (x, BO + .11, z + .016), (x, GH - .04, z + .016), (x, GH - .04, z - .016)]
        b.flaeche(q[::-1], 'eisen')
        b.flaeche(q, 'eisen')
for i in range(1, 13):                     # vordere Flachstäbe
    x = -BX + .045 + i * (2 * BX - .09) / 13
    q = [(x - .016, BO + .11, GZ), (x + .016, BO + .11, GZ), (x + .016, GH - .04, GZ), (x - .016, GH - .04, GZ)]
    b.flaeche(q, 'eisen')
    b.flaeche(q[::-1], 'eisen')
blumen(b, -.62, .50, GH - .30, GZ + .11)

# ---------- Erdgeschoss ----------
WE, HE = 1.10, 1.30                        # Fenster für alle Lagen: zwei Flügel, weißes Putzband, Steinbank
LE = bogen('gerade', -WE / 2, WE / 2, 0, HE)
b = K.teil('eg_fenster', 'eg', art='fenster', loch=LE, sitz=1.0, gewicht=6)
b.zug(FAS, LE, 'fasche')
bank(b, WE, T, ueber=.105)
b.fenster(LE, T, 'rahmen', 'glas', nx=2, ny=2, rb=.07, sb=.026)

WD, HD = 1.0, 2.10                         # Haustür mit Glasstreifen, Stufe und kleinem Ziegelvordach auf Holzstreben
LD = bogen('gerade', -WD / 2, WD / 2, 0, HD)
b = K.teil('eg_tuer', 'eg', art='tuer', loch=LD, sitz=.16, gewicht=2, boden=1, bis=4)
b.laibung(LD, .20, 'putzw', unten=False)
b.zug([(0, -.14), (-.06, -.14), (-.06, -.18)], LD[1:] + LD[:1], 'rahmen', zu=False)
b.scheibe(LD, -.18, 'tuer')
b.quader(-WD / 2 + .15, .22, -.18, .06, .95, -.168, 'tuer', ohne='h')                                  # Füllungen
b.quader(-WD / 2 + .15, 1.08, -.18, .06, HD - .2, -.168, 'tuer', ohne='h')
b.quader(.16, .22, -.18, .30, HD - .2, -.172, 'glas', ohne='hlrou')                                    # Lichtstreifen
b.quader(.36, .98, -.18, .385, 1.12, -.12, 'eisen', ohne='h')                                         # Griff
b.viereck((-WD / 2, .003, 0), (WD / 2, .003, 0), (WD / 2, .003, -.18), (-WD / 2, .003, -.18), 'stein')
b.quader(-WD / 2 - .28, -.16, 0, WD / 2 + .28, 0, .34, 'stein', ohne='hu')
VX, VZ, VY0, VY1, VD = .84, .80, 2.50, 2.19, .10   # Vordach: halbe Breite, Tiefe, Oberkante an der Wand und vorn, Dicke
b.viereck((-VX, VY1, VZ), (VX, VY1, VZ), (VX, VY0, 0), (-VX, VY0, 0), 'dachz')
b.viereck((VX, VY1 - VD, VZ), (-VX, VY1 - VD, VZ), (-VX, VY0 - VD, 0), (VX, VY0 - VD, 0), 'holz')
b.viereck((-VX, VY1 - VD, VZ), (VX, VY1 - VD, VZ), (VX, VY1, VZ), (-VX, VY1, VZ), 'holz')
for s in (-1, 1):
    q = [(s * VX, VY1 - VD, VZ), (s * VX, VY0 - VD, 0), (s * VX, VY0, 0), (s * VX, VY1, VZ)]
    b.flaeche(q if s > 0 else q[::-1], 'holz')
    x = s * (VX - .12)                     # Strebe von der Wand schräg hinauf zum Vordach
    ya, zb, d, e = 1.82, VZ - .14, .028, .033
    yb = VY1 - VD + .14 * (VY0 - VY1) / VZ
    for dx in (-d, d):
        q = [(x + dx, ya - e, 0), (x + dx, yb - 2 * e, zb), (x + dx, yb, zb), (x + dx, ya + e, 0)]
        b.flaeche(q if dx < 0 else q[::-1], 'holz')
    b.viereck((x - d, ya - e, 0), (x + d, ya - e, 0), (x + d, yb - 2 * e, zb), (x - d, yb - 2 * e, zb), 'holz')
    b.viereck((x - d, yb - 2 * e, zb), (x + d, yb - 2 * e, zb), (x + d, yb, zb), (x - d, yb, zb), 'holz')

WA, HA = 1.26, 2.38                        # Gründerzeitportal: zweiflügelige Füllungstür, Oberlicht, Stuckrahmen
LA = bogen('gerade', -WA / 2, WA / 2, 0, HA)
b = K.teil('eg_tuer_alt', 'eg', art='tuer', loch=LA, sitz=.12, gewicht=1, boden=1, ab=3)
b.zug([(.14, 0), (.14, .045), (.045, .045), (.02, .016), (0, .016), (0, -.22)], LA[1:] + LA[:1], 'stuck', zu=False)
YK = 1.92
b.scheibe(bogen('gerade', -WA / 2, WA / 2, 0, YK), -.20, 'tuer')
b.scheibe(bogen('gerade', -WA / 2, WA / 2, YK, HA), -.21, 'glas')
b.quader(-WA / 2, YK - .05, -.20, WA / 2, YK + .05, -.15, 'tuer', ohne='hlr')                          # Kämpfer
b.quader(-.03, 0, -.20, .03, YK - .05, -.175, 'tuer', ohne='hou')                                      # Schlagleiste
for x0, x1 in ((-WA / 2 + .09, -.10), (.10, WA / 2 - .09)):
    b.quader(x0, .16, -.20, x1, .78, -.182, 'tuer', ohne='h')
    b.quader(x0, .92, -.20, x1, YK - .16, -.182, 'tuer', ohne='h')
for x in (-.21, 0, .21):                   # Sprossen im Oberlicht
    b.quader(x - .014, YK + .05, -.21, x + .014, HA, -.195, 'tuer', ohne='hou')
b.quader(.05, .98, -.20, .075, 1.10, -.13, 'eisen', ohne='h')
b.viereck((-WA / 2, .003, 0), (WA / 2, .003, 0), (WA / 2, .003, -.20), (-WA / 2, .003, -.20), 'stein')
b.quader(-WA / 2 - .30, -.12, 0, WA / 2 + .30, 0, .36, 'stein', ohne='hu')
b.quader(-.07, HA - .01, .03, .07, HA + .15, .085, 'stuck', ohne='h')                                  # Schlussstein

WS, HS = 2.00, 2.40                        # Laden: Schaufenster über Steinsockel, Glastür; einmal mit Schriftband, einmal mit Markise


def ladenfront(name, gewicht, markise):
    LS = bogen('gerade', -WS / 2, WS / 2, 0, HS)
    b = K.teil(name, 'eg', art='laden', loch=LS, sitz=.12, gewicht=gewicht, boden=1, breit=1)
    b.laibung(LS, .16, 'putzw', unten=False)
    YS, YB, XT = .42, 2.24 if markise else 1.98, .16   # Sockelhöhe, Oberkante Glas, linke Kante der Tür
    b.quader(-WS / 2, 0, -.16, XT, YS, -.10, 'stein', ohne='hlru')
    b.scheibe([(-WS / 2, YS), (XT, YS), (XT, YB), (-WS / 2, YB)], -.135, 'glas')
    b.scheibe([(XT, .0), (WS / 2, .0), (WS / 2, YB), (XT, YB)], -.135, 'glas')
    for x0, x1 in ((-WS / 2, -WS / 2 + .05), (XT - .03, XT + .03), (WS / 2 - .05, WS / 2), (-.44, -.40)):
        b.quader(x0, 0 if x0 >= XT - .03 else YS, -.135, x1, YB, -.095, 'alu', ohne='hou')
    b.quader(-WS / 2 + .05, YS, -.135, XT - .03, YS + .045, -.095, 'alu', ohne='hlr')
    b.quader(XT + .03, .0, -.135, WS / 2 - .05, .09, -.10, 'alu', ohne='hlr')                         # Türblatt: Rahmen unten und oben
    b.quader(XT + .03, YB - .06, -.135, WS / 2 - .05, YB, -.10, 'alu', ohne='hlr')
    b.quader(XT + .07, .95, -.135, XT + .095, 1.25, -.07, 'eisen', ohne='h')
    b.viereck((XT, .003, 0), (WS / 2, .003, 0), (WS / 2, .003, -.135), (XT, .003, -.135), 'stein')
    b.quader(XT - .1, -.12, 0, WS / 2 + .1, 0, .30, 'stein', ohne='hu')
    if not markise:                        # Schriftband in der Akzentfarbe mit hellem Schriftfeld
        b.quader(-WS / 2 - .05, YB, -.16, WS / 2 + .05, HS + .04, .04, 'lack', ohne='h')
        b.quader(-.64, YB + .13, .04, .64, YB + .33, .048, 'rahmen', ohne='h')
    else:                                  # Kassette oben, schräges Tuch mit Volant
        b.quader(-WS / 2, YB, -.16, WS / 2, HS, -.02, 'alu', ohne='hlro')
        MX, MZ, MY0, MY1 = WS / 2 + .06, 1.0, HS - .02, HS - .29
        b.quader(-MX, MY0 - .09, 0, MX, MY0 + .03, .10, 'alu', ohne='h')
        for o in (1, -1):
            q = [(-MX, MY1, MZ), (MX, MY1, MZ), (MX, MY0 - .03, .10), (-MX, MY0 - .03, .10)]
            b.flaeche(q[::o], 'stoff')
            q = [(-MX, MY1 - .16, MZ), (MX, MY1 - .16, MZ), (MX, MY1, MZ), (-MX, MY1, MZ)]
            b.flaeche(q[::o], 'stoff')
        for x in (-MX + .015, MX - .015):  # Gelenkarme
            b.quader(x - .012, MY1 - .012, .10, x + .012, MY1 + .012, MZ, 'alu', ohne='hv')
    return b


ladenfront('eg_laden', .8, False)
ladenfront('eg_laden_m', .5, True)

WG, HG = 2.14, 2.06                        # Garage: Schwingtor aus vier Feldern
LG = bogen('gerade', -WG / 2, WG / 2, 0, HG)
b = K.teil('eg_garage', 'eg', art='tor', loch=LG, sitz=.03, gewicht=.4, boden=1, breit=1, bis=3)
b.laibung(LG, .14, 'putzw', unten=False)
b.scheibe(LG, -.14, 'dunkel')
for i in range(4):
    y0, y1 = .012 + i * HG / 4, (i + 1) * HG / 4 - .012
    b.quader(-WG / 2 + .025, y0, -.14, WG / 2 - .025, y1, -.118, 'tor', ohne='h')
b.quader(-.09, .78, -.118, .09, .81, -.085, 'eisen', ohne='h')

# ---------- Bänder ----------
def gesims(b, w):
    """Gesimskasten unter dem Dachrand: Kehle, Unterseite, Stirnbrett; Oberkante knapp unter der Dachfläche"""
    yr = .04 - UEBER * TAN                 # Höhe der Dachkante
    b.profil([(0, yr - .185), (.03, yr - .185), (.05, yr - .165), (.05, yr - .135), (.17, yr - .065), (UEBER - .025, yr - .05), (UEBER - .025, yr + .01), (0, yr + .01)], 0, w, 'fasche')
    return yr


b = K.teil('sims', 'sims', breite=1.5)
gesims(b, 1.5)
b = K.teil('sims_rinne', 'sims', breite=1.5, traufe=1)   # derselbe Kasten mit vorgehängter Zinkrinne: nur für Traufseiten (siehe wunsch.md), bis dahin unbenutzt
yr = gesims(b, 1.5)
z0, yo = UEBER - .022, yr + .012
b.profil([(z0, yo), (z0 + .012, yo - .055), (z0 + .045, yo - .09), (z0 + .09, yo - .09), (z0 + .125, yo - .055), (z0 + .135, yo)], 0, 1.5, 'zink')
b.profil([(z0 + .135, yo), (z0 + .12, yo - .05), (z0 + .09, yo - .075), (z0 + .045, yo - .075), (z0 + .02, yo - .05), (z0 + .012, yo)], 0, 1.5, 'zink')

b = K.teil('sockel', 'sockel', breite=2.0, boden=1)      # grau gestrichener Putzsockel
b.profil([(0, 0), (.035, 0), (.035, .43), (.018, .46), (0, .46)], 0, 2.0, 'sockel')

b = K.teil('band', 'band', breite=2.0)                   # Gurtgesims über dem Erdgeschoss
b.profil([(0, -.085), (.03, -.085), (.05, -.06), (.05, .0), (.08, .03), (.08, .055), (0, .085)], 0, 2.0, 'fasche')

# ---------- Dach ----------
b = K.teil('dach_kamin', 'dach', art='kamin', gewicht=3, nur='schraeg')       # Klinkerkamin mit Betonplatte
b.quader(-.25, -.7, -.25, .25, 1.35, .25, 'klinker', ohne='uo')
b.quader(-.31, 1.35, -.31, .31, 1.43, .31, 'beton')
b.quader(-.15, 1.43, -.15, .15, 1.50, .15, 'klinker', ohne='u')

b = K.teil('dach_kamin_b', 'dach', art='kamin', gewicht=1.2, nur='schraeg')   # mit Zinkblech verkleideter Kamin, Edelstahlrohr mit Haube
b.quader(-.22, -.7, -.22, .22, 1.0, .22, 'zink', ohne='u')
b.dreh([(.085, 1.0), (.085, 1.45), (.15, 1.47), (.15, 1.50), (.0, 1.58)], 0, 0, 6, 'alu')

b = K.teil('dach_gaube', 'dach', art='gaube', gewicht=1, neigung=NEIG)   # Schleppgaube: Ursprung auf der Dachfläche, Front knapp davor, der Körper läuft ins Dach
GW, ZF, GT = 1.34, .30, math.tan(math.radians(17))
YR = -TAN * ZF                             # Dachfläche an der Front
YT = YR + 1.22                             # Traufe der Gaube
ZB = -(YT + GT * ZF) / (TAN - GT)          # dort läuft das Schleppdach ins Hauptdach
YB = -TAN * ZB
FW, FH, FY = .86, .88, YR + .20            # Fenster in der Front
LF = [(-FW / 2, FY), (FW / 2, FY), (FW / 2, FY + FH), (-FW / 2, FY + FH)]
for x0, x1, y0, y1 in ((-GW / 2, -FW / 2, YR - .12, YT), (FW / 2, GW / 2, YR - .12, YT), (-FW / 2, FW / 2, YR - .12, FY), (-FW / 2, FW / 2, FY + FH, YT)):
    b.viereck((x0, y0, ZF), (x1, y0, ZF), (x1, y1, ZF), (x0, y1, ZF), 'putzw')
b.zug([(0, ZF), (0, ZF - .07)], LF, 'putzw')
b.fenster(LF, -(ZF - .07), 'rahmen', 'glas', nx=2, ny=2, rb=.06, sb=.024)
b.profil([(ZF, FY - .035), (ZF + .035, FY - .035), (ZF + .035, FY - .004), (ZF, FY + .004)], -FW / 2 - .04, FW / 2 + .04, 'zink', enden=True)
for s in (-1, 1):                          # Wangen, reichen etwas unter die Dachfläche (für flachere Dächer)
    x = s * GW / 2
    q = [(x, YR - .12, ZF), (x, YB - .6, ZB), (x, YB, ZB), (x, YT, ZF)]
    b.flaeche(q if s > 0 else q[::-1], 'putzw')
DX, DZ = GW / 2 + .09, ZF + .14            # Schleppdach mit Überstand, Stirnbrett und Untersicht
Y0 = YT + .03 - .14 * GT
b.viereck((-DX, Y0, DZ), (DX, Y0, DZ), (DX, YB + .04, ZB - .04), (-DX, YB + .04, ZB - .04), 'dachz')
b.viereck((-DX, Y0 - .06, DZ), (DX, Y0 - .06, DZ), (DX, Y0, DZ), (-DX, Y0, DZ), 'zink')
b.viereck((DX, Y0 - .06, DZ), (-DX, Y0 - .06, DZ), (-DX, YT - .03, ZF), (DX, YT - .03, ZF), 'fasche')
for s in (-1, 1):
    q = [(s * DX, Y0 - .06, DZ), (s * DX, YB - .02, ZB - .04), (s * DX, YB + .04, ZB - .04), (s * DX, Y0, DZ)]
    b.flaeche(q if s > 0 else q[::-1], 'zink')

b = K.teil('dach_fenster', 'dach', art='liegend', gewicht=1.2, neigung=NEIG, nur='schraeg')   # Dachflächenfenster
platte(b, -.33, -.52, .33, .52, .045, 'glas')
for u0, v0, u1, v1 in ((-.39, -.59, .39, -.52), (-.39, .52, .39, .59), (-.39, -.52, -.33, .52), (.33, -.52, .39, .52)):
    platte(b, u0, v0, u1, v1, .07, 'zink')
kranz(b, -.39, -.59, .39, .59, -.03, .07, 'zink')
platte(b, -.47, -.72, .47, -.59, .012, 'zink')                                 # Blechschürze unter dem Fenster

b = K.teil('dach_solar', 'dach', art='liegend', gewicht=.6, neigung=NEIG, bis=3, nur='schraeg')   # drei Solarmodule nebeneinander
for i in range(3):
    platte(b, -1.55 + i * 1.04, -.83, -1.55 + i * 1.04 + 1.02, .83, .11, 'solar')
kranz(b, -1.55, -.83, 1.55, .83, .03, .11, 'alu')

# ---------- Anbauten ----------
b = K.teil('anbau_schuessel', 'anbau', hoehe=1.95, anteil=.03, geschosse='og')   # Satellitenschüssel am Wandhalter, schräg nach Süden gerichtet
az, el, r, c = math.radians(32), math.radians(24), .34, (.0, .05, .36)
d = (math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el))
e1 = (math.cos(az), 0, -math.sin(az))
e2 = (d[1] * e1[2] - d[2] * e1[1], d[2] * e1[0] - d[0] * e1[2], d[0] * e1[1] - d[1] * e1[0])
rand = [tuple(c[j] + r * (math.cos(t) * e1[j] + math.sin(t) * e2[j] * 1.08) for j in range(3)) for t in [i * math.pi / 4 for i in range(8)]]
mitte = tuple(c[j] - .07 * d[j] for j in range(3))
for i in range(8):
    p, q = rand[i], rand[(i + 1) % 8]
    b.flaeche([mitte, p, q], 'pvc')
    b.flaeche([mitte, q, p], 'alu')
b.quader(-.02, -.10, 0, .02, -.06, .30, 'alu', ohne='h')
b.quader(-.02, -.10, .26, .02, .05, .30, 'alu', ohne='uo')
f = tuple(c[j] + .30 * d[j] - (.26 if j == 1 else 0) for j in range(3))             # Empfangskopf vor dem unteren Rand
b.quader(f[0] - .03, f[1] - .03, f[2] - .03, f[0] + .03, f[1] + .05, f[2] + .03, 'eisen')
u = rand[6]
arm = [(u[0] - .012, u[1], u[2]), (u[0] + .012, u[1], u[2]), (f[0] + .012, f[1], f[2]), (f[0] - .012, f[1], f[2])]
b.flaeche(arm, 'alu')
b.flaeche(arm[::-1], 'alu')

b = K.teil('anbau_lampe', 'anbau', hoehe=2.15, anteil=.06)                         # schlichte Außenleuchte
b.quader(-.05, -.02, 0, .05, .16, .025, 'eisen', ohne='h')
b.quader(-.045, -.10, .025, .045, .10, .12, 'glas', ohne='ho')
b.quader(-.06, .10, 0, .06, .125, .14, 'eisen', ohne='h')

b = K.teil('anbau_blumen', 'anbau', platz='fenster', hoehe=.012, anteil=.13, geschosse='og')   # Geranienkasten auf der Fensterbank
blumen(b, -.44, .44, 0., .0)

b = K.teil('anbau_fallrohr', 'anbau', platz='rand', dehnen=1, anteil=.45, traufe=1)          # Regenfallrohr aus Zink, unten ein dickeres Standrohr; wird auf die Wandhöhe gedehnt
b.dreh([(.062, 0), (.062, .38), (.048, .39), (.048, 3.0)], 0, .085, 6, 'zink')
for y in (.9, 2.2):
    b.quader(-.058, y, 0, .058, y + .012, .14, 'zink', ohne='h')


# ---------- Kachelbare Flächen ----------
def baenderputz(schluessel, tex, breite, n=1024, hell=.80, baender=4, nut=.034, fase=.012, tief=.014):
    """Wandputz mit waagrechten Nuten: das gebänderte Erdgeschoss der Gründerzeit. Entsteht aus dem Putzfoto, damit er zur übrigen Wand passt"""
    lin = von_srgb(lade(K._tex(tex, 'color'), n)[:, :, :3])
    lin = lin / np.maximum(lin.reshape(-1, 3).mean(0), .02) * hell
    t = (np.arange(n) + .5) / n * baender % 1                     # Zeile 0 ist unten
    e = np.minimum(t, 1 - t) * breite / baender                   # Abstand von der Mitte der Nut in Metern
    h = np.clip((e - nut / 2) / fase, 0, 1)                       # 0 in der Nut, 1 auf dem Band
    oben = (t < .5) & (h < 1)                                     # der obere Teil der Nut liegt im Schatten des Bandes darüber
    f = (.52 + .48 * h) * np.where(oben, .78 + .22 * h, 1.)
    c = nach_srgb(lin * f[:, None, None])
    name = '%s_%s' % (K.name, schluessel)
    schreibe(os.path.join(K.aus, name + '_c.webp'), c, 88)
    schreibe(os.path.join(K.aus, name + '_c_k.webp'), halb(c), 86)
    nm = lade(K._tex(tex, 'normal'), n, True)[:, :, :3] * 2 - 1
    dh = np.gradient(h * tief, breite / n)                        # Steigung der Oberfläche nach oben
    nm[:, :, 1] -= dh[:, None] * .9
    nm /= np.linalg.norm(nm, axis=2, keepdims=True)
    schreibe(os.path.join(K.aus, name + '_n.webp'), halb(nm * .5 + .5), 92)
    K.kacheln[schluessel] = {'c': name + '_c.webp', 'c_k': name + '_c_k.webp', 'breite': breite, 'n': name + '_n.webp'}


K.kachel('wand', 'white_stucco_02', 1.8, hell=.82)        # feiner Kratzputz, farblos: die Hausfarbe kommt von der Seite
baenderputz('baender', 'white_stucco_02', 1.8)
K.kachel('dach', 'clay_roof_tiles_03', 1.8, orm=True)      # rote Falzziegel mit dunklen Fugen

# ---------- Regeln ----------
WETTER = {'abplatzen': 0, 'feucht': .2, 'algen': .15, 'flecken': .22, 'laufspuren': .3}   # laufspuren: Wunsch an die Laufzeit, siehe wunsch.md
K.regeln = {
    'feld': [2.25, 2.85], 'geschoss': 3.1, 'erdgeschoss': 3.3, 'rand': .7,
    'wand': {'kachel': 'wand', 'gewicht': 1, **WETTER},
    'waende': [{'name': 'gruender', 'kachel': 'wand', **WETTER, 'familien': ['gruender', 'gruender2'], 'eg': 'baender', 'egAnteil': .9, 'gewicht': 5},   # Gründerzeithäuser stehen meist auf gebändertem Erdgeschoss
               {'name': 'baender', 'kachel': 'baender', 'nur': 'eg', **WETTER}],
    'farben': {'wand': ['#efe9d9', '#f1eee6', '#e9e4d4', '#e6dcc4', '#dfd6b8', '#d2d0c6', '#ece6d6', '#e4e0d4', '#e8e0c8', '#dcd8cc',      # Weiß, Creme, Hellgrau: gut die Hälfte der Häuser
                        '#eadcae', '#e3cb8e', '#dcbc86', '#e8caa6', '#ddb298', '#cfd7c6', '#c6d1d8', '#d8ac94', '#ecdca0'],
               'akzent': ['#3b6247', '#75492c', '#863a30', '#5f7180', '#4a514b', '#94703f', '#33574f']},
    'dach': {'form': 'sattel', 'neigung': NEIG, 'ueberstand': UEBER, 'ortgang': .15, 'kachel': 'dach', 'farbe': '#ffffff', 'farben': ['#ffffff', '#e9d2c4', '#c9a898', '#8d8a8c'], 'formen': [['sattel', 4], ['walm', 1]], 'kamine': 1.3,
             'gauben': {'anteil': .45, 'abstand': 3.4, 'hoch': .3}},
    'haus': {'breite': [9, 17], 'traufsprung': 1.3},
    'balkon': .28, 'balkonGeschosse': [1, 2, 3], 'edel': 0, 'band': .3, 'baender': 'eg', 'dg': 0, 'krone': 0, 'symmetrie': .55,
    'tueren': {'abstand': 13, 'mitte': .35, 'wand': 2.6},
    'hof': {'fenster': .7}, 'brandwand': {'farbe': '#c2beb4'},
}

# Übersicht: so viel Fläche bringt jedes Teil in den Atlas (nach Wichtung der Materialien)
gew = {m['i']: m.get('dichte', 1.) ** 2 for m in K.mats.values()}
for t in K.teile:
    fl = [0., 0.]
    for idx, mi, _ in t.f:
        p = np.array([t.v[i] for i in idx])
        ar = .5 * np.linalg.norm(sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1)))
        fl[0] += ar
        fl[1] += ar * gew[mi]
    print('Fläche %-16s %5.2f m2, gewichtet %5.2f' % (t.name, fl[0], fl[1]))

K.fertig()
if len(a) > 2:
    eg = ['eg_fenster', 'eg_tuer', 'eg_fenster', 'eg_laden', 'eg_tuer_alt', 'eg_garage', 'eg_laden_m']
    K.vorschau(a[2], reihen=[eg, ['og_dorf_a', 'og_dorf_halb', 'og_fasche_a', 'og_balkon', 'og_gr_a', 'og_neu_a', 'og_neu_halb'], ['og_dorf_zu', 'og_dorf_a', 'og_fasche_a', 'og_balkon', 'og_gr_giebel', 'og_neu_zu', 'og_neu_a']],
               wand=(.80, .72, .45), akzent=(.05, .12, .07), feld=2.9)
