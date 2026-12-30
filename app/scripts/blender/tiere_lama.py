# Lama und Alpaka: blender -b --factory-startup -P scripts/blender/tiere_lama.py -- <lama|alpaka> [schnell]
# Maße und Merkmale nach dem lebenden Tier: langer, fast senkrechter Hals, Bananenohren, schmales Maul mit geteilter Oberlippe, große Augen,
# Wolle an Hals, Rumpf und Schenkeln, kurzes Fell an Gesicht und Unterbeinen, zwei Zehen mit Nägeln und Sohlenpolster statt Hufen
import os, sys, json, math, hashlib, pickle, shutil, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from tiere_lib import *
import tiere_bein, tiere_netz

arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['lama']; ART = arg[0]; SCHNELL = 'schnell' in arg; A = ART == 'alpaka'
FERTIG = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/models/tiere')); os.makedirs(FERTIG, exist_ok=True); leeren()
# Gebaut wird in einem Zwischenlager. Erst wenn alles fertig ist, kommt es zusammen an seinen Platz, und ein abgebrochener Lauf macht beim nächsten Mal dort weiter
ZIEL = os.path.join(tempfile.gettempdir(), 'rampe-tiere', ART + ('-schnell' if SCHNELL else '')); os.makedirs(ZIEL, exist_ok=True)
SELBST, BIB = (open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), encoding='utf8').read() for f in ('tiere_lama.py', 'tiere_lib.py')); marke = lambda *t: hashlib.md5('|'.join(t).encode()).hexdigest()
BIB += open(tiere_bein.__file__, encoding='utf8').read() + open(tiere_netz.__file__, encoding='utf8').read()
LAENGE = .060 if A else .10

AUGE_NEU = dict(p=(.0490, 1.6745, .7260), r=.0268, blick=(.86, .00, .51), knochen='Kopf', lid=(24, 26), spalt=(50, 27, 25, 3), wimpern=(1.15, .7)) # Lama: großes, dunkles, ruhiges Auge. Das obere Lid liegt fast waagrecht darüber; hing es schräg nach innen herab, schaute das Tier böse
AUGE = AUGE_NEU
if A: # Alpaka: Skelett vom Lama abgeleitet, aber kürzere Beine und kürzerer Hals; Körper und Kopf sind eigens gebaut
    HK = vek(0, 1.243, .468)   # Kopfgelenk
    def gesicht(p): return (p[0] * .82, float(HK[1]) + (p[1] - 1.632) * .80, float(HK[2]) + (p[2] - .585) * .68)   # Punkt am Lamakopf -> Alpakakopf: ein Drittel kürzer
    def ab(p): x, y, z = p; return (x * .80, y * .78 if y < .98 else .7644 + (y - .98) * .735, z * .80)
    AUGE = dict(AUGE_NEU, p=gesicht(AUGE_NEU['p']), r=.0225, blick=(.84, .00, .54), wimpern=(1.05, .8))
def pt(p, r, b, l=0., f=1.): return dict(p=p, r=r, b=b if b is None or isinstance(b, dict) else {b: 1.}, l=l, f=f)

HX = .114 if A else .130   # halber Abstand der Hinterbeine: das Lama steht hinten breiter
# ---------- Knochen ----------
def knochen_lama():
    k = [('Becken', None, (0, .97, -.34)), ('Ruecken', 'Becken', (0, .98, -.08)), ('Brust', 'Ruecken', (0, .98, .18)), ('Hals1', 'Brust', (0, .985, .36)), ('Hals2', 'Hals1', (0, 1.105, .468)), ('Hals3', 'Hals2', (0, 1.245, .535)), ('Hals4', 'Hals3', (0, 1.385, .562)), ('Hals5', 'Hals4', (0, 1.515, .572)), ('Kopf', 'Hals5', (0, 1.632, .585)), ('Kiefer', 'Kopf', (0, 1.612, .650)),
         ('Schwanz1', 'Becken', (0, .985, -.545)), ('Schwanz2', 'Schwanz1', (0, .955, -.655)), ('Schwanz3', 'Schwanz2', (0, .862, -.690))]
    for s, x in (('L', 1), ('R', -1)):
        k += [('Ohr' + s, 'Kopf', (.046 * x, 1.718, .612)), ('Ohr' + s + '2', 'Ohr' + s, (.0635 * x, 1.795, .602)),
              ('Schulter' + s, 'Brust', (.070 * x, 1.06, .235)), ('Oberarm' + s, 'Schulter' + s, (.112 * x, .800, .385)), ('Unterarm' + s, 'Oberarm' + s, (.120 * x, .690, .272)), ('Mittelhand' + s, 'Unterarm' + s, (.114 * x, .400, .292)), ('ZehenV' + s, 'Mittelhand' + s, (.114 * x, .112, .286)),
              ('Oberschenkel' + s, 'Becken', (.100 * x, .930, -.355)), ('Unterschenkel' + s, 'Oberschenkel' + s, ((.122 if A else .132) * x, .700, -.245)), ('Mittelfuss' + s, 'Unterschenkel' + s, (HX * x, .458, -.452)), ('ZehenH' + s, 'Mittelfuss' + s, (HX * x, .112, -.422))]
    return k

FEIN = 6   # Stützstellen je Abschnitt: dicke Rohre mit wenigen Stellen bekommen sonst sichtbare Ringe
def furchen(p):
    """Wo sich die Wolle teilt, 0 bis 1: handbreite Büschel, die nach unten laufen, an Kruppe und Schenkeln am deutlichsten, dazu ein krummer Scheitel über dem Rücken"""
    m = (.25 + .75 * glatt(.0, -.28, p[:, 2])) * glatt(.42, .58, p[:, 1]) * glatt(1.12, 1.02, p[:, 1]); lang = p * vek(1, .26, 1)
    grob_ = np.exp(-((fbm(lang, 10, 61, 2) - .5) / .11) ** 2); quer = np.exp(-((fbm(p * vek(1, .75, 1), 5, 67, 2) - .5) / .09) ** 2)
    scheitel = np.exp(-((p[:, 0] + (fbm(p, 6, 71, 2) - .5) * .05) / .016) ** 2) * glatt(.96, 1.02, p[:, 1]) * glatt(-.56, -.48, p[:, 2]) * glatt(.30, .18, p[:, 2])
    return m, grob_, quer, scheitel
def zotteln(p): m, g, q, s = furchen(p); return m * ((fbm(p * vek(1, .36, 1), 15, 63, 2) - .5) * .016 - .0050 * g - .0018 * q) - .0055 * s
def koerper_lama():
    w = .072; K = Koerper((lambda p, l: ((fbm(p, 13, 3, 2) - .5) * .014 + (fbm(p, 34, 9, 2) - .5) * .006 + zotteln(p)) * np.clip((l - .014) / .034, 0, 1.3))); d = K.dazu
    # Rumpf: gerader Rücken, tiefe Brust, leicht hochgezogener Bauch
    d(Rohr([pt((0, .918, -.505), .112, 'Becken', w, .96), pt((0, .915, -.42), .190, 'Becken', w, .95), pt((0, .884, -.26), .232, {'Becken': .6, 'Ruecken': .4}, w, .95), pt((0, .856, -.06), .258, {'Ruecken': 1}, w, .96), pt((0, .842, .12), .268, {'Ruecken': .35, 'Brust': .65}, w, .91), pt((0, .854, .27), .249, 'Brust', w, .79), pt((0, .885, .39), .192, 'Brust', w, .78), pt((0, .912, .470), .112, 'Brust', w, .82)], k=.05, strich=-1, hang=.62, fein=FEIN))
    # Hals: setzt tief an, geht rasch in die Senkrechte
    d(Rohr([pt((0, .945, .29), .168, 'Brust', w, .72), pt((0, 1.03, .395), .142, {'Brust': .4, 'Hals1': .6}, .050, .74), pt((0, 1.13, .478), .118, {'Hals1': .5, 'Hals2': .5}, .047, .80), pt((0, 1.25, .533), .101, {'Hals2': .5, 'Hals3': .5}, .044, .86), pt((0, 1.385, .560), .091, {'Hals3': .5, 'Hals4': .5}, .041, .90), pt((0, 1.505, .571), .083, {'Hals4': .5, 'Hals5': .5}, .036, .92), pt((0, 1.60, .582), .074, {'Hals5': .6, 'Kopf': .4}, .028, .92), pt((0, 1.650, .592), .062, 'Kopf', .018, .95)], k=.06, strich=-1, hang=.5, fein=FEIN))
    K.vorn = len(K.teile)
    kopf_neu(K.dazu)
    K.stelle = len(K.teile)
    # Vorderbein
    d(Ei((.085, .930, .285), (.060, .185, .095), {'SchulterL': .75, 'Brust': .25}, k=.06, nick=-22, l=w, strich=(0, -1, -.3)), 1)
    d(Rohr([pt((.098, .860, .365), .088, {'SchulterL': .5, 'OberarmL': .5}, w, .70), pt((.114, .775, .345), .082, 'OberarmL', w, .74), pt((.119, .700, .295), .071, {'OberarmL': .4, 'UnterarmL': .6}, .054, .78), pt((.118, .610, .286), .054, 'UnterarmL', .050, .84), pt((.116, .520, .289), .0400, 'UnterarmL', .043, .9), pt((.114, .450, .292), .0350, 'UnterarmL', .036, .95), pt((.114, .405, .294), .0332, {'UnterarmL': .5, 'MittelhandL': .5}, .026, .95), pt((.114, .360, .290), .0290, 'MittelhandL', .0165, .95), pt((.114, .270, .287), .0218, 'MittelhandL', .0110), pt((.114, .180, .285), .0222, 'MittelhandL', .0095), pt((.114, .118, .288), .0305, {'MittelhandL': .45, 'ZehenVL': .55}, .0085), pt((.114, .080, .306), .0300, 'ZehenVL', .0065), pt((.114, .050, .330), .0290, 'ZehenVL', .004)], k=.03, strich=1, hang=.8), 1)
    fuss(d, .114, .296, 'ZehenVL', 1.)
    # Hinterbein: kräftiger Schenkel, Ferse deutlich nach hinten
    # Die Schenkelwolle läuft breit an und wird bis zum Sprunggelenk stetig schmaler
    d(Ei((.096, .880, -.340), (.092, .195, .150), {'OberschenkelL': .7, 'Becken': .3}, k=.06, nick=14, l=w, strich=(0, -1, -.35)), 1)
    d(Rohr([pt((.108, .870, -.335), .134, 'OberschenkelL', w, .66), pt((.124, .770, -.312), .124, 'OberschenkelL', w, .70), pt((.133, .690, -.315), .104, {'OberschenkelL': .4, 'UnterschenkelL': .6}, .066, .74), pt((.134, .615, -.352), .082, 'UnterschenkelL', .060, .78), pt((.133, .545, -.398), .0620, 'UnterschenkelL', .052, .82), pt((.131, .480, -.440), .0460, {'UnterschenkelL': .55, 'MittelfussL': .45}, .040, .86), pt((.130, .420, -.449), .0345, 'MittelfussL', .029, .92), pt((.130, .360, -.445), .0275, 'MittelfussL', .0190, .96), pt((.130, .300, -.440), .0240, 'MittelfussL', .0105), pt((.130, .190, -.428), .0228, 'MittelfussL', .0095), pt((.130, .118, -.420), .0300, {'MittelfussL': .45, 'ZehenHL': .55}, .0085), pt((.130, .080, -.402), .0290, 'ZehenHL', .0065), pt((.130, .050, -.379), .0275, 'ZehenHL', .004)], k=.03, strich=1, hang=.8, fein=6), 1)
    d(Rohr([pt((.131, .565, -.432), .0180, 'UnterschenkelL', .046), pt((.130, .490, -.474), .0205, {'UnterschenkelL': .4, 'MittelfussL': .6}, .030), pt((.130, .435, -.466), .0180, 'MittelfussL', .017)], k=.028, hang=.8), 1)   # Achillessehne und Ferse
    fuss(d, .130, -.412, 'ZehenHL', .94)
    # Schwanz: wächst aus der Kruppe, steht kaum ab und hängt 22 cm weich herunter. Steiler oder höher sieht er von hinten wie ein zweiter Kopf aus
    d(Rohr([pt((0, .995, -.500), .062, 'Becken', w), pt((0, 1.004, -.592), .050, {'Schwanz1': .7, 'Becken': .3}, .058), pt((0, .984, -.660), .046, {'Schwanz1': .4, 'Schwanz2': .6}, .060), pt((0, .926, -.704), .042, {'Schwanz2': .7, 'Schwanz3': .3}, .062), pt((0, .856, -.716), .032, 'Schwanz3', .056), pt((0, .806, -.712), .018, 'Schwanz3', .040), pt((0, .772, -.707), .006, 'Schwanz3', .020)], k=.030, strich=1, hang=.45)); K.schwanz = K.teile[-1]
    return K
