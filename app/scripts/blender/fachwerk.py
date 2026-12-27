# Bausatz Fachwerk: Altstädte in Deutschland, im Elsass und in Nordfrankreich. Das Balkenwerk liegt als echtes Relief vier bis sechs
# Zentimeter vor dem Putz: jedes Feld der Obergeschosse ist ein Rahmenteil (rahmen=1) mit Schwelle, Rähm, Pfosten, Riegeln und Streben,
# die Wand dahinter bleibt stehen und ist das Gefach in der Hausfarbe. Das Holz trägt die Akzentfarbe (Eichenbraun, Ochsenblut, Grau).
# Ein Backlauf, vier Spielarten (je eine JSON, alle nutzen fachwerk.glb und dieselben Bilder):
#   fachwerk           Giebel zur Straße mit Fachwerkgiebel (krone): Franken, Hessen, Mittelrhein, Schwaben; Rothenburg, Miltenberg, Limburg, Marburg
#   fachwerk_trauf     Traufe zur Straße, dichtes Ständerwerk mit geschnitzten Schwellen, Zwerchhäuser mit Kranbalken: Niedersachsen, Harz, Westfalen; Celle, Quedlinburg, Goslar, Einbeck
#   fachwerk_schiefer  verschieferte Häuser mit weißen Fensterrahmen und grünen Läden, schwarzes Fachwerk auf Weiß, Schieferdächer: Bergisches Land, Siegerland, Sauerland, Oberharz, Mosel, Eifel; Freudenberg, Monschau
#   fachwerk_elsass    kräftig gefärbte Gefache (Gelb, Blau, Rosa, Grün), geschweifte Kreuze und Rauten, Läden, Geranien: Elsass, Baden, Pfalz, Lothringen, Normandie und Champagne (Colmar, Straßburg, Troyes, Rouen)
# Mischen mit `mitteleuropa`: Fachwerk nur im Altstadtkern (dichte, kleinteilige Bebauung, Häuser unter 13 m Wandhöhe und unter etwa 220 m2 Grundfläche,
# nahe Fußgängerstraßen oder innerhalb der alten Stadtmauer); dort rund 70 % der Häuser Fachwerk, der Rest mitteleuropa. Außerhalb davon mitteleuropa, in Dörfern der
# Fachwerkgegenden etwa jedes fünfte Haus `fachwerk_trauf`. Näheres in wunsch.md des Bausatzes.
# Aufruf: blender -b --factory-startup -P fachwerk.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
# RAMPE_PROBE=1: nur die rohen Teile rendern (ohne Backen), RAMPE_PROBE=2: nur Flächen und Dreiecke drucken, RAMPE_NUR=name,name: nur diese Teile
import math, os, sys, json
import numpy as np
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rampe import Bausatz, argumente, bogen, lade, schreibe, halb, von_srgb, nach_srgb

a = argumente()
PROBE, NUR = os.environ.get('RAMPE_PROBE'), os.environ.get('RAMPE_NUR')
K = Bausatz('fachwerk', a[0], a[1])
NEIG, UEBER, KT = 52, .30, .25             # Dachneigung, Dachüberstand, Tiefe der Vorkragung: Giebel, Zwerchhaus, Gaube und Balkenlage sind dafür gebaut
TAN, SIN, COS = math.tan(math.radians(NEIG)), math.sin(math.radians(NEIG)), math.cos(math.radians(NEIG))
GH, EH, BF = 2.75, 3.10, 2.0               # Geschosshöhe, Erdgeschosshöhe, Feldbreite, für die die Rahmenteile gebaut sind
ZB, ZS, ZR = .040, .046, .058              # so weit stehen Pfosten und Riegel, Streben, Schwelle und Rähm vor dem Putz
SW, RH, PE = .20, .17, .10                 # Höhe der Schwelle, des Rähms, halbe Breite des Pfostens am Feldrand


# ---------- Materialien ----------
def balken(name, winkel, schnitz=False, tint='akzent', dichte=.8):
    """Altes behauenes Eichenholz mit Rissen, Faser in Richtung `winkel` (Grad gegen die Waagrechte). Farblos gebacken: die Holzfarbe ist die Akzentfarbe des Hauses.
    schnitz: Schiffskehlen in der Schwelle (längliche Kerben alle 40 cm auf der Höhe y = 10 cm)"""
    k = K._neu(name, tint, dichte)

    def bild(karte, daten=False):
        m = k.n('ShaderNodeMapping')
        k.setze(m.inputs[0], k.ort)
        m.inputs['Scale'].default_value = (1 / .62, 1 / .62, 1 / .62)
        m.inputs['Rotation'].default_value = (0, math.radians(90 - winkel), 0)
        t = k.n('ShaderNodeTexImage', projection='BOX')
        t.projection_blend = .15
        t.image = bpy.data.images.load(K._tex('rough_wood', karte), check_existing=True)
        if daten:
            t.image.colorspace_settings.name = 'Non-Color'
        k.setze(t.inputs[0], m.outputs[0])
        return t.outputs[0]
    mi = K._mittel('rough_wood')
    c = k.farbmal(bild('color'), tuple(float(.86 / max(x, .02)) for x in mi))
    if PROBE:
        c = k.farbmal(c, (.20, .12, .08))
    r = k.grau(bild('rough', True))
    hoehe = None
    if schnitz:
        u = k.math('SUBTRACT', k.math('FRACT', k.math('ADD', k.math('DIVIDE', k.x, .4), .5)), .5)
        v = k.math('SUBTRACT', k.y, .10)
        uu, vv = k.math('DIVIDE', u, .34), k.math('DIVIDE', v, .042)
        kerbe = k.spanne(k.math('SQRT', k.plus(k.mal(uu, uu), k.mal(vv, vv))), .7, 1.05, 1., 0., weich=True)
        c = k.farbmal(c, k.vek(*[k.spanne(kerbe, 0, 1, 1., .5)] * 3))
        hoehe = k.mal(kerbe, -.014)
    c, r, nrm = K._altern(k, c, r, .6, .14, .3, 0, (.10, .085, .07), .006, 0, None)
    if hoehe is not None:
        nrm = k.relief(hoehe, 1., 1., nrm)
    nrm = k.relief(k.grau(bild('disp', True)), 1.2, .012, nrm)
    k.fertig(c, r, nrm)
    return name


FERN = ''                                  # 'f': Holz für Giebel, Zwerchhaus und Gaube, die man nur von weitem sieht: weniger Platz im Atlas


def bmat(winkel):
    """Holz mit der Faser in Richtung des Balkens, auf 15 Grad gerundet"""
    w = round(((winkel + 90) % 180 - 90) / 15) * 15
    w = 90 if w == -90 else w
    name = {90: 'bs', 0: 'bw'}.get(w, 'b%+d' % w) + FERN
    if name not in K.mats:
        balken(name, w, dichte=.6 if FERN else .8)
    return name


bmat(90), bmat(0)
balken('bwk', 0, schnitz=True)
K.foto('putzw', 'medieval_wall_01', 2.0, tint='wand', hell=.90, schmutz=.5, var=.06, streifen=.35, relief=.7, kante=.004, dichte=.5)      # Putz in der Hausfarbe: Zwerchhaus, Gaube
K.foto('stein', 'sandstone_blocks_08', 3.0, hell=.48, farbe=(1., .92, .82), schmutz=.85, var=.12, streifen=.55, relief=.5, kante=.008, patina=.3, rau_fest=.8, dichte=.8)   # Sandstein: Gewände, Stufen, Bänke
K.foto('bruch', 'plaster_stone_wall_02', 2.1, schmutz=.7, var=.1, streifen=.4, moos=.45, relief=1.1, kante=.006, dichte=.7)             # Bruchsteinsockel
K.foto('tuerholz', 'weathered_planks', 2.0, farbe=(1.15, .92, .72), schmutz=.6, var=.1, streifen=.3, relief=1., kante=.004, dichte=.7)  # schwere Bohlentüren und Tore
K.foto('tuergruen', 'PaintedWood009C', 1.1, hell=.6, farbe=(.045, .12, .068), schmutz=.6, var=.08, streifen=.3, relief=.5, kante=.004, abrieb=.35, abriebfarbe=(.30, .22, .15), dichte=.7)
K.foto('ladeng', 'PaintedWood009C', 1.1, hell=.6, farbe=(.06, .18, .09), schmutz=.55, var=.08, streifen=.3, relief=.5, kante=.003, abrieb=.4, abriebfarbe=(.30, .24, .16), dichte=.75)   # grüne Klappläden
K.foto('ladenr', 'PaintedWood009C', 1.1, hell=.6, farbe=(.25, .05, .036), schmutz=.55, var=.08, streifen=.3, relief=.5, kante=.003, abrieb=.4, abriebfarbe=(.30, .24, .16), dichte=.75)  # rotbraune Läden (Elsass)
K.foto('klinker', 'Bricks085', 1.5, hoehe=.75, schmutz=.7, var=.1, streifen=.3, relief=1.2, kante=.004, dichte=.5)
K.foto('dachz', 'clay_roof_tiles_02', 2.5, schmutz=.4, var=.1, streifen=.15, relief=1.4, kante=0, dichte=.42)
K.foto('dachfern', 'clay_roof_tiles_02', 2.5, schmutz=.3, var=.1, streifen=.1, relief=1.2, kante=0, dichte=.16)                         # Dachstück hinter dem Giebel: fast nie zu sehen
K.foto('schieferm', 'roof_slates_03', 3.0, schmutz=.3, var=.08, streifen=.2, relief=1.2, kante=0, dichte=.42)
K.foto('schieferfern', 'roof_slates_03', 3.0, schmutz=.3, var=.08, streifen=.1, relief=1.2, kante=0, dichte=.16)
K.lack('ladenholz', 'PaintedWood009C', 1.1, hell=.80, schmutz=.55, abrieb=.35, dichte=.7)                                               # Ladenfront in der Holzfarbe des Hauses
K.lack('rahmen', 'PaintedWood009C', 1.1, tint=None, hell=.80, schmutz=.5, abrieb=.2, dichte=.7)                                                  # weiße Fensterrahmen, Bretter an Schieferhäusern
K.farbton('zink', (.33, .36, .38), rau=.42, schmutz=.5, var=.16)
K.farbton('dunkel', (.03, .03, .035), rau=.8, schmutz=0, var=.05, dichte=.25)
K.farbton('gold', (.62, .42, .10), rau=.4, schmutz=.35, var=.1)
K.farbton('creme', (.74, .68, .54), rau=.7, schmutz=.5, var=.1)
K.farbton('ton', (.52, .25, .14), rau=.8, schmutz=.6, var=.12)
K.glas('glas')
K.eisen('eisen', rost=.25)

