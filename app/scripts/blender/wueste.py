# Bausatz Wüste, Satz 1 von 3: Städte in Ägypten und der Levante heute. Ein Backlauf, zwei Spielarten (je eine JSON und GLB, dieselben Bilder wueste_*.webp):
#   wueste         Außenviertel von Kairo, Gizeh: rohe rote Ziegel im Betonskelett mit echten Fenstern, unfertige Dächer mit Bewehrungseisen, dazwischen staubiger Putz,
#                  Wäsche, Klimageräte, unten Laden an Laden mit offenen Regalen
#   wueste_stein   Jerusalem, Amman, Wadi Musa: Häuser aus hellem Kalkstein, Bogenfenster, Rollläden, Balustraden, Ziertüren aus Eisen, Wassertanks auf dem Dach
# Satz 2 (wueste_medina.py): wueste_medina, wueste_weiss, wueste_dorf. Satz 3 (wueste_kairo.py): wueste_kairo. Gemeinsames: wueste_lib.py, Auslagen: wueste_auslagen.py, Schilder: wueste_schilder.ps1
# Aufruf: blender -b --factory-startup -P wueste.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]     Schalter: siehe wueste_lib.py
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wueste_lib import *

# Laden: Front, Auslage, Schild, Zutaten, Gewicht, Wort
LAEDEN = {
    'baqala': ('rollo', 'kram', 'w_baqala', ['x_markise'], 1.3, 'بقالة'), 'makhbaz': ('rollo', 'brot', 'w_makhbaz', [], 1, 'مخبز'), 'fakiha': ('rollo', 'obst', 'w_fakiha', ['x_plane', 'x_obst'], 1.1, 'فاكهة'),
    'malhama': ('rollo', 'fleisch', 'w_gizara', [], .8, 'جزارة'), 'mahmasa': ('rollo', 'nuesse', 'w_mahmasa', ['x_saecke'], .8, 'محمصة'), 'ahwa': ('rollo', 'cafe', 'w_ahwa', ['x_stuehle', 'x_nase_ahwa'], 1, 'قهوة'), 'kushari': ('rollo', 'topf', 'w_kushari', ['x_markise'], .8, 'كشري'),
    'saydaliya': ('alu', 'apotheke', 'w_saydaliya', ['x_nase_saydaliya'], .9, 'صيدلية'), 'khayyat': ('alu', 'schneider', 'w_khayyat', [], .8, 'خياط'), 'hallaq': ('alu', 'friseur', 'w_hallaq', [], .9, 'حلاق'), 'mobile': ('alu', 'handy', 'w_mobile', [], 1, 'موبايل'),
    'maktaba': ('alu', 'papier', 'w_maktaba', [], .8, 'مكتبة'), 'halawiyat': ('alu', 'suess', 'w_halawiyat', ['x_markise'], .8, 'حلويات'),
}
AUSLAGEN = sorted({x[1] for x in LAEDEN.values()})
K = aufbau('wueste', AUSLAGEN + ['kisten0', 'kisten1'], alter={'oben': .6, 'unten': .5, 'russ': .45, 'kante': .6, 'kruste': .3})

# ---------- Materialien ----------
ziegelvorlage(); stoffe('beton', 'beton_d', 'schal', 'schal_s', 'schal_d', 'ziegel', 'ziegel_d', 'putz', 'putz_d', 'marmor', 'holz', 'holz_d', 'blech', 'lack', 'lack_d', 'alu', 'eisen_a', 'innen_u', 'innen_o', 'estrich', 'dunkel', 'plastik', 'schuessel', 'fass', 'rost', 'sack', 'korn', 'schildrand', 'markise_a', 'markise_w', 'gold', 'glas', 'eisen')
K.foto('stein', 'sandstone_blocks_08', 2.4, tint='wand', hell=.80, schmutz=.4, var=.08, streifen=.2, relief=.35, kante=.007, dreck=SANDDRECK, dichte=.55)   # glatt behauener Kalkstein der Gewände, in der Farbe des Hauses
lamellen('lamellen'); lamellen('rollladen', .05, tint=None, farbe=(.56, .53, .45), rau=.5, dichte=.8); rolltor('rolltor'); fliesen('fliesen'); luefter('klima_v', -.19, .275, .20)
for n_, f_, g_ in (('tuch_w', (.66, .64, .58), None), ('tuch_r', (.36, .07, .07), None), ('tuch_b', (.08, .15, .32), None), ('tuch_g', (.50, .36, .12), None), ('tuch_s', (.60, .57, .50), (.12, .22, .34)), ('tuch_k', (.55, .50, .44), (.42, .12, .16)), ('tuch_d', (.07, .07, .08), None)):
    faltentuch(n_, f_, g_, quer=n_ == 'tuch_s')
bildflaeche('obst0', 'a_kisten0', -1.13, .34, .92, .40, hell=.85, dichte=.8); bildflaeche('obst1', 'a_kisten1', .21, .34, .92, .40, hell=.85, dichte=.8)
bildflaeche('bn_ahwa', 's_n_maqha', None, 2.30, .66, .33, seite=.14, dichte=.9); bildflaeche('bn_saydaliya', 's_n_saydaliya', None, 2.30, .66, .33, seite=.14, dichte=.9); bildflaeche('b_werk', 's_w_warsha', -.96, 2.44, 1.92, .32, hell=.86, dichte=.9)


