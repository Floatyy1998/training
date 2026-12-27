# Bausatz Alpen: unten weißer Rauputz oder Bruchstein, oben dunkles, sonnenverbranntes Holz (stehende Schalung in Tirol und Bayern,
# liegende Balken im Berner Oberland und in Savoyen), Steinhäuser der hohen Täler, lange Holzbalkone mit Geranien, kleine Fenster mit Läden,
# gemalte Fensterrahmen, Steinsockel, Holzstöße an der Wand, weit überstehende flache Satteldächer mit Schneefang und Schwersteinen.
# Die Wand selbst (Putz, Holz, Stein) kommt als Wandart von der Seite; der Bausatz liefert, was in und an ihr sitzt.
# Aufruf: blender -b --factory-startup -P alpen.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
import bpy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rampe import Bausatz, argumente, bogen

a = argumente()
K = Bausatz('alpen', a[0], a[1])
GH, EH, BW = 2.75, 2.85, 2.9   # Geschoss, Erdgeschoss, Feldbreite der Vorschau
NEIGUNG = 22                            # Dachneigung: Schneefang und Schwersteine liegen in dieser Schräge


# ---------- eigene Materialien ----------
def quer(name, tex, breite, hell=None, farbe=None, schmutz=.5, var=.1, streifen=.2, kante=.006, relief=1., dichte=1., zahn=0., moos=0., achse='x'):
    """Holz mit liegender Faser (Balken, Bretter, Handläufe): das Foto wird so aufgelegt, dass seine Fasern an der Wand entlang laufen (achse 'x')
    oder aus der Wand heraus (achse 'z', Kragbalken). zahn: Breite der Zähne eines geschnitzten Zahnfrieses"""
    k = K._neu(name, None, dichte)
    ort = k.vek(k.math('DIVIDE', k.plus(k.y, k.z), breite), k.math('DIVIDE', k.x, breite), 0.) if achse == 'x' else k.vek(k.math('DIVIDE', k.plus(k.x, k.y), breite), k.math('DIVIDE', k.z, breite), 0.)

    def bild(karte, daten=False):
        t = k.n('ShaderNodeTexImage')
        t.image = bpy.data.images.load(K._tex(tex, karte), check_existing=True)
        if daten:
            t.image.colorspace_settings.name = 'Non-Color'
        k.setze(t.inputs[0], ort)
        return t.outputs[0]
    c = bild('color')
    if hell:
        c = k.farbmal(c, tuple(float(hell / max(x, .02)) for x in K._mittel(tex)))
    if farbe:
        c = k.farbmal(c, farbe)
    r = k.grau(bild('rough', True)) if K._tex(tex, 'rough') else .85
    kerbe = None
    if zahn:
        kerbe = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, zahn * 2)), .5)), .22, .27, 1, 0)   # 1 in der Kerbe
        c = k.farbmal(c, k.vek(*[k.spanne(kerbe, 0, 1, 1., .32)] * 3))
    c, r, nrm = K._altern(k, c, r, schmutz, var, streifen, moos, (.10, .085, .07), kante, 0, None)
    if kerbe is not None:
        nrm = k.relief(k.math('SUBTRACT', 1., kerbe), 1., .02, nrm)
    if K._tex(tex, 'disp') and relief:
        nrm = k.relief(k.grau(bild('disp', True)), relief, .012, nrm)
    k.fertig(c, r, nrm)
    return name


def bruestung(name, tex, breite, teilung=.145, mitte=.54, farbe=None, muster='raute'):
    """Balkonbrüstung aus stehenden Brettern mit Ausschnitten an den Fugen: Rauten und Löcher (Tirol) oder lange Schlitze mit Loch darüber (Berner Oberland, Savoyen)"""
    k = K._neu(name, None, 1.)
    c = k.bild(K._tex(tex, 'color'), breite)
    if farbe:
        c = k.farbmal(c, farbe)
    r = k.grau(k.bild(K._tex(tex, 'rough'), breite, True))
    dj = k.mal(k.math('SUBTRACT', .5, k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, teilung)), .5))), teilung)   # Abstand zur nächsten Fuge in Metern
    dy = k.math('ABSOLUTE', k.math('SUBTRACT', k.y, mitte))
    if muster == 'raute':
        raute = k.spanne(k.plus(k.math('DIVIDE', dj, .034), k.math('DIVIDE', dy, .10)), .92, 1.0, 1, 0)
        punkt = k.spanne(k.math('SQRT', k.plus(k.math('POWER', dj, 2.), k.math('POWER', k.math('SUBTRACT', dy, .21), 2.))), .019, .023, 1, 0)
    else:
        yo = k.math('SUBTRACT', k.y, mitte - .06)
        raute = k.mal(k.spanne(dj, .011, .014, 1, 0), k.spanne(k.math('ABSOLUTE', yo), .19, .205, 1, 0))
        punkt = k.spanne(k.math('SQRT', k.plus(k.math('POWER', dj, 2.), k.math('POWER', k.math('SUBTRACT', yo, .30), 2.))), .028, .032, 1, 0)
    fuge = k.spanne(dj, .002, .005, 1, 0)
    loch = k.math('MAXIMUM', raute, punkt)
    c = k.mix(loch, k.farbmal(c, k.vek(*[k.spanne(fuge, 0, 1, 1., .3)] * 3)), (.012, .010, .008))
    c, r, nrm = K._altern(k, c, r, .5, .1, .35, 0, (.10, .085, .07), .004, 0, None)
    nrm = k.relief(k.math('SUBTRACT', 1., k.math('MAXIMUM', loch, k.mal(fuge, .5))), 1., .012, nrm)
    nrm = k.relief(k.grau(k.bild(K._tex(tex, 'disp'), breite, True)), .8, .01, nrm)
    k.fertig(c, r, nrm)
    return name


