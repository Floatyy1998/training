# Bausatz Wüste, Satz 3 von 3: die islamische Altstadt von Kairo rund um die Al-Muizz-Straße (wueste_kairo)
#   Häuser aus gelblichem Kalkstein, viele mit Ablaq (helle und verblichen rote Steinlagen), Holzerker mit gedrechselten Gittern (Maschrabiyya), Doppelbogenfenster mit Gipsgitter,
#   einzelne hohe Nischenportale mit Muqarnas über zwei Geschosse, unten Laden an Laden (Kupfer, Laternen, Stoffe, Gewürze) mit hölzernen Vordächern, dazwischen schlichte Putzhäuser des 20. Jahrhunderts.
#   Moscheen, Minarette und Kuppeln gehören nicht hierher: das sind Wahrzeichen.
# Aufruf: blender -b --factory-startup -P wueste_kairo.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]     Schalter: siehe wueste_lib.py
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wueste_lib import *

LAEDEN = {   # Front, Auslage, Schild, Zutaten, Gewicht, Wort. Der Steinbogen trägt sein Schild als halbrundes Brett im Bogenfeld (x_lun_*)
    'nahas': ('bogen', 'kupfer', None, ['x_lun_nahas', 'x_kupfer'], 1.3, 'نحاس'), 'attara': ('bogen', 'gewuerz', None, ['x_lun_attara', 'x_saecke'], 1.2, 'عطارة'), 'kutub': ('bogen', 'papier', None, ['x_lun_kutub'], .7, 'كتب'), 'hadaya': ('bogen', 'souvenir', None, ['x_lun_hadaya', 'x_haengt'], 1, 'هدايا'),
    'fawanis': ('holz', 'laternen', 'k_fawanis', ['x_dach', 'x_laternen'], 1.3, 'فوانيس'), 'aqmisha': ('holz', 'stoff', 'k_aqmisha', ['x_dach', 'x_stoffe'], 1.2, 'أقمشة'), 'sajjad': ('holz', 'teppich', 'k_sajjad', ['x_teppiche'], .9, 'سجاد'), 'ahwa': ('holz', 'cafe', 'k_ahwa', ['x_dach', 'x_stuehle'], 1, 'قهوة'),
    'fidda': ('holz', 'silber', 'k_fidda', [], .8, 'فضة'), 'utur': ('holz', 'parfum', 'k_utur', ['x_dach'], .8, 'عطور'), 'khayamiya': ('holz', 'khayamiya', 'k_khayamiya', ['x_dach'], .9, 'خيامية'), 'halawiyat': ('holz', 'suess', 'k_halawiyat', ['x_dach'], .8, 'حلويات'),
}
AUSLAGEN = sorted({x[1] for x in LAEDEN.values()})
K = aufbau('wueste_kairo', AUSLAGEN, flach=1408, alter={'oben': .62, 'unten': .62, 'russ': .75, 'kante': 1., 'kruste': .5})

# ---------- Materialien ----------
HELL, ROT = (.84, .675, .465), (.545, .280, .158)      # gemessen an der Al-Muizz-Straße: helle Lagen 239 210 172 in der Sonne; rote dort verblichen 224 174 143, frisch gewaschene Fassaden deutlich ockerroter
HOLZ = (.128, .068, .035)      # altes gedrechseltes Holz, dunkelbraun; im Bild selbst gefärbt, damit der Staub darauf hell bleibt
STOFFE['lack'][2]['dichte'] = .66
stoffe('beton_d', 'putz', 'putz_d', 'marmor', 'holz', 'holz_d', 'balken', 'lack', 'lack_d', 'eisen', 'eisen_a', 'innen_o', 'estrich', 'dunkel', 'plastik', 'schuessel', 'fass', 'rost', 'sack', 'korn', 'schildrand', 'messing', 'glas')
FARBEN = {'hell': HELL, 'rot': ROT}; ablaq('ablaq', dichte=.52, **FARBEN); ablaq('ablaq_d', dichte=.36, **FARBEN); ablaq('ablaq_o', dichte=.52, versatz=-3.8, **FARBEN); ablaq('ablaq_od', dichte=.36, versatz=-3.8, **FARBEN)       # _o: das Obergeschoss des Portals führt die Lagen des Erdgeschosses fort
ablaq('ablaq_t', mitte=1.62, zack=.16, **FARBEN); ablaq('ablaq_l', mitte=1.92, keil=10., **FARBEN); ablaq('ablaq_s', mitte=-1.6, keil=4.4, zack=.18, versatz=.0, **FARBEN); ablaq('ablaq_f', mitte=.98, keil=13.85, **FARBEN)
K.foto('stein', 'Plaster003', 1.6, hell=.64, farbe=(1.24, .97, .65), schmutz=.5, var=.10, streifen=.25, relief=.5, kante=.010, dreck=SANDDRECK, rau_fest=.88, dichte=.55)       # behauener Kalkstein ohne Fugen
K.foto('stein_d', 'Plaster003', 1.6, hell=.64, farbe=(1.24, .97, .65), schmutz=.5, var=.10, streifen=.25, relief=.5, kante=.010, dreck=SANDDRECK, rau_fest=.88, dichte=.30)
sternwerk('fries', (.76, .58, .37), (.40, .28, .16), zelle=.165, rau=(.9, .9), tief=.014, dichte=.70); blech('gravur', (.62, .40, .125), dichte=.9, gravur=.75); blech('gravur_k', (.52, .205, .095), dichte=.9, gravur=.75); sternwerk('schnitzholz', (.74, .74, .74), (.34, .34, .34), zelle=.15, tint='akzent', rau=(.7, .8), tief=.010, dichte=.72)
sternwerk('mschnitz', tuple(1.0 * x for x in HOLZ), tuple(.34 * x for x in HOLZ), zelle=.15, rau=(.75, .85), tief=.010, dichte=.72); K.foto('mholz', 'PaintedWood009C', 1.1, hell=1., farbe=HOLZ, schmutz=.45, var=.16, streifen=.2, relief=.8, kante=.005, dreck=(.045, .034, .025), abrieb=.45, abriebfarbe=(.27, .20, .135), dichte=.70); K.foto('mholz_d', 'PaintedWood009C', 1.1, hell=1., farbe=HOLZ, schmutz=.45, var=.16, streifen=.2, relief=.8, kante=.005, dreck=(.045, .034, .025), dichte=.32)
K.farbton('erz', (.088, .058, .034), rau=.52, schmutz=.45, var=.30, dichte=.6)       # nachgedunkelte Bronze: Gitter und Türgriffe. Blankes Messing gibt es nur als Ware
sternwerk('bronze', (.215, .140, .070), (.052, .036, .023), zelle=.30, rau=(.48, .78), dichte=.9); sternwerk('gipsgitter', (.62, .55, .42), (.02, .02, .02), zelle=.20, tief=.016, rau=(.9, .2), bunt=[(.05, .015, .012), (.012, .035, .075), (.012, .05, .03), (.09, .05, .010), (.016, .016, .018)], dichte=1.)
drechselgitter('gitter', hell=1.05, dichte=.9, tint=None, ton=HOLZ); nagelholz('nagel', tint='akzent'); lamellen('lamellen'); lamellen('mlamellen', tint=None, hell=1.05, ton=HOLZ); luefter('klima_v', -.19, .275, .20); blech('kupfer', (.52, .205, .095)); 
for n_, b_ in (('r', [(.62, .05, .025), (.70, .34, .04), (.62, .05, .025), (.45, .03, .10)]), ('b', [(.03, .16, .55), (.03, .38, .46), (.03, .16, .55), (.62, .52, .30)]), ('g', [(.72, .40, .05), (.06, .40, .10), (.72, .40, .05), (.62, .10, .03)])):
    sternwerk('buntglas_' + n_, (.46, .30, .10), b_[0], zelle=.115, rau=(.4, .25), tief=.004, bunt=b_, dichte=.95)       # bunte Scheiben in Messingstegen