def kopf_neu(d):
    """Kopf des Lamas nach Frontfoto und Profilfoto. Der Brauenbogen sitzt hoch und klein, damit er das Auge nicht zudrückt; kurze, weiche Mundlinie statt eines Grinsens;
    Wolle an Stirn, Backen und Kehle, die in den Hals übergeht, statt einer kahlen Maske"""
    d(Ei((0, 1.683, .636), (.0635, .061, .080), {'Kopf': 1}, k=.03, l=.022, nick=10, strich=(0, -.2, -1)))                         # Schädel
    d(Rohr([pt((0, 1.687, .655), .058, 'Kopf', .020, 1.05), pt((0, 1.678, .700), .0525, 'Kopf', .013, 1.08), pt((0, 1.667, .742), .0440, 'Kopf', .008, 1.02), pt((0, 1.658, .782), .0370, 'Kopf', .006, .94), pt((0, 1.650, .820), .0320, 'Kopf', .0045, .92), pt((0, 1.643, .850), .0275, 'Kopf', .003, 1.02)], k=.028, strich=-1, hang=.1, fein=9))   # Nasenrücken
    d(Rohr([pt((0, 1.606, .640), .052, {'Kopf': .5, 'Kiefer': .5}, .027, 1.18), pt((0, 1.605, .695), .0460, {'Kopf': .3, 'Kiefer': .7}, .018, 1.10), pt((0, 1.603, .740), .0390, 'Kiefer', .011, 1.02), pt((0, 1.601, .785), .0325, 'Kiefer', .007, 1.00), pt((0, 1.599, .822), .0288, 'Kiefer', .0045, 1.05), pt((0, 1.594, .842), .0245, 'Kiefer', .003, 1.14)], k=.028, strich=-1, hang=.2, fein=9))   # Kiefer
    d(Ei((.046, 1.624, .664), (.026, .046, .050), {'Kopf': .7, 'Kiefer': .3}, k=.036, l=.022, strich=(0, -.4, -1)), 1)             # Wange
    d(Ei((.0360, 1.640, .748), (.021, .030, .042), {'Kopf': 1}, k=.036, l=.008, strich=(0, -.2, -1)), 1)                          # weicher Übergang unter dem Auge
    d(Ei((.0140, 1.6125, .8590), (.0190, .0265, .0230), {'Kopf': 1}, k=.020, l=.0030, art='lippe', nick=-10), 1)                  # dicke, geteilte Oberlippe
    d(Ei((0, 1.5815, .8480), (.0235, .0145, .0220), {'Kiefer': 1}, k=.014, l=.0030, art='lippe'))                                  # Unterlippe und Kinn
    d(Ei((.0170, 1.6440, .8600), (.0125, .0125, .0165), {'Kopf': 1}, k=.014, l=.002, art='nuester'), 1)                            # Nüsternrand
    d(Rohr([pt((.0060, 1.6295, .8850), .0022, None), pt((.0120, 1.6355, .8835), .0036, None), pt((.0185, 1.6405, .8775), .0042, None), pt((.0245, 1.6435, .8700), .0026, None)], k=.004, minus=True, art='loch'), 1)   # schräge Schlitze, zusammen ein V
    d(Rohr([pt((0, 1.6300, .8890), .0024, None), pt((0, 1.6170, .8865), .0034, None), pt((0, 1.5965, .8830), .0044, None)], k=.006, minus=True, art='spalt'))   # Spalt in der Oberlippe
    d(Rohr([pt((0, 1.5905, .8800), .0020, None), pt((.0150, 1.5890, .8740), .0019, None), pt((.0270, 1.5905, .8570), .0016, None), pt((.0325, 1.5935, .8390), .0010, None)], k=.005, minus=True, art='spalt'), 1)   # kurze Mundlinie
    a, aus = AUGE['p'], AUGE['blick']
    d(Ei((a[0] - .013, a[1] + .021, a[2] - .010), (.029, .019, .040), {'Kopf': 1}, k=.036, l=.009, art='haut', gier=24, strich=(0, -.3, -1)), 1)      # Brauenbogen
    d(Ei((a[0] - .0020, a[1] + .0004, a[2] - .001), (.0298, .0286, .0318), {'Kopf': 1}, k=.030, l=.004, art='lid', strich=(0, -.3, -1)), 1)            # Lider
    # Bananenohren: breite, weiche Muschel, Spitze nach innen gebogen
    d(Rohr([pt((.044, 1.706, .616), .0275, 'Kopf', .016, .74), pt((.0560, 1.750, .607), .0310, 'OhrL', .010, .48), pt((.0655, 1.794, .602), .0310, {'OhrL': .5, 'OhrL2': .5}, .008, .39), pt((.0680, 1.834, .601), .0270, 'OhrL2', .008, .38), pt((.0590, 1.868, .604), .0195, 'OhrL2', .008, .42), pt((.0405, 1.889, .609), .0100, 'OhrL2', .008, .55)], k=.018, quer=(.42, 0, .91), art='ohr', hang=0), 1)
    d(Rohr([pt((.0605, 1.742, .6215), .0155, None, 0, .55), pt((.0710, 1.790, .6150), .0225, None, 0, .46), pt((.0738, 1.832, .6135), .0195, None, 0, .46), pt((.0640, 1.864, .6140), .0115, None, 0, .5)], k=.006, minus=True, quer=(.42, 0, .91), art='innen'), 1)
def kopf_alpaka(d):
    """Gesicht wie beim Lama, kleiner und ein Drittel kürzer, dazu nach Fotos (iNaturalist 246751960 von vorn, 246751919 und 602056209 von der Seite): kurzes Haar nur auf einem Dreieck aus Augen, Nase und Kinn,
    ringsum eine runde Wollhaube, die als Pony bis an die Brauen fällt, volle Backen, und gerade, speerförmige Ohren, halb so lang wie der Kopf"""
    global AUGE; eigen, AUGE, teile = AUGE, AUGE_NEU, []; kopf_neu(lambda t, s=0: teile.append((t, s))); AUGE = eigen
    for t, s in teile:
        if t.art in ('ohr', 'innen'): continue
        if isinstance(t, Rohr): t.P = np.array([gesicht(q) for q in t.P], F32); t.R = t.R * .80; t.L = t.L * .60; e = (t.R * np.maximum(1, t.S))[:, None]; t.lo = (t.P - e).min(0); t.hi = (t.P + e).max(0)
        else: t.c = np.array(gesicht(t.c), F32); t.r = t.r * vek(.82, .80, .72); t.l = t.l * .60; e = np.sqrt((t.M ** 2) @ (t.r ** 2)); t.lo = t.c - e; t.hi = t.c + e
        t.k = t.k * .80; d(t, s)
    q = lambda x, y, z: (x, float(HK[1]) + y, float(HK[2]) + z)
    d(Ei(q(0, .088, .006), (.090, .078, .086), {'Kopf': 1}, k=.040, l=.042, nick=10, strich=(0, -.10, 1), hang=.22))      # Haube
    d(Ei(q(0, .098, .060), (.074, .044, .043), {'Kopf': 1}, k=.034, l=.034, nick=24, strich=(0, -.70, .80), hang=.40))    # Pony über der Stirn
    d(Ei(q(0, .036, -.030), (.086, .086, .072), {'Kopf': .7, 'Hals5': .3}, k=.050, l=.036, strich=(0, -.4, -1), hang=.3)) # Nacken
    d(Ei(q(.046, -.020, .008), (.054, .068, .054), {'Kopf': .7, 'Kiefer': .3}, k=.040, l=.036, strich=(.40, -.9, -.35), hang=.40), 1)   # Wollbacken
    d(Ei(q(0, -.056, .008), (.070, .052, .058), {'Kiefer': .3, 'Kopf': .3, 'Hals5': .4}, k=.050, l=.034, strich=(0, -1, -.1), hang=.4))  # Kehle
    d(Rohr([pt(q(0.0470, 0.0860, .004), .0190, 'Kopf', .016, .72), pt(q(0.0600, 0.1220, -.002), .0255, 'OhrL', .009, .50), pt(q(0.0710, 0.1540, -.005), .0255, {'OhrL': .5, 'OhrL2': .5}, .008, .42), pt(q(0.0790, 0.1840, -.005), .0190, 'OhrL2', .008, .44), pt(q(0.0835, 0.2060, -.003), .0110, 'OhrL2', .008, .56), pt(q(0.0860, 0.2220, -.001), .0045, 'OhrL2', .007, .9)], k=.014, quer=(.72, 0, .70), art='ohr', hang=0), 1)
    d(Rohr([pt(q(0.0685, 0.1300, .0110), .0125, None, 0, .5), pt(q(0.0805, 0.1620, .0065), .0155, None, 0, .42), pt(q(0.0882, 0.1920, .0045), .0090, None, 0, .5)], k=.004, minus=True, quer=(.72, 0, .70), art='innen'), 1)
