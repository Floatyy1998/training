# Gemeinsame Grundlage der drei Wüsten- und Basarsätze (wueste.py, wueste_medina.py, wueste_kairo.py): Materialien, Bauteile, Ladenfronten, Kacheln
# Umgebung: RAMPE_PROBE=1 rohe Teile rendern, 2 nur Flächen und Dreiecke; RAMPE_NUR=name,name/name; RAMPE_REGELN=1 nur Regelsätze neu schreiben;
# WUESTE_VORBILD = Ordner mit den Schildern (s_*.png aus wueste_schilder.ps1) und den gestellten Auslagen (a_*.png, werden bei Bedarf gerendert)
import bpy, fnmatch, json, math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rampe, laeden, wueste_auslagen
from rampe import Bausatz, argumente, bogen, lade, schreibe, halb, von_srgb, nach_srgb
from laeden import RE, boden, wange, kasten, ring, leiste, umlauf, dreh, stange, busch, pruefen, backe_mit_laeden, lade_vorlage, spielart
from wueste_auslagen import AW, AH

R = math.radians
a = argumente()
PROBE = os.environ.get('RAMPE_PROBE')
REGELN = bool(os.environ.get('RAMPE_REGELN'))
VORBILD = os.environ.get('WUESTE_VORBILD') or os.path.join(os.path.dirname(os.path.abspath(a[1])), 'wueste_vorbild')
STAUB, SANDDRECK = (.33, .27, .19), (.22, .18, .13)   # heller Sandstaub statt dunklem Stadtschmutz: liegt in allen Ritzen und auf allen Simsen
SB, SHO = 2.46, .41            # Ladenschild in Metern (6:1)
ATT = .9                       # Brüstungshöhe des Flachdachs
K = None
FRONT, YS = {}, {}             # je Ladenfront: Flächen der Auslage und Unterkante des Schilds
laeden.LEER = True             # die Fronten sind hinten offen: das flache Bild wird dort mit der Auslage gefüllt


def aufbau(name, auslagen, flach=1408, alter=None):
    """Stellt die Auslagen (falls sie fehlen) und legt den Bausatz an. alter: Stärke der Verwitterung, siehe verwittern()"""
    global K
    if not REGELN and PROBE != '2':
        wueste_auslagen.rendern(VORBILD, auslagen)
    K = Bausatz(name, a[0], a[1], flach=flach)
    K.quellen['Schriften'] = {'id': 'Aref Ruqaa, Lalezar, Rakkas, Amiri, El Messiri, Reem Kufi, Cairo, Changa, Lemonada', 'quelle': 'https://github.com/google/fonts', 'lizenz': 'SIL Open Font License 1.1 (nur gerenderte Wörter in den Bildern)'}
    verwittern(**(alter or {})); return K


def verwittern(oben=.5, unten=.45, russ=.35, kante=.5, kruste=.2, staub=(.42, .33, .225), rand=(.34, .25, .155)):
    """Alter, das rampe.py nicht kennt, für alle Oberflächen mit Schmutz: heller Staub auf allem, was nach oben schaut; Ruß unter Vorsprüngen, in Fahnen nach unten auslaufend; ausgebrochene Kanten und dunkle Krusten auf Stein und Putz;
    in Teilen, die auf der Straße stehen, Staub und Spritzer bis etwa zwei Meter hoch (dafür bekommt jedes Material dort einen Zwilling, dessen Schalter FUSS auf 1 steht)"""
    alt, teil0 = K._altern, K.teil
    def altern(k, farbe, rau, schmutz, var, streifen, moos, dreck, k_, abrieb, abriebfarbe):
        c, r, nrm = alt(k, farbe, rau, schmutz, var, streifen, moos, dreck, k_, abrieb, abriebfarbe)
        if not schmutz:
            return c, r, nrm
        s = k.n('ShaderNodeSeparateXYZ'); g = k.n('ShaderNodeNewGeometry').outputs['Normal']; k.setze(s.inputs[0], g); fein = k.rauschen(9, 4, versatz=6.1)
        if russ:   # Rauminhalt über der Stelle: eine freie Wand sieht gut vier Fünftel davon, unter einem Sims bleibt weniger als die Hälfte
            a_ = k.n('ShaderNodeVectorMath', operation='ADD'); k.setze(a_.inputs[0], g); a_.inputs[1].default_value = (0, 0, 1.2); b_ = k.n('ShaderNodeVectorMath', operation='NORMALIZE'); k.setze(b_.inputs[0], a_.outputs[0]); ao = k.n('ShaderNodeAmbientOcclusion', samples=8); ao.inputs['Distance'].default_value = .45; k.setze(ao.inputs['Normal'], b_.outputs[0])
            m = k.spanne(k.plus(ao.outputs['AO'], k.mal(k.math('SUBTRACT', k.rauschen(8, 3, sy=.12, versatz=4.7), .5), .55)), .66, .26, 0, russ, weich=True); c = k.mix(m, c, (.060, .046, .034)); r = k.math('ADD', r, k.mal(m, .15), clamp=True)
        stein = bool(k_ and k_ >= .006)
        if kruste and stein:   # große unregelmäßige Verfärbungen: Abgase und altes Regenwasser im Stein
            c = k.mix(k.spanne(k.plus(k.rauschen(1.25, 5, .66, versatz=13.1), k.mal(k.rauschen(11, 3, versatz=2.3), .18)), .53, .80, 0, kruste, weich=True), c, (.19, .145, .10))
        if kante and k_ and k_ >= .005:
            _, ka = k.rund(.020); aus = k.mal(ka, k.spanne(k.rauschen(13, 4, versatz=9.3), .50, .57, 0, kante)); c = k.mix(k.mal(aus, .65), c, rand); nrm = k.relief(k.mal(aus, -1.), 1., .010, nrm)
        fu = k.n('ShaderNodeValue'); fu.name = 'FUSS'; fu.outputs[0].default_value = 0.; h = k.plus(k.y, k.mal(k.math('SUBTRACT', k.rauschen(1.7, 5, .62, versatz=7.4), .5), 1.5))
        d = k.mal(k.mal(k.spanne(h, .10, 2.05, 1., 0., weich=True), k.spanne(fein, .25, .70, .55, 1.)), k.mal(fu.outputs[0], unten if stein else unten * .42)); c = k.mix(d, c, staub); sp = k.mal(k.mal(k.spanne(h, .0, .42, 1., 0.), fu.outputs[0]), unten * .7); c = k.mix(sp, c, dreck)
        o = k.mal(k.spanne(s.outputs[2], .35, .85, 0, 1), k.spanne(fein, .22, .62, oben * .55, oben)); c = k.mix(o, c, staub); return c, k.math('ADD', r, k.mal(k.plus(o, d), .3), clamp=True), nrm
    def fuss(mat):
        n = mat + '__fuss'
        if n not in K.mats:
            if K.mats[mat]['mat'].node_tree.nodes.get('FUSS') is None:
                return mat
            z = K.mats[mat]['mat'].copy(); z.node_tree.nodes['FUSS'].outputs[0].default_value = 1.; K.mats[n] = {**K.mats[mat], 'mat': z, 'i': len(K.mats)}
        return n
    def teil(name, rolle, **meta):
        b = teil0(name, rolle, **meta)
        if unten and (meta.get('boden') or name.startswith('front_')):
            fl = b.flaeche; b.flaeche = lambda pkt, mat, uv=None: fl(pkt, fuss(mat), uv)
        return b
    K._altern, K.teil = altern, teil


# ---------- Materialien ----------
def blech(name, farbe, dichte=.7, rau=.32, schmutz=0., gravur=0.):
    """Blankes Messing oder Kupfer: das Spiel kennt kein Metall, also steckt die Spiegelung im Bild. Heller Himmel oben, dunkle Häuserkante davor, matte Straße unten; auf ebenen Tabletts verzieht sie sich in weichen Flecken"""
    k = K._neu(name, None, dichte); s = k.n('ShaderNodeSeparateXYZ'); k.setze(s.inputs[0], k.n('ShaderNodeNewGeometry').outputs['Normal']); vorn = k.mal(s.outputs[1], -2.)
    auf = k.plus(k.mal(vorn, s.outputs[2]), k.mal(k.math('SUBTRACT', k.rauschen(3.6, 2, versatz=1.7), .5), 1.7)); quer = k.plus(k.mal(vorn, s.outputs[0]), k.mal(k.math('SUBTRACT', k.rauschen(5., 2, versatz=8.3), .5), .8))
    h = k.plus(k.plus(k.spanne(auf, .02, .34, .40, 1.25, weich=True), k.spanne(auf, -.60, -.06, .42, 0., weich=True)), k.spanne(quer, -.80, .80, .16, -.16)); c = k.farbmal(farbe, k.vek(h, h, h)); gl = k.mal(k.spanne(auf, .42, .62, weich=True), k.spanne(quer, .15, -.35, 0., .75, weich=True)); c = k.mix(gl, c, (.98, .86, .60)); nrm = None; m = None
    if gravur:   # feine getriebene Ringe und Ranken
        u, v = k.math('DIVIDE', k.x, .055), k.math('DIVIDE', k.y, .055); ko = lambda w: k.math('COSINE', k.mal(w, 2 * math.pi)); m = k.spanne(_betrag(k, k.plus(k.plus(ko(u), ko(v)), k.mal(k.mal(ko(k.plus(u, v)), ko(k.math('SUBTRACT', u, v))), 1.1))), .10, .30, 1., 0.); c = k.mix(k.mal(m, gravur), c, tuple(.22 * x for x in farbe))
    c, r_, nrm = K._altern(k, c, rau, schmutz, .10, .10, 0, (.10, .085, .07), .003, 0, None); k.fertig(c, r_, k.relief(m, -1., .003, nrm) if gravur else nrm)


def schalung(name, hoch=False, dichte=.6):
    """Roher Beton mit dem Abdruck der Schalbretter: jedes Brett anders hell, Grate in den Fugen, Maserung, Kiesnester. hoch: Bretter stehen (Stützen), sonst liegen sie (Decken und Stürze)"""
    k = K._neu(name, None, dichte); u = k.plus(k.x, k.z); quer, lang = (u, k.y) if hoch else (k.y, u); bb = .098; q = k.math('DIVIDE', k.plus(quer, k.mal(k.math('SUBTRACT', k.rauschen(1.3, 2, versatz=5.5), .5), .012)), bb); nr = k.math('FLOOR', q); stoss = k.math('DIVIDE', k.plus(lang, k.mal(nr, 1.13)), 2.6)
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D'); k.setze(w.inputs['Vector'], k.vek(nr, k.math('FLOOR', stoss), 0.)); ton = k.spanne(w.outputs['Value'], 0, 1, .84, 1.09); rand = k.math('SUBTRACT', .5, _betrag(k, _teilung(k, q, 1.))); fuge = k.math('MAXIMUM', k.spanne(rand, .025, .085, 1, 0), k.spanne(k.math('SUBTRACT', .5, _betrag(k, _teilung(k, stoss, 1.))), .003, .007, 1, 0))
    ma = k.rauschen(34, 3, .6, versatz=2.2, **({'sy': .05} if hoch else {'sx': .05, 'sz': .05})); nest = k.mal(k.spanne(k.rauschen(2.3, 4, versatz=8.8), .60, .68), k.spanne(k.rauschen(42, 2, versatz=1.1), .46, .56)); f_ = tuple(float(x_ / max(y_, .02)) for x_, y_ in zip((.345, .315, .265), K._mittel('Concrete036')))
    c = k.farbmal(k.farbmal(k.bild(K._tex('Concrete036', 'color'), 2.2), f_), k.vek(*[k.mal(ton, k.spanne(ma, .3, .7, .88, 1.08))] * 3)); c = k.mix(k.mal(fuge, k.spanne(k.rauschen(5, 3, versatz=3.7), .35, .65, .10, .42)), c, (.15, .128, .10)); c = k.mix(k.mal(nest, .6), c, (.13, .11, .085))
    c, r, nrm = K._altern(k, c, .92, .5, .12, .4, 0, (.20, .16, .12), .007, 0, None); h = k.plus(k.plus(k.mal(w.outputs['Value'], .30), k.mal(fuge, .34)), k.plus(k.mal(ma, .25), k.mal(nest, -.8))); k.fertig(c, r, k.relief(h, 1., .010, nrm))