def ziertuer(name):
    """Eiserne Haustür der Levante: durchbrochene Rauten und Sterne aus Blech, dahinter dunkles Glas"""
    k = K._neu(name, 'akzent', .82); x, y = k.x, k.y; ab = lambda v: k.math('ABSOLUTE', v); te = lambda v, m: k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', v, m)), .5); u, v = te(x, .32), te(y, .32); raute = k.plus(ab(u), ab(v)); kreis = k.math('SQRT', k.plus(k.mal(u, u), k.mal(v, v)))
    linie = k.math('MAXIMUM', k.spanne(ab(k.math('SUBTRACT', raute, .42)), .035, .055, 1, 0), k.math('MAXIMUM', k.spanne(ab(k.math('SUBTRACT', kreis, .20)), .03, .05, 1, 0), k.spanne(k.math('MINIMUM', ab(u), ab(v)), .018, .032, 1, 0)))
    c = k.mix(linie, (.03, .035, .04), (.66, .66, .66)); c, r, nrm = K._altern(k, c, k.spanne(linie, 0, 1, .15, .5), .3, .08, .15, 0, SANDDRECK, .002, 0, None); k.fertig(c, r, k.relief(linie, 1., .012, nrm))


ziertuer('ziertuer')

# ---------- Obergeschoss, rohe Häuser: Betonstützen und Deckenrand gehören zum Teil, die Ziegel dazwischen sind die echte Mauer des Hauses ----------
BW, BH, SH, RH, ZC = 2.8, 3.0, .15, .30, .035   # rohes Feld: Breite, Höhe, halbe Stütze, Deckenrand, Beton vor der Wandebene


def roh(name, gewicht, loch=None, **meta):
    b = K.teil(name, 'og', rahmen=1, breite=BW, gewicht=gewicht, familie='roh', **({'loch': loch} if loch else {}), **meta); b.quader(-BW / 2, 0, 0, -BW / 2 + SH, BH - RH, ZC, 'schal_s', ohne='houl'); b.quader(BW / 2 - SH, 0, 0, BW / 2, BH - RH, ZC, 'schal_s', ohne='hour'); b.quader(-BW / 2, BH - RH, 0, BW / 2, BH, ZC + .014, 'schal', ohne='holr')
    if loch:
        x0, x1, y0, y1 = min(p[0] for p in loch), max(p[0] for p in loch), min(p[1] for p in loch), max(p[1] for p in loch); b.zug([(0, 0), (0, -.24)], loch, 'ziegel'); b.quader(x0 - .20, y1, 0, x1 + .20, y1 + .18, .016, 'schal', ohne='h'); b.quader(x0 - .06, y0 - .07, -.02, x1 + .06, y0 + .002, .07, 'beton', ohne='h')   # Betonsturz und Bank
    return b


FW, FH, FS = 1.05, 1.30, .92
LF = bogen('gerade', -FW / 2, FW / 2, FS, FS + FH)
b = roh('og_roh_a', 3, LF)                       # Holzläden offen
b.fenster(LF, .16, 'holz', 'glas', nx=2, ny=2); laden(b, -FW / 2 - .53, -FW / 2 - .02, FS + .02, FS + FH - .02, z0=.02); laden(b, FW / 2 + .02, FW / 2 + .53, FS + .02, FS + FH - .02, z0=.02)
b = roh('og_roh_zu', 2.2, LF)                    # Läden zu
b.scheibe(LF, -.14, 'dunkel'); laden(b, -FW / 2 + .005, -.004, FS + .01, FS + FH - .01, z0=-.12); laden(b, .004, FW / 2 - .005, FS + .01, FS + FH - .01, z0=-.12)
b = roh('og_roh_alu', 2.4, LF)                   # Schiebefenster hinter gestrichenem Eisengitter
schiebefenster(b, -FW / 2, FW / 2, FS, FS + FH, -.10)
for i in range(6):
    eisenstab(b, -FW / 2 + FW * (i + .5) / 6, FS, FS + FH, -.03, 'eisen_a')
for y in (FS + .24, FS + FH / 2, FS + FH - .24):
    b.stab((-FW / 2, y, -.018), (FW / 2, y, -.018), .018, 'eisen_a')
LB_ = bogen('gerade', -.30, .30, 1.50, 2.15)
b = roh('og_roh_klein', 1.2, LB_)                # Bad und Treppenhaus
schiebefenster(b, -.30, .30, 1.50, 2.15, -.12)
LO = bogen('gerade', -.55, .55, .75, 2.28)
b = roh('og_roh_loch', .7, LO)                   # noch leer: halb zugemauert, ein Brett davor
b.scheibe(LO, -.24, 'dunkel'); b.quader(-.55, .75, -.22, .55, 1.20, -.06, 'ziegel', ohne='hlru')
for x0, x1, h, z in ((-.55, -.31, 1.425, -.055), (-.31, -.07, 1.35, -.068), (.05, .29, 1.275, -.05), (.29, .55, 1.35, -.064)):   # die oberste Lage ist nie fertig geworden: Ziegel treppen sich, einer fehlt
    b.quader(x0, 1.20, -.20, x1, h, z, 'ziegel', ohne='hu')
b.quader(-.03, 1.20, -.19, .035, 1.31, -.085, 'ziegel', ohne='hu'); b.quader(-.60, 1.62, -.03, .58, 1.76, .012, 'holz', ohne='h')

# ---------- Obergeschoss, verputzte Häuser ----------
GEW = [(.07, 0), (.07, .02), (0, .02), (0, -.18)]   # schmale Putzfasche, läuft 18 cm in die Laibung
W, H = 1.05, 1.32
L = bogen('gerade', -W / 2, W / 2, 0, H)
for n_, art, g_ in (('og_a', 'offen', 3), ('og_zu', 'zu', 2.2), ('og_halb', 'halb', 1.4)):
    b = K.teil(n_, 'og', loch=L, sitz=.92, gewicht=g_, familie='putz'); b.zug(GEW, L, 'putz'); bank(b, W)
    if art == 'offen':
        b.fenster(L, .15, 'holz', 'glas', nx=2, ny=2)
    laeden_paar(b, W, H, art)