def blumen(name):
    """Geranien: dunkles Laub, dicht besetzt mit kleinen Dolden in Rot, hier und da Rosa"""
    k = K._neu(name, None, 1.3)
    laub = k.mix(k.spanne(k.rauschen(60, 3, versatz=2.2), .3, .72), (.006, .022, .006), (.035, .10, .02))
    laub = k.mix(k.spanne(k.rauschen(21, 2, versatz=7.9), .6, .8), laub, (.06, .15, .035))
    dolde = k.spanne(k.plus(k.rauschen(19, 2, .5, versatz=4.1), k.mal(k.rauschen(75, 2, versatz=5.5), .3)), .66, .75, 0, 1, weich=True)
    rosa = k.spanne(k.rauschen(1.3, 1, versatz=9.3), .62, .66)
    rot = k.mix(k.spanne(k.rauschen(90, 2, versatz=1.3), .3, .75), (.20, .006, .006), (.60, .028, .02))
    bluete = k.mix(rosa, rot, k.farbmal(rot, (1.25, 7., 8.)))
    c = k.mix(dolde, laub, bluete)
    c = k.farbmal(c, k.vek(*[k.spanne(k.ritzen(.10), .15, 1., .3, 1.)] * 3))   # Tiefe zwischen den Büscheln
    h = k.plus(k.mal(dolde, .8), k.mal(k.rauschen(48, 3, versatz=3.3), .9))
    k.fertig(c, k.spanne(dolde, 0, 1, .6, .78), k.relief(h, 1., .045))
    return name


def scheite(name):
    """Stirnseite eines Holzstoßes: gespaltene Scheite, helles Hirnholz, dunkle Fugen"""
    k = K._neu(name, None, .8)
    m = k.n('ShaderNodeMapping')
    k.setze(m.inputs[0], k.ort)
    m.inputs['Scale'].default_value = (8.5, .9, 10.)
    zelle, rand = k.n('ShaderNodeTexVoronoi', feature='F1'), k.n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE')
    for v in (zelle, rand):
        k.setze(v.inputs['Vector'], m.outputs[0])
        v.inputs['Scale'].default_value = 1.
    ton = k.grau(zelle.outputs['Color'])
    c = k.mix(ton, (.30, .17, .075), (.62, .44, .22))
    c = k.farbmal(c, k.vek(*[k.spanne(k.math('FRACT', k.mal(zelle.outputs['Distance'], 7.)), 0, 1, .78, 1.05)] * 3))   # Jahresringe
    c = k.mix(k.spanne(k.rauschen(1.6, 3, versatz=6.1), .45, .8), c, k.farbmal(c, (.42, .40, .40)))                        # ältere, vergraute Lagen
    spalt = k.spanne(rand.outputs['Distance'], .03, .09, 1, 0)
    c = k.mix(spalt, c, (.012, .010, .008))
    c, r, nrm = K._altern(k, c, .85, .4, .06, .15, 0, (.10, .085, .07), .004, 0, None)
    k.fertig(c, r, k.relief(k.plus(k.math('SUBTRACT', 1., spalt), k.mal(ton, .35)), 1., .03, nrm))
    return name


K.foto('bretter', 'wood_planks_grey', 1.5, farbe=(1.25, 1.05, .86), schmutz=.5, var=.14, streifen=.3, relief=1.2, kante=.004, dichte=.75)       # vergraute Bretter: Dach über dem Holzstoß
K.foto('pfosten', 'rough_wood', .5, hell=.20, farbe=(.78, .52, .34), schmutz=.6, var=.12, streifen=.2, relief=1., kante=.006)                   # stehende Balken, Türstock
quer('balken', 'rough_wood', .5, hell=.19, farbe=(.74, .49, .32), schmutz=.6, var=.12, kante=.007)                                              # liegende Balken, Handlauf, Pfette
quer('fries', 'rough_wood', .5, hell=.17, farbe=(.74, .49, .32), schmutz=.7, var=.1, kante=.004, zahn=.05)                                      # geschnitzter Zahnfries
quer('kragbalken', 'rough_wood', .5, hell=.19, farbe=(.74, .49, .32), schmutz=.6, var=.12, kante=.007, achse='z')                              # Balken, die aus der Wand ragen
quer('bodenbrett', 'weathered_planks', 2.0, farbe=(1.25, 1.1, .95), schmutz=.5, dichte=.5)
K.foto('rueck', 'weathered_planks', 2.0, farbe=(1.3, 1.02, .78), schmutz=.5, var=.1, streifen=.3, relief=1., kante=.004, dichte=.45)   # Rückseite der Brüstung, Wangen
bruestung('bruestung', 'weathered_planks', 2.0, farbe=(1.3, 1.02, .78))
bruestung('bruestung2', 'weathered_planks', 2.0, teilung=.18, farbe=(1.55, 1.2, .88), muster='schlitz')
K.foto('tuer', 'Wood051', .8, farbe=(1.15, .92, .72), schmutz=.6, var=.1, streifen=.3, relief=.8, kante=.004, dichte=.8)
K.foto('torholz', 'weathered_planks', 1.3, farbe=(1.25, 1.05, .85), schmutz=.6, var=.12, streifen=.35, relief=1.2, kante=.004, dichte=.75)
K.foto('sockelstein', 'castle_wall_slates', 2.5, schmutz=.6, var=.1, streifen=.2, moos=.5, relief=1.4, kante=.006, dichte=.8)
K.foto('granit', 'Granite002B', 1.0, hell=.42, farbe=(1., .98, .95), schmutz=.8, var=.1, streifen=.4, moos=.3, relief=.5, kante=.008, dichte=.7)
K.foto('kalk', 'white_stucco_02', 1.8, hell=.70, farbe=(1., .985, .95), schmutz=.5, var=.06, streifen=.35, relief=.8, kante=.004, dichte=.6)       # weiß gekalkte Laibungen und Kamine
K.foto('malerei', 'white_stucco_02', 1.8, hell=.50, farbe=(1.0, .83, .58), schmutz=.25, var=.10, streifen=.25, relief=.6, kante=0, dichte=.8)   # gemalter Fensterrahmen in hellem Ocker
K.foto('malrand', 'white_stucco_02', 1.8, hell=.15, farbe=(1.0, .60, .40), schmutz=.2, var=.10, streifen=.2, relief=.6, kante=0, dichte=.8)     # dunkler Strich darum
K.foto('schiefer', 'roof_slates_02', 1.6, farbe=(.80, .80, .82), schmutz=.4, var=.1, streifen=.1, relief=1.4, kante=.004, dichte=.6)
K.lack('laden', 'PaintedWood009C', 1.1, bretter=.115, abrieb=.6)
K.lack('lamellen', 'PaintedWood009C', 1.1, lamellen=.05)
K.lack('lack', 'PaintedWood009C', 1.1)
K.lack('weiss', 'PaintedWood009C', 1.1, tint=None, hell=.66, schmutz=.55, abrieb=.35)
K.glas('glas')
K.eisen('eisen')
K.farbton('blech', (.27, .27, .27), rau=.7, schmutz=.6, var=.12)
K.farbton('schuessel', (.52, .52, .50), rau=.6, schmutz=.7, var=.1)
blumen('blumen')
scheite('scheite')