for n_, f_, g_ in (('tuch_r', (.40, .05, .05), (.58, .42, .20)), ('tuch_b', (.05, .14, .34), (.62, .56, .44)), ('tuch_o', (.62, .33, .06), None), ('tuch_w', (.64, .61, .53), None), ('tuch_g', (.05, .22, .16), (.60, .42, .12)), ('tuch_d', (.07, .07, .08), None)):
    faltentuch(n_, f_, g_, breite=.14)


def bogenholz(name):
    """Brüstung des Erkers: Reihe flacher Blendbögen aus Leisten über Brettern"""
    k = K._neu(name, None, .85); u = k.plus(k.x, k.z); z = .30; fx = k.mal(_teil(k, u, z), z); y = k.math('SUBTRACT', k.y, .26); d = k.math('SQRT', k.plus(k.mal(fx, fx), k.mal(k.math('MAXIMUM', y, 0.), k.math('MAXIMUM', y, 0.)))); da = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', d, .118)), .012, .018, 1, 0); da = k.mal(da, k.math('GREATER_THAN', k.y, .06)); fu = k.spanne(k.math('ABSOLUTE', _teil(k, k.y, .14)), .47, .5, 1, 0)
    c = k.farbmal(k.farbmal(k.bild(K._tex('PaintedWood009C', 'color'), 1.1), tuple(float(f / max(x, .02)) for x, f in zip(K._mittel('PaintedWood009C'), HOLZ))), k.vek(*[k.math('ADD', k.mal(da, .42), k.spanne(k.mal(fu, k.math('SUBTRACT', 1., da)), 0, 1, .82, .35))] * 3)); c, r, nrm = K._altern(k, c, .72, .5, .10, .2, 0, STAUB, .003, .3, (.30, .22, .15)); k.fertig(c, r, k.relief(da, 1., .014, nrm))


_teil = lambda k, v, m: k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', v, m)), .5)
bogenholz('bogenholz')


def arkadenkante(b, x0, x1, yu, yo, z, tief, n, mat, mb=None):
    """Eine Reihe kleiner hängender Spitzbögen (Muqarnas-Fries): Vorderseite in z, Unterseiten bis z - tief"""
    s = (x1 - x0) / n; h = (yo - yu) * .82; li = [(x0, yu)]
    for i in range(n):
        m = x0 + (i + .5) * s; r = s * .40; li += [(m - r, yu), (m - r, yu + h * .45), (m - r * .62, yu + h * .82), (m, yu + h), (m + r * .62, yu + h * .82), (m + r, yu + h * .45), (m + r, yu)]
    li += [(x1, yu)]; b.flaeche([(x, y, z) for x, y in li] + [(x1, yo, z), (x0, yo, z)], mat); netz(b, [[(x, y, z) for x, y in li], [(x, y, z - tief) for x, y in li]], mb or mat, ((x0 + x1) / 2, yu - 9, z + .3))


