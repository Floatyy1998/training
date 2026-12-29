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

AUGE = dict(p=(.0478, 1.6750, .7275), r=.0240, blick=(.87, .01, .49), knochen='Kopf', lid=(24, 26), spalt=(47, 12, 22, 10), wimpern=(.95, .8)) # das obere Lid deckt etwa ein Drittel des Auges und trägt lange Wimpern; größer, weiter offen und weiter vorstehend wirkt es wie eine Glaskugel
if A: # Alpaka: vom Lama abgeleitet, aber kürzere Beine und kürzerer Hals; der Kopf ist eigens gebaut
    HK = vek(0, 1.243, .468); AUGE_LAMA = AUGE   # Kopfgelenk
    def gesicht(p): return (p[0] * .80, float(HK[1]) + (p[1] - 1.632) * .80, float(HK[2]) + (p[2] - .585) * .70)   # Punkt am Lamakopf -> Alpakakopf
    def ab(p): x, y, z = p; return (x * .80, y * .78 if y < .98 else .7644 + (y - .98) * .735, z * .80)
    AUGE = dict(AUGE_LAMA, p=gesicht(AUGE_LAMA['p']), r=.0236, blick=(.80, .01, .60))
    def verkleinert(t, dick=1., woll=1., weich=.5):
        """ein Teil des Lamas auf Alpakagröße bringen: Lage, Dicke und Wolle getrennt"""
        if isinstance(t, Rohr): t.P = np.array([ab(q) for q in t.P], F32); t.hang = t.hang * weich; t.R = t.R * .80 * dick; t.L = np.maximum(t.L * .80 * woll, 0); t.lo = (t.P - t.R[:, None] * np.maximum(1, t.S)[:, None]).min(0); t.hi = (t.P + t.R[:, None] * np.maximum(1, t.S)[:, None]).max(0)
        else: t.hang = t.hang * weich; t.c = np.array(ab(t.c), F32); t.r = t.r * .80 * dick; t.l = t.l * .80 * woll; e = np.sqrt((t.M ** 2) @ (t.r ** 2)); t.lo = t.c - e; t.hi = t.c + e
        return t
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

FEIN = 9 if A else 6   # Stützstellen je Abschnitt: dicke Rohre mit wenigen Stellen bekommen sonst sichtbare Ringe
def furchen(p):
    """Wo sich die Wolle teilt, 0 bis 1: handbreite Büschel, die nach unten laufen, an Kruppe und Schenkeln am deutlichsten, dazu ein krummer Scheitel über dem Rücken"""
    m = (.25 + .75 * glatt(.0, -.28, p[:, 2])) * glatt(.42, .58, p[:, 1]) * glatt(1.12, 1.02, p[:, 1]); lang = p * vek(1, .26, 1)
    grob_ = np.exp(-((fbm(lang, 10, 61, 2) - .5) / .11) ** 2); quer = np.exp(-((fbm(p * vek(1, .75, 1), 5, 67, 2) - .5) / .09) ** 2)
    scheitel = np.exp(-((p[:, 0] + (fbm(p, 6, 71, 2) - .5) * .05) / .016) ** 2) * glatt(.96, 1.02, p[:, 1]) * glatt(-.56, -.48, p[:, 2]) * glatt(.30, .18, p[:, 2])
    return m, grob_, quer, scheitel
