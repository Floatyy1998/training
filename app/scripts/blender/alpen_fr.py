# Bausatz Französische Alpen, dazu Westschweiz und Aostatal: verputzte Häuser in Grau und Beige mit Klappläden aus Lärche, Bruchsteinhäuser, Lärchenschalung über Steingeschoss,
# steile Dächer aus Schiefer oder Trapezblech, schlichte Balkone mit senkrechten Latten, französische Balkone mit Eisengitter. Keine gemalten Rahmen, keine dunklen Tiroler Balkone.
# Werkzeug und Stoffe kommen aus mitteleuropa.py und alpen.py. Aufruf wie dort: blender -b --factory-startup -P alpen_fr.py -- <Texturensammlung> <Ausgabeordner>
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mitteleuropa as M
import alpen as A
from mitteleuropa import RE, nah, stange, balken_schraeg, verbund, auslage, schild, tafel, brettwand, bank, bretterladen, laden, geranien, tuergriff, leuchte, standrohr, stufe, platte, kranz, kachel, spielart, fertigen, pruefen, neuer_bausatz, stoffe, fuellung, REIHE, PROBE, REGELN
from rampe import argumente, bogen

K = None
R = math.radians
NEIG, UE, OG = 34, .80, .95                # Dachneigung, Überstand an Traufe und Giebel: das Dach deckt den Balkon, wie am Savoyer Chalet
TAN = math.tan(R(NEIG))
GG, GE = 2.8, 3.1
WORTE = [['BOULANGERIE', 'PHARMACIE', 'FROMAGERIE', 'BOUCHERIE', 'LIBRAIRIE', 'TABAC', 'SPORTS', 'FLEURS'], ['HÔTEL', 'RESTAURANT', 'CAFÉ', 'BAR', 'PRESSE', '4', '11', '17'], ['2', '6', '9', '13', '22', '28', '35', '41']]
PUTZ = ['fr', 'fr2', 'handel']             # Fensterfamilien der verputzten Häuser: Lärchenläden, gestrichene Lamellenläden; handel: Geschäftshaus, oben wie fr2, unten ein Laden neben dem anderen
ALLE = [*PUTZ, 'bardage', 'stein', 'res']


def werkstatt():
    global K
    a = argumente()
    A.K = K = neuer_bausatz('alpen_fr', a, WORTE)
    M.NEIG, M.TAN, M.SIN, M.COS = NEIG, TAN, math.sin(R(NEIG)), math.cos(R(NEIG))                                        # Gauben und Dachfenster aus mitteleuropa.py rechnen damit
    stoffe(); A.hoelzer(brot=(-1., .50, .21, 1.94), gast=(-1., .50, .29, 1.94))
    with M.ringsum(2.0):
        K.foto('zement', 'plastered_wall', 2.0, hell=.45, farbe=(1., .965, .90), schmutz=.6, var=.08, streifen=.4, relief=.35, kante=.005, dichte=.7)     # glatte graue Zementrahmen und Sockel
    brettwand('volet', 'weathered_planks', 1.6, .12, (1., .64, .37), hell=.33, dichte=.8)                                                       # Fensterladen aus geölter Lärche
    A.quer('leiste', 'rough_wood', .5, hell=.27, farbe=(1., .64, .37), schmutz=.5, var=.12, kante=.004, dichte=.7)                                   # Querleisten darauf
    K.foto('fholz', 'Wood051', 1.0, hell=.16, farbe=(1.15, .74, .46), schmutz=.4, var=.08, streifen=.2, relief=.3, kante=.004, dichte=.7)            # braun lasierte Fensterrahmen
    K.foto('altholz', 'weathered_planks', 1.6, hell=.24, farbe=(1.04, .82, .60), schmutz=.6, var=.12, streifen=.35, relief=1., kante=.005, dichte=.7)
    A.bruestung('latten', 'weathered_planks', 2.0, teilung=.108, farbe=(2.1, 1.50, .98), muster='latte')
    fuellung('tuer_fr', [(s * .52 if s < 0 else .09, y0, -.09 if s < 0 else .52, y1) for s in (-1, 1) for y0, y1 in ((.14, .70), (.84, 1.62))], hell=.58, dichte=.75)
    fuellung('front', [(-.90, .08, -.44, .38), (-.38, .08, .08, .38)], dichte=.75)
    K.farbton('anthrazit', (.050, .054, .058), rau=.45, schmutz=.45, var=.08, dichte=.6)
    CREME = (.76, .71, .58)
    schild('sch_a', 0, -.98, 2.03, 1.96, .245, (.105, .050, .022), (.80, .62, .26), rand=.010)
    schild('sch_b', 9, -.98, 2.10, 1.96, .245, (.20, .125, .065), CREME, rand=.012)
    bauteile()
    pruefen(a)
    kacheln()
    REIHE[:] = list(K.teile)
    fertigen()
    schreiben()


def rahmen(b, L, t, w=.11, mat='zement'):
    """Glatter Zementrahmen, einen Finger dick, samt Laibung"""
    b.zug([(w, 0), (w, .014), (0, .014), (0, -t)], L, mat)


def fenster_fr(name, W, H, sitz, T, zu=(0, 0), art='volet', holz='rahmen', **meta):
    """Zweiflügliges Fenster mit Klappläden. zu: linker und rechter Laden geschlossen? art 'volet' = Lärchenbretter mit Leisten und Strebe, 'lamelle' = gestrichener Lamellenladen, None = ohne"""
    L = bogen('gerade', -W / 2, W / 2, 0, H)
    b = K.teil(name, 'og', loch=L, sitz=sitz, **meta)
    rahmen(b, L, T)
    bank(b, W, T, ueber=.115)
    if zu != (1, 1):
        b.fenster(L, T, holz, 'glas', nx=2, ny=3 if art else 1, rb=.06, sb=.024)
    for s, z in ((-1, zu[0]), (1, zu[1])) if art else ():
        x0, x1 = sorted((s * .003, s * (W / 2 - .004)) if z else (s * (W / 2 + .02), s * (W / 2 + .02 + W / 2)))
        if art == 'volet':
            bretterladen(b, x0, x1, .01, H - .01, z0=-.075 if z else .03, steigt=s < 0, brett='volet', leiste='leiste')
        else:
            laden(b, x0, x1, .01, H - .01, -.075 if z else .03)
    return b