def koerper_alpaka():
    """Huacaya nach Fotos (iNaturalist 608912791, 525259396, 343381057): gedrungener Rumpf mit gerader Rückenlinie und rund abfallender Kruppe, Hals unten breit in die Brust laufend, Beine als dicke Wollsäulen bis über die Fesseln.
    Die Wolle steht dicht: der größte Teil ist fester Körper, nur die äußeren Zentimeter sind Locken"""
    w = .044; K = Koerper(lambda p, l: ((fbm(p * vek(1, .8, 1), 9, 3, 2) - .5) * .016 + (fbm(p, 24, 9, 2) - .5) * .015) * np.clip((l - .010) / .020, 0, 1)); d = K.dazu   # Büschel von 3 bis 5 cm
    d(Rohr([pt((0, .728, -.425), .090, 'Becken', w, .96), pt((0, .716, -.355), .164, 'Becken', w, .94), pt((0, .696, -.235), .200, {'Becken': .6, 'Ruecken': .4}, w, .95), pt((0, .680, -.060), .211, 'Ruecken', w, .96), pt((0, .672, .095), .215, {'Ruecken': .35, 'Brust': .65}, w, .91), pt((0, .682, .225), .198, 'Brust', w, .82), pt((0, .704, .320), .154, 'Brust', w, .80), pt((0, .724, .385), .094, 'Brust', w, .84)], k=.05, strich=-1, hang=.62, fein=6))
    d(Rohr([pt((0, .745, .235), .142, 'Brust', w, .74), pt((0, .815, .322), .116, {'Brust': .4, 'Hals1': .6}, .040, .78), pt((0, .890, .381), .096, {'Hals1': .5, 'Hals2': .5}, .038, .84), pt((0, .978, .424), .092, {'Hals2': .5, 'Hals3': .5}, .036, .90), pt((0, 1.066, .444), .088, {'Hals3': .5, 'Hals4': .5}, .034, .94), pt((0, 1.150, .452), .085, {'Hals4': .5, 'Hals5': .5}, .033, .96), pt((0, 1.215, .460), .083, {'Hals5': .6, 'Kopf': .4}, .032, .96), pt((0, 1.255, .466), .072, 'Kopf', .028, .96)], k=.06, strich=-1, hang=.5, fein=6))
    K.vorn = len(K.teile); kopf_alpaka(K.dazu); K.stelle = len(K.teile)
    d(Ei((.066, .720, .222), (.058, .150, .085), {'SchulterL': .75, 'Brust': .25}, k=.06, nick=-22, l=w, strich=(0, -1, -.3)), 1)
    d(Rohr([pt((.078, .672, .286), .078, {'SchulterL': .5, 'OberarmL': .5}, w, .70), pt((.090, .606, .272), .071, 'OberarmL', w, .76), pt((.095, .545, .238), .064, {'OberarmL': .4, 'UnterarmL': .6}, .040, .82), pt((.094, .470, .230), .054, 'UnterarmL', .036, .88), pt((.092, .390, .232), .046, 'UnterarmL', .033, .93), pt((.091, .315, .235), .0425, {'UnterarmL': .5, 'MittelhandL': .5}, .031, .96), pt((.091, .240, .231), .0385, 'MittelhandL', .030), pt((.091, .170, .229), .0390, 'MittelhandL', .030), pt((.091, .122, .230), .0390, {'MittelhandL': .55, 'ZehenVL': .45}, .026), pt((.091, .084, .238), .0325, 'ZehenVL', .013), pt((.091, .050, .258), .0245, 'ZehenVL', .005)], k=.03, strich=1, hang=.8), 1)
    d(Ei((.066, .686, -.268), (.066, .150, .118), {'OberschenkelL': .7, 'Becken': .3}, k=.06, nick=14, l=w, strich=(0, -1, -.35)), 1)
    d(Rohr([pt((.074, .686, -.266), .108, 'OberschenkelL', w, .60), pt((.092, .612, -.252), .108, 'OberschenkelL', w, .66), pt((.098, .545, -.256), .091, {'OberschenkelL': .4, 'UnterschenkelL': .6}, .040, .74), pt((.096, .475, -.290), .070, 'UnterschenkelL', .036, .82), pt((.094, .415, -.324), .0525, 'UnterschenkelL', .033, .88), pt((.0920, .358, -.354), .0455, {'UnterschenkelL': .5, 'MittelfussL': .5}, .031, .92), pt((.0912, .298, -.355), .0405, 'MittelfussL', .030, .96), pt((.0912, .225, -.349), .0385, 'MittelfussL', .030), pt((.0912, .160, -.343), .0390, 'MittelfussL', .030), pt((.0912, .116, -.337), .0385, {'MittelfussL': .55, 'ZehenHL': .45}, .026), pt((.0912, .080, -.326), .0320, 'ZehenHL', .013), pt((.0912, .047, -.306), .0240, 'ZehenHL', .005)], k=.03, strich=1, hang=.8), 1)
    d(Rohr([pt((.093, .440, -.345), .0220, 'UnterschenkelL', .030), pt((.0915, .378, -.380), .0240, {'UnterschenkelL': .4, 'MittelfussL': .6}, .026), pt((.0912, .325, -.372), .0220, 'MittelfussL', .026)], k=.032, hang=.8), 1)   # Achillessehne und Ferse
    def zeh(t, s=0): # Füße des Lamas, kleiner
        if isinstance(t, Rohr): t.P = np.array([ab(q) for q in t.P], F32); t.R = t.R * .86; t.L = t.L * .8; e = (t.R * np.maximum(1, t.S))[:, None]; t.lo = (t.P - e).min(0); t.hi = (t.P + e).max(0)
        else: t.c = np.array(ab(t.c), F32); t.r = t.r * .86; e = np.sqrt((t.M ** 2) @ (t.r ** 2)); t.lo = t.c - e; t.hi = t.c + e
        d(t, s)
    fuss(zeh, .114, .296, 'ZehenVL', 1.); fuss(zeh, .114, -.412, 'ZehenHL', .94)
    d(Rohr([pt((0, .768, -.415), .046, 'Becken', w), pt((0, .764, -.480), .042, {'Schwanz1': .7, 'Becken': .3}, .046), pt((0, .728, -.524), .041, {'Schwanz1': .3, 'Schwanz2': .7}, .046), pt((0, .674, -.540), .037, {'Schwanz2': .5, 'Schwanz3': .5}, .046), pt((0, .624, -.538), .024, 'Schwanz3', .040), pt((0, .592, -.534), .008, 'Schwanz3', .026)], k=.034, strich=1, hang=.35)); K.schwanz = K.teile[-1]; return K
def fuss(d, x, z, b, g):
    """zwei gespreizte Zehen mit dunklem Nagel und weichem Sohlenpolster, dazwischen ein offener Spalt"""
    for s in (-1, 1):
        o = x + s * .0148
        d(Rohr([pt((o - s * .003, .074, z + .014), .0205 * g, b, .004), pt((o, .046, z + .036 * g), .0190 * g, b, .004), pt((o + s * .0025, .029, z + .058 * g), .0172 * g, b, .003), pt((o + s * .004, .0205, z + .078 * g), .0138 * g, b, .002)], k=.005, hang=.5), 1)
        d(Ei((o + s * .0015, .0095, z + .050 * g), (.0142 * g, .0100, .030 * g), {b: 1}, k=.010, l=0, art='sohle'), 1)
        d(Ei((o, .0265, z + .036 * g), (.0155 * g, .0205, .0230 * g), {b: 1}, k=.016, l=.003), 1)   # runder Ballen hinter den Zehen
        d(Ei((o + s * .0048, .0185, z + .0915 * g), (.0082 * g, .0105, .0190 * g), {b: 1}, k=.002, l=0, art='nagel', nick=36), 1)

GANG_LAMA = dict(
    gaenge=dict(
        Schritt=dict(ab=0, v=1.25, takt=1.10, stand=.62, senk=.30, versatz=[0, .08, .5, .58], hub=[.075, .055], beuge=[40, 14], rumpf=dict(hub=.009, nick=.7, roll=1.7, gier=1.7, ruecken=.5, mal=2, phase=.06), hals=3.4),
        Trab=dict(ab=2.4, v=3.1, takt=1.5, stand=.44, versatz=[0, .05, .5, .55], hub=[.07, .055], beuge=[38, 20], rumpf=dict(hub=.022, nick=.8, roll=2.2, gier=1.4, ruecken=.8, mal=2, phase=.1), hals=2.2),
        Galopp=dict(ab=4.4, v=8, takt=2.0, stand=.25, versatz=[0, .46, .12, .6], hub=[.19, .16], beuge=[82, 42], rumpf=dict(hub=.036, nick=2.6, roll=1, gier=.8, ruecken=4, mal=1, phase=.35), hals=6)),
    vmax=15.5, taktMax=2.6, weite=.92)

if ART == 'lama':
    KN = knochen_lama(); K = koerper_lama(); MASSE = dict(schulter=1.14, kopf=1.75, hoehe=1.91, laenge=1.68, breite=.56, hoeheGesenkt=1.32)
    GANG = dict(GANG_LAMA, maul=[0, 1.590, .884], spitze=dict(vorn=[.114, 0, .400], hinten=[HX, 0, -.314]), haltung=dict(hals=[7, -3, -14], ohr=[9, 0, -22])) # haltung: der seed wählt wachsam aufrecht, mittel oder entspannt schräg, dazu Ohren vor, neutral oder zurück
if A:
    KN = [(n, e, tuple(float(v) for v in ab(p))) for n, e, p in knochen_lama()]; o = {'Kopf': HK, 'Kiefer': gesicht((0, 1.612, .650)), 'OhrL': HK + vek(.040, .078, .006), 'OhrL2': HK + vek(.060, .140, 0), 'OhrR': HK + vek(-.040, .078, .006), 'OhrR2': HK + vek(-.060, .140, 0), 'Schwanz1': ab((0, .975, -.560)), 'Schwanz2': ab((0, .920, -.662)), 'Schwanz3': ab((0, .835, -.680))}; KN = [(n, e, tuple(float(v) for v in o.get(n, p))) for n, e, p in KN]
    K = koerper_alpaka(); MASSE = dict(schulter=.91, kopf=1.36, hoehe=1.43, laenge=1.24, breite=.50, hoeheGesenkt=1.02)
    GANG = json.loads(json.dumps(GANG_LAMA)); GANG.update(maul=[0, 1.209, .677], spitze=dict(vorn=[.0912, 0, .327], hinten=[.0912, 0, -.247]), vmax=12, haltung=dict(hals=[7, -3, -14], ohr=[9, 0, -22]))
    for g, v, t in (('Schritt', 1.05, 1.16), ('Trab', 2.7, 1.72), ('Galopp', 6.6, 2.3)): GANG['gaenge'][g].update(v=v, takt=t)
    for g in GANG['gaenge'].values(): g['hub'] = [round(x * .8, 3) for x in g['hub']]; g['rumpf']['hub'] = round(g['rumpf']['hub'] * .8, 4)
if 'form' in arg: # schnelle Vorschau nur der Form: Kopf aus drei Richtungen
    import bpy; from mathutils import Vector
    GANZ = 'ganz' in arg
    if GANZ: # ganzes Tier mit halber Wolle
        for t in K.teile:
            if isinstance(t, Rohr) and not t.minus: t.R = t.R + .5 * t.L; t.lo = t.lo - .5 * t.L.max(); t.hi = t.hi + .5 * t.L.max()
            elif not t.minus: t.r = t.r + .5 * t.l; t.lo = t.lo - .5 * t.l; t.hi = t.hi + .5 * t.l
    else: K.teile = [t for t in K.teile if t.hi[1] > (1.10 if A else 1.40)]
    for t in [] if GANZ else K.teile: # nur der obere Hals
        if isinstance(t, Rohr) and t.lo[1] < (.9 if A else 1.2): m_ = t.P[:, 1] > (1.03 if A else 1.36); a_ = int(np.argmax(m_)); t.t = t.t[a_:]; t.P = t.P[a_:]; t.R = t.R[a_:]; t.S = t.S[a_:]; t.L = t.L[a_:]; t.lo = (t.P - .16).min(0); t.hi = (t.P + .16).max(0)
    pts, tris, quads = netz(K, .006 if GANZ else .0025); p_ = np.unique(quads); print('Ecken', len(pts)); o = objekt('form', pts, dreiecke(quads, tris)); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); mk = lambda n, c: (lambda m: (setattr(m, 'diffuse_color', (*c, 1)), m)[1])(bpy.data.materials.new(n)); o.data.materials.append(mk('fell', (.62, .56, .48)))
    for x in (1, -1): bpy.ops.mesh.primitive_uv_sphere_add(radius=AUGE['r'], location=(AUGE['p'][0] * x, *AUGE['p'][1:]), segments=48, ring_count=24); q = bpy.context.object; q.data.materials.append(mk('auge', (.02, .012, .01))); q.data.polygons.foreach_set('use_smooth', [True] * len(q.data.polygons))
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.show_specular_highlight = True; sc.render.resolution_x = 1100; sc.render.resolution_y = 1000; cd = bpy.data.cameras.new('k'); cd.lens = 85; k = bpy.data.objects.new('k', cd); sc.collection.objects.link(k); sc.camera = k
    for n, w, ziel, d in ((('seite', 90, (0, MASSE['hoehe'] * .5, .05), MASSE['hoehe'] * 2.9), ('schraeg', 40, (0, MASSE['hoehe'] * .5, .05), MASSE['hoehe'] * 2.9), ('hinten', 172, (0, MASSE['hoehe'] * .5, .05), MASSE['hoehe'] * 2.9)) if GANZ else [(n, w, (0, 1.31, .55) if A else (0, 1.67, .70), 1.15 if A else 1.4) for n, w in (('seite', 90), ('vorn', 4), ('schraeg', 48))]):
        c = Vector(ziel); r_ = math.radians(w); k.location = c + Vector((math.sin(r_), .08, math.cos(r_))) * d; v = (c - k.location).normalized(); re = v.cross(Vector((0, 1, 0))).normalized(); u = re.cross(v); from mathutils import Matrix; k.rotation_euler = Matrix((re, u, -v)).transposed().to_euler(); sc.render.filepath = os.path.join(arg[arg.index('form') + 1], ART + ('-ganz-' if GANZ else '-form-') + n + '.png'); bpy.ops.render.render(write_still=True)
    sys.exit(0)
def lm(p): # Lage im Maß des Lamas: Fellzeichnung und Verteilung gelten so für beide Arten
    if not A: return p
    y = p[:, 1]; g = glatt(1.10, 1.20, y); return np.stack([p[:, 0] / .80, np.where(y < .7644, y / .78, np.where(y < 1.243, .98 + (y - .7644) / .735, 1.632 + (y - 1.243) / .80)), np.where(p[:, 2] > .468, .585 + (p[:, 2] - .468) * (g / .70 + (1 - g) / .80), p[:, 2] / .80)], 1).astype(F32)