def zotteln(p): m, g, q, s = furchen(p); return m * ((fbm(p * vek(1, .36, 1), 15, 63, 2) - .5) * .016 - .0050 * g - .0018 * q) - .0055 * s
def koerper_lama():
    w = .056 if A else .072; K = Koerper((lambda p, l: ((fbm(p, 13, 3, 2) - .5) * .014 + (fbm(p, 34, 9, 2) - .5) * .006) * np.clip((l - .014) / .034, 0, 1.3)) if A else (lambda p, l: ((fbm(p, 13, 3, 2) - .5) * .014 + (fbm(p, 34, 9, 2) - .5) * .006 + zotteln(p)) * np.clip((l - .014) / .034, 0, 1.3))); d = K.dazu
    # Rumpf: gerader Rücken, tiefe Brust, leicht hochgezogener Bauch
    d(Rohr([pt((0, .940, -.495), .104, 'Becken', w, .96), pt((0, .915, -.42), .190, 'Becken', w, .95), pt((0, .884, -.26), .232, {'Becken': .6, 'Ruecken': .4}, w, .95), pt((0, .856, -.06), .258, {'Ruecken': 1}, w, .96), pt((0, .842, .12), .268, {'Ruecken': .35, 'Brust': .65}, w, .91), pt((0, .854, .27), .249, 'Brust', w, .79), pt((0, .885, .39), .192, 'Brust', w, .78), pt((0, .912, .470), .112, 'Brust', w, .82)], k=.05, strich=-1, hang=.62, fein=FEIN))
    # Hals: setzt tief an, geht rasch in die Senkrechte
    d(Rohr([pt((0, .945, .29), .168, 'Brust', w, .72), pt((0, 1.03, .395), .142, {'Brust': .4, 'Hals1': .6}, .050, .74), pt((0, 1.13, .478), .118, {'Hals1': .5, 'Hals2': .5}, .047, .80), pt((0, 1.25, .533), .101, {'Hals2': .5, 'Hals3': .5}, .044, .86), pt((0, 1.385, .560), .091, {'Hals3': .5, 'Hals4': .5}, .041, .90), pt((0, 1.505, .571), .083, {'Hals4': .5, 'Hals5': .5}, .036, .92), pt((0, 1.60, .582), .074, {'Hals5': .6, 'Kopf': .4}, .028, .92), pt((0, 1.650, .592), .062, 'Kopf', .018, .95)], k=.06, strich=-1, hang=.5, fein=FEIN))
    K.vorn = len(K.teile)
    (kopf_alpaka if A else kopf_lama)(K.dazu)
    K.stelle = len(K.teile)
    # Vorderbein
    d(Ei((.085, .930, .285), (.060, .185, .095), {'SchulterL': .75, 'Brust': .25}, k=.06, nick=-22, l=w, strich=(0, -1, -.3)), 1)
    d(Rohr([pt((.098, .860, .365), .088, {'SchulterL': .5, 'OberarmL': .5}, w, .70), pt((.114, .775, .345), .082, 'OberarmL', w, .74), pt((.119, .700, .295), .071, {'OberarmL': .4, 'UnterarmL': .6}, .054, .78), pt((.118, .610, .286), .054, 'UnterarmL', .050, .84), pt((.116, .520, .289), .0400, 'UnterarmL', .043, .9), pt((.114, .450, .292), .0350, 'UnterarmL', .032 if not A else .016, .95), pt((.114, .405, .294), .0332, {'UnterarmL': .5, 'MittelhandL': .5}, .019 if not A else .010, .95), pt((.114, .360, .290), .0290, 'MittelhandL', .0115 if not A else .006, .95), pt((.114, .270, .287), .0218, 'MittelhandL', .0095 if not A else .004), pt((.114, .180, .285), .0222, 'MittelhandL', .0095 if not A else .005), pt((.114, .118, .288), .0305, {'MittelhandL': .45, 'ZehenVL': .55}, .0085 if not A else .006), pt((.114, .080, .306), .0300, 'ZehenVL', .0065 if not A else .005), pt((.114, .050, .330), .0290, 'ZehenVL', .004)], k=.03, strich=1, hang=.8), 1)
    fuss(d, .114, .296, 'ZehenVL', 1.)
    # Hinterbein: kräftiger Schenkel, Ferse deutlich nach hinten
    if A:
        d(Ei((.082, .880, -.335), (.070, .185, .140), {'OberschenkelL': .7, 'Becken': .3}, k=.06, nick=14, l=w, strich=(0, -1, -.35)), 1)
        d(Rohr([pt((.096, .870, -.330), .125, 'OberschenkelL', w, .56), pt((.116, .765, -.300), .108, 'OberschenkelL', w, .60), pt((.121, .680, -.300), .082, {'OberschenkelL': .4, 'UnterschenkelL': .6}, .056, .68), pt((.119, .600, -.350), .060, 'UnterschenkelL', .051, .72), pt((.116, .525, -.405), .0445, 'UnterschenkelL', .042, .78), pt((.114, .465, -.447), .0375, {'UnterschenkelL': .5, 'MittelfussL': .5}, .027 if not A else .015, .85), pt((.114, .410, -.449), .0310, 'MittelfussL', .014 if not A else .009, .92), pt((.114, .300, -.440), .0232, 'MittelfussL', .0095 if not A else .004), pt((.114, .190, -.428), .0225, 'MittelfussL', .0095 if not A else .005), pt((.114, .118, -.420), .0300, {'MittelfussL': .45, 'ZehenHL': .55}, .0085 if not A else .006), pt((.114, .080, -.402), .0290, 'ZehenHL', .0065 if not A else .005), pt((.114, .050, -.379), .0275, 'ZehenHL', .004)], k=.03, strich=1, hang=.8), 1)
        d(Rohr([pt((.114, .560, -.422), .0145, 'UnterschenkelL', .036 if not A else .012), pt((.114, .490, -.471), .0195, {'UnterschenkelL': .4, 'MittelfussL': .6}, .022 if not A else .007), pt((.114, .440, -.463), .0175, 'MittelfussL', .012 if not A else .005)], k=.028, hang=.8), 1)   # Achillessehne und Ferse
        fuss(d, .114, -.412, 'ZehenHL', .94)
    else: # Lama: die Schenkelwolle läuft breit an und wird bis zum Sprunggelenk stetig schmaler
        d(Ei((.096, .880, -.340), (.092, .195, .150), {'OberschenkelL': .7, 'Becken': .3}, k=.06, nick=14, l=w, strich=(0, -1, -.35)), 1)
        d(Rohr([pt((.108, .870, -.335), .134, 'OberschenkelL', w, .66), pt((.124, .770, -.312), .124, 'OberschenkelL', w, .70), pt((.133, .690, -.315), .104, {'OberschenkelL': .4, 'UnterschenkelL': .6}, .066, .74), pt((.134, .615, -.352), .082, 'UnterschenkelL', .060, .78), pt((.133, .545, -.398), .0620, 'UnterschenkelL', .052, .82), pt((.131, .480, -.440), .0460, {'UnterschenkelL': .55, 'MittelfussL': .45}, .040, .86), pt((.130, .420, -.449), .0345, 'MittelfussL', .024, .92), pt((.130, .360, -.445), .0275, 'MittelfussL', .0145, .96), pt((.130, .300, -.440), .0240, 'MittelfussL', .0105), pt((.130, .190, -.428), .0228, 'MittelfussL', .0095), pt((.130, .118, -.420), .0300, {'MittelfussL': .45, 'ZehenHL': .55}, .0085), pt((.130, .080, -.402), .0290, 'ZehenHL', .0065), pt((.130, .050, -.379), .0275, 'ZehenHL', .004)], k=.03, strich=1, hang=.8, fein=6), 1)
        d(Rohr([pt((.131, .565, -.432), .0180, 'UnterschenkelL', .046), pt((.130, .490, -.474), .0205, {'UnterschenkelL': .4, 'MittelfussL': .6}, .030), pt((.130, .435, -.466), .0180, 'MittelfussL', .017)], k=.028, hang=.8), 1)   # Achillessehne und Ferse
        fuss(d, .130, -.412, 'ZehenHL', .94)
    if A: d(Rohr([pt((0, .975, -.545), .040, 'Becken', .040), pt((0, .962, -.622), .038, {'Schwanz1': .7, 'Becken': .3}, .042), pt((0, .908, -.668), .035, {'Schwanz1': .3, 'Schwanz2': .7}, .044), pt((0, .842, -.680), .028, {'Schwanz2': .5, 'Schwanz3': .5}, .044), pt((0, .785, -.676), .010, 'Schwanz3', .038)], k=.030, strich=1, hang=.35)); K.schwanz = K.teile[-1]; return K
    # Schwanz: wächst aus der Kruppe, steht kaum ab und hängt 22 cm weich herunter. Steiler oder höher sieht er von hinten wie ein zweiter Kopf aus
    d(Rohr([pt((0, .990, -.500), .060, 'Becken', w), pt((0, .992, -.590), .044, {'Schwanz1': .7, 'Becken': .3}, .054), pt((0, .966, -.650), .037, {'Schwanz1': .4, 'Schwanz2': .6}, .050), pt((0, .908, -.688), .031, {'Schwanz2': .7, 'Schwanz3': .3}, .050), pt((0, .842, -.697), .021, 'Schwanz3', .044), pt((0, .800, -.692), .011, 'Schwanz3', .030), pt((0, .772, -.689), .004, 'Schwanz3', .016)], k=.040, strich=1, hang=.45)); K.schwanz = K.teile[-1]
    return K
