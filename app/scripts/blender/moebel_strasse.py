# Leben auf asiatischen Straßen: Mopeds (stehend und mit Fahrern), Fahrradrikscha, Händlerrad, Garküche, Ware vor den Läden, Schilder, Markisen. Dazu als eigenes Buch die Pferdekutsche.
# Aufruf über moebel.py mit dem Namen des Buchs. Figuren aus der Rocketbox-Sammlung (MIT), Schriften und Schilder selbst gesetzt (keine echten Marken und Läden).
import os, math
import numpy as np
from mathutils import Vector, Matrix
import moebel_lib as B
from moebel_lib import *
import moebel_mensch as H

MATS.update({
    'mo_rot': (None, 1, (.40, .012, .014), False, .24, .1, 0), 'mo_blau': (None, 1, (.012, .045, .2), False, .24, .1, 0), 'mo_weiss': (None, 1, (.72, .72, .70), False, .26, .05, 0), 'mo_schwarz': (None, 1, (.018, .018, .021), False, .22, .1, 0), 'mo_silber': (None, 1, (.33, .34, .36), False, .3, .4, 0),
    'leder': ('Fabric076', .22, (.10, .10, .105), False, .62, 0, 0), 'lederbraun': ('Fabric076', .22, (.30, .13, .06), False, .6, 0, 0), 'lampe': (None, 1, (.46, .49, .5), False, .08, .1, 0), 'motor': ('Metal046B', .5, (.55, .56, .58), False, .5, .5, 0), 'chrom': ('Metal061C', .8, (1.0, 1.02, 1.05), False, .2, .9, 0), 'glut': (None, 1, (.02, .02, .021), False, .7, 0, 0),
    'schutzmaske': ('Fabric062', .3, (.42, .62, .75), False, .9, 0, 0), 'karton': ('plywood', 1.2, (.85, .66, .46), False, .9, 0, 0), 'alu': ('Metal061C', .5, (.95, .97, 1.0), False, .35, .7, 0), 'bambus': ('bamboo_wall_02', .6, (1.0, .85, .6), False, .75, 0, 0), 'korb': ('thatch_roof_angled', .35, (1.9, 1.5, .95), False, .9, 0, 0),
    'kistenrot': ('Paint001', .7, (.62, .035, .03), False, .5, 0, 0), 'kistengelb': ('Paint001', .7, (.85, .55, .05), False, .5, 0, 0), 'kistenblau': ('Paint001', .7, (.03, .12, .42), False, .5, 0, 0), 'plaste_rot': (None, 1, (.62, .05, .04), False, .4, 0, 0), 'plaste_blau': (None, 1, (.04, .17, .5), False, .4, 0, 0), 'plaste_gruen': (None, 1, (.06, .33, .14), False, .4, 0, 0), 'plaste_rosa': (None, 1, (.72, .2, .32), False, .4, 0, 0), 'flasche': (None, 1, (.25, .42, .62), False, .15, 0, 0),
    'rosa': (None, 1, (.78, .22, .34), False, .6, 0, 0), 'lila': (None, 1, (.33, .13, .45), False, .6, 0, 0), 'weissblume': (None, 1, (.86, .84, .74), False, .6, 0, 0), 'kraut': (None, 1, (.10, .24, .035), False, .7, 0, 0), 'frittiert': ('Ground067', .25, (1.15, .62, .24), False, .7, 0, 0), 'fleisch': ('Ground067', .25, (.95, .28, .2), False, .4, 0, 0), 'reis': (None, 1, (.82, .8, .72), False, .8, 0, 0),
    'kutsche': ('Paint001', .8, (.022, .024, .028), False, .22, .1, 0), 'kutschrot': ('Paint001', .8, (.30, .018, .014), False, .3, .1, 0),
})
def start(A):
    H.ORDNER, H.LEBEN, B.BILDORDNER = A[5], A[6], A[7]
    for f in os.listdir(A[7]): B.BILDER[os.path.splitext(f)[0]] = (f, .85 if f[:2] in ('m_', 'st', 'j_f') or f.startswith('j_f') else .4, 0, 0, False)
SAND = ('Female_Adult_01', 'Female_Adult_03')

# ---------- Moped ----------
def bogen(s, yc, zc, Rr, a0, a1, w, m, M, n=10, hoch=.022):
    """Schutzblech: gewölbter Streifen über dem Rad, Winkel in Grad, 90 ist oben, 0 hinten"""
    n = n if s.fein else 3; q = 5 if s.fein else 3; V = []; F = []
    for k in range(n + 1):
        a = math.radians(lerp(a0, a1, k / n))
        for j in range(q): t = j / (q - 1) * 2 - 1; r = Rr - hoch * t * t * 1.6; V.append(M @ Vector((w * t, yc + r * math.cos(a), zc + r * math.sin(a))))
    for k in range(n):
        for j in range(q - 1): F.append([k * q + j, (k + 1) * q + j, (k + 1) * q + j + 1, k * q + j + 1])
    s._netz(V, F, m)
    if s.fein: s._netz([v - (M.to_3x3() @ Vector((0, 0, .004))) for v in V], [f[::-1] for f in F], 'schwarz')
def schale(s, reihen, m, M, dick=.03, n=7, hinten='schwarz'):
    """Beinschild: Reihen (y, z, halbe Breite, Rücksprung am Rand), vorn m, hinten dunkler Kunststoff"""
    n = n if s.fein else 3; k = len(reihen); V = []; F = []
    for e in (0, 1):
        for y, z, w, b in reihen:
            for j in range(n): t = j / (n - 1) * 2 - 1; V.append(M @ Vector((w * (1 - .03 * e) * t, y + b * t * t + dick * e * (1 - .6 * t * t), z)))
    G = lambda e, i, j: (e * k + i) * n + j
    for i in range(k - 1):
        for j in range(n - 1): F.append([G(0, i, j), G(0, i, j + 1), G(0, i + 1, j + 1), G(0, i + 1, j)]); 
    f0 = len(F)
    for i in range(k - 1):
        for j in range(n - 1): F.append([G(1, i, j), G(1, i + 1, j), G(1, i + 1, j + 1), G(1, i, j + 1)])
    for i in range(k - 1): F.append([G(0, i, 0), G(0, i + 1, 0), G(1, i + 1, 0), G(1, i, 0)]); F.append([G(0, i, n - 1), G(1, i, n - 1), G(1, i + 1, n - 1), G(0, i + 1, n - 1)])
    for j in range(n - 1): F.append([G(0, k - 1, j), G(0, k - 1, j + 1), G(1, k - 1, j + 1), G(1, k - 1, j)]); F.append([G(0, 0, j), G(1, 0, j), G(1, 0, j + 1), G(0, 0, j + 1)])
    if G(0, 1, 0) and (V[n] - V[0]).cross(V[1] - V[0]).dot(M.to_3x3() @ Vector((0, 1, 0))) < 0: F = [f[::-1] for f in F]
    s._netz(V, F, [m] * f0 + [hinten] * (len(F) - f0))