# ---------- Maschrabiyya ----------
def maschrabiyya(name, w, t, ya, yg, felder, sitz, gewicht, stufen=3, **meta):
    """Holzerker: Kragbalken, Brüstung mit Blendbögen (ya hoch), zwei Reihen gedrechselter Gitter bis yg, Gesims und schräges Bretterdach mit Zackenkante"""
    b = K.teil(name, 'og', sitz=sitz, gewicht=gewicht, familie='masch', **meta); h = w / 2; ab = t * .42
    for x in ((-h + .12, 0, h - .12) if w > 1.3 else (-h + .10, h - .10)):   # Konsolen aus übereinander gelegten Balken
        for i in range(stufen):
            z1 = t * (i + 1) / stufen - .02; y1 = -(stufen - 1 - i) * .13; b.quader(x - .05, y1 - .13, 0, x + .05, y1, z1, 'mholz', ohne='ho'); b.viereck((x - .05, y1, 0), (x - .05, y1, z1), (x + .05, y1, z1), (x + .05, y1, 0), 'mholz_d')
    b.quader(-h - .02, 0, 0, h + .02, .07, t + .02, 'mholz', ohne='hou'); platte(b, [(-h - .02, 0, 0), (h + .02, 0, 0), (h + .02, 0, t + .02), (-h - .02, 0, t + .02)], 'mholz_d', (0, -9, 0)); platte(b, [(-h - .02, .07, t - .04), (h + .02, .07, t - .04), (h + .02, .07, t + .02), (-h - .02, .07, t + .02)], 'mholz_d', (0, 9, 0))
    b.quader(-h, .07, 0, h, ya, t - .02, 'bogenholz', ohne='hou'); b.quader(-h + .03, ya, 0, h - .03, yg, t - .06, 'gitter', ohne='hou'); ym = ya + (yg - ya) * .56
    for y, d in ((ya, .07), (ym, .05), (yg - .05, .05)):
        gurt(b, -h, h, t - .01, y, y + d, .05, 'mholz')
    for i in range(felder + 1):
        x = -h + .035 + (w - .07) * i / felder; b.quader(x - .032, ya + .07, t - .07, x + .032, yg - .05, t - .012, 'mholz', ohne='hou')
    for s in (-1, 1):
        x = s * h; b.quader(min(x, x - s * .032), ya + .07, 0, max(x, x - s * .032), yg - .05, .07, 'mholz', ohne='hou'); b.quader(min(x, x - s * .032), ya + .07, t * .5 - .02, max(x, x - s * .032), yg - .05, t * .5 + .02, 'mholz', ohne='hou')
    n = felder * 2
    for i in range(felder):   # kleine Klappen im unteren Gitter: zwei stehen offen
        if felder < 3 or i != 1:
            m = -h + .035 + (w - .07) * (i + .5) / felder; q = w / felder * .19; yk = ya + .11; b.flaeche([(m - q, yk, t - .052), (m + q, yk, t - .052), (m + q, yk + .17, t - .052), (m + q * .6, yk + .24, t - .052), (m, yk + .28, t - .052), (m - q * .6, yk + .24, t - .052), (m - q, yk + .17, t - .052)], 'dunkel')
    yd = yg + .16; b.quader(-h - .02, yg, 0, h + .02, yd, t + .02, 'mschnitz', ohne='hou'); v = .16; platte(b, [(-h - .1, yd - .02, t + v), (h + .1, yd - .02, t + v), (h + .1, yd + .20, 0), (-h - .1, yd + .20, 0)], 'balken', (0, 9, 9)); platte(b, [(-h - .1, yd - .05, t + v), (h + .1, yd - .05, t + v), (h + .1, yd + .17, 0), (-h - .1, yd + .17, 0)], 'mholz_d', (0, -9, 0))
    for s in (-1, 1):
        x = s * (h + .1); platte(b, [(x, yd - .05, t + v), (x, yd - .02, t + v), (x, yd + .20, 0), (x, yd, 0)], 'mholz', (x + s, yd, 0))
    n = int(round((w + .2) / .13)); s = (w + .2) / n; li = [(-h - .1, yd - .13)]
    for i in range(n):
        x = -h - .1 + i * s; li += [(x + s * .5, yd - .18), (x + s, yd - .13)]
    b.flaeche([(x, y, t + v + .004) for x, y in li] + [(h + .1, yd - .015, t + v + .004), (-h - .1, yd - .015, t + v + .004)], 'mholz'); b.flaeche([(x, y, t + v - .010) for x, y in li[::-1]] + [(-h - .1, yd - .015, t + v - .010), (h + .1, yd - .015, t + v - .010)], 'mholz_d'); return b


maschrabiyya('og_k_masch', 1.84, .64, .50, 1.86, 3, .46, 2.6)
maschrabiyya('og_k_masch_klein', 1.08, .42, .40, 1.46, 2, .72, 1.8, stufen=2)

# ---------- Fenster der Steinhäuser ----------
LNI = bogen('gerade', -.60, .60, 0, 2.30)
b = K.teil('og_k_nische', 'og', loch=LNI, sitz=.42, gewicht=1.5, familie='masch')      # flache hohe Nische, oben zwei Reihen Muqarnas, unten das vergitterte Fenster: so sind die Fassaden der Muizz gegliedert
b.zug([(.13, 0), (.13, .035), (0, .035), (0, -.17)], LNI, 'fries'); F1, F2, F3 = 1.18, 1.62, 1.95
b.flaeche([(-.60, F1, -.17), (.60, F1, -.17), (.60, F2 + .02, -.17), (-.60, F2 + .02, -.17)], 'ablaq'); b.viereck((-.60, 0, -.17), (-.40, 0, -.17), (-.40, F1, -.17), (-.60, F1, -.17), 'ablaq'); b.viereck((.40, 0, -.17), (.60, 0, -.17), (.60, F1, -.17), (.40, F1, -.17), 'ablaq')
b.viereck((-.60, F2 + .02, -.17), (.60, F2 + .02, -.17), (.60, F3, -.17), (-.60, F3, -.17), 'stein_d'); b.viereck((-.60, F3, -.09), (.60, F3, -.09), (.60, 2.30, -.09), (-.60, 2.30, -.09), 'stein_d'); arkadenkante(b, -.60, .60, F2 - .16, F3, -.09, .08, 5, 'stein'); arkadenkante(b, -.60, .60, F3 - .02, 2.30, -.02, .07, 5, 'stein'); platte(b, [(-.60, F3, -.09), (.60, F3, -.09), (.60, F3, -.17), (-.60, F3, -.17)], 'stein_d', (0, -9, 0))
LNF = bogen('gerade', -.40, .40, .02, F1); b.zug([(0, -.17), (0, -.27)], LNF, 'stein'); b.scheibe(LNF, -.25, 'gitter'); ring(b, -.40, .02, .40, F1, .06, .06, .06, .06, -.20, -.25, 'mholz'); b.quader(-.03, .08, -.25, .03, F1 - .06, -.205, 'mholz', ohne='hou')