b = K.teil('og_rollo', 'og', loch=L, sitz=.92, gewicht=2, familie='putz')   # Rollladen halb unten
b.zug(GEW, L, 'putz'); bank(b, W); schiebefenster(b, -W / 2, W / 2, 0, H - .16, -.10); b.quader(-W / 2, H - .16, -.15, W / 2, H, -.03, 'alu', ohne='hlro'); b.quader(-W / 2 + .03, H * .48, -.10, W / 2 - .03, H - .16, -.075, 'rollladen', ohne='hlro')
LK = bogen('gerade', -.30, .30, 0, .62)
b = K.teil('og_klein', 'og', loch=LK, sitz=1.5, gewicht=.9, familie='putz'); b.zug(GEW, LK, 'putz'); bank(b, .60); schiebefenster(b, -.30, .30, 0, .62, -.10)

# Balkone: verputzte Brüstung oder Eisengeländer, Platte aus Beton
WT, HT = .95, 2.12
LT = bogen('gerade', -WT / 2, WT / 2, 0, HT)
BX, BZ = 1.18, .88
b = K.teil('og_balkon', 'og', loch=LT, sitz=.05, gewicht=1.2, balkon=1)
b.zug(GEW, LT, 'putz'); b.fenster(LT, .14, 'holz', 'glas', nx=2, ny=3); laden(b, WT / 2 + .02, WT / 2 + .50, .02, HT - .02); b.quader(-BX, -.17, 0, BX, -.02, BZ, 'beton', ohne='ho'); b.quader(-BX, -.02, BZ - .11, BX, .92, BZ, 'putz', ohne='u'); b.quader(-BX, -.02, 0, -BX + .11, .92, BZ - .11, 'putz', ohne='uhv'); b.quader(BX - .11, -.02, 0, BX, .92, BZ - .11, 'putz', ohne='uhv'); b.viereck((-BX + .11, -.02, BZ - .11), (BX - .11, -.02, BZ - .11), (BX - .11, -.02, 0), (-BX + .11, -.02, 0), 'estrich')
b.quader(-BX - .03, .92, BZ - .14, BX + .03, .965, BZ + .03, 'beton')
b = K.teil('og_balkon_eisen', 'og', loch=LT, sitz=.05, gewicht=1.4, balkon=1)
b.zug(GEW, LT, 'putz'); b.scheibe(LT, -.12, 'dunkel'); laden(b, -WT / 2 + .005, -.004, .01, HT - .01, z0=-.09); laden(b, WT / 2 + .02, WT / 2 + .50, .02, HT - .02); b.quader(-BX, -.16, 0, BX, -.02, BZ, 'beton', ohne='h'); balkongitter(b, -BX + .03, BX - .03, BZ - .04, -.02, .95)

# ---------- Obergeschoss, Kalksteinhäuser der Levante ----------
RST = [(.16, 0), (.16, .035), (.015, .035), (0, .02), (0, -.20)]
WB, HK = .98, 1.22
LB = bogen('rund', -WB / 2, WB / 2, 0, HK, n=20)
b = K.teil('og_st_bogen', 'og', loch=LB, sitz=.82, gewicht=3, familie='stein'); b.zug(RST, LB, 'stein'); b.quader(-WB / 2 - .24, -.12, 0, WB / 2 + .24, .004, .09, 'stein', ohne='h'); b.fenster(LB, .16, 'holz', 'glas', nx=2, ny=3); b.quader(-.075, HK + WB / 2 - .02, .03, .075, HK + WB / 2 + .23, .080, 'stein', ohne='h')
WR, HR = 1.25, 1.45
LR = bogen('gerade', -WR / 2, WR / 2, 0, HR)
for n_, tief_, g_ in (('og_st_rollo', .44, 3), ('og_st_zu', .06, 1.6)):   # Rollladen halb oder ganz unten: in Amman und Jerusalem an fast jedem Fenster
    b = K.teil(n_, 'og', loch=LR, sitz=.85, gewicht=g_, familie='stein'); b.zug(RST, LR, 'stein'); b.quader(-WR / 2 - .24, -.11, 0, WR / 2 + .24, .004, .09, 'stein', ohne='h'); schiebefenster(b, -WR / 2, WR / 2, 0, HR - .14, -.12) if tief_ > .2 else b.scheibe(LR, -.13, 'dunkel'); b.quader(-WR / 2, HR - .14, -.16, WR / 2, HR, -.05, 'alu', ohne='hlro'); b.quader(-WR / 2 + .03, HR * tief_, -.11, WR / 2 - .03, HR - .14, -.085, 'rollladen', ohne='hlro')
LZ = zwilling(1.42, 1.18)
b = K.teil('og_st_zwilling', 'og', loch=LZ, sitz=.82, gewicht=1.2, familie='stein'); b.zug([(.13, 0), (.13, .035), (.012, .035), (0, .02), (0, -.20)], LZ, 'stein'); b.quader(-.95, -.12, 0, .95, .004, .09, 'stein', ohne='h'); b.scheibe(LZ, -.19, 'glas'); b.dreh([(.085, 0), (.085, .07), (.055, .11), (.050, .94), (.075, 1.0), (.10, 1.10)], 0, -.10, 10, 'stein'); b.quader(-.115, 1.10, -.19, .115, 1.20, .0, 'stein', ohne='h')
for s in (-1, 1):
    c = s * (1.42 / 2 - 1.30 / 4); b.quader(c - .02, 0, -.19, c + .02, 1.18 + .30, -.155, 'holz', ohne='hou'); b.quader(c - .325, 1.16, -.19, c + .325, 1.196, -.158, 'holz', ohne='hlr')