# ---------- Bausteine ----------
def streifen(b, stationen, mat):
    """Haut über Querschnitte: stationen = [(x, [(z, y), ...]), ...], Punkte je Querschnitt von vorn unten über den Scheitel zur Wand.
    Ein Querschnitt aus einem einzigen Punkt schließt das Ende als Spitze, sonst wird es flach geschlossen"""
    P = lambda x, q: (x, q[1], q[0])
    for (xa, pa), (xb, pb) in zip(stationen, stationen[1:]):
        for i in range(max(len(pa), len(pb)) - 1):
            if len(pa) == 1:
                b.flaeche([P(xa, pa[0]), P(xb, pb[i]), P(xb, pb[i + 1])], mat)
            elif len(pb) == 1:
                b.flaeche([P(xa, pa[i]), P(xb, pb[0]), P(xa, pa[i + 1])], mat)
            else:
                b.viereck(P(xa, pa[i]), P(xb, pb[i]), P(xb, pb[i + 1]), P(xa, pa[i + 1]), mat)
    x, p = stationen[0]
    if len(p) > 1:
        b.flaeche([P(x, q) for q in reversed(p)], mat)
    x, p = stationen[-1]
    if len(p) > 1:
        b.flaeche([P(x, q) for q in p], mat)


def geranien(b, x0, x1, y, z0, tiefe=.17, n=2, saat=0):
    """Blumenkasten mit überhängenden Geranien: y = Oberkante des Kastens, z0 = seine Rückseite. Ein runder Wulst quillt über den Kasten und hängt vorn herab,
    an beiden Enden läuft er rund aus. n: Zahl der vollen Querschnitte"""
    zf = z0 + tiefe
    b.quader(x0 + .04, y - .15, z0, x1 - .04, y - .02, zf, 'bodenbrett', ohne='ho')
    st = [(x0, [(zf - .04, y - .01)])]
    for i in range(n):
        w = lambda q: math.sin((i + saat) * 2.39 + q * 1.7)   # ruhige, feste Unregelmäßigkeit
        hoch, vor, hang, hinten = .17 + .045 * w(1), .105 + .03 * w(2), .15 + .05 * w(3), tiefe - .03
        p = []
        for q in range(9):   # von unten im Kasten vorn herum über den Scheitel bis hinten in den Kasten
            wi = math.radians(-90 + 35 * q)
            c, sn = math.cos(wi), math.sin(wi)
            p.append((zf - .02 + c * (vor if c > 0 else hinten), y - .02 + sn * (hoch if sn > 0 else hang)))
        st.append((x0 + .11 + (x1 - x0 - .22) * (i / (n - 1) if n > 1 else .5), p))
    st.append((x1, [(zf - .04, y - .01)]))
    streifen(b, st, 'blumen')


def brettladen(b, x0, x1, y0, y1, z0, steigt=True, d=.03):
    """Fensterladen aus Brettern in der Akzentfarbe mit weißem Schrägband (rot-weiß in Tirol, grün-weiß in Bayern und der Steiermark)"""
    b.quader(x0, y0, z0, x1, y1, z0 + d, 'laden', ohne='hv')
    e = .001   # die Schauseite sitzt ein Haar im Rand: teilt sie Punkte mit ihm, ohne Kanten zu teilen, backt Blender verbogene Schatten hinein
    xa, xb, z, h, s = x0 + e, x1 - e, z0 + d, y1 - y0, .19
    ya, yb = (y0 + h * .30, y0 + h * .52) if steigt else (y0 + h * .52, y0 + h * .30)
    b.viereck((xa, y0 + e, z), (xb, y0 + e, z), (xb, yb, z), (xa, ya, z), 'laden')
    b.viereck((xa, ya, z), (xb, yb, z), (xb, yb + s, z), (xa, ya + s, z), 'weiss')
    b.viereck((xa, ya + s, z), (xb, yb + s, z), (xb, y1 - e, z), (xa, y1 - e, z), 'laden')


def lamellenladen(b, x0, x1, y0, y1, z0=.012):
    """Grüner Jalousieladen: Rahmen und zwei Felder mit Lamellen"""
    d, r = .032, .055
    b.quader(x0, y0, z0, x1, y1, z0 + d, 'lack', ohne='hv')
    for xa, xb in ((x0, x0 + r), (x1 - r, x1)):
        b.viereck((xa, y0, z0 + d), (xb, y0, z0 + d), (xb, y1, z0 + d), (xa, y1, z0 + d), 'lack')
    m = (y0 + y1) / 2
    for ya, yb in ((y0, y0 + r * 1.3), (m - r * .6, m + r * .6), (y1 - r, y1)):
        b.viereck((x0 + r, ya, z0 + d), (x1 - r, ya, z0 + d), (x1 - r, yb, z0 + d), (x0 + r, yb, z0 + d), 'lack')
    for ya, yb in ((y0 + r * 1.3, m - r * .6), (m + r * .6, y1 - r)):
        b.viereck((x0 + r, ya, z0 + d * .6), (x1 - r, ya, z0 + d * .6), (x1 - r, yb, z0 + d * .6), (x0 + r, yb, z0 + d * .6), 'lamellen')


