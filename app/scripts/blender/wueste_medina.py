# Bausatz Wüste, Satz 2 von 3: Altstädte des Maghreb und Dörfer der Oasen. Ein Backlauf, drei Spielarten (dieselben Bilder wueste_medina_*.webp):
#   wueste_medina  Marrakesch, Fès: lachsrote Lehmwände, kleine vergitterte Fenster, Zelligentore mit grünem Ziegeldach, genagelte Türen, Strebepfeiler, überbaute Gassen, offene Budenläden
#   wueste_weiss   Sidi Bou Said, Medina von Tunis: gekalkte Würfel, blaue Nageltüren in Steinrahmen, bauchige Fensterkörbe, blaue Holzerker, Bougainvillea
#   wueste_dorf    Westufer von Luxor, Nubien, Oasen: niedrige Häuser aus geputztem Lehm, bemalte Tore, Lehmbänke, Palmbalken, Kuppeln und Tonnen, Taubentürme
# Aufruf: blender -b --factory-startup -P wueste_medina.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]     Schalter: siehe wueste_lib.py
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wueste_lib import *

LAEDEN = {   # Front, Auslage, Schild, Zutaten, Gewicht, Wort
    'tawabil': ('bude', 'gewuerz', 'm_tawabil', ['x_dach', 'x_saecke'], 1.2, 'توابل'), 'fakhar': ('putzbogen', 'keramik', 'm_fakhar', ['x_toepfe'], 1, 'فخار'), 'zarabi': ('putzbogen', 'teppich', 'm_zarabi', ['x_teppiche'], 1.1, 'زرابي'),
    'julud': ('bude', 'leder', 'm_julud', ['x_dach'], 1, 'جلود'), 'khayyat': ('bude', 'djellaba', 'm_khayyat', ['x_gewand'], 1, 'خياط تقليدي'), 'jazzar': ('bude', 'fleisch', 'm_jazzar', ['x_dach'], .6, 'جزار'), 'baqala': ('bude', 'kram', 'm_baqala', [], 1, 'مواد غذائية'),
    'makhbaza': ('putzbogen', 'brot', 'm_makhbaza', [], .8, 'مخبزة'), 'maqha': ('putzbogen', 'cafe', 'm_maqha', ['x_stuehle'], .9, 'مقهى'), 'khazaf': ('bude', 'keramik', 'm_khazaf', ['x_toepfe'], .8, 'خزف'), 'hadaya': ('putzbogen', 'souvenir', 'm_hadaya', [], .8, 'هدايا'), 'nahas': ('putzbogen', 'kupfer', 'm_nahas', [], .9, 'نحاس'),
    'bazar': ('putzbogen', 'souvenir', 'm_bazar', ['x_teppiche'], .9, 'بازار'),   # nur in Ägypten: Geschenke aus Nubien
}
AUSLAGEN = sorted({x[1] for x in LAEDEN.values()})
K = aufbau('wueste_medina', AUSLAGEN, flach=1408, alter={'oben': .4, 'unten': .35, 'russ': .22, 'kante': .5, 'kruste': .12})

# ---------- Materialien ----------
STOFFE['lack'][2]['dichte'] = .62
stoffe('beton_d', 'putz_w', 'marmor', 'holz', 'holz_d', 'balken', 'lack', 'lack_d', 'gruen', 'eisen', 'eisen_a', 'innen_u', 'innen_o', 'estrich', 'dunkel', 'plastik', 'schuessel', 'sack', 'korn', 'schildrand', 'glas', 'messing')
K.foto('putz', 'clay_plaster', 2.0, tint='wand', hell=.78, schmutz=.4, var=.08, streifen=.12, relief=.8, kante=.012, dreck=(.26, .19, .12), rau_fest=.93, dichte=.5)      # Lehmputz, von Hand verstrichen
K.foto('putz_d', 'clay_plaster', 2.0, tint='wand', hell=.78, schmutz=.4, var=.08, streifen=.12, relief=.8, kante=.012, dreck=(.26, .19, .12), rau_fest=.93, dichte=.24)
K.foto('stein', 'sandstone_blocks_08', 2.4, hell=.52, farbe=(1.04, .94, .74), schmutz=.4, var=.10, streifen=.15, relief=.35, kante=.007, dreck=SANDDRECK, dichte=.6)       # gelber Kalkstein der tunesischen Türrahmen
K.foto('schilf', 'reed_roof_04', 1.4, hell=.34, farbe=(1.05, .92, .66), schmutz=.4, var=.15, streifen=0, relief=1., kante=0, dreck=STAUB, dichte=.4)
K.foto('palme', 'palm_bark', .7, hell=.17, farbe=(1., .85, .64), schmutz=.3, var=.15, streifen=0, relief=1., kante=.004, dreck=STAUB, dichte=.6)
drechselgitter('gitter'); luefter('klima_v', -.19, .275, .20); nagelholz('nagel'); nagelholz('nagel_m', 'muster', dichte=1.); zellige('zellige'); sternwerk('gips', (.80, .74, .63), (.47, .41, .32), zelle=.185, rau=(.9, .9), tief=.012, dichte=.85); lamellen('lamellen'); K.farbton('ton', (.46, .22, .11), rau=.85, schmutz=.35, var=.18, dichte=.5); K.farbton('laub', (.075, .16, .045), rau=.8, schmutz=0, var=.45, dichte=.5); K.farbton('bluete', (.50, .035, .27), rau=.85, schmutz=0, var=.35, dichte=.6)
for n_, f_, g_ in (('tuch_r', (.36, .05, .05), (.56, .40, .20)), ('tuch_b', (.06, .13, .32), (.60, .55, .44)), ('tuch_o', (.60, .32, .06), None), ('tuch_w', (.64, .60, .50), None)):
    faltentuch(n_, f_, g_, breite=.16)


def nubisch(name):
    """Wandmalerei der Nubier: Reihen aus Dreiecken, Zacken und Streifen in Blau, Weiß, Ocker und Rostrot, mit der Hand gemalt und verblichen"""
    k = K._neu(name, None, .85); s = .20; x = k.plus(k.plus(k.x, k.mal(k.z, 1.)), k.mal(k.math('SUBTRACT', k.rauschen(3.1, 2, versatz=1.), .5), .035)); y = k.plus(k.y, k.mal(k.math('SUBTRACT', k.rauschen(2.7, 2, versatz=5.), .5), .03)); fx = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', x, s)), .5)); r = k.math('DIVIDE', y, .30); fy = k.math('FRACT', r); art = k.math('MODULO', k.math('FLOOR', r), 3.)
    drei = k.math('LESS_THAN', k.mal(fx, 2.), k.spanne(fy, .06, .72, 0, 1)); streif = k.math('GREATER_THAN', fy, .84); W_, B_, O_, R_ = (.66, .63, .55), (.05, .20, .42), (.58, .34, .08), (.40, .12, .06); f1 = k.mix(k.math('GREATER_THAN', art, .5), B_, R_); f1 = k.mix(k.math('GREATER_THAN', art, 1.5), f1, O_)
    c = k.mix(k.mal(drei, k.math('LESS_THAN', fy, .74)), W_, f1); c = k.mix(streif, c, k.mix(k.math('GREATER_THAN', art, .5), O_, B_)); c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(9, 4, versatz=3.), .25, .7, .74, 1.05)] * 3)); c, ra, nrm = K._altern(k, c, .95, .35, .08, .1, 0, STAUB, .006, 0, None); k.fertig(c, ra, nrm)