LKS = bogen('gerade', -.30, .30, 0, .75)
b = K.teil('og_st_klein', 'og', loch=LKS, sitz=1.4, gewicht=1, familie='stein'); b.zug([(.12, 0), (.12, .03), (0, .03), (0, -.18)], LKS, 'stein'); schiebefenster(b, -.30, .30, 0, .75, -.12)
b = K.teil('og_st_balkon', 'og', loch=bogen('rund', -.5, .5, 0, 1.78, n=20), sitz=.05, gewicht=1.5, balkon=1)   # Balustrade aus gedrehten Docken
LBB = b.meta['loch']; b.zug(RST, LBB, 'stein'); b.fenster(LBB, .16, 'holz', 'glas', nx=2, ny=4); b.quader(-BX, -.18, 0, BX, -.02, .86, 'stein', ohne='h')
for x in (-BX + .09, BX - .09):
    b.quader(x - .09, -.02, .68, x + .09, .88, .86, 'stein', ohne='u')
DO = [(.050, 0), (.066, .24), (.030, .50), (.055, .60)]
for i in range(7):
    b.dreh(DO, -.78 + i * 1.56 / 6, .77, 5, 'stein', y0=.10)
for x in (-BX + .09, BX - .09):
    for z in (.18, .42):
        b.dreh(DO, x, z, 5, 'stein', y0=.10)
b.quader(-BX + .18, -.02, .70, BX - .18, .10, .84, 'stein', ohne='ulr'); b.quader(-BX + .18, .70, .69, BX - .18, .84, .85, 'stein', ohne='lr')
for x in (-BX + .09, BX - .09):
    b.quader(x - .07, -.02, 0, x + .07, .10, .68, 'stein', ohne='uhv'); b.quader(x - .08, .70, 0, x + .08, .84, .68, 'stein', ohne='hv')

# ---------- Erdgeschoss: Türen, Tore, Fenster ----------
RAHM = [(.10, 0), (.10, .03), (0, .03), (0, -.12)]
WG, HG = 2.0, 2.3
LG = bogen('gerade', -WG / 2, WG / 2, 0, HG)
b = K.teil('eg_tor', 'eg', art='tor', loch=LG, sitz=.04, gewicht=1, boden=1, breit=1, wort='ورشة')   # Werkstatt: zweiflügliges Blechtor, Schild darüber
b.zug(RAHM, LG, 'beton'); b.scheibe(LG, -.09, 'blech'); b.quader(-.02, 0, -.09, .02, HG, -.07, 'eisen', ohne='hou')
for x in (-.52, .52):
    b.quader(x - .40, .25, -.09, x + .40, 1.05, -.078, 'blech', ohne='h'); b.quader(x - .40, 1.25, -.09, x + .40, 2.05, -.078, 'blech', ohne='h')
b.quader(-.96, 2.44, 0, .96, 2.76, .07, 'schildrand', ohne='hv'); b.viereck((-.96, 2.44, .07), (.96, 2.44, .07), (.96, 2.76, .07), (-.96, 2.76, .07), 'b_werk')

WE, HE = 1.1, 2.15
LE = bogen('gerade', -WE / 2, WE / 2, 0, HE)
b = K.teil('eg_tuer_blech', 'eg', art='tuer', loch=LE, sitz=.14, gewicht=2, boden=1)   # Hauseingang: Blechtür mit vergittertem Oberlicht, Betonstufe, Vordach
b.zug(RAHM, LE, 'beton'); b.viereck((-WE / 2, 0, -.09), (WE / 2, 0, -.09), (WE / 2, 1.72, -.09), (-WE / 2, 1.72, -.09), 'blech'); b.viereck((-WE / 2, 1.72, -.11), (WE / 2, 1.72, -.11), (WE / 2, HE, -.11), (-WE / 2, HE, -.11), 'glas'); b.quader(-WE / 2, 1.69, -.12, WE / 2, 1.75, -.06, 'blech', ohne='hlr'); b.quader(-.018, 0, -.09, .018, 1.72, -.072, 'blech', ohne='hou')
for s in (-1, 1):
    b.quader(s * .28 - .19, .16, -.09, s * .28 + .19, .72, -.076, 'blech', ohne='h'); b.quader(s * .28 - .19, .88, -.09, s * .28 + .19, 1.58, -.076, 'blech', ohne='h')
b.gitter(-WE / 2, 1.75, WE / 2, HE, -.085, 7, 1, 'eisen'); b.quader(-WE / 2 - .25, -.14, 0, WE / 2 + .25, .004, .36, 'beton', ohne='hu'); b.quader(-WE / 2 - .30, HE + .13, 0, WE / 2 + .30, HE + .22, .50, 'beton', ohne='h')

LH = bogen('gerade', -.70, .70, 0, 2.40)
b = K.teil('eg_tuer_haus', 'eg', art='tuer', loch=LH, sitz=.14, gewicht=1.4, boden=1)   # Eingang eines größeren Hauses: Marmorrahmen, eiserne Gittertür mit Glas, dahinter der Flur
b.zug([(.20, 0), (.20, .03), (0, .03), (0, -.28)], LH, 'marmor'); b.scheibe(LH, -.27, 'glas'); ring(b, -.70, 0, .70, 2.40, .05, .05, .05, .05, -.20, -.27, 'eisen_a'); b.quader(-.70, 1.98, -.24, .70, 2.03, -.195, 'eisen_a', ohne='hlr'); b.quader(-.03, .05, -.24, .03, 1.98, -.19, 'eisen_a', ohne='hou')
for i in range(10):
    x = -.60 + i * .133; eisenstab(b, x, .05, 1.98, -.215, 'eisen_a')