def futter(b, L, mat='weiss', tief=.09, breit=.09, vor=.024):
    """Futterbretter um ein Fenster in der Holzwand: stehen vor der Wand und laufen in die Öffnung"""
    b.zug([(breit, 0), (breit, vor), (0, vor), (0, -tief)], L, mat)


def holzbank(b, x0, x1, y=0., z=0.):
    """Fensterbrett aus Holz"""
    b.profil([(z, y - .10), (z + .075, y - .10), (z + .09, y - .075), (z + .09, y - .012), (z, y + .012)], x0, x1, 'balken', enden=True)


def faschen(b, L, w=.12, tief=.17, strich=False):
    """Gemalter Fensterrahmen auf dem Putz (schlichte Lüftlmalerei): Band in hellem Ocker, auf Wunsch ein dunkler Strich darum, gekalkte Laibung"""
    b.zug([(w, .008), (0, .008)], L, 'malerei')
    if strich:
        b.zug([(w + .024, .009), (w, .009)], L, 'malrand')
    b.zug([(0, .008), (0, -tief)], L, 'kalk')


def steinbank(b, w, y=0., aus=.07, ueber=.12, mat='granit'):
    b.profil([(0, y - .09), (aus - .02, y - .09), (aus, y - .07), (aus, y - .01), (0, y + .012)], -w / 2 - ueber, w / 2 + ueber, mat, enden=True)


def kippe(b, ab, winkel=math.radians(NEIGUNG)):
    """Legt alles ab Punkt `ab` in die Dachschräge: was talwärts (z) liegt, sinkt"""
    c, s = math.cos(winkel), math.sin(winkel)
    b.v[ab:] = [(x, y * c - z * s, y * s + z * c) for x, y, z in b.v[ab:]]


# ---------- Erdgeschoss: gemauert, Öffnungen mit hellem gemaltem Band ----------
WE, HE = .90, 1.08
LE = bogen('gerade', -WE / 2, WE / 2, 0, HE)
b = K.teil('eg_fenster', 'eg', art='fenster', loch=LE, sitz=.95, gewicht=4)
faschen(b, LE)
steinbank(b, WE)
b.fenster(LE, .15, 'weiss', 'glas', nx=2, ny=2)
lamellenladen(b, -WE / 2 - .47, -WE / 2 - .015, .02, HE - .02)
lamellenladen(b, WE / 2 + .015, WE / 2 + .47, .02, HE - .02)
geranien(b, -WE / 2 + .02, WE / 2 - .02, -.005, .075, saat=1)

b = K.teil('eg_fenster_b', 'eg', art='fenster', loch=LE, sitz=.95, gewicht=3)   # ein Laden zu, keine Blumen
faschen(b, LE)
steinbank(b, WE)
b.fenster(LE, .15, 'weiss', 'glas', nx=2, ny=2)
lamellenladen(b, -WE / 2 + .004, -.003, .01, HE - .01, z0=-.075)
lamellenladen(b, WE / 2 + .015, WE / 2 + .47, .02, HE - .02)

# Haustür: Türstock aus Balken, Brettertür mit zwei Füllungen und kleinem Fenster, Granitstufe
WT, HT = 1.0, 2.04
LT = bogen('gerade', -WT / 2, WT / 2, 0, HT)
b = K.teil('eg_tuer', 'eg', art='tuer', loch=LT, sitz=.14, gewicht=1, boden=1)
b.zug([(.12, 0), (.12, .045), (0, .045), (0, -.18)], LT, 'pfosten')
b.quader(-WT / 2 - .18, HT + .02, 0, WT / 2 + .18, HT + .16, .07, 'balken', ohne='h')   # Sturzbalken, steht über
b.scheibe(LT, -.15, 'tuer')
for ya, yb in ((.16, .92), (1.06, 1.50)):
    b.quader(-WT / 2 + .14, ya, -.15, WT / 2 - .14, yb, -.125, 'tuer', ohne='h')
b.scheibe([(-.22, 1.62), (.22, 1.62), (.22, 1.90), (-.22, 1.90)], -.145, 'glas')
b.quader(WT / 2 - .13, 1.0, -.15, WT / 2 - .09, 1.16, -.09, 'eisen', ohne='h')   # Drücker
b.quader(-WT / 2 - .3, -.14, 0, WT / 2 + .3, 0, .42, 'granit', ohne='hu')

# Tennentor / Garage: zwei Flügel aus Brettern mit Querriegeln unter einem flachen Bogen
WP, HP = 2.2, 1.92
LP = bogen('segment', -WP / 2, WP / 2, 0, HP, .15, n=6)
b = K.teil('eg_tor', 'eg', art='tor', loch=LP, sitz=.04, gewicht=.5, boden=1, breit=1)
b.zug([(.13, 0), (.13, .04), (0, .04), (0, -.20)], LP, 'pfosten')
b.scheibe(LP, -.17, 'torholz')
b.quader(-.02, 0, -.17, .02, HP + .14, -.15, 'torholz', ohne='hou')
for s in (-1, 1):
    for y in (.30, 1.52):
        b.quader(min(s * .06, s * (WP / 2 - .04)), y, -.17, max(s * .06, s * (WP / 2 - .04)), y + .13, -.14, 'balken', ohne='hlr')
    b.quader(s * .10 - .02, .95, -.17, s * .10 + .02, 1.10, -.11, 'eisen', ohne='h')

# Laden / Gaststube: breites Fenster im Holzrahmen, Brüstung aus Brettern, Schild darüber
WS, HS = 2.0, 2.02
LS = bogen('gerade', -WS / 2, WS / 2, 0, HS)
b = K.teil('eg_laden', 'eg', art='laden', loch=LS, sitz=.10, gewicht=.6, boden=1, breit=1)
b.zug([(.12, 0), (.12, .045), (0, .045), (0, -.20)], LS, 'pfosten')
b.quader(-WS / 2, 0, -.18, WS / 2, .62, -.13, 'torholz', ohne='hlru')
b.quader(-WS / 2, .62, -.18, WS / 2, .68, -.10, 'balken', ohne='hlr')
b.scheibe([(-WS / 2, .68), (WS / 2, .68), (WS / 2, HS), (-WS / 2, HS)], -.16, 'glas')
for x in (-WS / 2 + .03, -.36, .36, WS / 2 - .03):
    b.quader(x - .035, .68, -.16, x + .035, HS, -.12, 'weiss', ohne='hou')