NASE = .842
OHREN = [t for t in K.teile if t.art == 'ohr']; amohr = lambda p: (np.abs(p[:, 0]) > .034) & (p[:, 1] > float(HK[1]) + .088) & (np.min([t.dist(p) for t in OHREN], 0) < .006) if A else p[:, 1] > 1.728
def kopf(p):
    au = np.linalg.norm(np.abs(p) * vek(1, 0, 0) + p * vek(0, 1, 1) - vek(*AUGE['p']), axis=1); sw = .40 * (K.schwanz.dist(p) < .02); p = lm(p); sw = sw * (p[:, 2] < -.50); k = .72 * glatt(1.52, 1.60, p[:, 1]); k = np.maximum(k, .88 * glatt(1.735, 1.76, p[:, 1])); k = np.maximum(np.maximum(k, sw), glatt(.050, .036, au)); k = np.maximum(k, .86 * glatt(NASE - .035, NASE, p[:, 2]) * (p[:, 1] > 1.5)); return np.maximum(np.maximum(k, .85 * glatt(.24, .12, p[:, 1])), np.maximum(.35 * glatt(.52, .44, p[:, 1]), .62 * glatt(.075, .040, np.linalg.norm(np.stack([np.abs(p[:, 0]) - HX, p[:, 1] - .490, p[:, 2] + .470], 1), axis=1)))).astype(F32)   # Ferse: schmale Kante, sonst springt dort die Normale

def grob(p): # von weitem zählen Umriss und Schwanz mehr als das Gesicht
    au = np.linalg.norm(np.abs(p) * vek(1, 0, 0) + p * vek(0, 1, 1) - vek(*AUGE['p']), axis=1); return np.maximum(np.maximum(.5 * kopf(p), .8 * (glatt(.054, .040, au) if A else glatt(.040, .030, au))), .92 * (K.schwanz.dist(p) < .03) * (lm(p)[:, 2] < -.50)).astype(F32)
def kahl(p):
    """0..1: rund ums Auge und vorn am Maul liegt kein Fell in Schichten, davor wird es weich kürzer"""
    w = np.abs(p) * vek(1, 0, 0) + p * vek(0, 1, 1) - vek(*AUGE['p']); d = np.linalg.norm(w, axis=1); r = AUGE['r']; ein = glatt(1.95 * r, 1.45 * r, d) * glatt(.22, .52, (w @ norm(vek(*AUGE['blick']))) / np.maximum(d, 1e-6)); q = lm(p); return np.maximum(np.maximum(ein, glatt(NASE - (.055 if A else .040), NASE - (.010 if A else .002), q[:, 2]) * (q[:, 1] > 1.5)), 0)
def stueck(c, n):
    """Körperteile für das Bild: je Seite Kopf, Hals, Rumpf, Schwanz, Ohr innen/außen, Bein innen/außen, Zehen und Sohlen"""
    q = lm(c); x, y, z = q[:, 0], q[:, 1], q[:, 2]; s = (c[:, 0] < 0).astype(int); ax = np.abs(x); sn = n[:, 0] * np.where(c[:, 0] < 0, -1, 1); vorn = z > 0
    o = 2 + s   # Rumpf
    o = np.where((z < -.515) & (y > .82), 4 + s, o); hals = (z + (y - 1.02) * .55 > .335) & (y > .90); o = np.where(hals, 6 + s, o); o = np.where((y > 1.545) & (z + (y - 1.60) * .25 > .598), 8 + s, o)
    ohr = amohr(c) if A else (y > 1.755) & (ax > .030); o = np.where(ohr, 10 + s + 2 * ((n @ norm(vek(0, .1, 1)) > .15)), o)
    bein = y < np.where(vorn, .670, .660); o = np.where(bein, 14 + s + 2 * (sn > 0) + 4 * vorn, o)
    w = np.abs(c) * vek(1, 0, 0) + c * vek(0, 1, 1) - vek(*AUGE['p']); o = np.where(np.linalg.norm(w, axis=1) < (2.2 if A else 2.05) * AUGE['r'], 50 + s, o); o = np.where((z > NASE - .045) & (y > 1.5), 52, o)   # Auge und Maul als eigene Stücke, feiner aufgelöst
    zeh = y < .085; aussen = ax > np.where(vorn, .114, HX); o = np.where(zeh, 22 + s + 2 * aussen + 4 * vorn + 8 * (sn > 0), o); o = np.where(zeh & (n[:, 1] < -.6), 40 + s + 2 * vorn, o); return o
def uvfein(c): w = np.abs(c) * vek(1, 0, 0) + c * vek(0, 1, 1) - vek(*AUGE['p']); q = lm(c); return np.where(np.linalg.norm(w, axis=1) < (2.2 if A else 2.05) * AUGE['r'], 1.6, np.where((q[:, 2] > NASE - .045) & (q[:, 1] > 1.5), 1.8, 1)).astype(F32)
amschwanz = lambda p, nah: (K.schwanz.dist(p) < nah) & (lm(p)[:, 2] < -.50); WOLLE = ([(430, lambda p: (lm(p)[:, 1] < 1.525) & (lm(p)[:, 1] > .60) & ~amschwanz(p, .0004)), (300, lambda p: lm(p)[:, 1] < .645)] if A else [(800, lambda p: ~amschwanz(p, .0004), lambda p: .80 * glatt(1.22, 1.46, p[:, 1]))]) + ([(240, lambda p: lm(p)[:, 1] > 1.460)] if A else []) + [(70 if A else 110, lambda p: amschwanz(p, .006))]
roehre = lambda p: .55 * glatt(.10, .15, lm(p)[:, 1]) * glatt(.37, .31, lm(p)[:, 1])   # dünnste Stelle der Beine, dort feiner
KURZ = [(130 if A else 455, lambda p: lm(p)[:, 1] < .62, roehre, .0110), (465, lambda p: lm(p)[:, 1] > .57, kopf, .0036)]   # Beine: eigenes, gleichmäßiges Netz, damit das kurze Fell rundum geschlossen bleibt
namen = [k[0] for k in KN]; NETZ = marke(SELBST.split('# ---------- Ab hier ' + 'nur Farbe')[0], BIB, ART); LAGER = f'{ZIEL}/netz.pkl'; ALT = None
if os.path.exists(LAGER):
    with open(LAGER, 'rb') as f_: ALT = pickle.load(f_) if pickle.load(f_) == NETZ else None
    if ALT: sag('Netz aus dem Zwischenlager')
N = ALT[0] if ALT else stufen(K, KN, LAENGE, ziele=(5500 if A else 5600, 3000, 1500), fell=(900, KURZ, 330, amohr if A else 1.728, WOLLE), kahl=kahl, h=.0040 if A else .006 if SCHNELL else .0045, kopf=kopf, faktor=1.5, uvkopf=2.6, ohne=('spalt', 'loch'), stueck=stueck, uvfein=uvfein, grob=grob, grobteile=[((2840, 1390), lambda p: ~amschwanz(p, .0004), grob), ((170, 90), lambda p: amschwanz(p, .006), None)], gerade=lambda p: (lm(p)[:, 1] < .30) | (lm(p)[:, 1] > 1.72)); spiegelauge = dict(AUGE, p=(-AUGE['p'][0], *AUGE['p'][1:]), blick=(-AUGE['blick'][0], *AUGE['blick'][1:])); FELD = ALT[3] if ALT else augen(N, [dict(AUGE, haut=K.feld), dict(spiegelauge, haut=K.feld)], namen, hoechstens=.115, breit=(4, 14))
if not ALT: [tiere_netz.saeubern(N[k_], k_, [(a_['p'], 2. * a_['r']) for a_ in (AUGE, spiegelauge)], sag) for k_ in ('nah', 'mittel', 'fern')]   # Lappen, Nadeln und kleine Löcher der Haut, sonst sieht man Flicken und helle Punkte

# ---------- Bilder ----------
STRICH = None
def haar(p, freq, seed, okt, strecke): # Muster entlang der Haare; die Richtungen stammen aus dem ersten Aufruf und gelten auch für leicht versetzte Punkte
    global STRICH
    if STRICH is None: STRICH = Strichfeld(p, stueckweise(lambda x: K.eigen(x)[1], p))
    return STRICH.fbm(p, freq, seed, okt, strecke)
LOCH = [t for t in K.teile if t.minus and t.art == 'loch']
def lochweite(p): # Abstand zur Mitte der Nüsternschlitze in m, negativ innen
    d = np.full(len(p), .05, F32); i = np.nonzero((np.abs(p[:, 0]) < .06) & (p[:, 2] > AUGE['p'][2] + .05) & (p[:, 1] > AUGE['p'][1] - .09))[0]
    if len(i): d[i] = np.min([t.dist(p[i]) for t in LOCH], 0)
    return d
def relief(p, n, l, arten):
    w = glatt(.012, .042, l); a = haar(p, 95, 21, 3, .68); b = haar(p, 280, 41, 2, .68); kurz = (1 - w) * (1 - arten.get('auge', 0)); lo = lochweite(p)
    return ((fbm(p, 24, 9, 2) - .5) * .0050 * w if A else 0) + (a - .5) * .0036 * w + (b - .5) * .0016 * w + (haar(p, 190, 5, 2, .7) - .5) * .00055 * kurz + (haar(p, 340, 6, 1, .6) - .5) * .00022 * kurz + .0011 * np.exp(-((lo - .0036) / .0021) ** 2)
GR = 512 if SCHNELL else 1024
if ALT: STRICH = ALT[2]
m = ALT[1] if ALT else karte(K, N['nah']['p'], N['nah']['n'], N['nah']['uv'], N['nah']['tri'], GR, relief, fest=N['nah']['fest'], band=N['nah']['band'], lid=N['nah']['lid'], treu=lambda p: np.where(lm(p)[:, 1] < 1.45, .55, -1).astype(F32))
if not ALT:
    with open(LAGER + '.neu', 'wb') as f_: pickle.dump(NETZ, f_); pickle.dump((N, m, STRICH, FELD), f_, protocol=4)
    os.replace(LAGER + '.neu', LAGER); sag('Netz im Zwischenlager')
# ---------- Ab hier nur Farbe ----------
p, l, ar = m['p'], m['l'], m['arten']; null = np.zeros(len(p), F32); T = lambda k: ar.get(k, null)
speichern(f'{ZIEL}/{ART}-normal.webp', bild(m, m['nm']), 90)
LW = lochweite(p); rauh = .93 - .86 * glatt(.5, .8, T('auge')) - .16 * glatt(.008, .002, LW) - .45 * T('nagel') - .10 * T('lippe') - .30 * T('loch'); xx_ = np.nonzero(m['voll'])[1]; yy_ = np.nonzero(m['voll'])[0]; rauh[((xx_ + .5) / GR > FELD[0] + FELD[2] * .965) & ((xx_ + .5) / GR < FELD[0] + FELD[2] * 1.02) & (np.abs((yy_ + .5) / GR - FELD[1] - FELD[2] * .5) < FELD[2] * .55)] = .85; ao_ = m['ao'] + np.maximum(.56 - m['ao'], 0) * glatt(.012, .034, l); speichern(f'{ZIEL}/{ART}-orm.webp', bild(m, np.stack([ao_, np.clip(rauh, .05, 1), null], 1)), 88)