def rad_moped(s, y, Rr, breit, M, speichen=True, bremse='motor', v=1):
    f = s.fein; Q = M @ T(0, y, Rr); i = s.zahl(); s.ring((0, 0, 0), (1, 0, 0), Rr - breit, (breit, breit * 1.05), 'gummi', 22 if v else 16, 6 if v else 5, Q)
    if not f: s.dreh([(Rr * .72, -.02), (Rr * .72, .02)], 'motor', 8, Q @ R(90, 'Y')); return
    s.ring((0, 0, 0), (1, 0, 0), Rr - breit * 1.95, (.007, breit * .72), 'chrom' if speichen else 'motor', 22 if v else 14, 4, Q); s.stab((-.07, 0, 0), (.07, 0, 0), .014, .014, 'zink', 6, M=Q); s.dreh([(.035, -.045), (.062, -.05), (.066, .03), (.04, .045)], bremse, 10, Q @ R(90, 'Y'))
    if speichen:
        for k in range(16 if v else 10): a = 2 * PI * k / (16 if v else 10); q = (-1) ** k; b = a + .5 * (-1) ** (k // 2); s.rohr([(.03 * q, .055 * math.cos(b), .055 * math.sin(b)), (.004 * q, (Rr - breit * 2) * math.cos(a), (Rr - breit * 2) * math.sin(a))], .0024, 'chrom', 3, Q, zu=(False, False))
    else:
        for k in range(5): a = 2 * PI * k / 5; c = Vector((0, math.cos(a), math.sin(a))); p = Vector((0, -math.sin(a), math.cos(a))); s.rohr([c * .05 + p * .012, c * (Rr - breit * 2) + p * .03], .012, 'motor', 4, Q, zu=(False, False)); s.rohr([c * .05 - p * .012, c * (Rr - breit * 2) - p * .03], .012, 'motor', 4, Q, zu=(False, False))
def lampen(s, M, y, z, w, h, m='lampe', dick=.03): s.schlauch([(0, y - dick, z, w * .72, h * .72), (0, y - dick * .4, z, w * .95, h * .95), (0, y + .02, z + .004, w, h)], m, 12, M, 2.6)
def lenker(s, M, kopf, breite=.33, griff=.12, spiegel=True, m='schwarz'):
    """Lenkerrohr, Griffe, Hebel, Spiegel. kopf: Mitte (y, z)"""
    y, z = kopf; i = s.zahl(); s.rohr([(0, y, z), (.1, y + .005, z + .012), (.2, y + .03, z + .03), (breite, y + .085, z + .025)], .011, 'zink' if s.fein else 'schwarz', 6, M, rund=2); s.rohr([(breite - griff, y + .052, z + .028), (breite + .012, y + .088, z + .025)], .017, 'gummi', 8, M)
    if s.fein: s.rohr([(breite - griff - .02, y + .03, z + .028), (breite - griff + .02, y + .0, z + .02), (breite - .01, y + .03, z + .012)], .0045, 'chrom', 4, M); s.box(breite - griff - .045, breite - griff - .008, y + .015, y + .06, z + .01, z + .05, 'schwarz', M, fase=.006)
    if spiegel: s.rohr([(.2, y + .03, z + .03), (.235, y - .01, z + .11), (.285, y - .02, z + .17)], .005, 'schwarz', 4, M, rund=2); s.dreh([(.001, -.012), (.038, -.01), (.047, 0), (.047, .006)], 'schwarz', 10, M @ T(.30, y - .015, z + .205) @ R(-84, 'X'), zu=(False, False)); s.dreh([(.044, .0055), (.001, .0056)], 'stahl', 10, M @ T(.30, y - .015, z + .205) @ R(-84, 'X'), zu=(False, False))
    s.kopie(i, M @ Matrix.Scale(-1, 4, (1, 0, 0)) @ M.inverted())
def underbone(s, M, lack='lack', schild='kz1', v=1, staender=True, spiegel=True, korb=False, traeger=True, heck=None, sitz='leder'):
    """Moped mit Durchstieg, wie es in Vietnam am häufigsten fährt: schmale 17-Zoll-Räder, Beinschild, schmales Heck. Eigene Form. Fährt nach -y"""
    f = s.fein; Rr = .285; yv, yh = -.63, .59; rad_moped(s, yh, Rr, .034, M, v=v); rad_moped(s, yv, Rr, .03, M, v=v)
    i = s.zahl(); s.rohr([(.062, yv, Rr), (.06, -.545, .53)], .014, 'zink', 6, M); s.rohr([(.06, -.55, .5), (.05, -.45, .80)], .019, 'schwarz', 6, M); s.rohr([(.075, yh, Rr), (.095, .5, .62)], .013, 'chrom', 6, M)   # Gabel, Federbein
    if f: [s.ring((.077 + .003 * k, yh - .014 * k * 1.0 - .02, Rr + .07 + .04 * k), (.05, -.26, 1), .022, .0055, 'chrom', 8, 4, M) for k in range(6 if v else 4)]
    s.box(.052, .074, .02, yh + .05, Rr - .025, Rr + .02, 'schwarz', M, fase=.006); s.kopie(i, M @ Matrix.Scale(-1, 4, (1, 0, 0)) @ M.inverted())
    bogen(s, yv, Rr, .322, 28, 158, .056, lack, M, 9); bogen(s, yh, Rr, .335, -8, 92, .062, 'schwarz', M, 7)
    s.box(-.05, .05, .84, .86, .28, .42, 'schwarz', M @ T(0, 0, 0), ohne='') if f else None
    # Motor liegend, Auspuff rechts, Kettenkasten links
    s.schlauch([(0, -.27, .36, .045, .045), (0, -.12, .35, .07, .065), (0, .0, .335, .095, .085), (0, .16, .335, .09, .085), (0, .24, .34, .05, .05)], 'motor', 10, M, 3)
    if f: [s.box(-.068, .068, -.26 + .024 * k, -.252 + .024 * k, .285, .425, 'motor', M) for k in range(5 if v else 3)]; s.dreh([(.06, 0), (.068, .02), (.045, .035)], 'motor', 12, M @ T(-.088, .1, .335) @ R(-90, 'Y')); s.rohr([(-.05, -.22, .33), (-.1, -.2, .2), (-.12, .0, .175), (-.125, .2, .2)], .013, 'chrom', 6, M, rund=2)
    s.schlauch([(-.125, .18, .205, .016, .016), (-.128, .26, .225, .036, .036), (-.128, .72, .32, .044, .044), (-.128, .78, .332, .03, .03)], 'chrom', 9, M, 2)
    if f: s.box(-.182, -.166, .36, .66, .235, .29, 'schwarz', M @ T(0, 0, .02) @ T(0, .5, .27) @ R(11, 'X') @ T(0, -.5, -.27), fase=.006)
    # Verkleidung: vorn hoch, in der Mitte tief, hinten spitz auslaufend
    schale(s, [(-.30, .29, .07, .05), (-.36, .42, .155, .09), (-.425, .58, .185, .10), (-.445, .72, .165, .085), (-.42, .85, .11, .05), (-.385, .93, .075, .03)], lack, M, .05)
    s.schlauch([(0, -.37, .62, .06, .10), (0, -.24, .50, .06, .075), (0, -.1, .47, .066, .07), (0, .03, .52, .085, .10)], lack if f else 'schwarz', 10, M, 2.6)
    s.schlauch([(0, .0, .545, .075, .10), (0, .12, .59, .118, .118), (0, .34, .60, .128, .11), (0, .6, .645, .105, .08), (0, .84, .715, .062, .045), (0, .93, .74, .03, .022)], heck or lack, 14 if v else 10, M, 2.7)
    s.schlauch([(0, -.03, .672, .07, .02), (0, .06, .70, .11, .042), (0, .3, .725, .128, .048), (0, .52, .755, .128, .046), (0, .72, .785, .098, .036), (0, .80, .79, .05, .018)], sitz, 12, M, 3)
    if traeger: i = s.zahl(); s.rohr([(.115, .5, .72), (.12, .72, .80), (.09, .93, .835), (0, .97, .84)], .009, 'chrom', 5, M, rund=2 if v else 0); s.kopie(i, M @ Matrix.Scale(-1, 4, (1, 0, 0)) @ M.inverted())
    s.schlauch([(0, .88, .715, .05, .032), (0, .935, .70, .062, .036), (0, .96, .69, .045, .024)], 'rot', 9, M, 2.6)
    # Lenkerkopf mit Scheinwerfer, Blinker, Tacho
    s.schlauch([(0, -.555, .945, .05, .045), (0, -.53, .955, .085, .07), (0, -.46, .975, .105, .075), (0, -.40, .99, .085, .055), (0, -.365, .985, .04, .03)], lack, 12, M, 2.5); lampen(s, M, -.548, .95, .066, .052)
    if f:
        i = s.zahl(); s.schlauch([(.085, -.475, .74, .014, .01), (.115, -.468, .745, .034, .018), (.135, -.44, .755, .03, .012)], 'orange', 7, M, 2.3); s.schlauch([(.09, .86, .69, .028, .017), (.092, .90, .688, .022, .013)], 'orange', 7, M, 2.3); s.stab((.09, .1, .255), (.2, .1, .25), .009, .009, 'zink', 6, M=M); s.rohr([(.125, .1, .252), (.215, .1, .25)], .015, 'gummi', 7, M); s.rohr([(.13, .35, .33), (.2, .35, .33)], .013, 'gummi', 6, M); s.kopie(i, M @ Matrix.Scale(-1, 4, (1, 0, 0)) @ M.inverted())
        s.dreh([(.001, .004), (.042, .003), (.045, -.01)], 'glas', 10, M @ T(0, -.415, 1.045) @ R(-28, 'X'), zu=(False, False))
        for q in ([(-.095, .945, .50), (.095, .945, .50), (.095, .925, .64), (-.095, .925, .64)],): s.bild([M @ Vector(p) for p in q], schild, ((0, 0), (1, 0), (1, 1), (0, 1)), M.to_3x3() @ Vector((0, 1, 0))); s.bild([M @ (Vector(p) - Vector((0, .003, 0))) for p in q], 'schwarz', want=M.to_3x3() @ Vector((0, -1, 0)))
    lenker(s, M, (-.43, .985), .33, spiegel=spiegel)
    if staender: s.rohr([(.09, .02, .26), (.2, .06, .02)], .011, 'schwarz', 5, M)
    if korb: gitterkorb(s, M @ T(0, -.72, .66))
def gitterkorb(s, M, w=.18, d=.12, h=.22, m='schwarz'):
    """Korb aus Draht vorn am Lenker"""
    for z, g in ((0, .82), (h * .5, .92), (h, 1)): s.rohr([(-w * g, -d * g, z), (w * g, -d * g, z), (w * g, d * g, z), (-w * g, d * g, z)], .005, m, 4, M, geschlossen=True)
    if not s.fein: return
    for k in range(6):
        x = lerp(-w, w, k / 5)
        for q in (-1, 1): s.rohr([(x * .82, q * d * .82, 0), (x, q * d, h)], .003, m, 3, M, zu=(False, False))
        s.rohr([(x * .82, -d * .82, 0), (x * .82, d * .82, 0)], .003, m, 3, M, zu=(False, False))
def scooter(s, M, lack='lack', schild='kz2', v=1, staender=True, spiegel=True, sitz='leder'):
    """Motorroller mit Trittbrett, eigene Form, rundes Heck. Fährt nach -y"""
    f = s.fein; Rr = .235; yv, yh = -.63, .56; rad_moped(s, yh, Rr, .048, M, False, v=v); rad_moped(s, yv, Rr, .042, M, False, v=v)
    s.rohr([(.055, yv, Rr), (.05, -.53, .52)], .02, 'schwarz', 6, M); s.rohr([(-.055, yv, Rr), (-.05, -.53, .52)], .02, 'schwarz', 6, M); bogen(s, yv, Rr, .275, 20, 165, .075, lack, M, 9, .03); bogen(s, yh, Rr, .29, -12, 60, .07, 'schwarz', M, 6)
    s.schlauch([(.1, .12, .26, .05, .07), (.105, .34, .26, .055, .085), (.1, .6, .24, .045, .075), (.1, .68, .235, .03, .05)], 'motor', 10, M, 3); s.schlauch([(-.13, .2, .23, .02, .02), (-.135, .3, .25, .055, .06), (-.14, .72, .33, .06, .062), (-.14, .78, .34, .035, .04)], 'schwarz', 10, M, 2.3)
    if f: s.box(-.207, -.195, .36, .68, .24, .31, 'chrom', M @ T(0, .5, .29) @ R(11, 'X') @ T(0, -.5, -.27), fase=.005)
    schale(s, [(-.33, .27, .13, .03), (-.42, .40, .20, .09), (-.47, .56, .225, .115), (-.47, .72, .205, .105), (-.44, .85, .15, .07), (-.41, .94, .10, .04)], lack, M, .07)
    s.box(-.17, .17, -.36, .08, .255, .325, lack, M, fase=.025); s.box(-.14, .14, -.35, .06, .325, .335, 'gummi', M, ohne='u')
    s.schlauch([(0, -.02, .43, .10, .12), (0, .06, .48, .165, .19), (0, .26, .52, .205, .205), (0, .52, .565, .195, .17), (0, .76, .63, .135, .11), (0, .90, .675, .06, .045)], lack, 16 if v else 11, M, 2.5)
    s.schlauch([(0, -.03, .685, .09, .025), (0, .08, .72, .145, .05), (0, .34, .745, .155, .055), (0, .58, .78, .135, .05), (0, .74, .80, .08, .028)], sitz, 12, M, 3)
    i = s.zahl(); s.rohr([(.13, .56, .75), (.125, .78, .82), (.05, .88, .84), (0, .885, .84)], .011, lack if f else 'schwarz', 5, M, rund=2 if v else 0); s.schlauch([(.12, -.485, .70, .012, .014), (.16, -.465, .715, .04, .026), (.195, -.42, .73, .025, .014)], 'orange', 7, M, 2.3); s.kopie(i, M @ Matrix.Scale(-1, 4, (1, 0, 0)) @ M.inverted())
    s.schlauch([(0, .86, .64, .08, .035), (0, .91, .625, .085, .04), (0, .93, .615, .06, .025)], 'rot', 9, M, 2.8)
    s.schlauch([(0, -.55, .965, .05, .04), (0, -.52, .975, .095, .07), (0, -.44, .995, .115, .075), (0, -.37, 1.01, .08, .05), (0, -.34, 1.0, .04, .025)], lack, 12, M, 2.5); lampen(s, M, -.545, .97, .075, .05)
    if f:
        s.dreh([(.001, .004), (.045, .003), (.05, -.012)], 'glas', 10, M @ T(0, -.385, 1.062) @ R(-28, 'X'), zu=(False, False)); q = [(-.095, .925, .42), (.095, .925, .42), (.095, .905, .56), (-.095, .905, .56)]; s.bild([M @ Vector(p) for p in q], schild, want=M.to_3x3() @ Vector((0, 1, 0))); s.bild([M @ (Vector(p) - Vector((0, .003, 0))) for p in q], 'schwarz', want=M.to_3x3() @ Vector((0, -1, 0)))
    lenker(s, M, (-.41, 1.0), .34, spiegel=spiegel)
    if staender: s.rohr([(.1, .1, .22), (.2, .13, .02)], .011, 'schwarz', 5, M)

def moped(fein): s = Stueck('moped', fein); underbone(s, R(7, 'Y')); return s
def scooter_steht(fein): s = Stueck('scooter', fein); scooter(s, R(7, 'Y')); return s

def reiter(s, name, tris, sitz, haende, fuesse, neigung=6, gr=.93, farben=None, masken=None, schutz=None, haare=True, nick=-4, **k):
    """Mensch im Sitzen auf dem Moped, alle Orte in Metern am Stück"""
    q = lambda p: tuple(Vector(p) / gr); return H.setze(s, name, tris, Matrix.Scale(gr, 4), farben, masken, haare, schutz, becken=q(sitz), neigung=neigung, haende=[q(p) for p in haende], fuesse=[q(p) for p in fuesse], nick=nick, **k)
GRIFF = [(.315, -.265, 1.045), (-.315, -.265, 1.045)]
# ---------- Buch moped: der Strom der Mopeds und mehr Arten am Straßenrand. Das Moped trägt die eigene Farbe des Stücks (lack), Kleidung und Helm sind fest ----------
MATS.update({'mo_rosa': (None, 1, (.72, .20, .34), False, .25, .05, 0), 'mo_himmel': (None, 1, (.16, .42, .66), False, .25, .05, 0), 'mo_gruen': (None, 1, (.03, .28, .11), False, .3, .05, 0), 'mo_creme': (None, 1, (.74, .68, .52), False, .28, .05, 0)})
G2 = [(.32, -.24, 1.06), (-.32, -.24, 1.06)]; F1 = [(.17, .06, .36), (-.17, .06, .36)]; F2 = [(.13, -.16, .415), (-.13, -.16, .415)]; AN = [(.16, .16, 1.05), (-.16, .16, 1.05)]; F3 = [(.2, .28, .38), (-.2, .28, .38)]
def allein(name, roller, figur, maske, farben, helmfarbe, tris=1700, schutz=None, sitz='leder', neigung=4, mehr=None):
    def bau(fein):
        s = Stueck(name, fein); I = Matrix(); (scooter(s, I, 'lack', 'kz2', 0, False, sitz=sitz) if roller else underbone(s, I, 'lack', 'kz1', 0, False, traeger=mehr is None, sitz=sitz)); mass, K = reiter(s, figur, tris, (0, .10, .865) if roller else (0, .16 if mehr is None else .10, .858), G2 if roller else GRIFF, F2 if roller else [(x, y if mehr is None else y - .04, z) for x, y, z in F1], farben=farben, masken=maske, schutz=schutz, neigung=neigung); H.helm(s, mass, K, helmfarbe); mehr and mehr(s, fein); return s
    return bau
def zuzweit(name, roller, A, B_):
    def bau(fein):
        s = Stueck(name, fein); I = Matrix(); scooter(s, I, 'lack', 'kz2', 0, False) if roller else underbone(s, I, 'lack', 'kz1', 0, False, traeger=False)
        for k, (figur, maske, farben, h, schutz) in enumerate((A, B_)): mass, K = reiter(s, figur, 1250 if not k else 1090, (0, .44, .905) if k else (0, .08, .865), AN if k else G2 if roller else GRIFF, F3 if k else F2 if roller else [(.17, .02, .36), (-.17, .02, .36)], farben=farben, masken=maske, schutz=schutz, neigung=5 if k else 4, gr=.9 if k else .93, **(dict(ellbogen=(.8, .5, -.7)) if k else {})); H.helm(s, mass, K, h)
        return s
    return bau
def kartonlast(s, fein):
    s.box(-.24, .24, .33, .93, .80, .825, 'zink'); s.box(-.27, .27, .34, .92, .825, 1.12, 'karton', fase=.006); s.box(-.25, .25, .36, .90, 1.122, 1.40, 'kistenblau', R(1, 'Z'), fase=.008); s.box(-.22, .20, .38, .86, 1.402, 1.63, 'karton', T(.01, 0, 0) @ R(-2, 'Z'), fase=.006)
    if fein:
        for y in (.48, .76): s.rohr([(-.278, y, .80), (-.278, y, 1.12), (-.24, y, 1.64), (.22, y, 1.64), (.278, y, 1.12), (.278, y, .80)], .006, 'schwarz', 4)
def botenkiste(s, fein):
    s.box(-.2, .2, .36, .9, .80, .82, 'zink'); s.box(-.24, .24, .38, .88, .822, 1.29, 'plaste_gruen', fase=.022 if fein else 0); s.box(-.246, .246, .374, .886, 1.21, 1.235, 'schwarz'); 
    if fein: s.box(-.05, .05, .878, .89, 1.15, 1.2, 'schwarz')
def parkt(name, art):
    def bau(fein):
        s = Stueck(name, fein); M = R(7, 'Y')
        if art == 'korb': underbone(s, M, 'lack', 'kz2', korb=True, traeger=False)
        elif art == 'zwei': underbone(s, M, 'lack', 'kz1', heck='mo_weiss', sitz='lederbraun')
        else:
            scooter(s, M, 'lack', 'kz2', sitz='lederbraun'); s.box(-.15, .15, .84, .92, .83, .85, 'schwarz', M); s.box(-.19, .19, .74, 1.1, .85, 1.12, 'schwarz', M, fase=.05 if fein else 0); s.box(-.192, .192, .736, 1.104, .96, .985, 'rot' if fein else 'schwarz', M)
        return s
    return bau
MOPED = {
    'mo_frau1': allein('mo_frau1', False, 'Female_Adult_05', 'fa05', ('#d08a9c', '#23262e'), 'mo_weiss', schutz='schutzmaske'), 'mo_mann1': allein('mo_mann1', False, 'Male_Adult_09', 'ma09', ('#dde1e4', '#2c303a'), 'mo_schwarz', 1650, neigung=3),
    'mo_mann2': allein('mo_mann2', True, 'Male_Adult_10', 'ma10', ('#2f5488', '#3f3c36'), 'mo_rot', 1450, sitz='lederbraun'), 'mo_frau2': allein('mo_frau2', True, 'Female_Adult_03', 'fa03', ('#e6d3a4', '#39507c'), 'mo_rosa', 1450, schutz='schutzmaske'),
    'mo_paar1': zuzweit('mo_paar1', True, ('Business_Male_02', 'mb02', ('#ece9e0', '#1d2027'), 'mo_himmel', None), ('Female_Adult_03', 'fa03', ('#c4574f', '#2b3550'), 'mo_rot', None)), 'mo_paar2': zuzweit('mo_paar2', False, ('Male_Adult_09', 'ma09', ('#5a7a4e', '#2c303a'), 'mo_silber', None), ('Female_Adult_05', 'fa05', ('#e2dccb', '#6b3b46'), 'mo_creme', 'schutzmaske')),
    'mo_last': allein('mo_last', False, 'Male_Adult_10', 'ma10', ('#8d8f92', '#4a4337'), 'mo_blau', 1400, neigung=5, mehr=kartonlast), 'mo_bote': allein('mo_bote', False, 'Male_Adult_09', 'ma09', ('#2f8a4c', '#23262e'), 'mo_gruen', 1500, mehr=botenkiste),
    'mo_korb': parkt('mo_korb', 'korb'), 'mo_zwei': parkt('mo_zwei', 'zwei'), 'mo_kasten': parkt('mo_kasten', 'kasten')}

# ---------- Rikscha, Händlerrad, Händlerin ----------
def cyclo(fein):
    """Xích lô: Sitz für den Gast vorn zwischen zwei Rädern, der Fahrer sitzt hinten. Vorn ist -y"""
    s = Stueck('cyclo', fein); Rr = .33; f = fein
    def radl(M):
        s.ring((0, 0, 0), (1, 0, 0), Rr - .02, .02, 'gummi', 24, 6, M)
        if f: s.ring((0, 0, 0), (1, 0, 0), Rr - .043, (.007, .014), 'chrom', 24, 4, M); s.stab((-.05, 0, 0), (.05, 0, 0), .022, .022, 'chrom', 8, M=M); [s.rohr([(.025 * (-1) ** k, .018 * math.cos(2 * PI * k / 16 + .9), .018 * math.sin(2 * PI * k / 16 + .9)), (0, .28 * math.cos(2 * PI * k / 16), .28 * math.sin(2 * PI * k / 16))], .002, 'chrom', 3, M, zu=(False, False)) for k in range(16)]
    i = s.zahl(); radl(T(.46, -.42, Rr)); s.kopie(i, T(-.92, 0, 0)); radl(T(0, 1.0, Rr))
    s.stab((-.46, -.42, Rr), (.46, -.42, Rr), .014, .014, 'zink', 6); i = s.zahl(); bogen(s, -.42, Rr, .365, 10, 170, .035, 'mo_silber', T(.46, 0, 0), 9, .008); s.kopie(i, T(-.92, 0, 0)); bogen(s, 1.0, Rr, .365, 5, 160, .035, 'mo_silber', Matrix(), 9, .008)
    # Rahmen
    i = s.zahl(); s.rohr([(.33, -.95, .22), (.33, -.6, .30), (.33, .02, .36), (.27, .12, .72)], .015, 'chrom', 6, rund=2); s.rohr([(.0, .2, .34), (.02, .72, .3), (.03, 1.0, Rr)], .013, 'lack', 6); s.rohr([(.0, .66, .86), (.03, 1.0, Rr)], .01, 'lack', 6); s.kopie(i, Matrix.Scale(-1, 4, (1, 0, 0)))
    s.stab((-.33, .02, .36), (.33, .02, .36), .014, .014, 'chrom', 6); s.rohr([(0, .02, .36), (0, .55, .32), (0, .66, .86)], .018, 'lack', 8); s.rohr([(0, .16, .62), (0, .6, .62)], .015, 'lack', 6); s.dreh([(.09, -.004), (.09, .004)], 'schwarz', 16, T(.05, .52, .32) @ R(90, 'Y')); s.rohr([(.06, .52, .32), (.08, .44, .2), (.15, .44, .2)], .009, 'chrom', 5); s.rohr([(-.06, .52, .32), (-.08, .6, .44), (-.15, .6, .44)], .009, 'chrom', 5)
    s.schlauch([(0, .52, .885, .02, .02), (0, .6, .90, .045, .03), (0, .74, .915, .10, .04), (0, .8, .91, .06, .025)], 'leder', 10); s.rohr([(-.27, .2, 1.02), (.27, .2, 1.02)], .014, 'chrom', 7)
    # Sitz mit Polster, Armlehnen, Trittbrett, Verdeck
    s.box(-.34, .34, -.52, .02, .40, .44, 'lack', fase=.008); s.schlauch([(0, -.53, .485, .31, .04), (0, -.48, .5, .33, .06), (0, -.06, .5, .33, .06), (0, .0, .49, .31, .045)], 'kutschrot' if not f else 'sitzrot', 14, p=6); s.box(-.33, .33, -.02, .07, .5, .98, 'sitzrot', R(0, 'X'), fase=.03); i = s.zahl(); s.box(.315, .345, -.55, .06, .4, .70, 'lack', fase=.01); s.rohr([(.345, -.58, .72), (.345, -.3, .74), (.345, .08, .74)], .022, 'chrom', 7); s.kopie(i, Matrix.Scale(-1, 4, (1, 0, 0)))
    s.box(-.32, .32, -.98, -.62, .2, .225, 'zink', fase=.005)
    n = 10 if f else 5; rr = 5 if f else 3; V = []; F = []
    for a in range(n + 1):
        w = math.radians(lerp(8, 122, a / n))
        for b in range(rr + 1): x = lerp(-.37, .37, b / rr); r = .78 - .05 * (abs(x) / .37) ** 2 - (.012 if a % 2 else 0); V.append(Vector((x, .1 - r * math.sin(w) * .86 + .02, .84 + r * math.cos(w) * .86 + .12 - .0)))
    V = [v for v in V]; F = [[a * (rr + 1) + b, a * (rr + 1) + b + 1, (a + 1) * (rr + 1) + b + 1, (a + 1) * (rr + 1) + b] for a in range(int(n * .62)) for b in range(rr)]
    s._netz(V, F, 'tuch'); s._netz([v - Vector((0, 0, .008)) for v in V], [q[::-1] for q in F], 'tuch')
    for q in (-1, 1):
        for w in (10, 45, 76): a = math.radians(w); s.rohr([(q * .365, .1, .74), (q * .37, .12 - .72 * math.sin(a) * .86, .96 + .72 * math.cos(a) * .86)], .007, 'chrom', 4)
    s.rohr([(-.33, .1, .96), (-.35, .12, 1.60), (.35, .12, 1.60), (.33, .1, .96)], .01, 'chrom', 5); return s
MATS['sitzrot'] = ('Fabric076', .22, (.62, .06, .05), False, .55, 0, 0)

def haufen(s, c, r, h, n, m, saat=1, gross=.05, seg=7):
    """Früchte in einem Korb: Kugeln in Lagen"""
    rng = np.random.default_rng(saat); c = Vector(c); mats = m if isinstance(m, (list, tuple)) else (m,)
    if not s.fein: s.dreh([(r, 0), (r * .7, h * .7), (.01, h)], mats[0], 8, T(*c)); return
    s.dreh([(r, 0), (r * .72, h * .45), (.01, h * .7)], mats[0], 9, T(*c), zu=(False, False)); i0 = s.zahl(); g = gross; s.dreh([(g * .45, -g * .85), (g, -g * .1), (g * .72, g * .7), (.002, g * .92)], mats[0], seg, T(*(c + Vector((0, 0, h * .7)))), zu=(False, False)); i1 = s.zahl(); Ms = {}
    for k in range(n): q = math.sqrt((k + .5) / n); a = k * 2.39996; Ms.setdefault(mats[k % len(mats)], []).append((q * r * .92 * math.cos(a), q * r * .92 * math.sin(a), h * (1 - q * q) * .72 + .01 + rng.random() * .012, rng.random() * 360))
    for m_, L_ in Ms.items():
        if m_ == mats[0]: s.kopie(i0, *[T(*(c + Vector(p[:3]))) @ R(p[3], 'Z') @ T(*(-(c + Vector((0, 0, h * .7))))) for p in L_], bis=i1)
        else:
            j0 = s.zahl(); s.dreh([(g * .45, -g * .85), (g, -g * .1), (g * .72, g * .7), (.002, g * .92)], m_, seg, T(*(c + Vector(L_[0][:3]))), zu=(False, False)); j1 = s.zahl(); s.kopie(j0, *[T(*(c + Vector(p[:3]))) @ R(p[3], 'Z') @ T(*(-(c + Vector(L_[0][:3])))) for p in L_[1:]], bis=j1)
def korb(s, c, r, h, m='korb'):
    s.dreh([(r * .62, 0), (r * .86, h * .5), (r, h), (r * 1.03, h * 1.02), (r * .97, h * 1.02), (r * .82, h * .5), (r * .6, .012)], m, 18, T(*c), zu=(True, True))
    if s.fein: s.ring((c[0], c[1], c[2] + h), (0, 0, 1), r, .012, 'bambus', 18, 5)
def blumen(s, c, r, h, n, mats, saat=1):
    """Dichte Sträuße: Stiele und Blüten"""
    rng = np.random.default_rng(saat); c = Vector(c); s.blaetter(c + Vector((0, 0, h * .45)), r * .9, 26, .16, saat, ('blatt1', 'blatt2'), .7, .3)
    if not s.fein: s.dreh([(r * .7, h * .6), (r, h * .85), (.02, h * 1.15)], mats[0], 8, T(*c)); return
    for k in range(n): q = math.sqrt((k + .5) / n); a = k * 2.39996; p = c + Vector((q * r * math.cos(a), q * r * math.sin(a), h * (1.05 - .4 * q * q) + rng.random() * .05)); s.dreh([(.006, -.03), (.026, -.006), (.03, .008), (.014, .02)], mats[int(rng.random() * len(mats))], 6, T(*p) @ R(rng.normal(0, 25), 'X') @ R(rng.normal(0, 25), 'Y'), zu=(False, True))
def blumenrad(fein):
    """Fahrrad der Blumenhändlerin: hinten ein breiter Korb voller Sträuße, vorn ein kleiner"""
    import moebel_stuecke as ST
    s = Stueck('blumenrad', fein); ST.rad_teile(s, R(-3, 'X'), korb=False) if 'korb' in ST.rad_teile.__code__.co_varnames else ST.rad_teile(s, R(-3, 'X')); korb(s, (-.62, 0, .80), .33, .22); s.box(-.8, -.4, -.12, .12, .775, .80, 'bambus')
    for k, (x, y, m) in enumerate(((-.78, -.12, ('rosa', 'weissblume')), (-.46, -.13, ('gelb', 'weissblume')), (-.78, .14, ('lila', 'rosa')), (-.47, .15, ('rot', 'rosa')), (-.62, 0, ('weissblume', 'gelb')))): blumen(s, (x, y, .92), .17, .34, 22, m, 3 + k)
    return s
def haendlerin(fein):
    """Obsthändlerin mit Tragstange: hockt hinter ihren zwei Körben"""
    s = Stueck('haendlerin', fein); korb(s, (-.42, -.18, 0), .30, .2); korb(s, (.42, -.18, 0), .30, .2); haufen(s, (-.42, -.18, .17), .27, .16, 34, ('orange', 'gelb'), 1, .042); haufen(s, (.42, -.18, .17), .27, .15, 30, ('gruen', 'kraut'), 2, .046)
    s.box(-.17, .17, .22, .5, 0, .16, 'plaste_rot', fase=.01); mass, K = reiter(s, 'Female_Adult_11', 2400, (0, .34, .255), [(.2, -.06, .42), (-.2, -.06, .42)], [(.16, -.05, .09), (-.16, -.05, .09)], neigung=24, gr=.92, farben=('#6d4a63', '#20232b'), masken='fa11', nick=-14, knie=(.35, -1, 1.2)); H.nonla(s, mass, K)
    s.rohr([(-.85, .62, .03), (-.3, .6, .045), (.4, .6, .045), (.9, .62, .03)], .02, 'bambus', 7); return s

# ---------- Garküche und Ware ----------
def topfrund(s, c, r, h, m='alu', deckel=True, M=None):
    M = (M or Matrix()) @ T(*c); s.dreh([(r * .96, 0), (r, .01), (r, h), (r * 1.04, h + .006)] + ([(r * .98, h + .02), (r * .5, h + .045), (.012, h + .05), (.02, h + .07), (.004, h + .08)] if deckel else [(r * .96, h), (r * .94, h * .7)]), m, 14, M, zu=(True, not deckel))
    if s.fein: s.ring((r * 1.05, 0, h * .8), (0, 1, 0), .03, .006, 'chrom', 8, 4, M); s.ring((-r * 1.05, 0, h * .8), (0, 1, 0), .03, .006, 'chrom', 8, 4, M)
def schale_essen(s, c, m='kraut', r=.075): s.dreh([(r * .5, 0), (r, .05), (r * .97, .052), (r * .9, .04), (.004, .042)], ['porzellan', 'porzellan', 'porzellan', m], 12, T(*c), zu=(True, False))
def kueche(fein):
    """Garküche am Hauseingang: Vitrine aus Edelstahl und Glas, großer Topf auf dem Kohleofen, Schüsseln, Hocker im Stapel. Vorn ist -y, die Rückseite steht an der Wand"""
    s = Stueck('kueche', fein); f = fein; s.box(-.95, .35, -.28, .28, .08, .78, 'alu', fase=.01); s.box(-.97, .37, -.31, .3, .78, .81, 'chrom', fase=.006)
    for x in (-.9, .3):
        for y in (-.22, .22): s.stab((x, y, 0), (x, y, .09), .016, .016, 'schwarz', 6)
    if f: [s.box(x - .2, x + .2, -.287, -.28, .16, .7, 'chrom', ohne='h') for x in (-.62, -.02)]
    for x in (-.93, .29):   # Glasaufsatz
        for y in (-.27, .25): s.box(x, x + .02, y, y + .02, .81, 1.32, 'chrom', ohne='uo')
    s.box(-.95, .33, -.29, .29, 1.32, 1.345, 'chrom', fase=.004); s.box(-.91, .29, -.25, .25, 1.06, 1.068, 'glas')
    for k in range(7 if f else 3): x = -.83 + (.17 if f else .4) * k; m = ('fleisch', 'kraut', 'frittiert', 'reis', 'orange', 'kraut', 'fleisch')[k]; s.dreh([(.05, .81), (.082, .855), (.05, .885), (.002, .9)], ['alu', m, m], 12, T(x, -.12, 0), zu=(True, False))
    for k in range(5 if f else 0): x = -.75 + .22 * k; s.dreh([(.05, 1.068), (.085, 1.10), (.045, 1.125), (.002, 1.13)], ['alu', ('kraut', 'reis', 'gelb', 'rot', 'kraut')[k]] * 2, 10, T(x, 0, 0), zu=(True, False))
    if f: [s.dreh([(.035, 1.345), (.062, 1.395), (.058, 1.396), (.03, 1.355)], 'porzellan', 10, T(-.8, .05, .022 * k)) for k in range(6)]; i = s.zahl(); s.kopie(0, bis=0) if False else None
    s.dreh([(.2, 0), (.21, .3), (.17, .34)], 'ton', 14, T(.68, -.02, 0)); s.dreh([(.1, .02), (.1, .1)], 'glut', 8, T(.68, -.16, .03) @ R(90, 'X')) if f else None; topfrund(s, (.68, -.02, .34), .215, .36); s.rohr([(.68, -.02, .74), (.75, -.06, .95)], .008, 'chrom', 5) if f else None
    for j, (x, m) in enumerate(((1.12, 'plaste_rot'), (1.12, 'plaste_blau'))):   # Hocker ineinander gestapelt
        for k in range(4 if f else 1): z = .06 * (k + 4 * j) + .24; e = .15; s.box(x - e, x + e, -e, e, z, z + .02, m, fase=.006); s.box(x - e - .012, x + e + .012, -e - .012, e + .012, z - (.24 if k + j == 0 else .045), z, m, ohne='uo')
    return s
def niedertisch(fein, name='niedertisch', m='plaste_blau', hock='plaste_rot', zt=1, zh=1):
    """Plastiktisch mit Hockern, 28 cm hoch, mit Schüsseln, Kräutern und Teekanne. zt, zh: Tisch und Hocker höher"""
    s = Stueck(name, fein); Z = T(0, 0, .468 * (zt - 1)); s.box(-.42, .42, -.27, .27, .445, .468, m, Z, fase=.008); s.box(-.38, .38, -.23, .23, .40, .445, m, Z, ohne='o')
    i = s.zahl(); s.rohr([(.34, .2, .42 * zt), (.39, .24, 0)], .018, m, 6); s.kopie(i, Matrix.Scale(-1, 4, (1, 0, 0)), Matrix.Scale(-1, 4, (0, 1, 0)), R(180, 'Z'))
    def einer(M):
        M = M @ Matrix.Diagonal((1, 1, zh, 1))
        s.box(-.135, .135, -.135, .135, .27, .288, hock, M, fase=.006)
        for a in range(4):
            q = M @ R(90 * a, 'Z'); s._netz([q @ Vector(p) for p in ((-.13, -.13, .27), (.13, -.13, .27), (.137, -.137, .2), (-.137, -.137, .2), (-.155, -.155, 0), (-.105, -.155, 0), (-.095, -.137, .2), (.095, -.137, .2), (.105, -.155, 0), (.155, -.155, 0))], [[0, 3, 6, 7, 2, 1][::-1], [3, 4, 5, 6][::-1], [7, 8, 9, 2][::-1]], hock)
            if fein: s._netz([q @ Vector(p) for p in ((-.122, -.122, .27), (.122, -.122, .27), (.129, -.129, .2), (-.129, -.129, .2), (-.147, -.147, 0), (-.105, -.147, 0), (-.095, -.129, .2), (.095, -.129, .2), (.105, -.147, 0), (.147, -.147, 0))], [[0, 3, 6, 7, 2, 1], [3, 4, 5, 6], [7, 8, 9, 2]], hock)
    i = s.zahl(); einer(T(-.62, -.05, 0) @ R(8, 'Z')); s.kopie(i, *[T(x, y, 0) @ R(a, 'Z') @ (T(-.62, -.05, 0) @ R(8, 'Z')).inverted() for x, y, a in ((.63, .06, -10), (-.2, -.52, 4), (.27, -.5, 15), (-.22, .54, 30), (.25, .52, -8))[:5 if fein else 3]])
    for k, (x, y, e) in enumerate(((-.25, -.12, 'kraut'), (.02, .13, 'fleisch'), (.24, -.1, 'kraut'))): schale_essen(s, (x, y, .468 * zt), e)
    if fein:
        s.dreh([(.045, .468), (.055, .52), (.05, .58), (.02, .605), (.008, .62)], 'porzellan', 12, Z @ T(-.05, -.02, 0)); s.dreh([(.028, .468), (.026, .60), (.012, .64), (.012, .67)], 'rot', 9, Z @ T(.13, .02, 0)); s.dreh([(.09, .468), (.11, .478), (.1, .49), (.002, .51)], ['porzellan', 'kraut', 'kraut'], 12, Z @ T(-.3, .13, 0))
        for x, y, a in ((-.14, -.17, 20), (.33, .02, 70), (.1, .2, -10)): s.box(-.11, .11, -.003, .003, .469, .475, 'bambus', Z @ T(x, y, 0) @ R(a, 'Z')); s.box(-.11, .11, .009, .015, .469, .475, 'bambus', Z @ T(x, y, 0) @ R(a, 'Z'))
    return s
def niedertisch2(fein): return niedertisch(fein, 'niedertisch2', 'alu', 'plaste_blau', 1.32, 1.53)

MUSTER = ('m_blume', 'm_karo', 'm_streif', 'tuch', 'tuchblau', 'rosa', 'st_uni', 'reis', 'kraut', 'lila')
def gewand(s, M, art, m, saat):
    """Ein Kleidungsstück am Bügel, quer zur Stange: Umriss mit Falten, beide Seiten"""
    rng = np.random.default_rng(saat); U = [(-.05, 0), (-.19, -.05), (-.30, -.26), (-.23, -.30), (-.165, -.2), (-.17, -.62), (.17, -.62), (.165, -.2), (.23, -.30), (.30, -.26), (.19, -.05), (.05, 0)] if art == 0 else [(-.05, 0), (-.17, -.04), (-.14, -.3), (-.25, -1.0), (.25, -1.0), (.14, -.3), (.17, -.04), (.05, 0)] if art == 1 else [(-.16, 0), (-.19, -.95), (-.04, -.95), (0, -.25), (.04, -.95), (.19, -.95), (.16, 0)]
    if art == 0: T3 = [(0, 1, 4, 5, 6, 7, 10, 11), (1, 2, 3, 4), (10, 7, 8, 9)]
    elif art == 1: T3 = [(0, 1, 2, 5, 6, 7), (2, 3, 4, 5)]
    else: T3 = [(0, 1, 2, 3), (0, 3, 6), (6, 3, 4, 5)]
    d = .035 if s.fein else .05
    for q in (-1, 1):
        for t in T3: pts = [Vector((U[k][0], q * d * (.5 + .5 * min(1, -U[k][1] * 4)) * (1 - .5 * abs(U[k][0]) / .3) + .02 * math.sin(k * 2.1 + saat), U[k][1])) for k in t]; s.bild([M @ p for p in pts], m, [((p.x + .3) * 1.4, (p.z + 1) * 1.4) for p in pts], M.to_3x3() @ Vector((0, q, 0)))
def kleider(fein):
    """Kleiderständer vor einem Laden: zwei Stangen voller Hemden, Kleider und Hosen"""
    s = Stueck('kleider', fein); rng = np.random.default_rng(5)
    for y, z in ((-.25, 1.52), (.22, 1.75)):
        s.rohr([(-.95, y, 0), (-.95, y, z), (.95, y, z), (.95, y, 0)], .014, 'chrom', 6)
        for q in (-.95, .95): s.rohr([(q, y - .2, .02), (q, y + .2, .02)], .014, 'chrom', 6)
        n = 17 if fein else 11
        for k in range(n):
            x = -.86 + 1.72 * k / (n - 1); art = int(rng.random() * 3) if y > 0 else (0 if rng.random() < .75 else 1); M = T(x, y, z - .07) @ R(90 + rng.normal(0, 9), 'Z') @ Matrix.Scale(.93 + .12 * rng.random(), 4); gewand(s, M, art, MUSTER[int(rng.random() * len(MUSTER))], k)
            if fein: s.rohr([(x, y, z + .012), (x, y, z - .07)], .0035, 'chrom', 3)
    # vorn quer ein paar Stücke als Blickfang
    for k, x in enumerate((-.62, -.02, .6)): gewand(s, T(x, -.33, 1.46), (1, 0, 1)[k], ('m_blume', 'st_uni', 'm_streif')[k], 30 + k)
    return s
def hausrat(fein):
    """Hausrat in Stapeln: Töpfe, Schüsseln, Eimer, Körbe, Besen, dazu Wasserkanister und Getränkekisten"""
    s = Stueck('hausrat', fein); f = fein; s.box(-1.05, .05, -.3, .3, .3, .33, 'brett', fase=.005); [s.box(x, x + .05, -.25, .25, 0, .3, 'brett', ohne='o') for x in (-1.0, -.05)]
    for x, y, r, n in ((-.86, -.08, .15, 5), (-.5, -.1, .19, 4), (-.14, -.06, .13, 6)):
        z = .33
        for k in range(n if f else 2): h = r * (.62 if k % 2 else .9); topfrund(s, (x, y, z), r * (1 - .09 * k), h, 'alu', k == n - 1 or not f); z += h + .012 if f else h * 2
    for k in range(6 if f else 1): m = ('plaste_rosa', 'plaste_blau', 'plaste_gruen', 'plaste_rot')[k % 4]; s.dreh([(.12, 0), (.165, .2 if not f else .055), (.175, .21 if not f else .06)], m, 12, T(-.5, .2, .34 + .055 * k), zu=(True, True))
    for j, x in enumerate((-.88, -.3)): [s.dreh([(.105, 0), (.14, .27), (.148, .272)], ('plaste_blau', 'plaste_rot')[j], 12, T(x, -.42, .035 * k), zu=(True, True)) for k in range(4 if f else 1)]
    for k, (x, y, z, r, h) in enumerate(((.33, -.18, 0, .22, .3), (.33, -.18, .3, .19, .22), (.34, .18, 0, .2, .55))): korb(s, (x, y, z), r, h)
    for k in range(4 if f else 1):   # Getränkekisten
        z = .27 * k; m = ('kistenrot', 'kistengelb', 'kistenrot', 'kistenblau')[k]; h = .25 if f else 1.05; s.box(.62, 1.05, -.28, .06, z, z + h, m, fase=.01)
        if f: [s.box(.66 + .13 * a, .75 + .13 * a, -.288, -.28, z + .13, z + .2, 'schwarz', ohne='h') for a in range(3)]
    for k, (x, y, z) in enumerate(((.72, .24, 0), (1.0, .25, 0), (.86, .25, .42))[:3 if f else 2]): s.dreh([(.12, 0), (.13, .03), (.13, .27), (.11, .31), (.035, .37), (.035, .4)], ['flasche'] * 4 + ['plaste_blau'], 14, T(x, y, z))
    if f:
        for k in range(5): a = -.98 + .05 * k; s.rohr([(a, .27, .33), (a - .05 + .02 * k, .33, 1.35)], .011, 'bambus', 5); s.schlauch([(0, -.02, 0, .03, .1), (0, .02, 0, .03, .1)], 'stroh', 6, T(a - .05 + .02 * k, .33, 1.42) @ R(0, 'X'))
    return s
def kartons(fein):
    """Ware vor dem Laden: Kartons, Säcke mit Reis, zwei Körbe mit Obst"""
    s = Stueck('kartons', fein); f = fein
    for k, (x, y, z, w, d, h, a) in enumerate(((-.7, .08, 0, .5, .4, .36, 3), (-.68, .1, .36, .46, .38, .32, -4), (-.72, .08, .68, .4, .34, .28, 6), (-.2, .12, 0, .46, .38, .42, -2), (-.2, .13, .42, .5, .36, .3, 5))): s.box(-w / 2, w / 2, -d / 2, d / 2, 0, h, 'karton', T(x, y, z) @ R(a, 'Z'), fase=.006); (s.box(-.03, .03, -d / 2 - .001, d / 2 + .001, h, h + .0015, 'reis', T(x, y, z) @ R(a, 'Z'), ohne='u') if f else None)
    for k, (x, y, z, a) in enumerate(((.34, .1, 0, 10), (.36, .1, .15, -12), (.35, .08, .3, 6), (.86, .12, 0, 80))): s.schlauch([(0, -.36, .08, .10, .03), (0, -.3, .085, .2, .075), (0, 0, .09, .225, .09), (0, .3, .085, .2, .075), (0, .36, .08, .1, .03)], 'tuchfest', 12, T(x, y, z) @ R(90 + a, 'Z'), 2.6)
    korb(s, (-.15, -.32, 0), .22, .22); haufen(s, (-.15, -.32, .19), .2, .14, 26, ('orange',), 4, .04); korb(s, (.42, -.34, 0), .23, .2); haufen(s, (.42, -.34, .17), .21, .13, 24, ('rot', 'gelb'), 6, .045); return s
def markise(fein, name='markise', stoffe='st_gruen', tief=1.35):
    """Markise über dem Schaufenster, 3 m breit: Stoff mit Durchhang, Volant, zwei Streben. z = 0 ist die Unterkante, sie hängt an der Wand (+y hinten)"""
    s = Stueck(name, fein); n = 12 if fein else 4; m = 5 if fein else 2; P = []; L_ = 1.5
    for a in range(m + 1):
        u = a / m
        for b in range(n + 1): v = b / n; P.append((Vector((lerp(-L_, L_, v), -tief * u, .18 + .55 * (1 - u) - .035 * math.sin(PI * u) + .008 * math.sin(v * PI * 8) * u)), (v * 3, 1 - u)))
    G = lambda a, b: a * (n + 1) + b
    for a in range(m):
        for b in range(n): q = [G(a + 1, b), G(a + 1, b + 1), G(a, b + 1), G(a, b)]; s.bild([P[k][0] for k in q], stoffe, [P[k][1] for k in q], (0, -.3, 1)); s.bild([P[k][0] - Vector((0, 0, .01)) for k in q], stoffe, [P[k][1] for k in q], (0, .3, -1))
    for b in range(n):
        p, q = P[G(m, b)][0], P[G(m, b + 1)][0]; z = lambda v: .17 + .02 * abs(math.sin(v * PI * 6)); a0, a1 = z(b / n), z((b + 1) / n); Q = [p - Vector((0, .012, a0)), q - Vector((0, .012, a1)), q, p]; U = [(3 * b / n, 0), (3 * (b + 1) / n, 0), (3 * (b + 1) / n, .15), (3 * b / n, .15)]; s.bild(Q, stoffe, U, (0, -1, 0)); s.bild([v + Vector((0, .006, 0)) for v in Q], stoffe, U, (0, 1, 0))
    for x in (-1.42, 1.42): s.rohr([(x, -.01, .1), (x, -tief + .02, .165)], .014, 'zink', 5)
    s.rohr([(-1.5, -tief + .01, .17), (1.5, -tief + .01, .17)], .016, 'zink', 5); s.box(-1.52, 1.52, -.07, 0, .70, .79, 'zink', fase=.008); return s
def markise_rot(f): return markise(f, 'markise_rot', 'st_rot', 1.2)
def markise_blau(f): return markise(f, 'markise_blau', 'st_blau', 1.5)
def plane_blau(fein):
    """Abgespannte Plane über dem Gehweg an Seilen"""
    s = Stueck('plane', fein); n = 10 if fein else 3; V = []; F = []
    for a in range(n + 1):
        for b in range(n + 1): u, v = a / n, b / n; V.append(Vector((lerp(-1.7, 1.7, v), lerp(0, -1.9, u), .62 - .62 * u - .16 * math.sin(PI * u) * (.5 + .5 * math.sin(PI * v)) + .02 * math.sin(v * 21 + u * 5))))
    for a in range(n):
        for b in range(n): F.append([a * (n + 1) + b, (a + 1) * (n + 1) + b, (a + 1) * (n + 1) + b + 1, a * (n + 1) + b + 1])
    s._netz(V, F, 'planeblau'); s._netz([v - Vector((0, 0, .006)) for v in V], [q[::-1] for q in F], 'planeblau'); s.rohr([(-1.7, 0, .63), (1.7, 0, .63)], .013, 'bambus', 5); s.rohr([(-1.72, -1.9, .0), (1.72, -1.9, .0)], .015, 'bambus', 5)
    for x in (-1.6, 1.6): s.rohr([(x, -1.9, 0), (x, 0, 1.15)], .005, 'schwarz', 3)
    return s
MATS['planeblau'] = ('Fabric062', .5, (.06, .22, .62), False, .55, 0, 0)

def regal(fein):
    """Schmale Auslage vor engen Läden, 38 cm tief: drei schräge Bretter mit Körben, Gläsern und Päckchen, oben ein Tuch"""
    s = Stueck('regal', fein); f = fein; rng = np.random.default_rng(12)
    for x in (-.92, -.01, .89): s.box(x, x + .03, .13, .17, 0, 1.42, 'zeder', ohne='u'); s.box(x, x + .03, -.18, -.15, 0, .52, 'zeder', ohne='u')
    for k, (y, z) in enumerate(((-.1, .5), (.0, .82), (.08, 1.14))):
        d = .13 - .025 * k; M = T(0, y, z) @ R(12, 'X'); s.box(-.95, .95, -d, d, -.012, .012, 'zeder', M, fase=.004); s.box(-.95, .95, -d - .012, -d, -.012, .05, 'zeder', M)
        if not f: s.box(-.9, .9, -d + .01, d - .01, .012, .09, ('orange', 'kraut', 'papier')[k], M, ohne='u'); continue
        for j in range(6):
            x = -.78 + .312 * j; w = (j + 2 * k) % 5
            if w == 0: s.dreh([(.08, .012), (.115, .06), (.118, .064)], 'korb', 12, M @ T(x, 0, 0), zu=(True, False)); haufen(s, tuple(M @ Vector((x, 0, .035))), .1, .075, 13, (('orange',), ('rot', 'gelb'), ('kraut', 'gruen'))[k], j + 9 * k, .03, 6)
            elif w == 1:
                for a in range(3): s.dreh([(.04, .012), (.042, .11), (.034, .125)], ('kraut', 'lederbraun', 'gelb')[(a + j) % 3], 9, M @ T(x - .09 + .09 * a, 0, 0)); s.dreh([(.036, .125), (.036, .142)], 'weiss', 9, M @ T(x - .09 + .09 * a, 0, 0))
            elif w == 2: [s.box(x - .13 + .068 * a, x - .07 + .068 * a, -.05, .06, .012, .13 + .02 * (a % 2), ('papier', 'kistenrot', 'reis', 'kraut')[a], M @ T(0, 0, 0), fase=.006) for a in range(4)]
            elif w == 3: s.box(x - .13, x + .13, -.08, .08, .012, .055, 'kiste', M, ohne='o'); haufen(s, tuple(M @ Vector((x, 0, .045))), .085, .06, 11, (('gelb',), ('gruen',), ('rosa', 'rot'))[k], j, .03, 6)
            else: [s.box(x - .1 + .1 * (a % 2), x - .005 + .1 * (a % 2), -.05, .05, .012 + .05 * (a // 2), .058 + .05 * (a // 2), ('st_uni' if False else 'plaste_rosa', 'reis', 'karton', 'papier')[(a + j) % 4], M, fase=.004) for a in range(4)]
            s.box(x - .045, x + .045, -d - .016, -d - .012, .0, .055, 'papier', M, ohne='h')
    s.box(-.93, .93, .125, .135, .1, 1.4, 'zeder', ohne='uo'); s.box(-.95, .95, -.16, .19, 1.42, 1.445, 'zeder', fase=.005); return s

# ---------- Schilder ----------
def tafel_breit(name, bild, w=3.2, h=.8, dick=.09, leuchten=True):
    """Ladenschild über der Tür, flach an der Wand. z = 0 Unterkante"""
    def f(fein):
        s = Stueck(name, fein); s.bild([(-w / 2, -dick, 0), (w / 2, -dick, 0), (w / 2, -dick, h), (-w / 2, -dick, h)], bild, want=(0, -1, 0), fest=(0, .3, 1, 1)); s.box(-w / 2, w / 2, -dick, 0, 0, h, 'zink', ohne='v')
        if fein:
            e = .025; s.box(-w / 2 - e, w / 2 + e, -dick - .012, 0, -e, 0, 'zink', fase=.004); s.box(-w / 2 - e, w / 2 + e, -dick - .012, 0, h, h + e, 'zink', fase=.004); s.box(-w / 2 - e, -w / 2, -dick - .012, 0, 0, h, 'zink'); s.box(w / 2, w / 2 + e, -dick - .012, 0, 0, h, 'zink')
            if leuchten: [(s.rohr([(x, -.02, h + .02), (x, -.3, h + .3), (x, -.5, h + .28)], .008, 'schwarz', 5, rund=2), s.dreh([(.028, .07), (.045, .03), (.075, 0), (.07, 0), (.04, .03)], 'schwarz', 10, T(x, -.52, h + .21) @ R(28, 'X'), zu=(True, False)), s.dreh([(.02, .0), (.03, .022), (.002, .035)], 'licht', 8, T(x, -.52, h + .22) @ R(28, 'X'), zu=(False, False))) for x in (-w * .32, 0, w * .32)]
        return s
    return f
def tafel_hoch(name, bild, w=.56, h=1.4, dick=.12):
    """Schild, das quer über den Gehweg hängt: beide Seiten lesbar, zwei Halter zur Wand (+y). Mitte des Schilds bei y = -w/2 - .15"""
    def f(fein):
        s = Stueck(name, fein); y0 = -.14 - w; y1 = -.14; d = dick / 2; s.bild([(d, y0, 0), (d, y1, 0), (d, y1, h), (d, y0, h)], bild, want=(1, 0, 0), fest=(0, .16, .49, 1)); s.bild([(-d, y1, 0), (-d, y0, 0), (-d, y0, h), (-d, y1, h)], bild, want=(-1, 0, 0), fest=(.51, .16, 1, 1)); e = .014
        s.box(-d - e / 2, d + e / 2, y0 - e, y0, -e, h + e, 'zink'); s.box(-d - e / 2, d + e / 2, y1, y1 + e, -e, h + e, 'zink'); s.box(-d - e / 2, d + e / 2, y0, y1, h, h + e, 'zink'); s.box(-d - e / 2, d + e / 2, y0, y1, -e, 0, 'zink')
        for z in (h * .12, h * .88): s.box(-.015, .015, y1, 0, z - .015, z + .015, 'schwarz')
        if fein: s.box(-.04, .04, -.012, 0, h * .05, h * .95, 'schwarz'); s.rohr([(0, y0 + .1, h + e), (0, -.01, h + .42)], .005, 'schwarz', 3)
        return s
    return f
def nobori(name, bild):
    """Fahne am Mast vor japanischen Läden, mit Fuß aus Wasser und Kunststoff"""
    def f(fein):
        s = Stueck(name, fein); s.dreh([(.17, 0), (.18, .03), (.17, .1), (.05, .13), (.03, .16)], 'plaste_blau' if name.endswith('1') else 'grau', 14); s.stab((0, 0, .1), (0, 0, 2.35), .013, .011, 'weiss', 6); s.rohr([(-.03, 0, 2.3), (.5, 0, 2.3)], .008, 'weiss', 5); n = 9 if fein else 2
        for k in range(n):
            u0, u1 = k / n, (k + 1) / n; w = lambda u, x: .055 * math.sin(u * 7 + x * 4.5) * (.3 + .7 * u) * (x + .15); z = lambda u: 2.29 - 1.75 * u; m = 3 if fein else 1
            for j in range(m):
                x0, x1 = j / m, (j + 1) / m; Q = [(.015 + .46 * x0, w(u1, x0), z(u1)), (.015 + .46 * x1, w(u1, x1), z(u1)), (.015 + .46 * x1, w(u0, x1), z(u0)), (.015 + .46 * x0, w(u0, x0), z(u0))]; F1 = (lerp(0, .49, x0), lerp(1, .12, u1), lerp(0, .49, x1), lerp(1, .12, u0)); F2 = (lerp(.51, 1, x0), F1[1], lerp(.51, 1, x1), F1[3]); U = [(x0, 1 - u1), (x1, 1 - u1), (x1, 1 - u0), (x0, 1 - u0)]
                s.bild(Q, bild, U, (0, -1, 0), F1); s.bild([(q[0], q[1] + .004, q[2]) for q in Q], bild, U, (0, 1, 0), F2)
        if fein:
            for k in range(6): s.ring((.002, 0, 2.2 - .31 * k), (0, 0, 1), .017, .004, 'weiss', 6, 3)
        return s
    return f
def vitrine(fein):
    """Theke eines japanischen Imbisses: beheizte Glasvitrine mit Kroketten und Spießen, darunter Holz, Preisschilder"""
    s = Stueck('vitrine', fein); f = fein; s.box(-1.1, 1.1, -.26, .3, .04, .82, 'zeder', fase=.008); s.box(-1.08, 1.08, -.23, .28, 0, .04, 'schwarz', ohne='uo'); s.box(-1.13, 1.13, -.31, .32, .82, .86, 'chrom', fase=.006); s.box(-1.1, 1.1, -.27, .3, 1.28, 1.31, 'chrom', fase=.005); s.box(-1.08, 1.08, .26, .28, .86, 1.28, 'milch', ohne='uohlr')
    for x in (-1.1, -.01, 1.08): s.box(x, x + .02, -.27, -.25, .86, 1.28, 'chrom', ohne='uo'); s.box(x, x + .02, .26, .28, .86, 1.28, 'chrom', ohne='uo')
    s.box(-1.06, 1.06, -.12, .26, 1.07, 1.078, 'glas'); rng = np.random.default_rng(8)
    for j, (y, z) in enumerate(((-.13, .86), (.07, 1.078))):
        for k in range(5):
            x = -.86 + .43 * k; s.box(x - .19, x + .19, y - .1, y + .12, z, z + .015, 'alu', fase=.004)
            if not f: s.box(x - .16, x + .16, y - .08, y + .1, z + .015, z + .05, 'frittiert', ohne='u'); continue
            m = ('frittiert', 'fleisch', 'frittiert', 'reis', 'frittiert')[(k + j * 2) % 5]; i = s.zahl(); s.schlauch([(0, -.035, .018, .02, .01), (0, -.02, .02, .038, .018), (0, .02, .02, .038, .018), (0, .035, .018, .02, .01)], m, 7, T(x - .13, y - .055, z + .012)); s.kopie(i, *[T(.088 * a + rng.normal(0, .004), .078 * b, .002) for a in range(4) for b in range(2) if a + b])
            s.box(x - .05, x + .05, y - .108, y - .102, z + .018, z + .075, 'papier')
    if f: s.box(-.35, .05, -.05, .12, 1.31, 1.42, 'papier', fase=.004); s.dreh([(.05, 1.31), (.06, 1.45), (.05, 1.47)], 'plaste_gruen', 10, T(.5, .0, 0)); s.dreh([(.05, 1.31), (.05, 1.42)], 'lederbraun', 10, T(.68, .02, 0)); s.dreh([(.06, 0), (.13, .09), (.14, .1)], 'bambus', 12, T(.85, 0, 1.31))
    return s

# ---------- Kutsche ----------
def pferd(s, M):
    """Das Pferd aus der Tierwelt der App (eigenes Modell), im Stand"""
    import bpy
    alt = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(H.LEBEN, '..', 'tiere', 'pferd.glb')); neu = [o for o in bpy.data.objects if o not in alt]; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); mi = s.mi('pferd-braun'); u = s.uv()
    for name, jede in (('mittel' if s.fein else 'fern', 1), ('locken', 2 if s.fein else 9)):   # Mähne und Schweif bestehen aus einzelnen Strähnen: davon nur jede zweite, dafür breiter
        ob = next(o for o in neu if o.type == 'MESH' and o.name.split('.')[0] == name); ev = ob.evaluated_get(dg); me = ev.to_mesh(); me.calc_loop_triangles(); W = ob.matrix_world; P = [W @ v.co for v in me.vertices]; uv = me.uv_layers.active.data; vs = {}
        von = list(range(len(P)))
        def wurzel(i):
            while von[i] != i: von[i] = von[von[i]]; i = von[i]
            return i
        if jede > 1:
            for t in me.loop_triangles: a, b, c = (wurzel(i) for i in t.vertices); von[b] = a; von[wurzel(c)] = a
            nr = {}; [nr.setdefault(wurzel(i), len(nr)) for i in range(len(P))]; mitte = {}; [mitte.setdefault(wurzel(i), []).append(P[i]) for i in range(len(P))]; mitte = {k: sum(l, Vector()) / len(l) for k, l in mitte.items()}; P = [mitte[wurzel(i)] + (p - mitte[wurzel(i)]) * (1.12 if s.fein else 1.5) for i, p in enumerate(P)]
        for t in me.loop_triangles:
            if jede > 1 and nr[wurzel(t.vertices[0])] % jede: continue
            v = [vs.get(i) or vs.setdefault(i, s.bm.verts.new(M @ P[i])) for i in t.vertices]
            try: f = s.bm.faces.new(v)
            except ValueError: continue
            f.material_index = mi
            for l, k in zip(f.loops, t.loops): l[u].uv = uv[k].uv
        ev.to_mesh_clear()
    for o in neu: bpy.data.objects.remove(o, do_unlink=True)
def kutschrad(s, x, y, Rr, M=Matrix()):
    Q = M @ T(x, y, Rr); s.ring((0, 0, 0), (1, 0, 0), Rr - .02, (.02, .022), 'gummi', 30, 5, Q); s.ring((0, 0, 0), (1, 0, 0), Rr - .06, (.024, .022), 'kutschrot', 30, 5, Q)
    s.dreh([(.03, -.09), (.055, -.06), (.06, .04), (.045, .08), (.02, .1)], 'kutschrot', 12, Q @ R(90 if x > 0 else -90, 'Y'))
    n = 14 if s.fein else 6
    for k in range(n): a = 2 * PI * k / n; s.rohr([(0, .05 * math.cos(a), .05 * math.sin(a)), (0, (Rr - .07) * math.cos(a), (Rr - .07) * math.sin(a))], [.017, .012] if s.fein else .02, 'kutschrot', 5, Q, zu=(False, False))
def kutsche(fein):
    """Fiaker in Florenz: offener Wagen mit zurückgeklapptem Verdeck, ein Pferd, der Kutscher wartet auf dem Bock. Vorn ist -y"""
    s = Stueck('kutsche', fein); f = fein; pferd(s, T(0, -1.55, 0)); [kutschrad(s, q * .66, 1.95, .52) for q in (-1, 1)]; [kutschrad(s, q * .58, .42, .41) for q in (-1, 1)]
    s.stab((-.66, 1.95, .52), (.66, 1.95, .52), .025, .025, 'schwarz', 6); s.stab((-.58, .42, .41), (.58, .42, .41), .025, .025, 'schwarz', 6)
    # Wagenkasten: tiefer Einstieg in der Mitte
    s.schlauch([(0, .72, .82, .40, .13), (0, .80, .76, .46, .20), (0, 1.0, .62, .48, .13), (0, 1.35, .60, .48, .12), (0, 1.55, .74, .50, .26), (0, 1.95, .86, .52, .34), (0, 2.25, .98, .50, .28), (0, 2.33, 1.02, .42, .18)], 'kutsche', 18, None, 5)
    s.schlauch([(0, 1.62, 1.03, .40, .06), (0, 1.68, 1.06, .44, .09), (0, 2.02, 1.06, .44, .09), (0, 2.08, 1.05, .42, .07)], 'sitzrot', 14, None, 5); s.box(-.44, .44, 2.03, 2.16, 1.05, 1.55, 'sitzrot', R(0, 'X'), fase=.04); s.box(-.36, .36, .86, 1.12, .92, 1.0, 'sitzrot', fase=.03)
    for k in range(5 if f else 2):   # Falten des Verdecks
        z = 1.30 + .07 * k; s.schlauch([(0, 2.10, z, .50, .05), (0, 2.24 + .05 * k, z + .02, .52, .06), (0, 2.40 + .04 * k, z + .03, .50, .045)], 'leder', 10, None, 4)
    i = s.zahl(); s.rohr([(.5, 1.5, .95), (.52, 1.75, 1.18), (.53, 2.05, 1.32)], .02, 'schwarz', 6, rund=2)   # Armlehne
    s.rohr([(.42, 2.42, .62), (.45, 2.15, .50), (.45, 1.75, .50), (.42, 1.5, .62)], .02, 'schwarz', 5, rund=2); s.rohr([(.38, .15, .60), (.4, .4, .48), (.38, .72, .60)], .018, 'schwarz', 5, rund=2)
    bogen(s, 1.95, .52, .60, 12, 150, .07, 'kutsche', T(.66, 0, 0), 9, .012); bogen(s, .42, .41, .48, 20, 150, .06, 'kutsche', T(.58, 0, 0), 8, .012)
    s.box(.50, .60, .60, .70, 1.0, 1.16, 'kutsche', fase=.01); s.box(.603, .606, .615, .685, 1.02, 1.14, 'licht'); s.dreh([(.05, 1.16), (.03, 1.2), (.012, 1.24)], 'chrom', 8, T(.55, .65, 0))   # Laterne
    s.rohr([(.24, .1, .66), (.33, -.5, .80), (.345, -1.2, .95), (.33, -2.15, 1.05)], .021, 'kutsche', 6, rund=2)   # Schere
    s.kopie(i, Matrix.Scale(-1, 4, (1, 0, 0)))
    s.box(-.40, .40, .22, .62, 1.12, 1.17, 'kutsche', fase=.01); s.schlauch([(0, .24, 1.21, .36, .04), (0, .30, 1.22, .39, .055), (0, .58, 1.22, .39, .055), (0, .62, 1.21, .36, .04)], 'leder', 12, None, 5); s.box(-.38, .38, .36, .60, .72, 1.12, 'kutsche', fase=.01); s.box(-.40, .40, -.28, .38, .68, .71, 'kutsche', fase=.006); s.box(-.40, .40, -.012, .012, 0, .42, 'kutsche', T(0, -.28, .70) @ R(20, 'X'), fase=.005)
    # Geschirr und Zügel
    P = lambda dy: (0, -1.55 + dy)
    for dy, rx, rz, zc in ((-.42, .235, .34, 1.12), (.05, .275, .36, 1.12)): s.rohr([(rx * math.cos(a), P(dy)[1], zc + rz * math.sin(a)) for a in [2 * PI * k / 16 for k in range(16)]], .015, 'schwarz', 4, geschlossen=True) if f else None
    mass, K = reiter(s, 'Male_Adult_14', 2600 if f else 2600, (0, .42, 1.36), [(.12, .02, 1.42), (-.12, .02, 1.42)], [(.15, -.14, .82), (-.15, -.14, .82)], neigung=8, gr=1.0, farben=('#23262d', '#2c2a28'), masken='ma14', nick=2)
    x, y, bx, by, z = mass; s.dreh([(bx + .085, 0), (bx + .09, .006), (bx + .022, .016), (bx + .018, .085), (bx + .006, .1)], 'stroh', 20, K @ T(x, y + .012, z - .075)); s.dreh([(bx + .0205, .018), (bx + .0200, .046)], 'schwarz', 20, K @ T(x, y + .012, z - .075), zu=(False, False)) if f else None
    if f:
        for q in (-1, 1): s.rohr([(q * .1, -.02, 1.42), (q * .16, -.9, 1.36), (q * .14, -2.2, 1.46), (q * .07, -2.62, 1.38)], .006, 'schwarz', 3, rund=2)
    return s

TON = dict(mo_frau1=(.5, .02, .02), mo_mann1=(.02, .08, .35), mo_mann2=(.75, .75, .73), mo_frau2=(.7, .2, .3), mo_paar1=(.02, .02, .022), mo_paar2=(.4, .41, .43), mo_last=(.02, .1, .3), mo_bote=(.5, .02, .02), mo_korb=(.02, .1, .35), mo_zwei=(.5, .02, .02), mo_kasten=(.75, .74, .7), moped=(.03, .1, .35), scooter=(.5, .5, .52), cyclo=(.03, .12, .3))
SCHILDER_V = {'schild_pho': 'v_pho', 'schild_cafe': 'v_cafe', 'schild_mode': 'v_thoitrang', 'schild_taphoa': 'v_taphoa', 'schild_schuhe': 'v_giay', 'schild_moped': 'v_suaxe'}; HOCH_V = {'hoch_pho': 'v_h_pho', 'hoch_hotel': 'v_h_khach', 'hoch_apotheke': 'v_h_thuoc', 'hoch_bier': 'v_h_bia', 'hoch_nem': 'v_h_nem'}
SCHILDER_J = {'schild_yaoya': 'j_yaoya', 'schild_sozai': 'j_sozai', 'schild_ocha': 'j_ocha', 'schild_sakana': 'j_sakana'}; HOCH_J = {'hoch_sake': 'j_s_sake', 'hoch_kissa': 'j_s_kissa', 'hoch_hana': 'j_s_hana'}; FAHNEN = {'fahne1': 'j_f_korokke', 'fahne2': 'j_f_yasui', 'fahne3': 'j_f_shoten'}
GRUPPEN = [['moped', 'scooter', 'cyclo', 'blumenrad'], ['moped', 'cyclo'], ['haendlerin', 'kueche', 'niedertisch', 'niedertisch2'], ['kleider', 'hausrat', 'kartons', 'vitrine', 'regal'], ['markise', 'markise_rot', 'markise_blau', 'plane'], list(SCHILDER_V), list(SCHILDER_J) + list(HOCH_V), list(HOCH_J) + list(FAHNEN), ['kutsche'], ['mo_frau1', 'mo_mann1', 'mo_mann2', 'mo_frau2'], ['mo_paar1', 'mo_paar2', 'mo_last', 'mo_bote'], ['mo_korb', 'mo_zwei', 'mo_kasten']]
def buch(name):
    if name == 'moped': return {n: (f, 1024, 1024, .26 if n in ('mo_mann2', 'mo_frau2', 'mo_paar1', 'mo_kasten') else .24) for n, f in MOPED.items()}
    if name == 'kutsche': return {'kutsche': (kutsche, 2048, 2048, .24)}
    S = {'moped': (moped, 1024, 1024, .24), 'scooter': (scooter_steht, 1024, 1024, .26), 'cyclo': (cyclo, 1024, 1024, .24), 'blumenrad': (blumenrad, 768, 768, .24), 'haendlerin': (haendlerin, 1024, 1024, .24), 'kueche': (kueche, 1024, 768, .3), 'niedertisch': (niedertisch, 512, 512, .35), 'niedertisch2': (niedertisch2, 512, 512, .35), 'kleider': (kleider, 1024, 768, 0), 'hausrat': (hausrat, 1024, 768, .22), 'kartons': (kartons, 768, 768, .3), 'regal': (regal, 768, 768, .22), 'markise': (markise, 512, 512, 0), 'markise_rot': (markise_rot, 512, 512, 0), 'markise_blau': (markise_blau, 512, 512, 0), 'plane': (plane_blau, 512, 512, 0), 'vitrine': (vitrine, 1024, 512, .25)}
    for n, b in SCHILDER_V.items(): S[n] = (tafel_breit(n, b, leuchten=n in ('schild_mode', 'schild_cafe')), 768, 256, 0)
    for n, b in SCHILDER_J.items(): S[n] = (tafel_breit(n, b, 2.9, .72, leuchten=False), 768, 256, 0)
    for n, b in {**HOCH_V, **HOCH_J}.items(): S[n] = (tafel_hoch(n, b), 384, 512, 0)
    for n, b in FAHNEN.items(): S[n] = (nobori(n, b), 256, 512, 0)
    return S