b.quader(-WS / 2, 1.62, -.16, WS / 2, 1.69, -.12, 'weiss', ohne='hlr')
b.quader(-.36, 0, -.155, .36, .68, -.13, 'tuer', ohne='hou')
b.quader(-.62, HS + .05, .045, .62, HS + .30, .075, 'lack', ohne='h')   # Schild in der Akzentfarbe

# ---------- Obergeschoss, Familie Putz: Stadthaus und verputztes Bauernhaus mit gemalten Rahmen und grünen Läden ----------
WO, HO = .92, 1.20
LO = bogen('gerade', -WO / 2, WO / 2, 0, HO)
for name, gew, zu in (('og_putz_a', 3.6, False), ('og_putz_b', 2.0, True)):
    b = K.teil(name, 'og', loch=LO, sitz=.85, gewicht=gew, familie='putz')
    faschen(b, LO, strich=True)
    for s in (-1, 1):   # Ohren: das gemalte Band greift oben seitlich aus
        xa, xb = sorted((s * (WO / 2 + .12), s * (WO / 2 + .21)))
        b.viereck((xa, HO - .04, .0085), (xb, HO - .04, .0085), (xb, HO + .12, .0085), (xa, HO + .12, .0085), 'malerei')
    steinbank(b, WO)
    if zu:
        b.scheibe(LO, -.11, 'glas')
        lamellenladen(b, -WO / 2 + .004, -.003, .01, HO - .01, z0=-.075)
        lamellenladen(b, .003, WO / 2 - .004, .01, HO - .01, z0=-.075)
    else:
        b.fenster(LO, .15, 'weiss', 'glas', nx=2, ny=2)
        lamellenladen(b, -WO / 2 - .48, -WO / 2 - .015, .02, HO - .02)
        lamellenladen(b, WO / 2 + .015, WO / 2 + .48, .02, HO - .02)

# ---------- Familie Stein: Häuser der hohen Täler in Frankreich und Italien: kleines Fenster, Holzsturz, ein Brettladen ----------
WN, HN = .72, .98
LN = bogen('gerade', -WN / 2, WN / 2, 0, HN)
for name, gew, zu in (('og_stein_a', 1.6, False), ('og_stein_b', .9, True)):
    b = K.teil(name, 'og', loch=LN, sitz=1.0, gewicht=gew, familie='stein')
    b.zug([(.06, 0), (.06, .008), (0, .008), (0, -.26)], LN, 'kalk')   # gekalkter Rand und tiefe Laibung
    b.quader(-WN / 2 - .2, HN + .005, -.02, WN / 2 + .2, HN + .17, .03, 'balken', ohne='h')   # Sturz aus Lärche
    steinbank(b, WN, aus=.06, ueber=.08, mat='schiefer')
    if zu:
        b.scheibe(LN, -.2, 'glas')
        b.quader(-WN / 2 + .004, .01, -.10, WN / 2 - .004, HN - .01, -.07, 'torholz', ohne='hlrou')
        for y in (.18, HN - .28):
            b.quader(-WN / 2 + .03, y, -.07, WN / 2 - .03, y + .09, -.05, 'balken', ohne='hlr')
    else:
        b.fenster(LN, .22, 'weiss', 'glas', nx=2, ny=2, rb=.05)
        b.quader(WN / 2 + .03, .0, .012, WN / 2 + .03 + WN, HN, .04, 'torholz', ohne='h')   # ein einziger breiter Laden, aufgeschlagen
        for y in (.18, HN - .28):
            b.quader(WN / 2 + .06, y, .04, WN / 2 + WN, y + .09, .06, 'balken', ohne='hlr')

# ---------- Familie Holz: stehende Schalung aus Lärche (Tirol, Bayern, Südtirol), weiße Fensterstöcke, Läden mit Schrägband ----------
WH, HH = .90, 1.12
LH = bogen('gerade', -WH / 2, WH / 2, 0, HH)
for name, gew, zu in (('og_holz_a', 4.5, False), ('og_holz_b', 2.5, True)):
    b = K.teil(name, 'og', loch=LH, sitz=.90, gewicht=gew, familie='holz')
    futter(b, LH)
    holzbank(b, -WH / 2 - .13, WH / 2 + .13)
    if zu:
        b.scheibe(LH, -.10, 'glas')
        brettladen(b, -WH / 2 + .004, -.003, .01, HH - .01, -.06, True)
        brettladen(b, .003, WH / 2 - .004, .01, HH - .01, -.06, False)
    else:
        b.fenster(LH, .09, 'weiss', 'glas', nx=2, ny=2, rb=.05, sb=.028)
        brettladen(b, -WH / 2 - .105 - .46, -WH / 2 - .105, .01, HH - .01, .012, True)
        brettladen(b, WH / 2 + .105, WH / 2 + .105 + .46, .01, HH - .01, .012, False)

# ---------- Familie Block: liegende Balken (Berner Oberland, Wallis, Savoyen), gekuppelte kleine Fenster, Zahnfries unter dem Fensterbrett ----------
WK, HK, PK = .62, 1.0, .13
WC = 2 * WK + PK
LK = bogen('gerade', -WC / 2, WC / 2, 0, HK)
b = K.teil('og_block_a', 'og', loch=LK, sitz=.95, gewicht=2.5, familie='block')
futter(b, LK)
for s in (-1, 1):
    xa, xb = sorted((s * PK / 2, s * WC / 2))
    b.fenster([(xa, 0), (xb, 0), (xb, HK), (xa, HK)], .09, 'weiss', 'glas', nx=1, ny=2, rb=.05, sb=.028)