LQA = spitz(1.10, .98)
b = K.teil('og_k_qamariya', 'og', loch=LQA, sitz=.62, gewicht=1.1, familie='masch')    # Gipsgitterfenster mit bunten Scheiben unter einem Bogen aus hellen und roten Keilsteinen
b.zug([(.25, 0), (.25, .03), (.04, .03), (0, .01), (0, -.16)], LQA, 'ablaq_f'); b.scheibe(LQA, -.14, 'gipsgitter'); b.quader(-.045, 0, -.14, .045, 1.0, -.100, 'stein', ohne='hou'); b.quader(-.55, .96, -.14, .55, 1.04, -.095, 'stein', ohne='hlr')
LFE = bogen('gerade', -.47, .47, 0, 1.42)
b = K.teil('og_k_fenster', 'og', loch=LFE, sitz=.84, gewicht=1.7, familie='masch')      # Fenster mit Eisengitter unter einem verzahnten Sturz aus zweierlei Stein
b.zug([(.05, 0), (.05, .018), (0, .018), (0, -.24)], LFE, 'stein'); b.quader(-.72, 1.47, 0, .72, 1.80, .024, 'ablaq_s', ohne='h'); b.scheibe(LFE, -.22, 'dunkel'); laden(b, -.465, -.24, .01, 1.41, z0=-.20, mat='mholz', lam='mlamellen'); laden(b, .24, .465, .01, 1.41, z0=-.20, mat='mholz', lam='mlamellen'); b.quader(-.24, 0, -.215, .24, 1.41, -.19, 'gitter', ohne='h'); b.gitter(-.47, 0, .47, 1.42, -.045, 6, 6, 'eisen', d=.020)
LKL = bogen('gerade', -.26, .26, 0, .70)
b = K.teil('og_k_klein', 'og', loch=LKL, sitz=1.06, gewicht=.9, familie='masch'); b.zug([(.08, 0), (.08, .02), (0, .02), (0, -.18)], LKL, 'stein'); b.scheibe(LKL, -.12, 'gitter'); ring(b, -.26, 0, .26, .70, .045, .045, .045, .045, -.085, -.12, 'mholz')

# ---------- Fenster der schlichten Putzhäuser ----------
LPL = bogen('gerade', -.50, .50, 0, 1.36); GEW = [(.08, 0), (.08, .025), (0, .025), (0, -.18)]
for n_, art, g_ in (('og_k_p_offen', 'offen', 2.4), ('og_k_p_zu', 'zu', 2)):
    b = K.teil(n_, 'og', loch=LPL, sitz=.92, gewicht=g_, familie='putz'); b.zug(GEW, LPL, 'putz'); bank(b, 1.0)
    if art == 'offen':
        b.fenster(LPL, .15, 'holz', 'glas', nx=2, ny=3)
    laeden_paar(b, 1.0, 1.36, art)
LPB = bogen('gerade', -.48, .48, 0, 2.20); BX = 1.02
b = K.teil('og_k_p_balkon', 'og', loch=LPB, sitz=.06, gewicht=1.5, familie='putz', balkon=1); b.zug([(.07, 0), (.07, .02), (0, .02), (0, -.18)], LPB, 'putz'); laeden_paar(b, .96, 2.20, 'halb'); b.quader(-BX, -.11, 0, BX, -.01, .74, 'lack', ohne='h')      # hölzerner Balkon mit gedrechselten Stäben auf Balkenkonsolen
for x in (-.74, 0, .74):
    b.quader(x - .05, -.24, 0, x + .05, -.11, .60, 'lack_d', ohne='ho'); b.quader(x - .05, -.36, 0, x + .05, -.24, .34, 'lack_d', ohne='ho')
for x0, z0, x1, z1, m in ((-BX + .04, .70, BX - .04, .70, 9), (-BX + .04, .70, -BX + .04, .02, 3), (BX - .04, .70, BX - .04, .02, 3)):
    for y, d in ((.86, .055), (.10, .045)):
        stange(b, (x0, y, z0), (x1, y, z1), d, 'lack', n=4)
    for i in range(m):
        t = (i + .75 if z1 != z0 else i + .5) / (m + (.25 if z1 != z0 else 0)); b.dreh([(.014, .11), (.032, .34), (.014, .52), (.026, .70), (.014, .85)], x0 + (x1 - x0) * t, z0 + (z1 - z0) * t, 4, 'lack')
for s in (-1, 1):
    b.quader(s * (BX - .04) - .04, -.01, .66, s * (BX - .04) + .04, .98, .74, 'lack', ohne='u')

# ---------- Portal über zwei Geschosse ----------
BP, PZ, NT, NW, H1, H2 = 3.0, .15, .92, 1.80, 3.8, 3.3; n2 = NW / 2; ZH = -NT       # Feldbreite, Vorsprung, Tiefe und Breite der Nische, Höhe unten und oben
ZIEL = (0, 1.5, .5)


def portalrand(b, h, frei, mat='ablaq_d'):
    """Pfeiler links und rechts samt Wangen und geschnitztem Randstreifen. frei: bis zu dieser Höhe steht die Nische gerade"""
    for s in (-1, 1):
        x = s * BP / 2; platte(b, [(x, 0, 0), (x, 0, PZ), (x, h, PZ), (x, h, 0)], mat, (x * 9, 1, 0)); xi = s * (BP / 2 - .19); b.quader(min(xi, xi + s * .13), 0, PZ, max(xi, xi + s * .13), h, PZ + .035, 'fries', ohne='hou')
        platte(b, [(s * n2, 0, ZH), (s * n2, 0, PZ), (s * n2, frei, PZ), (s * n2, frei, ZH)], mat, (0, 1, -.4))


b = K.teil('portal_unten', 'erker', art='eg', tuer=1, breite=BP, ab=2, boden=1, waende=['ablaq', 'kalkstein'])
portalrand(b, H1, H1); T0, DW, DH = .14, .62, 2.42
for s in (-1, 1):
    b.viereck(*[(s * x, y, PZ) for x, y in ((n2, 0), (BP / 2, 0), (BP / 2, H1), (n2, H1))][::s], 'ablaq'); b.viereck(*[(s * x, y, ZH) for x, y in ((DW, T0), (n2, T0), (n2, DH), (DW, DH))][::s], 'ablaq_d')
    a0, a1 = sorted((s * DW, s * n2)); b.quader(a0, T0, ZH, a1, .74, -.02, 'stein', ohne='uh' + ('l' if s < 0 else 'r')); a0, a1 = sorted((s * (DW - .03), s * n2)); b.quader(a0, .74, ZH, a1, .82, .02, 'marmor', ohne='uh' + ('l' if s < 0 else 'r'))      # Sitzbänke