PM = lm(p)
def hex3(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], F32)   # Farben im Bild sind sRGB
def mal(f, g, c): return f * (1 - g[:, None]) + (hex3(c) if isinstance(c, str) else c) * g[:, None]
def fell(grund, spitze, gesicht=None, beine=None, bauch=None, haut='#3a2f2c', maul='#4a4040', flecken=None, unten=None, ohr=None, wange=None, ruecken=None, sattel=None, augenfleck=None, wimper='#0d0a09', nase_f='#4b4443', nuester='#5a4a46', innen='#b98d7f', seed=1, sohle='#3b332f', rand='#1d1613'):
    """Fellfarbe malen. grund/spitze: zwei Töne, zwischen denen die Wolle wechselt; flecken: (Farbe, Menge 0..1)"""
    gr = fbm(p, 2.6, 100 + seed, 2); zw = haar(p, 16, 115 + seed, 2, .95); fe = haar(p, 90, 130 + seed, 3, .75); stark = glatt(.38, .66, fbm(p, 3.7, 145 + seed, 2)); f = hex3(grund) + (hex3(spitze) - hex3(grund)) * glatt(.18, .86, (gr * .34 + .16 if A else gr * .66) + zw * (.12 + .16 * stark) + fe * .14 + .03)[:, None]; unten_ = glatt(.17, .10, PM[:, 1]) if A else glatt(.52, .40, PM[:, 1])   # stark: nur stellenweise strähnig. unten_: kurzes Haar unter Knie und Sprunggelenk
    kopfz = glatt(1.555, 1.625, PM[:, 1]); warp = (fbm(p, 6, 7 + seed, 3) - .5) * .16; q = PM
    if bauch: nx = m['n'][:, 0] * np.sign(p[:, 0]); f = mal(f, glatt(.92, .74, q[:, 1] + warp * .6) * np.maximum(glatt(.05, -.55, m['n'][:, 1]) * (q[:, 1] > .5), glatt(.0, -.6, nx) * (q[:, 1] < .80) * glatt(.30, .50, q[:, 1])) * glatt(.44, .30, q[:, 2] + warp) * glatt(-.60, -.36, q[:, 2] + warp), bauch)
    if flecken:
        c, menge, *r = flecken; v = fbm(p + warp[:, None] * .3, 3.1, 55 + seed * 7, 3); g = glatt(.5 - (menge - .5) * .45 + .012, .5 - (menge - .5) * .45 + .03, v + (fe - .5) * .03); f = mal(f, np.maximum(g, kopfz * (r[0] if r else 0)), c)
    if sattel: f = mal(f, glatt(.74, .82, q[:, 1] + warp * .9) * glatt(.44, .34, q[:, 2] + (q[:, 1] - .9) * .5 + warp) * glatt(.40, .43, q[:, 1]), sattel)
    if gesicht: f = mal(f, kopfz * glatt(.60, .70, q[:, 2] + warp * .3), gesicht)
    if beine: f = mal(f, glatt(.60, .34, q[:, 1] + warp * .9), beine)
    dk = 1 + 1.1 * glatt(.62, .22, f @ vek(.3, .6, .1)); f = f * (1 + unten_ * dk * ((haar(p, 170, 171 + seed, 2, .85) - .5) * .40 + (haar(p, 46, 172 + seed, 2, .9) - .5) * .26 + (haar(p, 330, 173 + seed, 1, .8) - .5) * .20) - .42 * glatt(.105, .025, q[:, 1]))[:, None]   # sichtbarer Strich, dunklere Zehen
    if wange: f = mal(f, np.exp(-((np.abs(q[:, 0]) - .046) / .026) ** 2 - ((q[:, 1] - 1.612) / .030) ** 2 - ((q[:, 2] - .715) / .050) ** 2) * kopfz * .75, wange)   # helle Backen
    if ruecken: f = mal(f, glatt(.030, .012, np.abs(q[:, 0]) + (fe - .5) * .010) * glatt(1.640, 1.655, q[:, 1]) * glatt(.690, .730, q[:, 2]) * glatt(.858, .825, q[:, 2]) * .70, ruecken)   # dunkler Nasenrücken
    if ohr: f = mal(f, T('ohr') * glatt(1.72, 1.86, q[:, 1]), ohr)
    f = f * (.965 + .07 * fe)[:, None]
    if A: d_ = glatt(.014, .030, l); f = f * (1 - d_ * (.13 * glatt(.56, .28, fbm(p * vek(1, 1.7, 1), 66, 9, 2)) + .03 * glatt(.56, .30, fbm(p, 30, 73, 2))))[:, None]   # feine dunkle Falten zwischen den Kräuseln, 1 bis 2 cm, keine Flecken
    if not A: m_, g_, q_, s_ = furchen(p); d_ = glatt(.020, .045, l); f = f * (1 - d_ * np.clip(m_ * (.13 * g_ + .04 * q_ + .12 * np.exp(-((fbm(p * vek(1, .30, 1), 17, 73, 2) - .5) / .05) ** 2)) + .12 * s_, 0, .30))[:, None] * (1 + .06 * d_ * m_ * (1 - g_))[:, None]   # Tiefe der Wolle dunkler, Büschel etwas heller
    ha = glatt(.30, .72, haar(p, 420, 160 + seed, 3, .9)); f = mal(f, np.clip(T('innen') * (.86 - .62 * ha), 0, 1), innen)
    au = np.array(AUGE['p'], F32); w = np.abs(p) * vek(1, 0, 0) + p * vek(0, 1, 1) - au; r = np.linalg.norm(w, axis=1)
    if augenfleck: f = mal(f, glatt(.055, .024, np.linalg.norm(w * vek(.8, 1.15, .85) + vek(0, .006, .006), axis=1) + (fe - .5) * .012) * .82 * kopfz, augenfleck)
    # Maul: nach vorn weich dunkler, Nase zwischen den Nüstern wildlederartig dunkel, Spalt und Mundlinie dunkel
    x_, my, mz = np.abs(q[:, 0]), q[:, 1], q[:, 2]
    f = mal(f, glatt(.835, .885, mz + (fe - .5) * .02) * kopfz * .42, maul); nase = np.exp(-((x_ - .010) / .017) ** 2 - ((my - 1.633) / .013) ** 2) * glatt(.850, .868, mz); f = mal(f, np.clip(nase, 0, .78), nase_f); f = mal(f, np.exp(-(x_ / .0065) ** 2) * glatt(1.585, 1.60, my) * glatt(1.635, 1.622, my) * glatt(.866, .878, mz) * .85, nase_f)
    f = mal(f, np.clip(T('spalt') * (.80 - .45 * glatt(.010, .030, x_)), 0, 1), haut); f = mal(f, glatt(.0115, .0030, LW) * .74, nuester); f = mal(f, glatt(.0016, -.0018, LW) * .90, '#1f1412')
    un = (fbm(p, 210, 15 + seed, 2) - .5) * .55; f = mal(f, glatt(1.34 * AUGE['r'], 1.02 * AUGE['r'], r + un * .006) * .30 * kopfz * (1 - T('auge')), rand); f = mal(f, glatt(.46, .06, m['lid'] + un * .8) * (1 - T('auge')) * .92, rand)   # schmaler, ungleichmäßiger Lidrand, der weich ins Fell läuft
    f = mal(f, T('nagel') * .95, '#2b2522'); f = mal(f, T('sohle') * glatt(-.15, -.55, m['n'][:, 1]) * glatt(.030, .016, p[:, 1]), sohle)
    staub = glatt(.34, .02, q[:, 1]) * (.30 + .5 * fbm(p, 22, 77, 3)); f = mal(f, np.clip(staub * .34, 0, 1) * (1 - T('nagel')), '#7d6b56')
    return np.clip(augenbild(m, f * (.70 + .30 * m['ao'])[:, None], FELD, iris=('#150c07', '#33200f'), wimper=wimper, rand=None), 0, 1)
FARBEN = dict(
    weiss=('Weiß', dict(grund='#cfc6b8', spitze='#efe9dd', gesicht='#ebe5da', maul='#a79a90', nase_f='#4f4744', nuester='#5b504c', haut='#4a3f3b', wimper='#4f443d', rand='#2a1f1a', augenfleck='#a3978b', innen='#c39c8d'), 1.4),
    creme=('Creme', dict(grund='#b89c74', spitze='#e2cda6', gesicht='#dbc7a6', beine='#d9c8a8', maul='#5b4a42', nase_f='#332925', nuester='#3a2f2b', haut='#2c211d', wimper='#4a382c', rand='#241a15', augenfleck='#8a745c', wange='#e8dabd'), 1.3),
    rotbraun=('Rotbraun', dict(grund='#5c3a27', spitze='#9a6a49', gesicht='#6f4a35', beine='#6a4632', bauch='#9c7a5e', wange='#85604a', ruecken='#4b2f22', augenfleck='#4a2f22', maul='#5a4238', nase_f='#2f2320', nuester='#33261f', haut='#241814', rand='#17100c', ohr='#5a3826'), 1.2),
    dunkelbraun=('Dunkelbraun', dict(grund='#3d271d', spitze='#7a5340', gesicht='#50372b', beine='#443027', wange='#5f4638', augenfleck='#241711', maul='#6d5d54', nase_f='#2a201d', nuester='#2d221e', haut='#1c1310', rand='#120c09'), 1.0),
    grau=('Silbergrau', dict(grund='#7b7671', spitze='#b5afa7', gesicht='#a8a29b', beine='#a19b94', maul='#6f6863', nase_f='#3c3735', nuester='#3f3937', haut='#2c2725', rand='#1c1715', augenfleck='#6e6863'), .45),
    schwarz=('Schwarz', dict(grund='#25201d', spitze='#554a43', gesicht='#342c28', beine='#2d2622', maul='#4c4541', nase_f='#1f1a18', nuester='#231d1b', haut='#141010', rand='#0d0908', augenfleck='#16110e'), .45))
if A: FARBEN = dict( # je nach einem Foto eines lebenden Huacayas (VORBILD)
    weiss=('Weiß', dict(FARBEN['weiss'][1], grund='#cbc3b4', spitze='#f0ebdf'), 2.2),
    creme=('Creme', dict(FARBEN['creme'][1], grund='#b5a07c', spitze='#dfcda9', gesicht='#e0d3b8', beine=None, augenfleck='#a08c72'), 1.4),
    hellbraun=('Hellbraun', dict(FARBEN['creme'][1], grund='#96754f', spitze='#d0a97c', gesicht='#a98a66', beine=None, wange=None, augenfleck='#6b4f35', maul='#4d3a2e'), 1.2),
    rotbraun=('Mahagonibraun', dict(FARBEN['rotbraun'][1], grund='#442820', spitze='#724538', gesicht='#4f2c22', beine=None, bauch=None, wange=None, ruecken=None, ohr=None, augenfleck='#331b14', maul='#3b2620'), .8),
    dunkelbraun=('Dunkelbraun', dict(FARBEN['dunkelbraun'][1], grund='#36271f', spitze='#6d5548', gesicht='#3a2b23', beine=None, wange=None, maul='#2e2320'), .9),
    grau=('Silbergrau', dict(FARBEN['grau'][1], grund='#8a8177', spitze='#cbc3b7', gesicht='#cdc5b8', beine=None, augenfleck='#a1988c', maul='#8a8078'), .7),
    schwarz=('Schwarz', dict(FARBEN['schwarz'][1], grund='#1e1a19', spitze='#4a413d', gesicht='#2a2422', beine=None, maul='#2f2927'), .6))
# ---------- Gemalte Fellzeichnungen des Lamas ----------
# Jede ist einem Foto eines lebenden Lamas nachgemalt (Nummer bei iNaturalist, Fotos sind nur Vorlage). Gemalt wird am stehenden Tier im Raum, also ohne Naht. Regeln aus den Fotos: große, unregelmäßige Platten über Rumpf, Schulter und Keule,
# Ränder wollig verzahnt und nie waagrecht oder ringförmig, kleine Inseln neben dem Rand, Gesicht mit eigener Zeichnung, linke und rechte Seite verschieden
def malfeld():
    n3 = lambda fr, s: np.stack([fbm(p, fr, s + k, 2) - .5 for k in range(3)], 1); weich = glatt(1.50, 1.60, p[:, 1])[:, None]; stark = 1 - .80 * weich; q = PM + (n3(4.2, 300) * .26 + n3(12, 310) * .10) * stark + n3(34, 320) * .022 * (1 - .3 * weich); st = haar(p, 60, 331, 2, .95) - .5; fe = haar(p, 190, 332, 2, .9) - .5; w = glatt(.008, .05, l); return q, (st * (.003 + .060 * w) + fe * (.005 + .022 * w)).astype(F32), (.0038 + .0050 * w).astype(F32)
MQ, MS, MB = malfeld()
def ell(c, r, beide=False): # rund: über 0 innen, Abstand zum Rand in m
    x = np.abs(MQ[:, 0]) if beide else MQ[:, 0]; r = vek(*r); return (1 - np.linalg.norm((np.stack([x, MQ[:, 1], MQ[:, 2]], 1) - vek(*c)) / r, axis=1)) * float(r.min())
und, oder = (lambda *d: np.min(d, 0)), (lambda *d: np.max(d, 0)); X_, Y_, Z_ = MQ.T
def rand_(d): return glatt(-MB, MB, d + MS) # weicher, wollig verzahnter Rand
beinv = lambda: und(.60 - Y_, Z_ - .02)   # Vorderbeine
beinh = lambda: und(.62 - Y_, -.12 - Z_)  # Hinterbeine
ohren = lambda s=0: und(ell((.055, 1.826, .604), (.043, .112, .060), True), 0 * X_ + .5 if not s else PM[:, 0] * s)   # nur die Ohren selbst: eine Grenze quer über den Scheitel sähe aus wie eine Kappe
def z_platten(): # 457371525: weiß, rostbraune Platte über Rücken, Flanke und Bauch, weißer Keil vor dem Schenkel, braune Kruppe, dunkle Flecken im Gesicht
    vorn = .10 + .55 * np.maximum(Y_ - 1.0, 0) + .10 * X_ - Z_; d = und(vorn, Y_ - .60); d = und(d, -ell((.17, .72, -.215), (.20, .19, .062))); d = und(d, -ell((-.17, .78, -.17), (.20, .15, .075))); d = und(d, oder(Y_ - .70, Z_ + .27)); return [('rost', oder(d, ell((.114, .07, .33), (.06, .06, .07)))), ('dunkelbraun', oder(ell((.052, 1.672, .738), (.030, .027, .050)), ell((-.050, 1.680, .722), (.030, .026, .034)), ell((.010, 1.655, .845), (.022, .022, .035)), und(ohren(), .030 + Z_ * 0 - 1.5 * glatt(.05, .4, T('innen')))))]