k = K._neu('blumen', None, 1.)             # Geranien: dunkles Laub, darin rote und rosa Blütenbüschel
bl = k.spanne(k.plus(k.rauschen(21, 2, .6, versatz=3.3), k.mal(k.rauschen(47, 2, versatz=8.8), .22)), .60, .66, 0, 1)
laub = k.mix(k.spanne(k.rauschen(24, 3, versatz=7.1), .3, .7), (.02, .075, .012), (.09, .24, .04))
rot = k.mix(k.spanne(k.rauschen(1.6, 2, versatz=1.9), .47, .53), (.78, .02, .025), (.86, .17, .34))
k.fertig(k.mix(bl, laub, rot), .7, k.relief(k.rauschen(26, 3, versatz=5.5), 1., .035))


# ---------- Werkzeug fürs Balkenwerk ----------
def schnitt(poly, ebenen):
    """Schneidet ein Vieleck an Halbebenen (a, b, c) ab: es bleibt, wo a*x + b*y >= c"""
    for ea, eb, ec in ebenen:
        neu = []
        for i in range(len(poly)):
            p, q = poly[i], poly[(i + 1) % len(poly)]
            dp, dq = ea * p[0] + eb * p[1] - ec, ea * q[0] + eb * q[1] - ec
            if dp >= 0:
                neu.append(p)
            if (dp >= 0) != (dq >= 0) and abs(dp - dq) > 1e-12:
                t = dp / (dp - dq)
                neu.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        poly = neu
        if len(poly) < 3:
            return []
    return poly


def feld(x0, y0, x1, y1):
    return [(1, 0, x0), (-1, 0, -x1), (0, 1, y0), (0, -1, -y1)]


def gerade(p, q):
    """Die Gerade durch zwei Punkte als (a, b, c), auf Länge 1 gebracht"""
    ga, gb = q[1] - p[1], p[0] - q[0]
    l = math.hypot(ga, gb) or 1
    return (ga / l, gb / l, (ga * p[0] + gb * p[1]) / l)


def holz(b, poly, z, mat, ebenen=(), naht=(), z0=0.):
    """Ein Holz als Vieleck in der Wandebene (gegen den Uhrzeigersinn), an den Halbebenen abgeschnitten: Stirnfläche bei z und Flanken.
    Wo eine Kante auf einer Schnittebene oder Naht liegt, stößt das Holz an ein anderes und bekommt keine Flanke"""
    p = schnitt(list(poly), ebenen) if ebenen else list(poly)
    p = [q for i, q in enumerate(p) if math.dist(q, p[i - 1]) > 1e-5]
    n = len(p)
    if n < 3:
        return
    # Abwicklung: die Stirnfläche mit ihrer längsten Kante waagrecht, die Flanken nach außen geklappt. So ist jedes Holz ein Stück im Atlas statt vieler schmaler Streifen
    i0 = max(range(n), key=lambda i: math.dist(p[i], p[(i + 1) % n]))
    l0 = math.dist(p[i0], p[(i0 + 1) % n])
    ex, ey = (p[(i0 + 1) % n][0] - p[i0][0]) / l0, (p[(i0 + 1) % n][1] - p[i0][1]) / l0
    o, t = b._insel(), z - z0
    U = lambda x, y: (o + x * ex + y * ey, y * ex - x * ey)
    b.flaeche([(x, y, z) for x, y in p], mat, [U(*q) for q in p])
    for i in range(n):
        (xa, ya), (xb, yb) = p[i], p[(i + 1) % n]
        if any(abs(ea * xa + eb * ya - ec) < 2e-5 and abs(ea * xb + eb * yb - ec) < 2e-5 for ea, eb, ec in (*ebenen, *naht)):
            continue
        l = math.dist(p[i], p[(i + 1) % n])
        nx, ny = (yb - ya) / l * t, -(xb - xa) / l * t
        b.viereck((xa, ya, z0), (xb, yb, z0), (xb, yb, z), (xa, ya, z), mat, [U(xa + nx, ya + ny), U(xb + nx, yb + ny), U(xb, yb), U(xa, ya)])


def brett(b, x0, y0, x1, y1, z, mat, ohne='', z0=0.):
    """Rechteckiges Holz als ein Stück im Atlas. ohne: Flanken weglassen (l, r, u, o)"""
    s = {'l': (1, 0, x0), 'r': (1, 0, x1), 'u': (0, 1, y0), 'o': (0, 1, y1)}
    holz(b, eck(x0, y0, x1, y1), z, mat, naht=[s[c] for c in ohne], z0=z0)


def eck(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def linie(p, q, w, ext=.4):
    l = math.dist(p, q)
    ex, ey = (q[0] - p[0]) / l, (q[1] - p[1]) / l
    nx, ny = -ey * w / 2, ex * w / 2
    u, v = (p[0] - ex * ext, p[1] - ey * ext), (q[0] + ex * ext, q[1] + ey * ext)
    return [(u[0] - nx, u[1] - ny), (v[0] - nx, v[1] - ny), (v[0] + nx, v[1] + ny), (u[0] + nx, u[1] + ny)]


def winkel(p, q):
    return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))


def strebe(b, p, q, eb, w=.13, z=ZS, ext=.4):
    """Gerade Strebe von p nach q, an den Rändern des Gefachs abgeschnitten"""
    holz(b, linie(p, q, w, ext), z, bmat(winkel(p, q)), eb)


def kurve(b, p, q, bauch, eb, w=.12, z=ZS, n=3):
    """Geschweifte Strebe von p nach q, um `bauch` Meter nach links ausgebaucht"""
    l = math.dist(p, q)
    nx, ny = -(q[1] - p[1]) / l, (q[0] - p[0]) / l
    c = ((p[0] + q[0]) / 2 + nx * bauch * 2, (p[1] + q[1]) / 2 + ny * bauch * 2)
    pk = lambda t: tuple((1 - t) ** 2 * p[i] + 2 * t * (1 - t) * c[i] + t * t * q[i] for i in (0, 1))
    ts = [-.2 + 1.4 * i / n for i in range(n + 1)]
    pts = [pk(t) for t in ts]
    nor = []
    for t in ts:
        dx, dy = [2 * (1 - t) * (c[i] - p[i]) + 2 * t * (q[i] - c[i]) for i in (0, 1)]
        d = math.hypot(dx, dy)
        nor.append((-dy / d * w / 2, dx / d * w / 2))
    for i in range(n):
        A, B, (na, nb) = pts[i], pts[i + 1], (nor[i], nor[i + 1])
        q4 =[(A[0] - na[0], A[1] - na[1]), (B[0] - nb[0], B[1] - nb[1]), (B[0] + nb[0], B[1] + nb[1]), (A[0] + na[0], A[1] + na[1])]
        holz(b, q4, z, bmat(winkel(A, B)), eb, naht=(gerade(q4[1], q4[2]), gerade(q4[3], q4[0])))


def pf(b, x0, x1, y0, y1, z=ZB, ohne=''):
    """Pfosten: oben und unten stößt er an Schwelle und Rähm"""
    b.quader(x0, y0, 0, x1, y1, z, bmat(90), ohne='hou' + ohne)


def rg(b, x0, x1, y0, y1, z=ZB, ohne='lro', mat=None):
    """Riegel zwischen zwei Pfosten, auch Schwelle und Rähm. Die Oberseite sieht von der Straße niemand: sie fehlt, wenn man sie nicht verlangt"""
    b.quader(x0, y0, 0, x1, y1, z, mat or bmat(0), ohne='h' + ohne)


def nflaeche(b, pkt, mat, n):
    """Fläche, deren Vorderseite in Richtung n zeigen soll: die Reihenfolge der Punkte wird danach gerichtet"""
    p = np.array(pkt, float)
    nn = sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1))
    b.flaeche(pkt if float(np.dot(nn, n)) > 0 else pkt[::-1], mat)


def laden(b, x0, x1, y0, y1, mat, z0=.046):
    """Ein Flügel eines offenen Brettladens: man sieht die Innenseite mit den beiden Querleisten"""
    brett(b, x0, y0, x1, y1, z0 + .028, mat, 'o', z0)
    for y in (y0 + .16, y1 - .23):
        brett(b, x0 + .025, y, x1 - .025, y + .075, z0 + .042, mat, 'lruo', z0 + .028)


def blumen(b, x0, x1, y, z):
    """Blumenkasten mit Geranien, die vorn überhängen"""
    b.quader(x0, y, z - .02, x1, y + .14, z + .13, 'bw', ohne='ho')
    b.profil([(z + .11, y + .03), (z + .20, y + .08), (z + .20, y + .22), (z + .07, y + .32), (z - .02, y + .21)], x0 - .04, x1 + .04, 'blumen', enden=True)