b.quader(-n2, DH, ZH - .01, n2, DH + .42, ZH + .03, 'ablaq_s', ohne='hlru'); b.viereck((-n2, DH + .42, ZH), (n2, DH + .42, ZH), (n2, H1, ZH), (-n2, H1, ZH), 'ablaq_d'); ring(b, -.70, DH + .56, .70, H1 - .10, .09, .09, .09, .09, ZH + .04, ZH, 'fries'); b.viereck((-.61, DH + .65, ZH + .012), (.61, DH + .65, ZH + .012), (.61, H1 - .19, ZH + .012), (-.61, H1 - .19, ZH + .012), 'fries')
LT = bogen('gerade', -DW, DW, T0, DH); b.zug([(0, ZH), (0, ZH - .20)], LT, 'marmor'); b.scheibe(LT, ZH - .18, 'bronze'); b.quader(-.018, T0, ZH - .18, .018, DH, ZH - .15, 'erz', ohne='hou')
for s in (-1, 1):
    x = s * .13; b.quader(x - .012, 1.10, ZH - .18, x + .012, 1.42, ZH - .11, 'erz', ohne='h')
platte(b, [(-n2, T0, ZH), (n2, T0, ZH), (n2, T0, PZ), (-n2, T0, PZ)], 'marmor', (0, 9, 0)); b.quader(-1.12, 0, PZ, 1.12, T0, PZ + .34, 'marmor', ohne='hu')

b = K.teil('portal_oben', 'erker', art='og', breite=BP, ab=2, waende=['ablaq', 'kalkstein'])
YM = 1.10; portalrand(b, H2, YM, 'ablaq_od'); b.viereck((-n2, 0, ZH), (n2, 0, ZH), (n2, YM, ZH), (-n2, YM, ZH), 'ablaq_od'); LO = bogen('gerade', -.34, .34, .12, .90); b.zug([(.09, ZH), (.09, ZH + .03), (0, ZH + .03), (0, ZH + .004)], LO, 'fries'); b.scheibe(LO, ZH + .006, 'gitter')
um = muqarnas(b, NW, NT + PZ, YM, [(.28, .94), (.28, .87), (.26, .80)], 'stein', 'stein', rippen=8, z0=PZ, ecken='stein_d')
mi = len(um) // 2; rechts, links = um[:mi + 1], um[mi:]
b.flaeche([(n2, 0, PZ), (BP / 2, 0, PZ), (BP / 2, H2, PZ), (0, H2, PZ)] + [(x, y, PZ) for x, y in rechts[::-1]], 'ablaq_o'); b.flaeche([(0, H2, PZ), (-BP / 2, H2, PZ), (-BP / 2, 0, PZ), (-n2, 0, PZ)] + [(x, y, PZ) for x, y in links[::-1]], 'ablaq_o')
b.quader(-BP / 2 + .06, H2 - .26, PZ, BP / 2 - .06, H2 - .10, PZ + .040, 'fries', ohne='h')

# ---------- Türen und Fenster im Erdgeschoss ----------
LTB = spitz(1.22, 1.62)
b = K.teil('eg_k_tuer', 'eg', art='tuer', loch=LTB, sitz=.14, gewicht=1.6, boden=1, waende=['ablaq', 'kalkstein'])   # Bogentür mit Bronzesternen unter verzahnten Keilsteinen
b.zug([(.27, 0), (.27, .035), (.03, .035), (0, .02), (0, -.26)], LTB, 'ablaq_t'); b.scheibe(LTB, -.23, 'bronze'); b.quader(-.018, 0, -.23, .018, 1.62, -.20, 'erz', ohne='hou'); b.quader(-.61, 1.60, -.23, .61, 1.68, -.18, 'balken', ohne='hlr'); b.quader(-.95, -.14, 0, .95, .004, .34, 'marmor', ohne='hu')
for x in (-.12, .12):
    b.quader(x - .012, .95, -.23, x + .012, 1.22, -.17, 'erz', ohne='h')
LTK = bogen('gerade', -.47, .47, 0, 1.88)
b = K.teil('eg_k_tuer_klein', 'eg', art='tuer', loch=LTK, sitz=.06, gewicht=1.7, boden=1)                             # genagelte Holztür: auch in niedrigen Häusern und Putzhäusern
b.zug([(.11, 0), (.11, .03), (0, .03), (0, -.22)], LTK, 'stein'); b.scheibe(LTK, -.18, 'nagel'); b.quader(-.014, 0, -.18, .014, 1.88, -.155, 'mholz', ohne='hou'); b.quader(-.62, -.08, 0, .62, .004, .28, 'marmor', ohne='hu')
LEF = bogen('gerade', -.42, .42, 0, 1.08)
b = K.teil('eg_k_fenster', 'eg', art='fenster', loch=LEF, sitz=1.28, gewicht=2); b.zug([(.09, 0), (.09, .025), (0, .025), (0, -.24)], LEF, 'stein'); b.scheibe(LEF, -.20, 'gitter'); b.gitter(-.42, 0, .42, 1.08, -.05, 5, 5, 'eisen', d=.020)
LSA = bogen('gerade', -.80, .80, 0, 1.95)
b = K.teil('eg_k_sabil', 'eg', art='fenster', loch=LSA, sitz=.78, gewicht=.5, einmal=1, bank=0, waende=['ablaq', 'kalkstein'])   # Sabil: das große Bronzegitter eines alten Brunnenhauses, davor die Marmorplatte für die Becher
b.zug([(.12, 0), (.12, .035), (0, .035), (0, -.26)], LSA, 'fries'); b.scheibe(LSA, -.24, 'dunkel')
for i in range(9):
    b.stab((-.80 + 1.6 * (i + .5) / 9, 0, -.06), (-.80 + 1.6 * (i + .5) / 9, 1.95, -.06), .030, 'erz')
for i in range(10):
    b.stab((-.80, 1.95 * (i + .5) / 10, -.045), (.80, 1.95 * (i + .5) / 10, -.045), .030, 'erz')
b.quader(-1.0, -.10, 0, 1.0, .004, .34, 'marmor', ohne='h'); [konsole(b, x, -.10, .28, .30, 'stein', d=.07) for x in (-.72, 0, .72)]