for y in (.62, 1.38):
    b.stab((-.65, y, -.20), (.65, y, -.20), .024, 'eisen_a')
for i in range(5):
    stange(b, (0, 2.03, -.21), (-.56 + i * .28, 2.36, -.21), .018, 'eisen_a')
b.quader(-1.0, -.14, 0, 1.0, .004, .34, 'marmor', ohne='hu')

LN = bogen('gerade', -.44, .44, 0, 1.92)
b = K.teil('eg_tuer_klein', 'eg', art='tuer', loch=LN, sitz=.06, gewicht=.9, boden=1)   # niedrige Tür: passt auch in Häuser von drei Metern Höhe
b.zug([(.08, 0), (.08, .025), (0, .025), (0, -.12)], LN, 'beton'); b.scheibe(LN, -.10, 'blech'); b.quader(-.36, .18, -.10, .36, .86, -.085, 'blech', ohne='h'); b.quader(-.36, 1.02, -.10, .36, 1.74, -.085, 'blech', ohne='h'); b.quader(.30, .93, -.10, .34, .97, -.05, 'eisen', ohne='h'); b.quader(-.60, -.08, 0, .60, .004, .26, 'beton', ohne='hu')

LF2 = bogen('gerade', -.42, .42, 0, 1.0)
b = K.teil('eg_fenster', 'eg', art='fenster', loch=LF2, sitz=1.35, gewicht=2); b.zug(GEW, LF2, 'putz'); bank(b, .84); b.fenster(LF2, .15, 'holz', 'glas', nx=2, ny=2); b.gitter(-.42, 0, .42, 1.0, -.04, 6, 3, 'eisen_a')

LSB = bogen('rund', -.46, .46, 0, 1.0, n=20)
b = K.teil('eg_st_fenster', 'eg', art='fenster', loch=LSB, sitz=1.1, gewicht=2); b.zug(RST, LSB, 'stein'); b.quader(-.68, -.11, 0, .68, .004, .09, 'stein', ohne='h'); b.fenster(LSB, .17, 'holz', 'glas', nx=2, ny=3)
for i in range(6):
    x = -.46 + .92 * (i + .5) / 6; eisenstab(b, x, 0, 1.0 + math.sqrt(max(0, .46 ** 2 - x * x)), -.05, 'eisen_a')
for y in (.33, .66, 1.0):
    b.stab((-.46, y, -.035), (.46, y, -.035), .018, 'eisen_a')
LST = bogen('rund', -.62, .62, 0, 1.92, n=24)
b = K.teil('eg_st_tuer', 'eg', art='tuer', loch=LST, sitz=.14, gewicht=2.2, boden=1)   # zweiflüglige Ziertür aus Eisen im Steinbogen
b.zug([(.20, 0), (.20, .045), (.015, .045), (0, .025), (0, -.24)], LST, 'stein'); b.scheibe(LST, -.20, 'ziertuer'); b.quader(-.62, 1.88, -.20, .62, 1.96, -.155, 'blech', ohne='hlr'); b.quader(-.030, 0, -.20, .030, 1.88, -.165, 'blech', ohne='hou'); b.quader(-.085, 2.50, .035, .085, 2.76, .095, 'stein', ohne='h'); b.quader(-.95, -.14, 0, .95, .004, .34, 'marmor', ohne='hu')
for s in (-1, 1):
    b.quader(s * .10 - .012, .86, -.20, s * .10 + .012, 1.16, -.13, 'gold', ohne='h')
LSK = bogen('gerade', -.46, .46, 0, 1.95)
b = K.teil('eg_st_tuer_klein', 'eg', art='tuer', loch=LSK, sitz=.06, gewicht=1, boden=1); b.zug([(.11, 0), (.11, .035), (0, .035), (0, -.18)], LSK, 'stein'); b.scheibe(LSK, -.15, 'ziertuer'); ring(b, -.46, 0, .46, 1.95, .05, .05, .06, .05, -.12, -.15, 'blech'); b.quader(-.62, -.08, 0, .62, .004, .26, 'marmor', ohne='hu')

# ---------- Läden ----------
WS, HS = 2.30, 2.12
LS = bogen('gerade', -WS / 2, WS / 2, 0, HS)
b = K.teil('front_rollo', 'eg', art='laden', loch=LS, sitz=.07, boden=1, breit=1)   # offener Laden: Rollkasten, Führungsschienen, tiefer Raum mit Ölfarbe
b.zug([(.10, 0), (.10, .03), (0, .03), (0, -.02)], LS, 'beton'); nische(b, WS, HS, .95, z=-.02); b.quader(-WS / 2 - .08, HS - .004, 0, WS / 2 + .08, HS + .27, .17, 'blech', ohne='h'); b.quader(-WS / 2 + .02, HS - .12, -.05, WS / 2 - .02, HS, -.02, 'rolltor', ohne='ho'); b.quader(-1.28, -.07, 0, 1.28, .004, .30, 'marmor', ohne='hu')
for s in (-1, 1):
    b.quader(s * (WS / 2 - .03) - .03, 0, -.07, s * (WS / 2 - .03) + .03, HS - .10, -.03, 'alu', ohne='hou')