def blendfenster(b, x0, y0, x1, y1, nx=2, ny=2, z=.012, rb=.05):
    """Fenster, das bündig auf der Wand sitzt (in Giebel und Zwerchhaus, wo keine Öffnung geschnitten wird)"""
    V = lambda xa, ya, xb, yb, zz, m: b.viereck((xa, ya, zz), (xb, ya, zz), (xb, yb, zz), (xa, yb, zz), m)
    V(x0, y0, x1, y1, z, 'glas')
    zr = z + .02
    V(x0, y0, x0 + rb, y1, zr, 'rahmen'), V(x1 - rb, y0, x1, y1, zr, 'rahmen')
    V(x0 + rb, y0, x1 - rb, y0 + rb, zr, 'rahmen'), V(x0 + rb, y1 - rb, x1 - rb, y1, zr, 'rahmen')
    for i in range(1, nx):
        x = x0 + (x1 - x0) * i / nx
        V(x - .022, y0 + rb, x + .022, y1 - rb, zr, 'rahmen')
    for j in range(1, ny):
        y = y0 + (y1 - y0) * j / ny
        V(x0 + rb, y - .013, x1 - rb, y + .013, zr - .004, 'rahmen')


def rahmenfeld(b, H=GH, y0=0., fx=.42, pw=.13, fy0=1.10, fy1=2.20, sturz=True, schwelle='bwk', rb=.12, mitte=False, oben=False):
    """Grundgerüst eines Feldes: Schwelle, Rähm, halbe Pfosten am Rand, Pfosten neben dem Fenster (oder einer in der Mitte), Brust- und Sturzriegel"""
    X = BF / 2                             # an den Feldrändern stößt Holz an Holz: dort keine Flanken
    rg(b, -X, X, y0, y0 + SW, ZR, ohne='ulro', mat=schwelle)
    rg(b, -X, X, H - RH, H, ZR)
    pf(b, -X, -X + PE, y0 + SW, H - RH, ohne='l')
    pf(b, X - PE, X, y0 + SW, H - RH, ohne='r')
    if mitte:
        pf(b, -.09, .09, y0 + SW, H - RH)
        spannen = ((-X + PE, -.09), (.09, X - PE))
    else:
        pf(b, -fx - pw, -fx, y0 + SW, H - RH)
        pf(b, fx, fx + pw, y0 + SW, H - RH)
        spannen = ((-X + PE, -fx - pw), (-fx, fx), (fx + pw, X - PE))
    for xa, xb in spannen:
        rg(b, xa, xb, fy0 - rb, fy0, ohne='lr' if oben else 'lro')   # im Erdgeschoss liegt der Brustriegel unter Augenhöhe: dort mit Oberseite
        if sturz:
            rg(b, xa, xb, fy1, fy1 + rb)


def fenster(b, L, nx=2, ny=3, t=.045, rb=.05, rt=.04):
    """Sprossenfenster mit weißem Rahmen: wie das Fenster der Rampe, die Sprossen aber als flache Leisten vor dem Glas (zwei Dreiecke je Sprosse)"""
    xs, ys = [p[0] for p in L], [p[1] for p in L]
    x0, x1, y0, y1, z = min(xs), max(xs), min(ys), max(ys), -t
    zg = z - rt * .6
    b.laibung(L, t, 'rahmen')
    b.scheibe(L, zg, 'glas')
    b.zug([(0, z), (-rb, z), (-rb, zg)], L, 'rahmen')
    for i in range(1, nx):
        x = x0 + (x1 - x0) * i / nx
        b.quader(x - rb * .6, y0, zg, x + rb * .6, y1, z + .006, 'rahmen', ohne='hou')
    for j in range(1, ny):
        y = y0 + (y1 - y0) * j / ny
        brett(b, x0 + rb, y - .015, x1 - rb, y + .015, zg + .014, 'rahmen', 'lruo', zg)


def kreuz(b, x0, y0, x1, y1, w=.12, geschweift=0.):
    """Andreaskreuz in einem Gefach, auf Wunsch mit geschweiften Armen"""
    eb = feld(x0, y0, x1, y1)
    if geschweift:
        kurve(b, (x0, y0), (x1, y1), geschweift, eb, w, ZS)
        kurve(b, (x0, y1), (x1, y0), geschweift, eb, w, ZS + .004)
    else:
        strebe(b, (x0, y0), (x1, y1), eb, w, ZS)
        strebe(b, (x0, y1), (x1, y0), eb, w, ZS + .004)


def fussholz(b, x, y, s, br=.25, ho=.36):
    """Fußwinkelholz: dreieckige Bohle in der Ecke zwischen Pfosten und Schwelle (im Harz trägt sie die Fächerrosette)"""
    p = [(x, y), (x + s * br, y), (x, y + ho)]
    holz(b, p if s > 0 else p[::-1], ZB - .006, 'bs', ebenen=[(s, 0, s * x), (0, 1, y)])


# ---------- Obergeschoss: Rahmenteile, je Feld eines; die Wand dahinter bleibt als Gefach stehen ----------
def og(name, familie, gewicht, loch=None, **meta):
    m = dict(rahmen=1, breite=BF, gewicht=gewicht, familie=familie, **meta)
    if loch:
        m['loch'] = loch
    return K.teil(name, 'og', **m)


# Familie stock: dichtes Ständerwerk Niedersachsens und des Harzes. Hohes Fenster gleich unter dem Rähm, geschnitzte Schwelle, enge Gefache
FS, PS, YS = .48, .14, 1.16
LS = bogen('gerade', -FS, FS, YS, GH - RH)
for name, gewicht, art in (('og_st_a', 4, 'stiel'), ('og_st_kreuz', 3, 'kreuz'), ('og_st_fuss', 3, 'fuss')):
    b = og(name, 'stock', gewicht, LS)
    rahmenfeld(b, fx=FS, pw=PS, fy0=YS, sturz=False)
    fenster(b, LS, 2, 3)
    if art == 'stiel':                     # zwei kurze Stiele teilen die Brüstung
        for x in (-.16, .16):
            pf(b, x - .055, x + .055, SW, YS - .12, ohne='')
    elif art == 'kreuz':
        kreuz(b, -FS, SW, FS, YS - .12)
    else:
        for x, s in ((-BF / 2 + PE, 1), (-FS - PS, -1), (-FS, 1), (FS, -1), (FS + PS, 1), (BF / 2 - PE, -1)):
            fussholz(b, x, SW, s, br=.24 if abs(x) > .5 else .30)

# Familie franken: breitere Gefache, grüne Brettläden, Andreaskreuz in der Brüstung, dazu das Feld ohne Fenster mit dem "Mann" (Pfosten mit Fuß- und Kopfstreben)
FF, YF0, YF1 = .42, 1.08, 2.20
LF = bogen('gerade', -FF, FF, YF0, YF1)


def ladenfenster(name, familie, gewicht, mat, brust, blume):
    b = og(name, familie, gewicht, LF)
    rahmenfeld(b, fx=FF, fy0=YF0, fy1=YF1)
    fenster(b, LF, 2, 3)
    laden(b, -FF - .43, -FF - .01, YF0 - .02, YF1 + .02, mat)
    laden(b, FF + .01, FF + .43, YF0 - .02, YF1 + .02, mat)
    if brust == 'stiel':
        pf(b, -.06, .06, SW, YF0 - .12, ohne='')
    elif brust == 'kreuz':
        kreuz(b, -FF, SW, FF, YF0 - .12)
    elif brust == 'schweif':
        kreuz(b, -FF, SW, FF, YF0 - .12, geschweift=.09)
    elif brust == 'raute':                 # Raute aus vier kurzen Streben, in der Mitte ein Stiel
        x0, y0, x1, y1 = -FF, SW, FF, YF0 - .12
        ym, eb = (y0 + y1) / 2, feld(-FF, SW, FF, YF0 - .12)
        for i, (p, q) in enumerate((((0, y0), (x1, ym)), ((x1, ym), (0, y1)), ((0, y1), (x0, ym)), ((x0, ym), (0, y0)))):
            holz(b, linie(p, q, .10, .3), ZS + .004 * (i % 2), bmat(winkel(p, q)), eb)
    if blume:
        blumen(b, -FF + .02, FF - .02, YF0 - .03, ZB)
    return b


ladenfenster('og_fr_a', 'franken', 5, 'ladeng', 'stiel', False)
ladenfenster('og_fr_kreuz', 'franken', 3, 'ladeng', 'kreuz', True)

b = og('og_fr_mann', 'franken', 1.6)
rahmenfeld(b, mitte=True, fy0=YF0, sturz=False)
for s in (-1, 1):
    eb = feld(min(s * .09, s * (BF / 2 - PE)), SW, max(s * .09, s * (BF / 2 - PE)), GH - RH)
    strebe(b, (s * .80, SW), (s * .09, 1.98), eb, .14, ZS)                     # lange Fußstrebe, läuft über den Brustriegel
    strebe(b, (s * .09, 2.00), (s * .56, GH - RH), eb, .12, ZS + .004)         # kurze Kopfstrebe: der Arm des Mannes

# Familie schlicht: nüchternes Fachwerk des 18. und 19. Jahrhunderts, Pfosten und Riegel im Raster, kurze Fußstreben, glatte Schwelle
b = og('og_sl_a', 'schlicht', 5, LF)
rahmenfeld(b, fx=FF, fy0=YF0, fy1=YF1, schwelle='bw')
fenster(b, LF, 2, 2)
b = og('og_sl_strebe', 'schlicht', 1.6)
rahmenfeld(b, mitte=True, fy0=YF0, fy1=YF1, schwelle='bw')
for s in (-1, 1):
    eb = feld(min(s * .09, s * (BF / 2 - PE)), SW, max(s * .09, s * (BF / 2 - PE)), YF0 - .12)
    strebe(b, (s * .09, SW), (s * (BF / 2 - PE), YF0 - .12), eb, .12, ZS)