def _holzbild(k, hell, tex='PaintedWood009C', breite=1.1, ton=None):
    """Holzmaserung auf mittlere Helligkeit hell. ton: gleich im Bild gefärbt statt erst im Spiel, so bleibt der Staub darauf hell"""
    return k.farbmal(k.bild(K._tex(tex, 'color'), breite), tuple(float(hell * f / max(x, .02)) for x, f in zip(K._mittel(tex), ton or (1, 1, 1))))


def _teilung(k, v, mass):
    """Lage in der Teilung, -.5 bis .5 um die Mitte jeder Zelle"""
    return k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', v, mass)), .5)


def _abstand(k, u, v):
    return k.math('SQRT', k.plus(k.mal(u, u), k.mal(v, v)))


def _betrag(k, v):
    return k.math('ABSOLUTE', v)


def drechselgitter(name, zelle=.062, dichte=1., tint='akzent', hell=.72, ton=None):
    """Maschrabiyya: gedrechselte Holzkugeln, durch dünne Stäbchen verbunden, dazwischen dunkle Löcher"""
    k = K._neu(name, tint, dichte); u = k.plus(k.x, k.z); fx, fy = _teilung(k, u, zelle), _teilung(k, k.y, zelle); d = _abstand(k, fx, fy)
    kugel = k.spanne(d, .27, .33, 1, 0); stab = k.math('MAXIMUM', k.spanne(_betrag(k, fx), .07, .11, 1, 0), k.spanne(_betrag(k, fy), .07, .11, 1, 0)); da = k.math('MAXIMUM', kugel, stab)
    c = k.farbmal(_holzbild(k, hell, ton=ton), k.vek(*[k.spanne(d, .06, .34, 1.12, .55)] * 3))
    c, r, nrm = K._altern(k, c, .7, .35, .10, .15, 0, STAUB, .003, .3, (.30, .22, .15)); c = k.mix(da, (.012, .009, .007), c)   # die Löcher bleiben dunkel, Staub liegt nur auf dem Holz
    hoehe = k.math('MAXIMUM', k.mal(k.math('SQRT', k.math('MAXIMUM', k.math('SUBTRACT', .10, k.mal(d, d)), 0.)), 1.5), k.mal(stab, .16)); k.fertig(c, r, k.relief(hoehe, 1., zelle * .55, nrm))


def nagelholz(name, muster='reihen', tint='akzent', hell=.70, nagel=(.018, .017, .02), dichte=.95, bretter=.16):
    """Brettertür mit Ziernägeln. reihen: Reihen großer Nägel quer über die Bretter; muster: tunesische Nagelbilder aus Rand, Raute und Bogen"""
    k = K._neu(name, tint, dichte); c = _holzbild(k, hell); fuge = k.spanne(_betrag(k, _teilung(k, k.x, bretter)), .46, .5, 1, 0); c = k.farbmal(c, k.vek(*[k.spanne(fuge, 0, 1, .4, 1)] * 3)); r = .115 if muster == 'reihen' else .058; rn = .020 if muster == 'reihen' else .0165
    fx, fy = _teilung(k, k.x, r), _teilung(k, k.y, r); d = k.mal(_abstand(k, fx, fy), r); da = 1.
    if muster == 'reihen':
        da = k.math('LESS_THAN', k.math('FRACT', k.math('DIVIDE', k.y, r * 3)), 1 / 3)
    else:   # Mitte der Zelle entscheidet, ob dort ein Nagel sitzt: so bleibt jeder Nagel ganz
        zx = k.math('SUBTRACT', _betrag(k, k.mal(k.plus(k.math('FLOOR', k.math('DIVIDE', k.x, r)), .5), r)), .29); zy = k.mal(k.plus(k.math('FLOOR', k.math('DIVIDE', k.y, r)), .5), r)
        raute = _betrag(k, k.math('SUBTRACT', k.plus(k.math('DIVIDE', _betrag(k, zx), .20), k.math('DIVIDE', _betrag(k, k.math('SUBTRACT', zy, 1.18)), .42)), 1.)); kreis = _betrag(k, k.math('SUBTRACT', _abstand(k, zx, k.math('SUBTRACT', zy, .36)), .15)); rand = k.math('MAXIMUM', _betrag(k, zx), k.math('SUBTRACT', .30, zy)); quer = k.math('MINIMUM', _betrag(k, k.math('SUBTRACT', zy, .67)), _betrag(k, k.math('SUBTRACT', zy, 1.69)))
        da = k.math('MAXIMUM', k.math('MAXIMUM', k.math('LESS_THAN', raute, .13), k.math('LESS_THAN', kreis, .030)), k.math('MAXIMUM', k.math('GREATER_THAN', rand, .235), k.math('LESS_THAN', quer, .03)))
    n = k.mal(k.spanne(d, rn, rn * .75, 0, 1), da); c = k.mix(n, c, nagel); c, ra, nrm = K._altern(k, c, .6, .4, .08, .2, 0, STAUB, .003, .4, (.30, .22, .15))
    k.fertig(c, ra, k.relief(k.plus(k.mal(fuge, .004), k.mal(k.mal(k.spanne(d, rn, 0, 0, 1), da), .012)), 1., 1., nrm))


def zellige(name, s=.058, dichte=.9):
    """Zellige: kleines glasiertes Mosaik aus Sternen und Rauten in Weiß, Grün, Blau, Ocker und Schwarz (gerechnet, kein Foto)"""
    k = K._neu(name, None, dichte); u, v = k.math('DIVIDE', k.x, s), k.math('DIVIDE', k.y, s); ab = lambda w: _betrag(k, k.math('COSINE', k.mal(w, math.pi)))
    f1 = k.mal(ab(u), ab(v)); f2 = k.mal(ab(k.mal(k.plus(u, v), .5)), ab(k.mal(k.math('SUBTRACT', u, v), .5))); f3 = k.mal(ab(k.mal(u, .25)), ab(k.mal(v, .25)))
    c = k.mix(k.spanne(f2, .50, .56), (.70, .66, .55), (.03, .09, .30)); c = k.mix(k.spanne(f1, .52, .58), c, (.02, .19, .09)); c = k.mix(k.mal(k.spanne(f3, .80, .86), k.spanne(f1, .50, .44)), c, (.52, .30, .04)); c = k.mix(k.spanne(k.math('MAXIMUM', f1, f2), .16, .10), c, (.02, .02, .025))
    fuge = k.spanne(k.math('MINIMUM', _betrag(k, k.math('SUBTRACT', f1, .55)), _betrag(k, k.math('SUBTRACT', f2, .53))), .0, .035, 1, 0); c = k.mix(k.mal(fuge, .7), c, (.30, .27, .22))
    c, r, nrm = K._altern(k, c, k.spanne(fuge, 0, 1, .22, .8), .4, .08, .2, 0, STAUB, .004, 0, None); k.fertig(c, r, k.relief(k.math('SUBTRACT', 1., fuge), .6, .004, nrm))


def schnitzwerk(name, farbe, tint=None, s=.16, dichte=.8, tief=.012, grund=.45):
    """Geschnitzter Gips oder Stein: verschlungene Ranken und Sterne, in den Tiefen dunkler (gerechnet)"""
    k = K._neu(name, tint, dichte); u, v = k.math('DIVIDE', k.plus(k.x, k.mal(k.z, .7)), s), k.math('DIVIDE', k.y, s); ko = lambda w: k.math('COSINE', k.mal(w, 2 * math.pi))
    f = k.plus(k.plus(ko(u), ko(v)), k.mal(k.mal(ko(k.plus(u, v)), ko(k.math('SUBTRACT', u, v))), 1.1)); g = k.plus(k.mal(ko(k.mal(k.plus(u, k.mal(v, .5)), 3.)), ko(k.mal(k.math('SUBTRACT', v, k.mal(u, .5)), 3.))), 0.)
    linie = k.spanne(_betrag(k, f), .10, .24, 1, 0); blatt = k.mal(k.spanne(g, .05, .35), k.spanne(_betrag(k, f), .26, .5)); h = k.math('MAXIMUM', linie, k.mal(blatt, .75))
    c = k.farbmal(farbe, k.vek(*[k.spanne(h, 0, 1, grund, 1.05)] * 3)); c, r, nrm = K._altern(k, c, .85, .4, .10, .2, 0, SANDDRECK, .004, 0, None); k.fertig(c, r, k.relief(h, 1., tief, nrm))


def sternwerk(name, linie, feld, zelle=.30, tint=None, dichte=.85, rau=(.4, .7), tief=.010, bunt=None):
    """Flechtband aus achtstrahligen Sternen und Kreuzen: Bronzebeschlag alter Türen, Gipsgitter mit bunten Scheiben"""
    k = K._neu(name, tint, dichte); u = k.plus(k.x, k.z); fx, fy = _betrag(k, _teilung(k, u, zelle)), _betrag(k, _teilung(k, k.y, zelle)); s = k.math('MINIMUM', k.math('MAXIMUM', fx, fy), k.mal(k.plus(fx, fy), .7071)); b_ = lambda wo, br: k.spanne(_betrag(k, k.math('SUBTRACT', s, wo)), br, br + .014, 1, 0)
    li = k.math('MAXIMUM', k.math('MAXIMUM', b_(.335, .026), b_(.165, .020)), k.math('MAXIMUM', k.spanne(k.math('MAXIMUM', fx, fy), .474, .486), k.spanne(s, .055, .068, 1, 0))); f_ = feld
    if bunt:
        w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='3D'); k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', u, zelle)), k.math('FLOOR', k.math('DIVIDE', k.y, zelle)), k.math('GREATER_THAN', s, .335))); z = w.outputs['Value']; f_ = bunt[0]
        for i, q in enumerate(bunt[1:]):
            f_ = k.mix(k.math('GREATER_THAN', z, (i + 1) / len(bunt)), f_, q)
    c, r, nrm = K._altern(k, k.mix(li, f_, linie), k.spanne(li, 0, 1, rau[1], rau[0]), .5, .12, .2, 0, STAUB, .003, 0, None); k.fertig(c, r, k.relief(li, 1., tief, nrm))


def ablaq(name, lage=.35, hell=(.80, .62, .40), rot=(.66, .36, .23), mitte=None, keil=12.857, dichte=.6, versatz=0., zack=0.):
    """Mamlukisches Streifenmauerwerk: helle und verblichen rote Steinlagen. mitte = Höhe des Kreismittelpunkts: darüber laufen die Fugen als Keilsteine auf ihn zu, zack verzahnt sie"""
    k = K._neu(name, None, dichte); u = k.plus(k.x, k.z); c0 = k.farbmal(k.bild(K._tex('sandstone_blocks_08', 'color'), 2.4), tuple(float(1 / max(x, .02)) for x in K._mittel('sandstone_blocks_08'))); q = k.math('DIVIDE', k.math('SUBTRACT', k.y, versatz), lage); weit = lage
    if mitte is not None:
        yy = k.math('SUBTRACT', k.y, mitte); d = _abstand(k, k.x, yy); w = k.math('DIVIDE', k.math('ARCTAN2', yy, k.x), R(keil)); oben = k.math('GREATER_THAN', yy, 0.); w = k.plus(w, k.mal(k.math('SIGN', k.math('SINE', k.mal(d, 2 * math.pi / .19))), zack)) if zack else w; q = k.plus(k.mal(oben, w), k.mal(k.math('SUBTRACT', 1., oben), k.plus(q, 100.)))
    r = k.math('FLOOR', q); fr = k.math('SUBTRACT', .5, _betrag(k, k.math('SUBTRACT', k.math('SUBTRACT', q, r), .5))); par = k.math('MODULO', k.plus(r, 200.), 2.); lauf = k.plus(k.math('DIVIDE', u, .62), k.mal(par, .5)); fl = k.math('SUBTRACT', .5, _betrag(k, _teilung(k, lauf, 1.)))
    n = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D'); k.setze(n.inputs['Vector'], k.vek(r, k.math('FLOOR', lauf) if mitte is None else 0., 0.)); w1 = n.outputs['Value']; ton = k.spanne(w1, 0, 1, .86, 1.08); par = k.mal(par, k.mal(k.spanne(k.math('FRACT', k.mal(w1, 7.3)), 0, 1, .86, 1.), k.spanne(k.rauschen(2.6, 4, versatz=2.9), .30, .55, .80, 1.)));   # jeder Stein anders verblichen
    fu = k.spanne(k.mal(fr, weit), .004, .012, 1, 0)
    if mitte is None:
        fu = k.math('MAXIMUM', fu, k.spanne(k.mal(fl, .62), .004, .010, 1, 0))
    c = k.farbmal(k.farbmal(k.mix(par, hell, rot), k.mix(.15, c0, (1., 1., 1.))), k.vek(ton, ton, ton)); c = k.mix(k.mal(fu, .62), c, (.26, .19, .12)); c, ra, nrm = K._altern(k, c, .88, .6, .14, .4, 0, SANDDRECK, .008, 0, None); k.fertig(c, ra, k.relief(k.math('SUBTRACT', 1., fu), .9, .006, nrm))


