# Bausatz Anden. Ein Backlauf (ein Bildsatz), daraus drei Spielarten (je eine JSON und GLB):
#   anden        Stadt im Hochland (Cusco, Quito, Altstadt von Bogotá): gekalkte Lehmmauern auf Inkastein, blaue Türen und geschnitzte
#                Holzbalkone unter eigenem Ziegeldach, kleine tiefe Fenster, flach geneigte Ziegeldächer mit Tonstieren
#   anden_dorf   Dorf in der Höhe: Lehmziegel auf Bruchsteinfuß, Brettertüren, kleine Luken, rostiges Wellblech mit Steinen beschwert
#   anden_mauer  Terrassen- und Inkamauern für schmale Grundrisse: nur Stein mit einzelnen trapezförmigen Nischen, oben offen
# Welche Spielart wo: anden ist die Vorgabe der Region. anden_dorf außerhalb der Städte (Zufahrt nach Machu Picchu, Dörfer) und für Häuser
# bis etwa 6 m am Stadtrand. anden_mauer für schmale Grundrisse (kleinste Seite unter etwa 2.5 m) und alles, was die Karte als Mauer führt.
# Aufruf: blender -b --factory-startup -P anden.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
# RAMPE_PROBE=1: nur die rohen Teile rendern (ohne Backen), RAMPE_NUR=name,name: nur diese Teile. RAMPE_CPU=1: auf dem Prozessor backen.
# Die Hilfen (Laub, Ziegeldächer, eigene Kachelnamen, Spielarten) kommen aus lateinamerika.py im selben Ordner
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rampe import Bausatz, argumente, bogen
from lateinamerika import DRECK, PROBE, T, abschluss, busch, kachel, kette, klumpen, laub, nagelholz, pultdach, rechteck, rohr, sparren, stab3, stange

R = math.radians
a = argumente()
ERDE = (.21, .15, .10)     # auf 3400 m ist der Schmutz heller Lehmstaub, kein Ruß
LEHM = (1.22, .95, .70)    # Farbe des Lehms über dem farblos gestellten Foto
STEIN = (1.07, 1., .90)    # Andesit: dunkles, leicht warmes Grau


# ---------- Eigene Materialien ----------
def schnitz(K, name, raster=.23, tint='akzent'):
    """Geschnitzte Brüstung: Felder mit erhabener Raute und Knopf, gestrichen wie das übrige Holz"""
    k = K._neu(name, tint, 1.)
    c = k.farbmal(k.bild(K._tex('PaintedWood009C', 'color'), 1.1), tuple(float(.74 / max(x, .02)) for x in K._mittel('PaintedWood009C')))
    fx = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.plus(k.x, k.z), raster)), .5))
    fy = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, raster)), .5))
    raute = k.plus(fx, fy)                                                                      # 0 in der Feldmitte, 1 in der Ecke
    h = k.plus(k.spanne(raute, .44, .36, 0, 1), k.mal(k.spanne(raute, .17, .11, 0, 1), .8))      # Raute, darauf ein Knopf
    nut = k.spanne(k.math('MAXIMUM', fx, fy), .45, .48, 0, 1)                                    # Nut zwischen den Feldern
    h = k.math('SUBTRACT', h, nut)
    c = k.farbmal(c, k.vek(*[k.spanne(h, -1, 1.8, .42, 1.12)] * 3))
    c, r, nrm = K._altern(k, c, .65, .6, .08, .2, 0, DRECK, .003, .5, (.30, .22, .15))
    k.fertig(c, r, k.relief(h, 1., .014, nrm))


def manta(K, name):
    """Gewebte Decken: schmale Streifen in Rot, Pink, Orange und Violett, dazwischen dunkle Fäden"""
    k = K._neu(name, None, .7)
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
    k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', k.y, .045)), 0., 0.))
    c = k.mix(.62, w.outputs['Color'], (.52, .03, .07))
    faden = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, .18)), .5)), .44, .47, 0, 1)
    c = k.mix(faden, c, (.02, .02, .03))
    c, r, nrm = K._altern(k, c, .9, .4, .12, .15, 0, ERDE, 0, 0, None)
    k.fertig(c, r, nrm)


def stier(b, x, z, mat, s=1., nach=1):
    """Tonstier (torito de Pucará): gedrungener Leib, gesenkter Kopf, Hörner. nach: Blickrichtung entlang x"""
    q = lambda x0, y0, z0, x1, y1, z1, **kw: b.quader(x + min(x0 * nach, x1 * nach) * s, y0 * s, z + z0 * s, x + max(x0 * nach, x1 * nach) * s, y1 * s, z + z1 * s, mat, **kw)
    q(-.24, .16, -.10, .20, .40, .10)                      # Leib
    q(.16, .20, -.08, .36, .44, .08)                       # Kopf mit Nacken
    for xa in (-.20, .10):
        q(xa, -.16, -.09, xa + .09, .16, .09, ohne='o')    # Beine paarweise, unten ins Dach gesteckt
    for sz in (-1, 1):
        kette(b, [(x + .30 * nach * s, .42 * s, z + sz * .06 * s), (x + .34 * nach * s, .50 * s, z + sz * .14 * s), (x + .30 * nach * s, .60 * s, z + sz * .15 * s)], .035 * s, mat)
    stange(b, (x - .24 * nach * s, .36 * s, z), (x - .30 * nach * s, .14 * s, z), .03 * s, mat)   # Schwanz