# Familie elsass: rotbraune Läden, Geranien, geschweifte Kreuze und Rauten unter den Fenstern
ladenfenster('og_el_a', 'elsass', 4, 'ladenr', 'schweif', False)
ladenfenster('og_el_raute', 'elsass', 3, 'ladenr', 'raute', True)

# Familie schiefer: Fenster in der verschieferten Wand (kein Rahmenteil): weißes Brettgewände mit Verdachung, grüne Läden
WV, HV = .90, 1.30
LV = bogen('gerade', -WV / 2, WV / 2, 0, HV)
for name, gewicht, mit in (('og_sf_a', 5, True), ('og_sf_b', 2, False)):
    b = K.teil(name, 'og', loch=LV, sitz=.86, gewicht=gewicht, familie='schiefer')
    b.zug([(.10, 0), (.10, .03), (0, .03), (0, -.06)], LV, 'rahmen')
    b.fenster(LV, .06, 'rahmen', 'glas', nx=2, ny=3, rb=.05, sb=.024, rt=.04)
    b.profil([(0, HV + .10), (.035, HV + .10), (.07, HV + .135), (.07, HV + .16), (0, HV + .18)], -WV / 2 - .14, WV / 2 + .14, 'rahmen', enden=True)   # Verdachung
    b.profil([(0, -.145), (.045, -.145), (.06, -.13), (.06, -.10), (0, -.10)], -WV / 2 - .13, WV / 2 + .13, 'rahmen', enden=True)                      # Bank
    if mit:
        laden(b, -WV / 2 - .56, -WV / 2 - .11, -.02, HV + .02, 'ladeng', z0=.012)
        laden(b, WV / 2 + .11, WV / 2 + .56, -.02, HV + .02, 'ladeng', z0=.012)

# ---------- Erdgeschoss, massiv: Sandsteingewände in Stein- oder Putzwand ----------
WD, YD = 1.15, 1.62                        # Rundbogenportal mit schwerer Bohlentür und Eisenbändern
LD = bogen('rund', -WD / 2, WD / 2, 0, YD, n=6)
b = K.teil('eg_tuer', 'eg', art='tuer', loch=LD, sitz=.14, gewicht=2, boden=1)
b.zug([(.17, 0), (.17, .05), (.03, .05), (0, .02), (0, -.20)], LD[1:] + LD[:1], 'stein', zu=False)
b.scheibe(LD, -.18, 'tuerholz')
for y in (.32, 1.30):
    b.quader(-WD / 2 + .03, y, -.18, WD / 2 - .28, y + .055, -.168, 'eisen', ohne='h')
b.quader(.28, .92, -.18, .32, 1.08, -.13, 'eisen', ohne='h')
b.viereck((-WD / 2, .003, 0), (WD / 2, .003, 0), (WD / 2, .003, -.18), (-WD / 2, .003, -.18), 'stein')
b.quader(-WD / 2 - .26, -.14, 0, WD / 2 + .26, 0, .32, 'stein', ohne='hu')
b.quader(-.075, YD + WD / 2 - .03, .03, .075, YD + WD / 2 + .20, .085, 'stein', ohne='h')            # Schlussstein

WA, HA, YKA = .98, 2.36, 1.98              # Haustür mit Oberlicht in geradem Steingewände, grün gestrichen
LA = bogen('gerade', -WA / 2, WA / 2, 0, HA)
b = K.teil('eg_tuer_b', 'eg', art='tuer', loch=LA, sitz=.14, gewicht=1.4, boden=1)
b.zug([(.15, 0), (.15, .045), (0, .045), (0, -.20)], LA[1:] + LA[:1], 'stein', zu=False)
b.scheibe(bogen('gerade', -WA / 2, WA / 2, 0, YKA), -.18, 'tuergruen')
b.scheibe(bogen('gerade', -WA / 2, WA / 2, YKA, HA), -.19, 'glas')
b.quader(-WA / 2, YKA - .045, -.18, WA / 2, YKA + .045, -.14, 'tuergruen', ohne='hlr')
for x in (-.16, .16):
    b.quader(x - .013, YKA + .045, -.19, x + .013, HA, -.175, 'tuergruen', ohne='hou')
for y0, y1 in ((.16, .80), (.94, YKA - .16)):
    b.quader(-WA / 2 + .12, y0, -.18, WA / 2 - .12, y1, -.164, 'tuergruen', ohne='h')
b.quader(.33, .95, -.18, .355, 1.09, -.12, 'eisen', ohne='h')
b.viereck((-WA / 2, .003, 0), (WA / 2, .003, 0), (WA / 2, .003, -.18), (-WA / 2, .003, -.18), 'stein')
b.quader(-WA / 2 - .26, -.14, 0, WA / 2 + .26, 0, .32, 'stein', ohne='hu')

WE, HE = .92, 1.22                         # Fenster im Steingewände mit Sohlbank
LE = bogen('gerade', -WE / 2, WE / 2, 0, HE)
b = K.teil('eg_fenster', 'eg', art='fenster', loch=LE, sitz=1.05, gewicht=5)
b.zug([(.13, 0), (.13, .04), (0, .04), (0, -.15)], LE, 'stein')
b.profil([(0, -.19), (.07, -.19), (.085, -.17), (.085, -.13), (0, -.13)], -WE / 2 - .17, WE / 2 + .17, 'stein', enden=True)
b.fenster(LE, .15, 'rahmen', 'glas', nx=2, ny=3, rb=.055, sb=.024)

WL, HL = 1.70, 1.95                        # Laden: Schaufenster in hölzernem Rahmen in der Holzfarbe des Hauses, darüber das Schriftbrett
LL = bogen('gerade', -WL / 2, WL / 2, 0, HL)
b = K.teil('eg_laden', 'eg', art='laden', loch=LL, sitz=.55, gewicht=1.6, breit=1)
b.zug([(.09, 0), (.09, .035), (0, .035), (0, -.12)], LL, 'ladenholz')
b.scheibe(LL, -.105, 'glas')
for x in (-.30, .30):
    b.quader(x - .035, 0, -.105, x + .035, HL, -.05, 'ladenholz', ohne='hou')
b.quader(-WL / 2, HL - .46, -.105, WL / 2, HL - .40, -.06, 'ladenholz', ohne='hlr')
b.profil([(0, -.15), (.08, -.15), (.10, -.13), (.10, -.09), (0, -.09)], -WL / 2 - .12, WL / 2 + .12, 'stein', enden=True)
b.quader(-WL / 2 - .12, HL + .035, 0, WL / 2 + .12, HL + .37, .05, 'ladenholz', ohne='h')
b.quader(-.58, HL + .10, .05, .58, HL + .30, .056, 'creme', ohne='h')

WT, YT, ST = 1.70, 1.66, .34               # Tor mit Stichbogen: Kellertor, Durchfahrt
LT = bogen('segment', -WT / 2, WT / 2, 0, YT, ST, n=6)
b = K.teil('eg_tor', 'eg', art='tor', loch=LT, sitz=.04, gewicht=.7, boden=1, breit=1)
b.zug([(.18, 0), (.18, .05), (.03, .05), (0, .02), (0, -.22)], LT[1:] + LT[:1], 'stein', zu=False)
b.scheibe(LT, -.20, 'tuerholz')
b.quader(-.014, 0, -.20, .014, YT + ST - .01, -.185, 'dunkel', ohne='hou')
for s in (-1, 1):
    for y in (.35, 1.35):
        b.quader(min(s * .08, s * (WT / 2 - .03)), y, -.20, max(s * .08, s * (WT / 2 - .03)), y + .055, -.188, 'eisen', ohne='h')
b.quader(-.08, YT + ST - .03, .03, .08, YT + ST + .20, .085, 'stein', ohne='h')

# ---------- Erdgeschoss in Fachwerk (Rahmenteile): Schwelle auf dem Bruchsteinsockel ----------
YSO = .40                                  # Höhe des Sockels
FE0, FE1 = 1.42, 2.52
LFE = bogen('gerade', -FS, FS, FE0, FE1)
b = K.teil('eg_fw_fenster', 'eg', art='fenster', rahmen=1, breite=BF, loch=LFE, gewicht=5)
b.quader(-BF / 2, 0, 0, BF / 2, YSO, .05, 'bruch', ohne='hu')
rahmenfeld(b, H=EH, y0=YSO, fx=FS, pw=PS, fy0=FE0, fy1=FE1, schwelle='bw', oben=True)
fenster(b, LFE, 2, 3)
kreuz(b, -FS, YSO + SW, FS, FE0 - .12)

b = K.teil('eg_fw_fenster_b', 'eg', art='fenster', rahmen=1, breite=BF, loch=LFE, gewicht=4)
b.quader(-BF / 2, 0, 0, BF / 2, YSO, .05, 'bruch', ohne='hu')
rahmenfeld(b, H=EH, y0=YSO, fx=FS, pw=PS, fy0=FE0, fy1=FE1, schwelle='bw', oben=True)
fenster(b, LFE, 2, 3)
pf(b, -.06, .06, YSO + SW, FE0 - .12, ohne='')