def z_sattel(): # 484837923: mahagonibrauner Rumpf, Hals, Brust und Gesicht hell, brauner Fleck an der Schulter, helle Vorderbeine
    d = Z_ + (Y_ - 1.0) * .62 - .285; d = und(d, -ell((.15, 1.03, .36), (.10, .095, .060))); d = und(d, -ell((-.15, .93, .35), (.10, .07, .045))); return [('hell', oder(d, und(.56 - Y_, Z_ - .05), und(.38 - Y_, -Z_, X_ * 1.))), ('rotdunkel', oder(ell((.060, 1.690, .640), (.030, .028, .030)), ell((.056, 1.668, .728), (.026, .022, .034)), ell((-.056, 1.672, .722), (.028, .024, .040)), ell((-.04, 1.60, .70), (.018, .013, .020))))]
def z_vornweiss(): # 609717911: Kopf, Hals, Vorhand und Vorderbeine weiß, dahinter schwarz, schwarze Augenbinde quer über die Nase, ein schwarzes Ohr
    d = oder(Z_ + (Y_ - .9) * .28 - .135, und(.50 - Y_, Z_)); return [('weiss', d), ('schwarz', oder(ell((0, 1.690, .752), (.075, .020, .030)), ell((.050, 1.676, .728), (.036, .030, .044), True), ell((.045, 1.645, .748), (.020, .022, .026)), ohren(1), ell((-.055, 1.74, .60), (.02, .03, .02))))]
def z_gesicht(): # 547811300: dunkelbraun, Gesicht weiß bis unter das Kinn, dunkle Flecken um die Augen, ein weißer Vorderfuß
    return [('weiss', oder(ell((0, 1.628, .790), (.082, .088, .128)), ell((.006, 1.715, .690), (.034, .040, .075)), ell((0, 1.545, .665), (.055, .060, .070)), und(.21 + .03 * np.sign(X_) - Y_, X_, Z_), und(.13 - Y_, -X_, -Z_))), ('dunkelbraun', oder(ell((.056, 1.674, .728), (.028, .032, .040)), ell((-.056, 1.678, .722), (.028, .029, .046)), ell((-.012, 1.665, .80), (.010, .008, .013))))]
def z_blesse(): # 30505343: schwarzbraun, weißes Gesicht samt Backen, vom Kinn läuft ein weißer Streif über die Kehle und verliert sich vor der Brust
    xr_, yr_ = PM[:, 0] * .72 + X_ * .28, PM[:, 1] * .7 + Y_ * .3; breit = .014 + .030 * glatt(1.14, 1.50, yr_) + .006 * np.sin(yr_ * 19 + 1); streif = und(breit - np.abs(xr_ + .010 * np.sin(yr_ * 9)), (m['n'][:, 2] - .15) * .1, 1.60 - Y_, yr_ - 1.13 - .5 * np.abs(xr_), Z_ - .34); return [('weiss', oder(ell((0, 1.640, .775), (.090, .078, .130)), ell((0, 1.715, .690), (.042, .045, .070)), streif, und(.17 - Y_, X_, -Z_))), ('schwarz', oder(ell((.0600, 1.675, .710), (.020, .024, .040), True)))]
def z_hinten(): # 338206399: rotbraun, helle Keule bis in die Flanke, helle Innenseiten und Hinterbeine, ein helles Vorderbein, brauner Schwanz
    d = oder(ell((.15, .82, -.360), (.19, .250, .185), True), und(.62 - Y_, -.16 - Z_), ell((0, .60, -.18), (.16, .09, .18))); d = und(d, oder(-ell((.20, .62, -.30), (.05, .10, .04)), 0 * d - .02)); return [('hell', oder(d, und(.60 - Y_ + .4 * (Z_ - .29), X_, Z_ - .05), und(.18 - Y_, -X_, Z_))), ('rotdunkel', oder(ell((0, 1.625, .86), (.05, .05, .05))))]
def z_fleck(): # 340464896: cremeweiß, ein brauner Fleck hinter dem Widerrist, dunkle Ohren, dunkler Fleck um ein Auge und auf der Backe
    return [('dunkelbraun', oder(ell((.12, 1.10, .005), (.19, .165, .165)), ell((.20, .93, .10), (.05, .032, .034)), ell((.052, 1.672, .728), (.034, .034, .050)), ell((-.054, 1.676, .722), (.024, .021, .030)), ell((-.045, 1.61, .73), (.012, .010, .015)), ohren(), ell((0, 1.655, .85), (.012, .010, .020))))]
def z_flecken(): # 614893416: rehbraun, breite weiße Blesse von der Stirn über das ganze Maul, graue Schatten um die Augen bis auf die Backen, dunkle Ohren, weiße Kehle
    return [('weiss', oder(ell((0, 1.640, .800), (.050, .075, .125)), ell((0, 1.720, .680), (.050, .060, .090)), ell((0, 1.540, .665), (.050, .055, .065)), und(.30 + .05 * np.sin(Z_ * 9) - Y_, X_ * 1.))), ('graudunkel', oder(ell((.056, 1.664, .722), (.026, .040, .044), True), ohren()))]
# Alpaka. Die Maße gelten wie überall hier am Lama, lm() rechnet um
def a_gesicht(): # 332891209: dunkelbraun, Gesicht samt Pony und Backen weiß, dunkler Scheitel, dunkle Ohren, grauer Schatten auf der Nase
    return [('weiss', oder(ell((.006, 1.640, .790), (.105, .100, .150)), ell((.012, 1.745, .690), (.075, .062, .060)), ell((.004, 1.555, .680), (.070, .055, .060)))), ('mahagoni', oder(ohren(), ell((-.010, 1.660, .842), (.013, .012, .016))))]
def a_fuchs(): # 711975063: rehbraun, vorn im Gesicht weiß bis unters Kinn, der Pony rehbraun mit weißem Keil
    return [('weiss', oder(ell((0, 1.625, .800), (.080, .085, .125)), ell((-.010, 1.735, .710), (.026, .050, .050)), ell((0, 1.552, .690), (.045, .040, .050)))), ('fuchs', ell((.062, 1.690, .700), (.030, .034, .036), True))]
def a_silber(): # 51516592: silbergrauer Rumpf, weißes Gesicht, Scheitel, Ohren und ein Band unter dem Kinn schwarz, Läufe unter Knie und Sprunggelenk schwarz
    return [('schwarz', oder(.40 - Y_, ell((0, 1.755, .610), (.120, .075, .075)), und(ell((0, 1.560, .640), (.120, .050, .110)), .02 - np.abs(Y_ - 1.555)), ohren())), ('weiss', oder(ell((0, 1.640, .795), (.095, .072, .145)), ell((.014, 1.735, .710), (.034, .048, .055)))), ('schwarz', ell((.052, 1.676, .722), (.022, .020, .030)))]
def a_hals(): # 704723446: schiefergrauer Rumpf mit dunklen Läufen, Kopf weiß mit schwarzem Scheitel, Hals hellgrau, zur Schulter hin dunkler
    return [('grau', oder(und(Y_ - 1.07 - .4 * (Z_ - .45), Z_ - .30), ell((0, 1.03, .50), (.09, .10, .06)))), ('weiss', oder(ell((0, 1.645, .775), (.110, .085, .160)), ell((0, 1.560, .640), (.110, .065, .100)))), ('schwarz', oder(ell((0, 1.775, .600), (.080, .045, .065)), ohren()))]
def a_mantel(): # 180121545: dunkelbrauner Mantel über Rumpf, Schulter und Schwanz; Kopf, Hals, Brust und alle Läufe beige, im Nacken ein dunkler Streif
    d = und(.12 + .36 * np.maximum(Y_ - .95, 0) - Z_, Y_ - .67 + .16 * glatt(-.12, -.34, Z_)); mitte = und(.030 - np.abs(X_ + .010 * np.sin(Y_ * 13)), .40 - m['n'][:, 2] - .4, Y_ - 1.0, 1.52 - Y_, .62 - Z_); return [('mahagoni', oder(d, mitte, ell((0, .90, -.66), (.12, .20, .12))))]
def a_ruecken(): # 637023633: cremeweiß, Rücken und Kruppe rehbraun, läuft an der Flanke aus, Schwanz rehbraun
    return [('fuchs', oder(und(Y_ - .955 + .10 * np.sin(Z_ * 7), .16 - Z_), ell((0, .92, -.66), (.12, .16, .12))))]
W0 = {k: v[1] for k, v in FARBEN.items()}; W0.update(rost=dict(W0.get('rotbraun', {}), grund='#624230', spitze='#976a4e', gesicht='#6a4a3a', bauch=None), hell=dict(W0['weiss'], grund='#c6b59b', spitze='#eadfca', gesicht='#e9e0d2', beine='#d8ccb8'), rotdunkel=dict(W0.get('rotbraun', {}), grund='#53352a', spitze='#8a6050', gesicht='#5d4236', beine='#523a30', bauch=None, wange=None), reh=dict(W0['creme'], grund='#9c7650', spitze='#d8b48c', gesicht='#b08c68', beine='#b99a78', wange=None), graudunkel=dict(W0['grau'], grund='#3a3431', spitze='#5d5550', gesicht='#4a4340', wange=None))
if A: W0.update(silber=dict(W0['grau'], grund='#7a7875', spitze='#b9b6b1'), schiefer=dict(W0['schwarz'], grund='#3b3a3b', spitze='#6e6b6a'), beige=dict(W0['creme'], grund='#b79a78', spitze='#dcc6a4'), hell=dict(W0['creme'], grund='#c4b394', spitze='#eadcbf'), mahagoni=dict(W0['rotbraun'], grund='#321d17', spitze='#5f3a2d', gesicht='#3b221b', augenfleck='#25120d', maul='#2e1a14'), fuchs=dict(W0['hellbraun'], grund='#875a3b', spitze='#bb8a60', gesicht='#956746'))
GEMALT = dict(gesichtweiss=('Dunkelbraun mit weißem Gesicht', 'mahagoni', a_gesicht, .35, '332891209'), fuchsblesse=('Rehbraun mit weißem Gesicht', 'fuchs', a_fuchs, .35, '711975063'), silberblesse=('Silbergrau mit weißem Gesicht und schwarzen Läufen', 'silber', a_silber, .30, '51516592'),
    halsweiss=('Schiefergrau mit hellem Hals', 'schiefer', a_hals, .25, '704723446'), mantel=('Beige mit dunkelbraunem Mantel', 'beige', a_mantel, .30, '180121545'), ruecken=('Cremeweiß mit rehbraunem Rücken', 'hell', a_ruecken, .30, '637023633')) if A else dict(vornweissbraun=('Weiß mit rostbraunen Platten', 'weiss', z_platten, .60, '457371525'), sattel=('Mahagonibraun mit hellem Hals', 'rotdunkel', z_sattel, .60, '484837923'), vornweiss=('Vorn weiß, hinten schwarz', 'schwarz', z_vornweiss, .45, '609717911'), gesichtweiss=('Dunkelbraun mit weißem Gesicht', 'dunkelbraun', z_gesicht, .45, '547811300'),
    blesse=('Schwarzbraun mit weißem Gesicht und Kehlstreif', 'schwarz', z_blesse, .40, '30505343'), hintenweiss=('Rotbraun mit heller Hinterhand', 'rotbraun', z_hinten, .45, '338206399'), fleck=('Cremeweiß mit braunem Sattelfleck', 'hell', z_fleck, .55, '340464896'), flecken=('Rehbraun mit weißer Blesse', 'reh', z_flecken, .50, '614893416'))