# ---------- Ladenfronten ----------
WB, YB = 1.86, 1.94
LBG = bogen('rund', -WB / 2, WB / 2, 0, YB, n=24)
b = K.teil('front_bogen', 'eg', art='laden', loch=LBG, sitz=.08, boden=1, breit=1)     # Gewölbeladen im Steinbogen: Brett im Bogenfeld, die Türflügel stehen offen an der Wand
b.zug([(.20, 0), (.20, .028), (0, .028), (0, -.18)], LBG, 'ablaq_l'); nische(b, WB, YB, .92, z=-.18, unten='innen_o'); b.quader(-WB / 2, YB - .10, -.18, WB / 2, YB, -.02, 'lack', ohne='hlro'); platte(b, [(-WB / 2, YB, -.18), (WB / 2, YB, -.18), (WB / 2, YB, -.02), (-WB / 2, YB, -.02)], 'lack_d', (0, 9, 0)); b.quader(-1.0, -.08, 0, 1.0, .004, .36, 'marmor', ohne='hu')
for s in (-1, 1):
    x0, x1 = sorted((s * (WB / 2 + .01), s * (WB / 2 + .40))); b.quader(x0, .0, .03, x1, YB - .12, .075, 'lack', ohne='h')
    for y0, y1 in ((.10, .60), (.72, YB - .22)):
        ring(b, x0 + .03, y0, x1 - .03, y1, .05, .05, .05, .05, .092, .075, 'lack')
for key in ('nahas', 'attara', 'kutub', 'hadaya'):
    bildflaeche('bl_' + key, 's_k_' + key, -WB / 2, YB, WB, WB / 2, hell=.86, dichte=.95, rau=.6); c_ = K.teil('x_lun_' + key, 'eg'); c_.flaeche([(x, y, -.05) for x, y in LBG[2:]], 'bl_' + key)

WHO, HHO = 2.20, 2.06
LHO = bogen('gerade', -WHO / 2, WHO / 2, 0, HHO)


def holzfront(b, zu=False):
    """Hölzerne Ladenfront: geschnitzte Pfosten, Schildbrett mit Gesims"""
    b.zug([(0, 0), (0, -.10)], LHO, 'lack')
    for s in (-1, 1):
        x0, x1 = sorted((s * WHO / 2, s * (WHO / 2 + .15))); b.quader(x0, 0, 0, x1, HHO, .06, 'schnitzholz', ohne='hu'); b.quader(x0 - .015, 0, 0, x1 + .015, .26, .085, 'lack', ohne='hu')
    b.quader(-WHO / 2 - .15, HHO, 0, WHO / 2 + .15, HHO + .10, .10, 'lack', ohne='h'); b.quader(-1.24, -.08, 0, 1.24, .004, .32, 'marmor', ohne='hu')


b = K.teil('front_holz', 'eg', art='laden', loch=LHO, sitz=.08, boden=1, breit=1); holzfront(b); nische(b, WHO, HHO, .90, z=-.10, unten='innen_o'); YS['front_holz'] = HHO + .10
b = K.teil('eg_k_zu', 'eg', art='laden', loch=LHO, sitz=.08, gewicht=.8, boden=1, breit=1, neutral=1); holzfront(b); b.scheibe(LHO, -.10, 'lack')      # geschlossen: vier Klappflügel mit Querriegel
b.quader(-WHO / 2 - .15, HHO + .10, 0, WHO / 2 + .15, HHO + .55, .06, 'schnitzholz', ohne='h')
for i in range(4):
    x0 = -WHO / 2 + .02 + i * WHO / 4
    for y0, y1 in ((.10, .86), (1.02, HHO - .10)):
        ring(b, x0 + .02, y0, x0 + WHO / 4 - .06, y1, .07, .07, .07, .07, -.075, -.10, 'lack')
b.quader(-WHO / 2 + .05, .90, -.10, WHO / 2 - .05, .97, -.05, 'eisen', ohne='h')
for n_ in AUSLAGEN:
    auslage(n_, glas=.35 if n_ in ('silber', 'suess', 'parfum') else 0.)
for n_ in sorted({x[2] for x in LAEDEN.values() if x[2]}):
    schild(n_)

# ---------- Zutaten vor den Läden ----------
b = K.teil('x_dach', 'eg'); bretterdach(b, -1.24, 1.24, 3.02, .92, fall=.20)
saecke('x_saecke', [(-.86, .34, .15), (-.54, .44, .13), (.86, .34, .16), (.55, .46, .13)]); stuehle('x_stuehle', [(-.95, .62, 25), (.92, .66, -40)])


def teller(b, x, y, z, r, mat, kipp=0., n=14):
    """Getriebenes Tablett, lehnt oder hängt; kipp neigt es nach hinten"""
    kr = lambda q, d: [(x + q * math.cos(t), y + q * math.sin(t) * math.cos(kipp), z + d - q * math.sin(t) * math.sin(kipp)) for t in np.linspace(0, 2 * math.pi, n + 1)]
    b.flaeche(kr(r * .80, 0.)[:-1], 'gravur' if mat == 'messing' else 'gravur_k'); netz(b, [kr(r * .80, 0.), kr(r, .018)], mat, (x, y, z + 9)); netz(b, [kr(r, .018), kr(r * 1.02, .0)], mat, (x, y, z + 9))


b = K.teil('x_kupfer', 'eg')   # Tabletts an den Türflügeln und am Boden, Kannen und Kessel auf der Stufe
for x, y, r, m in ((-1.13, 1.52, .175, 'messing'), (-1.13, 1.10, .15, 'kupfer'), (-1.13, .74, .13, 'messing'), (1.13, 1.48, .165, 'kupfer'), (1.13, 1.08, .17, 'messing'), (1.13, .72, .12, 'kupfer')):
    teller(b, x, y, .10, r, m, n=12)
teller(b, -.92, .26, .40, .36, 'messing', .32); teller(b, .98, .22, .38, .30, 'kupfer', .32)
KANNE = [(.055, -.08), (.075, -.06), (.05, .0), (.125, .12), (.12, .22), (.045, .34), (.06, .42), (.0, .50)]
for x, z, g_, m in ((-.52, .46, 1., 'messing'), (.56, .44, 1.15, 'kupfer'), (.30, .56, .7, 'messing')):
    b.dreh([(r * g_, -.08 + (y + .08) * g_) for r, y in KANNE], x, z, 9, m)