TX, TY0, TY1 = .50, .10, 2.26              # Haustür zwischen zwei Pfosten unter einem breiten Sturzbalken
LTF = bogen('gerade', -TX, TX, TY0, TY1)
b = K.teil('eg_fw_tuer', 'eg', art='tuer', rahmen=1, breite=BF, loch=LTF, gewicht=2, boden=1)
X = BF / 2
rg(b, -X, X, EH - RH, EH, ZR)
pf(b, -TX - PS, -TX, 0, EH - RH)
pf(b, TX, TX + PS, 0, EH - RH)
for s in (-1, 1):
    xa, xb = min(s * (TX + PS), s * X), max(s * (TX + PS), s * X)
    b.quader(xa, 0, 0, xb, YSO, .05, 'bruch', ohne='hu')
    rg(b, xa, xb, YSO, YSO + SW, ZR, ohne='ulro')
    pf(b, min(s * X, s * (X - PE)), max(s * X, s * (X - PE)), YSO + SW, EH - RH, ohne='l' if s < 0 else 'r')
    rg(b, min(s * (TX + PS), s * (X - PE)), max(s * (TX + PS), s * (X - PE)), FE0 - .12, FE0, ohne='lr')
rg(b, -TX, TX, TY1, TY1 + .19, ZB + .008)                                        # Sturzbalken
pf(b, -.06, .06, TY1 + .19, EH - RH)
b.laibung(LTF, .10, 'bs', unten=False)
b.scheibe(LTF, -.10, 'tuergruen')
for y0, y1 in ((TY0 + .14, .95), (1.09, TY1 - .14)):
    b.quader(-TX + .12, y0, -.10, TX - .12, y1, -.085, 'tuergruen', ohne='h')
b.quader(.34, 1.0, -.10, .365, 1.14, -.045, 'eisen', ohne='h')
b.quader(-TX - .12, 0, 0, TX + .12, TY0, .30, 'stein', ohne='hu')

# ---------- Bänder ----------
b = K.teil('sims', 'sims', breite=1.0)                                           # gekehltes Traufbrett auf dem Rähm
b.profil([(0, -.17), (.062, -.17), (.085, -.14), (.085, -.09), (.115, -.06), (.115, 0), (0, 0)], 0, 1.0, 'bw')
b = K.teil('sims_w', 'sims', breite=1.0, waende=['schiefer'])                    # weißes Traufgesims der Schieferhäuser
b.profil([(0, -.17), (.03, -.17), (.055, -.14), (.055, -.09), (.095, -.05), (.095, 0), (0, 0)], 0, 1.0, 'rahmen')
b = K.teil('sockel', 'sockel', breite=2.0, boden=1)                              # niedriger Bruchsteinsockel
b.profil([(0, 0), (.05, 0), (.05, YSO - .03), (.02, YSO), (0, YSO)], 0, 2.0, 'bruch')

# Balkenlage unter dem vorkragenden Geschoss: Balkenköpfe, dazwischen gekehlte Füllhölzer, unter jedem zweiten Kopf eine Knagge
b = K.teil('kragband', 'kragband', breite=1.0)
b.profil([(0, -.20), (.05, -.20), (.09, -.12), (KT + .02, -.035), (KT + .02, 0)], 0, 1.0, 'bw')     # Füllholz mit Kehle; deckt die Unterseite des vortretenden Geschosses ganz
for x in (.25, .75):
    b.quader(x - .085, -.19, 0, x + .085, -.02, KT - .012, 'bs', ohne='ho')
b.profil([(0, -.66), (.055, -.63), (.10, -.42), (KT - .05, -.19), (0, -.19)], .25 - .08, .25 + .08, 'bs', enden=True)   # Knagge: der Querschnitt schließt an der Wand, damit die Wangen voll sind

# ---------- Kronen: Fachwerkgiebel vor dem Dachgiebel, Schiefergiebel, Zwerchhaus ----------
FERN = 'f'
BK = 7.0
HK, RD, DT = BK / 2 * TAN, .20, 4.6        # Höhe des Giebels, Breite der Ortgangsparren, Tiefe des Dachstücks dahinter
CX = BK / 2


def giebelrand(b, mat, rd=RD, z=.09):
    """Die beiden Sparren am Giebelrand; gibt die Halbebenen zurück, die das Giebelfeld darunter begrenzen"""
    dx, dy = rd / SIN, rd / COS
    holz(b, [(0, 0), (dx, 0), (CX, HK - dy), (CX, HK)], z, mat or bmat(NEIG))
    holz(b, [(BK, 0), (CX, HK), (CX, HK - dy), (BK - dx, 0)], z, mat or bmat(-NEIG))
    return [(TAN, -1, TAN * dx), (-TAN, -1, -TAN * (BK - dx))]


def dachstueck(b, mat):
    """Zwei Dachflächen hinter dem Giebel, knapp unter dem Hauptdach: unter einem Satteldach unsichtbar, vor einem Walmdach wird daraus ein Quergiebel"""
    nflaeche(b, [(0, -.08, 0), (CX, HK - .08, 0), (CX, HK - .08, -DT), (0, -.08, -DT)], mat, (-SIN, COS, 0))
    nflaeche(b, [(BK, -.08, 0), (CX, HK - .08, 0), (CX, HK - .08, -DT), (BK, -.08, -DT)], mat, (SIN, COS, 0))


def gholz(b, x0, y0, x1, y1, G, z=ZB, mat=None):
    """Pfosten oder Riegel im Giebel: oben und unten (Pfosten) bzw. links und rechts (Riegel) stößt er an, am Giebelrand wird er schräg abgeschnitten"""
    steht = (y1 - y0) > (x1 - x0)
    if steht:
        holz(b, eck(x0, y0 - .2, x1, y1 + .2), z, mat or bmat(90), [*G, (0, 1, y0), (0, -1, -y1)])
    else:
        holz(b, eck(x0 - .2, y0, x1 + .2, y1), z, mat or bmat(0), [*G, (1, 0, x0), (-1, 0, -x1)], naht=[(0, 1, y1)])


def fachwerkgiebel(name, art, **meta):
    b = K.teil(name, 'krone', breite=BK, gleich=1, **meta)
    G = giebelrand(b, None)
    dachstueck(b, 'dachfern')
    YA, YB = .22, 2.30                     # Schwelle, Kehlbalken
    holz(b, eck(0, 0, BK, YA), .07, bmat(0), naht=[(0, 1, 0), (0, 1, YA)])
    holz(b, eck(0, YB, BK, YB + .18), .062, bmat(0), G, naht=[(0, 1, YB + .18)])
    BR, STZ = (.95, 1.07), (1.95, 2.07)    # Brust- und Sturzriegel des unteren Giebelgeschosses
    pfosten = [(-.09, .09), (.75, .88), (1.62, 1.75), (2.47, 2.60)]
    for i, (xa, xb) in enumerate(pfosten):
        for s in ((1,) if i == 0 else (-1, 1)):
            gholz(b, CX + min(s * xa, s * xb), YA, CX + max(s * xa, s * xb), YB, G)
    for s in (-1, 1):
        for xa, xb in ((.09, .75), (.88, 1.62), (1.75, 2.47), (2.60, 3.6)):
            for ya, yb in (BR, STZ):
                gholz(b, CX + min(s * xa, s * xb), ya, CX + max(s * xa, s * xb), yb, G)
        blendfenster(b, CX + min(s * .09, s * .75), BR[1], CX + max(s * .09, s * .75), STZ[0], 2, 2)
        x0, x1 = CX + min(s * .88, s * 1.62), CX + max(s * .88, s * 1.62)
        if art == 'franken':               # Fußstreben zu den Fensterpfosten, kurze Streben außen
            strebe(b, (CX + s * 1.56, YA), (CX + s * .88, 1.93), feld(x0, YA, x1, YB), .14, ZS)
            strebe(b, (CX + s * 1.75, YA), (CX + s * 2.47, BR[0]), feld(CX + min(s * 1.75, s * 2.47), YA, CX + max(s * 1.75, s * 2.47), BR[0]), .12, ZS)
        else:                              # Andreaskreuze unter den Fenstern und im Feld daneben
            kreuz(b, CX + min(s * .09, s * .75), YA, CX + max(s * .09, s * .75), BR[0])
            kreuz(b, x0, YA, x1, BR[0])
    # oberes Giebelgeschoss: Ladeluke zwischen zwei Pfosten, darüber Hahnenbalken und Firstpfosten
    YC, YL = YB + .18, 3.50
    for s in (-1, 1):
        gholz(b, CX + min(s * .36, s * .49), YC, CX + max(s * .36, s * .49), HK, G)
        gholz(b, CX + min(s * .49, s * 2), YC + .52, CX + max(s * .49, s * 2), YC + .63, G)
        if art == 'franken':
            strebe(b, (CX + s * 1.15, YC), (CX + s * .49, YC + .50), [*G, *feld(CX + min(s * .49, s * 2), YC, CX + max(s * .49, s * 2), YC + .52)], .11, ZS)
    gholz(b, CX - .36, YL, CX + .36, YL + .12, G)
    gholz(b, CX - .065, YL + .12, CX + .065, HK, G)
    b.viereck((CX - .36, YC, .014), (CX + .36, YC, .014), (CX + .36, YL, .014), (CX - .36, YL, .014), 'tuerholz')    # Ladeluke aus Bohlen
    b.quader(CX - .012, YC, .014, CX + .012, YL, .022, 'dunkel', ohne='hou')
    if art != 'franken':                   # Kranbalken mit kleinem Schutzdach über der Luke
        b.quader(CX - .08, YL + .14, 0, CX + .08, YL + .30, .85, bmat(90), ohne='h')
        b.quader(CX - .012, YL - .08, .70, CX + .012, YL + .14, .74, 'eisen', ohne='o')
        for s in (-1, 1):
            nflaeche(b, [(CX, YL + .62, 0), (CX, YL + .62, .98), (CX + s * .42, YL + .32, .98), (CX + s * .42, YL + .32, 0)], 'dachz', (s * .6, .8, 0))
            nflaeche(b, [(CX, YL + .62, 0), (CX, YL + .62, .98), (CX + s * .42, YL + .32, .98), (CX + s * .42, YL + .32, 0)], bmat(0), (-s * .6, -.8, 0))
    return b