b.quader(-PK / 2, 0, -.09, PK / 2, HK, .024, 'weiss', ohne='hou')   # Pfosten zwischen den beiden Fenstern
holzbank(b, -WC / 2 - .15, WC / 2 + .15)
b.profil([(0, -.26), (.03, -.26), (.03, -.13), (0, -.13)], -WC / 2 - .15, WC / 2 + .15, 'fries', enden=True)
WJ = .84
LJ = bogen('gerade', -WJ / 2, WJ / 2, 0, HK)
b = K.teil('og_block_b', 'og', loch=LJ, sitz=.95, gewicht=1.5, familie='block')
futter(b, LJ)
b.fenster(LJ, .09, 'weiss', 'glas', nx=2, ny=2, rb=.05, sb=.028)
holzbank(b, -WJ / 2 - .13, WJ / 2 + .13)
b.profil([(0, -.26), (.03, -.26), (.03, -.13), (0, -.13)], -WJ / 2 - .13, WJ / 2 + .13, 'fries', enden=True)
lamellenladen(b, -WJ / 2 - .105 - .43, -WJ / 2 - .105, .01, HK - .01)
lamellenladen(b, WJ / 2 + .105, WJ / 2 + .105 + .43, .01, HK - .01)

# ---------- Familie Tür: das Geschoss hinter einem Balkon an der Giebelseite (Regel über das Teil »lauf«): Balkontür und Fenster im Holzstock ----------
WB, HB = .86, 2.0
LB = bogen('gerade', -WB / 2, WB / 2, 0, HB)
b = K.teil('og_tuer_a', 'og', loch=LB, sitz=.07, gewicht=2, familie='tuer', edel=1, balkon=1)   # edel: so wird die Familie nie die Fensterfamilie eines ganzen Hauses; balkon: kein Blumenkasten vor die Türschwelle
b.zug([(.10, 0), (.10, .03), (0, .03), (0, -.10)], LB, 'pfosten')
b.quader(-WB / 2, 0, -.10, WB / 2, .72, -.06, 'tuer', ohne='hlru')            # unten Holzfüllung
b.quader(-WB / 2 + .10, .12, -.06, WB / 2 - .10, .60, -.045, 'tuer', ohne='h')
b.fenster([(-WB / 2, .72), (WB / 2, .72), (WB / 2, HB), (-WB / 2, HB)], .10, 'weiss', 'glas', nx=1, ny=2, rb=.07, sb=.03)
b = K.teil('og_tuer_b', 'og', loch=LH, sitz=.90, gewicht=2.4, familie='tuer', edel=1)
b.zug([(.09, 0), (.09, .028), (0, .028), (0, -.09)], LH, 'pfosten')
holzbank(b, -WH / 2 - .13, WH / 2 + .13)
b.fenster(LH, .09, 'weiss', 'glas', nx=2, ny=2, rb=.05, sb=.028)
lamellenladen(b, -WH / 2 - .105 - .44, -WH / 2 - .105, .01, HH - .01)
lamellenladen(b, WH / 2 + .105, WH / 2 + .105 + .44, .01, HH - .01)

# ---------- Familie Stadel: Heustadel und Hütten aus vergrauten Balken: Heutor aus Brettern, kleine Luke mit Holzgitter ----------
WY, HY = 1.1, 1.3
LY = bogen('gerade', -WY / 2, WY / 2, 0, HY)
b = K.teil('og_stadel_a', 'og', loch=LY, sitz=.5, gewicht=.7, familie='stadel')
b.zug([(.09, 0), (.09, .03), (0, .03), (0, -.05)], LY, 'pfosten')
b.scheibe(LY, -.05, 'torholz')
for y in (.16, HY - .28):
    b.quader(-WY / 2 + .02, y, -.05, WY / 2 - .02, y + .11, -.02, 'balken', ohne='hlr')
b.quader(WY / 2 - .16, .56, -.05, WY / 2 - .11, .74, .0, 'eisen', ohne='h')
WZ, HZ = .5, .56
LZ = bogen('gerade', -WZ / 2, WZ / 2, 0, HZ)
b = K.teil('og_stadel_b', 'og', loch=LZ, sitz=1.15, gewicht=.9, familie='stadel')
b.zug([(.08, 0), (.08, .028), (0, .028), (0, -.16)], LZ, 'pfosten')
b.scheibe(LZ, -.16, 'glas')
for x in (-.085, .085):
    b.quader(x - .028, 0, -.07, x + .028, HZ, -.03, 'pfosten', ohne='hou')
b.quader(-WZ / 2, HZ / 2 - .028, -.06, WZ / 2, HZ / 2 + .028, -.035, 'pfosten', ohne='hlr')

# ---------- Bänder ----------
# Traufe: Fußpfette unter dem Dach, davor Balkenköpfe (an der Traufseite Sparrenfüße, am Giebel Deckenbalken)
b = K.teil('sims', 'sims', breite=1.8)
b.profil([(0, -.24), (.10, -.24), (.10, -.045), (0, -.045)], 0, 1.8, 'balken')
for x in (.45, 1.35):
    b.quader(x - .07, -.33, 0, x + .07, -.16, .40, 'kragbalken', ohne='ho')

# Sockel aus Bruchstein, oben abgeschrägt
b = K.teil('sockel', 'sockel', breite=2.0, boden=1)
b.profil([(.075, 0), (.075, .52), (.04, .60), (0, .60)], 0, 2.0, 'sockelstein')

# Balkon um das Haus: Kragbalken, Bretterboden, Brüstung aus ausgesägten Brettern, Pfosten, Handlauf, Blumenkasten mit Geranien
def gelaender(b, breite, mat):
    """Bretterboden, Brüstung (Schauseite im Schmuckbrett, Rückseite schlicht), Handlauf und Fußholz eines Balkonstücks"""
    b.quader(0, -.07, 0, breite, -.02, BT, 'bodenbrett', ohne='hlr')
    b.viereck((0, .10, BT - .025), (breite, .10, BT - .025), (breite, .98, BT - .025), (0, .98, BT - .025), mat)
    b.viereck((breite, .10, BT - .06), (0, .10, BT - .06), (0, .98, BT - .06), (breite, .98, BT - .06), 'rueck')
    b.quader(0, .98, BT - .11, breite, 1.04, BT + .03, 'balken', ohne='lr')
    b.quader(0, .04, BT - .08, breite, .10, BT, 'balken', ohne='lru')