YS['front_rollo'] = HS + .33

b = K.teil('front_alu', 'eg', art='laden', loch=LS, sitz=.07, boden=1, breit=1)   # verfliester Eingang, Schaufenster und Tür aus Aluminium
PX = .16; b.flaeche([(-WS / 2 - PX, 0, .022), (-WS / 2, 0, .022), (-WS / 2, HS, .022), (-WS / 2 - PX, HS, .022)], 'fliesen'); b.flaeche([(WS / 2, 0, .022), (WS / 2 + PX, 0, .022), (WS / 2 + PX, HS, .022), (WS / 2, HS, .022)], 'fliesen'); b.quader(-WS / 2 - PX, HS, 0, WS / 2 + PX, HS + .14, .022, 'fliesen', ohne='h')
for s in (-1, 1):
    x = s * (WS / 2 + PX); platte(b, [(x, 0, 0), (x, HS, 0), (x, HS, .022), (x, 0, .022)], 'fliesen', (x * 9, 0, 0)); x = s * WS / 2; platte(b, [(x, 0, -.12), (x, HS, -.12), (x, HS, .022), (x, 0, .022)], 'fliesen', (0, 1, 0))
platte(b, [(-WS / 2, HS, -.12), (WS / 2, HS, -.12), (WS / 2, HS, .022), (-WS / 2, HS, .022)], 'fliesen', (0, 0, 0)); nische(b, WS, HS, .50, z=-.12, unten='innen_o')
b.quader(-WS / 2, 0, -.20, .28, .38, -.10, 'fliesen', ohne='hlu'); ring(b, -WS / 2, .38, .28, HS, .05, .05, .05, .05, -.11, -.16, 'alu'); b.quader(-.46, .43, -.16, -.41, 1.76, -.115, 'alu', ohne='hou'); b.quader(-WS / 2 + .05, 1.76, -.16, .23, 1.81, -.115, 'alu', ohne='hlr'); ring(b, .28, 0, WS / 2, HS, .05, .05, .09, .05, -.11, -.16, 'alu'); b.quader(.33, 1.76, -.16, WS / 2 - .05, 1.81, -.115, 'alu', ohne='hlr'); b.quader(.40, .95, -.11, .43, 1.25, -.07, 'alu', ohne='h'); b.quader(-1.30, -.07, 0, 1.30, .004, .30, 'marmor', ohne='hu')
YS['front_alu'] = HS + .18

b = K.teil('eg_rollo_zu', 'eg', art='laden', loch=LS, sitz=.07, gewicht=.9, boden=1, breit=1, neutral=1)   # Laden zu: das Rollo ist unten
b.zug([(.10, 0), (.10, .03), (0, .03), (0, -.10)], LS, 'beton'); b.scheibe(LS, -.08, 'rolltor'); b.quader(-WS / 2 + .06, 0, -.08, WS / 2 - .06, .08, -.045, 'alu', ohne='hlru'); b.quader(-WS / 2 - .08, HS - .004, 0, WS / 2 + .08, HS + .27, .17, 'blech', ohne='h'); b.quader(-1.28, -.07, 0, 1.28, .004, .30, 'marmor', ohne='hu')
for s in (-1, 1):
    b.quader(s * (WS / 2 - .03) - .03, 0, -.08, s * (WS / 2 - .03) + .03, HS, -.03, 'alu', ohne='hou'); b.quader(s * .8 - .035, .10, -.08, s * .8 + .035, .17, -.03, 'eisen', ohne='h')

for n_ in AUSLAGEN:
    auslage(n_, glas=.35 if n_ in ('apotheke', 'schneider', 'friseur', 'handy', 'papier', 'suess') else 0.)
for n_ in sorted({x[2] for x in LAEDEN.values()}):
    schild(n_)
markise('x_markise', y=2.10, z0=.18, tief=.90, fall=.18, volant=.16); markise('x_plane', y=2.10, z0=.18, tief=1.05, fall=.20, volant=.05, streifen=4, ma='markise_w', mb='markise_w')
obststand('x_obst', [(-1.13, 0), (.21, 1)]); saecke('x_saecke', [(-1.0, .28, .16), (-.62, .32, .15), (.98, .28, .17), (-.98, .66, .15)]); stuehle('x_stuehle', [(-.95, .62, 25), (.92, .66, -40)]); nasenschild('x_nase_ahwa', 'ahwa', 1.25, y=2.30); nasenschild('x_nase_saydaliya', 'saydaliya', 1.25, y=2.30)

# ---------- Bänder, Brüstung ----------
b = K.teil('sims', 'sims', breite=2.0)           # Rand der Dachdecke, oben die Abdeckung der Brüstung: sie sitzt 3 cm tief auf der Mauer, darunter ist kein Himmel zu sehen
b.profil([(0, -.30), (.05, -.30), (.05, -.03), (.035, 0), (0, 0)], 0, 2.0, 'beton'); b.quader(0, ATT - .03, -.29, 2.0, ATT + .05, .035, 'beton', ohne='lr')
b = K.teil('sims_stein', 'sims', breite=2.0)     # profiliertes Steingesims, darauf die glatte Abdeckung
b.profil([(0, -.26), (.03, -.26), (.03, -.16), (.09, -.08), (.12, -.04), (.12, 0), (0, .03)], 0, 2.0, 'stein'); b.quader(0, ATT - .03, -.29, 2.0, ATT + .06, .045, 'stein', ohne='lr')
b = K.teil('band', 'band', breite=2.0); b.profil([(0, -.14), (.04, -.14), (.04, .14), (0, .14)], 0, 2.0, 'beton')
b = K.teil('band_stein', 'band', breite=2.0); b.profil([(0, -.10), (.03, -.10), (.055, -.03), (.055, .06), (0, .08)], 0, 2.0, 'stein')