def kopf_lama(d):
    # Maße von Profil- und Frontfotos abgenommen: am Auge 18 cm hoch, am Maul 10 cm, 30 cm lang; oben schmaler Nasenrücken, unten kräftiger Kiefer
    d(Ei((0, 1.681, .640), (.062, .060, .080), {'Kopf': 1}, k=.03, l=.018, nick=10, strich=(0, -.2, -1)))                         # Schädel
    d(Rohr([pt((0, 1.685, .655), .058, 'Kopf', .014, 1.05), pt((0, 1.676, .700), .0525, 'Kopf', .008, 1.10), pt((0, 1.665, .742), .0445, 'Kopf', .005, 1.04), pt((0, 1.657, .782), .0375, 'Kopf', .004, .92), pt((0, 1.650, .820), .0320, 'Kopf', .003, .90), pt((0, 1.643, .850), .0270, 'Kopf', .0025, 1.02)], k=.028, strich=-1, hang=.1, fein=9))   # Nasenrücken
    d(Rohr([pt((0, 1.606, .640), .052, {'Kopf': .5, 'Kiefer': .5}, .014, 1.20), pt((0, 1.605, .695), .0465, {'Kopf': .3, 'Kiefer': .7}, .009, 1.12), pt((0, 1.602, .740), .0390, 'Kiefer', .006, 1.02), pt((0, 1.600, .785), .0325, 'Kiefer', .004, 1.02), pt((0, 1.598, .822), .0290, 'Kiefer', .003, 1.08), pt((0, 1.592, .842), .0240, 'Kiefer', .0025, 1.20)], k=.028, strich=-1, hang=.2, fein=9))   # Kiefer
    d(Ei((.044, 1.622, .668), (.027, .046, .048), {'Kopf': .7, 'Kiefer': .3}, k=.034, l=.011, strich=(0, -.4, -1)), 1)             # Wange
    d(Ei((.0360, 1.640, .748), (.021, .030, .042), {'Kopf': 1}, k=.036, l=.005, strich=(0, -.2, -1)), 1)                          # weicher Übergang unter dem Auge
    d(Ei((.0135, 1.6120, .8595), (.0185, .0265, .0225), {'Kopf': 1}, k=.018, l=.0025, art='lippe', nick=-10), 1)                  # dicke, geteilte Oberlippe
    d(Ei((0, 1.5800, .8490), (.0240, .0140, .0225), {'Kiefer': 1}, k=.012, l=.0025, art='lippe'))                                  # Unterlippe und Kinn
    d(Ei((.0170, 1.6440, .8600), (.0125, .0125, .0165), {'Kopf': 1}, k=.014, l=.002, art='nuester'), 1)                            # Nüsternrand
    d(Rohr([pt((.0070, 1.6310, .8850), .0022, None), pt((.0130, 1.6362, .8825), .0036, None), pt((.0190, 1.6400, .8770), .0042, None), pt((.0245, 1.6420, .8700), .0026, None)], k=.004, minus=True, art='loch'), 1)
    d(Rohr([pt((0, 1.6300, .8890), .0024, None), pt((0, 1.6170, .8865), .0036, None), pt((0, 1.5955, .8830), .0050, None)], k=.005, minus=True, art='spalt'))   # Spalt in der Oberlippe
    d(Rohr([pt((0, 1.5895, .8800), .0024, None), pt((.0160, 1.5885, .8740), .0026, None), pt((.0300, 1.5910, .8540), .0025, None), pt((.0355, 1.5965, .8300), .0022, None), pt((.0365, 1.6030, .8060), .0014, None)], k=.004, minus=True, art='spalt'), 1)   # Mundlinie, hinten leicht hochgezogen
    a, aus = AUGE['p'], AUGE['blick']; gier = math.degrees(math.atan2(aus[0], aus[2]))
    d(Ei((a[0] - .010, a[1] + .012, a[2] - .008), (.031, .025, .044), {'Kopf': 1}, k=.036, l=.004, art='haut', gier=24, strich=(0, -.3, -1)), 1)      # Augenbogen
    d(Ei((a[0] - .0018, a[1] + .0012, a[2] - .001), (.0276, .0262, .0300), {'Kopf': 1}, k=.030, l=.003, art='lid', strich=(0, -.3, -1)), 1)                                # Lider
    # Bananenohren: breite, weiche Muschel, Spitze nach innen gebogen
    d(Rohr([pt((.044, 1.706, .616), .0265, 'Kopf', .012, .72), pt((.0550, 1.750, .607), .0300, 'OhrL', .008, .46), pt((.0635, 1.792, .602), .0310, {'OhrL': .5, 'OhrL2': .5}, .007, .38), pt((.0655, 1.828, .601), .0275, 'OhrL2', .007, .38), pt((.0570, 1.858, .604), .0205, 'OhrL2', .007, .42), pt((.0400, 1.875, .609), .0110, 'OhrL2', .007, .55)], k=.016, quer=(.42, 0, .91), art='ohr', hang=0), 1)
    d(Rohr([pt((.0590, 1.742, .6215), .0150, None, 0, .55), pt((.0695, 1.788, .6150), .0225, None, 0, .46), pt((.0715, 1.826, .6135), .0200, None, 0, .46), pt((.0620, 1.854, .6140), .0125, None, 0, .5)], k=.006, minus=True, quer=(.42, 0, .91), art='innen'), 1)