def fliesen(name, a_=(.68, .68, .64), b_=(.10, .24, .36), s=.15, dichte=.6):
    """Billige glasierte Wandfliesen um Ladeneingänge, jede siebte farbig"""
    k = K._neu(name, None, dichte); u = k.plus(k.x, k.z); w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D'); k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', u, s)), k.math('FLOOR', k.math('DIVIDE', k.y, s)), 0.)); z = w.outputs['Value']
    c = k.mix(k.math('GREATER_THAN', z, .84), a_, b_); c = k.farbmal(c, k.vek(*[k.spanne(z, 0, .84, .92, 1.05)] * 3)); f = k.math('MAXIMUM', _betrag(k, _teilung(k, u, s)), _betrag(k, _teilung(k, k.y, s))); fuge = k.spanne(f, .470, .488); c = k.mix(fuge, c, (.32, .29, .24))
    c, r, nrm = K._altern(k, c, k.spanne(fuge, 0, 1, .2, .85), .5, .06, .25, 0, SANDDRECK, .003, 0, None); k.fertig(c, r, k.relief(k.math('SUBTRACT', 1., fuge), 1., .003, nrm))


def lamellen(name, teil=.066, tint='akzent', hell=.74, dichte=.88, farbe=None, rau=None, ton=None):
    """Lamellenladen oder Rollladen: scharfe Schatten unter jeder Lamelle, auf drei Meter noch zu zählen"""
    k = K._neu(name, tint, dichte); c = _holzbild(k, hell, ton=ton) if not farbe else k.mix(0., farbe, farbe); s = k.math('FRACT', k.math('DIVIDE', k.y, teil)); c = k.farbmal(c, k.vek(*[k.mal(k.spanne(s, .0, .16, .16, 1.), k.spanne(s, .84, 1., 1.08, .80))] * 3))
    c, r, nrm = K._altern(k, c, rau or .6, .45, .08, .2, 0, SANDDRECK, 0, 0, None); k.fertig(c, r, k.relief(k.math('SUBTRACT', 1., s), 1., teil * .45, nrm))


def rolltor(name, tint='akzent', hell=.62, dichte=.52, teil=.085):
    """Ladenrollo aus gewölbten Blechlamellen mit Rost und Staub am Fuß"""
    k = K._neu(name, tint, dichte); s = _teilung(k, k.y, teil); woelb = k.math('SUBTRACT', 1., k.mal(k.mal(s, s), 4.)); c = k.farbmal((hell, hell, hell), k.vek(*[k.spanne(woelb, 0, .5, .38, 1.)] * 3)); fl = k.rauschen(6, 4, versatz=2.2); c = k.mix(k.spanne(fl, .60, .76, 0, .45), c, (.22, .12, .06))
    c, r, nrm = K._altern(k, c, .55, .6, .13, .45, 0, SANDDRECK, 0, 0, None); k.fertig(c, r, k.relief(woelb, 1., teil * .22, nrm))


def luefter(name, mx, my, rad, dichte=1.):
    """Front eines Klimageräts: rundes Schutzgitter aus Ringen und Speichen, dahinter dunkel die Flügel, daneben Lüftungsschlitze"""
    k = K._neu(name, None, dichte); x, y = k.math('SUBTRACT', k.x, mx), k.math('SUBTRACT', k.y, my); d = _abstand(k, x, y); w = k.math('ARCTAN2', y, x); in_ = k.math('LESS_THAN', d, rad)
    ringe = k.spanne(_betrag(k, _teilung(k, d, .030)), .10, .20, 1, 0); speichen = k.spanne(k.mal(_betrag(k, _teilung(k, w, math.pi / 6)), d), .010, .016, 1, 0); nabe = k.math('LESS_THAN', d, .05); fl = k.spanne(k.math('SINE', k.plus(k.mal(w, 3.), k.mal(d, 9.))), -.2, .4, .012, .05)
    git = k.math('MAXIMUM', k.math('MAXIMUM', ringe, speichen), nabe); hell = (.62, .61, .56); c = k.mix(k.mal(in_, k.math('SUBTRACT', 1., git)), hell, k.vek(fl, fl, fl))
    schlitz = k.mal(k.math('GREATER_THAN', x, rad + .05), k.spanne(_betrag(k, _teilung(k, k.y, .045)), .20, .28, 1, 0)); c = k.mix(k.mal(schlitz, k.mal(k.math('GREATER_THAN', k.y, my - rad * .8), k.math('LESS_THAN', k.y, my + rad * .8))), c, (.05, .05, .045))
    c, r, nrm = K._altern(k, c, .5, .5, .08, .4, 0, SANDDRECK, 0, 0, None); k.fertig(c, r, k.relief(k.mal(in_, git), .8, .01, nrm))


def bildflaeche(name, datei, x0, y0, w, h, hell=.9, glas=0., dichte=1., rau=.55, seite=None, tint=None):
    """Ein gestelltes Bild auf einer Fläche, linke untere Ecke in (x0, y0). seite = z der Innenkante: quer zur Wand, von beiden Seiten richtig herum"""
    k = K._neu(name, tint, dichte)
    if seite is None:
        u = k.math('DIVIDE', k.math('SUBTRACT', k.x, x0), w)
    else:
        s = k.n('ShaderNodeSeparateXYZ'); k.setze(s.inputs[0], k.n('ShaderNodeNewGeometry').outputs['Normal']); re = k.math('GREATER_THAN', s.outputs[0], 0.); u = k.math('DIVIDE', k.math('SUBTRACT', k.z, seite), w); u = k.plus(k.mal(re, k.math('SUBTRACT', 1., u)), k.mal(k.math('SUBTRACT', 1., re), u))
    t = k.n('ShaderNodeTexImage', extension='EXTEND'); t.image = bpy.data.images.load(os.path.join(VORBILD, datei + '.png'), check_existing=True); k.setze(t.inputs[0], k.vek(u, k.math('DIVIDE', k.math('SUBTRACT', k.y, y0), h), 0.)); k.fertig(k.farbmal(t.outputs[0], (hell, hell, hell)), rau, None, glas=glas)


def faltentuch(name, farbe, farbe2=None, breite=.12, quer=True, dichte=.5):
    """Stoff mit feinem Gewebe, auf Wunsch gestreift"""
    k = K._neu(name, None, dichte); c = k.mix(k.spanne(_betrag(k, _teilung(k, k.y if quer else k.x, breite)), .24, .27), farbe, farbe2) if farbe2 else k.mix(0., farbe, farbe); c, r, nrm = K._altern(k, c, .95, .2, .10, 0, 0, STAUB, 0, 0, None); k.fertig(c, r, nrm)


F_ = lambda *x, **y: ('foto', x, y)
STOFFE = {   # Vorrat: jeder Satz nimmt sich, was er braucht
    'beton': F_('Concrete036', 2.2, farbe=(1.12, 1.06, .96), schmutz=.5, var=.14, streifen=.35, relief=.6, kante=.007, dreck=(.20, .16, .12), dichte=.42),
    'beton_d': F_('Concrete036', 2.2, farbe=(1.12, 1.06, .96), schmutz=.5, var=.14, streifen=.35, relief=.6, kante=.007, dreck=(.20, .16, .12), dichte=.3),
    'ziegel': F_('ziegelbild', 2.4, tint='wand', schmutz=.4, var=.10, streifen=.15, relief=2.2, kante=.004, dreck=STAUB, dichte=.80),
    'ziegel_d': F_('ziegelbild', 2.4, schmutz=.4, var=.10, streifen=.15, relief=2.2, kante=.004, dreck=STAUB, dichte=.34),
    'schal': ('schalung', (), dict(dichte=.62)), 'schal_s': ('schalung', (), dict(hoch=True, dichte=.62)), 'schal_d': ('schalung', (), dict(hoch=True, dichte=.36)),
    'putz': F_('plastered_wall', 2.0, tint='wand', hell=.80, schmutz=.45, var=.07, streifen=.2, relief=.7, kante=.008, dreck=SANDDRECK, dichte=.52),
    'putz_d': F_('plastered_wall', 2.0, tint='wand', hell=.80, schmutz=.45, var=.07, streifen=.2, relief=.7, kante=.008, dreck=SANDDRECK, dichte=.24),
    'putz_w': F_('Plaster003', 2.0, hell=.74, schmutz=.35, var=.05, streifen=.15, relief=.6, kante=.008, dreck=SANDDRECK, dichte=.55),
    'marmor': F_('Travertine009', 1.2, hell=.60, farbe=(1., .93, .79), schmutz=.5, var=.10, streifen=.25, relief=.4, kante=.006, rau_fest=.65, dreck=(.17, .14, .10), dichte=.65),
    'holz': F_('Wood051', .8, schmutz=.4, var=.12, streifen=.1, relief=.7, kante=.004, dreck=STAUB, abrieb=.3, abriebfarbe=(.42, .33, .24), dichte=.62),
    'holz_d': F_('Wood051', .8, schmutz=.4, var=.12, streifen=.1, relief=.7, kante=.004, dreck=STAUB, abrieb=.3, abriebfarbe=(.42, .33, .24), dichte=.28),
    'balken': F_('rough_wood', 1.2, hell=.15, farbe=(1., .82, .62), schmutz=.4, var=.12, relief=.8, kante=.006, dreck=STAUB, dichte=.6),
    'blech': F_('PaintedMetal012', 1.3, tint='akzent', hell=.70, schmutz=.45, var=.12, streifen=.3, relief=.6, kante=.003, dreck=(.18, .11, .06), dichte=.56),
    'gruen': F_('GlazedTerracotta001', .9, hell=.30, farbe=(.30, .72, .42), schmutz=.35, var=.16, streifen=.1, relief=.5, kante=.004, rau=.7, dreck=STAUB, dichte=.8),
    'lack': ('lack', ('PaintedWood009C', 1.1), dict(schmutz=.4, abrieb=.5, dichte=.75)),
    'lack_d': ('lack', ('PaintedWood009C', 1.1), dict(schmutz=.4, abrieb=.5, dichte=.32)),
    'alu': ('farbton', ((.42, .42, .41),), dict(rau=.4, schmutz=.35, var=.06, dichte=.45)),
    'eisen_a': ('farbton', ((.66, .66, .66),), dict(rau=.55, tint='akzent', schmutz=.3, var=.08, dichte=.6)),
    'innen_u': ('farbton', ((.13, .27, .27),), dict(rau=.4, schmutz=.35, var=.10, dichte=.32)),
    'innen_o': ('farbton', ((.56, .50, .38),), dict(rau=.85, schmutz=.35, var=.10, dichte=.32)),
    'estrich': ('farbton', ((.30, .26, .20),), dict(rau=.9, schmutz=.3, var=.16, dichte=.32)),
    'dunkel': ('farbton', ((.014, .012, .010),), dict(rau=.9, schmutz=0, var=0, dichte=.2)),
    'plastik': ('farbton', ((.64, .63, .58),), dict(rau=.5, schmutz=.5, var=.08, dichte=.42)),
    'schuessel': ('farbton', ((.60, .59, .56),), dict(rau=.5, schmutz=.45, var=.12, dichte=.4)),
    'fass': ('farbton', ((.035, .035, .04),), dict(rau=.45, schmutz=.4, var=.15, dichte=.36)),
    'rost': ('farbton', ((.23, .11, .055),), dict(rau=.9, schmutz=.2, var=.3, dichte=.5)),
    'sack': ('farbton', ((.50, .40, .25),), dict(rau=1., schmutz=.4, var=.14, dichte=.5)),
    'korn': ('farbton', ((.48, .30, .12),), dict(rau=1., schmutz=.3, var=.4, dichte=.5)),
    'schildrand': ('farbton', ((.10, .08, .06),), dict(rau=.6, schmutz=.3, var=.1, dichte=.3)),
    'markise_a': ('farbton', ((.60, .58, .54),), dict(rau=.95, tint='akzent', schmutz=.35, var=.12, dichte=.4)),
    'markise_w': ('farbton', ((.62, .57, .46),), dict(rau=.95, schmutz=.35, var=.12, dichte=.4)),
    'messing': ('blech', ((.62, .40, .125),), {}),
    'gold': ('farbton', ((.62, .44, .16),), dict(rau=.35, schmutz=.3, var=.12, dichte=.6)),
    'glas': ('glas', (), dict(vorhang=.35)), 'eisen': ('eisen', (), {}),
}