VORBILD = dict(weiss='585040099', creme='608912791', hellbraun='291449267', rotbraun='343381057', dunkelbraun='626705517', grau='338980576', schwarz='199190135', **{k: v[4] for k, v in GEMALT.items()}) if A else dict(weiss='68496306', creme='308063855', rotbraun='510400634', dunkelbraun='584093190', grau='231001158', schwarz='661205772', **{k: v[4] for k, v in GEMALT.items()})
FELLE = {}
def felle(k):
    if k not in FELLE: FELLE[k] = fell(**W0[k])
    return FELLE[k]
var = []
for i, (k, (name, w, h)) in enumerate(FARBEN.items()):
    if SCHNELL and k not in ('weiss', 'rotbraun', 'hellbraun'): continue
    da = f'{ZIEL}/{ART}-{k}.marke'; soll = marke(NETZ, SELBST.split('# ---------- Haarkarten')[0], k)
    if not (os.path.exists(da) and open(da).read() == soll): speichern(f'{ZIEL}/{ART}-{k}.webp', bild(m, felle(k)), 86); open(da, 'w').write(soll)
    var.append(dict(id=k, name=name, farbe=f'{ART}-{k}.webp', haeufig=h)); sag('Farbe', k)
for k, (name, grund_, zeichne, h, foto_) in GEMALT.items():
    if SCHNELL: break
    da = f'{ZIEL}/{ART}-{k}.marke'; soll = marke(NETZ, SELBST.split('# ---------- Haarkarten')[0], k)
    if not (os.path.exists(da) and open(da).read() == soll):
        bild_ = felle(grund_).copy()
        for farbe_, d_ in zeichne(): bild_ = mal(bild_, rand_(d_), felle(farbe_))
        speichern(f'{ZIEL}/{ART}-{k}.webp', bild(m, bild_), 86); open(da, 'w').write(soll)
    var.append(dict(id=k, name=name, farbe=f'{ART}-{k}.webp', gemalt=True, haeufig=h)); sag('Zeichnung', k)
straehnen(f'{ZIEL}/{ART}-locken.webp', wellig=1.5, dichte=[70, 62, 40, 40], buendel=[(.30, .70), (.15, .55), (.0, .30), (.0, .25)], lang0=.45, locke=2.4, fein=[.62, .62, .6, .42])

# ---------- Haarkarten ----------
def franse(p, n): q = lm(p); return np.maximum(glatt(.05, -.45, n[:, 1]) * glatt(.52, .58, q[:, 1]) * glatt(.86, .74, q[:, 1]) * (np.abs(q[:, 0]) < .27), glatt(.10, .45, n[:, 2]) * glatt(.62, .70, q[:, 1]) * glatt(.98, .86, q[:, 1]) * glatt(.30, .40, q[:, 2]))   # unten am Bauch und vorn an der Brust hängt die Wolle länger
nah = N['nah']; L0 = locken(K, nah['p'], nah['n'], nah['uv'], (nah['j'], nah['w']), nah['tri'], 60 if A else 600, lambda p, n, l: (1.6 if A else .55) * amschwanz(p, .004) * (l > .02), breite=(.013, .024) if A else (.015, .030), lang=1.25 if A else lambda p, n, l: 1.5 + .75 * franse(p, n))
# Schopf zwischen den Ohren, weicher Flaum am Rand der Ohrmuschel
W_ = (nah['j'], nah['w']); ohr_ = lambda ar, k, p: ar.get(k, np.zeros(len(p), F32)); zuf = lambda r, p, a: (r.random((len(p), 3)).astype(F32) - .5) * a
def schopfstelle(p, n, ar):
    if A: q = p - HK; return glatt(.070, .096, q[:, 1]) * glatt(.086, .064, np.abs(q[:, 0])) * glatt(-.060, -.020, q[:, 2]) * (.30 + 1.10 * glatt(.03, .09, q[:, 2])) * (n[:, 1] > -.15) * (1 - np.clip(ohr_(ar, 'ohr', p) * 2, 0, 1))   # ganzer Scheitel, vorn dichter
    q = lm(p); return glatt(1.700, 1.712, q[:, 1]) * glatt(.040, .028, np.abs(q[:, 0])) * glatt(.575, .590, q[:, 2]) * glatt(.690, .665, q[:, 2]) * (n[:, 1] > .3) * (1 - np.clip(ohr_(ar, 'ohr', p) * 1.5, 0, 1))
schopf = haare(K, nah['p'], nah['n'], nah['uv'], W_, nah['tri'], schopfstelle, lambda p, n, r: np.stack([p[:, 0] * (13 if A else 11), np.full(len(p), .16 if A else .34, F32), np.where(p[:, 2] > HK[2] + .055, .62, np.where(p[:, 2] > HK[2] - .01, .85, -.35)).astype(F32) if A else np.full(len(p), .80, F32)], 1) + zuf(r, p, .75 if A else .8), lambda p, r: (.030 + .036 * r.random(len(p)) ** 1.2) if A else (.048 + .040 * r.random(len(p))), .0170 if A else .021, 280 if A else 125, 7, .62 if A else .34, 3, spalte=(0, 3), auf=.005)
def ohrrand(p, n, ar): i = ohr_(ar, 'innen', p); q = lm(p); return glatt(.02, .10, i) * glatt(.55, .30, i) * glatt(1.725, 1.745, q[:, 1]) * (n[:, 2] > -.2)
flaum = haare(K, nah['p'], nah['n'], nah['uv'], W_, nah['tri'], ohrrand, lambda p, n, r: n * .34 + vek(0, .95, .12) + zuf(r, p, .7), lambda p, r: (.016 + .024 * r.random(len(p)) ** 1.5) if A else .012 + .016 * r.random(len(p)) ** 1.5, .0095, 120 if A else 150, 11, .10, 2, spalte=(3, 4), farbe=lambda p, ar: (lm(p)[:, 1] > 1.72) & (ohr_(ar, 'innen', p) < .05), licht=(0, .6, .6))
extra = []
if not A: # weiches Schwanzende statt einer Schnittkante
    ende = lambda p, n, ar: (K.schwanz.dist(p) < .006) * (p[:, 2] < -.60) * glatt(.935, .835, p[:, 1])
    extra = [haare(K, nah['p'], nah['n'], nah['uv'], W_, nah['tri'], ende, lambda p, n, r: n * .30 + vek(0, -.95, .02) + zuf(r, p, .45), lambda p, r: .050 + .055 * r.random(len(p)) ** 1.3, .0170, 80, 23, .22, 3, spalte=(0, 3))]
if A: # lange, ungleiche Wolle an den Backen und unter dem Kinn
    def backen(p, n, ar): q = np.abs(p - HK) * vek(1, 0, 0) + (p - HK) * vek(0, 1, 1); return glatt(.034, .052, q[:, 0] - .30 * np.minimum(q[:, 1] + .02, 0)) * glatt(.045, .015, q[:, 1]) * glatt(-.135, -.100, q[:, 1]) * glatt(-.055, -.030, q[:, 2]) * glatt(.075, .055, q[:, 2])
    extra = [haare(K, nah['p'], nah['n'], nah['uv'], W_, nah['tri'], backen, lambda p, n, r: n * .55 + vek(0, -.70, -.10) + zuf(r, p, .7), lambda p, r: .022 + .024 * r.random(len(p)) ** 1.2, .0130, 200, 19, .22, 2, spalte=(0, 3), auf=.010)]
N['locken'] = zusammen(L0, schopf, flaum, *extra)
# ---------- Zubehör ----------
rot = (.62, .10, .13); lin = lambda h: tuple(float(x) ** 2.2 for x in hex3(h))   # Eckenfarben ohne Bandanteil sind linear
def ring(c, rx, ry, nick, n=14): # Kreis um eine Achse in der Seitenansicht
    a = np.linspace(0, 2 * math.pi, n, endpoint=False); s, co = math.sin(math.radians(nick)), math.cos(math.radians(nick)); return [(c[0] + rx * math.cos(t), c[1] + ry * math.sin(t) * co, c[2] + ry * math.sin(t) * s) for t in a]
GARN = {k: lin(v) for k, v in dict(d='#3d2b20', r='#9c2b2e', o='#7b5a3f', g='#c8b48f', w='#e0d6c0', t='#54402f', m='#9c2b2e').items()}   # Andenband: Rauten zwischen zwei Zackenstreifen, je Feld zwei Farben und die Richtung der Schräge
MUSTER = ['dd/ dd/ dd/ dd/ dd/ dd/ dd/ dd/', 'og\\ go/ og\\ go/ og\\ go/ og\\ go/', 'rr/ rw/ wr\\ rr/ mm/ mt/ tm\\ mm/', 'rr/ rw\\ wr/ rr/ mm/ mt\\ tm/ mm/', 'og/ go\\ og/ go\\ og/ go\\ og/ go\\', 'dd/ dd/ dd/ dd/ dd/ dd/ dd/ dd/']; MUSTER = [z.split() for z in MUSTER]
web = lambda a, k, L: (GARN[MUSTER[k][a % 8][0]], GARN[MUSTER[k][a % 8][1]], MUSTER[k][a % 8][2])
kp = gesicht if A else (lambda q: q); hp = ab if A else (lambda q: q); kps = lambda l: [kp(q) for q in l]
STAHL = (.22, .22, .21); HOCH = lambda l: .0032 + .62 * np.minimum(l, .024)   # das Band drückt das Fell etwas ein und liegt darauf
def reif(c, achse, R, r, n=10, k=3): # kleiner Metallring
    a = norm(vek(*achse)); u = norm(np.cross(a, vek(.3, .9, .2))); v = np.cross(a, u); V, Nn, I = [], [], []
    for i in range(n):
        t = 2 * math.pi * i / n; o = u * math.cos(t) + v * math.sin(t)
        for j in range(k): w = 2 * math.pi * j / k; q = o * math.cos(w) + a * math.sin(w); V.append(np.array(c, F32) + o * R + q * r); Nn.append(q); e, f = i * k + j, i * k + (j + 1) % k; g, h = ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k; I += [(e, g, f), (f, g, h)]
    V = np.array(V, F32); ix, wt = gewichte(K, np.tile(np.array(c, F32), (len(V), 1)), namen); return dict(p=V, n=np.array(Nn, F32), uv=np.zeros((len(V), 2), F32), tri=np.array(I, int), j=ix, w=wt, c=np.array([(*STAHL, 0)] * len(V), F32))