def kopf_alpaka(d):
    """Gesicht des Lamas, kleiner und ein Drittel kürzer; dazu Schopf bis über die Stirn, Wollbacken, wollige Kehle und kleine speerförmige Ohren"""
    global AUGE; eigen, AUGE, teile = AUGE, AUGE_LAMA, []; kopf_lama(lambda t, s=0: teile.append((t, s))); AUGE = eigen
    for t, s in teile:
        if t.art in ('ohr', 'innen'): continue
        if isinstance(t, Rohr): t.P = np.array([gesicht(q) for q in t.P], F32); t.R = t.R * .80; e = (t.R * np.maximum(1, t.S))[:, None]; t.lo = (t.P - e).min(0); t.hi = (t.P + e).max(0)
        else: t.c = np.array(gesicht(t.c), F32); t.r = t.r * vek(.80, .80, .74); e = np.sqrt((t.M ** 2) @ (t.r ** 2)); t.lo = t.c - e; t.hi = t.c + e
        t.k = t.k * .80; d(t, s)
    q = lambda x, y, z: (x, float(HK[1]) + y, float(HK[2]) + z)
    d(Ei(q(0, .094, .024), (.077, .069, .074), {'Kopf': 1}, k=.036, l=.046, nick=12, strich=(0, -.10, 1), hang=.22))      # Schopf
    d(Ei(q(0, .098, .078), (.064, .043, .045), {'Kopf': 1}, k=.030, l=.042, nick=24, strich=(0, -.70, .80), hang=.40))    # fällt über die Stirn
    d(Ei(q(0, .044, -.020), (.072, .078, .064), {'Kopf': .7, 'Hals5': .3}, k=.048, l=.036, strich=(0, -.4, -1), hang=.3)) # Nacken
    d(Ei(q(.047, -.032, .020), (.053, .060, .053), {'Kopf': .7, 'Kiefer': .3}, k=.030, l=.044, strich=(.55, -.8, -.45), hang=.35), 1)   # Wollbacken
    d(Ei(q(0, -.058, .022), (.060, .048, .056), {'Kiefer': .4, 'Kopf': .3, 'Hals5': .3}, k=.042, l=.038, strich=(0, -1, -.1), hang=.4))  # Kehle
    d(Rohr([pt(q(.036, .070, .008), .0190, 'Kopf', .016, .72), pt(q(.0520, .112, .002), .0300, 'OhrL', .009, .48), pt(q(.0665, .152, -.002), .0290, {'OhrL': .5, 'OhrL2': .5}, .009, .40), pt(q(.0780, .190, -.001), .0195, 'OhrL2', .009, .44), pt(q(.0850, .218, .001), .0100, 'OhrL2', .009, .60), pt(q(.0890, .240, .003), .0032, 'OhrL2', .008, 1.)], k=.012, quer=(.72, 0, .70), art='ohr', hang=0), 1)
    d(Rohr([pt(q(.0615, .118, .0155), .0145, None, 0, .5), pt(q(.0755, .154, .0105), .0190, None, 0, .42), pt(q(.0855, .188, .0095), .0105, None, 0, .5)], k=.004, minus=True, quer=(.72, 0, .70), art='innen'), 1)
def koerper_alpaka():
    """Rumpf, Hals und Beine vom Lama, kürzer und viel wolliger: runder Wollkörper, dicker Hals, Wolle bis über die Fesseln"""
    K = koerper_lama(); T = K.teile; mitte = [t for t in T if any(b and ('Kopf' in b or 'Kiefer' in b or 'OhrL' in b or 'OhrR' in b or 'OhrL2' in b or 'OhrR2' in b) for b in t.B) and not any(b and 'Hals5' in b for b in t.B)]
    def dicht(t, fuell=.62, rest=.40, dick=1.): # Alpakawolle steht dicht wie ein Teppich: der größte Teil ist fester Wollkörper, nur die äußeren Zentimeter sind einzelne Locken
        verkleinert(t, dick, 1.75); W = t.L if isinstance(t, Rohr) else t.l
        if isinstance(t, Rohr): t.R = t.R + W * fuell; t.L = W * rest; e = (t.R * np.maximum(1, t.S))[:, None]; t.lo = (t.P - e).min(0); t.hi = (t.P + e).max(0)
        else: t.r = t.r + W * fuell; t.l = W * rest; e = np.sqrt((t.M ** 2) @ (t.r ** 2)); t.lo = t.c - e; t.hi = t.c + e
    for i, t in enumerate(T[:K.vorn]): dicht(t, dick=1.02); t.R = t.R * (1.06 - .16 * glatt(.90, 1.20, t.P[:, 1]) if i else 1.)
    for t in T[K.stelle:]:
        unten = isinstance(t, Rohr) and t.P[:, 1].max() < .08 or isinstance(t, Ei) and t.c[1] < .08; verkleinert(t, 1.06, 1.) if unten or t.minus else dicht(t, dick=1.06)
        if isinstance(t, Rohr) and not t.minus and len(t.P) > 20 and t.P[:, 1].min() < .1: t.L = np.maximum(t.L, .0215 * glatt(.075, .15, t.P[:, 1])); t.R = t.R + .012 * glatt(.10, .22, t.P[:, 1])
    K.beule = lambda p, l: ((fbm(p * vek(1, .55, 1), 8, 3, 2) - .5) * .012 + (fbm(p * vek(1, .40, 1), 40, 9, 2) - .5) * .0075) * np.clip((l - .010) / .018, 0, 1.2); return K   # dichte, gleichmäßige Wolle: keine Furchen, die werden zu Rissen und Ringen wie bei Blumenkohl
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
        Schritt=dict(ab=0, v=1.25, takt=1.10, stand=.62, senk=.30, versatz=[0, .13, .5, .63], hub=[.075, .055], beuge=[40, 14], rumpf=dict(hub=.009, nick=.7, roll=1.7, gier=1.7, ruecken=.5, mal=2, phase=.06), hals=3.4),
        Trab=dict(ab=2.4, v=3.1, takt=1.5, stand=.44, versatz=[0, .5, .5, 0], hub=[.07, .055], beuge=[38, 20], rumpf=dict(hub=.026, nick=.8, roll=.8, gier=1.4, ruecken=.8, mal=2, phase=.1), hals=2.2),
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
    K.teile = [t for t in K.teile if t.hi[1] > (1.10 if A else 1.40)]
    for t in K.teile: # nur der obere Hals
        if isinstance(t, Rohr) and t.lo[1] < 1.2: m_ = t.P[:, 1] > 1.36; a_ = int(np.argmax(m_)); t.t = t.t[a_:]; t.P = t.P[a_:]; t.R = t.R[a_:]; t.S = t.S[a_:]; t.L = t.L[a_:]; t.lo = (t.P - .16).min(0); t.hi = (t.P + .16).max(0)
    pts, tris, quads = netz(K, .0025); p_ = np.unique(quads); print('Ecken', len(pts)); o = objekt('form', pts, dreiecke(quads, tris)); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); mk = lambda n, c: (lambda m: (setattr(m, 'diffuse_color', (*c, 1)), m)[1])(bpy.data.materials.new(n)); o.data.materials.append(mk('fell', (.62, .56, .48)))
    for x in (1, -1): bpy.ops.mesh.primitive_uv_sphere_add(radius=AUGE['r'], location=(AUGE['p'][0] * x, *AUGE['p'][1:]), segments=48, ring_count=24); q = bpy.context.object; q.data.materials.append(mk('auge', (.02, .012, .01))); q.data.polygons.foreach_set('use_smooth', [True] * len(q.data.polygons))
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.show_specular_highlight = True; sc.render.resolution_x = 1100; sc.render.resolution_y = 1000; cd = bpy.data.cameras.new('k'); cd.lens = 85; k = bpy.data.objects.new('k', cd); sc.collection.objects.link(k); sc.camera = k
    for n, w, ziel, d in (('seite', 90, (0, 1.66, .70), 1.35), ('vorn', 8, (0, 1.68, .70), 1.5), ('schraeg', 48, (0, 1.67, .70), 1.35)):
        c = Vector(ziel); r_ = math.radians(w); k.location = c + Vector((math.sin(r_), .08, math.cos(r_))) * d; v = (c - k.location).normalized(); re = v.cross(Vector((0, 1, 0))).normalized(); u = re.cross(v); from mathutils import Matrix; k.rotation_euler = Matrix((re, u, -v)).transposed().to_euler(); sc.render.filepath = os.path.join(arg[arg.index('form') + 1], ART + '-form-' + n + '.png'); bpy.ops.render.render(write_still=True)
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
    w = np.abs(p) * vek(1, 0, 0) + p * vek(0, 1, 1) - vek(*AUGE['p']); d = np.linalg.norm(w, axis=1); r = AUGE['r']; ein = (glatt(2.3 * r, 1.7 * r, d) if A else glatt(3.0 * r, 2.3 * r, d)) * glatt(.22, .52, (w @ norm(vek(*AUGE['blick']))) / np.maximum(d, 1e-6)); q = lm(p); return np.maximum(np.maximum(ein, glatt(NASE - .075, NASE - .020, q[:, 2]) * (q[:, 1] > 1.5)), 0)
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
amschwanz = lambda p, nah: (K.schwanz.dist(p) < nah) & (lm(p)[:, 2] < -.50); WOLLE = ([(380, lambda p: (lm(p)[:, 1] < 1.525) & (lm(p)[:, 1] > .60) & ~amschwanz(p, .0004)), (210, lambda p: lm(p)[:, 1] < .645)] if A else [(560, lambda p: (lm(p)[:, 1] < 1.525) & ~amschwanz(p, .0004))]) + [(240 if A else 185, lambda p: lm(p)[:, 1] > 1.460), (70 if A else 110, lambda p: amschwanz(p, .006))]
roehre = lambda p: .55 * glatt(.10, .15, lm(p)[:, 1]) * glatt(.37, .31, lm(p)[:, 1])   # dünnste Stelle der Beine, dort feiner
KURZ = [(455, lambda p: lm(p)[:, 1] < .62, roehre, .0110), (465, lambda p: lm(p)[:, 1] > .57, kopf, .0036)]   # Beine: eigenes, gleichmäßiges Netz, damit das kurze Fell rundum geschlossen bleibt
namen = [k[0] for k in KN]; NETZ = marke(SELBST.split('# ---------- Ab hier ' + 'nur Farbe')[0], BIB, ART); LAGER = f'{ZIEL}/netz.pkl'; ALT = None
if os.path.exists(LAGER):
    with open(LAGER, 'rb') as f_: ALT = pickle.load(f_) if pickle.load(f_) == NETZ else None
    if ALT: sag('Netz aus dem Zwischenlager')