BM, BB, BT = 1.45, 2.9, .95
b = K.teil('band', 'band', breite=BM)
b.quader(.66, -.25, 0, .79, -.07, BT + .05, 'kragbalken', ohne='ho')
gelaender(b, BM, 'bruestung')
b.quader(0, -.02, BT - .10, .09, .98, BT - .01, 'pfosten', ohne='hou')
geranien(b, .24, 1.30, .92, BT + .03, tiefe=.16, n=3, saat=2)

# Balkone der oberen Geschosse an der Giebelseite (Ferienhäuser mit Balkonreihen, Berner und Savoyer Chalets): heller, mit Schlitzen, an jedem Stoß eine Wange
b = K.teil('lauf_balkon', 'lauf', breite=BB, ebene=[2, 3, 4, 5], anteil=.65, vorn=1, reihe='tuer')
for x in (.66, 2.11):
    b.quader(x, -.23, 0, x + .12, -.07, BT + .04, 'kragbalken', ohne='ho')
gelaender(b, BB, 'bruestung2')
for xa, xb in ((0., .04), (BB - .04, BB)):   # Wangen: schließen den Balkon an seinen Enden, dazwischen trennen sie die Wohnungen
    b.quader(xa, -.02, .0, xb, .98, BT - .06, 'rueck', ohne='hvou')
    b.quader(xa - .01 if xa else xa, .98, 0, xb if xa else xb + .01, 1.04, BT - .11, 'kragbalken', ohne='hv')
geranien(b, .85, 2.05, .92, BT + .03, tiefe=.16, n=3, saat=11)

# ---------- Dach ----------
b = K.teil('dach_kamin', 'dach', art='kamin', gewicht=3, nur='schraeg')   # gekalkter Kamin mit Steinplatte auf vier Klötzen
b.quader(-.26, -.3, -.26, .26, 1.15, .26, 'kalk', ohne='uo')
b.quader(-.30, 1.15, -.30, .30, 1.23, .30, 'granit')
for sx in (-1, 1):
    for sz in (-1, 1):
        b.quader(sx * .24 - .06, 1.231, sz * .24 - .06, sx * .24 + .06, 1.40, sz * .24 + .06, 'granit', ohne='uo')
b.quader(-.40, 1.401, -.40, .40, 1.46, .40, 'schiefer')
b = K.teil('dach_kamin_b', 'dach', art='kamin', gewicht=1.5, nur='schraeg')   # gemauerter Kamin mit kleinem Blechdach
b.quader(-.24, -.3, -.24, .24, 1.0, .24, 'sockelstein', ohne='uo')
b.quader(-.27, 1.0, -.27, .27, 1.06, .27, 'granit')
for s in (-1, 1):
    b.quader(s * .23 - .025, 1.061, -.23, s * .23 + .025, 1.22, .23, 'blech', ohne='uo')
b.viereck((-.33, 1.20, .31), (.33, 1.20, .31), (.33, 1.40, 0), (-.33, 1.40, 0), 'blech')
b.viereck((.33, 1.20, -.31), (-.33, 1.20, -.31), (-.33, 1.401, 0), (.33, 1.401, 0), 'blech')
b.viereck((.33, 1.19, .31), (-.33, 1.19, .31), (-.33, 1.39, 0), (.33, 1.39, 0), 'blech')
b.viereck((-.33, 1.19, -.31), (.33, 1.19, -.31), (.33, 1.391, 0), (-.33, 1.391, 0), 'blech')
SF = 2.4   # Traufe: alle 2,4 m ein Stück mit drei Sparren unter dem Dachüberstand und einem Rundholz als Schneefang in zwei Eisenhaken
b = K.teil('dach_traufe', 'dach', art='gaube', gewicht=1)   # läuft als »Gaube« über die Regel dach.gauben; hoch < 0 legt es vor die Wand auf den Überstand
b.stab((-SF / 2 + .1, .105, 0), (SF / 2 - .1, .105, 0), .13, 'balken')
for x in (-SF / 2 + .5, SF / 2 - .5):
    b.viereck((x - .02, .012, -.30), (x - .02, .012, .09), (x + .02, .012, .09), (x + .02, .012, -.30), 'eisen')
    b.quader(x - .02, .0, .075, x + .02, .21, .09, 'eisen', ohne='u')
for x in (-.8, 0., .8):
    b.quader(x - .06, -.21, -.95, x + .06, -.035, .15, 'kragbalken', ohne='ho')
kippe(b, 0)

# ---------- Anbauten ----------
b = K.teil('anbau_holz', 'anbau', hoehe=0, anteil=.13, geschosse='eg')   # Holzstoß an der Hauswand unter einem Brett
b.quader(-.66, .06, .02, .66, 1.02, .36, 'scheite', ohne='hu')
b.quader(-.70, 0, .02, .70, .06, .38, 'balken', ohne='hu')
b.viereck((-.74, 1.03, .44), (.74, 1.03, .44), (.74, 1.12, .0), (-.74, 1.12, .0), 'bretter')
b.viereck((.74, 1.02, .44), (-.74, 1.02, .44), (-.74, 1.11, .0), (.74, 1.11, .0), 'bretter')
b = K.teil('anbau_bank', 'anbau', hoehe=0, anteil=.07, geschosse='eg')   # Hausbank
b.quader(-.75, .42, .04, .75, .47, .44, 'bodenbrett', ohne='h')
b.quader(-.75, .62, .03, .75, .86, .06, 'bodenbrett', ohne='h')
for s in (-1, 1):
    b.quader(s * .62 - .03, 0, .05, s * .62 + .03, .419, .40, 'pfosten', ohne='uo')
    b.quader(s * .62 - .025, .471, .031, s * .62 + .025, .859, .059, 'pfosten', ohne='uoh')