nubisch('nubisch')

# ---------- Fenster der Medina: klein, hoch oben, vergittert ----------
FA = [(.05, 0), (.05, .014), (0, .014), (0, -.30)]


def gitterfenster(name, w, h, sitz, gewicht, familie, sturz=True, nx=4, ny=4, **meta):
    lo = bogen('gerade', -w / 2, w / 2, 0, h); b = K.teil(name, 'og', loch=lo, sitz=sitz, gewicht=gewicht, familie=familie, **meta); b.zug(FA, lo, 'putz'); b.fenster(lo, .22, 'holz', 'glas', nx=2 if w > .45 else 1, ny=1, rb=.045); b.gitter(-w / 2, 0, w / 2, h, -.06, nx, ny, 'eisen')
    if sturz:
        b.quader(-w / 2 - .18, h + .014, -.02, w / 2 + .18, h + .13, .035, 'balken', ohne='h')
    return b


gitterfenster('og_m_klein', .58, .82, 1.10, 3, 'medina'); gitterfenster('og_m_luke', .34, .46, 1.50, 1.6, 'medina', sturz=False, nx=2, ny=2)
LMB = hufeisen(.66, .74, R(12), 20)
b = K.teil('og_m_bogen', 'og', loch=LMB, sitz=.90, gewicht=1.8, familie='medina')   # Hufeisenfenster mit weißem Gipsrahmen und geschmiedetem Gitter
b.zug([(.11, 0), (.11, .02), (0, .02), (0, -.24)], LMB, 'putz_w'); b.scheibe(LMB, -.22, 'glas'); b.quader(-.02, 0, -.22, .02, 1.12, -.18, 'holz', ohne='hou')
for i in range(5):
    x = -.33 + .66 * (i + .5) / 5; eisenstab(b, x, 0, .80 + math.sqrt(max(0, .34 ** 2 - x * x)) * .95, -.05, 'eisen')
for y in (.20, .50, .80):
    b.stab((-.34, y, -.035), (.34, y, -.035), .016, 'eisen')
b = K.teil('og_m_gitter', 'og', sitz=.85, gewicht=1.1, familie='medina')             # flacher Gitterkasten (Muscharabi) auf zwei Balken
b.quader(-.50, 0, 0, .50, 1.05, .20, 'gitter', ohne='huo'); ring(b, -.54, -.05, .54, 1.10, .07, .07, .07, .07, .225, .195, 'lack'); b.quader(-.54, -.05, 0, .54, .0, .19, 'lack', ohne='hvo'); b.quader(-.58, 1.10, 0, .58, 1.15, .28, 'lack', ohne='h'); b.quader(-.02, 0, .195, .02, 1.05, .215, 'lack', ohne='hou'); b.quader(-.48, .50, .195, .48, .54, .213, 'lack', ohne='hlr')
for x in (-.36, .36):
    b.quader(x - .045, -.15, 0, x + .045, -.05, .26, 'balken', ohne='ho')
LZM = zwilling(1.02, .86, steg=.12)
b = K.teil('og_m_zwilling', 'og', loch=LZM, sitz=.85, gewicht=.8, familie='medina'); b.zug([(.10, 0), (.10, .02), (0, .02), (0, -.24)], LZM, 'putz_w'); b.scheibe(LZM, -.20, 'gitter'); b.dreh([(.06, 0), (.045, .06), (.042, .70), (.075, .80)], 0, -.08, 9, 'marmor'); b.quader(-.09, .80, -.19, .09, .87, .0, 'marmor', ohne='h')

# ---------- Fenster in Weiß und Blau ----------
WF = [(.10, 0), (.10, .025), (0, .025), (0, -.16)]


def fensterkorb(b, w, h, bauch=.24, n=6):
    """Bauchiger Fensterkorb (Barmaqli): geschlossen, unten ausgebaucht, mit vier Ankern in der Wand, alles in einer Farbe"""
    x0, x1, zo = -w / 2, w / 2, .13; pf = [(h, zo), (h * .52, zo), (h * .30, zo + bauch * .72), (h * .10, zo + bauch), (-.06, zo + bauch * .62)]; orte = [(x0 + (x1 - x0) * i / (n - 1), None) for i in range(n)]
    for x, _ in orte:   # senkrechte Stäbe folgen der Bauchung
        for (ya, za), (yb, zb) in zip(pf, pf[1:]):
            stange(b, (x, ya, za), (x, yb, zb), .022, 'eisen_a')
        stange(b, (x, pf[-1][0], pf[-1][1]), (x, -.06, .04), .022, 'eisen_a')
    for y, z in [pf[0], pf[1], pf[2], pf[3], pf[4]]:
        stange(b, (x0 - .012, y, z), (x1 + .012, y, z), .026, 'eisen_a', n=4); [stange(b, (x, y, 0 if y > h * .9 or y < 0 else .035), (x, y, z), .022, 'eisen_a') for x in (x0, x1)]
    for x in (x0, x1):
        for y in (h, -.06):
            b.quader(x - .035, y - .035, 0, x + .035, y + .035, .012, 'eisen_a', ohne='h')


WQ, HQ = .92, 1.25
LQ = bogen('gerade', -WQ / 2, WQ / 2, 0, HQ)
b = K.teil('og_w_korb', 'og', loch=LQ, sitz=.95, gewicht=3, familie='weiss'); b.zug([(.05, 0), (.05, .02), (0, .02), (0, -.16)], LQ, 'putz'); laeden_paar(b, WQ, HQ, 'zu'); fensterkorb(b, WQ + .12, HQ)
b = K.teil('og_w_laden', 'og', loch=LQ, sitz=.95, gewicht=2, familie='weiss'); b.zug(WF, LQ, 'putz'); bank(b, WQ, 'putz'); b.fenster(LQ, .14, 'lack', 'glas', nx=2, ny=3); laeden_paar(b, WQ, HQ, 'offen')
LG_ = bogen('gerade', -.40, .40, 0, 1.45)
b = K.teil('og_w_gitter', 'og', loch=LG_, sitz=.85, gewicht=2, familie='weiss'); b.zug([(.16, 0), (.16, .03), (.10, .03), (.10, .012), (.03, .012), (.03, .03), (0, .03), (0, -.10)], LG_, 'putz'); b.scheibe(LG_, -.08, 'gitter'); ring(b, -.40, 0, .40, 1.45, .06, .06, .06, .06, -.045, -.08, 'lack'); b.quader(-.03, .06, -.08, .03, 1.39, -.048, 'lack', ohne='hou')
LKW = bogen('gerade', -.24, .24, 0, .66)
b = K.teil('og_w_klein', 'og', loch=LKW, sitz=1.45, gewicht=1.2, familie='weiss'); b.zug([(.07, 0), (.07, .02), (0, .02), (0, -.12)], LKW, 'putz'); b.scheibe(LKW, -.09, 'gitter'); ring(b, -.24, 0, .24, .66, .045, .045, .045, .045, -.06, -.09, 'lack')
EB, ET = 1.56, .60
b = K.teil('og_w_erker', 'og', sitz=.42, gewicht=1.1, familie='weiss')   # blauer Holzerker mit Lamellendach auf geschwungenen Konsolen
for x in (-.62, 0, .62):
    for d, (p, q) in ((0, ((0, -.52), (.20, -.40))), (0, ((.20, -.40), (.30, -.18))), (0, ((.30, -.18), (.50, -.06)))):
        b.quader(x - .035, min(p[1], q[1]) - .02, p[0], x + .035, -.05, q[0] + .02, 'lack', ohne='ho')