N = ALT[0] if ALT else stufen(K, KN, LAENGE, ziele=(8900, 3000, 1500), fell=(900, KURZ, 330, amohr if A else 1.728, WOLLE), kahl=kahl, h=.0036 if A else .006 if SCHNELL else .0045, kopf=kopf, faktor=1.5, uvkopf=2.6, ohne=('spalt', 'loch'), stueck=stueck, uvfein=uvfein, grob=grob, grobteile=[((2840, 1390), lambda p: ~amschwanz(p, .0004), grob), ((170, 90), lambda p: amschwanz(p, .006), None)], gerade=lambda p: (lm(p)[:, 1] < .30) | (lm(p)[:, 1] > 1.72)); spiegelauge = dict(AUGE, p=(-AUGE['p'][0], *AUGE['p'][1:]), blick=(-AUGE['blick'][0], *AUGE['blick'][1:])); FELD = ALT[3] if ALT else augen(N, [dict(AUGE, haut=K.feld), dict(spiegelauge, haut=K.feld)], namen, hoechstens=.115)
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
    return (a - .5) * .0036 * w + (b - .5) * .0016 * w + (haar(p, 190, 5, 2, .7) - .5) * .00055 * kurz + (haar(p, 340, 6, 1, .6) - .5) * .00022 * kurz + .0011 * np.exp(-((lo - .0036) / .0021) ** 2)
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
    gr = fbm(p, 2.6, 100 + seed, 2); zw = haar(p, 16, 115 + seed, 2, .95); fe = haar(p, 90, 130 + seed, 3, .75); stark = glatt(.38, .66, fbm(p, 3.7, 145 + seed, 2)); f = hex3(grund) + (hex3(spitze) - hex3(grund)) * glatt(.18, .86, gr * .66 + zw * (.12 + .16 * stark) + fe * .14 + .03)[:, None]; unten_ = glatt(.52, .40, PM[:, 1])   # stark: nur stellenweise strähnig. unten_: kurzes Haar unter Knie und Sprunggelenk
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
    if not A: m_, g_, q_, s_ = furchen(p); d_ = glatt(.020, .045, l); f = f * (1 - d_ * np.clip(m_ * (.13 * g_ + .04 * q_ + .12 * np.exp(-((fbm(p * vek(1, .30, 1), 17, 73, 2) - .5) / .05) ** 2)) + .12 * s_, 0, .30))[:, None] * (1 + .06 * d_ * m_ * (1 - g_))[:, None]   # Tiefe der Wolle dunkler, Büschel etwas heller
    ha = glatt(.30, .72, haar(p, 420, 160 + seed, 3, .9)); f = mal(f, np.clip(T('innen') * (.86 - .62 * ha), 0, 1), innen)
    au = np.array(AUGE['p'], F32); w = np.abs(p) * vek(1, 0, 0) + p * vek(0, 1, 1) - au; r = np.linalg.norm(w, axis=1)
    if augenfleck: f = mal(f, glatt(.055, .024, np.linalg.norm(w * vek(.8, 1.15, .85) + vek(0, .006, .006), axis=1) + (fe - .5) * .012) * .82 * kopfz, augenfleck)
    # Maul: nach vorn weich dunkler, Nase zwischen den Nüstern wildlederartig dunkel, Spalt und Mundlinie dunkel
    x_, my, mz = np.abs(q[:, 0]), q[:, 1], q[:, 2]
    f = mal(f, glatt(.835, .885, mz + (fe - .5) * .02) * kopfz * .42, maul); nase = np.exp(-((x_ - .010) / .017) ** 2 - ((my - 1.633) / .013) ** 2) * glatt(.850, .868, mz); f = mal(f, np.clip(nase, 0, .78), nase_f); f = mal(f, np.exp(-(x_ / .0065) ** 2) * glatt(1.585, 1.60, my) * glatt(1.635, 1.622, my) * glatt(.866, .878, mz) * .85, nase_f)
    f = mal(f, np.clip(T('spalt') * .88, 0, 1), haut); f = mal(f, glatt(.0115, .0030, LW) * .74, nuester); f = mal(f, glatt(.0016, -.0018, LW) * .90, '#1f1412')
    un = (fbm(p, 210, 15 + seed, 2) - .5) * .55; f = mal(f, glatt(1.34 * AUGE['r'], 1.02 * AUGE['r'], r + un * .006) * .14 * kopfz * (1 - T('auge')), rand); f = mal(f, glatt(.46, .06, m['lid'] + un * .8) * (1 - T('auge')) * .92, rand)   # schmaler, ungleichmäßiger Lidrand, der weich ins Fell läuft
    f = mal(f, T('nagel') * .95, '#2b2522'); f = mal(f, T('sohle') * glatt(-.15, -.55, m['n'][:, 1]) * glatt(.030, .016, p[:, 1]), sohle)
    staub = glatt(.34, .02, q[:, 1]) * (.30 + .5 * fbm(p, 22, 77, 3)); f = mal(f, np.clip(staub * .34, 0, 1) * (1 - T('nagel')), '#7d6b56')
    return np.clip(augenbild(m, f * (.70 + .30 * m['ao'])[:, None], FELD, iris=('#150c07', '#33200f'), wimper=wimper, rand=None), 0, 1)