b = K.teil('anbau_schuessel', 'anbau', hoehe=1.75, anteil=.03, geschosse='og')   # Satellitenschüssel
b.stab((0, 0, 0), (0, 0, .27), .03, 'eisen')
ab = len(b.v)
b.dreh([(0, 0), (.17, .025), (.28, .075)], 0, 0, 10, 'schuessel')
b.dreh([(.28, .075), (.17, .032), (0, .009)], 0, 0, 10, 'schuessel')
b.v[ab:] = [(px, -pz * .94 + py * .34, .29 + py * .94 + pz * .34) for px, py, pz in b.v[ab:]]   # aufrichten und leicht zum Himmel neigen
b.stab((0, -.24, .35), (0, -.24, .67), .02, 'eisen')
b.quader(-.03, -.20, .63, .03, -.12, .71, 'schuessel')
b = K.teil('anbau_blumen', 'anbau', platz='fenster', hoehe=-.005, anteil=.5, geschosse='og', fern=1)   # Blumenkasten vor dem Fensterbrett der Obergeschosse
geranien(b, -.46, .46, 0, .095, saat=4)
b = K.teil('anbau_rohr', 'anbau', platz='rand', dehnen=1, hoehe=0, anteil=.18)   # Fallrohr aus Zinkblech, wird auf die Wandhöhe gedehnt
b.stab((0, 0, .08), (0, 3., .08), .07, 'blech')

# ---------- Kachelbare Flächen: die Wandarten und das Dach ----------
K.kachel('wand', 'white_stucco_02', 1.8, hell=.82)        # Rauputz, farblos: die Hausfarbe kommt von der Seite
K.kachel('stein', 'castle_wall_slates', 2.5)              # Bruchstein: Steinhäuser, Sockelgeschosse und wo der Putz am Fuß abgefallen ist
K.kachel('holz', 'weathered_planks', 2.0)                 # stehende Schalung
K.kachel('block', 'wood_plank_wall', 1.0)                 # liegende Balken
K.kachel('dach', 'roof_slates_02', 3.0, orm=True)         # Steinplatten

# ---------- Regeln ----------
PUTZ = ['#f2eee3', '#efe8d6', '#f4f1e9', '#e9dfc9', '#f0ead9', '#e8d6a6', '#d9d5ca', '#e3c7b0']
HOLZ = ['#f0dcc6', '#e3cdb4', '#d6c6b8', '#fff0dc']
K.regeln = {
    'feld': [2.5, 3.3], 'geschoss': GH, 'erdgeschoss': EH, 'rand': 0,
    'wand': {'name': 'putz', 'kachel': 'wand', 'mauer': 'stein', 'abplatzen': .12, 'feucht': .4, 'algen': .3, 'flecken': .4, 'farben': PUTZ, 'familien': ['putz']},
    'waende': [
        {'name': 'holz', 'kachel': 'holz', 'abplatzen': 0, 'feucht': .15, 'algen': .1, 'flecken': .2, 'farben': HOLZ, 'eg': 'putz', 'familien': ['holz']},
        {'name': 'block', 'kachel': 'block', 'abplatzen': 0, 'feucht': .15, 'algen': .1, 'flecken': .2, 'farben': HOLZ, 'eg': 'putz', 'gewicht': 2, 'familien': ['block']},
        {'name': 'blockstein', 'kachel': 'block', 'abplatzen': 0, 'feucht': .15, 'algen': .1, 'flecken': .2, 'farben': HOLZ, 'eg': 'stein', 'gewicht': 1.5, 'familien': ['block']},
        {'name': 'stadel', 'kachel': 'block', 'abplatzen': 0, 'feucht': .2, 'algen': .2, 'flecken': .3, 'farben': ['#b4ada6', '#a39d98', '#c4b8a8'], 'eg': 'stein', 'familien': ['stadel']},
        {'name': 'stein', 'kachel': 'stein', 'abplatzen': 0, 'feucht': .3, 'algen': .4, 'flecken': .2, 'farben': ['#d3dbe6', '#c3cad4', '#dcdfe2', '#b9bfc8'], 'familien': ['stein']},
    ],
    'farben': {'wand': PUTZ, 'akzent': ['#2f5d3a', '#1f4a2e', '#7a1f1c', '#8a2b20', '#3f6b45', '#5a3a22', '#4e6577']},
    'dach': {'form': 'sattel', 'neigung': NEIGUNG, 'ueberstand': 1.1, 'ortgang': 1.0, 'zurStrasse': 1, 'kachel': 'dach', 'farbe': '#8791a1', 'kamine': .9, 'gauben': {'anteil': 1, 'abstand': SF, 'hoch': -.15}},
    'haus': {'breite': [9, 14], 'traufsprung': .9},
    'balkon': 0, 'edel': 0, 'band': .62, 'baender': 'eg', 'dg': 0, 'krone': 0, 'symmetrie': .5, 'tueren': {'abstand': 12, 'mitte': .5, 'wand': 2.6},
    'brandwand': {'farbe': '#d8d4c8', 'art': 'putz'},
}
K.fertig(None)
if len(a) > 2:
    R = lambda *n: list(n)
    K.vorschau(a[2], reihen=[R('eg_fenster', 'eg_tuer', 'eg_fenster_b', 'eg_tor', 'eg_laden', 'anbau_holz'), R('og_holz_a', 'og_holz_b', 'og_block_a', 'og_block_b', 'og_putz_a', 'og_putz_b'), R('og_tuer_a', 'og_tuer_b', 'og_tuer_a', 'og_stein_a', 'og_stein_b', 'og_stein_a')],
               wand=(.86, .83, .76), akzent=(.035, .13, .06), feld=BW)
    K.vorschau(a[2].replace('.png', '-b.png'), reihen=[R('anbau_bank', 'eg_tuer', 'anbau_blumen', 'eg_fenster', 'dach_kamin', 'dach_kamin_b'), R('og_holz_a', 'og_holz_b', 'anbau_schuessel', 'dach_traufe', 'og_stadel_a', 'og_stadel_b')],
               wand=(.30, .20, .13), akzent=(.22, .02, .018), feld=BW)