b.quader(-EB / 2 - .03, -.06, 0, EB / 2 + .03, 0, ET + .03, 'lack', ohne='hou'); platte(b, [(-EB / 2 - .03, -.06, 0), (EB / 2 + .03, -.06, 0), (EB / 2 + .03, -.06, ET + .03), (-EB / 2 - .03, -.06, ET + .03)], 'lack_d', (0, -9, 0)); b.quader(-EB / 2, 0, 0, EB / 2, .42, ET - .02, 'lack', ohne='hou'); b.quader(-EB / 2 + .03, .42, 0, EB / 2 - .03, 1.50, ET - .06, 'gitter', ohne='hou')
for x in (-EB / 2 + .035, -.26, .26, EB / 2 - .035):
    b.quader(x - .035, .42, ET - .07, x + .035, 1.50, ET - .02, 'lack', ohne='hou')
for x, o_ in ((-EB / 2, 'r'), (EB / 2 - .07, 'l')):
    b.quader(x, .42, .0, x + .07, 1.50, .07, 'lack', ohne='hou')
for y in (.42, .96, 1.44):
    gurt(b, -EB / 2, EB / 2, ET - .015, y, y + .06, .045, 'lack')
b.quader(-EB / 2, 1.50, 0, EB / 2, 1.62, ET, 'lack', ohne='hou'); platte(b, [(-EB / 2 - .10, 1.60, ET + .24), (EB / 2 + .10, 1.60, ET + .24), (EB / 2 + .10, 1.86, 0), (-EB / 2 - .10, 1.86, 0)], 'lamellen', (0, 9, 9)); platte(b, [(-EB / 2 - .10, 1.575, ET + .24), (EB / 2 + .10, 1.575, ET + .24), (EB / 2 + .10, 1.835, 0), (-EB / 2 - .10, 1.835, 0)], 'lack_d', (0, -9, 0))
for s in (-1, 1):
    x = s * (EB / 2 + .10); platte(b, [(x, 1.575, ET + .24), (x, 1.60, ET + .24), (x, 1.86, 0), (x, 1.62, 0)], 'lack', (x + s, 1.7, 0))
o = b._insel()
for i in range(11):   # ausgesägte Zackenkante
    xa = -EB / 2 - .10 + i * (EB + .20) / 11; s = (EB + .20) / 11; b.flaeche([(xa, 1.53, ET + .245), (xa + s / 2, 1.47, ET + .245), (xa + s, 1.53, ET + .245), (xa + s, 1.605, ET + .245), (xa, 1.605, ET + .245)], 'lack')

# ---------- Fenster der Dörfer ----------
LD1 = bogen('gerade', -.32, .32, 0, .62)
b = K.teil('og_d_laden', 'og', loch=LD1, sitz=1.12, gewicht=3, familie='lehm')       # kleines Fenster mit gestrichenem Brettladen, darum ein weiß gemalter Rand
b.zug([(.12, 0), (.12, .010), (0, .010), (0, -.22)], LD1, 'putz_w'); b.scheibe(LD1, -.14, 'lack'); b.quader(-.02, 0, -.14, .02, .62, -.12, 'lack', ohne='hou')
for y in (.12, .46):
    b.quader(-.29, y, -.14, .29, y + .05, -.12, 'lack', ohne='hlr')
gitterfenster('og_d_gitter', .50, .60, 1.25, 1.8, 'lehm', nx=4, ny=1); LDS = bogen('gerade', -.10, .10, 0, .42)
b = K.teil('og_d_luke', 'og', loch=LDS, sitz=1.42, gewicht=1.2, familie='lehm'); b.zug([(.035, 0), (.035, .012), (0, .012), (0, -.28)], LDS, 'putz'); b.scheibe(LDS, -.28, 'dunkel')

# ---------- Türen und Tore der Medina ----------
def tuerring(b, x, y, z):
    b.scheibe([(x + .048 * math.cos(t), y + .048 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]], z + .022, 'messing'); b.zug([(.0, z + .024), (.011, z + .040), (.022, z + .024)][::-1], [(x + .055 * math.cos(t), y - .04 + .055 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 10)[:-1]], 'messing')