def bauteile():
    T = .20
    # ---------- Musterteile: Geranien, Schilder, Auslagen ----------
    geranien(K.teil('muster_ger1', 'dach'), -.44, .44, -.005, .10, 11, ('bl_rot', 'bl_rosa', 'bl_rot'))
    m = K.teil('muster', 'dach')
    CREME, GOLD, WEISS = (.76, .71, .58), (.80, .62, .26), (.86, .85, .80)
    for i, (n, zeile, grund, schrift, rand) in enumerate((('s_phar', 1, WEISS, (.020, .16, .060), 0), ('s_from', 2, (.52, .40, .19), (.060, .030, .014), .010), ('s_bouc', 3, (.24, .020, .018), CREME, .010), ('s_libr', 4, (.030, .060, .075), CREME, .010),
                                                      ('s_taba', 5, (.30, .035, .022), WEISS, 0), ('s_spor', 6, (.050, .085, .16), WEISS, 0), ('s_fleu', 7, (.075, .13, .060), CREME, 0), ('s_cafe', 10, (.028, .055, .038), GOLD, .010),
                                                      ('s_hot', 8, (.20, .125, .065), CREME, .012), ('s_bar', 11, (.12, .040, .022), CREME, .012), ('s_presse', 12, (.60, .50, .06), (.05, .05, .05), 0))):
        y = 4. + i * .35
        schild(n, zeile, -.98, y, 1.96, .245, grund, schrift, rand=rand)
        RE(m, -.98, y, .98, y + .245, 0, n)
    M.hausnummern(WORTE, [*range(13, 24)], ['eg_tuer', 'eg_tuer_c'])
    for i, (n, art) in enumerate((('dosen', 'dosen'), ('wurst', 'wurst'), ('blumen', 'blumen'), ('buecher', 'buecher'), ('gast_m', 'gast'), ('sport_m', 'sport'))):
        fe = (-6. + i * 2.4, .50, -4. + i * 2.4, 1.94); auslage(n, art, fe, glas=(1.21, 1.44)); RE(m, *fe, 0, n)

    # ---------- Obergeschoss, Familie fr: Läden aus Lärche ----------
    W, H = .92, 1.22
    fenster_fr('og_fr_a', W, H, .90, T, familie='fr', gewicht=3.4)
    fenster_fr('og_fr_zu', W, H, .90, T, (1, 1), familie='fr', gewicht=.8, ohneAnbau=1)
    fenster_fr('og_fr_halb', W, H, .90, T, (0, 1), familie='fr', gewicht=.6)
    verbund('og_fr_bl', ['og_fr_a', 'muster_ger1'], gewicht=.7)
    # ---------- Familie fr2: gestrichene Lamellenläden, dazu ein Fenster ohne Läden ----------
    fenster_fr('og_la_a', W, H, .90, T, art='lamelle', familie='fr2', gewicht=3.2)
    fenster_fr('og_la_zu', W, H, .90, T, (1, 1), art='lamelle', familie='fr2', gewicht=.9, ohneAnbau=1)
    verbund('og_hf_a', ['og_la_a'], flach=False, familie='handel', gewicht=.75)                                              # Geschäftshäuser: im Dorf jedes zwölfte Haus, in der Stadt (siehe Spielart) jedes dritte
    verbund('og_hf_zu', ['og_la_zu'], flach=False, familie='handel', gewicht=.15)
    verbund('og_la_bl', ['og_la_a', 'muster_ger1'], gewicht=.4)
    # ---------- Familie res: Ferienwohnungen der Skiorte, breites Fenster in braunem Holz ----------
    fenster_fr('og_res_a', 1.34, 1.18, .92, .14, art=None, holz='fholz', familie='res', gewicht=3)
    # ---------- Familie bardage: Schalung aus Lärche, Fensterstock aus Holz ----------
    LB = bogen('gerade', -W / 2, W / 2, 0, H)
    for name, gew, zu in (('og_bar_a', 3.2, 0), ('og_bar_zu', .8, 1)):
        b = K.teil(name, 'og', loch=LB, sitz=.90, gewicht=gew, familie='bardage')
        A.futter(b, LB, 'fholz', breit=.092); A.holzbank(b, -W / 2 - .14, W / 2 + .14)
        if not zu:
            b.fenster(LB, .09, 'fholz', 'glas', nx=2, ny=2, rb=.055, sb=.026)
        for s in (-1, 1):
            x0, x1 = sorted((s * .003, s * (W / 2 - .004)) if zu else (s * (W / 2 + .115), s * (W / 2 + .115 + W / 2)))
            bretterladen(b, x0, x1, .01, H - .01, z0=-.055 if zu else .012, steigt=s < 0, brett='volet', leiste='leiste')
    verbund('og_bar_bl', ['og_bar_a', 'muster_ger1'], gewicht=1.)
    # ---------- Familie stein: tiefe Laibung, Sturz aus Lärche, ein breiter Laden ----------
    WN, HN = .80, 1.02
    LN = bogen('gerade', -WN / 2, WN / 2, 0, HN)
    for name, gew, zu in (('og_stein_a', 2.6, 0), ('og_stein_zu', .7, 1)):
        b = K.teil(name, 'og', loch=LN, sitz=.96, gewicht=gew, familie='stein')
        b.zug([(.05, 0), (.05, .010), (0, .010), (0, -.28)], LN, 'zement')
        b.quader(-WN / 2 - .22, HN + .005, -.02, WN / 2 + .22, HN + .18, .03, 'balken', ohne='h')
        bank(b, WN, .22, aus=.06, ueber=.10, mat='stein')
        if not zu:
            b.fenster(LN, .24, 'fholz', 'glas', nx=2, ny=2, rb=.055, sb=.026)
        x0, x1 = (-WN / 2 + .004, WN / 2 - .004) if zu else (WN / 2 + .03, 1.5 * WN + .02)
        bretterladen(b, x0, x1, .01, HN - .01, z0=-.10 if zu else .012, brett='volet', leiste='leiste')
    # ---------- niedrige Fenster für gedrückte Geschosse ----------
    WQ, HQ = .80, .66
    LQ = bogen('gerade', -WQ / 2, WQ / 2, 0, HQ)
    b = K.teil('og_klein', 'og', loch=LQ, sitz=.84, gewicht=.22, familie='fr')
    rahmen(b, LQ, .16, .09); bank(b, WQ, .16, ueber=.10); b.fenster(LQ, .16, 'rahmen', 'glas', nx=2, ny=1, rb=.05)
    b = K.teil('og_klein_b', 'og', loch=LQ, sitz=.84, gewicht=.22, familie='bardage')
    A.futter(b, LQ, 'fholz', breit=.08); A.holzbank(b, -WQ / 2 - .1, WQ / 2 + .1); b.fenster(LQ, .09, 'fholz', 'glas', nx=2, ny=1, rb=.05)
    for n, f in (('og_klein_l', 'fr2'), ('og_klein_r', 'res'), ('og_klein_s', 'stein'), ('og_klein_h', 'handel')):
        verbund(n, ['og_klein'], flach=False, familie=f)
    verbund('og_klein_t', ['og_klein_b'], flach=False, familie='balkon', edel=1, gewicht=.02)
    verbund('dg_giebel', ['og_klein'], rolle='dg', flach=False, familie=None, gewicht=2)
    verbund('dg_giebel_b', ['og_klein_b'], rolle='dg', flach=False, familie=None, gewicht=1)

    # ---------- Familie balkon: Geschoss hinter einem Balkon ----------
    HB, WB = 2.02, .90
    WR = 1.70
    LR = bogen('gerade', -WR / 2, WR / 2, 0, HB)
    b = K.teil('og_bt_a', 'og', loch=LR, sitz=.07, gewicht=2.4, familie='balkon', edel=1, art='balkontuer', bank=0, ohneAnbau=1)      # breite Glastür in zwei Flügeln
    rahmen(b, LR, .14, .08)
    b.fenster(LR, .14, 'fholz', 'glas', nx=1, ny=1, rb=.075)
    b.quader(-.055, .075, -.17, .055, HB - .075, -.12, 'fholz', ohne='hou')
    tuergriff(b, .02, 1.0, -.12, .16)
    LT = bogen('gerade', -WB / 2, WB / 2, 0, HB)

    def fenstertuer(b, t, holz):
        """Fenstertür: unten geschlossenes Feld, darüber Glas mit zwei Quersprossen, zwei Flügel"""
        b.quader(-WB / 2, 0, -t - .02, WB / 2, .52, -t + .02, holz, ohne='hlru')
        for s in (-1, 1):
            x0, x1 = sorted((s * .06, s * (WB / 2 - .06)))
            b.quader(x0, .09, -t + .02, x1, .43, -t + .035, holz, ohne='h')
        b.fenster([(-WB / 2, .52), (WB / 2, .52), (WB / 2, HB), (-WB / 2, HB)], t, holz, 'glas', nx=2, ny=3, rb=.06, sb=.024)
        tuergriff(b, .03, 1.02, -t + .005, .12)
    b = K.teil('og_bt_b', 'og', loch=LT, sitz=.07, gewicht=1.6, familie='balkon', edel=1, art='balkontuer', bank=0, ohneAnbau=1)
    rahmen(b, LT, .16)
    fenstertuer(b, .16, 'fholz')
    for s in (-1, 1):
        x0, x1 = sorted((s * (WB / 2 + .02), s * (WB / 2 + .02 + .45)))
        bretterladen(b, x0, x1, .02, HB - .01, z0=.02, steigt=s < 0, brett='volet', leiste='leiste')
    verbund('og_bt_c', ['og_fr_a'], flach=False, familie='balkon', edel=1, gewicht=.5, sitz=.95)

    # Französischer Balkon: Fenstertür mit Läden, davor eine schmale Steinplatte mit geschmiedetem Gitter
    b = K.teil('og_gitter', 'og', loch=LT, sitz=.09, gewicht=1, balkon=1, bank=0, ohneAnbau=1)
    rahmen(b, LT, .18)
    fenstertuer(b, .18, 'rahmen')
    for s in (-1, 1):
        x0, x1 = sorted((s * (WB / 2 + .02), s * (WB / 2 + .02 + .45)))
        laden(b, x0, x1, .05, HB - .01, .03)
    GX, GZ = .98, .42
    b.profil([(0, -.13), (GZ, -.13), (GZ + .03, -.09), (GZ + .03, -.02), (0, 0)], -GX - .03, GX + .03, 'stein', enden=True)
    for s in (-1, 1):
        b.quader(s * (GX - .16) - .05, -.36, 0, s * (GX - .16) + .05, -.13, .10, 'stein', ohne='ho'); b.quader(s * (GX - .16) - .05, -.24, .10, s * (GX - .16) + .05, -.13, GZ - .06, 'stein', ohne='ho')   # Konsolen
    YG = .96
    b.quader(-GX, YG - .035, GZ - .035, GX, YG, GZ + .005, 'eisen'); b.quader(-GX, .06, GZ - .022, GX, .08, GZ - .006, 'eisen', ohne='lr'); b.quader(-GX, YG - .16, GZ - .022, GX, YG - .14, GZ - .006, 'eisen', ohne='lr')
    n = 17
    for i in range(n):
        x = -GX + .02 + i * (2 * GX - .04) / (n - 1)
        b.quader(x - .009, -.01, GZ - .023, x + .009, YG - .035, GZ - .005, 'eisen', ohne='hou')
    for i in range(n - 1):                                                                                                  # Ringe zwischen den oberen Stäben
        x, r = -GX + .02 + (i + .5) * (2 * GX - .04) / (n - 1), .036
        P = [(x + r * math.cos(R(60 * k)), YG - .0875 + r * math.sin(R(60 * k))) for k in range(6)]
        Q = [(x + r * .66 * math.cos(R(60 * k)), YG - .0875 + r * .66 * math.sin(R(60 * k))) for k in range(6)]
        for k in range(6):
            j = (k + 1) % 6
            b.viereck((*Q[k], GZ - .008), (*P[k], GZ - .008), (*P[j], GZ - .008), (*Q[j], GZ - .008), 'eisen')
    with nah(b):
        for s in (-1, 1):
            x = s * (GX - .01)
            b.quader(x - .012, YG - .035, 0, x + .012, YG, GZ - .035, 'eisen', ohne='hv'); b.quader(x - .008, .06, 0, x + .008, .08, GZ - .022, 'eisen', ohne='hv')
            for z in (.08, .19, .30):
                b.quader(x - .009, -.01, z - .009, x + .009, YG - .035, z + .009, 'eisen', ohne='ou')

    # ---------- Erdgeschoss: Fenster ----------
    verbund('eg_fenster', ['og_fr_a'], rolle='eg', flach=False, art='fenster', sitz=.98, familie=None, gewicht=4, familien=['fr', 'bardage', 'stein'])
    verbund('eg_fenster_l', ['og_la_a'], rolle='eg', flach=False, art='fenster', sitz=.98, familie=None, gewicht=4, familien=['fr2'])
    verbund('eg_fenster_h', ['og_la_a'], rolle='eg', flach=False, art='fenster', sitz=.98, familie=None, gewicht=.35, familien=['handel'])   # Geschäftshaus, dem die Karte keinen Laden gibt (laden = 0), und selten ein Fenster zwischen den Läden
    verbund('eg_fenster_r', ['og_res_a'], rolle='eg', flach=False, art='fenster', sitz=.98, familie=None, gewicht=4, familien=['res'])
    verbund('eg_fenster_zu', ['og_fr_zu'], rolle='eg', flach=False, art='fenster', sitz=.98, familie=None, gewicht=.8, familien=['fr', 'bardage'])
    verbund('eg_fenster_s', ['og_stein_a'], rolle='eg', flach=False, art='fenster', sitz=1.0, familie=None, gewicht=3, familien=['stein', 'bardage'])
    verbund('eg_fenster_k', ['og_klein'], rolle='eg', flach=False, art='fenster', sitz=.92, familie=None, gewicht=.6)

    # ---------- Haustüren ----------
    # a) Brettertür mit Glasfeld im Zementrahmen, darüber ein Schieferdach auf zwei Streben
    WD, HD = .98, 2.05
    LD = bogen('gerade', -WD / 2, WD / 2, 0, HD)
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LD, sitz=.14, gewicht=2, boden=1, bis=3, familien=['fr', 'fr2', 'bardage', 'stein', 'handel'])
    M.tuerlaibung(b, WD, HD, .22, 'zement', .13, .016)
    b.scheibe(LD, -.20, 'volet')
    b.quader(-.33, 1.05, -.20, .33, 1.85, -.175, 'leiste', ohne='h'); RE(b, -.27, 1.11, .27, 1.79, -.170, 'glas')
    b.quader(-.013, 1.11, -.174, .013, 1.79, -.16, 'leiste', ohne='hou'); b.quader(-.27, 1.437, -.174, .27, 1.463, -.16, 'leiste', ohne='hlr')
    b.quader(-WD / 2 + .04, .20, -.20, WD / 2 - .04, .32, -.175, 'leiste', ohne='h'); b.quader(-WD / 2 + .04, .84, -.20, WD / 2 - .04, .96, -.175, 'leiste', ohne='h')
    tuergriff(b, .41, 1.0, -.19)
    stufe(b, WD + .26, .36, .14)
    VX, VZ, V0, V1, VD = .82, .72, 2.42, 2.14, .05
    with nah(b):
        b.viereck((-VX, V1, VZ), (VX, V1, VZ), (VX, V0, 0), (-VX, V0, 0), 'schiefer')
        b.viereck((VX, V1 - VD, VZ), (-VX, V1 - VD, VZ), (-VX, V0 - VD, 0), (VX, V0 - VD, 0), 'altholz')
        for s in (-1, 1):
            q = [(s * VX, V1 - VD, VZ), (s * VX, V0 - VD, 0), (s * VX, V0, 0), (s * VX, V1, VZ)]
            b.flaeche(q if s > 0 else q[::-1], 'leiste')
            x = s * (VX - .10)
            b.quader(x - .04, 1.62, 0, x + .04, V0 - VD - .02, .08, 'leiste', ohne='h')
            balken_schraeg(b, (x, 1.72, .06), (x, V1 - VD + .02, VZ - .14), .07, 'leiste')
        b.quader(-VX, V1 - VD - .075, VZ - .17, VX, V1 - VD + .012, VZ - .09, 'leiste')
    RE(b, -VX, V1 - VD, VX, V1, VZ, 'leiste')
    # b) Rundbogentür in Granit: alte Steinhäuser in Savoyen und im Aostatal
    WP, HP = 1.06, 1.60
    LP = bogen('rund', -WP / 2, WP / 2, 0, HP, n=10)
    b = K.teil('eg_tuer_b', 'eg', art='tuer', loch=LP, sitz=.12, gewicht=1., boden=1, familien=['stein', 'bardage', 'fr'])
    b.zug([(.21, 0), (.21, .045), (.03, .045), (0, .015), (0, -.28)], LP[1:] + LP[:1], 'stein', zu=False)
    b.viereck((-WP / 2, .003, .045), (WP / 2, .003, .045), (WP / 2, .003, -.28), (-WP / 2, .003, -.28), 'stein')
    b.scheibe(LP, -.26, 'torholz')
    b.quader(-.03, 0, -.26, .03, HP + WP / 2 - .02, -.225, 'balken', ohne='hou')
    for s in (-1, 1):
        x0, x1 = sorted((s * .05, s * (WP / 2 - .03)))
        for y in (.24, 1.34):
            b.quader(x0, y, -.26, x1, y + .05, -.248, 'eisen', ohne='h')
    tuergriff(b, .12, 1.02, -.26)
    stufe(b, WP + .42, .36, .12)
    leuchte(b, .97, 1.72)
    # c) Stadt: zwei gestrichene Flügel mit Füllungen, Oberlicht mit Gitter
    WA, HA, YK = 1.24, 2.26, 1.80
    LA = bogen('segment', -WA / 2, WA / 2, 0, HA - .12, .12, n=6)
    b = K.teil('eg_tuer_c', 'eg', art='tuer', loch=LA, sitz=.10, gewicht=2.2, boden=1, familien=PUTZ)
    b.zug([(.16, 0), (.16, .035), (.02, .035), (0, .015), (0, -.24)], LA[1:] + LA[:1], 'zement', zu=False)
    b.viereck((-WA / 2, .003, .035), (WA / 2, .003, .035), (WA / 2, .003, -.24), (-WA / 2, .003, -.24), 'stein')
    b.scheibe([(x, min(y, YK)) for x, y in bogen('gerade', -WA / 2, WA / 2, 0, YK)], -.21, 'tuer_fr')
    b.scheibe([(x, max(y, YK)) for x, y in LA], -.215, 'glas')
    b.quader(-WA / 2, YK - .04, -.21, WA / 2, YK + .05, -.16, 'lack', ohne='hlr'); b.quader(-.03, 0, -.21, .03, YK - .04, -.175, 'lack', ohne='hou')
    for i in range(1, 8):
        x = -WA / 2 + i * WA / 8
        b.quader(x - .008, YK + .05, -.205, x + .008, HA - .02 - .10 * abs(x), -.19, 'eisen', ohne='hou')
    tuergriff(b, .10, 1.0, -.21)
    stufe(b, WA + .30, .36, .10)
    # d) Ferienhaus: Glastür mit Seitenteil in braunem Holz unter einer schlichten Betonplatte
    LG = bogen('gerade', -.76, .76, 0, 2.12)
    b = K.teil('eg_tuer_r', 'eg', art='tuer', loch=LG, sitz=.12, gewicht=2.4, boden=1, familien=['res'])
    M.tuerlaibung(b, 1.52, 2.12, .20, 'zement', .06, .010)
    for x0, x1 in ((-.76, .22), (.22, .76)):
        b.fenster([(x0, 0), (x1, 0), (x1, 2.12), (x0, 2.12)], .17, 'fholz', 'glas', nx=1, ny=1, rb=.085)
    b.quader(-.67, .92, -.17, .13, 1.0, -.13, 'fholz', ohne='hlr')
    stange(b, (.05, .72, -.08), (.05, 1.32, -.08), .03, 'eisen', n=6); b.quader(.04, .80, -.17, .06, .82, -.08, 'eisen', ohne='hv'); b.quader(.04, 1.22, -.17, .06, 1.24, -.08, 'eisen', ohne='hv')
    stufe(b, 1.62, .50, .12)
    with nah(b):
        b.quader(-1.0, 2.26, 0, 1.0, 2.36, .92, 'zement', ohne='h')
    # k) niedrige Brettertür
    WQ2, HQ2 = .92, 1.76
    LQ2 = bogen('gerade', -WQ2 / 2, WQ2 / 2, 0, HQ2)
    b = K.teil('eg_tuer_k', 'eg', art='tuer', loch=LQ2, sitz=.04, gewicht=.12, boden=1, bis=2)
    M.tuerlaibung(b, WQ2, HQ2, .14, 'zement', .10, .014)
    b.scheibe(LQ2, -.12, 'torholz')
    for y in (.22, 1.36):
        b.quader(-WQ2 / 2 + .04, y, -.12, WQ2 / 2 - .04, y + .10, -.095, 'balken', ohne='h')
    tuergriff(b, WQ2 / 2 - .10, .92, -.12)
    # Scheunentor mit Holzsturz
    WG, HG = 2.16, 1.98
    LG = bogen('gerade', -WG / 2, WG / 2, 0, HG)
    b = K.teil('eg_tor', 'eg', art='tor', loch=LG, sitz=.04, gewicht=.5, boden=1, breit=1, bis=3, familien=['fr', 'bardage', 'stein'], einmal=1)
    M.tuerlaibung(b, WG, HG, .24, 'zement', .07, .012)
    b.quader(-WG / 2 - .25, HG + .01, -.02, WG / 2 + .25, HG + .24, .035, 'balken', ohne='h')
    b.scheibe(LG, -.22, 'volet')
    b.quader(-.02, 0, -.22, .02, HG, -.20, 'leiste', ohne='hou')
    for s in (-1, 1):
        xa, xb = sorted((s * .06, s * (WG / 2 - .04)))
        for y in (.26, 1.54):
            b.quader(xa, y, -.22, xb, y + .12, -.19, 'leiste', ohne='h')
        balken_schraeg(b, (s * (WG / 2 - .10), .42, -.205), (s * .12, 1.52, -.205), .07, 'leiste', u=(0, 0, 1))
        b.quader(s * .10 - .02, .95, -.22, s * .10 + .02, 1.10, -.16, 'eisen', ohne='h')

    # ---------- Läden ----------
    # a) »devanture«: gestrichene Holzfront vor der Wand, Name auf dem Brett darüber
    LL = bogen('gerade', -1.0, 1.0, 0, 2.0)
    b = K.teil('eg_laden_a', 'eg', art='laden', loch=LL, sitz=.10, gewicht=.34, boden=1, breit=1, vorn=1, familien=['handel'])   # Läden nur im Geschäftshaus: dort steht einer neben dem anderen
    for s in (-1, 1):
        x0, x1 = sorted((s * .97, s * 1.12))
        b.quader(x0, 0, 0, x1, 2.0, .06, 'lack', ohne='hou'); b.quader(x0 - .008, 0, 0, x1 + .008, .22, .075, 'lack', ohne='hu')
        b.quader(x0 + .03, .34, .06, x1 - .03, 1.86, .07, 'lack', ohne='h')
    b.quader(-1.12, 2.0, 0, 1.12, 2.30, .065, 'lack', ohne='hv')
    RE(b, -.98, 2.03, .98, 2.275, .067, 'sch_a')
    for x0, y0, x1, y1 in ((-1.12, 2.0, 1.12, 2.03), (-1.12, 2.275, 1.12, 2.30), (-1.12, 2.03, -.98, 2.275), (.98, 2.03, 1.12, 2.275)):
        RE(b, x0, y0, x1, y1, .065, 'lack')
    b.profil([(0, 2.28), (.08, 2.28), (.11, 2.31), (.17, 2.33), (.17, 2.355), (0, 2.38)], -1.124, 1.124, 'lack', enden=True)
    b.viereck((-1.0, 0, -.02), (.24, 0, -.02), (.24, .46, -.02), (-1.0, .46, -.02), 'front')
    for x0, x1, o in ((-1.0, -.96, 'hlou'), (.18, .24, 'hou')):
        b.quader(x0, .46, -.10, x1, 2.0, .02, 'lack', ohne=o)
    b.quader(-1.0, .44, -.10, .245, .50, .035, 'lack', ohne='hl'); b.quader(-1.0, 1.94, -.10, .24, 2.0, .01, 'lack', ohne='hlro')
    RE(b, -1.0, .50, .21, 1.94, -.12, 'brot'); RE(b, .21, .50, 1.0, 1.94, -.12, 'glas')
    b.quader(-.41, .50, -.12, -.37, 1.94, -.06, 'lack', ohne='hou')
    b.quader(.24, 0, -.12, 1.0, .58, -.08, 'lack', ohne='hlru'); b.quader(.34, .12, -.08, .90, .48, -.066, 'lack', ohne='h')
    for x0, x1 in ((.24, .32), (.92, 1.0)):
        b.quader(x0, .58, -.12, x1, 2.0, -.08, 'lack', ohne='hou')
    b.quader(.32, 1.88, -.12, .92, 2.0, -.08, 'lack', ohne='hlro')
    tuergriff(b, .36, 1.0, -.08, .20)
    b.viereck((.24, .003, 0), (1.0, .003, 0), (1.0, .003, -.12), (.24, .003, -.12), 'stein')
    b.quader(-1.13, -.10, 0, 1.13, 0, .10, 'stein', ohne='hu')
    # b) Gastraum hinter drei Glasflügeln im Zementrahmen, Name auf einem Holzbrett unter dem ersten Stock
    LC = bogen('gerade', -1.0, 1.0, 0, 1.98)
    b = K.teil('eg_laden_b', 'eg', art='laden', loch=LC, sitz=.10, gewicht=.30, boden=1, breit=1, vorn=1, familien=['handel'])
    M.tuerlaibung(b, 2.0, 1.98, .22, 'zement', .10, .016)
    b.quader(-1.0, 0, -.20, .30, .52, -.12, 'fholz', ohne='hlu'); b.quader(-1.0, .52, -.20, .30, .56, -.09, 'fholz', ohne='hl')
    RE(b, -1.0, .50, .29, 1.94, -.18, 'gast'); RE(b, .29, .50, 1.0, 1.94, -.18, 'glas')
    for x0, x1, y0 in ((-1.0, -.94, .56), (-.38, -.32, .56), (.24, .34, 0), (.92, 1.0, 0)):
        b.quader(x0, y0, -.20, x1, 1.98, -.13, 'fholz', ohne='hou')
    b.quader(-1.0, 1.90, -.20, 1.0, 1.98, -.126, 'fholz', ohne='hlro'); b.quader(.34, 0, -.20, .92, .60, -.14, 'fholz', ohne='hu'); b.quader(.40, .12, -.14, .86, .50, -.125, 'fholz', ohne='h')
    tuergriff(b, .39, 1.0, -.14, .20)
    b.quader(-1.06, 2.075, 0, 1.06, 2.37, .035, 'leiste', ohne='h'); RE(b, -.98, 2.10, .98, 2.345, .037, 'sch_b')
    b.quader(-1.12, -.10, 0, 1.12, 0, .10, 'stein', ohne='hu')
    for s in (-1, 1):
        leuchte(b, s * 1.20, 1.62)
    AA, BB = 'eg_laden_a', 'eg_laden_b'
    for i, (sch, aus, g) in enumerate((('s_phar', 'dosen', .24), ('s_from', None, .20), ('s_bouc', 'wurst', .16), ('s_libr', 'buecher', .12), ('s_taba', 'dosen', .16), ('s_spor', 'sport_m', .30), ('s_fleu', 'blumen', .14), ('s_cafe', 'gast_m', .20), ('s_presse', 'buecher', .10))):
        verbund('eg_laden_a%d' % (i + 2), [(AA, (0, 0, 0), {'sch_a': sch, **({'brot': aus} if aus else {})})], gewicht=g)
    verbund('eg_laden_b2', [(BB, (0, 0, 0), {'sch_b': 's_hot'})], gewicht=.20)
    verbund('eg_laden_b3', [(BB, (0, 0, 0), {'sch_b': 's_bar'})], gewicht=.22)

    # ---------- Balkone aus Lärche mit senkrechten Latten ----------
    BT, BY = A.BT, A.BY
    b = K.teil('lauf_a', 'lauf', breite=A.BL, ebene=[1], reihe='balkon', anteil=.42, bis=3, ende=['balkon_l', 'balkon_r'], waende=['putz', 'bardage', 'stein'], tiefe=BT + .02, korb=[0, -.2, A.BL, BY, BT], kernton='#5a4634')
    A.balkonstueck(b, 'latten')
    A.balkonende('balkon_l', 1, 'latten'); A.balkonende('balkon_r', -1, 'latten')
    verbund('lauf_a_ob', ['lauf_a'], flach=False, ebene=[2], vorn=1, anteil=.30)
    verbund('lauf_res', ['lauf_a'], flach=False, ebene=[1, 2, 3, 4, 5, 6], anteil=.95, bis=None, waende=['residenz'])

    # ---------- Bänder ----------
    b = K.teil('sockel', 'sockel', breite=2.0, boden=1, waende=['putz', 'residenz'])
    b.profil([(.026, 0), (.026, .56), (.010, .59), (0, .59)], 0, 2.0, 'zement')
    b = K.teil('band', 'band', breite=2.0, familien=['bardage'])                                                            # Schwelle zwischen Steingeschoss und Holz
    b.profil([(0, -.12), (.07, -.12), (.085, -.10), (.085, .02), (0, .06)], 0, 2.0, 'leiste')
    b = K.teil('ecke_stein', 'ecke', breite=.62, familien=['fr2', 'handel'])                                                          # Eckquader aus Zementputz, einen Finger dick
    n = 7
    for i in range(n):
        y0, y1, w = i * GG / n + .008, (i + 1) * GG / n - .008, .58 if i % 2 == 0 else .38
        b.quader(-.31, y0, 0, -.31 + w, y1, .018, 'zement', ohne='hl')
    for name, fam, putz in (('sims', ['fr', 'bardage', 'stein'], 0), ('sims_putz', ['fr2', 'res', 'handel'], 1)):                        # Sparren unter dem Überstand; am Stadthaus dazu eine Kehle aus Putz
        b = K.teil(name, 'sims', breite=2.4, traufe=1, familien=fam)
        if putz:
            b.profil([(0, -.34), (.03, -.34), (.05, -.30), (.05, -.24), (.16, -.16), (.16, A.dy(.16, TAN))], 0, 2.4, 'zement')
        for x in (.3, .9, 1.5, 2.1):
            balken_schraeg(b, (x, A.dy(.02 if not putz else .14, TAN) - .055, .02 if not putz else .14), (x, A.dy(UE - .06, TAN) - .055, UE - .06), .10, 'pfosten')
    b = K.teil('sims_flach', 'sims', breite=2.4, nur='flach')
    b.profil([(0, -.22), (.05, -.22), (.05, .05), (0, .06)], 0, 2.4, 'zement')

    # ---------- Dach ----------
    b = K.teil('dach_kamin', 'dach', art='kamin', gewicht=3, nur='schraeg', kernton='#b9b0a0')                                 # verputzter Kamin mit Schieferplatte auf vier Klötzen
    b.quader(-.27, -.6, -.27, .27, 1.05, .27, 'zement', ohne='uo'); b.quader(-.31, 1.05, -.31, .31, 1.12, .31, 'zement', ohne='o')
    b.viereck((-.31, 1.12, .31), (.31, 1.12, .31), (.31, 1.12, -.31), (-.31, 1.12, -.31), 'russ')
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.quader(sx * .23 - .06, 1.12, sz * .23 - .06, sx * .23 + .06, 1.30, sz * .23 + .06, 'zement', ohne='uo')
    b.quader(-.41, 1.30, -.41, .41, 1.355, .41, 'schiefer')
    b.quader(-.30, .06, -.30, .30, .18, .30, 'zink', ohne='u')
    b = K.teil('dach_kamin_b', 'dach', art='kamin', gewicht=1.4, nur='schraeg', kernton='#8d877d')                               # Bruchsteinkamin
    b.quader(-.25, -.6, -.25, .25, .98, .25, 'sockelstein', ohne='uo'); b.quader(-.30, .98, -.30, .30, 1.05, .30, 'schiefer')
    b.dreh([(.10, 1.05), (.10, 1.34)], 0, 0, 10, 'zink'); b.dreh([(.17, 1.38), (0, 1.46)], 0, 0, 10, 'zink'); b.dreh([(0, 1.43), (.17, 1.38)], 0, 0, 10, 'russ')
    for i in range(3):
        t = 2 * math.pi * i / 3
        stange(b, (.09 * math.cos(t), 1.30, .09 * math.sin(t)), (.09 * math.cos(t), 1.40, .09 * math.sin(t)), .014, 'zink', n=3)
    b.quader(-.28, .06, -.28, .28, .18, .28, 'zink', ohne='u')
    M.gaube_giebel()
    b = K.teil('dach_fenster', 'dach', art='liegend', gewicht=1.6, neigung=NEIG, nur='schraeg')
    platte(b, -.36, -.54, .36, .54, .045, 'glas')
    for u0, v0, u1, v1 in ((-.42, -.61, .42, -.54), (-.42, .54, .42, .61), (-.42, -.54, -.36, .54), (.36, -.54, .42, .54)):
        platte(b, u0, v0, u1, v1, .07, 'zink')
    kranz(b, -.42, -.61, .42, .61, -.03, .07, 'zink')

    # ---------- Anbauten ----------
    A.holzstoss(['bardage', 'stein', 'fr'], .10)
    b = K.teil('anbau_fallrohr', 'anbau', platz='rand', dehnen=1, anteil=.40, traufe=1)
    standrohr(b, 3.0, schellen=(1.0, 2.1))