fachwerkgiebel('krone_fr', 'franken', gewicht=1)
fachwerkgiebel('krone_st', 'stock', gewicht=1)

b = K.teil('krone_sf', 'krone', breite=BK, gleich=1, gewicht=1)                  # verschieferter Giebel mit weißen Ortgangbrettern und zwei kleinen Fenstern
giebelrand(b, 'rahmen', rd=.15, z=.075)
dachstueck(b, 'schieferfern')
b.flaeche([(0, 0, .03), (BK, 0, .03), (CX, HK, .03)], 'schieferm')
b.quader(0, 0, .03, BK, .13, .065, 'rahmen', ohne='h')
for x0, y0, x1, y1 in ((CX - 1.25, .95, CX - .45, 1.95), (CX + .45, .95, CX + 1.25, 1.95), (CX - .32, 2.75, CX + .32, 3.45)):
    blendfenster(b, x0, y0, x1, y1, 2, 2, z=.04)
    b.quader(x0 - .07, y0 - .07, .03, x1 + .07, y0, .075, 'rahmen', ohne='h')
    b.quader(x0 - .07, y1, .03, x1 + .07, y1 + .08, .08, 'rahmen', ohne='h')
    for xa, xb in ((x0 - .07, x0), (x1, x1 + .07)):
        b.quader(xa, y0, .03, xb, y1, .07, 'rahmen', ohne='hou')

# Zwerchhaus: Giebelhäuschen in der Flucht der Fassade mit eigenem Satteldach, das ins Hauptdach läuft; im Giebel Ladeluke und Kranbalken. Wird gereiht (reihen=1), eines je Stück
BZ, HWZ, HZ = 6.4, 1.35, 1.75              # Länge eines Stücks, halbe Breite des Häuschens, Höhe seiner Wand über der Traufe
CZ, HG2 = BZ / 2, 1.35 * TAN
b = K.teil('krone_zwerch', 'krone', breite=BZ, reihen=1, gewicht=1)
b.flaeche([(CZ - HWZ, 0, 0), (CZ + HWZ, 0, 0), (CZ + HWZ, HZ, 0), (CZ, HZ + HG2, 0), (CZ - HWZ, HZ, 0)], 'putzw')
rg(b, CZ - HWZ, CZ + HWZ, 0, .18, ZR, ohne='uo')
rg(b, CZ - HWZ, CZ + HWZ, HZ - .16, HZ, ZR, ohne='o')
for xa, xb in ((-HWZ, -HWZ + .14), (-.55, -.42), (.42, .55), (HWZ - .14, HWZ)):
    pf(b, CZ + xa, CZ + xb, .18, HZ - .16)
for xa, xb in ((-HWZ + .14, -.55), (-.42, .42), (.55, HWZ - .14)):
    rg(b, CZ + xa, CZ + xb, .70, .81)
blendfenster(b, CZ - .42, .81, CZ + .42, HZ - .16, 2, 2)
for s in (-1, 1):
    strebe(b, (CZ + s * (HWZ - .14), .18), (CZ + s * .55, .70), feld(CZ + min(s * .55, s * (HWZ - .14)), .18, CZ + max(s * .55, s * (HWZ - .14)), .70), .11, ZS)
dz, dyz = .16 / SIN, .16 / COS
GZ = [(TAN, -1, TAN * (CZ - HWZ + dz) - HZ), (-TAN, -1, -TAN * (CZ + HWZ - dz) - HZ)]
holz(b, [(CZ - HWZ, HZ), (CZ - HWZ + dz, HZ), (CZ, HZ + HG2 - dyz), (CZ, HZ + HG2)], .085, bmat(NEIG))
holz(b, [(CZ + HWZ, HZ), (CZ, HZ + HG2), (CZ, HZ + HG2 - dyz), (CZ + HWZ - dz, HZ)], .085, bmat(-NEIG))
for s in (-1, 1):
    holz(b, eck(CZ + min(s * .27, s * .38), HZ - .2, CZ + max(s * .27, s * .38), HZ + HG2), ZB, bmat(90), [*GZ, (0, 1, HZ)])
holz(b, eck(CZ - 1.6, HZ + .78, CZ + 1.6, HZ + .89), ZB + .006, bmat(0), GZ, naht=[(0, 1, HZ + .89)])
b.viereck((CZ - .27, HZ, .014), (CZ + .27, HZ, .014), (CZ + .27, HZ + .78, .014), (CZ - .27, HZ + .78, .014), 'tuerholz')
b.quader(CZ - .07, HZ + .92, 0, CZ + .07, HZ + 1.06, .75, bmat(90), ohne='h')        # Kranbalken
b.quader(CZ - .012, HZ + .74, .62, CZ + .012, HZ + .92, .66, 'eisen', ohne='o')
YF, UZ, VZ = HZ + HG2, .20, .13            # First, seitlicher Überstand des Dächleins, Überstand vorn
for s in (-1, 1):
    x = CZ + s * HWZ
    nflaeche(b, [(x, -.1, 0), (x, HZ - .3, -HZ / TAN - .25), (x, HZ, -HZ / TAN - .25), (x, HZ, 0)], 'putzw', (s, 0, 0))                # Wange
    xe, ye = CZ + s * (HWZ + UZ), HZ - UZ * TAN + .03
    nflaeche(b, [(xe, ye, VZ), (CZ, YF + .03, VZ), (CZ, YF + .03, -YF / TAN - .3), (xe, ye, -ye / TAN - .3)], 'dachz', (s * SIN, COS, 0))
    nflaeche(b, [(xe, ye - .03, VZ), (x, HZ - .03, VZ), (x, HZ - .03, -HZ / TAN), (xe, ye - .03, -ye / TAN)], bmat(0), (-s * SIN, -COS, 0))   # Untersicht des Überstands
    nflaeche(b, [(xe, ye - .03, VZ), (xe, ye, VZ), (xe, ye, -ye / TAN - .1), (xe, ye - .03, -ye / TAN - .1)], bmat(0), (s, 0, 0))

# ---------- Dach ----------
b = K.teil('dach_kamin', 'dach', art='kamin', gewicht=3, nur='schraeg')          # gemauerter Kamin mit Abdeckplatte und zwei Tonhauben
b.quader(-.27, -.8, -.27, .27, 1.45, .27, 'klinker', ohne='uo')
b.quader(-.33, 1.45, -.33, .33, 1.53, .33, 'stein')
for x in (-.12, .12):
    b.dreh([(.085, 1.53), (.075, 1.80), (.10, 1.82), (.0, 1.90)], x, 0, 6, 'ton')

b = K.teil('dach_gaube', 'dach', art='gaube', gewicht=1, neigung=NEIG)           # Schleppgaube: Ursprung auf der Dachfläche, Front knapp davor, der Körper läuft ins Dach
GW, ZF, GT = 1.24, .26, math.tan(math.radians(26))
YR = -TAN * ZF
YTG = YR + 1.20
ZBG = -(YTG + GT * ZF) / (TAN - GT)
YBG = -TAN * ZBG
FW, FH, FY = .80, .78, YR + .24
LG = [(-FW / 2, FY), (FW / 2, FY), (FW / 2, FY + FH), (-FW / 2, FY + FH)]
for x0, x1, y0, y1 in ((-GW / 2, -FW / 2, YR - .12, YTG), (FW / 2, GW / 2, YR - .12, YTG), (-FW / 2, FW / 2, YR - .12, FY), (-FW / 2, FW / 2, FY + FH, YTG)):
    b.viereck((x0, y0, ZF), (x1, y0, ZF), (x1, y1, ZF), (x0, y1, ZF), bmat(90 if x1 - x0 < .3 else 0))
b.zug([(0, ZF), (0, ZF - .05)], LG, 'rahmen')
b.fenster(LG, -(ZF - .05), 'rahmen', 'glas', nx=2, ny=2, rb=.05, sb=.022)
for s in (-1, 1):
    x = s * GW / 2
    nflaeche(b, [(x, YR - .12, ZF), (x, YBG - .6, ZBG), (x, YBG, ZBG), (x, YTG, ZF)], 'putzw', (s, 0, 0))
DX, DZ = GW / 2 + .09, ZF + .14
Y0 = YTG + .03 - .14 * GT
b.viereck((-DX, Y0, DZ), (DX, Y0, DZ), (DX, YBG + .04, ZBG - .04), (-DX, YBG + .04, ZBG - .04), 'dachz')
b.viereck((-DX, Y0 - .06, DZ), (DX, Y0 - .06, DZ), (DX, Y0, DZ), (-DX, Y0, DZ), bmat(0))
b.viereck((DX, Y0 - .06, DZ), (-DX, Y0 - .06, DZ), (-DX, YTG - .03, ZF), (DX, YTG - .03, ZF), bmat(0))
for s in (-1, 1):
    nflaeche(b, [(s * DX, Y0 - .06, DZ), (s * DX, YBG - .02, ZBG - .04), (s * DX, YBG + .04, ZBG - .04), (s * DX, Y0, DZ)], bmat(0), (s, 0, 0))

FERN = ''

