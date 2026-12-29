# Gestellte Ladeninnenräume für die Wüsten- und Basarbausätze: jede Auslage ist eine kleine Kulisse aus Kästen, Walzen und Kugeln und wird einmal gerendert.
# Der Atlas bekommt nur das fertige Bild. Alles ist selbst gestellt (CC0), Marken und Aufdrucke gibt es keine
# Aufruf zum Ansehen: blender -b --factory-startup -P wueste_auslagen.py -- <Ausgabeordner> [name,name]
import bpy, bmesh, math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from laeden import Buehne

AW, AH = 2.30, 1.95            # Feld einer Auslage in Metern: Rückseite eines offenen Ladens
R = math.radians
WEISS, CREME, HOLZ, HOLZD, STAHL = (.74, .72, .66), (.66, .58, .42), (.34, .19, .085), (.12, .06, .028), (.42, .43, .44)
GOLD, KUPFER, SILBER = (.80, .52, .16), (.72, .30, .14), (.72, .72, .74)
WARM = (1, .80, .52)


class Kulisse(Buehne):
    """Bühne mit Metall, Falten und Mustern"""
    def mat(self, farbe, rau=.6, streu=.14, licht=0., metall=0.):
        k = (tuple(farbe), rau, streu, licht, metall)
        if k not in self.m:
            m = super().mat(farbe, rau, streu, licht); m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = metall; self.m[k] = m; self.m.pop((tuple(farbe), rau, streu, licht), None)
        return self.m[k]

    def scheibe(self, x, y, z, r, d, farbe, kipp=0., dreh=0., **kw):
        """Teller, Mitte in (x, y, z), schaut zum Betrachter"""
        return self._ob(('walze', .86), x, y, z, r, d, r, farbe, dreh=(90 + kipp, 0, dreh), **kw)

    def teller(self, x, y, z, r, farbe, kipp=0., **kw):
        """Getriebener Teller: Rand, Spiegel, Kranz aus Buckeln"""
        self.scheibe(x, y, z, r, .02, farbe, kipp, **kw); self.scheibe(x, y, z + .012, r * .80, .012, tuple(c * .55 for c in farbe), kipp, **kw); self.scheibe(x, y, z + .018, r * .74, .012, farbe, kipp, **kw); self.scheibe(x, y, z + .025, r * .30, .012, tuple(c * .6 for c in farbe), kipp, **kw); self.scheibe(x, y, z + .031, r * .24, .012, farbe, kipp, **kw)
        n = max(8, int(r * 70))
        for i in range(n):
            w = 2 * math.pi * i / n; self.kugel(x + r * .52 * math.cos(w), y + r * .52 * math.sin(w), z + .024, r * .06, r * .06, .01, farbe, **kw)

    def dreh(self, x, y, z, prof, farbe, n=14, **kw):
        """Drehkörper [(Radius, Höhe), ...] auf (x, y, z): Kannen, Töpfe, Lampen"""
        bm = bmesh.new(); ringe = [[bm.verts.new((x + r * math.cos(2 * math.pi * i / n), -z + r * math.sin(2 * math.pi * i / n), y + h)) for i in range(n)] for r, h in prof]
        for a, b in zip(ringe, ringe[1:]):
            for i in range(n):
                bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        me = bpy.data.meshes.new('d'); bm.to_mesh(me); bm.free(); me.materials.append(self.mat(farbe, **kw))
        for p in me.polygons:
            p.use_smooth = True
        self.sc.collection.objects.link(bpy.data.objects.new('d', me))

    def stoff(self, x0, x1, y0, y1, z, farben, falten=4, tief=.03, schraeg=0., muster='quer', saat=1):
        """Hängender Stoff mit Falten. farben: eine oder mehrere, als Streifen quer oder längs"""
        g = random.Random(saat); nx, ny = falten * 6, 16; ph = g.uniform(0, 6); P = lambda i, j: (x0 + (x1 - x0) * i / nx + schraeg * (1 - j / ny), -(z + tief * math.sin(i / nx * falten * 2 * math.pi + ph) * (.5 + .5 * (1 - j / ny)) + .3 * tief * math.sin(i * 1.7 + ph)), y0 + (y1 - y0) * j / ny + (.012 * math.sin(i * .9 + ph) if j == 0 else 0))
        me = bpy.data.meshes.new('s'); vs = [P(i, j) for j in range(ny + 1) for i in range(nx + 1)]; fs = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
        me.from_pydata(vs, [], fs)
        for f in farben:
            me.materials.append(self.mat(f, rau=.95, streu=.03))
        for p in me.polygons:
            j, i = divmod(p.index, nx); p.use_smooth = True; p.material_index = (j if muster == 'quer' else i // 2) * (1 if muster != 'quer' else 1) // 2 % len(farben) if len(farben) > 1 else 0
        me.update(); self.sc.collection.objects.link(bpy.data.objects.new('s', me))

    def birne(self, x, y, z, kraft=16.):
        self.walze(x, y + .04, z, .02, .05, (.05, .05, .05)); self.walze(x, y + .08, z, .004, .6, (.04, .04, .04)); self.kugel(x, y, z, .038, .046, .038, (1, .84, .58), licht=kraft)

    def roehre(self, x0, x1, y, z):
        self.kasten(x0, y + .02, z - .03, x1, y + .05, z + .03, WEISS); self.kasten(x0, y - .012, z - .014, x1, y + .014, z + .014, (.90, .97, 1), licht=9., streu=0)


def zimmer(b, wand=CREME, boeden=(), holz=HOLZ, tief=-.95, unten=None, licht='birne', boden=(.36, .30, .23), bretttief=.30):
    """Kleiner Raum mit Rückwand, Seiten, Decke, Boden und Regalbrettern. unten: Ölfarbe bis 1,1 m wie in jedem zweiten Laden"""
    x = AW / 2 + .06; b.kasten(-x - .2, -.2, tief - .05, x + .2, 2.3, tief, wand, streu=.02, rau=.85); b.kasten(-x - .2, -.06, tief, x + .2, 0, .25, boden, streu=.02); b.kasten(-x - .2, 2.02, tief, x + .2, 2.08, .25, tuple(c * .9 for c in wand), streu=.02)
    for s in (-x, x):
        b.kasten(s - .02, -.1, tief, s + .02, 2.1, .25, wand, streu=.02, rau=.85)
    if unten:
        b.kasten(-x, 0, tief - .01, x, 1.1, tief + .004, unten, streu=.02, rau=.35)
    for y in boeden:
        b.kasten(-x + .02, y - .03, tief, x - .02, y, tief + bretttief, holz)
        b.kasten(-x + .02, y - .036, tief + bretttief, x - .02, y + .004, tief + bretttief + .012, tuple(min(1, c * 1.25) for c in holz))
    if licht == 'birne':
        for bx in (-.52, .50):
            b.birne(bx, 1.72, -.30)
        b.licht(0, 1.95, -.15, 1.3, 26, (1, .87, .68)); b.licht(0, 1.5, 1.3, 1.8, 16, (1, .96, .90))
    elif licht == 'roehre':
        b.roehre(-.62, .62, 1.93, -.45); b.licht(0, 1.95, -.2, 1.3, 30, (.90, .97, 1)); b.licht(0, 1.5, 1.3, 1.8, 16, (1, .98, .95))
    else:
        b.licht(0, 1.95, -.15, 1.3, 20, WARM); b.licht(0, 1.5, 1.3, 1.8, 15, (1, .93, .84))
    return tief + bretttief * .5


def packung(b, z, x, y, zt, w, h, t, farben):
    """Schachtel mit hellem Feld und Streifen: ein Aufdruck ohne Marke"""
    f = z.choice(farben); b.kasten(x, y, zt - t / 2, x + w, y + h, zt + t / 2, f, rau=.4); e = zt + t / 2 + .002; g = z.choice([WEISS, (.80, .66, .20), CREME, (.70, .70, .72)]); hm = z.uniform(.35, .6)
    b.kasten(x + w * .12, y + h * hm, e - .004, x + w * .88, y + h * (hm + .28), e, g, streu=.03)
    if z.random() < .6:
        b.kasten(x + w * .05, y + h * .10, e - .004, x + w * .95, y + h * .18, e, z.choice(farben), streu=.03)


BUNT = [(.62, .05, .04), (.05, .17, .42), (.72, .48, .05), (.05, .30, .12), (.70, .66, .56), (.45, .10, .28), (.76, .28, .04), (.10, .34, .42), (.30, .13, .05)]
STOFFE = [(.42, .03, .05), (.03, .10, .30), (.60, .38, .06), (.05, .26, .17), (.56, .50, .38), (.30, .05, .22), (.62, .20, .05), (.04, .30, .34), (.09, .05, .04), (.66, .62, .54), (.55, .10, .18)]


def fluesschen(b, z, x, y, zt, r, h, f, deckel=None, **kw):
    b.walze(x, y, zt, r, h, f, **kw); b.walze(x, y + h, zt, r * 1.05, h * .12, deckel or tuple(c * .4 for c in f))


# ---------- Alltagsläden ----------
def kram(b, z):   # Krämer: volle Regale, Theke mit Waage und Bonbongläsern, Chipstüten an Schnüren
    u = z.uniform; zt = zimmer(b, (.60, .56, .46), (.98, 1.30, 1.62), (.42, .34, .25), unten=(.10, .26, .24), licht='roehre')
    for y in (.98, 1.30, 1.62):
        x = -1.12
        while x < 1.04:
            art = z.random(); w = u(.08, .17); n = z.randint(2, 4)
            if art < .42:
                f = [z.choice(BUNT)] ; h = u(.15, .24)
                for k in range(n):
                    packung(b, z, x + k * w, y, zt + .02, w * .95, h, .16, f)
                x += n * w + .01
            elif art < .75:
                r = u(.035, .052); f = z.choice(BUNT); h = u(.09, .15)
                for k in range(n + 1):
                    for s in range(2 if h < .12 else 1):
                        fluesschen(b, z, x + r + k * r * 2.05, y + s * h * 1.12, zt + .05, r, h, f, (.55, .55, .56), rau=.3); b.walze(x + r + k * r * 2.05, y + s * h * 1.12 + h * .3, zt + .05, r * 1.015, h * .4, WEISS)
                x += (n + 1) * r * 2.05 + .015
            else:
                f = z.choice([(.05, .20, .06), (.55, .36, .05), (.32, .10, .03), (.62, .60, .52)])
                for k in range(n + 1):
                    b.walze(x + .035 + k * .075, y, zt + .04, .032, .17, f, rau=.15); b.walze(x + .035 + k * .075, y + .17, zt + .04, .026, .05, f, oben=.4, rau=.15); b.walze(x + .035 + k * .075, y + .22, zt + .04, .013, .03, (.6, .1, .05))
                x += (n + 1) * .075 + .015
    b.kasten(-1.2, 0, -.42, .55, .80, -.10, (.36, .23, .12)); b.kasten(-1.2, .80, -.46, .59, .84, -.06, (.56, .52, .46), rau=.25)
    for i in range(6):
        b.kasten(-1.14 + i * .28, .10, -.10, -.90 + i * .28, .70, -.085, z.choice(BUNT[:6]), rau=.3); b.kasten(-1.10 + i * .28, .42, -.085, -.94 + i * .28, .60, -.08, WEISS)
    for i in range(5):
        x = -1.05 + i * .20; b.walze(x, .84, -.22, .075, .17, tuple(min(1, c * 1.2 + .1) for c in z.choice(BUNT)), rau=.1); b.walze(x, 1.01, -.22, .06, .03, (.60, .10, .06))
    b.kasten(.05, .84, -.38, .42, .98, -.14, (.62, .64, .66), rau=.3); b.kasten(.08, .985, -.36, .39, 1.0, -.16, (.75, .76, .77), rau=.2)
    for i in range(5):   # Säcke mit Reis und Bohnen rechts
        x, r = .72 + (i % 3) * .19, .115; b.dreh(x, 0, -.12 - (i // 3) * .28, [(0, 0), (r, .01), (r * 1.12, .18), (r * .98, .34), (r * .92, .36)], (.60, .52, .36), rau=.95); b.kugel(x, .345, -.12 - (i // 3) * .28, r * .9, .05, r * .9, z.choice([(.72, .62, .42), (.34, .12, .06), (.66, .55, .12), (.70, .68, .60), (.20, .24, .08)]), rau=.9)
    for i in range(9):   # Tüten an der Schnur
        x = -1.02 + i * .255
        for k in range(z.choice([2, 3])):
            b._ob(('kugel',), x + u(-.01, .01), 1.86 - k * .19, -.02 + u(-.01, .02), .075, .09, .028, z.choice(BUNT), dreh=(u(-8, 8), u(-20, 20), u(-6, 6)), rau=.25)
            b.kasten(x - .035, 1.83 - k * .19, .012, x + .035, 1.88 - k * .19, .018, CREME)


def brot(b, z):   # Bäckerei: Fladenbrot auf Holzgittern und in Stapeln, Bleche mit Gebäck
    u = z.uniform; zimmer(b, (.62, .55, .42), (), HOLZ, unten=(.60, .56, .48))
    for y in (.90, 1.18, 1.46, 1.74):   # Brotgestell
        for q in range(9):
            b.kasten(-1.14, y - .02, -.86 + q * .055, .28, y - .005, -.835 + q * .055, HOLZ)
        for i in range(7):
            for q in range(2):
                b._ob(('kugel',), -1.04 + i * .195 + u(-.02, .02), y + .025 + q * .028, -.56 + u(-.03, .03) - q * .12, .098, .024, .098, z.choice([(.66, .42, .19), (.58, .34, .13), (.72, .50, .26), (.50, .27, .10)]), dreh=(u(4, 16), 0, u(-8, 8)), rau=.9)
    for x in (-1.15, -.43, .29):
        b.kasten(x - .02, .0, -.88, x + .02, 1.95, -.40, HOLZD)
    b.kasten(.42, 0, -.90, 1.16, 1.95, -.80, (.24, .10, .06)); b.vieleck([(.52, .72), (1.06, .72), (1.06, 1.02), (.98, 1.14), (.79, 1.20), (.60, 1.14), (.52, 1.02)], -.79, (.02, .012, .01))   # Ofen
    b.kugel(.79, .80, -.70, .20, .07, .05, (1, .36, .06), licht=7.); b.kugel(.68, .78, -.70, .09, .10, .05, (1, .52, .12), licht=9.)
    for i in range(40):
        b.kasten(.42 + (i % 5) * .15, .02 + (i // 5) * .085, -.80, .56 + (i % 5) * .15, .095 + (i // 5) * .085, -.775, z.choice([(.36, .15, .08), (.42, .19, .10), (.30, .12, .07)]))
    b.kasten(-1.2, .0, -.36, 1.2, .62, -.06, (.46, .30, .16)); b.kasten(-1.2, .62, -.40, 1.2, .66, -.02, (.58, .56, .52), rau=.25)
    for i in range(6):   # Stapel vorn auf der Theke
        x = -1.0 + i * .235
        for k in range(z.randint(4, 7)):
            b._ob(('kugel',), x + u(-.012, .012), .685 + k * .030, -.20 + u(-.015, .015), .105, .021, .105, z.choice([(.68, .44, .20), (.60, .36, .15), (.74, .52, .28)]), dreh=(u(-5, 5), 0, u(-5, 5)), rau=.9)
    b.kasten(.50, .66, -.36, 1.12, .69, -.06, STAHL, rau=.3, metall=.8)
    for i in range(8):
        for k in range(4):
            b._ob(('kugel',), .545 + i * .075, .715, -.31 + k * .075, .034, .026, .024, z.choice([(.62, .32, .08), (.70, .42, .12), (.50, .22, .05)]), dreh=(0, 30, 0), rau=.35)


def apotheke(b, z):   # Apotheke: weiße Regale, dichte Schachtelreihen, Theke mit Leuchtkreuz-Grün
    zt = zimmer(b, (.76, .78, .76), (.30, .60, .90, 1.20, 1.50, 1.80), (.74, .76, .75), licht='roehre', boden=(.55, .55, .53))
    f = [(.72, .74, .74), (.70, .73, .75), (.10, .34, .52), (.08, .42, .30), (.62, .16, .12), (.76, .58, .20), (.44, .56, .66)]
    for y in (.90, 1.20, 1.50, 1.80):
        x = -1.13
        while x < 1.08:
            w, h, c = z.uniform(.05, .11), z.uniform(.09, .20 if y < 1.7 else .13), [z.choice(f)]
            for k in range(z.randint(2, 5)):
                if x < 1.08:
                    packung(b, z, x, y, zt + .03, w * .95, h, .14, c + [WEISS] * 2); x += w
            x += .012
    for x in (-.40, .38):
        b.kasten(x - .012, .84, -.95, x + .012, 1.98, -.62, (.74, .76, .75))
    b.kasten(-1.2, 0, -.40, 1.2, .86, -.12, (.78, .80, .79), rau=.25); b.kasten(-1.2, .86, -.44, 1.2, .90, -.08, (.12, .44, .32), rau=.2)
    b.kasten(-1.12, .12, -.12, .30, .74, -.112, (.40, .50, .50), rau=.08)
    for y in (.14, .44):
        for i in range(12):
            packung(b, z, -1.08 + i * .115, y, -.09, .10, z.uniform(.12, .22), .05, f)
    b.kugel(.78, .46, -.12, .17, .17, .02, (.06, .42, .22)); b.kugel(.84, .48, -.105, .14, .14, .02, (.78, .80, .79))
    for i in range(5):
        fluesschen(b, z, -.95 + i * .09, .90, -.22, .030, .13, z.choice([(.72, .74, .74), (.60, .30, .08), (.20, .42, .60)]), (.76, .76, .74))
    b.kasten(.42, .90, -.34, .74, 1.16, -.30, (.03, .03, .035), rau=.15); b.kasten(.44, .92, -.298, .72, 1.14, -.296, (.24, .42, .56), licht=.7, streu=0)


def friseur(b, z):   # Friseur: Spiegelwand mit Lampen, Drehstuhl, Fläschchen
    zimmer(b, (.62, .66, .66), (), HOLZ, licht='roehre', unten=(.12, .20, .32), boden=(.50, .48, .44))
    for x in (-.60, .52):
        b.kasten(x - .44, .98, -.94, x + .44, 1.78, -.92, (.56, .40, .16), rau=.3, metall=.6); b.kasten(x - .40, 1.02, -.925, x + .40, 1.74, -.915, (.44, .52, .56), rau=.06, streu=.02, metall=.75)
        for k in range(5):
            b.kugel(x - .34 + k * .17, 1.83, -.88, .032, .032, .032, (1, .93, .78), licht=6.)
        b.kasten(x - .46, .84, -.92, x + .46, .88, -.62, (.72, .70, .66), rau=.2); b.kasten(x - .44, .44, -.92, x + .44, .82, -.66, (.22, .11, .05))
        for k in range(9):
            r = z.uniform(.018, .03); fluesschen(b, z, x - .38 + k * .095, .88, -.72 + z.uniform(-.06, .06), r, z.uniform(.08, .19), z.choice([(.10, .36, .58), (.62, .10, .08), (.72, .72, .70), (.08, .36, .20), (.70, .50, .12)]), rau=.15)
        sx = x + .02; b.walze(sx, 0, -.30, .20, .04, SILBER, metall=.9, rau=.2); b.walze(sx, .04, -.30, .045, .36, SILBER, metall=.9, rau=.2)
        b.kasten(sx - .25, .40, -.52, sx + .25, .52, -.06, (.16, .02, .025), rau=.3); b.kasten(sx - .23, .52, -.18, sx + .23, 1.06, -.08, (.18, .022, .03), rau=.3); b.kasten(sx - .12, 1.08, -.16, sx + .12, 1.24, -.09, (.18, .022, .03), rau=.3)
        for s in (-1, 1):
            b.kasten(sx + s * .27 - .03, .66, -.48, sx + s * .27 + .03, .71, -.10, (.06, .06, .065)); b.kasten(sx + s * .27 - .015, .45, -.30, sx + s * .27 + .015, .67, -.27, SILBER, metall=.9, rau=.2)
    for i in range(4):
        b.kasten(-.10 + i * .07, 1.20 + (i % 2) * .22, -.945, -.045 + i * .07, 1.38 + (i % 2) * .22, -.935, z.choice(BUNT))


def handy(b, z):   # Telefonladen: Hüllen an der Lochwand, Glasvitrine mit Geräten
    zimmer(b, (.68, .68, .66), (), licht='roehre', boden=(.55, .53, .50)); b.kasten(-1.15, .92, -.95, 1.15, 1.98, -.93, (.62, .22, .05), streu=.02, rau=.4)
    for y in range(5):
        for x in range(17):
            f = z.choice([(.03, .03, .035), (.62, .05, .09), (.05, .20, .50), (.70, .68, .64), (.68, .50, .08), (.30, .08, .34), (.06, .36, .32), (.72, .36, .42)]); xx, yy = -1.09 + x * .133, 1.00 + y * .195
            b.kasten(xx, yy, -.92, xx + .088, yy + .155, -.905, f, rau=.3); b.kasten(xx + .010, yy + .105, -.904, xx + .038, yy + .145, -.901, (.02, .02, .02)); b.kugel(xx + .044, yy + .166, -.90, .006, .008, .01, SILBER)
    b.kasten(-1.2, 0, -.46, 1.2, .16, -.10, (.05, .06, .08)); b.kasten(-1.2, .16, -.46, 1.2, .86, -.44, (.60, .62, .64)); b.kasten(-1.2, .86, -.48, 1.2, .89, -.06, (.55, .62, .64), rau=.08)
    for x in (-1.18, -.40, .38, 1.16):
        b.kasten(x - .012, .16, -.12, x + .012, .88, -.10, SILBER, rau=.25, metall=.8)
    for y in (.17, .42, .66):
        b.kasten(-1.18, y - .012, -.44, 1.18, y, -.14, (.58, .64, .66), rau=.1)
        for i in range(15):
            x = -1.10 + i * .155; b.kasten(x - .036, y, -.24, x + .036, y + .150, -.228, (.02, .02, .025), rau=.1, dreh=(-14, 0, 0)); b.kasten(x - .031, y + .012, -.222, x + .031, y + .136, -.216, z.choice([(.12, .40, .70), (.60, .20, .42), (.20, .56, .42), (.74, .52, .18), (.42, .46, .72)]), licht=.9, dreh=(-14, 0, 0), streu=0)


def obst(b, z):   # Obst: gestufte Kisten, Bananen und Trauben an Haken, Zuckerrohr an der Wand
    u = z.uniform; zimmer(b, (.52, .54, .40), (), HOLZ, unten=(.16, .30, .16))
    F = [((.78, .26, .02), .044), ((.52, .03, .02), .042), ((.26, .42, .05), .042), ((.80, .62, .06), .044), ((.16, .03, .09), .032), ((.62, .40, .10), .040), ((.72, .12, .03), .046), ((.10, .22, .05), .05)]
    for reihe, (y, zv) in enumerate(((.02, -.04), (.30, -.24), (.58, -.44), (.86, -.64))):
        for i in range(5):
            x = -.92 + i * .46 + u(-.01, .01); f, r = F[(reihe * 3 + i * 2 + z.randint(0, 1)) % len(F)]; b.kasten(x - .215, y, zv - .16, x + .215, y + .15, zv + .10, (.50, .34, .17)); b.kasten(x - .20, y + .02, zv + .101, x + .20, y + .055, zv + .108, (.60, .43, .23)); b.kasten(x - .20, y + .085, zv + .101, x + .20, y + .12, zv + .108, (.60, .43, .23))
            n = int(.41 / (2 * r))
            for q in range(4):
                for p in range(n - q % 2):
                    b.kugel(x - .205 + r + (p + (q % 2) * .5) * 2 * r + u(-.004, .004), y + .16 + (3 - q) * .010 + u(0, .012), zv + .07 - q * .065, r, r * .95, r, f, rau=.38)
            if z.random() < .4:
                b.kasten(x - .05, y + .14, zv + .115, x + .06, y + .22, zv + .12, WEISS, streu=.02)
    for i in range(7):   # Bananen
        x = -1.0 + i * .33
        for k in range(16):
            w = k * .8; b._ob(('kugel',), x + .055 * math.cos(w), 1.66 - k * .014, -.42 + .055 * math.sin(w), .018, .072, .020, z.choice([(.82, .62, .08), (.76, .58, .10), (.62, .60, .12)]), dreh=(20 * math.sin(w), 0, 24 * math.cos(w)), rau=.5)
        b.walze(x, 1.70, -.42, .006, .3, (.05, .05, .05))
    for i in range(16):
        b.walze(.62 + i * .035, 1.0, -.90 + u(0, .04), .016, .95, z.choice([(.26, .34, .10), (.36, .20, .20), (.44, .42, .16)]), dreh=(0, 0, u(-4, 4)))


def papier(b, z):   # Schreibwaren und Bücher
    u = z.uniform; b_ = (.96, 1.27, 1.58, 1.86); zimmer(b, (.60, .56, .46), b_[:3], (.40, .27, .15), licht='roehre')
    for y in b_[:3]:
        x = -1.13
        while x < 1.10:
            w, h = u(.018, .048), u(.19, .27); b._ob(('kasten',), x + w / 2, y + h / 2, -.76, w, h, .19, z.choice(BUNT + [(.10, .05, .03), (.55, .50, .40), (.03, .08, .06), (.30, .04, .03)]), dreh=(0, 0, u(-2, 2)))
            if u(0, 1) < .55:
                b.kasten(x + w * .15, y + h * .62, -.664, x + w * .85, y + h * .80, -.660, (.74, .62, .30))
            x += w + .003
    b.kasten(-1.2, 0, -.50, 1.2, .66, -.12, (.34, .22, .12)); b.kasten(-1.2, .66, -.54, 1.2, .70, -.08, (.48, .35, .21))
    for i in range(14):
        x = -1.08 + i * .165; h = z.randint(2, 8)
        for k in range(h):
            b._ob(('kasten',), x + u(-.006, .006), .708 + k * .017, -.26, .145, .015, .20, z.choice(BUNT), dreh=(0, u(-6, 6), 0))
    for i in range(12):
        b.walze(-1.05 + i * .19, .06, -.06, .06, .38, z.choice(BUNT));
        for k in range(5):
            b.walze(-1.05 + i * .19 + u(-.03, .03), .40, -.06 + u(-.03, .03), .010, u(.10, .22), z.choice(BUNT), dreh=(u(-8, 8), 0, u(-8, 8)))
    for i in range(11):
        b.kasten(-1.08 + i * .20, 1.72, -.30, -.92 + i * .20, 1.94, -.29, z.choice(BUNT)); b.kasten(-1.06 + i * .20, 1.82, -.289, -.94 + i * .20, 1.92, -.285, CREME)


def suess(b, z):   # Zuckerbäcker: Bleche und Pyramiden mit Baklava
    u = z.uniform; zimmer(b, (.72, .62, .46), (1.02, 1.42), (.46, .18, .10), boden=(.55, .50, .42)); G = [(.62, .32, .06), (.70, .42, .10), (.54, .24, .04), (.74, .54, .22), (.30, .34, .06)]
    for y in (1.02, 1.42):
        for i in range(4):
            x = -.87 + i * .58; b.scheibe(x, y + .20, -.70, .20, .02, KUPFER if (i + y > 2) else SILBER, kipp=-24, metall=.95, rau=.25); f = z.choice(G)
            for q in range(5):
                for p in range(5):
                    dx, dy = (p - 2) * .066, (q - 2) * .066
                    if dx * dx + dy * dy < .027:
                        b._ob(('kasten',), x + dx, y + .20 + dy * .91, -.665 - dy * .40, .054, .052, .022, f, dreh=(-24, 0, 45), rau=.3)
    b.kasten(-1.2, 0, -.42, 1.2, .10, -.08, (.20, .06, .05)); b.kasten(-1.2, .10, -.42, 1.2, .82, -.40, (.70, .66, .58)); b.kasten(-1.2, .82, -.44, 1.2, .85, -.06, (.72, .68, .60), rau=.12)
    for y in (.12, .46):
        for i in range(6):
            x = -1.02 + i * .41; b.kasten(x - .185, y, -.36, x + .185, y + .025, -.10, SILBER, metall=.9, rau=.3); f = z.choice(G); art = z.randint(0, 2)
            for q in range(3):
                for p in range(5):
                    for e in range(3 - q):
                        xx, yy, zz = x - .14 + p * .070, y + .045 + e * .040, -.14 - q * .08
                        if art == 0:
                            b._ob(('kasten',), xx, yy, zz, .055, .034, .055, f, dreh=(0, 45, 0), rau=.3)
                        elif art == 1:
                            b.kugel(xx, yy, zz, .030, .026, .030, f, rau=.3)
                        else:
                            b._ob(('walze', 1.), xx, yy, zz, .020, .062, .020, f, dreh=(90, 0, 0), rau=.35)
    for i in range(5):
        b.kasten(-1.10 + i * .22, .85, -.40, -.94 + i * .22, .85 + .06 * z.randint(2, 4), -.22, z.choice([(.55, .06, .10), (.70, .60, .40), (.10, .24, .30)]))


def topf(b, z):   # Garküche: große Töpfe mit Nudeln, Linsen, Reis und Soße hinter Kacheln
    u = z.uniform; zimmer(b, (.70, .70, .66), (1.40,), STAHL, licht='roehre')
    for i in range(18):
        for k in range(5):
            b.kasten(-1.17 + i * .13, .86 + k * .11, -.945, -1.045 + i * .13, .965 + k * .11, -.94, (.72, .72, .68) if (i + k) % 5 else (.55, .08, .06), rau=.12, streu=.05)
    for i in range(16):
        b.dreh(-1.05 + (i % 8) * .29, 1.40 + (i // 8) * .10, -.80, [(.0, 0), (.055, 0), (.10, .07), (.105, .075)], (.70, .68, .62), rau=.25)
    b.kasten(-1.2, 0, -.50, 1.2, .72, -.10, (.62, .64, .65), rau=.3, metall=.8, streu=.02); b.kasten(-1.2, .72, -.54, 1.2, .76, -.06, (.66, .68, .69), rau=.25, metall=.8, streu=.02)
    F = [(.72, .56, .30), (.36, .20, .08), (.74, .70, .58), (.56, .07, .02), (.60, .36, .10)]
    for i, f in enumerate(F):
        x, r = -.92 + i * .46, .20; b.dreh(x, .76, -.30, [(r, 0), (r * 1.02, .26), (r * 1.08, .27), (r * 1.0, .275), (r * .96, .20)], SILBER, metall=.9, rau=.28); b.kugel(x, .98, -.30, r * .95, .075, r * .95, tuple(c * .8 for c in f), rau=.7)
        for k in range(170):
            w, q = u(0, 6.28), r * .88 * math.sqrt(u(0, 1)); h = .055 * math.sqrt(max(0, 1 - (q / r) ** 2)); b._ob(('kugel',), x + q * math.cos(w), 1.0 + h + u(0, .012), -.30 + q * math.sin(w), .013, .008, .020, f, dreh=(0, u(0, 180), 0), rau=.6)
    for i in range(6):
        b.walze(-1.02 + i * .08, .76, -.14, .026, .15, z.choice([(.52, .04, .02), (.70, .52, .10)]), rau=.2); b.walze(-1.02 + i * .08, .91, -.14, .012, .04, (.7, .7, .66))


def fleisch(b, z):   # Metzger: weiße Kacheln, Hälften an Haken, Tresen
    u = z.uniform; zimmer(b, (.72, .72, .70), (), licht='roehre', boden=(.50, .48, .46))
    for i in range(18):
        for k in range(14):
            b.kasten(-1.17 + i * .13, .02 + k * .14, -.945, -1.045 + i * .13, .155 + k * .14, -.94, (.74, .75, .74), rau=.12, streu=.05)
    b.walze(0, .75, -.50, .016, 2.4, STAHL, dreh=(0, 0, 90), metall=.9, rau=.3)
    for i in range(8):   # Hälften: Rippen, Fett und Keule
        x = -1.0 + i * .285; s = u(.85, 1.1); f = (.42, .06, .05)
        b.walze(x, 1.80, -.50, .006, .15, STAHL); b.kugel(x, 1.64, -.48, .085 * s, .17 * s, .075, f, rau=.45, streu=.1); b.kugel(x + .02, 1.36, -.48, .105 * s, .24 * s, .07, (.50, .10, .08), rau=.45, streu=.1); b.kugel(x - .045, 1.42, -.425, .030, .22 * s, .022, (.72, .60, .50), rau=.5)
        for k in range(6):
            b._ob(('kugel',), x + .03, 1.24 + k * .045, -.415, .062, .008, .012, (.70, .52, .44), dreh=(0, 0, 14), rau=.5)
    b.kasten(-1.2, 0, -.44, 1.2, .78, -.12, (.70, .71, .70), rau=.2, streu=.02); b.kasten(-1.2, .78, -.48, 1.2, .83, -.06, (.62, .60, .58), rau=.2)
    b.dreh(-.72, .83, -.28, [(.19, 0), (.19, .12), (0, .125)], (.42, .27, .13), n=18); b.kasten(-.80, .955, -.34, -.52, .965, -.28, SILBER, metall=.95, rau=.15); b.kasten(.35, .83, -.38, .72, .98, -.14, (.68, .69, .70), rau=.3); b.kasten(.38, .99, -.36, .69, 1.0, -.16, SILBER, metall=.9, rau=.2)
    for i in range(9):
        b.kugel(-.30 + (i % 5) * .11, .86, -.24 + (i // 5) * .11, .058, .032, .046, z.choice([(.48, .06, .05), (.40, .04, .04), (.55, .13, .10)]), rau=.4)


def nuesse(b, z):   # Rösterei: Schütten mit Nüssen, Gläser, Kaffeesäcke
    u = z.uniform; zt = zimmer(b, (.42, .27, .14), (1.12, 1.50), HOLZ); F = [(.60, .36, .16), (.42, .20, .07), (.74, .60, .38), (.16, .07, .03), (.52, .50, .20), (.66, .48, .26), (.30, .14, .06), (.70, .66, .54)]
    for y in (1.12, 1.50):
        for i in range(10):
            x = -1.02 + i * .227; b.walze(x, y, zt, .092, .22, z.choice(F), rau=.12); b.walze(x, y + .22, zt, .094, .04, (.54, .36, .12), metall=.7, rau=.3)
    for reihe, (y, zv) in enumerate(((.10, -.06), (.40, -.32), (.70, -.58))):
        for i in range(6):
            x = -.98 + i * .392; f = F[(i * 3 + reihe * 2) % 8]; b.kasten(x - .19, y, zv - .16, x + .19, y + .17, zv + .10, (.36, .19, .08)); b.kasten(x - .17, y + .172, zv - .14, x + .17, y + .176, zv + .08, tuple(c * .5 for c in f))
            for k in range(120):
                a, q = u(-.165, .165), u(-.135, .085); h = .07 * (1 - (a / .19) ** 2) * (1 - ((q + .03) / .14) ** 2); b._ob(('kugel',), x + a, y + .175 + max(0, h) + u(0, .01), zv + q, .016, .010, .011, f, dreh=(0, u(0, 180), u(-20, 20)), rau=.6)
            b.kasten(x - .05, y + .23, zv + .07, x + .05, y + .31, zv + .075, WEISS, streu=.02); b.walze(x, y + .15, zv + .072, .004, .1, STAHL)


def schneider(b, z):   # Schneider: Gewänder auf der Stange, Stoffballen, Nähmaschine
    u = z.uniform; zimmer(b, (.58, .52, .42), (1.62,), HOLZ, unten=(.26, .30, .34))
    for i in range(20):
        b._ob(('walze', 1.), -1.06 + (i % 10) * .235, 1.70 + (i // 10) * .11, -.80, .052, .22, .052, z.choice(STOFFE), dreh=(0, 0, 90), rau=.95)
    b.walze(0, .34, -.62, .012, 2.3, STAHL, dreh=(0, 0, 90), metall=.8)
    for i in range(9):   # lange Hemden
        x = -1.02 + i * .235; f = z.choice([(.72, .70, .64), (.40, .46, .54), (.22, .26, .32), (.62, .54, .40), (.30, .22, .16), (.52, .56, .54), (.10, .11, .14)]); b.stoff(x - .10, x + .10, .52 - u(0, .06), 1.42, -.62, [f], 2, .025, saat=i); b.vieleck([(x - .17, 1.22), (x - .09, 1.18), (x - .07, 1.45), (x - .11, 1.44)], -.60, f, rau=.95); b.vieleck([(x + .09, 1.18), (x + .17, 1.22), (x + .11, 1.44), (x + .07, 1.45)], -.60, f, rau=.95); b.kasten(x - .006, 1.12, -.585, x + .006, 1.42, -.580, tuple(c * .5 for c in f))
    b.kasten(-.95, .50, -.44, .35, .55, .02, (.40, .24, .11)); b.kasten(-.90, .0, -.40, -.84, .5, -.02, HOLZD); b.kasten(.24, .0, -.40, .30, .5, -.02, HOLZD)
    b.kasten(-.55, .55, -.28, -.02, .59, -.10, (.05, .05, .055), rau=.25); b.kasten(-.55, .59, -.24, -.45, .86, -.14, (.05, .05, .055), rau=.25); b.kasten(-.55, .78, -.24, -.08, .87, -.14, (.05, .05, .055), rau=.25); b.kasten(-.16, .60, -.23, -.08, .80, -.15, (.05, .05, .055), rau=.25); b.scheibe(-.59, .78, -.19, .07, .03, (.10, .10, .11)); b.kasten(-.42, .81, -.136, -.22, .84, -.134, GOLD)
    b.stoff(-.10, .32, .30, .56, .04, [(.05, .16, .34)], 3, .03, saat=3); b.dreh(.78, .0, -.25, [(.02, 0), (.02, .55), (.13, .60), (.17, .78), (.12, .98), (.19, 1.18), (.16, 1.28), (.05, 1.32), (.04, 1.40)], (.60, .50, .36)); b.stoff(.60, .96, .22, .95, -.08, [(.50, .05, .07)], 4, .04, saat=8)


def cafe(b, z):   # Kaffeehaus: Theke mit Samowar, Reihe Wasserpfeifen, Stühle
    u = z.uniform; zimmer(b, (.60, .50, .34), (1.18, 1.50), HOLZD, unten=(.08, .22, .18), boden=(.46, .40, .32))
    for i in range(9):   # Wasserpfeifen
        x = -1.0 + i * .25; f = z.choice([(.10, .22, .46), (.42, .05, .06), (.08, .34, .20), (.50, .30, .06)]); b.dreh(x, 1.18, -.78, [(.0, 0), (.055, 0), (.068, .05), (.028, .12), (.020, .13)], f, rau=.1); b.dreh(x, 1.31, -.78, [(.02, 0), (.028, .03), (.012, .06), (.024, .10), (.010, .14), (.04, .155), (.022, .19)], GOLD, metall=.95, rau=.2)
    for i in range(16):
        b.dreh(-1.06 + i * .14, 1.50, -.78, [(.0, 0), (.030, 0), (.024, .04), (.036, .09)], z.choice([(.66, .70, .70), (.60, .64, .62)]), rau=.08)
        if i % 3 == 0:
            b.dreh(-1.06 + i * .14, 1.62, -.80, [(.0, 0), (.05, 0), (.06, .05), (.03, .10), (.012, .13)], KUPFER, metall=.95, rau=.25)
    b.kasten(-1.2, 0, -.62, .10, .88, -.36, (.20, .09, .04)); b.kasten(-1.2, .88, -.66, .14, .92, -.32, (.62, .58, .50), rau=.2)
    for i in range(5):
        b.kasten(-1.14 + i * .25, .10, -.36, -.93 + i * .25, .78, -.352, (.28, .13, .055))
    b.dreh(-.72, .92, -.50, [(.10, 0), (.13, .02), (.13, .30), (.15, .32), (.07, .42), (.03, .46), (.04, .50)], GOLD, metall=.95, rau=.2, n=20); b.dreh(-.22, .92, -.50, [(.06, 0), (.10, .06), (.07, .15), (.03, .20), (.04, .24)], KUPFER, metall=.95, rau=.25)
    for i in range(6):
        b.dreh(-1.08 + i * .07 + (.5 if i > 3 else 0), .92, -.38, [(.0, 0), (.022, 0), (.020, .03), (.028, .07)], (.50, .16, .03), rau=.08)
    for x, dz in ((.40, -.30), (.92, -.16)):   # Bistrotisch aus Messing, geflochtene Stühle
        b.scheibe(x, .62, dz, .20, .02, GOLD, kipp=-90, metall=.95, rau=.2); b.walze(x, 0, dz, .02, .62, (.05, .05, .05))
        for s in (-1, 1):
            cx = x + s * .27; b.kasten(cx - .16, .40, dz - .14, cx + .16, .43, dz + .16, (.50, .34, .15))
            for a in (-.14, .14):
                b.walze(cx + a, 0, dz + .13, .014, .42, HOLZ); b.walze(cx + a, 0, dz - .13, .014, .88, HOLZ)
            for k in range(3):
                b.kasten(cx - .15, .58 + k * .10, dz - .145, cx + .15, .64 + k * .10, dz - .12, (.42, .26, .11))
        for a in (-.08, .06):
            b.dreh(x + a, .63, dz, [(.0, 0), (.022, 0), (.020, .03), (.028, .07)], (.50, .16, .03), rau=.08)


# ---------- Basar ----------
def gewuerz(b, z):   # Gewürze: Säcke mit Kegeln, Gläser, Kräuterbündel, Seifen
    u = z.uniform; zt = zimmer(b, (.54, .38, .22), (1.14, 1.44, 1.72), HOLZ); F = [(.66, .12, .02), (.80, .50, .03), (.42, .16, .04), (.30, .32, .07), (.72, .60, .34), (.50, .03, .05), (.12, .16, .42), (.60, .30, .06), (.24, .10, .03), (.62, .18, .24), (.16, .24, .06)]
    for y in (1.14, 1.44, 1.72):
        for i in range(13):
            x = -1.06 + i * .177; b.walze(x, y, zt, .068, .17, F[(i * 5 + int(y * 7)) % 11], rau=.1); b.walze(x, y + .17, zt, .070, .035, z.choice([HOLZD, (.52, .34, .10)])); b.kasten(x - .035, y + .05, zt + .062, x + .035, y + .11, zt + .070, CREME, streu=.02)
    for reihe, (y, zv, n, r) in enumerate(((.0, -.06, 7, .150), (.30, -.36, 7, .150), (.60, -.62, 7, .145))):
        b.kasten(-1.2, -.02, zv - .17, 1.2, y, zv + .16, HOLZD)
        for i in range(n):
            x = -1.0 + i * .333 + u(-.01, .01); f = F[(i * 4 + reihe * 3) % 11]; b.dreh(x, y, zv, [(r * .86, 0), (r * 1.06, .10), (r * .98, .20), (r * 1.10, .215), (r * 1.12, .24), (r * .96, .245), (r * .92, .21)], (.62, .52, .34), rau=.98, n=18)
            b.dreh(x, y + .20, zv, [(r * .94, 0), (r * .52, .10), (.012, .215), (0, .22)], f, rau=1., n=24, streu=.05)
            for k in range(26):
                w, q = u(0, 6.28), u(.1, .92) * r; b.kugel(x + q * math.cos(w), y + .205 + (1 - q / r / .94) * .21, zv + q * math.sin(w), .010, .008, .010, tuple(c * u(.6, 1.4) for c in f), rau=1.)
            if i % 2 == reihe % 2:
                b.kasten(x - .055, y + .40, zv + .01, x + .055, y + .47, zv + .015, WEISS, streu=.02); b.walze(x, y + .28, zv + .01, .004, .14, HOLZ)
    for i in range(10):
        x = -1.02 + i * .225
        for k in range(14):
            b._ob(('kugel',), x + u(-.045, .045), 1.88 - k * .011, -.18 + u(-.03, .03), .010, .060, .012, z.choice([(.28, .30, .10), (.40, .34, .14), (.44, .10, .05), (.20, .26, .10)]), dreh=(u(-18, 18), 0, u(-22, 22)))


def kupfer(b, z):   # Kupferschmied: Teller dicht an der Wand, Kannen, Lampen, große Tabletts
    u = z.uniform; zimmer(b, (.22, .13, .08), (.98,), HOLZD); M = [KUPFER, GOLD, (.78, .44, .16), (.62, .40, .16), SILBER, (.70, .46, .14)]
    for y, n, r, v in ((1.76, 8, .14, 0), (1.46, 7, .155, .5), (1.17, 8, .125, 0)):
        for i in range(n):
            b.teller(-1.04 + (i + v * .5) * (2.10 / (n - 1 + v)), y + u(-.015, .015), -.90, r * u(.86, 1.06), z.choice(M), metall=.95, rau=.24, streu=.1)
    P = [[(0, 0), (.055, 0), (.05, .03), (.10, .10), (.10, .17), (.04, .26), (.035, .33), (.055, .35), (.02, .40), (.03, .43)], [(0, 0), (.08, 0), (.12, .08), (.12, .16), (.07, .21), (.09, .24)], [(0, 0), (.05, 0), (.03, .03), (.085, .10), (.06, .19), (.025, .24), (.045, .30)], [(0, 0), (.10, 0), (.10, .14), (.13, .16)]]
    for i in range(11):
        b.dreh(-1.06 + i * .21, .98, -.76, [(r * .85, h * .72) for r, h in z.choice(P)], z.choice(M), metall=.95, rau=.22, n=20)
    for y, zv in ((.0, -.08), (.34, -.36), (.66, -.58)):
        b.kasten(-1.2, -.02, zv - .16, 1.2, y, zv + .14, (.30, .07, .06))
        for i in range(8):
            b.dreh(-1.0 + i * .287 + u(-.02, .02), y, zv, [(r * u(.95, 1.15), h) for r, h in z.choice(P)], z.choice(M), metall=.95, rau=.22, n=20)
    for x, y, r in ((-.98, .30, .29), (.96, .32, .31)):
        b.teller(x, y, .02, r, GOLD, kipp=-12, metall=.95, rau=.25)
    for i in range(6):   # durchbrochene Lampen
        x = -.92 + i * .37; b.walze(x, 1.78, -.20, .004, .3, (.03, .03, .03)); b.dreh(x, 1.52, -.20, [(.012, 0), (.055, .03), (.082, .10), (.062, .18), (.020, .22), (.026, .26)], z.choice(M), metall=.95, rau=.25)
        for k in range(26):
            w, h = u(0, 6.28), u(.05, .17); b.kugel(x + .080 * math.cos(w), 1.52 + h, -.20 + .080 * math.sin(w), .007, .010, .007, (1, .72, .30), licht=7.)


def laternen(b, z):   # Laternen: buntes Glas in Messing, dicht an dicht, alle leuchten
    u = z.uniform; zimmer(b, (.20, .12, .09), (), HOLZD, licht='nur'); G = [(.80, .035, .02), (.95, .36, .02), (.02, .34, .06), (.015, .09, .62), (.90, .66, .30), (.36, .02, .20), (.01, .30, .34)]
    def lampe(x, y, zt, s, f1, f2):
        b.walze(x, y + .30 * s, zt, .004, 2.1 - y, (.03, .03, .03)); b.dreh(x, y, zt, [(.02 * s, -.04 * s), (.075 * s, 0), (.08 * s, .012 * s)], GOLD, metall=.95, rau=.25, n=8)
        for k in range(8):
            w = 2 * math.pi * k / 8; px, pz = x + .078 * s * math.sin(w), zt + .078 * s * math.cos(w)
            for j, (hy, hh, hl) in enumerate(((.040, .036, .55), (.095, .066, 1.), (.150, .036, .42))):   # drei kleine Scheiben übereinander, die mittlere vor der Birne am hellsten
                b._ob(('kasten',), px, y + hy * s, pz, .055 * s, hh * s, .006, f1 if (k + j) % 2 else f2, dreh=(0, -math.degrees(w), 0), licht=hl * u(.75, 1.15), streu=.05)
            for hy in (.061, .129):
                b._ob(('kasten',), px * 1. + .004 * math.sin(w), y + hy * s, pz + .004 * math.cos(w), .062 * s, .008 * s, .008, GOLD, dreh=(0, -math.degrees(w), 0), metall=.9, rau=.3)
            b._ob(('kasten',), px + .004 * math.sin(w), y + .095 * s, pz + .004 * math.cos(w), .006 * s, .066 * s, .008, GOLD, dreh=(0, -math.degrees(w), 0), metall=.9, rau=.3); b.walze(x + .090 * s * math.sin(w + .39), y + .012, zt + .090 * s * math.cos(w + .39), .007 * s, .17 * s, GOLD, metall=.9, rau=.3)
        b.dreh(x, y + .18 * s, zt, [(.095 * s, 0), (.09 * s, .012 * s), (.05 * s, .07 * s), (.028 * s, .10 * s), (.034 * s, .115 * s), (.008 * s, .15 * s)], GOLD, metall=.95, rau=.25, n=8)
    for zt, y0, n, s in ((-.85, .95, 9, .95), (-.60, 1.22, 8, 1.05), (-.36, 1.44, 7, 1.1)):
        for i in range(n):
            f = z.sample(G, 2); lampe(-1.04 + i * 2.08 / (n - 1) + u(-.03, .03), y0 + u(-.07, .10), zt, s * u(.8, 1.15), *f)
    b.kasten(-1.2, 0, -.55, 1.2, .26, -.02, (.28, .05, .05)); b.kasten(-1.2, .26, -.60, 1.2, .56, -.38, (.28, .05, .05))
    for i in range(7):
        f = z.sample(G, 2); lampe(-1.0 + i * .333, .32, -.18, 1.25, *f)
    for i in range(8):
        f = z.sample(G, 2); lampe(-1.0 + i * .286, .62, -.48, 1.15, *f)


def stoff(b, z):   # Stoffe: Ballen im Regal, Tücher als Vorhang nebeneinander
    u = z.uniform; b_ = (.30, .62, .94, 1.26, 1.58); zimmer(b, (.50, .42, .32), b_, HOLZ, bretttief=.34)
    for y in (0,) + b_:
        x = -1.14
        while x < 1.10:
            w = u(.13, .19); f = z.choice(STOFFE); n = z.randint(3, 5)
            for k in range(n):
                g = f if k % 2 else z.choice(STOFFE); b._ob(('kasten',), x + w / 2, y + .028 + k * .054, -.76, w * .96, .048, .34, g, rau=.95); b._ob(('walze', 1.), x + w / 2, y + .028 + k * .054, -.59, .024, w * .96, .024, g, dreh=(0, 0, 90), rau=.95)
            x += w + .006
    S = [[(.52, .04, .07), (.74, .52, .14)], [(.04, .20, .42), (.62, .60, .50)], [(.62, .42, .06)], [(.05, .30, .24), (.70, .60, .36), (.05, .30, .24)], [(.44, .06, .30), (.72, .40, .50)], [(.70, .66, .56), (.30, .10, .06)], [(.70, .24, .04)], [(.08, .08, .20), (.66, .48, .16)]]
    b.walze(0, .77, -.05, .010, 2.3, STAHL, dreh=(0, 0, 90))
    for i in range(8):
        if i in (3, 4):
            continue
        x = -1.12 + i * .285; b.stoff(x, x + .25, u(.42, .80), 1.92, -.05, S[i], 3, .022, muster=z.choice(['quer', 'laengs']), saat=i)
    b.kasten(-.42, 0, -.42, .46, .50, -.02, (.32, .18, .08))
    for k in range(7):
        b._ob(('kasten',), .02 + u(-.02, .02), .525 + k * .045, -.20, .74, .040, .32, z.choice(STOFFE), rau=.95, dreh=(0, u(-3, 3), 0))


def teppich(b, z):   # Teppiche: an der Wand, gerollt und gestapelt; Rauten und Zacken
    u = z.uniform; zimmer(b, (.46, .36, .26), (), HOLZD); T = [((.42, .03, .03), (.06, .05, .10), (.70, .56, .32)), ((.05, .12, .28), (.62, .10, .05), (.70, .60, .42)), ((.62, .32, .08), (.20, .04, .03), (.72, .66, .50)), ((.60, .54, .42), (.10, .07, .05), (.44, .06, .05)), ((.20, .03, .05), (.68, .42, .12), (.05, .20, .20))]
    def bild(x0, y0, w, h, zt, t):
        g, f, l = t; b.kasten(x0, y0, zt - .02, x0 + w, y0 + h, zt, g, rau=1., streu=.02); e = zt + .002
        for q, c in ((.03, l), (.05, f), (.085, l), (.095, g)):
            b.vieleck([(x0 + q, y0 + q), (x0 + w - q, y0 + q), (x0 + w - q, y0 + h - q), (x0 + q, y0 + h - q)], e, c, rau=1.); e += .001
        n = max(2, int(round((h - .2) / .26))); mx = x0 + w / 2
        for i in range(n):
            cy, hh, ww = y0 + .1 + (i + .5) * (h - .2) / n, (h - .2) / n / 2 * .95, (w - .26) / 2
            for q, c in ((1., f), (.74, l), (.56, g), (.34, l), (.18, f)):
                b.vieleck([(mx - ww * q, cy), (mx, cy - hh * q), (mx + ww * q, cy), (mx, cy + hh * q)], e, c, rau=1.); e += .0006
            for s in (-1, 1):
                b.vieleck([(mx + s * ww, cy + hh * .92), (mx + s * ww * .55, cy + hh * .92), (mx + s * ww, cy + hh * .42)][::-s], e, l, rau=1.)
        for i in range(int(w / .022)):
            b.kasten(x0 + i * .022, y0 - .05, zt - .012, x0 + i * .022 + .009, y0, zt - .006, l, rau=1.)
    bild(-1.14, .62, .70, 1.30, -.92, T[0]); bild(-.40, .50, .82, 1.42, -.92, T[1]); bild(.46, .66, .68, 1.26, -.92, T[2])
    for i in range(9):   # Rollen stehen an der Seite
        g, f, l = T[i % 5]; x = .64 + (i % 5) * .115; zt = -.55 + (i // 5) * .18; h = u(.85, 1.15)
        for k in range(9):
            b.walze(x, k * h / 9, zt, .055, h / 9, (g, f, g, l, g, f, g, l, g)[k], rau=1.)
        b.walze(x, h, zt, .03, .004, (.10, .06, .04))
    for s, (x0, n) in enumerate(((-1.10, 11), (-.42, 8))):   # Stapel, Kanten mit Muster
        for k in range(n):
            g, f, l = T[(k * 2 + s) % 5]; w = .62 + u(-.03, .03); x = x0 + u(-.015, .015); b.kasten(x, k * .046, -.62, x + w, k * .046 + .040, -.02, g, rau=1.)
            for q in range(8):
                b.kasten(x + .03 + q * w / 8.4, k * .046 + .008, -.02, x + .065 + q * w / 8.4, k * .046 + .032, -.017, (f, l)[q % 2], rau=1.)
    g, f, l = T[3]; b.stoff(-.98, -.60, .20, .52, .02, [g, l, f], 2, .02)


def keramik(b, z):   # Töpferware: Teller mit Mustern, Tajines, Schalen
    u = z.uniform; b_ = (.28, .56, .84); zimmer(b, (.62, .56, .46), b_, (.40, .25, .12), bretttief=.40); W = (.74, .73, .68); F = [(.03, .12, .46), (.03, .26, .14), (.70, .42, .05), (.50, .07, .03), (.04, .36, .42), (.06, .05, .05)]
    def platte(x, y, zt, r, f, g=W):
        b.scheibe(x, y, zt, r, .02, g, rau=.15, streu=.03); b.scheibe(x, y, zt + .010, r * .97, .012, f, rau=.15); b.scheibe(x, y, zt + .013, r * .88, .012, g, rau=.15, streu=.03); n = 8 if r < .12 else 12
        for k in range(n):
            w = 2 * math.pi * k / n; b._ob(('kugel',), x + r * .66 * math.cos(w), y + r * .66 * math.sin(w), zt + .019, r * .15, r * .07, .003, f, dreh=(0, 0, -math.degrees(w)), rau=.15)
        for k in range(8):
            w = 2 * math.pi * k / 8 + .4; b._ob(('kugel',), x + r * .26 * math.cos(w), y + r * .26 * math.sin(w), zt + .019, r * .20, r * .055, .003, f, dreh=(0, 0, -math.degrees(w)), rau=.15)
        b.scheibe(x, y, zt + .018, r * .10, .012, F[2] if f != F[2] else F[0], rau=.15)
    for y, n, r in ((1.76, 8, .135), (1.46, 7, .155), (1.16, 8, .13)):
        for i in range(n):
            platte(-1.03 + i * 2.06 / (n - 1), y, -.92, r * u(.92, 1.06), z.choice(F))
    for y in (0,) + b_:
        for i in range(8):
            x = -1.02 + i * .292; f = z.choice(F); a = z.random(); g = z.choice([W, W, (.52, .20, .08), f]); r = u(.10, .125); zt = -.70
            if a < .42:   # Tajine
                b.dreh(x, y, zt, [(0, 0), (r * .8, 0), (r * 1.08, .045), (r * 1.08, .055)], g, rau=.2, n=20); b.dreh(x, y + .055, zt, [(r, 0), (r * .55, .06), (r * .24, .13), (r * .14, .165), (r * .24, .185), (0, .20)], g, rau=.2, n=20); b.dreh(x, y + .07, zt, [(r * .93, 0), (r * .80, .018)], f, rau=.2, n=20); b.dreh(x, y + .115, zt, [(r * .56, 0), (r * .42, .025)], f, rau=.2, n=20)
            elif a < .75:   # Schalen
                for k in range(z.randint(2, 4)):
                    b.dreh(x, y + k * .042, zt, [(0, 0), (r * .5, 0), (r * 1.0, .07), (r * 1.03, .075), (r * .96, .07)], g if k % 2 else W, rau=.15, n=20); b.dreh(x, y + k * .042 + .048, zt + .002, [(r * .86, 0), (r * 1.0, .018)], f, rau=.15, n=20)
            else:
                b.dreh(x, y, zt, [(0, 0), (r * .6, 0), (r * .95, .08), (r * .75, .16), (r * .35, .20), (r * .5, .23)], g, rau=.15, n=20); b.dreh(x, y + .07, zt + .001, [(r * .945, 0), (r * .95, .02)], f, rau=.15, n=20)


def leder(b, z):   # Leder: Pantoffeln in Reihen bis unter die Decke, Taschen
    u = z.uniform; zimmer(b, (.42, .32, .20), (), HOLZ); F = [(.78, .52, .05), (.62, .06, .05), (.66, .60, .50), (.05, .20, .42), (.24, .11, .04), (.06, .34, .24), (.52, .10, .28), (.70, .30, .04), (.03, .03, .03)]
    for k in range(9):
        y = .52 + k * .165; b.kasten(-1.16, y - .012, -.93, .40, y, -.72, HOLZ)
        for i in range(11):
            x = -1.08 + i * .140; f = F[(k * 2 + i // 2 + (i % 2) * (k % 3)) % 9]
            for s in (-.028, .028):
                b._ob(('kugel',), x + s, y + .045, -.76, .024, .060, .030, f, dreh=(-28, 0, 0), rau=.5); b._ob(('kugel',), x + s, y + .098, -.79, .016, .022, .012, tuple(c * .55 for c in f), dreh=(-28, 0, 0), rau=.6)
    for i in range(9):
        x, y = .58 + (i % 3) * .245, 1.52 - (i // 3) * .44; f = z.choice([(.34, .15, .05), (.44, .20, .06), (.20, .08, .03), (.50, .28, .10), (.36, .05, .04)]); b.kasten(x - .095, y, -.86, x + .095, y + .19, -.80, f, rau=.45); b.kasten(x - .098, y + .09, -.80, x + .098, y + .195, -.79, tuple(c * .75 for c in f), rau=.45); b.kugel(x, y + .10, -.785, .014, .014, .008, GOLD, metall=.9)
        for s in (-1, 1):
            b._ob(('walze', 1.), x + s * .045, y + .27, -.83, .006, .20, .006, f, dreh=(0, 0, s * 24))
    b.kasten(-1.2, 0, -.60, 1.2, .40, -.06, (.34, .20, .09))
    for i in range(15):
        f = F[i * 4 % 9]
        for s in (-.030, .030):
            b._ob(('kugel',), -1.08 + i * .155 + s, .43, -.24, .027, .028, .075, f, rau=.5); b._ob(('kugel',), -1.08 + i * .155 + s, .435, -.17, .020, .022, .020, tuple(min(1, c * 1.2) for c in f), rau=.5)
    b.dreh(.80, .40, -.40, [(0, 0), (.17, 0), (.21, .08), (.17, .16), (0, .17)], (.52, .24, .07), n=16)


def djellaba(b, z):   # Gewänder: bestickte lange Kleider dicht nebeneinander, Tücher, Hüte
    u = z.uniform; zimmer(b, (.60, .52, .40), (), HOLZ); F = [(.05, .22, .44), (.62, .10, .06), (.70, .66, .56), (.05, .32, .26), (.58, .38, .06), (.36, .05, .20), (.12, .12, .14), (.64, .30, .10), (.30, .44, .52)]
    for reihe, (yo, h, zt) in enumerate(((1.94, .92, -.86), (1.20, 1.02, -.52))):
        b.walze(0, yo - 1.14, zt, .010, 2.3, HOLZD, dreh=(0, 0, 90))
        for i in range(8):
            x = -1.02 + i * .29 + reihe * .03; f = F[(i * 2 + reihe * 5) % 9]; hell = tuple(min(1, c * 1.5 + .12) for c in f); b.stoff(x - .115, x + .115, yo - h, yo - .05, zt + .01, [f], 3, .022, saat=i + reihe * 9)
            for s in (-1, 1):
                b.vieleck([(x + s * .10, yo - .05), (x + s * .155, yo - .34), (x + s * .115, yo - .36), (x + s * .085, yo - .20)][::-s], zt + .03, f, rau=.95)
            b.kasten(x - .010, yo - .46, zt + .042, x + .010, yo - .07, zt + .046, hell); b.vieleck([(x - .05, yo - .05), (x, yo - .17), (x + .05, yo - .05)], zt + .044, hell)
            for k in range(7):
                b.kugel(x, yo - .12 - k * .048, zt + .05, .006, .006, .006, GOLD)
    for i in range(6):
        x = -.95 + i * .38
        for k in range(3):
            b.dreh(x, .01 + k * .035, -.18, [(.17, 0), (.165, .008), (.085, .02), (.075, .11), (0, .12)], (.70, .54, .26), rau=.95, n=20)
        b.dreh(x, .14, -.18, [(.082, 0), (.082, .025)], F[i], rau=.95, n=20)


def silber(b, z):   # Silberschmuck: Samttafeln mit Ketten, Vitrine
    u = z.uniform; zimmer(b, (.12, .07, .06), (), HOLZD, licht='roehre'); S = SILBER
    for i in range(5):
        for k in range(2):
            x, y = -.94 + i * .47, .98 + k * .48; b.kasten(x - .215, y, -.92, x + .215, y + .44, -.90, z.choice([(.05, .02, .08), (.12, .01, .02), (.02, .04, .08)]), rau=1.)
            for q in range(4):
                cx = x - .15 + q * .10; r = .042 + .008 * (q % 2); l = u(.20, .32)
                for s in range(16):
                    t = s / 15; b.kugel(cx + r * math.sin(t * math.pi) * (1 if s % 2 else -1), y + .42 - l * t * (1 if s % 2 else 1), -.885, .0075, .0075, .0075, S, metall=1., rau=.15)
                b._ob(('kasten',), cx, y + .40 - l, -.88, .034, .034, .008, S, dreh=(0, 0, 45), metall=1., rau=.15); b.kugel(cx, y + .40 - l, -.872, .010, .010, .006, z.choice([(.04, .30, .40), (.50, .02, .03), (.05, .10, .50)]), rau=.1)
    b.kasten(-1.2, 0, -.50, 1.2, .30, -.08, (.16, .07, .035)); b.kasten(-1.2, .30, -.50, 1.2, .84, -.48, (.10, .02, .03)); b.kasten(-1.2, .84, -.52, 1.2, .87, -.04, (.46, .50, .50), rau=.08)
    for y in (.31, .58):
        b.kasten(-1.18, y - .012, -.48, 1.18, y, -.12, (.14, .02, .03), rau=1.)
        for i in range(26):
            x = -1.12 + i * .089; b.dreh(x, y, -.20 + (i % 2) * -.09, [(.030, 0), (.034, .012), (.030, .024)], S, metall=1., rau=.15, n=12); b.kugel(x, y + .035, -.20 + (i % 2) * -.09, .014, .014, .014, z.choice([S, (.04, .30, .40), (.50, .02, .03), GOLD]), metall=.6, rau=.12)
    for x in (-1.18, 0, 1.18):
        b.kasten(x - .015, .30, -.10, x + .015, .86, -.08, GOLD, metall=.9, rau=.25)
    for i in range(5):
        b.dreh(-1.0 + i * .5, .87, -.28, [(0, 0), (.05, 0), (.03, .03), (.075, .09), (.05, .17), (.02, .20), (.03, .24)], S, metall=1., rau=.15, n=20)


def parfum(b, z):   # Duftöle: Reihen bunter Glasflakons auf Spiegeln
    u = z.uniform; b_ = (.62, .90, 1.18, 1.46, 1.74); zt = zimmer(b, (.42, .30, .20), b_, (.50, .34, .14)); b.kasten(-1.16, .60, -.945, 1.16, 1.98, -.935, (.50, .50, .48), rau=.06, metall=.8, streu=0); F = [(.62, .30, .04), (.50, .05, .10), (.06, .22, .52), (.05, .36, .26), (.40, .08, .36), (.72, .62, .40), (.66, .16, .04), (.10, .44, .50)]
    P = [[(0, 0), (.034, 0), (.044, .05), (.018, .10), (.012, .12), (.018, .125)], [(0, 0), (.030, 0), (.034, .09), (.012, .11), (.016, .125)], [(0, 0), (.018, 0), (.046, .045), (.012, .095), (.018, .10)]]
    for y in b_:
        x = -1.10
        while x < 1.10:
            f = z.choice(F); p = z.choice(P); s = u(.85, 1.25)
            for k in range(z.randint(2, 4)):
                if x < 1.12:
                    b.dreh(x, y, zt + .05, [(r * s, h * s) for r, h in p], f, rau=.06, n=12); b.kugel(x, y + .142 * s, zt + .05, .015 * s, .022 * s, .015 * s, z.choice([GOLD, f]), metall=.5, rau=.12); x += .092 * s
            x += .02
    b.kasten(-1.2, 0, -.44, 1.2, .50, -.10, (.24, .11, .05)); b.kasten(-1.2, .50, -.48, 1.2, .54, -.06, (.62, .52, .34), rau=.15)
    for i in range(8):
        b.kasten(-1.14 + i * .29, .07, -.10, -.89 + i * .29, .43, -.09, (.34, .16, .07)); b.kugel(-1.015 + i * .29, .25, -.09, .05, .05, .012, GOLD, metall=.9, rau=.3)
    for i in range(12):
        f = z.choice(F); b.dreh(-1.06 + i * .19, .54, -.26, [(r * 1.5, h * 1.5) for r, h in z.choice(P)], f, rau=.06, n=14); b.kugel(-1.06 + i * .19, .54 + .20, -.26, .022, .030, .022, GOLD, metall=.8, rau=.12)


def khayamiya(b, z):   # Zeltmacher: Applikationen mit achtstrahligen Sternen in Rot, Blau, Gold
    u = z.uniform; zimmer(b, (.50, .42, .32), (), HOLZ); T = [((.05, .12, .34), (.60, .05, .05), (.74, .70, .60)), ((.52, .04, .05), (.05, .14, .36), (.74, .50, .12)), ((.70, .66, .56), (.05, .30, .22), (.56, .05, .05)), ((.04, .24, .22), (.72, .46, .08), (.72, .68, .58))]
    def stern(x, y, r, e, c, dreh=0.):   # achtstrahliger Stern: zwei Quadrate übereinander
        for i in (0, 1):
            b.vieleck([(x + r * math.cos(dreh + math.pi / 4 * i + math.pi / 2 * j), y + r * math.sin(dreh + math.pi / 4 * i + math.pi / 2 * j)) for j in range(4)], e + i * .0004, c, rau=1.)
    def tuch(x, y, w, zt, t):
        g, f, l = t; b.kasten(x - w / 2, y - w / 2, zt - .015, x + w / 2, y + w / 2, zt, g, rau=1., streu=.02); e = zt + .001
        for q, c in ((.93, l), (.89, f), (.80, l), (.77, g)):
            b.vieleck([(x - w / 2 * q, y - w / 2 * q), (x + w / 2 * q, y - w / 2 * q), (x + w / 2 * q, y + w / 2 * q), (x - w / 2 * q, y + w / 2 * q)], e, c, rau=1.); e += .001
        for r, c, d in ((.375, l, 0), (.345, f, 0), (.255, l, 1), (.230, g, 1), (.155, l, 0), (.130, f, 0), (.055, l, 1)):
            stern(x, y, w * r, e, c, d * math.pi / 8); e += .001
        for i in range(4):
            a = math.pi / 4 + i * math.pi / 2; stern(x + w * .30 * math.copysign(1, math.cos(a)), y + w * .30 * math.copysign(1, math.sin(a)), w * .075, e, l); stern(x + w * .30 * math.copysign(1, math.cos(a)), y + w * .30 * math.copysign(1, math.sin(a)), w * .045, e + .001, f)
    for i in range(3):
        tuch(-.76 + i * .76, 1.50, .72, -.90, T[i]);
    for i in range(3):
        tuch(-.76 + i * .76, .80, .62, -.72, T[(i + 2) % 4])
    b.kasten(-1.2, 0, -.60, 1.2, .24, -.04, (.32, .17, .07))
    for s in range(4):
        for k in range(z.randint(4, 7)):
            g, f, l = T[(s + k) % 4]; x = -.86 + s * .57; b.kasten(x - .22, .24 + k * .035, -.44, x + .22, .270 + k * .035, -.10, g, rau=1.); b.kasten(x - .16 + (k % 3) * .10, .245 + k * .035, -.10, x - .10 + (k % 3) * .10, .265 + k * .035, -.097, l, rau=1.)


def souvenir(b, z):   # Andenken: Intarsienkästchen, Figuren, Papyrus, Spiegel
    u = z.uniform; b_ = (.36, .66, .96); zimmer(b, (.36, .24, .15), b_, HOLZ, bretttief=.36); G = [GOLD, (.03, .03, .035), (.62, .56, .42), (.05, .22, .46)]
    for y in (0,) + b_:
        for i in range(10):
            x = -1.05 + i * .232; a = z.random()
            if a < .35:   # Intarsien
                w, h = u(.075, .10), u(.06, .12); b.kasten(x - w, y, -.80, x + w, y + h, -.60, (.26, .11, .04), rau=.3)
                for q in range(7):
                    b._ob(('kasten',), x - w * .8 + q * w * .266, y + h / 2, -.598, .016, .016, .004, (.72, .68, .58) if q % 2 else (.05, .03, .02), dreh=(0, 0, 45), rau=.2)
            elif a < .60:   # Katze
                f = z.choice(G); b.dreh(x, y, -.68, [(0, 0), (.045, 0), (.05, .04), (.03, .11), (.020, .14)], f, rau=.3, n=12); b.kugel(x, y + .165, -.67, .026, .026, .030, f, rau=.3)
                for s in (-1, 1):
                    b._ob(('walze', .1), x + s * .014, y + .198, -.67, .010, .028, .006, f, rau=.3)
            elif a < .8:   # Pyramiden
                f = z.choice([(.62, .50, .28), GOLD, (.10, .10, .11)])
                for q, dx in ((.075, 0), (.045, .085)):
                    b.vieleck([(x + dx - q, y), (x + dx + q, y), (x + dx, y + q * 1.3)], -.60, f)
            else:
                b.dreh(x, y, -.68, [(0, 0), (.045, 0), (.065, .08), (.04, .15), (.025, .18), (.04, .21)], z.choice([(.66, .60, .46), (.05, .30, .40), GOLD]), rau=.2, n=16)
    for i in range(5):   # bemalte Blätter
        x = -.92 + i * .46; b.kasten(x - .19, 1.34, -.93, x + .19, 1.92, -.92, (.60, .44, .20), rau=.9); b.kasten(x - .16, 1.37, -.92, x + .16, 1.89, -.917, (.68, .54, .28), rau=.9)
        for q in range(z.randint(2, 3)):
            cx = x - .08 + q * .10; f = z.choice([(.52, .08, .04), (.05, .20, .44), (.06, .32, .20)]); b.vieleck([(cx - .028, 1.44), (cx + .028, 1.44), (cx + .016, 1.62), (cx + .036, 1.64), (cx + .030, 1.70), (cx - .030, 1.70), (cx - .036, 1.64), (cx - .016, 1.62)], -.914, f); b.kugel(cx, 1.745, -.914, .020, .028, .004, (.36, .15, .06))


ARTEN = {f.__name__: f for f in (kram, brot, apotheke, friseur, handy, obst, papier, suess, topf, fleisch, nuesse, schneider, cafe, gewuerz, kupfer, laternen, stoff, teppich, keramik, leder, djellaba, silber, parfum, khayamiya, souvenir)}


def kisten(b, z, art):
    """Draufsicht auf Kisten und Säcke: Bild für die flachen Oberseiten vor dem Laden, 1.0 x .5"""
    F = [((.78, .26, .02), .034), ((.55, .03, .02), .032), ((.26, .42, .05), .032), ((.80, .62, .06), .034), ((.18, .03, .10), .024), ((.60, .38, .10), .030)]
    b.kasten(-.6, -.1, -.2, .6, .6, -.1, (.10, .06, .03))
    for i in range(2):
        f, r = F[(art * 2 + i) % 6]
        for q in range(int(.48 / r / 2) + 1):
            for p in range(int(.46 / r / 2) + 1):
                b.kugel(-.48 + i * .5 + r + p * 2 * r + (q % 2) * r, .02 + r + q * 1.75 * r, z.uniform(-.01, .01), r, r, r, f, rau=.4)
        for q in (0, .5, 1.):
            b.kasten(-.5 + q - .012, 0, .0, -.5 + q + .012, .5, .06, (.48, .32, .16))
    for y in (0, .5):
        b.kasten(-.5, y - .012, 0, .5, y + .012, .06, (.48, .32, .16))


def rendern(ordner, namen, neu=False):
    os.makedirs(ordner, exist_ok=True)
    for n in namen:
        pfad = os.path.join(ordner, 'a_%s.png' % n)
        if os.path.exists(pfad) and not neu:
            continue
        b, z = Kulisse(), random.Random(n)
        if n.startswith('kisten'):
            kisten(b, z, int(n[6:])); b.licht(.3, 1., 1.5, 1., 16, (1, .97, .92), (0, .25, 0)); b.bild(pfad, 1., .5, 700, welt=.6)
        else:
            ARTEN[n](b, z); b.bild(pfad, AW, AH, 400, tiefe=3.4, welt=.22, proben=72)


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    rendern(a[0], a[1].split(',') if len(a) > 1 else list(ARTEN) + ['kisten0', 'kisten1'], neu=len(a) > 1)