def stoffe(*namen):
    for n in namen:
        art, x, y = STOFFE[n]; ({'blech': blech, 'schalung': schalung}.get(art) or getattr(K, art))(n, *x, **y)


# ---------- Bauhilfen ----------
def netz(b, reihen, mat, ziel):
    """Fläche aus Punktreihen [[(x, y, z), ...], ...], in einem Stück abgewickelt; die Vorderseite schaut zum Punkt ziel"""
    P = np.array(reihen, float)
    def hin(P):
        s = 0.
        for j in range(len(P) - 1):
            for i in range(len(P[0]) - 1):
                n = np.cross(P[j + 1, i + 1] - P[j, i], P[j + 1, i] - P[j, i + 1]); s += np.sign(np.dot(n, np.array(ziel, float) - P[j:j + 2, i:i + 2].mean((0, 1))))
        return s
    if hin(P) < 0:
        P = P[:, ::-1]
    u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).mean(0))]); v = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]); o = b._insel()
    for j in range(len(P) - 1):
        for i in range(len(P[0]) - 1):
            q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]; pk = []
            for e in q:
                if not pk or min(np.linalg.norm(P[e] - P[f]) for f in pk) > 1e-4:
                    pk.append(e)
            if len(pk) > 2:
                b.flaeche([tuple(P[e]) for e in pk], mat, [(o + u[e[1]], v[e[0]]) for e in pk])


def platte(b, pkt, mat, ziel):
    """Ebenes Vieleck, dreht sich selbst zum Punkt ziel"""
    p = np.array(pkt, float); n = np.zeros(3)
    for i in range(len(p)):
        n += np.cross(p[i], p[(i + 1) % len(p)])
    b.flaeche([tuple(q) for q in (p if np.dot(n, np.array(ziel, float) - p.mean(0)) > 0 else p[::-1])], mat)


def kiste(b, x0, y0, z0, x1, y1, z1, mat, ohne='h'):
    b.quader(x0, y0, z0, x1, y1, z1, mat, ohne=ohne)


def hufeisen(w, yk, ueber=R(20), n=24):
    """Umriss eines Hufeisenbogens: der Kreis ist weiter als die Türöffnung und zieht sich am Kämpfer wieder ein"""
    r = w / 2 / math.cos(ueber); cy = yk + r * math.sin(ueber); return [(-w / 2, 0.), (w / 2, 0.)] + [(float(r * math.cos(t)), float(cy + r * math.sin(t))) for t in np.linspace(-ueber, math.pi + ueber, n + 1)]