rz = random.Random(11)
b = K.teil('krone_eisen', 'krone', breite=6.0, reihen=1, rundum=1)   # Stützenstümpfe über der Brüstung: das nächste Geschoss kommt, wenn Geld da ist
for x in (.6, 3.55):
    h = ATT + .22 + rz.random() * .5; b.quader(x - .15, 0, -.30, x + .15, h, .055, 'schal_d', ohne='u'); eisenbuendel(b, x, h, -.13, rz)

# ---------- Dach ----------
dach_schuessel('dach_schuessel_a', 25, 1.05, .50); dach_schuessel('dach_schuessel_b', -50, .75, .40, gewicht=.8); dach_schuessel('dach_schuessel_c', 100, 1.35, .60, gewicht=.6)
dach_tank(); dach_tank('dach_fass', fass=True); dach_tauben(); dach_haus(); dach_leine('dach_leine', [('laken', 'tuch_w'), ('hemd', 'tuch_b'), ('hose', 'tuch_d'), ('kleid', 'tuch_g')])
rz = random.Random(5)
b = K.teil('dach_stuetzen', 'dach', gewicht=2, nur='flach')     # angefangenes Geschoss: Stützen mit Eisen, ein Stück Mauer
for x, z in ((-1.6, -1.4), (1.6, -1.4), (-1.6, 1.4), (1.6, 1.4)):
    h = .9 + rz.random() * .9; b.quader(x - .15, -.1, z - .15, x + .15, h, z + .15, 'schal_d', ohne='u'); eisenbuendel(b, x, h, z, rz)
b.quader(-1.45, -.1, -1.48, .55, .85, -1.36, 'ziegel_d', ohne='u'); b.quader(-1.45, .85, -1.48, -.80, 1.30, -1.36, 'ziegel_d', ohne='u'); b.quader(-.80, .85, -1.48, -.42, 1.15, -1.36, 'ziegel_d', ohne='ul'); b.quader(-.42, .85, -1.48, -.06, 1.0, -1.36, 'ziegel_d', ohne='ul')
b = K.teil('dach_mauer', 'dach', gewicht=1.4, nur='flach')      # halbfertige Kammer mit Fensterloch, daneben ein Ziegelstapel
for x0, x1, h in ((-1.5, -.55, 1.9), (.35, 1.3, 1.6)):
    b.quader(x0, -.1, -.06, x1, h, .06, 'ziegel_d', ohne='u'); b.quader(x0 + (.30 if x0 < 0 else 0), h, -.06, x1 - (0 if x0 < 0 else .38), h + .15, .06, 'ziegel_d', ohne='u')
b.quader(-.55, -.1, -.06, .35, .85, .06, 'ziegel_d', ohne='ulr'); b.quader(-1.5, -.1, -1.6, -1.38, 1.7, -.06, 'ziegel_d', ohne='uv'); b.quader(.5, -.1, .5, 1.3, .42, 1.0, 'ziegel_d', ohne='u'); b.quader(.6, .42, .55, 1.1, .58, .95, 'ziegel_d', ohne='u')

# ---------- Anbauten ----------
klima(); wandschuessel(); fallrohr()
waesche('anbau_waesche_1', [('hemd', 'tuch_w'), ('hose', 'tuch_d'), ('hemd', 'tuch_b')], [('laken', 'tuch_s')])
waesche('anbau_waesche_2', [('laken', 'tuch_k'), ('handtuch', 'tuch_g')])
waesche('anbau_waesche_3', [('kleid', 'tuch_w'), ('klein', 'tuch_r'), ('klein', 'tuch_g')], [('handtuch', 'tuch_b'), ('handtuch', 'tuch_w')])
waesche('anbau_waesche_4', [('handtuch', 'tuch_s'), ('hose', 'tuch_b'), ('klein', 'tuch_w'), ('klein', 'tuch_k')])
waesche('anbau_waesche_5', [('kleid', 'tuch_d'), ('hemd', 'tuch_g')], [('klein', 'tuch_w'), ('klein', 'tuch_b'), ('klein', 'tuch_w')])

# ---------- Kachelbare Flächen ----------
kachel('putz', 'plastered_wall', 2.0, hell=.82, ruhig=.5); ziegelkachel()
kachel('quader', 'sandstone_blocks_05', 2.6, hell=.80, bunt=.8, ruhig=.4, kontrast=.72)
kachel('glattquader', 'sandstone_blocks_08', 2.4, hell=.82, bunt=.8, ruhig=.4)
kachel('dach', 'plastered_wall', 3.7, hell=.60, orm=True, ruhig=.9, malen=dachstaub(7, kies=.3, flicken=9, naht=2)); kachel('dach_erde', 'plastered_wall', 3.1, hell=.60, orm=True, ruhig=.9, malen=dachstaub(23, kies=.5, flicken=3))

# ---------- Spielarten ----------
JS, NETZE = abschluss(LAEDEN)
LADEN = lambda *k, f=1.: [T('laden_' + x, gewicht=round(LAEDEN[x][4] * f, 2)) for x in k]
WAESCHE = lambda n: [T('anbau_waesche_%d' % i, anteil=n) for i in (1, 2, 3, 4, 5)]
ERDE = lambda farben: {'kachel': 'dach_erde', 'gewicht': .8, 'farben': farben}