FARBEN = dict(
    weiss=('Weiß', dict(grund='#d3c9b8', spitze='#ebe3d5', gesicht='#e3dacb', maul='#a8958b', nase_f='#75665f', nuester='#9c7f77', wimper='#3b2b22', rand='#33251f'), 1.5), creme=('Creme', dict(grund='#c4ac86', spitze='#e6d3af', gesicht='#dac5a0', beine='#dccdb0', maul='#6d5a50', nuester='#7c645c', wimper='#33251d', rand='#2c201a'), 1.3),
    rotbraun=('Rotbraun', dict(grund='#6a5543', spitze='#947660', gesicht='#7e6552', bauch='#bba68e', beine='#776151', wange='#ab9280', ruecken='#4b3a30', augenfleck='#58463a', maul='#bba896', nase_f='#4a3a34', nuester='#5f4a43', haut='#33241e', rand='#20150f'), 1.4), dunkelbraun=('Dunkelbraun', dict(grund='#2d2a2a', spitze='#514a48', gesicht='#48403e', beine='#353130', wange='#625854', ruecken='#2d211b', augenfleck='#2a1f1a', maul='#726259', nase_f='#2c2321', nuester='#3b2f2c'), 1.2),
    grau=('Grau', dict(grund='#74706d', spitze='#9e9a95', gesicht='#5f5b59', beine='#7a7672', maul='#3a3534'), .4), schwarz=('Schwarz', dict(grund='#26262b', spitze='#4b4a51', gesicht='#312f33', maul='#232126'), .4),
    wildfarben=('Wildfarben', dict(grund='#8c7359', spitze='#c1a589', gesicht='#6e6460', bauch='#e3d5bd', beine='#a78a67', maul='#2a2322', ohr='#4c4441'), .5))
if A: FARBEN = dict(
    weiss=('Weiß', dict(grund='#d0c6b5', spitze='#eee7da', gesicht='#e5ddcf', maul='#8d7d75', nase_f='#4a3f3b', nuester='#6d5a53', wimper='#3b2b22', rand='#2b1f1a'), 1.4), creme=('Beige', dict(grund='#c4ac88', spitze='#e8d6b6', gesicht='#dfcdad', maul='#6d5b51', nase_f='#40332d', nuester='#5f4b43', wimper='#33251d', rand='#2c201a'), 1.2),
    hellbraun=('Hellbraun', dict(grund='#8a6446', spitze='#b98f69', gesicht='#8f6d52', maul='#43342e', nase_f='#2c211d', nuester='#4a3730'), 1.2), dunkelbraun=('Dunkelbraun', dict(grund='#35231a', spitze='#634636', gesicht='#37271f', maul='#1b1412'), 1.),
    schwarz=('Schwarz', dict(grund='#141213', spitze='#332d2c', gesicht='#1b1818', maul='#0f0d0d'), .7), grau=('Grau', dict(grund='#77736f', spitze='#b0aba4', gesicht='#66615d', beine='#8a857f', maul='#2d2928'), .7))
var = []
for i, (k, (name, w, h)) in enumerate(FARBEN.items()):
    if SCHNELL and k not in ('weiss', 'rotbraun', 'hellbraun'): continue
    da = f'{ZIEL}/{ART}-{k}.marke'; soll = marke(NETZ, SELBST.split('# ---------- Haarkarten')[0], k)
    if not (os.path.exists(da) and open(da).read() == soll): speichern(f'{ZIEL}/{ART}-{k}.webp', bild(m, fell(**w)), 86); open(da, 'w').write(soll)
    var.append(dict(id=k, name=name, farbe=f'{ART}-{k}.webp', haeufig=h)); sag('Farbe', k)