def spitz(w, yk, hoch=1.15, n=20):
    """Leicht gespitzter Bogen (Kielbogen der Mamluken): zwei Kreisstücke, deren Mitten über die Achse hinaus rücken"""
    r = w / 2 * hoch; m = r - w / 2; e = math.acos(m / r); re = [(float(-m + r * math.cos(t)), float(yk + r * math.sin(t))) for t in np.linspace(0, e, n // 2 + 1)]; return [(-w / 2, 0.), (w / 2, 0.)] + re + [(-x, y) for x, y in re[-2::-1]]


def zwilling(w, yk, steg=.12, n=12):
    """Zwei Rundbögen nebeneinander als ein Umriss, in der Mitte bleibt Platz für ein Säulchen"""
    r = (w - steg) / 4; bo = lambda c: [(float(c + r * math.cos(t)), float(yk + r * math.sin(t))) for t in np.linspace(0, math.pi, n + 1)]; return [(-w / 2, 0.), (w / 2, 0.)] + bo(w / 2 - r) + bo(-w / 2 + r)


def laden(b, x0, x1, y0, y1, z0=.032, mat='lack', lam='lamellen'):
    """Ein Flügel eines Lamellenladens, flach vor der Wand"""
    d, r = .034, .055; b.quader(x0, y0, z0, x1, y1, z0 + d, mat, ohne='hv'); o = b._insel()   # Rahmen und Lamellen liegen in einer Ebene und in einem Stück im Bild: die Tiefe der Lamellen macht das Relief
    def q(xa, xb, ya, yb, m):
        b.viereck((xa, ya, z0 + d), (xb, ya, z0 + d), (xb, yb, z0 + d), (xa, yb, z0 + d), m, [(o + xa - x0, ya - y0), (o + xb - x0, ya - y0), (o + xb - x0, yb - y0), (o + xa - x0, yb - y0)])
    m = (y0 + y1) / 2; ys = (y0, y0 + r * 1.3, m - r * .6, m + r * .6, y1 - r, y1)
    for i in range(5):
        q(x0, x0 + r, ys[i], ys[i + 1], mat); q(x1 - r, x1, ys[i], ys[i + 1], mat); q(x0 + r, x1 - r, ys[i], ys[i + 1], lam if i % 2 else mat)


def laeden_paar(b, w, h, art):
    """offen: beide Flügel an der Wand; zu: beide in der Laibung; halb: einer zu, einer offen"""
    if art in ('zu', 'halb'):
        b.scheibe(bogen('gerade', -w / 2, w / 2, 0, h), -.10, 'dunkel'); laden(b, -w / 2 + .005, -.004, .01, h - .01, z0=-.075)
    if art == 'zu':
        laden(b, .004, w / 2 - .005, .01, h - .01, z0=-.075)
    if art == 'offen':
        laden(b, -w / 2 - w / 2, -w / 2 - .02, .02, h - .02)
    if art in ('offen', 'halb'):
        laden(b, w / 2 + .02, w, .02, h - .02)


def bank(b, w, mat='putz', y=0., aus=.06, ueber=.08, z=0., d=.07):
    b.quader(-w / 2 - ueber, y - d, z, w / 2 + ueber, y + .006, z + aus, mat, ohne='h')


def schiebefenster(b, x0, x1, y0, y1, z, mat='alu'):
    """Schiebefenster aus Aluminium: Rahmen, zwei Flügel hintereinander"""
    m = (x0 + x1) / 2; b.flaeche([(x0, y0, z - .05), (x1, y0, z - .05), (x1, y1, z - .05), (x0, y1, z - .05)], 'glas'); ring(b, x0, y0, x1, y1, .045, .045, .05, .045, z, z - .05, mat); b.quader(m - .035, y0 + .05, z - .05, m + .035, y1 - .045, z - .012, mat, ohne='hou')


def gurt(b, x0, x1, z1, y0, y1, t, mat, unten=True):
    """Leiste rund um einen Erker (vorn und an den Seiten), nur so tief wie sie vorsteht"""
    b.quader(x0, y0, 0, x1, y1, z1, mat, ohne='hou')
    for y, r in ((y1, 9),) + (((y0, -9),) if unten else ()):
        platte(b, [(x0, y, z1 - t), (x1, y, z1 - t), (x1, y, z1), (x0, y, z1)], mat, (0, y + r, 0))
        for a_, c_ in ((x0, x0 + t), (x1 - t, x1)):
            platte(b, [(a_, y, 0), (c_, y, 0), (c_, y, z1 - t), (a_, y, z1 - t)], mat, (0, y + r, 0))


def konsole(b, x, y, tief, hoch, mat, d=.04):
    """Dreieckige Stütze unter Erker oder Vordach: oben waagrecht von der Wand bis tief, unten an der Wand bei y - hoch"""
    A, B_, C = (0, y), (tief, y), (0, y - hoch); b.flaeche([(x - d, A[1], A[0]), (x - d, C[1], C[0]), (x - d, B_[1], B_[0])], mat); b.flaeche([(x + d, A[1], A[0]), (x + d, B_[1], B_[0]), (x + d, C[1], C[0])], mat); b.viereck((x - d, C[1], C[0]), (x + d, C[1], C[0]), (x + d, B_[1], B_[0]), (x - d, B_[1], B_[0]), mat)


# ---------- Wäsche ----------
def tuch(b, reihen, z, mat, falten=3, tief=.030, saat=1):
    """Hängender Stoff, von beiden Seiten zu sehen. reihen: [(y, x links, x rechts), ...] von oben nach unten; die Falten werden nach unten tiefer und sind alle verschieden"""
    g = random.Random(saat); n = falten * 2; aus = [g.uniform(.45, 1.) * (1 if i % 2 else -1) for i in range(n + 1)]; m = len(reihen); schief = g.uniform(-.03, .03); P = []
    for j, (y, xl, xr) in enumerate(reihen):
        t = j / (m - 1); P.append([(xl + (xr - xl) * i / n, y + (schief * (i / n - .5) * 2 + .012 * aus[i]) * t, z + tief * aus[i] * (.35 + .65 * t)) for i in range(n + 1)])
    P = np.array(P); netz(b, P, mat, P.mean((0, 1)) + (0, 0, 9)); netz(b, P - (0, 0, .006), mat, P.mean((0, 1)) - (0, 0, 9))


def kleid(b, art, x, y, z, mat, saat):
    """Ein Wäschestück, hängt mit der Oberkante in y"""
    T_ = lambda r, f=3, **kw: tuch(b, [(y - d, x + l, x + r_) for d, l, r_ in r], z, mat, f, saat=saat, **kw)
    if art == 'hemd':
        T_([(0, -.20, .20), (.30, -.21, .21), (.66, -.23, .23)], 2)
        for s in (-1, 1):
            tuch(b, [(y, x + (s * .19 if s > 0 else -.31), x + (s * .31 if s > 0 else -.19)), (y - .36, x + (.23 if s > 0 else -.35), x + (.35 if s > 0 else -.23))], z - .012, mat, 1, .018, saat + s)
    elif art == 'hose':
        T_([(0, -.19, .19), (.16, -.20, .20)], 2)
        for s in (-1, 1):
            tuch(b, [(y - .16, x + min(s * .01, s * .20), x + max(s * .01, s * .20)), (y - .95, x + min(s * .05, s * .19), x + max(s * .05, s * .19))], z, mat, 1, .026, saat + s)
    elif art == 'kleid':
        T_([(0, -.17, .17), (.35, -.20, .20), (1.18, -.32, .32)], 3)
        for s in (-1, 1):
            tuch(b, [(y, x + (.16 if s > 0 else -.30), x + (.30 if s > 0 else -.16)), (y - .52, x + (.24 if s > 0 else -.40), x + (.40 if s > 0 else -.24))], z - .012, mat, 1, .02, saat + s)
    elif art == 'laken':
        T_([(0, -.60, .60), (.45, -.58, .59), (1.05, -.60, .60)], 6, tief=.042)
    elif art == 'handtuch':
        T_([(0, -.21, .21), (.38, -.20, .21), (.74, -.21, .21)], 2)
    elif art == 'klein':
        T_([(0, -.13, .13), (.38, -.15, .15)], 2)


BREIT = {'hemd': .72, 'hose': .44, 'kleid': .82, 'laken': 1.24, 'handtuch': .46, 'klein': .32}


def waesche(name, vorn, hinten=(), **meta):
    """Zwei Leinen an Eisenarmen unter dem Fenster. vorn, hinten: [(Art, Stoff), ...]"""
    b = K.teil(name, 'anbau', **{'platz': 'fenster', 'hoehe': -.16, 'anteil': .045, 'geschosse': 'og', 'einmal': 1, **meta}); sa = sum(map(ord, name)); w = max(sum(BREIT[k] for k, _ in l) for l in (vorn, hinten) if l) / 2 + .05
    for x in (-w, w):
        b.quader(x - .012, -.012, 0, x + .012, .012, .56, 'eisen', ohne='h'); stange(b, (x, -.24, 0), (x, -.01, .36), .016, 'eisen')
    for z, l in ((.52, vorn), (.30, hinten)):
        if not l:
            continue
        ges = sum(BREIT[k] for k, _ in l); x = -ges / 2; d = lambda x: -.05 * (1 - (x / w) ** 2); stange(b, (-w, 0, z), (0, -.05, z), .010, 'eisen'); stange(b, (0, -.05, z), (w, 0, z), .010, 'eisen')
        for i, (art, m) in enumerate(l):
            x += BREIT[art] / 2; kleid(b, art, x, d(x) - .004, z, m, sa + i * 7); x += BREIT[art] / 2
    return b


# ---------- Technik an der Wand und auf dem Dach ----------
def schale(b, c, d, r, t, mat='schuessel', n=16):
    """Satellitenschüssel: gewölbte Schale, Rand um c, schaut in Richtung d; samt Arm zum Empfangskopf. Gibt den Halt hinten zurück"""
    c, d = np.array(c, float), np.array(d, float); d /= np.linalg.norm(d); e1 = np.cross(d, (0, 1, 0)); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1); kr = lambda q, s: [c + r * q * (math.cos(2 * math.pi * i / n) * e1 + math.sin(2 * math.pi * i / n) * e2) - d * s for i in range(n + 1)]
    sp = c - d * t; mitte = kr(.55, t * .70); rand = kr(1., 0.); netz(b, [[sp] * (n + 1), mitte, rand], mat, c + d * 9); netz(b, [[sp - d * .012] * (n + 1), [p - d * .012 for p in mitte], [p - d * .008 for p in rand]], mat, c - d * 9)
    kopf = c + d * r * .72 - np.array((0, r * .18, 0)); u_ = min(rand, key=lambda q: q[1]); stange(b, u_ - d * .01, kopf, .02, 'eisen'); b.quader(kopf[0] - .032, kopf[1] - .032, kopf[2] - .032, kopf[0] + .032, kopf[1] + .032, kopf[2] + .032, 'plastik'); return sp


def dach_schuessel(name, az, h=1.0, r=.48, **meta):
    b = K.teil(name, 'dach', **{'gewicht': 1, 'nur': 'flach', **meta}); w = R(az); d = np.array((math.sin(w) * .74, .67, math.cos(w) * .74)); sp = schale(b, np.array((0, h + .16, 0)) + d * .22, d, r, r * .22); b.quader(-.17, -.1, -.17, .17, .10, .17, 'beton_d', ohne='u'); stange(b, (0, .1, 0), (0, h, 0), .05, 'eisen', n=5); stange(b, (0, h - .02, 0), tuple(sp), .04, 'eisen'); return b


def dach_tank(name='dach_tank', fass=False, **meta):
    b = K.teil(name, 'dach', **{'gewicht': 1, 'nur': 'flach', **meta})
    if fass:   # schwarzes Fass auf Eisengestell
        b.dreh([(.40, .62), (.42, .66), (.42, 1.02), (.435, 1.04), (.42, 1.06), (.42, 1.48), (.34, 1.56), (.10, 1.60), (.10, 1.66), (.0, 1.66)], 0, 0, 14, 'fass')
        for sx in (-1, 1):
            for sz in (-1, 1):
                stange(b, (sx * .34, -.1, sz * .34), (sx * .30, .60, sz * .30), .045, 'rost')
        for s in (-1, 1):
            b.quader(-.36, .56, s * .29 - .02, .36, .61, s * .29 + .02, 'rost')
        stange(b, (.0, .72, .41), (.0, .72, .56), .035, 'eisen', n=4); stange(b, (.0, .73, .55), (.0, -.05, .55), .030, 'eisen', n=4)
    else:   # weißer Kunststofftank auf Betonsockel
        b.quader(-.62, -.1, -.62, .62, .42, .62, 'beton_d', ohne='u'); b.dreh([(.52, .42), (.55, .52), (.55, .80), (.535, .83), (.55, .86), (.55, 1.14), (.535, 1.17), (.55, 1.20), (.55, 1.46), (.47, 1.62), (.20, 1.71), (.18, 1.77), (.0, 1.77)], 0, 0, 16, 'plastik'); stange(b, (.42, .50, .42), (.60, .50, .60), .035, 'eisen', n=4); stange(b, (.60, .51, .60), (.60, -.05, .60), .030, 'eisen', n=4)
    return b


def eisenbuendel(b, x, y, z, rz, lang=.5, s=.09, mat='rost'):
    for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        o = (x + sx * s, y, z + sz * s); stange(b, o, (o[0] + (rz.random() - .5) * .16, y + lang + rz.random() * .5, o[2] + (rz.random() - .5) * .14), .024, mat)


def dach_tauben(name='dach_tauben', **meta):
    """Taubenschlag der Kairoer Dächer: bunter Bretterkasten hoch auf Stelzen"""
    b = K.teil(name, 'dach', **{'gewicht': .8, 'nur': 'flach', **meta})
    for sx in (-1, 1):
        for sz in (-1, 1):
            stange(b, (sx * 1.0, -.1, sz * 1.0), (sx * .85, 3.2, sz * .85), .09, 'holz_d', n=4)
    for p, q in (((-1, 1), (1, 1)), ((1, 1), (1, -1)), ((1, -1), (-1, -1)), ((-1, -1), (-1, 1))):
        stange(b, (p[0] * .97, .5, p[1] * .97), (q[0] * .88, 2.6, q[1] * .88), .05, 'holz_d'); stange(b, (p[0] * .92, 1.7, p[1] * .92), (q[0] * .92, 1.7, q[1] * .92), .05, 'holz_d')
    b.quader(-1.2, 3.2, -1.2, 1.2, 3.28, 1.2, 'holz_d'); b.quader(-1.0, 3.28, -1.0, 1.0, 4.45, 1.0, 'lack_d', ohne='uo'); b.quader(-1.12, 4.45, -1.12, 1.12, 4.52, 1.12, 'holz_d')
    for s in (-1, 1):
        for i in range(4):
            x = -.72 + i * .48; b.viereck((x - .09, 3.72, s * 1.004), (x + .09, 3.72, s * 1.004), (x + .09, 3.96, s * 1.004), (x - .09, 3.96, s * 1.004), 'dunkel') if s > 0 else b.viereck((x + .09, 3.72, s * 1.004), (x - .09, 3.72, s * 1.004), (x - .09, 3.96, s * 1.004), (x + .09, 3.96, s * 1.004), 'dunkel')
    return b


def dach_haus(name='dach_haus', wand='putz_d', tuer='blech', **meta):
    """Treppenhaus aufs Dach mit Tür und kleinem Fenster"""
    b = K.teil(name, 'dach', **{'gewicht': 1.5, 'nur': 'flach', **meta}); b.quader(-1.3, -.1, -1.1, 1.3, 2.25, 1.1, wand, ohne='uo'); b.quader(-1.38, 2.25, -1.18, 1.38, 2.37, 1.18, 'beton_d' if wand == 'putz_d' else wand); b.quader(-.46, 0, 1.1, .46, 1.96, 1.115, 'beton_d' if wand == 'putz_d' else wand, ohne='h'); b.viereck((-.40, 0, 1.118), (.40, 0, 1.118), (.40, 1.90, 1.118), (-.40, 1.90, 1.118), tuer)
    b.viereck((1.302, 1.2, .25), (1.302, 1.2, -.25), (1.302, 1.7, -.25), (1.302, 1.7, .25), 'dunkel'); return b


def dach_leine(name, liste, **meta):
    """Wäscheleine zwischen zwei Stangen auf dem Dach"""
    b = K.teil(name, 'dach', **{'gewicht': .8, 'nur': 'flach', **meta}); w = sum(BREIT[k] for k, _ in liste) / 2 + .15; x = -w + .15
    for s in (-1, 1):
        stange(b, (s * w, -.1, 0), (s * w, 1.95, 0), .05, 'eisen', n=4); b.quader(s * w - .16, -.1, -.16, s * w + .16, .06, .16, 'beton_d', ohne='u')
    stange(b, (-w, 1.90, 0), (0, 1.82, 0), .012, 'eisen'); stange(b, (0, 1.82, 0), (w, 1.90, 0), .012, 'eisen')
    for i, (art, m) in enumerate(liste):
        x += BREIT[art] / 2; kleid(b, art, x, 1.90 - .08 * (1 - (x / w) ** 2), 0, m, 40 + i); x += BREIT[art] / 2
    return b


def klima(name='anbau_klima', **meta):
    """Klimagerät auf zwei Winkeln unter dem Fenster: rundes Gitter, Schlitze, gedämmtes Rohr in die Wand. Braucht luefter('klima_v', -.19, .275, .20)"""
    b = K.teil(name, 'anbau', **{'platz': 'fenster', 'hoehe': -.72, 'anteil': .16, 'geschosse': 'og', 'fern': 1, 'einmal': 0, **meta}); b.quader(-.42, 0, .08, .42, .55, .34, 'plastik', ohne='v'); b.viereck((-.42, 0, .34), (.42, 0, .34), (.42, .55, .34), (-.42, .55, .34), 'klima_v')
    kr = lambda r: [(-.19 + r * math.cos(t), .275 + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]; b.zug([(.016, .341), (.006, .352), (0, .341)], kr(.20), 'plastik')
    for x in (-.32, .32):
        b.quader(x - .018, -.035, 0, x + .018, 0, .36, 'eisen', ohne='ho'); stange(b, (x, -.24, 0), (x, -.03, .26), .024, 'eisen')
    stange(b, (.42, .12, .20), (.52, .12, .20), .045, 'plastik', n=6); stange(b, (.50, .13, .20), (.52, .30, .10), .045, 'plastik', n=6); stange(b, (.52, .29, .11), (.52, .32, 0), .045, 'plastik', n=6); b.quader(.455, .255, 0, .585, .385, .014, 'plastik', ohne='h'); return b


def wandschuessel(name='anbau_schuessel', **meta):
    b = K.teil(name, 'anbau', **{'platz': 'grenze', 'hoehe': 1.5, 'anteil': .08, 'geschosse': 'og', 'vorn': 0, **meta}); sp = schale(b, (.0, .30, .74), (.45, .62, .64), .40, .10); b.quader(-.07, -.09, 0, .07, .09, .012, 'eisen', ohne='h'); stange(b, (0, 0, 0), (0, .0, .48), .04, 'eisen', n=4); stange(b, (0, 0, .47), tuple(sp), .035, 'eisen', n=4); return b


def fallrohr(name='anbau_rohr', mat='plastik', **meta):
    """Fallrohr an der Hausecke, geht von der Brüstung bis zum Boden durch"""
    b = K.teil(name, 'anbau', **{'platz': 'rand', 'dehnen': 1, 'anteil': .4, 'geschosse': 'eg', **meta}); stange(b, (0, 0, .085), (0, 3.0, .085), .085, mat, n=8)
    for y in (.4, 1.5, 2.6):
        b.quader(-.055, y - .018, 0, .055, y + .018, .05, 'eisen', ohne='h')
    return b


def laterne(name='anbau_laterne', mat='eisen', glas='glas', **meta):
    """Sechseckige Laterne an einem geschwungenen Arm"""
    b = K.teil(name, 'anbau', **{'platz': 'grenze', 'hoehe': 2.75, 'anteil': .09, 'geschosse': 'eg', **meta}); b.quader(-.05, -.16, 0, .05, .16, .016, mat, ohne='h'); pf = [(.0, .06), (.12, .16), (.28, .17), (.40, .08)]
    for (z0, y0), (z1, y1) in zip(pf, pf[1:]):
        stange(b, (0, y0, z0), (0, y1, z1), .024, mat, n=4)
    stange(b, (0, -.10, .0), (0, .13, .24), .016, mat); b.dreh([(.0, -.42), (.045, -.40), (.10, -.14), (.105, -.12)], 0, .40, 6, glas); b.dreh([(.112, -.125), (.125, -.10), (.055, -.01), (.022, .03), (.022, .09), (.0, .10)], 0, .40, 6, mat); b.dreh([(.0, -.47), (.05, -.42), (.052, -.395)], 0, .40, 6, mat); return b


# ---------- Ladenfronten ----------
def auslage(n, glas=0., dichte=.62, hell=.95):
    """Rückseite des Ladens mit dem gestellten Bild"""
    bildflaeche('b_' + n, 'a_' + n, -AW / 2, 0, AW, AH, hell=hell, glas=glas, dichte=dichte, rau=.55); b = K.teil('a_' + n, 'eg'); b.viereck((-AW / 2, 0, 0), (AW / 2, 0, 0), (AW / 2, AH, 0), (-AW / 2, AH, 0), 'b_' + n)


def schild(key, dichte=1., rand='schildrand'):
    """Ladenschild als flacher Kasten, Unterkante im Ursprung"""
    bildflaeche('sb_' + key, 's_' + key, -SB / 2, 0, SB, SHO, hell=.86, dichte=dichte, rau=.5); b = K.teil('s_' + key, 'eg'); b.viereck((-SB / 2, 0, .10), (SB / 2, 0, .10), (SB / 2, SHO, .10), (-SB / 2, SHO, .10), 'sb_' + key); b.quader(-SB / 2, 0, .0, SB / 2, SHO, .10, rand, ohne='hv')


def nische(b, w, h, tief, x0=None, unten='innen_u', oben='innen_o', grund='estrich', z=0., y0=0., yu=1.1):
    """Offener Ladenraum hinter einer Öffnung: Seitenwände mit Ölfarbe bis yu, Decke, Boden; hinten steht die Auslage"""
    x0 = -w / 2 if x0 is None else x0; x1 = x0 + w; zi = z - tief; m = ((x0 + x1) / 2, h / 2, 0)
    for x in (x0, x1):
        if unten == oben:
            platte(b, [(x, y0, zi), (x, y0, z), (x, h, z), (x, h, zi)], oben, (m[0], h / 2, (z + zi) / 2))
        else:
            platte(b, [(x, y0, zi), (x, y0, z), (x, yu, z), (x, yu, zi)], unten, (m[0], yu / 2, (z + zi) / 2)); platte(b, [(x, yu, zi), (x, yu, z), (x, h, z), (x, h, zi)], oben, (m[0], h / 2, (z + zi) / 2))
    platte(b, [(x0, y0, zi), (x1, y0, zi), (x1, y0, z), (x0, y0, z)], grund, (m[0], 9, zi)); platte(b, [(x0, h, zi), (x1, h, zi), (x1, h, z), (x0, h, z)], oben, (m[0], -9, zi)); yo = min(h, y0 + AH)
    if h > yo + .005:
        b.viereck((x0, yo, zi), (x1, yo, zi), (x1, h, zi), (x0, h, zi), oben)
    FRONT.setdefault(b.name, []).append((((x0, y0, zi), (x1, y0, zi), (x1, yo, zi), (x0, yo, zi)), (max(-AW / 2, -w / 2), 0, min(AW / 2, w / 2), yo - y0)))


def markise(name, y=2.36, z0=.17, tief=.95, fall=.40, w=2.44, volant=.17, streifen=10, ma='markise_a', mb='markise_w'):
    """Ausgefahrene Stoffmarkise mit Volant, Streifen als eigene Flächen: die eine Farbe nimmt der Laden an"""
    b = K.teil(name, 'eg'); s = w / streifen; y1, z1 = y - fall, z0 + tief
    for i in range(streifen):
        x0, x1, m = -w / 2 + i * s, -w / 2 + (i + 1) * s, ma if i % 2 else mb; o = b._insel(); l = math.hypot(tief, fall); uv = lambda q: [(o + u, v) for u, v in q]
        b.viereck((x0, y1, z1), (x1, y1, z1), (x1, y, z0), (x0, y, z0), m, uv([(0, 0), (s, 0), (s, l), (0, l)])); b.viereck((x1, y1 - .006, z1), (x0, y1 - .006, z1), (x0, y - .006, z0), (x1, y - .006, z0), m, uv([(s + .02, 0), (2 * s + .02, 0), (2 * s + .02, l), (s + .02, l)]))
        yu = y1 - volant; b.flaeche([(x0, yu + .03, z1), ((x0 + x1) / 2, yu, z1), (x1, yu + .03, z1), (x1, y1, z1), (x0, y1, z1)], m); b.flaeche([(x1, yu + .03, z1 - .006), ((x0 + x1) / 2, yu, z1 - .006), (x0, yu + .03, z1 - .006), (x0, y1, z1 - .006), (x1, y1, z1 - .006)], m)
    for x in (-w / 2 + .02, w / 2 - .02):
        stange(b, (x, y1 - .02, z1 - .02), (x, y - .42, .02), .022, 'eisen', n=4)
    b.quader(-w / 2, y - .03, .0, w / 2, y + .05, z0 + .02, 'alu', ohne='h'); return b


def obststand(name, teile, mats=('obst0', 'obst1')):
    """Schräge Kistenstände vor dem Laden. teile: [(x links, Bild-Nr.), ...]; Bildflächen obst0/1 sind 1.0 breit und reichen von y=.34 bis .74"""
    b = K.teil(name, 'eg')
    for x, i in teile:
        x1, zv, zh = x + .92, .92, .36; platte(b, [(x, .34, zv), (x1, .34, zv), (x1, .74, zh), (x, .74, zh)], mats[i], (x, 9, 5)); b.viereck((x, -.08, zv), (x1, -.08, zv), (x1, .36, zv), (x, .36, zv), 'holz_d')
        for s, q in ((-1, x), (1, x1)):
            platte(b, [(q, -.08, zv), (q, .36, zv), (q, .77, zh), (q, -.08, zh)], 'holz_d', (q + s, 0, .6))
    return b


def saecke(name, orte, mats=('korn',)):
    """Offene Säcke mit Ware, oben umgekrempelt"""
    b = K.teil(name, 'eg')
    for i, (x, z, r) in enumerate(orte):
        b.dreh([(r * .90, -.08), (r * 1.08, .12), (r * 1.0, .34), (r * 1.12, .37), (r * 1.10, .43), (r * .94, .44)], x, z, 11, 'sack'); b.dreh([(r * .95, .41), (r * .5, .49), (.0, .53)], x, z, 11, mats[i % len(mats)])
    return b


def stuehle(name, orte, holz='holz_d'):
    """Kaffeehausstühle und ein runder Blechtisch. orte: [(x, z, Drehung), ...]"""
    b = K.teil(name, 'eg')
    for x, z, w in orte:
        c, s = math.cos(R(w)), math.sin(R(w)); P = lambda u, y, v: (x + u * c + v * s, y, z - u * s + v * c)
        netz(b, [[P(-.19, .43, .19), P(.19, .43, .19)], [P(-.19, .43, -.19), P(.19, .43, -.19)]], holz, (x, 9, z)); netz(b, [[P(-.19, .39, .19), P(.19, .39, .19)], [P(-.19, .43, .19), P(.19, .43, .19)]], holz, P(0, .41, 9))
        for u in (-.17, .17):
            stange(b, P(u, -.08, .17), P(u, .42, .17), .034, holz, n=4); stange(b, P(u, -.08, -.17), P(u * .95, .86, -.21), .034, holz, n=4)
        for y in (.60, .78):
            for zz, zi in ((-.20, 9), (-.215, -9)):
                netz(b, [[P(-.17, y - .045, zz), P(.17, y - .045, zz)], [P(-.17, y + .045, zz), P(.17, y + .045, zz)]], holz, P(0, y, zi))
    return b


def nasenschild(name, datei, x, y=2.32, w=.66, h=.33, z0=.14, mat=None):
    """Nasenschild auf zwei Eisenarmen, die in der Wand stecken; gehört fest zu seinem Laden"""
    mat = mat or 'bn_' + datei; b = K.teil(name, 'eg'); platte(b, [(x - .02, y, z0), (x - .02, y, z0 + w), (x - .02, y + h, z0 + w), (x - .02, y + h, z0)], mat, (x - 9, y, z0)); platte(b, [(x + .02, y, z0), (x + .02, y, z0 + w), (x + .02, y + h, z0 + w), (x + .02, y + h, z0)], mat, (x + 9, y, z0)); b.quader(x - .02, y, z0, x + .02, y + h, z0 + w, 'schildrand', ohne='lr')
    for q in (y + .05, y + h - .05):
        b.quader(x - .012, q - .012, 0, x + .012, q + .012, z0 + .01, 'eisen', ohne='h')
    return b


# ---------- Vordächer ----------
def ziegeldach(b, x0, x1, yt, yw, tief, holz='holz', ziegel='gruen', teil=.17, sparren=.42):
    """Geschlossenes Vordach: Sparren, Schalung, Stirnbrett, darauf glasierte Mönch-und-Nonne-Ziegel mit runden Köpfen an der Traufe. yt Traufe, yw Anschluss an der Wand"""
    n = max(4, int(round((x1 - x0) / teil))); s = (x1 - x0) / n; k = (yw - yt) / tief; m = (x0 + x1) / 2; prof = [(0., .0), (.16, .0), (.20, .035), (.34, .068), (.5, .078), (.66, .068), (.80, .035), (.84, .0)]; xs = [(x0 + (i + u) * s, h) for i in range(n) for u, h in prof] + [(x1, 0.)]
    netz(b, [[(x, yt + h, tief) for x, h in xs], [(x, yw + h, 0) for x, h in xs]], ziegel, (m, yt + 9, tief + 4))
    for i in range(n):   # Köpfe der Mönche
        b.flaeche([(x0 + (i + u) * s, yt + h, tief) for u, h in ((.20, .0), (.80, .0), (.80, .035), (.66, .068), (.5, .078), (.34, .068), (.20, .035))], ziegel)
    b.quader(x0, yt - .09, tief - .025, x1, yt, tief, holz, ohne='o'); platte(b, [(x0, yt - .05, tief - .02), (x1, yt - .05, tief - .02), (x1, yw - .05, 0), (x0, yw - .05, 0)], holz, (m, -9, 0))
    for x, r in ((x0, -9), (x1, 9)):
        platte(b, [(x, yt - .09, tief), (x, yt + .002, tief), (x, yw + .002, 0), (x, yw - .09, 0)], holz, (x + r, yt, 0))
    j = max(2, int(round((x1 - x0) / sparren)))
    for i in range(j):
        x = x0 + .07 + (x1 - x0 - .14) * i / (j - 1); q = lambda z, d: (yt + (tief - z) * k - .05 - d)
        for dx in (-.03, .03):
            platte(b, [(x + dx, q(0, 0), 0), (x + dx, q(0, .09), 0), (x + dx, q(tief - .03, .075), tief - .03), (x + dx, q(tief - .03, 0), tief - .03)], holz, (x + dx * 99, yt, 0))
        platte(b, [(x - .03, q(0, .09), 0), (x + .03, q(0, .09), 0), (x + .03, q(tief - .03, .075), tief - .03), (x - .03, q(tief - .03, .075), tief - .03)], holz, (x, -9, 0))


def bretterdach(b, x0, x1, y, tief, fall=.16, holz='balken', zier='lack', d=.045):
    """Hölzernes Ladenvordach der Basare: Bretter auf Balken, vorn eine ausgesägte Zackenleiste, seitlich Streben"""
    m = (x0 + x1) / 2; v = [(x0, y - fall, tief), (x1, y - fall, tief), (x1, y, 0), (x0, y, 0)]; platte(b, v, holz, (m, 9, 9)); platte(b, [(x, q - d, z) for x, q, z in v], holz, (m, -9, 0))
    for x, r in ((x0, -9), (x1, 9)):
        platte(b, [(x, y - fall - d, tief), (x, y - fall, tief), (x, y, 0), (x, y - d, 0)], holz, (x + r, y, 0))
    n = int(round((x1 - x0) / .16)); s = (x1 - x0) / n; yo, yu = y - fall + .02, y - fall - .14
    for zz, r in ((tief + .012, 9), (tief - .010, -9)):   # Zackenleiste
        o = b._insel(); pk = []
        for i in range(n):
            q = [(x0 + i * s, yu + .055, zz), (x0 + (i + .5) * s, yu, zz), (x0 + (i + 1) * s, yu + .055, zz), (x0 + (i + 1) * s, yo, zz), (x0 + i * s, yo, zz)]; q = q if r > 0 else q[::-1]; b.flaeche(q, zier, [(o + (p[0] - x0) * (1 if r > 0 else -1) + (0 if r > 0 else x1 - x0), p[1] - yu) for p in q])
    b.quader(x0, yo - .001, tief - .010, x1, yo + .012, tief + .012, zier, ohne='hvu')
    for i in range(4):
        x = x0 + .10 + (x1 - x0 - .20) * i / 3
        for dx in (-.03, .03):
            platte(b, [(x + dx, y - d, 0), (x + dx, y - d - .09, 0), (x + dx, y - fall - d - .06, tief - .06), (x + dx, y - fall - d, tief - .06)], holz, (x + dx * 99, y, 0))
        platte(b, [(x - .03, y - d - .09, 0), (x + .03, y - d - .09, 0), (x + .03, y - fall - d - .06, tief - .06), (x - .03, y - fall - d - .06, tief - .06)], holz, (x, -9, 0))
    for x in (x0 + .10, x1 - .10):
        stange(b, (x, y - .62, .0), (x, y - fall - d - .05, tief - .14), .055, holz, n=4)


# ---------- Gitter und Balkone ----------
def eisenstab(b, x, y0, y1, z, mat, d=.016):
    b.stab((x, y0, z), (x, y1, z), d, mat)


def balkongitter(b, x0, x1, z1, y0, y1, mat='eisen_a', n=13):
    """Eisengeländer um eine Balkonplatte: Stäbe, Handlauf, unten ein Band aus Kreisen angedeutet durch zwei Holme"""
    for xa, za, xb, zb in ((x0, z1, x1, z1), (x0, 0, x0, z1), (x1, z1, x1, 0)):
        for y, d in ((y0 + .08, .022), (y1 - .16, .016), (y1, .038)):
            stange(b, (xa, y, za), (xb, y, zb), d, mat, n=4)
        l = abs(xb - xa) + abs(zb - za); m = max(3, int(round(n * l / (x1 - x0))))
        for i in range(m + (1 if za == zb else 0)):
            t = i / m if za == zb else (i + .5) / m; x, z = xa + (xb - xa) * t, za + (zb - za) * t; stange(b, (x, y0, z), (x, y1, z), .016, mat)


# ---------- Muqarnas ----------
def muqarnas(b, w, tief, y0, stufen, mat, kuppel, rippen=9, form=.55, n0=4, z0=0., ecken=None):
    """Stalaktitengewölbe in einer rechteckigen Nische (Öffnung w breit, tief tief, Vorderkante z0): Reihen spitzer Zellen, jede Reihe um eine halbe Zelle versetzt und weiter vorgezogen,
    darüber eine gerippte Halbkuppel. stufen: [(Höhe, Größe), ...]. Gibt den Umriss der Öffnung ab y0 zurück (rechts hinauf, links hinunter)"""
    r = w / 2; sg = lambda v, e: math.copysign(abs(v) ** e, v); J = len(stufen); n = 4 * (n0 + 2); um = [(r, y0)]
    def kurve(j, y, g, e, vor, fall):
        """Punkte einer Reihe von rechts vorn über hinten bis links vorn. An jeder vierten Stelle, von Reihe zu Reihe um eine halbe Zelle versetzt, hängt ein Zapfen vor"""
        aus = []
        for i in range(n + 1):
            p = math.pi * i / n; z = i % 4 == 2 * (j % 2) and 0 < i < n; q = g * (1 - (vor if z else 0)); aus.append((r * q * sg(math.cos(p), e), y - (fall if z else 0), z0 - tief * q * abs(math.sin(p)) ** e))
        return aus
    y, gr = y0, 1.; e_ = lambda j: form + (1 - form) * j / J; unten = kurve(0, y, 1., form, .14, 0.); m_ = n // 2
    for s, teil in ((1, unten[:m_ + 1]), (-1, unten[m_:])):   # die Nische ist eckig, die erste Reihe rund: die Zwickel dazwischen schauen nach unten
        platte(b, [*(teil if s > 0 else teil[::-1]), (0, y, z0 - tief), (s * r, y, z0 - tief)], ecken or mat, (s * r, y - 9, z0))
    for j, (h, naechst) in enumerate(stufen):
        mitte = kurve(j, y + h * .55, gr, e_(j), .085, 0.); oben = kurve(j + 1, y + h, naechst, e_(j + 1), .15, h * .52 if j + 1 < J else 0.); netz(b, [unten, mitte], mat, (0, y - .6, z0 + tief)); netz(b, [mitte, oben], mat, (0, y - 3, z0 + tief)); um += [(r * gr, y + h * .55), (r * naechst, y + h)]; y += h; gr = naechst; unten = oben
    nb, na = 5, rippen * 2; P = []
    for i in range(nb + 1):
        be = math.pi / 2 * (1 - i / nb); P.append([(r * gr * math.sin(be) * math.cos(al) * f, y + r * gr * 1.04 * math.sin(be) * math.sin(al) * f, z0 - tief * gr * math.cos(be) * f) for al, f in ((math.pi * q / na, 1. if q % 2 == 0 or i == 0 else 1.075) for q in range(na + 1))])
    P[0] = [(r * gr * math.cos(math.pi * q / na), y + r * gr * 1.04 * math.sin(math.pi * q / na), z0) for q in range(na + 1)]; netz(b, P, kuppel, (0, y, z0 + tief))
    for s, teil, q in ((1, unten[:m_ + 1], 0), (-1, unten[m_:][::-1], -1)):   # schmaler Ring zwischen letzter Reihe und Halbkuppel
        platte(b, [*teil, *[P[i][q] for i in range(nb, 0, -1)]], ecken or mat, (s * r, y - 9, z0))
    return um + [(x, yy) for x, yy, _ in P[0]] + [(-x, yy) for x, yy in um[::-1]]


# ---------- Kachelbare Flächen ----------
def verwaschen(x, weit):
    """Weichzeichnen mit Umlauf, weit als Anteil der Bildbreite"""
    n = x.shape[0]; f = np.fft.fftfreq(n)[:, None], np.fft.fftfreq(x.shape[1])[None]; g = np.exp(-2 * (math.pi * weit * n) ** 2 * (f[0] ** 2 + f[1] ** 2)); return np.real(np.fft.ifft2(np.fft.fft2(x, axes=(0, 1)) * g[:, :, None], axes=(0, 1))).astype(np.float32)


def wolken(n, oktaven, saat):
    """Kachelbares Rauschen 0..1: Summe aus Gittern mit den gegebenen Teilungen"""
    g = np.random.default_rng(saat); s = np.zeros((n, n), np.float32); ges = 0.
    for m, k in oktaven:
        q = g.random((m, m)); y = np.arange(n) / n * m; i = np.floor(y).astype(int); f = y - i; f = f * f * (3 - 2 * f); a_, b_ = i % m, (i + 1) % m
        z = (q[a_][:, a_] * (1 - f)[None] + q[a_][:, b_] * f[None]) * (1 - f)[:, None] + (q[b_][:, a_] * (1 - f)[None] + q[b_][:, b_] * f[None]) * f[:, None]; s += z.astype(np.float32) * k; ges += k
    return s / ges


ZB = 2.4   # Meter je Wiederholung des Kairoer Ziegelmauerwerks


def ziegelbild(n=1024):
    """Rohes Kairoer Ziegelmauerwerk, gerechnet: krumme Lagen, verschieden tief sitzende und verschieden gebrannte Ziegel, weit zurückliegende Fugen, hier und da übergequollener Mörtel, Staub auf jeder Ziegelkante.
    Gibt Farbe (linear) und Höhe in Metern zurück, Zeile 0 ist unten"""
    z = np.random.default_rng(11); m = ZB / n; sh, reihen = .075, 32; xx, yy = np.meshgrid((np.arange(n) + .5) * m, (np.arange(n) + .5) * m)
    Y = yy + (wolken(n, [(4, 1.), (9, .5)], 21) - .5) * .034 + (wolken(n, [(26, 1.), (60, .5)], 22) - .5) * .009; X = xx + (wolken(n, [(40, 1.), (90, .6)], 23) - .5) * .008
    q = np.floor(Y / sh).astype(int); f = Y - q * sh; q %= reihen; tief = np.zeros((n, n), np.float32); farb = np.zeros((n, n, 3), np.float32); d = np.zeros((n, n), np.float32)
    T = np.array([(.46, .185, .098), (.40, .150, .082), (.50, .225, .125), (.335, .130, .080), (.53, .275, .155), (.43, .175, .100), (.27, .115, .078)]) * (1., 1.05, .88)
    for i in range(reihen):
        ma = q == i; k = 20 if i % 6 == 3 else 10; g = np.sort((np.arange(k) + z.uniform(-.13, .13, k) + z.uniform(-.12, .12) + (.5 if i % 2 else 0)) * ZB / k % ZB); x = X[ma] % ZB; j = np.searchsorted(g, x) - 1; li = g[j % k]; ab = (x - li) % ZB; br = (g[(j + 1) % k] - li) % ZB
        u, o, s = z.uniform(.004, .009, k)[j % k], z.uniform(.004, .008, k)[j % k], z.uniform(.004, .008, k)[j % k]; kipp = z.uniform(-.0045, .0045, k)[j % k] * (ab / br - .5) * 2; h_ = f[ma] + kipp
        d[ma] = np.minimum(np.minimum(h_ - u, sh - o - h_), np.minimum(ab - s, br - s - ab)); tief[ma] = z.uniform(-.006, .004, k)[j % k] + z.uniform(-.004, .004, k)[j % k] * (ab / br - .5) * 2; to = T[z.choice(7, k, p=[.24, .2, .16, .13, .09, .12, .06])] * z.uniform(.86, 1.12, (k, 1)); farb[ma] = to[j % k]
    ecke = (wolken(n, [(70, 1.), (150, .8)], 24) - .5) * .012; st = np.clip((d + ecke * .8) / .0035, 0, 1); st = st * st * (3 - 2 * st); quell = np.clip((wolken(n, [(7, .5), (24, 1.), (52, .6)], 25) - .60) * 11, 0, 1) * np.clip(1 - (d - .004) / .014, 0, 1)   # Mörtel, der über die Kante quillt
    korn = wolken(n, [(256, 1.), (512, 1.)], 26); grob = wolken(n, [(90, 1.), (200, .7)], 27); H = st * (.019 + tief + (grob - .5) * .005) + (1 - st) * (.002 + (grob - .5) * .007); mo = np.maximum(1 - st, quell); H = H + quell * (.017 - H + (grob - .5) * .006) * .85
    c = farb * (.80 + .40 * korn)[:, :, None] * (.84 + .32 * grob)[:, :, None]; c = c * (1 - mo)[:, :, None] + (np.array((.335, .280, .205)) * (.72 + .5 * grob)[:, :, None]) * mo[:, :, None]
    oben = H - np.roll(H, -3, 0); unten_ = H - np.roll(H, 3, 0); staub = np.clip(oben / .008, 0, 1) * .55 + np.clip((wolken(n, [(3, 1.), (8, .8), (21, .6)], 28) - .30) * 1.5, 0, 1) * (.24 + .16 * grob); ver = lambda a, w: verwaschen(a[:, :, None], w)[:, :, 0]; nah = ver(H, .0035)      # Staub liegt auf den Oberkanten und als Schleier auf ganzen Flecken
    c = c * (1 - staub)[:, :, None] + np.array((.47, .345, .225)) * staub[:, :, None]; c = c * (1 - np.clip((nah - H) / .010, 0, 1) * .62 - np.clip((np.roll(H, -4, 0) - H) / .014, 0, 1) * .30)[:, :, None]; return np.clip(c, .01, 1).astype(np.float32), H.astype(np.float32)


def ziegelvorlage():
    """Legt das Mauerwerk als Vorlage für die Bauteile ab, damit Laibungen, Ausmauerungen und Dachmauern dasselbe Bild tragen wie die Wand"""
    if PROBE == '2':
        return
    c, h = ziegelbild(); os.makedirs(VORBILD, exist_ok=True); schreibe(os.path.join(VORBILD, 'zb_color.png'), nach_srgb(c).astype(np.float32)); schreibe(os.path.join(VORBILD, 'zb_disp.png'), np.repeat(np.clip(h / .03 + .15, 0, 1)[:, :, None], 3, 2)); alt = K._tex
    K._tex = lambda tex, karte: alt(tex, karte) if tex != 'ziegelbild' else os.path.join(VORBILD, 'zb_%s.png' % karte) if karte in ('color', 'disp') else None


def ziegelkachel(schluessel='ziegel'):
    if REGELN or PROBE and not os.environ.get('RAMPE_KACHELN'):
        return
    c, h = ziegelbild(); m = ZB / len(h); gy, gx = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * m), (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * m); v = np.stack((-gx * .85, -gy * .85, np.ones_like(h)), 2); d = K.name + '_k_' + schluessel; c = nach_srgb(c).astype(np.float32)
    schreibe(os.path.join(K.aus, d + '_c.webp'), c, 88); schreibe(os.path.join(K.aus, d + '_c_k.webp'), halb(c), 86); schreibe(os.path.join(K.aus, d + '_n.webp'), (v / np.linalg.norm(v, axis=2, keepdims=True) * .5 + .5).astype(np.float32), 92); K.kacheln[schluessel] = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'breite': ZB, 'n': d + '_n.webp'}