spielart(K, JS, NETZE, 'wueste', [
    *[T(n) for n in ('og_roh_a', 'og_roh_zu', 'og_roh_alu', 'og_roh_klein', 'og_roh_loch', 'og_a', 'og_zu', 'og_halb', 'og_rollo', 'og_klein', 'og_balkon', 'og_balkon_eisen', 'eg_tor', 'eg_tuer_blech', 'eg_tuer_haus', 'eg_tuer_klein', 'eg_fenster', 'eg_rollo_zu', 'sims', 'band', 'krone_eisen')],
    *LADEN(*LAEDEN), *DACHTEILE(dach_schuessel_a=1.6, dach_schuessel_b=1.3, dach_schuessel_c=1, dach_stuetzen=2, dach_mauer=1.6, dach_tauben=.7, dach_tank=1.2, dach_fass=1.2, dach_haus=1.5, dach_leine=1),
    T('anbau_klima'), T('anbau_schuessel'), T('anbau_rohr'), *WAESCHE(.045)], {
    'feld': [2.5, 3.2], 'geschoss': 3.0, 'erdgeschoss': 3.4, 'rand': .3,
    'wand': {'name': 'putz', 'kachel': 'putz', 'mauer': 'ziegel', 'abplatzen': .42, 'feucht': .45, 'feuchtFarbe': '#a38a68', 'algen': 0, 'flecken': .6, 'laufspuren': .35, 'gewicht': 1, 'familien': ['putz']},
    'waende': [{'name': 'roh', 'kachel': 'ziegel', 'abplatzen': 0, 'feucht': .4, 'feuchtFarbe': '#a38a68', 'algen': 0, 'flecken': .4, 'laufspuren': .2, 'gewicht': 1.3, 'farben': ['#ffffff', '#f3e6da', '#e9dccd', '#fff4ea'], 'familien': ['roh']}],
    'brandwand': {'art': 'roh', 'farbe': '#f1e6da'},
    'farben': {'wand': ['#c9b79a', '#bfae94', '#d4c4a4', '#b8aa98', '#d9c9a8', '#c2a988', '#a89c8c', '#d6b98c', '#cfa890', '#b9bfae', '#c8c0b0'], 'akzent': ['#5a4630', '#3f5a4a', '#3d5f73', '#6b5a45', '#7a4a36', '#48626b', '#4a5a3a']},
    'dach': DACH(['#d6c9b2', '#bfb3a0', '#cbb898'], 3.4, ERDE(['#cbb492', '#b7a184', '#d8c6a6'])), 'haus': {'breite': [6, 13], 'traufsprung': 3.0},
    'balkon': .55, 'balkonGeschosse': [1, 2, 3, 4, 5, 6, 7], 'edel': 0, 'band': .25, 'baender': 'alle', 'dg': 0, 'krone': .5, 'symmetrie': .15, 'tueren': {'abstand': 11, 'mitte': .3, 'wand': 2.6, 'anteil': .7}, 'hof': {'fenster': .6}}, ['putz', 'ziegel', 'dach', 'dach_erde'])

spielart(K, JS, NETZE, 'wueste_stein', [
    *[T(n) for n in ('og_st_bogen', 'og_st_rollo', 'og_st_zu', 'og_st_zwilling', 'og_st_klein', 'og_st_balkon')], T('og_balkon_eisen', gewicht=.8), T('eg_st_tuer'), T('eg_st_tuer_klein'), T('eg_st_fenster'), T('eg_tor', gewicht=.6), T('eg_rollo_zu', gewicht=.7), T('sims_stein'), T('band_stein'), T('krone_eisen'),
    *LADEN('baqala', 'makhbaz', 'fakiha', 'malhama', 'mahmasa', 'ahwa', 'saydaliya', 'khayyat', 'hallaq', 'mobile', 'maktaba', 'halawiyat'), *DACHTEILE(dach_tank=3.4, dach_fass=.6, dach_schuessel_a=1, dach_schuessel_b=.9, dach_schuessel_c=.6, dach_stuetzen=.8, dach_leine=.6), T('anbau_klima', anteil=.12), T('anbau_schuessel', anteil=.04), T('anbau_rohr'), *WAESCHE(.012)], {
    'feld': [2.6, 3.4], 'geschoss': 3.1, 'erdgeschoss': 3.4, 'rand': .45,
    'wand': {'name': 'quader', 'kachel': 'quader', 'abplatzen': 0, 'feucht': .2, 'algen': 0, 'flecken': .4, 'laufspuren': .25, 'gewicht': 1.5}, 'waende': [{'name': 'glattstein', 'kachel': 'glattquader', 'abplatzen': 0, 'feucht': .2, 'algen': 0, 'flecken': .35, 'laufspuren': .25, 'gewicht': 1}],
    'farben': {'wand': ['#e8dcc0', '#e2d4b6', '#eadfc8', '#dccdb0', '#f0e6d0', '#e4d6ba'], 'akzent': ['#3c5a48', '#5a4630', '#40586a', '#7a7468', '#4a4a44', '#6a3a30']},
    'dach': DACH(['#ddd2bc', '#c9bfac', '#d6c6a6'], 2.6, ERDE(['#d8c8a8', '#c6b698'])), 'haus': {'breite': [8, 15], 'traufsprung': 2.0},
    'balkon': .4, 'balkonGeschosse': [1, 2, 3, 4], 'edel': 0, 'band': .4, 'baender': 'alle', 'dg': 0, 'krone': .22, 'symmetrie': .4, 'tueren': {'abstand': 12, 'mitte': .5, 'wand': 2.6, 'anteil': .7}, 'hof': {'fenster': .6}}, ['quader', 'glattquader', 'dach', 'dach_erde'])