# ---------- Anbauten ----------
b = K.teil('anbau_schild', 'anbau', hoehe=2.62, anteil=.13)                      # Ausleger: schmiedeeiserner Arm mit hängendem Schild quer zur Wand
b.quader(-.014, 0, 0, .014, .028, .95, 'eisen', ohne='h')
for dx in (-.014, .014):
    q = [(dx, -.50, 0), (dx, -.47, 0), (dx, 0, .62), (dx, 0, .58)]
    nflaeche(b, q, 'eisen', (dx, 0, 0))
b.viereck((-.014, -.50, 0), (.014, -.50, 0), (.014, 0, .58), (-.014, 0, .58), 'eisen')
for s in (-1, 1):
    nflaeche(b, [(s * .012, -.52, .40), (s * .012, -.52, .90), (s * .012, -.08, .90), (s * .012, -.08, .40)], 'gold', (s, 0, 0))
    nflaeche(b, [(s * .014, -.46, .46), (s * .014, -.46, .84), (s * .014, -.14, .84), (s * .014, -.14, .46)], 'dunkel', (s, 0, 0))
    b.quader(-.008, -.08, .45 if s < 0 else .83, .008, 0, .47 if s < 0 else .85, 'eisen', ohne='ou')

b = K.teil('anbau_lampe', 'anbau', hoehe=2.75, anteil=.06)                       # Wandlaterne an schmiedeeisernem Arm
b.quader(-.012, 0, 0, .012, .03, .42, 'eisen', ohne='h')
b.quader(-.012, -.22, 0, .012, -.19, .03, 'eisen', ohne='h')
nflaeche(b, [(-.012, -.19, .03), (-.012, -.21, .03), (-.012, 0, .40), (-.012, .0, .37)], 'eisen', (-1, 0, 0))
nflaeche(b, [(.012, -.19, .03), (.012, -.21, .03), (.012, 0, .40), (.012, .0, .37)], 'eisen', (1, 0, 0))
b.dreh([(.0, -.34), (.07, -.32), (.10, -.10), (.11, -.08), (.03, -.02), (.0, -.02)], 0, .40, 6, 'glas')
b.dreh([(.11, -.08), (.12, -.07), (.04, .0), (.0, .0)], 0, .40, 6, 'eisen')

b = K.teil('anbau_blumen', 'anbau', platz='fenster', hoehe=.0, anteil=.22, geschosse='alle')   # Geranienkasten an Fenstern, die kein Rahmenteil sind
blumen(b, -.42, .42, -.09, .05)


# ---------- Kachelbare Flächen: eigene Dateien mit dem Vorsatz fachwerk_, damit sie mit keinem anderen Bausatz zusammenstoßen ----------
def kachel(schluessel, tex, breite, n=1024, hell=None, satt=1., farbe=None, orm=False, kontrast=1.):
    name = 'fachwerk_' + schluessel
    lin = von_srgb(lade(K._tex(tex, 'color'), n)[:, :, :3])
    if hell:
        lin = lin / np.maximum(lin.reshape(-1, 3).mean(0), .02) * hell
    if kontrast != 1:                      # Flecken und Adern des Fotos dämpfen: Abstand zur mittleren Farbe verkleinern
        m = lin.reshape(-1, 3).mean(0)
        lin = np.clip(m + (lin - m) * kontrast, 0, None)
    if satt != 1:
        g = lin.mean(2, keepdims=True)
        lin = g + (lin - g) * satt
    if farbe:
        lin = lin * np.array(farbe, np.float32)
    c = nach_srgb(lin)
    schreibe(os.path.join(K.aus, name + '_c.webp'), c, 88)
    schreibe(os.path.join(K.aus, name + '_c_k.webp'), halb(c), 86)
    e = {'c': name + '_c.webp', 'c_k': name + '_c_k.webp', 'breite': breite}
    pn = K._tex(tex, 'normal')
    if pn:
        schreibe(os.path.join(K.aus, name + '_n.webp'), lade(pn, n, True)[:, :, :3], 92)
        e['n'] = name + '_n.webp'
    if orm:
        o = np.ones((n, n, 3), np.float32)
        pa, pr = K._tex(tex, 'ao'), K._tex(tex, 'rough')
        if pa:
            o[:, :, 0] = lade(pa, n, True)[:, :, 0]
        if pr:
            o[:, :, 1] = lade(pr, n, True)[:, :, 0]
        o[:, :, 2] = 0
        schreibe(os.path.join(K.aus, name + '_orm.webp'), o, 90)
        e['orm'] = name + '_orm.webp'
    K.kacheln[schluessel] = e


if not PROBE:
    kachel('wand', 'medieval_wall_01', 2.0, hell=.82, satt=.4, kontrast=.38)      # buckliger alter Kalkputz der Gefache, fast farblos: die Hausfarbe kommt von der Seite
    kachel('stein', 'sandstone_blocks_05', 3.0, hell=.70, satt=.6, kontrast=.75)   # bossierte Sandsteinquader fürs Erdgeschoss
    kachel('dach', 'clay_roof_tiles_02', 2.5, orm=True, satt=.72, farbe=(.78, .76, .78))              # handgestrichene Biberschwänze, fleckig rot bis braun
    kachel('schiefer', 'roof_slates_03', 3.0, orm=True)              # dunkler Schiefer in Reihen: Dach und Wandbehang
    K.kacheln['schieferwand'] = dict(K.kacheln['schiefer'], breite=2.4)
    K.kacheln['schieferwand'].pop('orm', None)

# ---------- Regeln ----------
WETTER = {'abplatzen': 0, 'feucht': .3, 'algen': .2, 'flecken': .4}
STEIN = {'name': 'stein', 'kachel': 'stein', 'nur': 'eg', 'abplatzen': 0, 'feucht': .45, 'algen': .35, 'flecken': .5, 'farben': ['#d8ccb6', '#cdbfa6', '#c9a595', '#bfb5a4', '#d2b9a0']}
SCHIEFER = {'name': 'schiefer', 'kachel': 'schieferwand', 'abplatzen': 0, 'feucht': .1, 'algen': .1, 'flecken': .2, 'farben': ['#ffffff', '#e4e8ee', '#d6d9de'], 'familien': ['schiefer'], 'eg': 'stein', 'egAnteil': .6}
WEISS = ['#f1ece0', '#ece5d3', '#f4f1e8', '#efe6d2', '#f2eee2', '#e8dfc8', '#eae2cf']
OCKER = ['#e6d6ae', '#dcc692', '#e3d9c2', '#d9c9a0', '#e9d9b8']
HOLZ = ['#4a3324', '#3e2b1f', '#54392a', '#382a22', '#473528', '#5a3d2a', '#5c2d26', '#653129', '#3b3632', '#4e4a44']   # Eiche dunkel bis mittel, Ochsenblut, Grauschwarz


def regeln(steinfam, holzfam, wand, akzent, dach, **anders):
    """steinfam: Fensterfamilien über massivem Erdgeschoss; holzfam: Familien, deren Fachwerk bis auf den Sockel reicht"""
    r = {
        'feld': [1.75, 2.35], 'geschoss': GH, 'erdgeschoss': EH, 'rand': 0,
        'wand': {'name': 'putz', 'kachel': 'wand', **WETTER, 'familien': steinfam, 'eg': 'stein', 'egAnteil': .7},
        'waende': [{'name': 'holz', 'kachel': 'wand', **WETTER, 'familien': holzfam}, STEIN],
        'farben': {'wand': wand, 'akzent': akzent},
        'dach': {'form': 'sattel', 'neigung': NEIG, 'ueberstand': UEBER, 'ortgang': .28, 'kachel': 'dach', 'farbe': '#ffffff', 'kamine': .9, 'gauben': {'anteil': .3, 'abstand': 3.2, 'hoch': .32}, **dach},
        'haus': {'breite': [5.5, 8.5], 'traufsprung': 1.4},
        'vorkrag': {'anteil': .6, 'tiefe': KT, 'ab': 1, 'max': 2},
        'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 1, 'symmetrie': .5,
        'tueren': {'abstand': 9, 'mitte': .4, 'wand': 2.4}, 'hof': {'fenster': .65}, 'brandwand': {'farbe': '#d6d0c2'},
    }
    r.update(anders)
    return r


ZIEGEL = ['#ffffff', '#ead6ca', '#d6bfb2', '#c2ada2', '#f0dfd0', '#b9a79d']
K.regeln = regeln(['franken', 'stock'], ['schlicht'], WEISS + WEISS + OCKER, HOLZ, {'zurStrasse': 1, 'farben': ZIEGEL})


# ---------- Probe: rohe Teile ohne Backen, Flächen ----------
def probe(pfad, nur=None):
    """Rendert die rohen Teile mit ihren Materialien vor einer hellen Wand; Rahmenteile stehen Feld an Feld"""
    from mathutils import Vector
    sc = K.sc
    teile = [t for t in K.teile if not nur or t.name in nur]
    reihen = [[t for t in teile if t.rolle == 'og'], [t for t in teile if t.rolle == 'eg'], [t for t in teile if t.rolle == 'krone'], [t for t in teile if t.rolle not in ('og', 'eg', 'krone')]]
    y, xmax = 0., 1.
    for reihe in [r for r in reihen if r]:
        x, h = 0., 0.
        for t in reihe:
            lo, hi = t.grenzen()
            ob = K._objekt(t, 0)
            ob.location = (x - lo[0], 0, y - lo[1])
            x += hi[0] - lo[0] + (0 if t.meta.get('rahmen') else .5)
            h = max(h, hi[1] - lo[1])
        xmax, y = max(xmax, x), y + h + .7
    bm_ = bpy.data.meshes.new('wand')
    bm_.from_pydata([(-2, .5, -2), (xmax + 2, .5, -2), (xmax + 2, .5, y + 2), (-2, .5, y + 2)], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new('wandp'); m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.78, .72, .58, 1)
    m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9
    bm_.materials.append(m)
    sc.collection.objects.link(bpy.data.objects.new('wand', bm_))
    w = sc.world; w.use_nodes = True
    sky = w.node_tree.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA'; sky.sun_elevation = R_(46); sky.sun_rotation = R_(205); sky.sun_intensity = .35
    w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes['Background'].inputs[0]); w.node_tree.nodes['Background'].inputs[1].default_value = .25
    cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera')); cam.data.type = 'ORTHO'
    cam.data.ortho_scale = max(xmax, y * 16 / 9) * 1.04
    richt = Vector((float(os.environ.get('RAMPE_BLICK', '.35')), -1, .18)).normalized()
    cam.location = Vector((xmax / 2, 0, y / 2 - .3)) + richt * 60
    cam.rotation_euler = (-richt).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(cam); sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.view_settings.exposure = -1.2
    sc.render.filepath = pfad; sc.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True)
    print('Probe:', pfad)