WAHL = (.5, .1, .1); HGARN = dict(b=lin('#5a4030'), w=lin('#dccfb5'), r=WAHL)   # r: Feld in der gewählten Bandfarbe
HMUSTER = [z.split() for z in ('bb/ bb/ bb/ bb/', 'wr/ rw\\ wb/ bw\\', 'wr\\ rw/ wb\\ bw/', 'bb/ bb/ bb/ bb/')]   # Rauten, abwechselnd bunt und naturbraun, zwischen zwei braunen Kanten
def bunt(s): i = np.abs(s['c'][:, :3] - vek(*WAHL)).max(1) < 1e-4; s['c'][i, 3] = 1; return s
band = lambda weg, zu, fein, straff=14: bunt(riemen(K, kps(weg), .0205, rot, namen, zu=zu, fein=fein, abstand=HOCH, dick=.0030, flach=.35, straff=straff, gewebe=True, band=0, reihen=(4, lambda a, k, L: (HGARN[HMUSTER[k][a % 4][0]], HGARN[HMUSTER[k][a % 4][1]], HMUSTER[k][a % 4][2]))))
RI = (.0560, 1.600, .662); SE = (.0420, 1.606, .776)   # Ring hinter dem Kiefer, Kreuzung am Nasenriemen
nasenriemen = band(ring((0, 1.628, .782), .055, .064, 13, 8), True, 4, 5); spiegeln = lambda l: l + [(-x, y, z) for x, y, z in l[::-1] if abs(x) > 1e-6]
backen = [band([(x * v, y, z) for x, y, z in (SE, (.0500, 1.602, .720), RI)], False, 5) for v in (1, -1)]
genick = band(spiegeln([RI, (.0660, 1.630, .615), (.0600, 1.680, .570), (.0300, 1.712, .548), (0, 1.720, .543)]), False, 4)
kehle = band(spiegeln([RI, (.0420, 1.566, .690), (.0180, 1.552, .728), (0, 1.550, .745)]), False, 3)
an = lambda q: (lambda x: x + K.gradient(x[None])[0] * (float(HOCH(K.eigen(x[None])[0])[0]) + .002 - float(K.feld(x[None])[0])))(vek(*kp(q))); unten = nasenriemen['p'][np.argmin(nasenriemen['p'][:, 1])]; KINN = vek(0, float(unten[1]) - .0125, float(unten[2]))
ringe = [reif(an((x[0] * v, *x[1:])), K.gradient(an((x[0] * v, *x[1:]))[None])[0], .0125, .0017) for x in (RI, SE) for v in (1, -1)] + [reif(KINN, (1, 0, 0), .0135, .0018)]
N['zub_halfter'] = zusammen(nasenriemen, *backen, genick, kehle, *ringe)
def quaste(o, richt, laenge, n, seed, haupt, b=None, dicht=.20, halt=.0045):
    """Wollquaste: Knoten und darunter ein Bündel dicker Fäden in einem Hauptton mit einzelnen bunten"""
    r = np.random.default_rng(seed); V, Nn, C, I, U = [], [], [], [], []; bunt = [lin(h) for h in ('#a3283a', '#b9602f', '#cf9f45', '#46704f', '#90366a', '#3a5587')]; o = np.array(o, F32); a = norm(vek(*richt)); u = norm(np.cross(a, vek(.3, .1, .9))); v = np.cross(a, u)
    for i in range(4): # Knoten
        for j in range(6): t = 2 * math.pi * j / 6; w = math.pi * (i + .15) / 3.3; q = (u * math.cos(t) + v * math.sin(t)) * math.sin(w) - a * math.cos(w); V.append(o + q * halt * 1.45); Nn.append(q); C.append((*[min(1, x * .85) for x in bunt[haupt]], 0)); U.append((0, 0))
    for i in range(3):
        for j in range(6): e, f, g, h = i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + j, i * 6 + 6 + (j + 1) % 6; I += [(e, g, f), (f, g, h)]
    for i in range(n):
        t = 2 * math.pi * (i * .382 % 1); weit = math.sqrt((i + .5) / n); q0 = u * math.cos(t) + v * math.sin(t); c = np.array(bunt[haupt if r.random() < .7 else r.integers(6)]) * (.80 + .30 * r.random()); d = norm(a + q0 * dicht * weit + (r.random(3) - .5) * .06); p_ = o + q0 * halt * weit + a * halt * .9; s = norm(np.cross(d, q0)); w = halt * .40; base = len(V); la = laenge * (.82 + .24 * r.random())
        for k in range(4):
            for e in (-1, 1): V.append(p_ + s * e * w * (1.0, 1.12, 1.05, .55)[k]); Nn.append(norm(q0 + s * e * .55)); C.append((*np.clip(c * (.55, .82, 1., 1.06)[k], 0, 1), 0)); U.append((.01 + k * la / 3, .01 + e * w))
            p_ = p_ + d * la / 3; d = norm(d + vek(0, -.30, 0))
        for k in range(3): z = base + k * 2; I += [(z, z + 1, z + 2), (z + 1, z + 3, z + 2)]
    V = np.array(V, F32)
    if b is None: j, w = gewichte(K, np.tile(o, (len(V), 1)), namen)
    else: j = np.zeros((len(V), 4), np.uint8); j[:, 0] = namen.index(b); w = np.zeros((len(V), 4), F32); w[:, 0] = 1
    return dict(p=V, n=np.array(Nn, F32), uv=np.array(U, F32), tri=np.array(I, int), j=j, w=w, c=np.array(C, F32))
kragen = riemen(K, [hp(q) for q in ring((0, 1.275, .540), .12, .13, 66, 12)], .046, (.7, .1, .2), namen, fein=6, abstand=.026, dick=.004, band=0, reihen=(6, web), flach=.35, straff=6, gewebe=True); vornp = lambda x: kragen['p'][np.argmin(np.abs(kragen['p'][:, 0] - x) * 4 - kragen['p'][:, 2])]
N['zub_halsband'] = zusammen(kragen, *[quaste(vornp(x) + vek(0, -.018, .004), (x * 2, -1, .10), .062, 22, 21 + i, h, dicht=.16) for i, (x, h) in enumerate(((-.045, 2), (0, 0), (.045, 4)))])
ohr1, ohr2 = ((lambda s: (.0555 * s, 1.355, .476)), (lambda s: (.0600 * s, 1.392, .474))) if A else ((lambda s: (.0815 * s, 1.752, .600)), (lambda s: (.0925 * s, 1.795, .597)))
N['zub_quasten'] = zusammen(*[quaste(ohr1(s), (s * .28, -1, .05), .070, 22, 3 + s, 0, 'Ohr' + e) for s, e in ((1, 'L'), (-1, 'R'))], *[quaste(ohr2(s), (s * .30, -1, .06), .052, 20, 9 + s, 4, 'Ohr' + e + '2') for s, e in ((1, 'L'), (-1, 'R'))])

RUMPF_ = [namen.index(b) for b in ('Becken', 'Ruecken', 'Brust')]; LAUF_ = [namen.index(b + s) for s in 'LR' for b in ('Unterarm', 'Mittelhand', 'ZehenV', 'Unterschenkel', 'Mittelfuss', 'ZehenH')]
def laeufe(M):
    """Wolle an Bauch und Oberschenkel gab dem Lauf Anteile vom Rumpf mit, im schnellen Galopp zog das einzelne Kanten auf das Vierfache. Unter dem Bauch zählen am Lauf nur noch Beinknochen, darüber verteilt ein Ausgleich über Nachbarn den Zug auf mehr Kanten"""
    p_, n_ = M['p'], len(M['p']); W = np.zeros((n_, len(namen)), F32)
    for k in range(4): np.add.at(W, (np.arange(n_), M['j'][:, k]), M['w'][:, k])
    _, g = np.unique(np.round(p_.astype(np.float64) * 2e4).astype(np.int64), axis=0, return_inverse=True); g = g.ravel(); c = np.bincount(g).astype(F32)[:, None]; V = np.zeros((g.max() + 1, len(namen)), F32); np.add.at(V, g, W); V /= c; P_ = np.zeros((len(V), 3), F32); np.add.at(P_, g, p_); P_ /= c; y = lm(P_)[:, 1]
    e = np.unique(np.sort(np.concatenate([g[M['tri'][:, [0, 1]]], g[M['tri'][:, [1, 2]]], g[M['tri'][:, [2, 0]]]]), 1), axis=0); e = e[e[:, 0] != e[:, 1]]; za = np.maximum(np.bincount(e.ravel(), minlength=len(V)), 1).astype(F32)[:, None]
    zone = (glatt(.36, .44, y) * glatt(.86, .74, y) * (V[:, LAUF_].sum(1) > .02))[:, None]
    for _ in range(LAUFRUNDEN): S_ = np.zeros_like(V); np.add.at(S_, e[:, 0], V[e[:, 1]]); np.add.at(S_, e[:, 1], V[e[:, 0]]); V = V * (1 - .5 * zone) + S_ / za * .5 * zone
    ab_ = (glatt(.64, .54, y) if A else glatt(.55, .47, y)) * (V[:, LAUF_].sum(1) > .30); V[:, RUMPF_] *= (1 - ab_)[:, None]
    W = V[g] / np.maximum(V[g].sum(1, keepdims=True), 1e-9); i4 = np.argsort(-W, 1, kind='stable')[:, :4]; w4 = np.take_along_axis(W, i4, 1); w4[w4 < .02] = 0; w4 /= w4.sum(1, keepdims=True); M['j'], M['w'] = i4.astype(np.uint8), w4.astype(F32)
LAUFRUNDEN = 10 if A else 6
for k_ in ('nah', 'mittel', 'fern'): laeufe(N[k_])
from mathutils.kdtree import KDTree
for k_ in ('fell_w', 'fell_k'): # das Fell folgt genau der Haut darunter
    b_ = KDTree(len(nah['p'])); [b_.insert(x, i) for i, x in enumerate(nah['p'].tolist())]; b_.balance(); nb = np.array([b_.find(x)[1] for x in N[k_]['p'].tolist()]); N[k_]['j'], N[k_]['w'] = nah['j'][nb], nah['w'][nb]
GANG['hals'] = dict(Grasen=dict(winkel=[72, 44, 20, 6, 0, -50], maul=.015, brust=12 if A else 9, tief=.10 if A else .07, kauen=True), Schnuppern=dict(winkel=[38, 22, 10, 0, -6, -36], maul=.50 if A else .62, brust=2), senken=dict(winkel=[44, 20, 4, -6, -10, -42]), umsehen=95)
GANG['posen'] = dict(Liegen=dict(tief=[.452, .448] if A else [.560, .556], vorn=[6, 14, -76, 86, 96], hinten=[0, -24, 34, -80, -78], spreiz=[3, 5], hals=[-3, -2, 0, 0, 2, 3], dauer=2.6))
GANG['ketten'] = [dict(knochen=['Schwanz1', 'Schwanz2', 'Schwanz3'], schwing=dict(winkel=[2, 5, 0], takt=.23, welle=.6), weich=.5, zucken=dict(winkel=[4, 26, 0], alle=9, dauer=.5), ruhe=[[-34, 0, 0], [-22, 0, 0], [-10, 0, 0]] if A else [[-10, 0, 0], [-8, 0, 0], [-4, 0, 0]], bei=dict(Galopp=[[2, 0, 0], [2, 0, 0], [0, 0, 0]] if A else [[14, 0, 0], [8, 0, 0], [0, 0, 0]], Trab=[[-14, 0, 0], [-9, 0, 0], [-4, 0, 0]] if A else [[2, 0, 0], [0, 0, 0], [0, 0, 0]]))] + [
    dict(knochen=['Ohr' + e, 'Ohr' + e + '2'], schwing=dict(winkel=[2, 5 * s, 2], takt=.11, welle=.3), zucken=dict(winkel=[10, 34 * s, 8 * s], alle=5, dauer=.32), bei=dict(Galopp=[[-38, 0, 0], [-12, 0, 0]], Trab=[[-10, 0, 0], [-4, 0, 0]], Grasen=[[-14, 14 * s, -10 * s], [0, 0, 0]])) for e, s in (('L', 1), ('R', -1))]
GANG['musse'] = dict(Stehen=5, Umsehen=3, Grasen=5, Schnuppern=1)
glb(f'{ZIEL}/{ART}.glb', N, KN)
plan = dict(art=ART, name='Alpaka' if A else 'Lama', glb=f'{ART}.glb', masse=MASSE, stufen=[len(N[k]['tri']) for k in ('nah', 'mittel', 'fern')], varianten=var, texturen=dict(normal=f'{ART}-normal.webp', orm=f'{ART}-orm.webp', locken=f'{ART}-locken.webp'), halb=True, fell=dict(laenge=LAENGE, dichte=13 if A else 10, schichten=[5, 6 if A else 7], schwer=.12 if A else .3, wolle=.85 if A else .7, **(dict(kraus=1, zotten=1000) if A else dict(zotten=650)), fein=1), rauh=.95,
    gang=GANG, gaenge={k: dict(dauer=round(1 / g['takt'], 2), v=g['v']) for k, g in GANG['gaenge'].items()}, anker=dict(halfter=dict(knochen='Kiefer', versatz=[round(float(x), 4) for x in KINN - vek(0, .0135, 0) - vek(*[k[2] for k in KN if k[0] == 'Kiefer'][0])]), halsband=dict(knochen='Hals3', versatz=[0, .03, .10] if A else [0, .04, .12]), sattel=dict(knochen='Ruecken', versatz=[0, .15, 0] if A else [0, .19, 0])), zubehoer=dict(halfter='Halfter', halsband='Gewebtes Halsband', quasten='Ohrquasten'), quellen=['Eigene Modellierung und Bemalung (scripts/blender/tiere_lama.py), keine fremden Dateien'])
plan['kopf'] = dict(auge=[round(AUGE['p'][0] + .6 * AUGE['r'], 4), AUGE['p'][1], AUGE['p'][2]], maul=[0] + [round(float(x), 4) for x in N['nah']['p'][int(np.argmax(N['nah']['p'][:, 2]))][1:]])   # Orte am Kopf für die Fellzeichnungen
open(f'{ZIEL}/{ART}.json', 'w', encoding='utf8').write(json.dumps(plan, ensure_ascii=False, separators=(',', ':')))
if (A or not SCHNELL) and 'probe' not in arg:
    for f in sorted(os.listdir(ZIEL), key=lambda f: f.endswith('.json')):
        if f.endswith(('.webp', '.glb', '.json')): shutil.copyfile(f'{ZIEL}/{f}', f'{FERTIG}/{f}')
sag('fertig')