WM, YM, NB = 1.25, 1.42, 24
LM = hufeisen(WM, YM, n=NB); bg = LM[2:]
b = K.teil('eg_tor_medina', 'eg', art='tuer', loch=LM, sitz=.12, gewicht=.8, boden=1, breit=1)   # Prunktor: Zellige-Sockel, geschnitzter Gips, Zedernholzfries, grünes Ziegeldach auf Sparren
PX, PY, PS = 1.04, 2.52, 1.12
for s in (-1, 1):
    q = lambda *p: [(s * x, y, .03) for x, y in p][::s]; b.flaeche(q((WM / 2, 0), (PX, 0), (PX, PS), (WM / 2, PS)), 'zellige'); half = [(abs(x), y) for x, y in (bg[NB // 2::-1] if s > 0 else bg[NB // 2:])]; b.flaeche(q((WM / 2, PS), (PX, PS), (PX, PY), (0, PY), *half), 'gips')
    x = s * PX; b.quader(min(x, x + s * .10), 0, 0, max(x, x + s * .10), PY + .06, .06, 'putz_w', ohne='hu')
b.quader(-PX, PS - .025, .03, -WM / 2 - .14, PS + .025, .045, 'zellige', ohne='hlr'); b.quader(WM / 2 + .14, PS - .025, .03, PX, PS + .025, .045, 'zellige', ohne='hlr'); b.zug([(.15, .03), (.15, .07), (.02, .07), (0, .05), (0, -.22)], LM, 'marmor'); b.scheibe(LM, -.20, 'nagel'); b.quader(-.014, 0, -.20, .014, 2.05, -.182, 'holz', ohne='hou')
for x in (-.14, .14):
    tuerring(b, x, 1.10, -.20)
b.quader(-PX - .10, PY + .06, 0, PX + .10, PY + .24, .09, 'balken', ohne='h')
for i in range(9):
    b.quader(-PX + .02 + i * .245, PY + .24, 0, -PX + .10 + i * .245, PY + .32, .30, 'balken', ohne='ho')
ziegeldach(b, -1.24, 1.24, 2.80, 3.06, .66, holz='balken', teil=.20, sparren=.5); b.quader(-.90, -.12, 0, .90, .004, .32, 'marmor', ohne='hu')

LD = hufeisen(1.02, 1.42, ueber=R(12), n=24)
b = K.teil('eg_tuer_medina', 'eg', art='tuer', loch=LD, sitz=.12, gewicht=2.4, boden=1)            # genagelte Bogentür mit hell geputztem Rahmen
b.zug([(.20, 0), (.20, .035), (.03, .035), (0, .02), (0, -.24)], LD, 'putz_w'); b.scheibe(LD, -.22, 'nagel'); b.quader(-.40, .06, -.22, .40, 1.58, -.205, 'nagel', ohne='h'); b.quader(-.40, 1.62, -.22, .40, 1.66, -.195, 'balken', ohne='h'); tuerring(b, -.28, 1.06, -.205); b.quader(-.75, -.12, 0, .75, .004, .28, 'marmor', ohne='hu')
LN = bogen('gerade', -.44, .44, 0, 1.78)
b = K.teil('eg_tuer_niedrig', 'eg', art='tuer', loch=LN, sitz=.05, gewicht=1.8, boden=1)           # niedrige Holztür unter einem Balkensturz: in jeder Gasse
b.zug([(.04, 0), (.04, .012), (0, .012), (0, -.26)], LN, 'putz'); b.scheibe(LN, -.20, 'lack')
for i in range(5):
    b.quader(-.44 + i * .176 + .010, 0, -.20, -.44 + (i + 1) * .176 - .010, 1.78, -.185, 'lack', ohne='hou')
for y in (.30, 1.40):
    b.quader(-.42, y, -.20, .42, y + .09, -.165, 'eisen', ohne='h')
b.quader(-.70, 1.79, -.04, .70, 1.94, .045, 'balken', ohne='h'); b.quader(-.60, -.07, 0, .60, .004, .20, 'marmor', ohne='hu')
LP = spitz(1.60, 1.72)
b = K.teil('eg_durchgang', 'eg', art='tor', loch=LP, sitz=.03, gewicht=.7, boden=1, breit=1, einmal=1)   # Sabat: Durchgang unter dem Haus, Balkendecke, hinten eine Tür
b.zug([(.12, 0), (.12, .03), (0, .03), (0, -.30)], LP, 'putz'); hp = 2.72; zt = -1.7
for s in (-1, 1):
    platte(b, [(s * .8, 0, zt), (s * .8, 0, -.30), (s * .8, hp, -.30), (s * .8, hp, zt)], 'putz_d', (0, 1, -1))
platte(b, [(-.8, 0, zt), (.8, 0, zt), (.8, 0, -.30), (-.8, 0, -.30)], 'estrich', (0, 9, -1)); platte(b, [(-.8, hp, zt), (.8, hp, zt), (.8, hp, -.3), (-.8, hp, -.3)], 'holz_d', (0, -9, -1)); b.viereck((-.8, 0, zt), (.8, 0, zt), (.8, hp, zt), (-.8, hp, zt), 'putz_d'); b.quader(-.42, 0, zt, .42, 1.90, zt + .04, 'nagel', ohne='h'); ring(b, -.52, 0, .52, 2.0, .10, .10, .0, .10, zt + .06, zt, 'putz_w')
for z in (-.62, -1.06, -1.50):
    b.quader(-.8, hp - .34, z - .07, .8, hp - .20, z + .07, 'balken', ohne='lr')
LFM = bogen('gerade', -.26, .26, 0, .60)
b = K.teil('eg_m_fenster', 'eg', art='fenster', loch=LFM, sitz=1.75, gewicht=2); b.zug(FA, LFM, 'putz'); b.scheibe(LFM, -.20, 'glas'); b.gitter(-.26, 0, .26, .60, -.05, 4, 3, 'eisen'); b.quader(-.42, .61, -.02, .42, .72, .035, 'balken', ohne='h')
b = K.teil('eg_m_brunnen', 'eg', art='fenster', sitz=0, gewicht=.35, einmal=1, boden=1, bank=0)     # Straßenbrunnen: Zelligefeld unter kleinem Ziegeldach, Marmorbecken
BO = bogen('rund', -.50, .50, 0, 1.25, n=20); b.flaeche([(x, y + .05, .05) for x, y in BO], 'zellige'); b.zug([(.16, .0), (.16, .10), (.0, .10), (.0, .05)], [(x, y + .05) for x, y in BO], 'putz_w'); b.quader(-.67, 0, 0, .67, .52, .50, 'marmor', ohne='hou');
b.quader(-.67, .52, .40, .67, .56, .53, 'marmor', ohne='h'); b.quader(-.67, .52, 0, -.54, .56, .40, 'marmor', ohne='hv'); b.quader(.54, .52, 0, .67, .56, .40, 'marmor', ohne='hv'); platte(b, [(-.54, .44, 0), (.54, .44, 0), (.54, .44, .40), (-.54, .44, .40)], 'glas', (0, 9, .2)); stange(b, (0, .90, .05), (0, .88, .20), .035, 'messing', n=5); ziegeldach(b, -.84, .84, 2.06, 2.22, .42, holz='balken')

# ---------- Türen in Weiß und Blau ----------
LWT = bogen('rund', -.78, .78, 0, 1.62, n=28)
b = K.teil('eg_w_tor', 'eg', art='tuer', loch=LWT, sitz=.10, gewicht=1.2, boden=1, breit=1)         # großes blaues Tor mit Nagelbildern und Schlupftür im Rahmen aus gelbem Kalkstein
b.zug([(.22, 0), (.22, .04), (.02, .04), (0, .02), (0, -.24)], LWT, 'stein'); b.scheibe(LWT, -.20, 'nagel_m'); b.quader(-.016, 0, -.20, .016, 2.36, -.175, 'lack', ohne='hou'); b.quader(-.76, 1.94, -.20, .76, 2.0, -.17, 'lack', ohne='hlr')
for x in (-.12, .12):
    tuerring(b, x, 1.16, -.20)
b.quader(-1.0, -.10, 0, 1.0, .004, .30, 'stein', ohne='hu')
LW2 = bogen('gerade', -.50, .50, 0, 1.96)
b = K.teil('eg_w_tuer', 'eg', art='tuer', loch=LW2, sitz=.06, gewicht=2, boden=1)                   # schmale Nageltür, gerader Sturz, Steinrahmen: passt auch in niedrige Häuser
b.zug([(.15, 0), (.15, .035), (.0, .035), (0, -.22)], LW2, 'stein'); b.scheibe(LW2, -.18, 'nagel_m'); b.quader(-.014, 0, -.18, .014, 1.96, -.16, 'lack', ohne='hou'); tuerring(b, -.12, 1.10, -.18); b.quader(-.72, -.08, 0, .72, .004, .28, 'stein', ohne='hu')
LWF = bogen('gerade', -.44, .44, 0, 1.12)
b = K.teil('eg_w_fenster', 'eg', art='fenster', loch=LWF, sitz=1.12, gewicht=2.4); b.zug([(.05, 0), (.05, .02), (0, .02), (0, -.16)], LWF, 'putz'); laeden_paar(b, .88, 1.12, 'zu'); fensterkorb(b, 1.0, 1.12)

# ---------- Türen der Dörfer ----------
LDT = bogen('rund', -.60, .60, 0, 1.52, n=24)
b = K.teil('eg_d_tor', 'eg', art='tuer', loch=LDT, sitz=.05, gewicht=1.3, boden=1, breit=1)         # nubisches Hoftor: bemalter Lehmvorbau mit abgetreppter Krone, Teller im Putz
PB, PH, PZ = 1.06, 2.50, .16; ha = [(x, y) for x, y in LDT[2:]]
for s in (-1, 1):
    h_ = [(abs(x), y) for x, y in (ha[12::-1] if s > 0 else ha[12:])]; b.flaeche([(s * x, y, PZ) for x, y in [(.60, 0), (PB, 0), (PB, PH), (0, PH)] + h_][::s], 'nubisch'); x = s * PB; platte(b, [(x, 0, 0), (x, 0, PZ), (x, PH, PZ), (x, PH, 0)], 'putz_w', (x * 9, 1, 0))
b.zug([(.10, PZ), (.10, PZ + .025), (0, PZ + .025), (0, -.20)], LDT, 'putz_w'); b.scheibe(LDT, -.18, 'lack')
for i in range(6):
    b.quader(-.58 + i * .195 + .008, 0, -.18, -.58 + (i + 1) * .195 - .008, 1.50, -.165, 'lack', ohne='hou')
for y in (.30, 1.10):
    b.quader(-.58, y, -.18, .58, y + .10, -.145, 'lack', ohne='h')
for w_, h_ in ((1.06, .10), (.72, .24), (.36, .38)):
    b.quader(-w_, PH if w_ > 1 else PH + (.10 if w_ > .5 else .24), 0, w_, PH + h_, PZ + (.03 if w_ > 1 else 0), 'putz_w', ohne='h')
for x in (-.76, 0, .76):   # glasierte Teller, in den Lehm gedrückt
    y = 2.30 if x else 2.34; kr = lambda r: [(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 13)[:-1]]; b.zug([(0, PZ), (0, PZ + .02), (-.03, PZ + .012)], kr(.10), 'putz_w'); b.scheibe(kr(.075), PZ + .012, 'zellige')
LDK = bogen('gerade', -.44, .44, 0, 1.80)
b = K.teil('eg_d_tuer', 'eg', art='tuer', loch=LDK, sitz=.04, gewicht=2, boden=1)                   # Brettertür mit gemaltem Rand und Palmholzsturz
b.zug([(.16, 0), (.16, .010), (0, .010), (0, -.24)], LDK, 'putz_w'); b.scheibe(LDK, -.18, 'lack')
for i in range(5):
    b.quader(-.44 + i * .176 + .008, 0, -.18, -.44 + (i + 1) * .176 - .008, 1.80, -.166, 'lack', ohne='hou')
for y in (.26, 1.40):
    b.quader(-.42, y, -.18, .42, y + .10, -.145, 'lack', ohne='h')
b.quader(-.62, 1.81, -.02, .62, 1.93, .05, 'palme', ohne='h')
b = K.teil('eg_d_fenster', 'eg', art='fenster', loch=LD1, sitz=1.25, gewicht=2.6); b.zug([(.12, 0), (.12, .010), (0, .010), (0, -.22)], LD1, 'putz_w'); b.scheibe(LD1, -.20, 'dunkel'); b.gitter(-.32, 0, .32, .62, -.07, 5, 1, 'holz', d=.030)

# ---------- Läden ----------
WH, YU, HO = 2.06, .44, 2.06
LH = bogen('gerade', -WH / 2, WH / 2, YU, HO)
b = K.teil('front_bude', 'eg', art='laden', loch=LH, sitz=.05, boden=1, breit=1)                    # Hanut: erhöhter Boden, zwei aufgeklappte Holzflügel, Balkensturz
b.zug([(0, 0), (0, -.02)], LH, 'holz'); nische(b, WH, HO, .95, z=-.02, y0=YU, unten='innen_o'); b.quader(-WH / 2 - .02, YU - .07, -.02, WH / 2 + .02, YU + .004, .16, 'balken', ohne='h'); b.quader(-WH / 2, -.05, 0, WH / 2, YU - .07, .05, 'putz', ohne='hu'); b.quader(-.42, -.05, .05, .42, .20, .36, 'marmor', ohne='hu'); b.quader(-WH / 2 - .16, HO, 0, WH / 2 + .16, HO + .13, .09, 'balken', ohne='h')
for s in (-1, 1):   # Flügel stehen quer zur Wand
    x = s * (WH / 2 + .025); b.quader(x - .022, YU, .0, x + .022, HO - .02, .52, 'lack', ohne='h')
    for y0, y1 in ((YU + .08, YU + .70), (YU + .80, HO - .10)):
        xi = x - s * .024; platte(b, [(xi, y0, .08), (xi, y0, .44), (xi, y1, .44), (xi, y1, .08)], 'lamellen', (0, 1, .2)); xa = x + s * .024; platte(b, [(xa, y0, .08), (xa, y0, .44), (xa, y1, .44), (xa, y1, .08)], 'lamellen', (xa + s, 1, .2))
YS['front_bude'] = HO + .16
WP, HP = 2.24, 1.86
LPB = bogen('segment', -WP / 2, WP / 2, 0, HP, .34, 20)
b = K.teil('front_putzbogen', 'eg', art='laden', loch=LPB, sitz=.05, boden=1, breit=1)               # weiter Korbbogen mit Holzrahmen
b.zug([(.12, 0), (.12, .03), (0, .03), (0, -.16)], LPB, 'putz'); b.zug([(0, -.10), (-.06, -.10), (-.06, -.18)], LPB, 'lack'); nische(b, WP, 2.24, .92, z=-.16, unten='innen_u', yu=.95); b.quader(-1.25, -.05, 0, 1.25, .004, .26, 'marmor', ohne='hu')
YS['front_putzbogen'] = 2.36
for n_ in AUSLAGEN:
    auslage(n_)
for n_ in sorted({x[2] for x in LAEDEN.values()}):
    schild(n_)
b = K.teil('x_dach', 'eg'); bretterdach(b, -1.22, 1.22, 2.90, .78)
saecke('x_saecke', [(-.92, .36, .15), (-.60, .42, .14), (.92, .36, .15), (.62, .50, .13)]); stuehle('x_stuehle', [(-.95, .60, 25), (.92, .64, -40)])
b = K.teil('x_toepfe', 'eg')   # Tajines, Krüge und Schalen vor der Tür
for x, z, r, art in ((-1.02, .34, .17, 0), (-.68, .40, .13, 1), (1.0, .32, .18, 0), (.70, .44, .12, 2), (-.98, .72, .12, 1)):
    b.dreh({0: [(r * .6, -.06), (r * 1.05, .16), (r * 1.0, .34), (r * .5, .48), (r * .62, .54), (0, .52)], 1: [(r * .7, -.06), (r * 1.1, .02), (r * 1.1, .05), (r * .5, .20), (r * .18, .32), (r * .26, .37), (0, .39)], 2: [(r * .5, -.06), (r * 1.2, .10), (r * 1.1, .10), (0, .02)]}[art], x, z, 11, ('ton', 'ton', 'zellige')[art])
b = K.teil('x_teppiche', 'eg')  # Teppiche hängen neben dem Eingang und liegen gerollt davor
for x, m, y1 in ((-1.02, 'tuch_r', 2.06), (1.02, 'tuch_b', 2.10)):
    tuch(b, [(y1, x - .22, x + .22), (y1 - .8, x - .22, x + .22), (y1 - 1.62, x - .22, x + .22)], .085, m, 1, .012, 5); stange(b, (x - .25, y1, .08), (x + .25, y1, .08), .025, 'holz', n=4)
for i, (x, z, m) in enumerate(((-.86, .34, 'tuch_o'), (-.86, .48, 'tuch_r'), (.86, .36, 'tuch_b'))):
    b.quader(x - .30, -.05, z - .07, x + .30, .09, z + .07, m, ohne='u')
b = K.teil('x_gewand', 'eg')    # Djellabas hängen vom Sturz
for i, (x, m) in enumerate(((-.86, 'tuch_b'), (-.52, 'tuch_o'), (.86, 'tuch_w'))):
    kleid(b, 'kleid', x, 2.06, .34 + (i % 2) * .08, m, 60 + i)
stange(b, (-1.02, 2.08, .36), (1.02, 2.08, .36), .024, 'eisen', n=4)
for x in (-1.0, 1.0):
    stange(b, (x, 2.08, .0), (x, 2.08, .37), .024, 'eisen', n=4)

# ---------- Mauerkronen und Bänder ----------
RUND = [(.0, ATT - .09), (.035, ATT - .06), (.040, ATT - .01), (.0, ATT + .055), (-.12, ATT + .085), (-.25, ATT + .055), (-.29, ATT - .04)]
b = K.teil('sims_lehm', 'sims', breite=2.0); b.profil(RUND, 0, 2.0, 'putz')                          # weich verstrichene Lehmkrone, gleiche Farbe wie die Wand
b = K.teil('sims_palme', 'sims', breite=2.0); b.profil(RUND, 0, 2.0, 'putz')                         # darunter schauen die Deckenbalken aus Palmstämmen heraus
for x, l in ((.33, .22), (1.0, .28), (1.67, .20)):
    stange(b, (x, -.24, -.02), (x, -.255, l), .13, 'palme', n=7, kappe='q')
b = K.teil('sims_weiss', 'sims', breite=2.0); b.quader(0, ATT - .03, -.29, 2.0, ATT + .06, .045, 'putz', ohne='lr'); b.profil([(0, -.10), (.04, -.10), (.04, -.02), (0, .0)], 0, 2.0, 'putz')
b = K.teil('krone_zinnen', 'krone', breite=1.2, reihen=1, rundum=1)                                 # Stufenzinnen der Kasbah: selten, in der Farbe der Mauer
b.quader(.24, ATT - .05, -.262, .96, ATT + .32, .014, 'putz', ohne='u'); b.quader(.42, ATT + .32, -.262, .78, ATT + .58, .014, 'putz', ohne='u')
b = K.teil('krone_dreieck', 'krone', breite=1.6, reihen=1, rundum=1)                                # durchbrochene Dreiecksbrüstung der Oasen und Nubiens
for i in range(4):
    x = i * .4; stange(b, (x + .02, ATT + .02, -.12), (x + .20, ATT + .36, -.12), .10, 'putz', n=4); stange(b, (x + .38, ATT + .02, -.12), (x + .20, ATT + .36, -.12), .10, 'putz', n=4)
b.quader(0, ATT + .34, -.21, 1.6, ATT + .44, -.03, 'putz', ohne='lr')
b = K.teil('krone_malerei', 'krone', breite=1.6, reihen=1, rundum=1); b.quader(0, .30, 0, 1.6, .84, .012, 'nubisch', ohne='hlr')          # gemalter Dreiecksfries unter der Dachkante, das Erkennungszeichen der nubischen Dörfer
b = K.teil('sockel_rau', 'sockel', breite=2.4, anteil=.6)                                           # unten dicker aufgetragener, gröberer Putz, von Hand gezogen
g = random.Random(3); o_ = [(i * .3, .86 + (g.uniform(-.05, .05) if 0 < i < 8 else 0)) for i in range(9)]; netz(b, [[(x, 0, .034) for x, _ in o_], [(x, y - .05, .030) for x, y in o_], [(x, y, .0) for x, y in o_]], 'putz', (1.2, 1, 9))

# ---------- Dach ----------
dach_schuessel('dach_schuessel_a', 30, .85, .46); dach_schuessel('dach_schuessel_b', -60, .60, .40); dach_haus(tuer='lack', wand='putz_d')
b = K.teil('dach_kuppel', 'dach', gewicht=1, nur='flach')       # kleine Kuppel auf würfelförmigem Unterbau
b.quader(-1.3, -.1, -1.3, 1.3, .85, 1.3, 'putz_d', ohne='u'); b.dreh([(1.2, .85), (1.17, 1.15), (1.05, 1.50), (.82, 1.82), (.50, 2.04), (.20, 2.13), (.0, 2.15)], 0, 0, 18, 'putz_d'); b.dreh([(.05, 2.13), (.08, 2.22), (.03, 2.30), (.0, 2.40)], 0, 0, 6, 'putz_d')
b = K.teil('dach_gewoelbe', 'dach', gewicht=1, nur='flach')     # nubisches Tonnengewölbe
ku = [(1.1 * math.cos(t), .55 + 1.05 * math.sin(t)) for t in np.linspace(0, math.pi, 15)]; netz(b, [[(x, y, z) for x, y in ku] for z in (-1.7, 1.7)], 'putz_d', (0, 9, 0))
for z, r in ((1.7, 9), (-1.7, -9)):
    platte(b, [(1.1, -.1, z)] + [(x, y, z) for x, y in ku] + [(-1.1, -.1, z)], 'putz_d', (0, .5, r))
for x, r in ((1.1, 9), (-1.1, -9)):
    platte(b, [(x, -.1, -1.7), (x, -.1, 1.7), (x, .55, 1.7), (x, .55, -1.7)], 'putz_d', (r, 0, 0))
b.viereck((-.16, .75, 1.704), (.16, .75, 1.704), (.16, 1.15, 1.704), (-.16, 1.15, 1.704), 'dunkel')
b = K.teil('dach_taubenturm', 'dach', gewicht=.4, nur='flach')  # Taubenturm aus Lehm mit Sitzhölzern und Fluglöchern
pr = [(.95, -.1), (.90, .6), (.80, 1.5), (.62, 2.5), (.44, 3.2), (.20, 3.55), (.0, 3.6)]; b.dreh(pr, 0, 0, 14, 'putz_d')
for y, r in ((.95, .86), (1.65, .775), (2.30, .66), (2.90, .52)):
    for i in range(7):
        w = 2 * math.pi * (i + (.5 if y in (1.65, 2.90) else 0)) / 7; stange(b, (r * .9 * math.sin(w), y, r * .9 * math.cos(w)), ((r + .30) * math.sin(w), y + .02, (r + .30) * math.cos(w)), .045, 'palme')
b = K.teil('dach_schilf', 'dach', gewicht=.7, nur='flach')      # Schattendach aus Schilfmatten auf Stangen
for x in (-1.4, 1.4):
    for z in (-1.0, 1.0):
        stange(b, (x, -.1, z), (x, 2.0 + .12 * (z < 0), z), .08, 'palme', n=5)
P = [[(-1.6 + i * .8, 2.04 + .12 * (j == 0) + (.05 if i % 2 else 0), -1.2 + j * 2.4) for i in range(5)] for j in (0, 1)]; netz(b, P, 'schilf', (0, 9, 0)); netz(b, [[(x, y - .05, z) for x, y, z in r] for r in P], 'schilf', (0, -9, 0)); netz(b, [[(x, y - .05, z) for x, y, z in P[1]], [(x, y, z) for x, y, z in P[1]]], 'schilf', (0, 2, 9))

# ---------- Anbauten ----------
laterne(); wandschuessel(anteil=.03); klima(anteil=.05)
b = K.teil('anbau_strebe', 'anbau', platz='grenze', hoehe=0, anteil=.12, geschosse='eg')            # Strebepfeiler aus Lehm
v = [(-.32, .42), (-.30, .34), (-.24, .12), (-.20, .0)]; hs = [-.1, .9, 2.0, 2.5]
for (w0, z0), (w1, z1), y0, y1 in zip(v, v[1:], hs, hs[1:]):
    netz(b, [[(w0, y0, z0), (-w0, y0, z0)], [(w1, y1, z1), (-w1, y1, z1)]], 'putz', (0, y0, 9))
    for s in (-1, 1):
        platte(b, [(s * w0, y0, 0), (s * w0, y0, z0), (s * w1, y1, z1), (s * w1, y1, 0)][:4 if z1 > 0 else 3], 'putz', (s * 9, 1, 0))
b = K.teil('anbau_mastaba', 'anbau', platz='grenze', hoehe=0, anteil=.28, geschosse='eg')           # Lehmbank vor dem Haus, abgerundet
netz(b, [[(x, y, z) for x in (-.72, .72)] for y, z in ((-.1, .46), (.30, .44), (.40, .40), (.43, .32), (.43, .0))], 'putz', (0, 3, 9))
for s in (-1, 1):
    platte(b, [(s * .72, -.1, 0), (s * .72, -.1, .46), (s * .72, .30, .44), (s * .72, .40, .40), (s * .72, .43, .32), (s * .72, .43, 0)], 'putz', (s * 9, 0, 0))
b = K.teil('anbau_zir', 'anbau', platz='grenze', hoehe=0, anteil=.12, geschosse='eg', einmal=1)     # Wasserkrüge im Schatten auf einem Gestell
for x in (-.26, .26):
    b.dreh([(.0, .28), (.08, .30), (.19, .52), (.21, .70), (.15, .90), (.11, .96), (.13, 1.0), (.0, .98)], x, .30, 12, 'ton')
for x in (-.50, 0, .50):
    for z in (.10, .50):
        stange(b, (x, -.1, z), (x, .56, z), .045, 'palme', n=4)
for z in (.10, .50):
    stange(b, (-.52, .54, z), (.52, .54, z), .045, 'palme', n=4)
b = K.teil('anbau_bougain', 'anbau', platz='grenze', hoehe=0, anteil=.16, geschosse='eg', einmal=1)  # Bougainvillea klettert die weiße Wand hinauf und fällt oben über
for p, q, d in (((-.05, -.1, .10), (.04, 1.0, .06), .055), ((.04, 1.0, .06), (-.14, 2.1, .08), .040), ((.04, 1.0, .06), (.30, 1.9, .08), .034)):
    stange(b, p, q, d, 'holz', n=4)
for (x, y), (rx, ry, rz_), s_, n_, bl in (((-.34, 2.62), (.52, .40, .26), 3, 34, 44), ((.28, 2.40), (.46, .52, .24), 5, 34, 40), ((.02, 1.72), (.24, .30, .15), 9, 14, 18)):
    busch(b, (x, y, .02), (rx, ry, rz_), 'laub', s_, n=6, m=4, vorn=True, blaetter=n_, blueten=bl, haengt=.8, rb=.050)
for n_, d_ in (('zanqa', 's_t_zanqa'), ('harat', 's_t_harat')):   # Straßenschild
    bildflaeche('bt_' + n_, d_, -.29, 0, .58, .29, hell=.85, dichte=.9); b = K.teil('anbau_gasse_' + n_, 'anbau', platz='grenze', hoehe=2.35, anteil=.05, geschosse='eg', einmal=1, wort=0); b.viereck((-.29, 0, .02), (.29, 0, .02), (.29, .29, .02), (-.29, .29, .02), 'bt_' + n_); b.quader(-.29, 0, 0, .29, .29, .02, 'schildrand', ohne='hv')

# ---------- Kachelbare Flächen ----------
def stampf(lin, n):
    """Stampflehm: Lagen von 80 cm mit dunkler Fuge, Kieselstreifen und Rüstlöcher"""
    y = (np.arange(n) + .5) / n * 4; w = wolken(n, [(4, 1.), (13, .8), (47, .6), (140, .5)], 9); wi = wolken(n, [(6, 1.), (19, .8), (70, .6)], 15) - .5; Y_ = (y[:, None] + wi * .10) % 4; f = np.abs(Y_ - np.round(Y_)); lag = np.array([.94, 1.06, .98, 1.03])[np.floor(Y_).astype(int) % 4]; stein = np.clip((wolken(n, [(90, 1.), (200, .8)], 25) - .62) * 9, 0, 1) * np.clip(1 - (Y_ % 1) * 1.6, 0, 1); lin = lin * (lag * (1 - .20 * np.exp(-(f / .022) ** 2)) * (.74 + .52 * w) * (1 - .20 * stein))[:, :, None]; X, Y = np.meshgrid(np.arange(n), np.arange(n)); g = np.random.default_rng(6)
    for r in range(4):   # Rüstlöcher: grob in Reihen, ausgebrochen, manche längst verschmiert
        for c in range(3):
            if g.random() < .8:
                x0 = (c + .5 * (r % 2) + .2 + g.uniform(-.12, .12)) * n / 3 % n; y0 = (r + .16 + g.uniform(-.05, .05)) * n / 4; d = np.hypot(np.minimum(np.abs(X - x0), n - np.abs(X - x0)), (Y - y0) * g.uniform(.8, 1.1)) / n * 3.2 + wi * .05; lin = lin * (1 - g.uniform(.45, .8) * np.clip((g.uniform(.030, .046) - d) / .022, 0, 1))[:, :, None]
    return lin


def strohputz(lin, n):
    """Feiner Lehmputz mit Häcksel und breiten Handstrichen"""
    g = np.random.default_rng(4); w, ko = wolken(n, [(7, 1.), (19, .7), (67, .5)], 21), wolken(n, [(150, .8), (300, 1.)], 22); lin = lin * ((.82 + .36 * w) * (.90 + .20 * ko))[:, :, None]
    for _ in range(3600):
        x, y, l, t = g.integers(0, n), g.integers(0, n), g.integers(5, 15), g.uniform(0, math.pi); i = np.arange(l); lin[(y + (i * math.sin(t)).astype(int)) % n, (x + (i * math.cos(t)).astype(int)) % n] *= g.choice([1.34, 1.24, .74])
    return lin


kachel('lehmputz', 'red_plaster_weathered', 2.6, hell=.78, bunt=.35, ruhig=.55, relief=.8); kachel('lehmroh', 'clay_plaster', 2.4, quader=(.12, .343, .016, [(.40, .275, .175), (.36, .245, .155), (.42, .29, .18)], .16), relief=1.2); kachel('stampflehm', 'clay_plaster', 3.2, hell=.76, bunt=.5, ruhig=.8, malen=stampf); kachel('kalk', 'Plaster003', 2.0, hell=.86, bunt=.4, ruhig=.5, kontrast=.5, relief=.7); kachel('lehm', 'clay_plaster', 2.2, hell=.78, bunt=.4, ruhig=.8, relief=.9, malen=strohputz)
kachel('dach', 'clay_plaster', 3.4, hell=.60, bunt=.4, orm=True, ruhig=.9, malen=dachstaub(31, kies=.4, flicken=6)); kachel('dach_beton', 'plastered_wall', 3.1, hell=.62, orm=True, ruhig=.9, malen=dachstaub(12, kies=.3, flicken=7, naht=2))

# ---------- Spielarten ----------
JS, NETZE = abschluss(LAEDEN)
LADEN = lambda *k, f=1.: [T('laden_' + x, gewicht=round(LAEDEN[x][4] * f, 2)) for x in k]
ZWEIT = lambda farben: {'kachel': 'dach_beton', 'gewicht': .7, 'farben': farben}
NEBEN = {'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0}

spielart(K, JS, NETZE, 'wueste_medina', [
    *[T(n) for n in ('og_m_klein', 'og_m_luke', 'og_m_bogen', 'og_m_gitter', 'og_m_zwilling', 'eg_tor_medina', 'eg_tuer_medina', 'eg_tuer_niedrig', 'eg_durchgang', 'eg_m_fenster', 'eg_m_brunnen', 'sims_lehm', 'krone_zinnen', 'sockel_rau', 'anbau_laterne', 'anbau_strebe', 'anbau_schuessel', 'anbau_gasse_harat')],
    *LADEN(*[x for x in LAEDEN if x != 'bazar']), *DACHTEILE(dach_haus=2, dach_schuessel_a=1.2, dach_schuessel_b=1.2, dach_schilf=.9, dach_kuppel=.15)], {
    'feld': [2.5, 3.6], 'geschoss': 3.0, 'erdgeschoss': 3.5, 'rand': .5,
    'wand': {'name': 'lehmputz', 'kachel': 'lehmputz', 'mauer': 'lehmroh', 'abplatzen': .30, 'feucht': .5, 'feuchtFarbe': '#a07a58', 'algen': 0, 'flecken': .6, 'laufspuren': .3, 'gewicht': 2.4}, 'waende': [{'name': 'stampf', 'kachel': 'stampflehm', 'abplatzen': 0, 'feucht': .4, 'algen': 0, 'flecken': .5, 'laufspuren': .2, 'gewicht': .5, 'farben': ['#d1b18d', '#c8a47c', '#d6b896']}],
    'farben': {'wand': ['#cc8d6f', '#c78465', '#d29c80', '#bd7d61', '#d0936f', '#d8a88e', '#c58d70', '#d3a585'], 'akzent': ['#5a3a22', '#4a2f1c', '#66452a', '#1f5a3c', '#2c4f7a', '#4f3320']},
    'dach': DACH(['#d9b9a0', '#cba68b', '#d6c0a4'], 1.3, ZWEIT(['#cdbba4', '#bfae98'])), 'haus': {'breite': [6, 14], 'traufsprung': 1.8}, **NEBEN, 'krone': .12, 'symmetrie': .1, 'tueren': {'abstand': 8, 'mitte': .3, 'wand': 2.2, 'anteil': .8}, 'hof': {'fenster': .5}}, ['lehmputz', 'lehmroh', 'stampflehm', 'dach', 'dach_beton'])

spielart(K, JS, NETZE, 'wueste_weiss', [
    *[T(n) for n in ('og_w_korb', 'og_w_laden', 'og_w_gitter', 'og_w_klein', 'og_w_erker', 'eg_w_tor', 'eg_w_tuer', 'eg_w_fenster', 'sims_weiss', 'anbau_bougain')], T('og_w_gitter', rolle='eg', art='fenster', sitz=1.0, gewicht=1.4, familie=None), T('og_w_klein', rolle='eg', art='fenster', sitz=1.6, gewicht=1.4, familie=None), T('anbau_laterne', anteil=.12), T('anbau_gasse_zanqa'),
    *LADEN('fakhar', 'zarabi', 'maqha', 'khazaf', 'hadaya', 'makhbaza', 'nahas', 'baqala', 'julud'), *DACHTEILE(dach_kuppel=1, dach_haus=1.5, dach_schuessel_a=.5, dach_gewoelbe=.3)], {
    'feld': [2.5, 3.5], 'geschoss': 3.0, 'erdgeschoss': 3.4, 'rand': .5,
    'wand': {'name': 'kalk', 'kachel': 'kalk', 'abplatzen': 0, 'feucht': .22, 'algen': 0, 'flecken': .22, 'laufspuren': .15},
    'farben': {'wand': ['#f4f1ea', '#efece4', '#f7f5ef', '#ece8de', '#f2efe6'], 'akzent': ['#2b7cc6', '#3689d0', '#2569b0', '#2f7fc4', '#3a92d2', '#2f8fae']},
    'dach': DACH(['#f1ece0', '#e6e0d2', '#ece4d4'], .9, ZWEIT(['#ddd6c8', '#d2c8b6'])), 'haus': {'breite': [6, 12], 'traufsprung': 1.4}, **NEBEN, 'krone': 0, 'symmetrie': .25, 'tueren': {'abstand': 8, 'mitte': .4, 'wand': 2.3, 'anteil': .8}, 'hof': {'fenster': .6}}, ['kalk', 'dach', 'dach_beton'])

spielart(K, JS, NETZE, 'wueste_dorf', [
    *[T(n) for n in ('og_d_laden', 'og_d_gitter', 'og_d_luke', 'eg_d_tor', 'eg_d_tuer', 'eg_d_fenster', 'sims_palme', 'krone_dreieck', 'krone_malerei', 'anbau_mastaba', 'anbau_zir')], T('og_d_laden', rolle='eg', art='fenster', sitz=1.2, gewicht=2, familie=None), T('og_d_luke', rolle='eg', art='fenster', sitz=1.4, gewicht=1, familie=None), T('anbau_schuessel', anteil=.05), T('anbau_strebe', anteil=.04),
    *LADEN('baqala', 'bazar', 'fakhar', 'maqha', f=.45), *DACHTEILE(dach_kuppel=1, dach_gewoelbe=1.2, dach_taubenturm=.5, dach_schilf=1, dach_schuessel_a=1, dach_schuessel_b=.8)], {
    'feld': [2.5, 3.6], 'geschoss': 2.9, 'erdgeschoss': 3.1, 'rand': .5,
    'wand': {'name': 'lehm', 'kachel': 'lehm', 'mauer': 'lehmroh', 'abplatzen': .22, 'feucht': .5, 'feuchtFarbe': '#a98f69', 'algen': 0, 'flecken': .5, 'laufspuren': .2, 'rau': .97},
    'farben': {'wand': ['#b8946a', '#ad8860', '#c4a279', '#bd976a', '#ece5d4', '#9fc0d8', '#d8b566', '#b28c64', '#c9a57c', '#86aed0', '#efe9db'], 'akzent': ['#2a7f9a', '#2f6fb0', '#3a8a4a', '#a8402c', '#c98a1e', '#2f8f8a']},
    'dach': DACH(['#c9ac84', '#bb9d78', '#d2b893'], 1.2, ZWEIT(['#c6b496'])), 'haus': {'breite': [6, 13], 'traufsprung': .9}, **NEBEN, 'krone': .55, 'symmetrie': .2, 'tueren': {'abstand': 9, 'mitte': .5, 'wand': 2.2, 'anteil': .9}, 'hof': {'fenster': .4}}, ['lehm', 'lehmroh', 'dach', 'dach_beton'])