def haengelaterne(b, x, y, z, g, glas, mat='messing', n=6):
    """Kairoer Laterne aus Blech und buntem Glas, Spitze oben bei y"""
    b.dreh([(.0, y - .62 * g), (.05 * g, y - .56 * g), (.11 * g, y - .44 * g)], x, z, n, mat); b.dreh([(.11 * g, y - .44 * g), (.125 * g, y - .20 * g)], x, z, n, glas); b.dreh([(.14 * g, y - .20 * g), (.07 * g, y - .09 * g), (.02 * g, y)], x, z, n, mat); stange(b, (x, y - .01, z), (x, y + .31, z), .010, 'eisen')


b = K.teil('x_laternen', 'eg')
for i, (x, z, g_, m) in enumerate(((-.98, .50, 1.15, 'buntglas_r'), (-.62, .30, .85, 'buntglas_g'), (-.30, .62, .7, 'buntglas_b'), (.34, .60, .75, 'buntglas_r'), (.66, .32, .9, 'buntglas_b'), (1.0, .52, 1.2, 'buntglas_g'))):
    haengelaterne(b, x, 2.66 - z * .20, z, g_, m)
b = K.teil('x_stoffe', 'eg')   # Stoffbahnen hängen neben dem Eingang, Ballen stehen auf der Stufe
for i, (x, m, y1) in enumerate(((-1.16, 'tuch_r', 2.02), (1.16, 'tuch_g', 2.02))):
    tuch(b, [(y1, x - .15, x + .15), (y1 - .8, x - .16, x + .15), (y1 - 1.62, x - .15, x + .16)], .15, m, 2, .022, 8 + i)
for i, (x, z, m, h) in enumerate(((-.84, .20, 'tuch_b', .98), (-.72, .24, 'tuch_o', .90), (.80, .20, 'tuch_r', .95), (.92, .24, 'tuch_w', .86))):
    stange(b, (x, -.05, z), (x + (.02 if i % 2 else -.02), h, z - .13), .115, m, n=7, kappe='q')
b = K.teil('x_haengt', 'eg')   # Tücher und Gewänder an den Türflügeln
for x, m, s_ in ((-1.13, 'tuch_b', 3), (1.13, 'tuch_o', 4)):
    tuch(b, [(1.78, x - .17, x + .17), (1.2, x - .18, x + .17), (.55, x - .17, x + .18)], .13, m, 2, .022, s_)
b = K.teil('x_teppiche', 'eg')
for x, m in ((-1.14, 'tuch_r'), (1.14, 'tuch_b')):
    tuch(b, [(2.0, x - .20, x + .20), (1.2, x - .20, x + .20), (.42, x - .20, x + .20)], .12, m, 1, .012, 5)
for x, z, m in ((-.80, .36, 'tuch_o'), (-.80, .52, 'tuch_r'), (.82, .38, 'tuch_g')):
    b.quader(x - .32, -.08, z - .075, x + .32, .08, z + .075, m, ohne='u')

# ---------- Bänder, Brüstung ----------
b = K.teil('sims_k', 'sims', breite=2.0)         # Hohlkehle, darauf die glatte Abdeckung: 3 cm tief in der Mauer, kein Himmel darunter
b.profil([(0, -.34), (.02, -.34), (.02, -.24), (.05, -.12), (.13, -.03), (.13, .03), (0, .05)], 0, 2.0, 'stein'); b.quader(0, ATT - .03, -.29, 2.0, ATT + .06, .04, 'stein', ohne='lr')
b = K.teil('band_fries', 'band', breite=2.04, waende=['ablaq', 'kalkstein']); b.profil([(0, -.14), (.035, -.14), (.035, .14), (0, .14)], 0, 2.04, 'fries')        # geschnitztes Band zwischen den Geschossen
b = K.teil('krone_lilie', 'krone', breite=.72, reihen=1, rundum=1, waende=['ablaq'])   # dreiblättrige Zinnen der Mamluken
LI = [(-.30, ATT - .05), (.30, ATT - .05), (.30, ATT + .16), (.20, ATT + .20), (.27, ATT + .30), (.24, ATT + .40), (.12, ATT + .40), (.10, ATT + .48), (.0, ATT + .62), (-.10, ATT + .48), (-.12, ATT + .40), (-.24, ATT + .40), (-.27, ATT + .30), (-.20, ATT + .20), (-.30, ATT + .16)]
b.flaeche([(x + .36, y, .02) for x, y in LI], 'stein'); b.flaeche([(x + .36, y, -.20) for x, y in LI[::-1]], 'stein_d'); netz(b, [[(x + .36, y, .02) for x, y in LI[1:] + LI[:1]], [(x + .36, y, -.20) for x, y in LI[1:] + LI[:1]]], 'stein_d', (.36, ATT + 9, 0))