def flaechen():
    """Druckt, wie viel Oberfläche jedes Teil und jedes Material in den Atlas bringt (mit der Dichte gewichtet), und die Dreiecke"""
    mi = {m['i']: (n, m.get('dichte', 1.)) for n, m in K.mats.items()}
    jem, ges, dr = {}, 0., 0
    for t in K.teile:
        v, roh, gew = np.array(t.v, float), 0., 0.
        for idx, m, _ in t.f:
            q = v[idx]
            fl = sum(np.linalg.norm(np.cross(q[i] - q[0], q[i + 1] - q[0])) for i in range(1, len(q) - 1)) / 2
            roh += fl; gew += fl * mi[m][1] ** 2
            jem[mi[m][0]] = jem.get(mi[m][0], 0.) + fl * mi[m][1] ** 2
        n = sum(len(f[0]) - 2 for f in t.f)
        ges += gew; dr += n
        print('  %-18s %6.1f m2  gewichtet %5.1f  %4d Dreiecke' % (t.name, roh, gew, n))
    print('Material:', ' '.join('%s %.1f' % (n, f) for n, f in sorted(jem.items(), key=lambda x: -x[1])))
    print('%d Teile, %d Dreiecke, gewichtete Fläche %.1f m2: bei 65 %% Füllung %.0f Punkte je Meter im 2048er Atlas' % (len(K.teile), dr, ges, 2048 * math.sqrt(.65 / ges)))


R_ = math.radians
flaechen()
if PROBE:
    if PROBE != '2' and len(a) > 2:
        probe(a[2], NUR.split(',') if NUR else None)
    sys.exit(0)

# Hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser
K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1]))
K.fertig(None)


# ---------- Spielarten: dieselben Teile und Bilder (fachwerk.glb), andere Auswahl, Gewichte und Regeln ----------
os.replace(os.path.join(K.aus, 'fachwerk.json'), os.path.join(K.aus, 'fachwerk_alle.json'))
ALLE = json.load(open(os.path.join(K.aus, 'fachwerk_alle.json'), encoding='utf-8'))
FAM = {}
for t in ALLE['teile']:
    if t['rolle'] == 'og':
        FAM.setdefault(t['familie'], []).append(t)
MASSIV = ['eg_tuer', 'eg_tuer_b', 'eg_fenster', 'eg_laden', 'eg_tor']
HOLZEG = ['eg_fw_fenster', 'eg_fw_fenster_b', 'eg_fw_tuer']
IMMER = ['sockel', 'kragband', 'dach_kamin', 'dach_gaube', 'anbau_schild', 'anbau_lampe', 'anbau_blumen']


def spielart(name, familien, steinfam, holzfam, kronen, regeln_, kacheln, dazu=()):
    """familien: {Familie: Faktor aufs Gewicht}; kronen: {Teil: {Angaben}}; dazu: [(Teil, {Angaben})] weitere Teile, etwa ein Fenster unter anderem Familiennamen"""
    nach = {t['name']: t for t in ALLE['teile']}
    teile = []
    for f, faktor in familien.items():
        for t in FAM[f]:
            teile.append(dict(t, gewicht=round(t['gewicht'] * faktor, 3)))
    teile += [dict(nach[n], **anders) for n, anders in dazu]
    teile += [dict(nach[n], familien=steinfam) for n in MASSIV if steinfam]
    teile += [dict(nach[n], familien=holzfam) for n in HOLZEG if holzfam]
    teile += [dict(nach['sims'], waende=['putz', 'holz'])] + ([nach['sims_w']] if 'schiefer' in familien else [])
    teile += [dict(nach[n], **anders) for n, anders in kronen.items()]
    teile += [nach[n] for n in IMMER]
    js = dict(ALLE, name=name, regeln=regeln_, teile=teile, kacheln={k: ALLE['kacheln'][k] for k in kacheln})
    if name != 'fachwerk':
        js['glb'] = 'fachwerk'
    json.dump(js, open(os.path.join(K.aus, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(teile), sum(t['dreiecke'] for t in teile)))


# Giebel zur Straße: Franken, Hessen, Mittelrhein, Schwaben
spielart('fachwerk', {'franken': 1.2, 'schlicht': .8, 'stock': .5}, ['franken', 'stock'], ['schlicht'],
         {'krone_fr': dict(familien=['franken', 'schlicht']), 'krone_st': dict(familien=['stock', 'schlicht'])}, K.regeln, ['wand', 'stein', 'dach'])

# Traufe zur Straße: Niedersachsen, Harz, Westfalen. Fachwerk meist bis auf den Sockel, Zwerchhäuser, dazu einzelne verschieferte Häuser
r = regeln(['franken', 'schiefer'], ['stock', 'schlicht'], WEISS + OCKER + ['#dfd3bd', '#d3c8b4'], HOLZ + ['#4f5a4e', '#5a2b25'], {'farben': ZIEGEL, 'gauben': {'anteil': .5, 'abstand': 3.0, 'hoch': .32}, 'kamine': 1.1},
           krone=.5, haus={'breite': [6, 11], 'traufsprung': 1.2}, vorkrag={'anteil': .75, 'tiefe': KT, 'ab': 1, 'max': 2})
r['waende'].append(dict(SCHIEFER))
spielart('fachwerk_trauf', {'stock': 1.3, 'schlicht': .8, 'franken': .35, 'schiefer': .22}, ['franken', 'schiefer'], ['stock', 'schlicht'], {'krone_zwerch': {}}, r, ['wand', 'stein', 'dach', 'schieferwand'])

# Schiefer: Bergisches Land, Siegerland, Sauerland, Oberharz, Mosel. Schwarzes Fachwerk auf Weiß neben ganz verschieferten Häusern, Schieferdächer, Schiefergiebel
r = regeln(['schiefer', 'stock'], ['schlicht'], ['#f4f2ec', '#f1eee6', '#efece2', '#f6f4ee', '#ebe7dc'], ['#2e2a27', '#262321', '#33302c', '#3a2c24', '#2a2826'], {'zurStrasse': 1, 'kachel': 'schiefer', 'farben': ['#ffffff', '#e6e9ee', '#d2d6dc']},
           vorkrag={'anteil': .35, 'tiefe': KT, 'ab': 1, 'max': 1}, krone=.9)
r['waende'].append(dict(SCHIEFER, gewicht=1))
spielart('fachwerk_schiefer', {'schiefer': 1.5, 'schlicht': .7, 'stock': .4}, ['schiefer', 'stock'], ['schlicht'], {'krone_sf': {}}, r, ['wand', 'stein', 'schiefer', 'schieferwand'])

# Elsass, Baden, Pfalz, Nordfrankreich: kräftige Gefachfarben, Läden, Blumen
BUNT = ['#f0ead8', '#ecdfa4', '#e5c36c', '#dca058', '#d9907c', '#c96a58', '#a9c0d6', '#7fa3c4', '#b9cfa2', '#e8d2b0', '#efe3c0', '#d7b08e']
r = regeln(['elsass'], ['schlicht'], BUNT, ['#3e2b1f', '#4a3324', '#352a24', '#2f2a27', '#54392a', '#402820'], {'zurStrasse': 1, 'farben': ['#ffffff', '#ecd2c2', '#d6b6a6', '#f6dcc8']},
           vorkrag={'anteil': .45, 'tiefe': KT, 'ab': 1, 'max': 2}, symmetrie=.4)
r['wand']['egAnteil'] = .35
spielart('fachwerk_elsass', {'elsass': 1.4, 'schlicht': .5}, ['elsass'], ['schlicht'], {'krone_fr': {}, 'krone_st': dict(gewicht=.5)}, r, ['wand', 'stein', 'dach'], dazu=[('og_fr_mann', dict(familie='elsass', gewicht=1.8))])
os.remove(os.path.join(K.aus, 'fachwerk_alle.json'))

# ---------- Vorschau ----------
if len(a) > 2:
    for t in K.teile:
        if t.name == 'sims_w':
            t.rolle = 'aus'
    K.vorschau(a[2], reihen=[['eg_fw_fenster', 'eg_fw_tuer', 'eg_fw_fenster_b', 'eg_tuer', 'eg_fenster', 'eg_tuer_b', 'eg_fenster', 'eg_tor'],
                             ['og_st_a', 'og_st_kreuz', 'og_st_fuss', 'og_fr_a', 'og_fr_kreuz', 'og_fr_mann', 'og_el_a', 'og_el_raute'],
                             ['og_st_fuss', 'og_st_a', 'og_st_kreuz', 'og_sl_a', 'og_sl_strebe', 'og_sl_a', 'og_sf_a', 'og_sf_b']],
              wand=(.82, .76, .62), akzent=(.060, .034, .022), feld=BF)