# Zeichnungen aus zwei Farben: kein eigenes Bild, das Spiel mischt zwei Farbbilder je Tier anders (tiere.ts, Zeichnung). id, Name, Grundfarbe, Art, zweite Farbe, Spielart, Häufigkeit in der Herde, Vorbild.
# Vorbild ist die Nummer des Fotos bei iNaturalist, nach dem die Zeichnung gebaut ist. Die Fotos selbst sind nur Vorlage und kommen nicht ins Spiel
MUSTER = [('sockenbraun', 'Hellbraun mit weißem Gesicht und weißen Beinen', 'hellbraun', 'blesse', 'weiss', 0.9, 0.35, '722472749'), ('sockendunkel', 'Dunkelbraun mit weißem Gesicht und weißen Beinen', 'dunkelbraun', 'blesse', 'weiss', 0.9, 0.3, '722472749'), ('sockenschwarz', 'Schwarz mit weißem Gesicht und weißen Beinen', 'schwarz', 'blesse', 'weiss', 0.9, 0.25, '30505343'), ('gesichtweiss', 'Dunkelbraun mit weißem Gesicht', 'dunkelbraun', 'blesse', 'weiss', 0.5, 0.3, '722472749')] if A else [('blesse', 'Schwarz mit weißer Blesse und Halsstreif', 'schwarz', 'blesse', 'weiss', 0.1, 0.35, '30505343'), ('blessebraun', 'Dunkelbraun mit weißer Blesse und Halsstreif', 'dunkelbraun', 'blesse', 'weiss', 0.1, 0.3, '30505343'), ('gesichtweiss', 'Dunkelbraun mit weißem Gesicht', 'dunkelbraun', 'blesse', 'weiss', 0.5, 0.3, '722472749'), ('vornweiss', 'Vorn weiß, hinten schwarz', 'schwarz', 'vorn', 'weiss', 0.9, 0.3, '609717911'), ('vornweissbraun', 'Vorn weiß, hinten rotbraun', 'rotbraun', 'vorn', 'weiss', 0.2, 0.3, '609717911'), ('hintenweiss', 'Rotbraun mit weißer Hinterhand', 'rotbraun', 'hinten', 'weiss', 0.5, 0.35, '338206399'), ('hintenbraun', 'Weiß mit dunkler Hinterhand', 'weiss', 'hinten', 'dunkelbraun', 0.5, 0.25, '338206399'), ('sattel', 'Rotbraun mit weißem Hals und weißen Beinen', 'rotbraun', 'wild', 'weiss', 1, 0.4, '32318428'), ('kappe', 'Weiß mit rotbrauner Kappe', 'weiss', 'kappe', 'rotbraun', 0.5, 0.35, '533089381'), ('kappedunkel', 'Creme mit dunkler Kappe', 'creme', 'kappe', 'dunkelbraun', 0.2, 0.2, '533089381'), ('flecken', 'Rotbraun mit weißem Maul und Brustfleck', 'rotbraun', 'flecken', 'weiss', 0.5, 0.3, '14448863')]
if not SCHNELL: var += [dict(id=k, name=name, farbe=f'{ART}-{a}.webp', muster=dict(art=m, zweit=f'{ART}-{b}.webp', form=fo), haeufig=round(h * (1 if A else 1.3), 2)) for k, name, a, m, b, fo, h, _ in MUSTER]   # Lamaherden: etwa die Hälfte einfarbig, der Rest verteilt sich auf die Zeichnungen
straehnen(f'{ZIEL}/{ART}-locken.webp', wellig=1.5, dichte=[70, 62, 40, 40], buendel=[(.30, .70), (.15, .55), (.0, .30), (.0, .25)], lang0=.45, locke=2.4, fein=[.62, .62, .6, .42])

# ---------- Haarkarten ----------
def franse(p, n): q = lm(p); return np.maximum(glatt(.05, -.45, n[:, 1]) * glatt(.52, .58, q[:, 1]) * glatt(.86, .74, q[:, 1]) * (np.abs(q[:, 0]) < .27), glatt(.10, .45, n[:, 2]) * glatt(.62, .70, q[:, 1]) * glatt(.98, .86, q[:, 1]) * glatt(.30, .40, q[:, 2]))   # unten am Bauch und vorn an der Brust hängt die Wolle länger
nah = N['nah']; L0 = locken(K, nah['p'], nah['n'], nah['uv'], (nah['j'], nah['w']), nah['tri'], 330 if A else 600, lambda p, n, l: 3.2 * amschwanz(p, .004) * (l > .02) + (1 - glatt(1.34, 1.42, lm(p)[:, 1]) * glatt(.1, .4, n[:, 2])) * np.clip((l - .018) / .03, 0, 1) * (.20 + .75 * np.clip(-n[:, 1] * 1.2 + .25, 0, 1) + .5 * glatt(.60, .72, l / LAENGE) + 2.4 * franse(p, n)) + (3. if A else 2.2) * (glatt(1.70, 1.72, lm(p)[:, 1]) * (np.abs(p[:, 0]) < (.045 if A else .034)) * (lm(p)[:, 2] < .668) * (l > .008)), breite=(.013, .024) if A else (.015, .030), lang=(lambda p, n, l: 1.25 + .25 * franse(p, n)) if A else lambda p, n, l: 1.5 + .75 * franse(p, n))
# Schopf zwischen den Ohren, weicher Flaum am Rand der Ohrmuschel
W_ = (nah['j'], nah['w']); ohr_ = lambda ar, k, p: ar.get(k, np.zeros(len(p), F32)); zuf = lambda r, p, a: (r.random((len(p), 3)).astype(F32) - .5) * a
def schopfstelle(p, n, ar):
    if A: q = p - HK; return glatt(.070, .096, q[:, 1]) * glatt(.086, .064, np.abs(q[:, 0])) * glatt(-.060, -.020, q[:, 2]) * (.30 + 1.10 * glatt(.03, .09, q[:, 2])) * (n[:, 1] > -.15) * (1 - np.clip(ohr_(ar, 'ohr', p) * 2, 0, 1))   # ganzer Scheitel, vorn dichter
    q = lm(p); return glatt(1.700, 1.712, q[:, 1]) * glatt(.040, .028, np.abs(q[:, 0])) * glatt(.575, .590, q[:, 2]) * glatt(.690, .665, q[:, 2]) * (n[:, 1] > .3) * (1 - np.clip(ohr_(ar, 'ohr', p) * 1.5, 0, 1))
schopf = haare(K, nah['p'], nah['n'], nah['uv'], W_, nah['tri'], schopfstelle, lambda p, n, r: np.stack([p[:, 0] * (13 if A else 11), np.full(len(p), .16 if A else .34, F32), np.where(p[:, 2] > HK[2] + .055, .62, np.where(p[:, 2] > HK[2] - .01, .85, -.35)).astype(F32) if A else np.full(len(p), .80, F32)], 1) + zuf(r, p, .75 if A else .8), lambda p, r: (.040 + .052 * r.random(len(p)) ** 1.2) if A else (.048 + .040 * r.random(len(p))), .0200 if A else .017, 340 if A else 130, 7, .62 if A else .34, 3, spalte=(0, 3), auf=.005)
def ohrrand(p, n, ar): i = ohr_(ar, 'innen', p); q = lm(p); return glatt(.02, .10, i) * glatt(.55, .30, i) * glatt(1.725, 1.745, q[:, 1]) * (n[:, 2] > -.2)
flaum = haare(K, nah['p'], nah['n'], nah['uv'], W_, nah['tri'], ohrrand, lambda p, n, r: n * .34 + vek(0, .95, .12) + zuf(r, p, .7), lambda p, r: (.016 + .024 * r.random(len(p)) ** 1.5) if A else .012 + .016 * r.random(len(p)) ** 1.5, .0095, 250 if A else 215, 11, .10, 2, spalte=(3, 4), farbe=lambda p, ar: (lm(p)[:, 1] > 1.72) & (ohr_(ar, 'innen', p) < .05), licht=(0, .6, .6))
extra = []
if not A: # weiches Schwanzende statt einer Schnittkante
    ende = lambda p, n, ar: (K.schwanz.dist(p) < .006) * (p[:, 2] < -.60) * glatt(.935, .835, p[:, 1])
    extra = [haare(K, nah['p'], nah['n'], nah['uv'], W_, nah['tri'], ende, lambda p, n, r: n * .30 + vek(0, -.95, .02) + zuf(r, p, .45), lambda p, r: .050 + .055 * r.random(len(p)) ** 1.3, .0150, 100, 23, .22, 3, spalte=(0, 3))]