def kachel(schluessel, tex, breite, hell=None, farbe=(1, 1, 1), orm=False, n=1024, stapel=False, ruhig=0., bunt=1., relief=1., kontrast=1., quader=None, malen=None, alt=1.):
    """Kachelbares Wandbild <kit>_k_<schlüssel>. stapel: Fotos, die doppelt so breit wie hoch sind, zweimal übereinander; ruhig: nimmt große Flecken zurück; bunt: Sättigung; relief: Stärke der Normalen; kontrast: Helligkeitsunterschiede im Foto;
    quader = (Schichthöhe, Steinlänge, Fuge, [Farben je Schicht], Streuung): Mauerwerk rechnen, das Foto gibt nur die Oberfläche; alt: Stärke von Flecken, Löchern und Ausbrüchen im gerechneten Stein; malen(lin, n): eigene Nacharbeit"""
    if REGELN or PROBE and not os.environ.get('RAMPE_KACHELN'):
        return
    def hol(karte, daten):
        p = K._tex(tex, karte)
        if not p:
            return None
        x = lade(p, n, daten)[:, :, :3]
        return np.concatenate([x.reshape(n // 2, 2, n, 3).mean(1)] * 2, 0) if stapel else x
    lin = von_srgb(hol('color', False))
    if ruhig:
        lin = lin * (lin.reshape(-1, 3).mean(0) / np.maximum(verwaschen(lin, .035), .01)) ** ruhig
    if bunt != 1:
        g = lin.mean(2, keepdims=True); lin = g + (lin - g) * bunt
    if hell:
        lin = lin / np.maximum(lin.reshape(-1, 3).mean(0), .02) * hell
    if kontrast != 1:
        m_ = lin.reshape(-1, 3).mean(0); lin = np.maximum(m_ + (lin - m_) * kontrast, .01)
    lin = lin * np.array(farbe, np.float32); nm = hol('normal', True); v = None if nm is None else nm * 2 - 1
    if v is not None:
        v[:, :, :2] *= relief
    if quader:   # Bild von unten nach oben: Zeile 0 ist y = 0
        sh, sl, fu, farben_, st = quader; z = np.random.default_rng(5); m = breite / n; y = (np.arange(n) + .5) * m; x = y.copy(); rh = int(round(breite / sh)); lin2 = lin / lin.reshape(-1, 3).mean(0); hoch = np.zeros((n, n), np.float32); farb = np.zeros((n, n, 3), np.float32); aus = wolken(n, [(31, 1.), (71, .8), (150, .5)], 8)   # ausgebrochene Kanten
        for r_ in range(rh):
            ze = (y >= r_ * sh) & (y < (r_ + 1) * sh); k_ = int(round(breite / sl)); gr = np.sort((np.arange(k_) + z.uniform(-.22, .22, k_) + (.5 if r_ % 2 else 0)) * sl % breite); dy = np.minimum(y[ze] - r_ * sh, (r_ + 1) * sh - y[ze])[:, None]; dx = np.min(np.abs((x[None] - gr[:, None] + breite / 2) % breite - breite / 2), 0)[None]; i = np.searchsorted(gr, x) % k_
            ton = z.uniform(1 - st, 1 + st, (k_, 1)) * (1 + z.uniform(-st * .25, st * .25, (k_, 1)) * np.array((.2, .5, 1.))); farb[ze] = (np.array(farben_[r_ % len(farben_)]) * ton)[i][None]; d = np.minimum(dy, dx) - .55 * alt * fu * np.clip((aus[ze] - .44) * 6, 0, 1); hoch[ze] = d / fu
        fl = wolken(n, [(5, 1.), (11, .7), (29, .5), (90, .35)], 3); korn = wolken(n, [(130, .7), (256, 1.), (512, .8)], 13); loch = np.clip((wolken(n, [(64, .6), (128, 1.), (256, .7)], 17) - .665) * 14, 0, 1) * np.clip((wolken(n, [(4, 1.), (9, .8)], 19) - .40) * 5, 0, 1)   # Flecken, Korn, Verwitterungslöcher in Nestern
        fuge = 1 - np.clip(hoch, 0, 1); lin = farb * (.45 + .55 * lin2) * ((1 + .44 * alt * (fl - .5)) * (.80 + .40 * korn) * (1 - min(.7, .45 * alt) * loch))[:, :, None]; lin = lin * (1 - .62 * fuge ** 1.4)[:, :, None] + np.array((.30, .24, .16)) * (.30 * fuge ** 1.4)[:, :, None]; hoch = np.clip(hoch, 0, 1) + korn * .22 - loch * .5
        gy, gx = np.gradient(hoch * .010 / m); v = np.zeros((n, n, 3), np.float32) + (0, 0, 1) if v is None else v * (1, 1, 1); v[:, :, 0] -= gx * .9; v[:, :, 1] -= gy * .9
    if malen:
        lin = malen(lin, n)
    c = nach_srgb(np.clip(lin, 0, 1)).astype(np.float32); d = K.name + '_k_' + schluessel; schreibe(os.path.join(K.aus, d + '_c.webp'), c, 88); schreibe(os.path.join(K.aus, d + '_c_k.webp'), halb(c), 86); e = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'breite': breite}
    if v is not None:
        schreibe(os.path.join(K.aus, d + '_n.webp'), (v / np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-6) * .5 + .5).astype(np.float32), 92); e['n'] = d + '_n.webp'
    if orm:
        o = np.ones((n, n, 3), np.float32)
        for i, karte in enumerate(('ao', 'rough')):
            q = hol(karte, True)
            if q is not None:
                o[:, :, i] = q[:, :, 0]
        o[:, :, 1] = np.maximum(o[:, :, 1], .82); o[:, :, 2] = 0; schreibe(os.path.join(K.aus, d + '_orm.webp'), o, 90); e['orm'] = d + '_orm.webp'
    K.kacheln[schluessel] = e


def dachstaub(saat, kies=.25, flicken=0, naht=0):
    """Kleinteiliger Schmutz auf Flachdächern: Staubfahnen, Kies in Nestern, Zementflicken mit weichem Rand, geflickte Nähte statt immer derselben großen Wolken"""
    def malen(lin, n):
        w1, w2 = wolken(n, [(9, 1.), (23, .9), (61, .7), (170, .5)], saat), wolken(n, [(128, 1.), (256, .9)], saat + 1); nest = np.clip((wolken(n, [(7, 1.), (17, .8)], saat + 2) - .48) * 5, 0, 1); f = (.78 + .44 * w1) * (1 - kies * nest * np.clip((w2 - .58) * 7, 0, 1)); lin = lin * f[:, :, None]; st = np.clip((w1 - .52) * 5, 0, 1)[:, :, None] * .35; lin = lin * (1 - st) + np.array((.62, .52, .38), np.float32) * lin.mean() / .55 * st; g = np.random.default_rng(saat); X, Y = np.meshgrid(np.arange(n), np.arange(n)); rand = (wolken(n, [(40, 1.), (110, .7)], saat + 3) - .5) * n * .05
        for _ in range(flicken):
            x, y, a_, b_ = g.integers(0, n), g.integers(0, n), g.integers(n // 40, n // 12), g.integers(n // 40, n // 12); d = np.maximum(np.abs((X - x + n / 2) % n - n / 2) - a_, np.abs((Y - y + n / 2) % n - n / 2) - b_) + rand; lin = lin * (1 + (g.uniform(.82, 1.14) - 1) * np.clip(-d / (n * .004), 0, 1))[:, :, None]
        for i in range(naht):   # Bahnen aus Zementschlämme oder Teer über den Rissen
            d = np.abs((Y - (i + .5) * n / naht + rand * 1.2 + n / 2) % n - n / 2); lin = lin * (1 - .30 * np.clip((n * .010 - d) / (n * .003), 0, 1))[:, :, None]
        return lin
    return malen


# ---------- Abschluss ----------
DACH = lambda farben, kamine, zweite=None, **kw: {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'dach', 'farben': farben, 'kamine': kamine, 'attika': ATT, 'flecken': .2, 'flechten': 0, **({'kacheln': [zweite]} if zweite else {}), **kw}
T = lambda name, **anders: (name, anders)
DACHTEILE = lambda **g: [T(n, gewicht=w) for n, w in g.items()]


def abschluss(laeden_, probefarbe=('#5b3d26', '#d8c4a0')):
    """laeden_: {Name: (Front, Auslage, Schild, [Zutaten], Gewicht, Wort)} -> Angaben und Netze aller Teile (gebacken oder von der letzten Vorlage)"""
    ge = [('laden_' + n, 'front_' + f, 'a_' + au, 's_' + s if s else None, extra, {'gewicht': g, 'wort': w, 'vorn': 1}) for n, (f, au, s, extra, g, w) in laeden_.items()]
    if PROBE == '1':   # Probebild in den Farben des Spiels: Hausfarbe und Akzent kommen sonst erst dort dazu
        for m in K.mats.values():
            f = {'akzent': probefarbe[0], 'wand': probefarbe[1]}.get(m['tint'])
            for nd in list(m['mat'].node_tree.nodes) if f else ():
                if nd.type == 'BSDF_PRINCIPLED' and nd.inputs['Base Color'].is_linked:
                    t_ = m['mat'].node_tree; mu = t_.nodes.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1.; mu.inputs[7].default_value = (*von_srgb(np.array([int(f[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)).tolist(), 1); t_.links.new(nd.inputs['Base Color'].links[0].from_socket, mu.inputs[6]); t_.links.new(mu.outputs[2], nd.inputs['Base Color'])
    if PROBE:   # og_* in RAMPE_NUR meint alle Teile mit diesem Anfang
        os.environ['RAMPE_NUR'] = '/'.join(','.join(t.name for t in K.teile if any(fnmatch.fnmatch(t.name, m) for m in g.split(','))) for g in (os.environ.get('RAMPE_NUR') or '*').split('/')); pruefen(K, a, K.name + '_')
    K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1])); marke = K.name + '_alle'
    return lade_vorlage(K, marke) if REGELN else backe_mit_laeden(K, marke, ge, FRONT, ('front_', 's_', 'a_', 'x_'), YS)