def kacheln():
    kachel('putz', 'plastered_wall', 2.0, hell=.82, relief=.45, kontrast=.7, ausgleich=.8, datei='mitteleuropa_putz')            # derselbe feine Putz wie in Mitteleuropa: ein Bild für beide
    kachel('stein', 'castle_wall_slates', 2.5, ausgleich=.6, datei='alpen_stein')
    kachel('holz', 'hinoki_planks', 2.0, hell=.36, farbe=(1.06, .78, .55), ausgleich=.6, kontrast=.85, drehen=True)              # stehende Schalung aus junger Lärche mit Ästen
    kachel('dach', 'roof_slates_02', 3.0, orm=True, datei='alpen_dach')
    kachel('blech', 'box_profile_metal_sheet', 1.6, hell=.55, n=512, relief=.8, ausgleich=.6, grau=.95)                                     # Trapezblech, farblos: die Dachfarbe kommt von der Seite


def schreiben():
    GRAU = ['#d6cdbb', '#cbbfa8', '#ded5c2', '#c4baa9', '#d3c3a3', '#b8afa0', '#e2dac8', '#c8b795', '#cfc6b8', '#c2aa86', '#d9cfb6']
    STADT = ['#d8ccb2', '#cfbb93', '#c6b69b', '#d6c09e', '#c9b09b', '#bbb4a6', '#ded4bf', '#c4a788', '#b5aea2', '#d4c8b4', '#c8bb9b', '#d7b99a', '#dcb894', '#d9d6cf']
    WETTER = {'abplatzen': 0, 'feucht': .3, 'algen': .14, 'flecken': .28, 'laufspuren': .2}
    HOLZW = {'abplatzen': 0, 'feucht': .15, 'algen': .05, 'flecken': .25, 'laufspuren': .15}
    LAERCHE = ['#fff0dc', '#f0dcc4', '#dcc9b4', '#c9bdb0', '#ffe4c6']
    BLECH = {'kachel': 'blech', 'gewicht': .9, 'farben': ['#5a5856', '#6e6258', '#7a7d80', '#4c5054', '#7c5146'], 'blech': 1, 'dicke': .07}
    regeln = {
        'feld': [2.4, 3.1], 'geschoss': GG, 'erdgeschoss': GE, 'rand': .5,
        'wand': {'name': 'putz', 'kachel': 'putz', 'gewicht': 1.8, 'farben': GRAU, 'familien': PUTZ, **WETTER},
        'waende': [
            {'name': 'stein', 'kachel': 'stein', 'gewicht': 1.2, 'abplatzen': 0, 'feucht': .3, 'algen': .25, 'flecken': .2, 'farben': ['#ddd8cd', '#cfc8bb', '#d8dade', '#cbc2b2'], 'familien': ['stein'], 'bis': 3},
            {'name': 'bardage', 'kachel': 'holz', 'gewicht': .7, **HOLZW, 'farben': LAERCHE, 'eg': 'stein', 'familien': ['bardage'], 'bis': 3},
            {'name': 'bardage', 'kachel': 'holz', 'gewicht': .6, **HOLZW, 'farben': LAERCHE, 'eg': 'putz', 'familien': ['bardage'], 'bis': 3},
        ],
        'farben': {'wand': GRAU, 'akzent': ['#6d4c35', '#8a6545', '#5f7280', '#7f8d88', '#8d989d', '#56664f', '#a39b89', '#5b3b2c', '#7d4a3a', '#83606a', '#9aaeb2', '#c4935f']},
        'dach': {'form': 'sattel', 'neigung': NEIG, 'ueberstand': UE, 'ortgang': OG, 'kachel': 'dach', 'farbe': '#8b8c90', 'farben': ['#85878c', '#74777d', '#918d88', '#7f8288'], 'formen': [['sattel', 6], ['walm', 1]], 'kamine': 1.2,
                 'dicke': .09, 'rand': '#6b523c', 'unten': '#8a6a4b', 'rinne': '#7f8589', 'giebelfenster': .9, 'kacheln': [BLECH], 'gauben': {'anteil': .30, 'abstand': 6.4, 'hoch': .3}},
        'haus': {'breite': [8, 13], 'traufsprung': 1.4},
        'balkon': .14, 'balkonGeschosse': [1], 'edel': 0, 'band': 1, 'baender': 'eg', 'dg': 0, 'krone': 0, 'symmetrie': .5, 'tueren': {'abstand': 10, 'mitte': .4, 'wand': 2.6},
        'hof': {'fenster': .7}, 'brandwand': {'farbe': '#c9c2b4', 'art': 'putz'},
    }
    stadt = {**regeln, 'geschoss': 2.9, 'erdgeschoss': 3.4, 'wand': {**regeln['wand'], 'farben': STADT, 'gewicht': 2.4},
             'waende': [{'name': 'residenz', 'kachel': 'putz', 'gewicht': .7, 'farben': GRAU[:5] + ['#e6e0d3'], 'familien': ['res'], **WETTER, 'ab': 4}], 'farben': {**regeln['farben'], 'wand': STADT},
             'dach': {**regeln['dach'], 'ortgang': .45, 'zurStrasse': -1, 'formen': [['sattel', 4], ['walm', 1]], 'kamine': 1.6}, 'haus': {'breite': [9, 16], 'traufsprung': 1.8}, 'balkon': .45, 'balkonGeschosse': [1, 2]}
    LAND = ['putz', 'stein', 'holz', 'dach', 'blech']
    spielart('alpen_fr', regeln, LAND, ohne=['og_res_a', 'og_klein_r', 'eg_fenster_r', 'eg_tuer_r', 'lauf_res'])
    spielart('alpen_fr_stadt', stadt, ['putz', 'dach', 'blech'], ohne=['og_bar_a', 'og_bar_zu', 'og_bar_bl', 'og_klein_b', 'og_stein_a', 'og_stein_zu', 'og_klein_s', 'dg_giebel_b', 'eg_fenster_s', 'eg_tuer_b', 'eg_tor', 'eg_tuer_k', 'lauf_a', 'lauf_a_ob', 'band', 'sims', 'anbau_holz'],
             anders={'sims_putz': {'familien': None}, 'og_klein_t': {'gewicht': .02}, 'og_hf_a': {'gewicht': 3.0}, 'og_hf_zu': {'gewicht': .6}})


if __name__ == '__main__':
    werkstatt()