if A: # lange, ungleiche Wolle an den Backen und unter dem Kinn
    def backen(p, n, ar): q = np.abs(p - HK) * vek(1, 0, 0) + (p - HK) * vek(0, 1, 1); return glatt(.034, .052, q[:, 0] - .30 * np.minimum(q[:, 1] + .02, 0)) * glatt(.045, .015, q[:, 1]) * glatt(-.135, -.100, q[:, 1]) * glatt(-.055, -.030, q[:, 2]) * glatt(.075, .055, q[:, 2])
    extra = [haare(K, nah['p'], nah['n'], nah['uv'], W_, nah['tri'], backen, lambda p, n, r: n * .40 + vek(0, -.85, -.10) + zuf(r, p, .7), lambda p, r: .030 + .040 * r.random(len(p)) ** 1.2, .0185, 210, 19, .30, 2, spalte=(0, 3), auf=.006)]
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
band = lambda weg, zu, fein: bunt(riemen(K, kps(weg), .0205, rot, namen, zu=zu, fein=fein, abstand=HOCH, dick=.0030, flach=.35, straff=14, gewebe=True, band=0, reihen=(4, lambda a, k, L: (HGARN[HMUSTER[k][a % 4][0]], HGARN[HMUSTER[k][a % 4][1]], HMUSTER[k][a % 4][2]))))
RI = (.0560, 1.600, .662); SE = (.0420, 1.606, .776)   # Ring hinter dem Kiefer, Kreuzung am Nasenriemen
nasenriemen = band(ring((0, 1.628, .782), .055, .064, 13, 8), True, 4); spiegeln = lambda l: l + [(-x, y, z) for x, y, z in l[::-1] if abs(x) > 1e-6]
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

GANG['hals'] = dict(Grasen=dict(winkel=[72, 44, 20, 6, 0, -50], maul=.015, brust=12 if A else 9, tief=.10 if A else .07, kauen=True), Schnuppern=dict(winkel=[38, 22, 10, 0, -6, -36], maul=.50 if A else .62, brust=2), senken=dict(winkel=[44, 20, 4, -6, -10, -42]), umsehen=95)
GANG['posen'] = dict(Liegen=dict(tief=[.452, .448] if A else [.560, .556], vorn=[6, 14, -76, 86, 96], hinten=[0, -24, 34, -80, -78], spreiz=[3, 5], hals=[-3, -2, 0, 0, 2, 3], dauer=2.6))
GANG['ketten'] = [dict(knochen=['Schwanz1', 'Schwanz2', 'Schwanz3'], schwing=dict(winkel=[2, 5, 0], takt=.23, welle=.6), weich=.5, zucken=dict(winkel=[4, 26, 0], alle=9, dauer=.5), ruhe=[[-34, 0, 0], [-22, 0, 0], [-10, 0, 0]], bei=dict(Galopp=[[2, 0, 0], [2, 0, 0], [0, 0, 0]], Trab=[[-14, 0, 0], [-9, 0, 0], [-4, 0, 0]]))] + [
    dict(knochen=['Ohr' + e, 'Ohr' + e + '2'], schwing=dict(winkel=[2, 5 * s, 2], takt=.11, welle=.3), zucken=dict(winkel=[10, 34 * s, 8 * s], alle=5, dauer=.32), bei=dict(Galopp=[[-38, 0, 0], [-12, 0, 0]], Trab=[[-10, 0, 0], [-4, 0, 0]], Grasen=[[-14, 14 * s, -10 * s], [0, 0, 0]])) for e, s in (('L', 1), ('R', -1))]
GANG['musse'] = dict(Stehen=5, Umsehen=3, Grasen=5, Schnuppern=1)
glb(f'{ZIEL}/{ART}.glb', N, KN)
plan = dict(art=ART, name='Alpaka' if A else 'Lama', glb=f'{ART}.glb', masse=MASSE, stufen=[len(N[k]['tri']) for k in ('nah', 'mittel', 'fern')], varianten=var, texturen=dict(normal=f'{ART}-normal.webp', orm=f'{ART}-orm.webp', locken=f'{ART}-locken.webp'), halb=True, fell=dict(laenge=LAENGE, dichte=13 if A else 10, schichten=[8, 14 if A else 15], schwer=.12 if A else .3, wolle=.85 if A else .7, **(dict(kraus=1) if A else dict(zotten=1800))), rauh=.95,
    gang=GANG, gaenge={k: dict(dauer=round(1 / g['takt'], 2), v=g['v']) for k, g in GANG['gaenge'].items()}, anker=dict(halfter=dict(knochen='Kiefer', versatz=[round(float(x), 4) for x in KINN - vek(0, .0135, 0) - vek(*[k[2] for k in KN if k[0] == 'Kiefer'][0])]), halsband=dict(knochen='Hals3', versatz=[0, .03, .10] if A else [0, .04, .12]), sattel=dict(knochen='Ruecken', versatz=[0, .15, 0] if A else [0, .19, 0])), zubehoer=dict(halfter='Halfter', halsband='Gewebtes Halsband', quasten='Ohrquasten'), quellen=['Eigene Modellierung (scripts/blender/tiere_lama.py), keine fremden Dateien'])
plan['kopf'] = dict(auge=[round(AUGE['p'][0] + .6 * AUGE['r'], 4), AUGE['p'][1], AUGE['p'][2]], maul=[0] + [round(float(x), 4) for x in N['nah']['p'][int(np.argmax(N['nah']['p'][:, 2]))][1:]])   # Orte am Kopf für die Fellzeichnungen
open(f'{ZIEL}/{ART}.json', 'w', encoding='utf8').write(json.dumps(plan, ensure_ascii=False, separators=(',', ':')))
if A or not SCHNELL:
    for f in sorted(os.listdir(ZIEL), key=lambda f: f.endswith('.json')):
        if f.endswith(('.webp', '.glb', '.json')): shutil.copyfile(f'{ZIEL}/{f}', f'{FERTIG}/{f}')
sag('fertig')