def anden(aus, vorschau):
    K = Bausatz('anden', a[0], aus)
    # ---------- Materialien ----------
    K.foto('kalk', 'Plaster003', 2.0, tint='wand', hell=.80, schmutz=.65, var=.1, streifen=.5, relief=1., kante=.012, dreck=ERDE, dichte=.7)      # Kalkanstrich über Lehm
    K.foto('ziegel', 'slumped_mortar_brick', 1.77, hell=.27, farbe=LEHM, schmutz=.5, var=.16, streifen=.3, relief=1.3, kante=.01, dreck=ERDE, dichte=.6)   # Lehmziegel
    K.foto('inka', 'japanese_stone_wall', 2.6, hell=.23, farbe=STEIN, schmutz=.55, var=.12, streifen=.3, moos=.15, relief=1.6, kante=.012, dreck=ERDE)   # fugenlos gefügte Vielecksteine
    K.foto('bruch', 'stone_wall', 2.0, hell=.27, farbe=(1.05, 1., .92), schmutz=.55, var=.14, streifen=.3, moos=.2, relief=1.5, kante=.012, dreck=ERDE, dichte=.7)   # Bruchstein in Lehm
    K.foto('holz', 'Wood051', .8, farbe=(.82, .74, .66), schmutz=.55, var=.14, streifen=.2, relief=.7, kante=.004, abrieb=.3, abriebfarbe=(.36, .28, .20), dichte=.7)
    K.foto('rund', 'rough_wood', 1.0, hell=.20, farbe=(1.12, 1., .84), schmutz=.5, var=.16, streifen=.2, relief=1., kante=.004, dichte=.6)       # graue, rissige Eukalyptusstangen
    K.foto('pfanne', 'clay_roof_tiles_02', 2.5, schmutz=.45, var=.12, streifen=.15, relief=1.6, kante=0, dreck=ERDE, dichte=.55)
    K.foto('rostblech', 'rusty_corrugated_iron', 2.0, schmutz=.4, var=.12, streifen=.3, relief=1.5, kante=0, dichte=.5)
    K.lack('lack', 'PaintedWood009C', 1.1, schmutz=.6, abrieb=.7)
    K.lack('bretter', 'PaintedWood009C', 1.1, bretter=.15, schmutz=.6, abrieb=.8, dichte=.8)
    K.lack('alt', 'PaintedWood009C', 1.1, hell=.55, bretter=.17, schmutz=.8, abrieb=1., abriebfarbe=(.34, .28, .22), dichte=.8)                  # Dorf: die Farbe ist fast abgewittert
    schnitz(K, 'schnitz'); nagelholz(K, 'nagel'); manta(K, 'manta')
    K.glas('glas', vorhang=.4); K.glas('glas_l', vorhang=.15, dichte=.4)
    K.eisen('eisen')
    K.farbton('ton', (.42, .17, .08), rau=.8, schmutz=.6, var=.15, dichte=.6)
    K.farbton('tonglanz', (.30, .13, .05), rau=.35, schmutz=.5, var=.2, dichte=.7)         # glasierte Dachfiguren
    K.farbton('dunkel', (.012, .011, .010), rau=.9, schmutz=0, var=0, dichte=.2)
    K.farbton('innen', (.06, .05, .04), rau=.9, schmutz=.3, var=.2, dichte=.3)
    K.farbton('gummi', (.02, .02, .022), rau=.8, schmutz=.6, var=.2, dichte=.4)
    K.farbton('fels', (.20, .19, .17), rau=.9, schmutz=.5, var=.25, dichte=.5)
    K.farbton('dose', (.50, .48, .44), rau=.5, schmutz=.7, var=.2, dichte=.5)              # Blechdosen als Blumentöpfe
    laub(K, 'laub'); laub(K, 'blume', bluete=(.66, .07, .06), anteil=.9)

    TIEF = .34                                  # Lehmmauern sind dick: so tief liegen Fenster und Türen
    LAIB = [(0, 0), (0, -TIEF)]
    offen = lambda L: L[1:] + L[:1]             # Umriss ohne die Schwelle (für Türen)

    def sturz(b, w, y, mat='holz', ueber=.24, h=.15, vor=.025):
        """Holzbalken als Sturz, bündig in der Mauer"""
        b.quader(-w / 2 - ueber, y, 0, w / 2 + ueber, y + h, vor, mat, ohne='h')

    def bruestung(b, bx, bz, n, hoch=.95, sockel=.46):
        """Balkon auf Balkenköpfen: unten geschnitzte Felder, darüber gedrechselte Stäbe und Handlauf"""
        nb = 3 if bx < 1.0 else 4
        for i in range(nb):
            x = -bx + .13 + i * (2 * bx - .26) / (nb - 1)
            b.quader(x - .055, -.24, 0, x + .055, -.09, bz + .05, 'holz', ohne='ho')
        b.quader(-bx, -.09, 0, bx, -.03, bz, 'lack', ohne='h')
        b.quader(-bx, -.03, bz - .045, bx, sockel, bz, 'schnitz', ohne='uoh')
        b.quader(-bx, -.03, 0, -bx + .045, sockel, bz - .045, 'schnitz', ohne='uohvr'); b.quader(bx - .045, -.03, 0, bx, sockel, bz - .045, 'schnitz', ohne='uohvl')
        b.quader(-bx - .015, sockel, bz - .07, bx + .015, sockel + .045, bz + .015, 'lack', ohne='h')
        for i in range(n):
            stab3(b, -bx + .07 + i * (2 * bx - .14) / (n - 1), bz - .03, hoch - sockel - .10, 'lack', y0=sockel + .045, n=3)
        for s in (-1, 1):
            stab3(b, s * (bx - .03), bz * .45, hoch - sockel - .10, 'lack', y0=sockel + .045, n=3)
            b.quader(s * bx - .07 if s > 0 else -bx, hoch - .07, 0, s * bx if s > 0 else -bx + .07, hoch, bz - .07, 'lack', ohne='hv')
        b.quader(-bx, hoch - .07, bz - .07, bx, hoch, bz, 'lack')

    def winkel(b, xa, xb, y, z, g=.2):
        """Zwei kleine Kopfbänder zwischen zwei Pfosten: aus der Ferne liest sich das als Bogenreihe"""
        b.flaeche([(xa, y, z), (xa, y - g, z), (xa + g, y, z)], 'lack'); b.flaeche([(xb, y, z), (xb - g, y, z), (xb, y - g, z)], 'lack')

    # ---------- Stadt, Obergeschoss ----------
    W, H = .85, 1.2
    L = rechteck(W, H)

    def rahmen(b, w, h, mat='lack', br=.075, vor=.022):
        """Gestrichenes Brett um die Öffnung, flach auf dem Putz"""
        b.zug([(br, 0), (br, vor), (0, vor), (0, 0)], rechteck(w, h), mat)

    b = K.teil('og_a', 'og', loch=L, sitz=1.0, gewicht=3, familie='stadt')            # kleines tiefes Fenster mit blauem Rahmen
    b.zug(LAIB, L, 'kalk'); rahmen(b, W, H)
    b.fenster(L, TIEF - .05, 'lack', 'glas', nx=2, ny=3)
    b.quader(-W / 2 - .12, -.07, 0, W / 2 + .12, 0, .07, 'holz', ohne='h')

    b = K.teil('og_zu', 'og', loch=L, sitz=1.0, gewicht=1.8, familie='stadt')         # Bretterläden geschlossen
    b.zug(LAIB, L, 'kalk'); rahmen(b, W, H)
    b.scheibe(L, -.10, 'bretter')
    b.quader(-.014, 0, -.10, .014, H, -.085, 'lack', ohne='hou')
    b.quader(-W / 2 - .12, -.07, 0, W / 2 + .12, 0, .07, 'holz', ohne='h')

    b = K.teil('og_reja', 'og', loch=L, sitz=1.0, gewicht=2, familie='stadt')         # Fenster hinter gedrechselten Holzstäben
    b.zug(LAIB, L, 'kalk')
    b.fenster(L, TIEF - .05, 'lack', 'glas', nx=2, ny=3)
    b.quader(-W / 2 - .14, -.09, 0, W / 2 + .14, 0, .16, 'lack', ohne='h'); b.quader(-W / 2 - .14, H, 0, W / 2 + .14, H + .09, .16, 'lack', ohne='h')
    for i in range(6):
        stab3(b, -W / 2 - .07 + i * (W + .14) / 5, .10, H, 'lack', n=3, r=.03)

    WD, HD = 1.0, 2.1
    LD = rechteck(WD, HD)

    def balkontuer(b, zu=False):
        b.zug(LAIB, LD, 'kalk'); rahmen(b, WD, HD)
        if zu:
            b.scheibe(LD, -.10, 'bretter'); b.quader(-.014, 0, -.10, .014, HD, -.085, 'lack', ohne='hou')
        else:
            b.fenster(LD, TIEF - .05, 'lack', 'glas', nx=2, ny=4)

    b = K.teil('og_tuer', 'og', loch=LD, sitz=.08, gewicht=2.6, familie='stadt')      # Fenstertür mit kleinem geschnitztem Balkon
    balkontuer(b); bruestung(b, .86, .50, 8)
    b = K.teil('og_tuer_zu', 'og', loch=LD, sitz=.08, gewicht=1.4, familie='stadt')
    balkontuer(b, zu=True); bruestung(b, .86, .50, 8)
    for x, sd in ((-.55, 11), (.5, 12)):                                               # Geranien in Blechdosen
        b.dreh([(.08, 0), (.09, .20), (.0, .20)], x, .26, 6, 'dose', y0=-.03); busch(b, (x, .36, .26), .2, 'blume', saat=sd)

    # der Kastenbalkon von Cusco: geschnitzte Brüstung, Pfostenreihe, eigenes Ziegeldach
    BX, BZ = 1.10, .80
    b = K.teil('og_balkon', 'og', loch=LD, sitz=.08, gewicht=1, balkon=1)
    balkontuer(b); bruestung(b, BX, BZ, 11, hoch=.98, sockel=.56)
    PF = [-BX + .04, -BX * .5, 0, BX * .5, BX - .04]
    for x in PF:
        b.stab((x, .98, BZ - .04), (x, 2.02, BZ - .04), .075, 'lack')
    for xa, xb in zip(PF, PF[1:]):
        winkel(b, xa + .037, xb - .037, 2.02, BZ - .04)
    b.quader(-BX - .02, 2.02, BZ - .10, BX + .02, 2.14, BZ + .02, 'lack', ohne='h')
    for s in (-1, 1):
        b.quader(s * BX - .10 if s > 0 else -BX - .02, 2.02, 0, s * BX + .02 if s > 0 else -BX + .10, 2.14, BZ - .10, 'lack', ohne='hv')
    pultdach(b, -BX - .13, BX + .13, 2.46, BZ + .26, .36, 'pfanne', 'holz')

    # langer Laubengang vor dem Obergeschoss, dahinter schlichte Fenstertüren
    LW, GZ = 2.4, .85
    b = K.teil('lauf_balkon', 'lauf', breite=LW, ebene=[1], anteil=.3, vorn=1, reihe='gang')
    for x in (.6, 1.8):
        b.quader(x - .055, -.24, 0, x + .055, -.09, GZ + .05, 'holz', ohne='ho')
    b.quader(0, -.09, 0, LW, -.03, GZ, 'lack', ohne='hlr')
    for i in range(9):
        stab3(b, .13 + i * (LW - .26) / 8, GZ - .05, .84, 'lack', y0=-.03, n=3)
    b.quader(0, .81, GZ - .09, LW, .88, GZ - .01, 'lack', ohne='lr')
    b.stab((LW / 2, -.03, GZ - .05), (LW / 2, 2.06, GZ - .05), .08, 'lack')
    winkel(b, LW / 2 - .26, LW / 2 - .04, 2.06, GZ - .05, g=.22); winkel(b, LW / 2 + .04, LW / 2 + .26, 2.06, GZ - .05, g=.22)
    b.quader(0, 2.06, GZ - .11, LW, 2.18, GZ + .01, 'lack', ohne='hlr')
    DY, DF, DZ = 2.56, .40, GZ + .27
    b.viereck((0, DY - DF, DZ), (LW, DY - DF, DZ), (LW, DY, 0), (0, DY, 0), 'pfanne')
    b.viereck((0, DY - .07, 0), (LW, DY - .07, 0), (LW, DY - .07 - DF, DZ), (0, DY - .07 - DF, DZ), 'holz')
    b.viereck((0, DY - .07 - DF, DZ), (LW, DY - .07 - DF, DZ), (LW, DY - DF, DZ), (0, DY - DF, DZ), 'holz')
    for nm, gw, zu in (('og_gang_a', .0006, False), ('og_gang_b', .0004, True)):
        b = K.teil(nm, 'og', loch=LD, sitz=.08, gewicht=gw, familie='gang')
        balkontuer(b, zu)

    # ---------- Stadt, Erdgeschoss ----------
    WT, HT = 1.15, 2.25
    LT = rechteck(WT, HT)
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LT, sitz=.06, gewicht=3, boden=1)      # blaue Brettertür unter einem Holzsturz
    b.zug(LAIB, offen(LT), 'kalk', zu=False); sturz(b, WT, HT)
    b.scheibe(LT, -TIEF, 'bretter')
    b.quader(-.014, 0, -TIEF, .014, HT, -TIEF + .015, 'lack', ohne='hou')
    b.quader(-.07, 1.05, -TIEF, -.03, 1.20, -TIEF + .03, 'eisen', ohne='h')
    b.quader(-WT / 2 - .12, -.06, 0, WT / 2 + .12, 0, .30, 'inka', ohne='hu')

    WP, HP = 1.8, 2.3
    LP = rechteck(WP, HP)
    b = K.teil('eg_portal', 'eg', art='tuer', loch=LP, sitz=.06, gewicht=1.2, boden=1, breit=1)   # Steinportal mit Nageltor: Pfosten und Sturz aus großen Blöcken
    b.zug([(0, .07), (0, -.40)], offen(LP), 'inka', zu=False)
    for s in (-1, 1):
        xa, xb = (WP / 2, WP / 2 + .34) if s > 0 else (-WP / 2 - .34, -WP / 2)
        b.quader(xa, 0, 0, xb, HP, .07, 'inka', ohne='h' + ('l' if s > 0 else 'r'))
    b.quader(-WP / 2 - .36, HP, 0, WP / 2 + .36, HP + .34, .09, 'inka', ohne='h')
    b.scheibe(LP, -.40, 'nagel')
    b.quader(-.016, 0, -.40, .016, HP, -.38, 'lack', ohne='hou')
    b.dreh([(.0, 0), (.05, .0), (.06, .03), (.03, .07), (.0, .08)], .28, -.40, 6, 'eisen', y0=1.2)
    b.quader(-WP / 2 - .36, -.06, 0, WP / 2 + .36, 0, .36, 'inka', ohne='hu')

    LZ = [(-.74, 0), (.74, 0), (.58, 2.25), (-.58, 2.25)]                                # Inkatür: die Pfosten neigen sich nach innen
    b = K.teil('eg_trapez', 'eg', art='tuer', loch=LZ, sitz=.06, gewicht=.9, boden=1)
    b.zug([(.36, 0), (.36, .06), (0, .06), (0, -.45)], offen(LZ), 'inka', zu=False)
    b.quader(-.98, 2.25, 0, .98, 2.60, .08, 'inka', ohne='h')
    b.scheibe(LZ, -.45, 'bretter')
    b.quader(-.014, 0, -.45, .014, 2.25, -.435, 'lack', ohne='hou')
    b.quader(-1.0, -.06, 0, 1.0, 0, .34, 'inka', ohne='hu')

    WF, HF = .8, 1.0
    LF = rechteck(WF, HF)
    b = K.teil('eg_fenster', 'eg', art='fenster', loch=LF, sitz=1.3, gewicht=3)          # kleines Fenster hoch in der Wand, Holzstäbe davor
    b.zug(LAIB, LF, 'kalk'); sturz(b, WF, HF, h=.12, ueber=.18)
    b.fenster(LF, TIEF - .05, 'lack', 'glas', nx=2, ny=2)
    for i in range(5):
        b.stab((-WF / 2 + (i + .5) * WF / 5, 0, -.06), (-WF / 2 + (i + .5) * WF / 5, HF, -.06), .04, 'lack')
    b.quader(-WF / 2 - .10, -.07, 0, WF / 2 + .10, 0, .06, 'holz', ohne='h')

    WL, HL = 1.5, 2.2
    LL = rechteck(WL, HL)
    b = K.teil('eg_laden', 'eg', art='laden', loch=LL, sitz=.06, gewicht=1.5, boden=1, breit=1)   # Laden: Flügel offen, Webdecken hängen im Eingang
    b.zug(LAIB, offen(LL), 'kalk', zu=False); sturz(b, WL, HL)
    b.scheibe(LL, -1.0, 'innen')
    for q in (((-WL / 2, 0, -1.0), (-WL / 2, 0, -TIEF), (-WL / 2, HL, -TIEF), (-WL / 2, HL, -1.0)), ((WL / 2, 0, -TIEF), (WL / 2, 0, -1.0), (WL / 2, HL, -1.0), (WL / 2, HL, -TIEF)),
              ((-WL / 2, HL, -1.0), (-WL / 2, HL, -TIEF), (WL / 2, HL, -TIEF), (WL / 2, HL, -1.0)), ((-WL / 2, 0, -TIEF), (-WL / 2, 0, -1.0), (WL / 2, 0, -1.0), (WL / 2, 0, -TIEF))):
        b.viereck(*q, 'innen')
    for sg in (-1, 1):
        P = [(sg * (WL / 2 - .02), 0, -TIEF), (sg * (WL / 2 - .22), 0, -.98), (sg * (WL / 2 - .22), HL, -.98), (sg * (WL / 2 - .02), HL, -TIEF)]
        b.flaeche(P if sg < 0 else P[::-1], 'bretter')
    stange(b, (-WL / 2, HL - .12, -.16), (WL / 2, HL - .12, -.16), .03, 'holz')
    for xa, xb, y0 in ((-.70, -.28, .95), (-.22, .14, 1.25), (.42, .72, .80)):
        b.viereck((xa, y0, -.15), (xb, y0, -.15), (xb, HL - .12, -.15), (xa, HL - .12, -.15), 'manta')
    b.quader(-.2, 0, -.80, .55, .62, -.45, 'manta', ohne='hu')                           # ein Stapel Decken auf dem Tisch
    b.quader(-WL / 2 - .12, -.06, 0, WL / 2 + .12, 0, .30, 'inka', ohne='hu')

    b = K.teil('eg_zu', 'eg', art='laden', loch=LL, sitz=.06, gewicht=1.8, boden=1, breit=1)      # Lager: zweiflügliges Brettertor, Riegel mit Schloss
    b.zug(LAIB, offen(LL), 'kalk', zu=False); sturz(b, WL, HL)
    b.scheibe(LL, -TIEF, 'bretter')
    b.quader(-.016, 0, -TIEF, .016, HL, -TIEF + .015, 'lack', ohne='hou')
    b.quader(-.34, 1.05, -TIEF, .34, 1.11, -TIEF + .02, 'eisen', ohne='h'); b.quader(-.05, .93, -TIEF, .05, 1.05, -TIEF + .04, 'eisen', ohne='h')
    b.quader(-WL / 2 - .12, -.06, 0, WL / 2 + .12, 0, .30, 'inka', ohne='hu')

    # ---------- Stadt, Bänder ----------
    b = K.teil('sims', 'sims', breite=1.2)                  # Sparrenköpfe unter dem Ziegeldach, darunter eine gekalkte Kehle
    for x in (.2, .6, 1.0):
        sparren(b, x, .08, -.015, .12, .58, 'holz')
    b.profil([(0, -.30), (.03, -.30), (.08, -.22), (.08, -.17), (0, -.17)], 0, 1.2, 'kalk')
    b = K.teil('sockel', 'sockel', breite=2.6, boden=1)     # Fuß aus Inkastein, leicht geböscht
    b.profil([(0, 0), (.11, 0), (.06, 1.12), (0, 1.15)], 0, 2.6, 'inka')

    # ---------- Stadt, Dach und Anbauten ----------
    b = K.teil('dach_toro', 'dach', gewicht=3, nur='schraeg')    # zwei Tonstiere und ein Kreuz: Segen für das Haus
    stier(b, -.42, 0, 'tonglanz', nach=1); stier(b, .42, 0, 'tonglanz', nach=-1)
    b.stab((0, -.15, 0), (0, .82, 0), .035, 'eisen'); b.stab((-.17, .62, 0), (.17, .62, 0), .03, 'eisen')
    b.quader(-.80, -.20, -.16, .80, .06, .16, 'pfanne', ohne='u')                               # Firstziegel als Fuß
    b = K.teil('dach_kamin', 'dach', gewicht=1, nur='schraeg')   # niedriger Lehmkamin mit zwei Ziegeln als Haube
    b.quader(-.24, -.5, -.24, .24, .75, .24, 'kalk', ohne='uo')
    b.viereck((-.32, .75, .30), (.32, .75, .30), (.32, .98, 0), (-.32, .98, 0), 'pfanne'); b.viereck((.32, .75, -.30), (-.32, .75, -.30), (-.32, .98, 0), (.32, .98, 0), 'pfanne')
    b.viereck((-.24, .75, .24), (.24, .75, .24), (.24, .75, -.24), (-.24, .75, -.24), 'dunkel')

    b = K.teil('anbau_laterne', 'anbau', platz='grenze', hoehe=2.9, anteil=.12, geschosse='eg')     # Laterne am geschmiedeten Arm
    b.quader(-.014, 0, 0, .014, .035, .55, 'eisen', ohne='h')
    kette(b, [(0, -.42, 0), (0, -.36, .22), (0, -.10, .46), (0, .0, .52)], .026, 'eisen')
    b.dreh([(.0, -.46), (.06, -.44), (.11, -.14), (.12, -.12), (.03, -.04), (.0, -.04)], 0, .52, 6, 'glas_l')
    b.dreh([(.12, -.12), (.14, -.10), (.05, .0), (.0, .02)], 0, .52, 6, 'eisen')
    b = K.teil('anbau_toepfe', 'anbau', platz='grenze', hoehe=0, anteil=.10, geschosse='eg')       # Geranien in Tontöpfen am Wandfuß
    for x, z_, r_, hh, lm, sd in ((-.35, .34, .18, .34, 'blume', 21), (.22, .30, .14, .26, 'laub', 22)):
        b.dreh([(r_ * .75, 0), (r_ * 1.15, hh * .6), (r_, hh), (.0, hh)], x, z_, 7, 'ton', y0=0)
        busch(b, (x, hh + r_ * 1.5, z_), r_ * 1.8, lm, saat=sd, s=(1, 1.2, 1), fein=True)

    # ---------- Dorf ----------
    WV, HV = .7, .8
    LV = rechteck(WV, HV)
    LAIBD = [(0, 0), (0, -.28)]
    b = K.teil('og_d_a', 'og', loch=LV, sitz=.95, gewicht=3, familie='dorf')            # Luke mit rohem Holzrahmen unter einem Stangensturz
    b.zug(LAIBD, LV, 'ziegel'); sturz(b, WV, HV, 'rund', ueber=.22, h=.11, vor=.03)
    b.fenster(LV, .22, 'alt', 'glas', nx=2, ny=2)
    b = K.teil('og_d_zu', 'og', loch=LV, sitz=.95, gewicht=3, familie='dorf')           # Bretterladen zu
    b.zug(LAIBD, LV, 'ziegel'); sturz(b, WV, HV, 'rund', ueber=.22, h=.11, vor=.03)
    b.scheibe(LV, -.10, 'alt')
    b.quader(-WV / 2, HV * .68, -.10, WV / 2, HV * .68 + .07, -.08, 'alt', ohne='hlr')
    b = K.teil('eg_d_fenster', 'eg', art='fenster', loch=LV, sitz=1.25, gewicht=3)       # Luke mit drei Eisenstäben
    b.zug(LAIBD, LV, 'ziegel'); sturz(b, WV, HV, 'rund', ueber=.22, h=.11, vor=.03)
    b.fenster(LV, .22, 'alt', 'glas', nx=1, ny=2)
    for x in (-.2, 0, .2):
        stange(b, (x, 0, -.05), (x, HV, -.05), .02, 'eisen')

    WE, HE = .95, 1.9
    LE = rechteck(WE, HE)
    b = K.teil('eg_d_tuer', 'eg', art='tuer', loch=LE, sitz=.08, gewicht=3, boden=1)     # Brettertür, die Farbe halb abgewittert
    b.zug(LAIBD, offen(LE), 'ziegel', zu=False); sturz(b, WE, HE, 'rund', ueber=.26, h=.13, vor=.03)
    b.scheibe(LE, -.22, 'bretter')
    for y in (.35, 1.55):
        b.quader(-WE / 2 + .04, y, -.22, WE / 2 - .04, y + .10, -.20, 'bretter', ohne='h')
    b.quader(-WE / 2 - .15, -.08, 0, WE / 2 + .15, 0, .34, 'fels', ohne='hu')
    b = K.teil('eg_d_blech', 'eg', art='tuer', loch=LE, sitz=.08, gewicht=1.6, boden=1)  # Tür aus einem Stück Wellblech im Holzrahmen
    b.zug(LAIBD, offen(LE), 'ziegel', zu=False); sturz(b, WE, HE, 'rund', ueber=.26, h=.13, vor=.03)
    b.scheibe(LE, -.20, 'rostblech')
    b.zug([(0, -.20), (-.06, -.20), (-.06, -.17), (0, -.17)], offen(LE), 'alt', zu=False)
    b.quader(-WE / 2 - .15, -.08, 0, WE / 2 + .15, 0, .34, 'fels', ohne='hu')

    WG, HG = 1.9, 1.95
    LG = rechteck(WG, HG)
    b = K.teil('eg_d_tor', 'eg', art='tor', loch=LG, sitz=.04, gewicht=1, boden=1, breit=1)   # Hoftor aus Brettern mit Querriegeln
    b.zug(LAIBD, offen(LG), 'ziegel', zu=False); sturz(b, WG, HG, 'rund', ueber=.3, h=.16, vor=.04)
    b.scheibe(LG, -.20, 'alt')
    b.quader(-.014, 0, -.20, .014, HG, -.185, 'dunkel', ohne='hou')
    for y in (.28, .95, 1.58):
        b.quader(-WG / 2 + .03, y, -.20, WG / 2 - .03, y + .11, -.17, 'alt', ohne='h')

    b = K.teil('sims_d', 'sims', breite=1.2)                # dünne Stangen tragen das Blech
    for x in (.3, .9):
        stange(b, (x, -.05, 0), (x, -.05 - .42 * math.tan(R(17)), .42), .075, 'rund', n=5)
    b = K.teil('sockel_d', 'sockel', breite=2.0, boden=1)   # Fuß aus Bruchstein gegen die Nässe
    b.profil([(0, 0), (.08, 0), (.05, .55), (0, .60)], 0, 2.0, 'bruch')

    b = K.teil('dach_steine', 'dach', gewicht=3, nur='schraeg')   # Steine und ein alter Reifen halten das Blech im Wind
    for c_, r_, sd in (((-.7, .08, .1), .2, 31), ((.1, .08, -.2), .24, 32), ((.75, .06, .25), .17, 33)):
        klumpen(b, c_, r_, 'fels', n=5, m=2, saat=sd, s=(1.2, .7, 1))
    b.dreh([(.20, .0), (.34, .0), (.36, .09), (.34, .18), (.20, .18)], -1.5, .5, 8, 'gummi', y0=-.06)

    b = K.teil('anbau_holz', 'anbau', platz='grenze', hoehe=0, anteil=.14, geschosse='eg')         # Brennholz an der Wand gestapelt
    for i, (x, y) in enumerate(((-.36, .09), (-.12, .09), (.12, .09), (.36, .09), (-.24, .27), (0, .27), (.24, .27), (-.1, .45), (.14, .45))):
        rohr(b, (x, y, .04), (x, y, .52 + (i * 37 % 10) * .012), .10 + (i * 53 % 7) * .004, 'rund', n=5)
    b = K.teil('anbau_adobes', 'anbau', platz='grenze', hoehe=0, anteil=.08, geschosse='eg')       # frische Lehmziegel, zum Trocknen gestapelt
    b.quader(-.62, 0, .05, .62, .42, .62, 'ziegel', ohne='hu'); b.quader(-.42, .42, .10, .30, .56, .52, 'ziegel', ohne='hu')

    # ---------- Mauer ----------
    LN = [(-.30, 0), (.30, 0), (.23, .78), (-.23, .78)]
    for nm, rolle in (('og_nische', 'og'), ('eg_nische', 'eg')):                         # trapezförmige Blendnische der Inkamauern
        b = K.teil(nm, rolle, loch=LN, sitz=1.05, gewicht=1, familie='mauer', **({'art': 'fenster'} if rolle == 'eg' else {}))
        b.zug([(0, 0), (0, -.32)], LN, 'inka'); b.scheibe(LN, -.32, 'inka')

    # ---------- Kachelbare Flächen ----------
    if not PROBE:
        kachel(K, 'anden', 'wand', 'Plaster003', 2.0, hell=.82)                               # Kalkanstrich, farblos gestellt
        kachel(K, 'anden', 'lehm', 'slumped_mortar_brick', 1.77, hell=.27, farbe=LEHM)        # Lehmziegel unter abgeplatztem Putz
        kachel(K, 'anden', 'adobe', 'clay_plaster', 2.0, hell=.80)                            # Lehmputz, bekommt seine Farbe vom Haus
        kachel(K, 'anden', 'inka', 'japanese_stone_wall', 2.6, hell=.23, farbe=STEIN)
        kachel(K, 'anden', 'bruch', 'stone_wall', 2.0, hell=.27, farbe=(1.05, 1., .92))
        kachel(K, 'anden', 'blech', 'rusty_corrugated_iron', 2.0, orm=True)
        K.kachel('dach', 'clay_roof_tiles_02', 2.5, orm=True)                                 # Mönch und Nonne (dieselbe Datei wie bei anderen Bausätzen)

    # ---------- Regeln ----------
    WEISS = ['#f6f2e8', '#f1ebdd', '#ece4d2', '#f7f4ee', '#e9dfc8', '#f3ead6', '#f4f0e6', '#efe6d4', '#e6d6b4', '#ead9a6', '#e3c79c']   # Kalkweiß, dazu etwas Creme und Ocker (Quito, Bogotá)
    BLAU = ['#1d4f91', '#24589e', '#1a3f78', '#2a66ad', '#1d4f91', '#215a9c', '#1f5a3c', '#4a3020', '#1f6f7a', '#6a2a1e']
    STEINF = ['#ffffff', '#f4eee4', '#ece4d8', '#fff6ea']
    ERDF = ['#a58a6a', '#9a7e5e', '#b09474', '#8f7556', '#b89c7a', '#a08060', '#96785a']
    K.regeln = {
        'feld': [2.6, 3.4], 'geschoss': 3.3, 'erdgeschoss': 3.5, 'rand': .6,
        'wand': {'name': 'kalk', 'kachel': 'wand', 'mauer': 'lehm', 'abplatzen': .22, 'feucht': .6, 'algen': .08, 'flecken': .8, 'eg': 'inka', 'egAnteil': .4},
        'waende': [{'name': 'inka', 'kachel': 'inka', 'abplatzen': 0, 'feucht': .25, 'algen': .15, 'flecken': .35, 'nur': 'eg', 'farben': STEINF},
                   {'name': 'adobe', 'kachel': 'adobe', 'mauer': 'lehm', 'abplatzen': .3, 'feucht': .6, 'algen': .05, 'flecken': .7, 'nur': 'eg', 'farben': ERDF}],
        'brandwand': {'art': 'adobe', 'farbe': '#a58a6a'},
        'farben': {'wand': WEISS, 'akzent': BLAU},
        'dach': {'form': 'sattel', 'formen': [['sattel', 3], ['walm', 2]], 'neigung': 22, 'ueberstand': .62, 'kachel': 'dach', 'farbe': '#ffffff',
                 'farben': ['#ffffff', '#f2e2d6', '#e6d2c4', '#fff0e0', '#dcc8b8', '#f6e8dc'], 'kamine': .8},
        'haus': {'breite': [7, 13], 'traufsprung': 1.0},
        'balkon': .5, 'balkonGeschosse': [1], 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .35,
        'tueren': {'abstand': 9, 'mitte': .4, 'wand': 2.8}, 'hof': {'fenster': .5},
    }
    regeln_dorf = {
        'feld': [2.8, 4.0], 'geschoss': 2.5, 'erdgeschoss': 2.8, 'rand': .5,
        'wand': {'name': 'adobe', 'kachel': 'adobe', 'mauer': 'lehm', 'abplatzen': .45, 'feucht': .7, 'algen': .04, 'flecken': .7, 'gewicht': 1},
        'waende': [{'name': 'kalk', 'kachel': 'wand', 'mauer': 'lehm', 'abplatzen': .5, 'feucht': .7, 'algen': .05, 'flecken': .85, 'gewicht': .4, 'farben': WEISS[:6]}],
        'farben': {'wand': ERDF, 'akzent': ['#1d4f91', '#2a6a4a', '#5a3a22', '#3a6f8a', '#7a2f24', '#4a4036', '#24589e']},
        'dach': {'form': 'sattel', 'neigung': 17, 'ueberstand': .45, 'kachel': 'blech', 'farbe': '#ffffff',
                 'farben': ['#ffffff', '#e9d6c6', '#cfd6da', '#f2f2f2', '#d8c0aa', '#b9c6cc'], 'kamine': .9},
        'haus': {'breite': [6, 10], 'traufsprung': .8},
        'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .1,
        'tueren': {'abstand': 8, 'mitte': .3, 'wand': 2.4}, 'hof': {'fenster': .3},
    }
    regeln_mauer = {
        'feld': [3.6, 5.5], 'geschoss': 2.4, 'erdgeschoss': 2.4, 'rand': 1.2,
        'wand': {'name': 'inka', 'kachel': 'inka', 'abplatzen': 0, 'feucht': .3, 'algen': .3, 'flecken': .35, 'gewicht': 1},
        'waende': [{'name': 'bruch', 'kachel': 'bruch', 'abplatzen': 0, 'feucht': .3, 'algen': .35, 'flecken': .4, 'gewicht': 1.4}],
        'farben': {'wand': STEINF, 'akzent': ['#4a3020']},
        'dach': {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'bruch', 'farbe': '#d8d2c4', 'kamine': 0, 'attika': .05},
        'haus': {'breite': [14, 30], 'traufsprung': 0},
        'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': 0,
        'tueren': {'abstand': 999, 'mitte': 0, 'wand': 99}, 'hof': {'fenster': .2},
    }
    abschluss(K, vorschau, [['eg_tuer', 'eg_fenster', 'eg_portal', 'eg_laden', 'eg_trapez', 'eg_zu', 'eg_d_tuer', 'eg_d_fenster', 'eg_d_tor', 'eg_d_blech'],
                            ['og_a', 'og_tuer', 'og_balkon', 'og_reja', 'og_zu', 'og_tuer_zu', 'og_d_a', 'og_d_zu', 'og_nische', 'og_gang_a']], (.86, .82, .72), (.012, .078, .28), 3.0, [
        ('anden', [
            T('og_a'), T('og_zu'), T('og_reja'), T('og_tuer'), T('og_tuer_zu'), T('og_balkon'), T('lauf_balkon'), T('og_gang_a'), T('og_gang_b'),
            T('eg_tuer'), T('eg_portal'), T('eg_trapez'), T('eg_fenster'), T('eg_laden'), T('eg_zu'), T('sims'), T('sockel'),
            T('dach_toro'), T('dach_kamin'), T('anbau_laterne'), T('anbau_toepfe')], K.regeln, ['wand', 'lehm', 'adobe', 'inka', 'dach']),
        ('anden_dorf', [
            T('og_d_a'), T('og_d_zu'), T('eg_d_tuer'), T('eg_d_blech'), T('eg_d_fenster'), T('eg_d_tor'), T('eg_zu', gewicht=.6), T('sims_d'), T('sockel_d'),
            T('dach_steine'), T('dach_kamin', gewicht=.5), T('anbau_holz'), T('anbau_adobes'), T('anbau_toepfe', anteil=.05)], regeln_dorf, ['adobe', 'lehm', 'wand', 'blech']),
        ('anden_mauer', [T('og_nische'), T('eg_nische')], regeln_mauer, ['inka', 'bruch']),
    ])


anden(a[1], a[2] if len(a) > 2 else None)