# ---------- Dach ----------
dach_schuessel('dach_schuessel_a', 25, 1.05, .50); dach_schuessel('dach_schuessel_b', -50, .75, .40); dach_schuessel('dach_schuessel_c', 100, 1.35, .60); dach_tank('dach_fass', fass=True); dach_tauben(); dach_haus(tuer='lack'); dach_leine('dach_leine', [('laken', 'tuch_w'), ('hemd', 'tuch_b'), ('hose', 'tuch_d'), ('kleid', 'tuch_o')])
b = K.teil('dach_holz', 'dach', gewicht=1, nur='flach'); rz = random.Random(4)   # alte Balken und Bretter, wie sie auf jedem Dach der Altstadt liegen
for i in range(9):
    x, y = rz.uniform(-.5, .5), .0 + (i // 3) * .11; w = rz.uniform(-.22, .22) + (math.pi / 2 if i % 3 == 2 and i > 3 else 0); l = rz.uniform(.7, 1.2); stange(b, (x * .4 - l * math.sin(w), y, (i % 3) * .24 - .24 - l * math.cos(w)), (x * .4 + l * math.sin(w), y + rz.uniform(0, .06), (i % 3) * .24 - .24 + l * math.cos(w)), .11, 'holz_d', n=4, kappe='q')

# ---------- Anbauten ----------
laterne(); wandschuessel(anteil=.05); klima(anteil=.22, waende=['putz']); klima('anbau_klima_stein', anteil=.05, waende=['ablaq', 'kalkstein']); fallrohr(waende=['putz'])
waesche('anbau_waesche_1', [('hemd', 'tuch_w'), ('hose', 'tuch_d'), ('hemd', 'tuch_b')], anteil=.05, waende=['putz']); waesche('anbau_waesche_2', [('laken', 'tuch_w'), ('handtuch', 'tuch_o')], anteil=.05, waende=['putz'])
bildflaeche('bt_shari', 's_t_shari', -.32, 0, .64, .32, hell=.85, dichte=.9); b = K.teil('anbau_gasse', 'anbau', platz='grenze', hoehe=2.5, anteil=.06, geschosse='eg', einmal=1, wort=0); b.viereck((-.32, 0, .02), (.32, 0, .02), (.32, .32, .02), (-.32, .32, .02), 'bt_shari'); b.quader(-.32, 0, 0, .32, .32, .02, 'schildrand', ohne='hv')

# ---------- Kachelbare Flächen ----------
QH, QR = (.86, .69, .475), (.565, .300, .172)
kachel('ablaqstein', 'sandstone_blocks_08', 4.2, quader=(.35, .70, .011, [QH, QR], .11), relief=.8, alt=1.7); kachel('kalkstein', 'sandstone_blocks_08', 4.2, quader=(.35, .62, .010, [QH, tuple(a_ * f for a_, f in zip(QH, (.97, .95, .92))), QH, tuple(a_ * f for a_, f in zip(QH, (.93, .90, .86)))], .15), relief=.8, alt=1.8)
kachel('putz', 'plastered_wall', 2.0, hell=.82, ruhig=.5); ziegelkachel()
kachel('dach', 'plastered_wall', 3.7, hell=.60, orm=True, ruhig=.9, malen=dachstaub(17, kies=.3, flicken=9, naht=2)); kachel('dach_erde', 'plastered_wall', 3.1, hell=.60, orm=True, ruhig=.9, malen=dachstaub(29, kies=.4, flicken=3))

# ---------- Spielart ----------
JS, NETZE = abschluss(LAEDEN)
LADEN = lambda *k, f=1.: [T('laden_' + x, gewicht=round(LAEDEN[x][4] * f, 2)) for x in k]
STEINTON = ['#ffffff', '#f6f0e6', '#fcf5ea', '#eee7da', '#f7eedc', '#e6ded0']
spielart(K, JS, NETZE, 'wueste_kairo', [
    *[T(n) for n in ('og_k_masch', 'og_k_masch_klein', 'og_k_nische', 'og_k_qamariya', 'og_k_fenster', 'og_k_klein', 'og_k_p_offen', 'og_k_p_zu', 'og_k_p_balkon', 'portal_unten', 'portal_oben', 'eg_k_tuer', 'eg_k_tuer_klein', 'eg_k_fenster', 'eg_k_sabil', 'eg_k_zu', 'sims_k', 'band_fries', 'krone_lilie')],
    T('og_k_klein', rolle='eg', art='fenster', sitz=1.5, gewicht=.9, familie=None), *LADEN(*LAEDEN), *DACHTEILE(dach_haus=1.6, dach_schuessel_a=1.4, dach_schuessel_b=1.3, dach_schuessel_c=1, dach_fass=1, dach_tauben=.9, dach_leine=.8, dach_holz=1.4),
    T('anbau_laterne', anteil=.12), T('anbau_schuessel'), T('anbau_klima'), T('anbau_klima_stein'), T('anbau_rohr'), T('anbau_waesche_1'), T('anbau_waesche_2'), T('anbau_gasse')], {
    'feld': [2.7, 3.5], 'geschoss': 3.3, 'erdgeschoss': 3.8, 'rand': .4,
    'wand': {'name': 'kalkstein', 'kachel': 'kalkstein', 'abplatzen': 0, 'feucht': .55, 'feuchtFarbe': '#a88f6c', 'algen': 0, 'flecken': .75, 'laufspuren': .6, 'gewicht': 1.5, 'familien': ['masch'], 'farben': STEINTON},
    'waende': [{'name': 'ablaq', 'kachel': 'ablaqstein', 'abplatzen': 0, 'feucht': .55, 'feuchtFarbe': '#a88f6c', 'algen': 0, 'flecken': .65, 'laufspuren': .6, 'gewicht': 1.4, 'familien': ['masch'], 'farben': STEINTON},
              {'name': 'putz', 'kachel': 'putz', 'mauer': 'ziegel', 'abplatzen': .35, 'feucht': .5, 'feuchtFarbe': '#a08765', 'algen': 0, 'flecken': .75, 'laufspuren': .6, 'gewicht': .9, 'familien': ['putz'], 'farben': ['#c8a662', '#d8c4a0', '#cbb592', '#dccba8', '#c9b08c', '#d3bf9c', '#bfae94', '#d9bd92']}],
    'farben': {'wand': STEINTON, 'akzent': ['#5b3d26', '#4d3321', '#6a4a2e', '#543823', '#614127', '#3f5a48', '#705236']},
    'dach': DACH(['#d3c5ac', '#bfb29c', '#c9b796'], 1.8, {'kachel': 'dach_erde', 'gewicht': .9, 'farben': ['#cbb594', '#b9a482', '#d5c3a2']}), 'haus': {'breite': [8, 15], 'traufsprung': 2.4},
    'erker': {'anteil': .16, 'von': 0, 'bis': 1, 'spalte': 'mitte'}, 'balkon': .4, 'balkonGeschosse': [1, 2, 3, 4], 'edel': 0, 'band': .6, 'dg': 0, 'krone': .3, 'symmetrie': .25, 'tueren': {'abstand': 11, 'mitte': .4, 'wand': 2.6, 'anteil': .7}, 'hof': {'fenster': .6}}, ['kalkstein', 'ablaqstein', 'putz', 'ziegel', 'dach', 'dach_erde'])
