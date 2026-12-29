# Blick in die Läden der ostasiatischen Bausätze: jede Stube wird als kleine Szene gebaut (Regale, Ware, Theke, Lampen) und von der Straße aus fotografiert.
# Das Bild kommt später auf eine einzige Fläche dicht hinter die Scheibe: Ware, die zum Schild passt, ohne ein Dreieck zu kosten.
# Wird von ostasien_hilfen.py gerufen; allein: blender -b --factory-startup -P ostasien_auslagen.py -- <Texturensammlung> <Ausgabeordner> [art,art,...]
import bpy, math, os, random, sys

R = math.radians
W, H, T = 2.5, 2.3, 3.2      # Öffnung und Tiefe der Stube in Metern
PX = 720


def lin(h):
    return tuple((lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))


class Stube:
    """x nach rechts (Mitte 0), y nach oben, z zum Betrachter; die Öffnung liegt bei z = 0, die Rückwand bei z = -T"""

    def __init__(self, lib, wand='#cfc6b4', boden='#7d7468', decke='#d8d4ca', holz='#6e4a2e', licht=(1., .86, .66), hell=1.):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.lib, self.n, self.m, self.sc, self.licht, self.hell, self.holz = lib, {}, {}, bpy.context.scene, licht, hell, holz
        self.kiste(-W / 2 - .6, -.02, -T, W / 2 + .6, 0, .4, boden, .35)
        self.kiste(-W / 2 - .6, H + .35, -T, W / 2 + .6, H + .37, 0, decke)
        self.kiste(-W / 2 - .6, 0, -T - .02, W / 2 + .6, H + .4, -T, wand)
        for s in (-1, 1):
            x = s * (W / 2 + .5)
            self.kiste(min(x, x + s * .02), 0, -T, max(x, x + s * .02), H + .4, 0, wand)

    def mat(self, farbe, rau=.6, glanz=.5, leucht=0., tex=None):
        k = (farbe, rau, leucht, tex)
        if k not in self.m:
            m = bpy.data.materials.new('m%d' % len(self.m))
            m.use_nodes = True
            nt, b = m.node_tree, m.node_tree.nodes['Principled BSDF']
            b.inputs['Base Color'].default_value, b.inputs['Roughness'].default_value = (*lin(farbe), 1), rau
            if tex:
                co, ma, im, mi = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeMapping'), nt.nodes.new('ShaderNodeTexImage'), nt.nodes.new('ShaderNodeMix')
                im.image, im.projection = bpy.data.images.load(os.path.join(self.lib, 'tex', tex, 'color.jpg'), check_existing=True), 'BOX'
                mi.data_type, mi.blend_type, mi.inputs[0].default_value = 'RGBA', 'OVERLAY', .7
                mi.inputs[6].default_value = (*lin(farbe), 1)
                nt.links.new(co.outputs['Object'], ma.inputs[0]); nt.links.new(ma.outputs[0], im.inputs[0]); nt.links.new(im.outputs[0], mi.inputs[7]); nt.links.new(mi.outputs[2], b.inputs['Base Color'])
            if leucht:
                b.inputs['Emission Color'].default_value, b.inputs['Emission Strength'].default_value = (*lin(farbe), 1), leucht
            self.m[k] = m
            self.n[k] = ([], [])
        return self.n[k]

    def netz(self, pkt, fl, farbe, rau=.6, leucht=0., tex=None):
        v, f = self.mat(farbe, rau, leucht=leucht, tex=tex)
        o = len(v)
        v += [(x, -z, y) for x, y, z in pkt]
        f += [tuple(o + i for i in q) for q in fl]

    def kiste(self, x0, y0, z0, x1, y1, z1, farbe, rau=.6, leucht=0., tex=None):
        p = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
        self.netz(p, [(1, 5, 7, 3), (0, 2, 6, 4), (0, 1, 3, 2), (4, 6, 7, 5), (2, 3, 7, 6), (0, 4, 5, 1)], farbe, rau, leucht, tex)

    def brett(self, x0, y0, z0, x1, y1, z1, farbe=None):
        self.kiste(x0, y0, z0, x1, y1, z1, farbe or self.holz, .5, tex='Wood051')

    def dreh(self, prof, cx, y0, cz, farbe, n=14, rau=.4):
        p, f = [], []
        for r, y in prof:
            p += [(cx + r * math.sin(2 * math.pi * i / n), y0 + y, cz + r * math.cos(2 * math.pi * i / n)) for i in range(n)]
        for k in range(len(prof) - 1):
            f += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
        self.netz(p, f + [tuple(range(n))[::-1], tuple(range((len(prof) - 1) * n, len(prof) * n))], farbe, rau)

    def kugel(self, cx, cy, cz, r, farbe, rau=.45, n=10):
        self.dreh([(r * math.sin(R(a)), r - r * math.cos(R(a))) for a in (12, 40, 70, 100, 130, 168)], cx, cy - r, cz, farbe, n, rau)

    def tafel(self, x0, y0, x1, y1, z, grund, schrift, zeilen=5, spalten=1, rand=None, saat=1):
        """Aushang mit angedeuteten Zeilen: Speisekarte, Preistafel"""
        rnd = random.Random(saat)
        self.kiste(x0, y0, z, x1, y1, z + .02, grund, .5)
        if rand:
            for q in ((x0, y0, x1, y0 + .02), (x0, y1 - .02, x1, y1), (x0, y0, x0 + .02, y1), (x1 - .02, y0, x1, y1)):
                self.kiste(q[0], q[1], z + .02, q[2], q[3], z + .025, rand)
        for s in range(spalten):
            a, b = x0 + (x1 - x0) * (s + .1) / spalten, x0 + (x1 - x0) * (s + .9) / spalten
            for i in range(zeilen):
                y = y1 - (y1 - y0) * (i + .7) / (zeilen + .4)
                hh = (y1 - y0) / zeilen * .34
                x = a
                while x < a + (b - a) * rnd.uniform(.5, .72):
                    self.kiste(x, y - hh / 2, z + .021, x + hh * .75, y + hh / 2, z + .024, schrift)
                    x += hh * .95
                self.kiste(b - hh * 1.6, y - hh * .35, z + .021, b, y + hh * .35, z + .024, schrift)

    def lampe(self, x, y, z, art='birne', farbe='#ffdca0', kraft=1.):
        if art == 'rohr':
            self.kiste(x - .55, y, z - .03, x + .55, y + .035, z + .03, '#ffffff', leucht=5.)
        elif art == 'birne':
            self.kiste(x - .004, y + .2, z - .004, x + .004, H + .35, z + .004, '#1b1b1b')
            self.dreh([(.16, 0), (.15, .02), (.05, .13), (.02, .2)], x, y, z, '#2a2a28', 16)
            self.kugel(x, y + .02, z, .045, farbe, 0)
            self.n[self._leucht(farbe, 14.)]
            self.kiste(x - .03, y - .02, z - .03, x + .03, y + .0, z + .03, farbe, leucht=14.)
        else:       # Papierlaterne
            self.kiste(x - .004, y + .28, z - .004, x + .004, H + .35, z + .004, '#1b1b1b')
            self.dreh([(.07, 0), (.15, .05), (.17, .14), (.15, .23), (.07, .28)], x, y, z, farbe, 18)
        l = bpy.data.lights.new('l', 'POINT')
        l.energy, l.color, l.shadow_soft_size = 26 * kraft * self.hell, self.licht, .12
        o = bpy.data.objects.new('l', l)
        o.location = (x, -z, y - .08)
        self.sc.collection.objects.link(o)

    def _leucht(self, farbe, l):
        self.mat(farbe, .6, leucht=l)
        return (farbe, .6, l, None)

    def regal(self, x0, x1, y0, n, dy, z, tief=.32, farbe=None, rueck=True):
        """n Böden; gibt die Oberkanten zurück"""
        f = farbe or self.holz
        for x in (x0, x1):
            self.brett(x - .02, 0, z, x + .02, y0 + n * dy, z + tief, f)
        if rueck:
            self.brett(x0, 0, z - .015, x1, y0 + n * dy, z, f)
        ys = [y0 + i * dy for i in range(n)]
        for y in ys + [y0 + n * dy]:
            self.brett(x0, y - .025, z, x1, y, z + tief, f)
        return ys

    def theke(self, x0, x1, z, h=.95, tief=.55, farbe=None, platte='#8a6a48', glas=False):
        self.brett(x0, 0, z - tief, x1, h - .04, z, farbe)
        self.kiste(x0 - .03, h - .04, z - tief - .03, x1 + .03, h, z + .04, platte, .3)
        for i in range(1, 4):
            x = x0 + (x1 - x0) * i / 4
            self.kiste(x - .008, .05, z, x + .008, h - .08, z + .006, '#2b1d14')

    def fertig(self, pfad, bel=0.):
        sc = self.sc
        for k, (v, f) in self.n.items():
            if v:
                me = bpy.data.meshes.new('n')
                me.from_pydata(v, [], f)
                me.materials.append(self.m[k])
                me.validate()
                me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
                me.set_sharp_from_angle(angle=R(40))
                sc.collection.objects.link(bpy.data.objects.new('n', me))
        sc.render.engine = 'CYCLES'
        p = bpy.context.preferences.addons['cycles'].preferences
        for typ in ('OPTIX', 'CUDA'):
            try:
                p.compute_device_type = typ
                p.get_devices()
                if any(d.type == typ for d in p.devices):
                    for d in p.devices:
                        d.use = d.type == typ
                    sc.cycles.device = 'GPU'
                    break
            except Exception:
                pass
        # Tageslicht fällt vorn herein und wird nach hinten schwächer
        a = bpy.data.lights.new('tag', 'AREA')
        a.shape, a.size, a.size_y, a.energy, a.color = 'RECTANGLE', W * 1.3, 1.6, 95, (.86, .93, 1.)
        o = bpy.data.objects.new('tag', a)
        o.location, o.rotation_euler = (0, -1.4, H + .5), (R(-52), 0, 0)
        sc.collection.objects.link(o)
        sc.world = bpy.data.worlds.new('w')
        sc.world.use_nodes = True
        sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.32, .36, .42, 1)
        D, auge = 5.2, 1.55
        cam = bpy.data.objects.new('k', bpy.data.cameras.new('k'))
        cam.location, cam.rotation_euler = (0, -D, auge), (R(90), 0, 0)
        cam.data.sensor_width, cam.data.lens, cam.data.shift_y = 36, 36 * D / W, (H / 2 - auge) / max(W, H)
        sc.collection.objects.link(cam)
        sc.camera = cam
        sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = 96, True, 5
        sc.render.resolution_x, sc.render.resolution_y = PX, round(PX * H / W)
        sc.view_settings.view_transform = 'Standard'
        sc.view_settings.exposure = bel
        sc.render.image_settings.file_format = 'PNG'
        sc.render.filepath = pfad
        bpy.ops.render.render(write_still=True)


# ---------- Ware ----------
DOSE = [(.05, 0), (.052, .01), (.052, .125), (.046, .13), (.046, .155), (.02, .16)]
VASE = [(.045, 0), (.085, .08), (.075, .16), (.032, .22), (.045, .25)]
KRUG = [(.09, 0), (.17, .14), (.17, .26), (.10, .36), (.115, .39)]
SCHALE = [(.035, 0), (.09, .065), (.085, .066)]
FLASCHE = [(.035, 0), (.036, .17), (.014, .22), (.014, .28)]


def reihe(s, x0, x1, y, z, schritt, setz):
    n = max(1, int((x1 - x0) / schritt))
    for i in range(n):
        setz(x0 + (x1 - x0) * (i + .5) / n, y, z, i)


def tee(s, rnd):
    f = ['#23402f', '#7c2a22', '#b08d46', '#d9cfb5', '#20323f', '#3b2a22']
    for a, b in ((-1.45, -.5), (-.48, .48), (.5, 1.45)):
        for j, y in enumerate(s.regal(a, b, .75, 4, .42, -T + .02)):
            c = f[(j + round(a * 3)) % 6]
            if (j + round(a)) % 3 == 0:
                reihe(s, a + .05, b - .05, y, -T + .18, .19, lambda x, y, z, i: s.dreh([(r * 1.4, h * 1.35) for r, h in DOSE], x, y, z, c, 16, .3))
            else:
                reihe(s, a + .05, b - .05, y, -T + .18, .135, lambda x, y, z, i: s.kiste(x - .055, y, z - .06, x + .055, y + .21 + .05 * (i % 2), z + .06, f[(i // 3 + j) % 6], .4))
    s.theke(-1.3, .5, -1.35)
    for i in range(5):
        s.dreh([(.09, 0), (.10, .02), (.10, .22), (.06, .25), (.065, .28)], -1.1 + i * .34, .95, -1.6, ['#5a4a2c', '#3e4a26', '#7a5a34'][i % 3], 18, .15)
    s.dreh(KRUG, 1.0, 0, -1.1, '#4a2c1c', 18)
    for x in (-.8, .5):
        s.lampe(x, 1.95, -1.5, 'papier', '#efd9a8')


def apotheke(s, rnd):       # chinesische Apotheke: Wand aus Schubladen
    s.brett(-1.6, 0, -T, 1.6, 2.35, -T + .3)
    for i in range(16):
        for j in range(9):
            x, y = -1.55 + i * .195, .12 + j * .165
            s.kiste(x + .008, y + .008, -T + .3, x + .187, y + .157, -T + .32, '#8a5a34', .4, tex='Wood051')
            s.kiste(x + .06, y + .05, -T + .32, x + .135, y + .11, -T + .325, '#e9dfc4')
            s.kiste(x + .085, y + .02, -T + .32, x + .11, y + .038, -T + .335, '#b38a3c', .25)
    reihe(s, -1.5, 1.5, 1.66, -T + .18, .22, lambda x, y, z, i: s.dreh([(.07, 0), (.085, .08), (.08, .2), (.05, .23), (.055, .27)], x, y, z, ['#e6e4dc', '#e6e4dc', '#2f4f7f'][i % 3], 16, .15))
    s.theke(-1.35, .75, -1.4, farbe='#5e3a22')
    s.kiste(-.9, .95, -1.75, -.55, 1.12, -1.5, '#c9a062'); s.kiste(-.2, .95, -1.75, .2, .98, -1.45, '#efe8d6')
    for i in range(3):
        s.dreh([(.08, 0), (.09, .2), (.06, .24)], .35 + i * .22 - .1, .95, -1.65, '#8a6a3a', 16, .15)
    for x in (-.7, .7):
        s.lampe(x, 1.95, -1.6, 'papier', '#f2e4c0')


def drogerie(s, rnd):
    f = ['#f2f2ee', '#dfe8ea', '#c9d8e2', '#4f8a72', '#cfd8b8', '#3f6f9a', '#e6d6b8', '#b9484a']
    for a, b in ((-1.5, -.02), (.02, 1.5)):
        for j, y in enumerate(s.regal(a, b, .5, 6, .32, -T + .02, .28, '#e8eae8')):
            i = 0
            x = a + .04
            while x < b - .12:
                w, h, c = rnd.uniform(.06, .12), rnd.uniform(.12, .24), rnd.choices(f, (6, 4, 3, 1.4, 1, 1, 1, .5))[0]
                for q in range(rnd.randint(1, 3)):
                    if x + w < b - .03:
                        s.kiste(x, y, -T + .08, x + w - .006, y + h, -T + .26, c, .45)
                        s.kiste(x + w * .15, y + h * .55, -T + .26, x + w * .8, y + h * .75, -T + .262, f[(j + q + 3) % 8], .5)
                        x += w
                i += 1
    s.kiste(-1.25, 0, -1.9, .6, .92, -1.35, '#dfe4e2', .3); s.kiste(-1.28, .92, -1.93, .63, .96, -1.32, '#f4f6f4', .2)
    s.kiste(-1.2, .55, -1.35, .55, .86, -1.34, '#9fb4b0', .1)
    for i in range(9):
        s.kiste(-1.15 + i * .19, .56, -1.345, -1.02 + i * .19, .7 + .03 * (i % 3), -1.33, f[i % 8])
    s.kiste(-.2, .96, -1.75, .15, 1.24, -1.72, '#23272a')
    s.lampe(-.6, 2.35, -1.4, 'rohr', kraft=1.5); s.lampe(.6, 2.35, -2.3, 'rohr', kraft=1.5)


def buch(s, rnd):
    f = ['#efe9da', '#d9cdb2', '#7d2f2a', '#2d4562', '#4f6a56', '#b99a5e', '#24282c', '#c7c9c4', '#8a5b3c', '#e4dfd2']
    for a, b in ((-1.5, -.76), (-.74, 0), (.0, .74), (.76, 1.5)):
        for y in s.regal(a, b, .32, 6, .33, -T + .02, .26):
            x = a + .03
            while x < b - .05:
                w, h = rnd.uniform(.014, .045), rnd.uniform(.17, .27)
                c = rnd.choices(f, (6, 4, 1, 1.5, 1, 1.4, 1, 3, 1, 5))[0]
                s.kiste(x, y, -T + .06, x + w - .002, y + h, -T + .22, c, .6)
                if w > .025:
                    s.kiste(x + .006, y + h * .6, -T + .22, x + w - .008, y + h * .85, -T + .2215, f[rnd.randrange(10)])
                x += w
    s.brett(-1.1, .66, -1.75, .9, .72, -.95)
    for x in (-1.05, .85):
        s.brett(x - .04, 0, -1.7, x + .04, .66, -1.0)
    for i in range(7):
        for j in range(2):
            y = .72
            for q in range(rnd.randint(2, 6)):
                h = rnd.uniform(.015, .035)
                x = -.98 + i * .27
                s.kiste(x, y, -1.68 + j * .36, x + .2, y + h, -1.42 + j * .36, f[rnd.choice((0, 1, 3, 5, 7, 9, 2, 4))])
                y += h
    for x in (-.6, .7):
        s.lampe(x, 1.95, -1.6)


def lokal(s, rnd):       # Nudelküche: Tische, Hocker, Speisekarte über der Durchreiche
    s.kiste(-1.5, 0, -T + .5, 1.5, 1.05, -T + .55, '#d8d3c6', .25); s.kiste(-1.5, 1.05, -T + .3, 1.5, 1.1, -T + .62, '#8d9296', .25)
    s.kiste(-1.5, 1.1, -T + .02, 1.5, 1.85, -T + .04, '#aab0b0', .2)
    for i in range(3):
        s.dreh([(.2, 0), (.22, .04), (.22, .26), (.20, .28)], -1. + i * .55, 1.1, -T + .4, '#9a9fa2', 20, .2)
    for i in range(6):
        s.dreh(SCHALE, .55 + (i % 3) * .2, 1.1 + (i // 3) * .05, -T + .45, '#e8e6de', 16, .15)
    s.tafel(-1.4, 1.95, 1.4, 2.42, -T + .06, '#f1ead8', '#a3261e', 3, 5)
    for i, (x, z) in enumerate(((-.72, -1.0), (.75, -1.15), (-.1, -1.95))):
        s.kiste(x - .38, .7, z - .3, x + .38, .74, z + .3, '#a8743f', .3, tex='Wood051')
        for a in (-.3, .3):
            for c in (-.22, .22):
                s.kiste(x + a - .02, 0, z + c - .02, x + a + .02, .7, z + c + .02, '#3a2a20')
        for a in (-.56, .56):
            s.dreh([(.15, .42), (.15, .45)], x + a, 0, z, '#7a4b2a', 16)
            for c in (-.09, .09):
                s.kiste(x + a - .12, 0, z + c - .012, x + a + .12, .42, z + c + .012, '#3a2a20')
        s.dreh([(.04, 0), (.045, .11)], x - .05, .74, z - .1, '#8d2a20', 12)
        s.dreh([(.028, 0), (.028, .14), (.012, .17)], x + .08, .74, z - .12, '#2a1a14', 12, .15)
    for x in (-.7, .7):
        s.lampe(x, 1.9, -1.2, 'papier', '#f0dcae')


def obst(s, rnd):
    f = [('#d9781e', .045), ('#a81f1c', .042), ('#c9a62c', .05), ('#5f8a2e', .06), ('#8fae4a', .045), ('#7a3a5a', .03), ('#d8b04a', .055), ('#b8391f', .05)]
    for r in range(3):
        for i in range(5):
            x0, y0, z0 = -1.42 + i * .58, .35 + r * .30, -.55 - r * .48
            s.kiste(x0, y0 - .14, z0 - .44, x0 + .54, y0 - .02, z0, '#b98d5a', .7, tex='Wood051')
            c, d = f[(i * 3 + r * 2) % 8]
            for q in range(int(.5 / (d * 2))):
                for p in range(int(.42 / (d * 1.9))):
                    s.kugel(x0 + .03 + d + q * d * 2, y0 + rnd.uniform(0, .015) + p * .012, z0 - .03 - d - p * d * 1.8, d, c if rnd.random() < .85 else f[(i * 3 + r * 2 + 4) % 8][0] if d > .05 else c)
            s.kiste(x0 + .2, y0 + .06, z0 - .02, x0 + .36, y0 + .17, z0 - .015, '#f4f0dc'); s.kiste(x0 + .225, y0 + .09, z0 - .014, x0 + .335, y0 + .14, z0 - .012, '#b3261e')
    s.brett(-1.45, 0, -2.0, 1.45, .2, -.5)
    for y in s.regal(-1.4, 1.4, 1.2, 3, .36, -T + .02, .3, '#a98d68'):
        reihe(s, -1.35, 1.35, y, -T + .2, .16, lambda x, y, z, i: s.kiste(x - .065, y, z - .06, x + .065, y + .2, z + .06, ['#c9b37e', '#a0522d', '#d8d2c0', '#5b7a4a'][(i // 2) % 4]))
    s.lampe(-.6, 1.95, -1.1, 'birne'); s.lampe(.6, 1.95, -1.1, 'birne')


def eisen(s, rnd):        # Eisenwaren
    s.kiste(-1.5, .9, -T + .01, 1.5, 2.4, -T + .03, '#b9a27c', .8)
    for i in range(14):
        for j in range(3):
            x, y = -1.38 + i * .2, 1.12 + j * .42
            q = (i + j * 5) % 5
            if q == 0:
                s.kiste(x - .012, y, -T + .04, x + .012, y + .24, -T + .06, '#9a6a3a'); s.kiste(x - .06, y + .22, -T + .04, x + .06, y + .27, -T + .07, '#4a4d50', .3)
            elif q == 1:
                s.dreh([(.09, 0), (.09, .04)], x, y + .1, -T + .1, '#b2752a' if j % 2 else '#33506b', 18)
            elif q == 2:
                s.kiste(x - .015, y, -T + .04, x + .015, y + .12, -T + .065, '#a3271f'); s.kiste(x - .007, y + .12, -T + .045, x + .007, y + .3, -T + .055, '#8d9296', .2)
            elif q == 3:
                s.kiste(x - .05, y + .02, -T + .04, x + .05, y + .2, -T + .08, '#e6e2d6'); s.kiste(x - .04, y + .13, -T + .08, x + .04, y + .17, -T + .082, '#2d5a86')
            else:
                s.kiste(x - .02, y, -T + .04, x + .02, y + .3, -T + .055, '#7f8488', .25)
    for a, b, z in ((-1.4, -.2, -1.5), (.15, 1.35, -1.9)):
        for y in s.regal(a, b, .12, 2, .36, z, .4, '#6f7a80', False):
            reihe(s, a + .04, b - .04, y, z + .2, .2, lambda x, y, z, i: s.kiste(x - .085, y, z - .16, x + .085, y + .16 + .06 * (i % 3), z + .16, ['#3f6a8c', '#a88a4a', '#8d9296', '#8f3a2a', '#d8d4c8'][i % 5]))
    for i in range(3):
        s.dreh([(.12, 0), (.16, .26), (.165, .27)], .3 + i * .36, 0, -.7, ['#8d9296', '#2f5f8f', '#a3322a'][i], 18)
    s.lampe(-.5, 2.35, -1.3, 'rohr'); s.lampe(.5, 2.35, -2.3, 'rohr')


def stoff(s, rnd):       # Stoffballen und Gewänder
    f = ['#7c1f26', '#c7a24e', '#2b3a5c', '#d8cdb4', '#4c6a58', '#a85a62', '#8c7a9a', '#e4dcc8', '#26333a', '#b86a3c']
    for a, b in ((-1.5, -.35), (.35, 1.5)):
        for j, y in enumerate(s.regal(a, b, .3, 5, .4, -T + .02, .4)):
            for q in range(4):
                for r in range(3):
                    x = a + .06 + q * (b - a - .1) / 4
                    s.kiste(x, y + .005 + r * .105, -T + .06, x + (b - a - .1) / 4 - .03, y + .1 + r * .105, -T + .4, f[(j * 3 + q * 5 + r * 2 + round(a)) % 10], .7)
    s.kiste(-.32, 0, -T + .01, .32, 2.4, -T + .03, '#b8a888')
    for x, z, c, d in ((-.72, -1.1, '#7c1f26', '#c7a24e'), (.05, -1.7, '#d8cdb4', '#4c6a58'), (.8, -1.1, '#2b3a5c', '#d8cdb4')):
        s.dreh([(.13, 0), (.13, .02), (.015, .03), (.015, .75)], x, 0, z, '#2a2420', 16)
        s.dreh([(.26, .62), (.21, .80), (.155, 1.02), (.17, 1.2), (.19, 1.32), (.10, 1.44), (.05, 1.47), (.045, 1.52)], x, 0, z, c, 20, .55)
        s.dreh([(.158, 1.0), (.162, 1.06)], x, 0, z, d, 20, .5)
        for q in (-1, 1):
            s.netz([(x + q * .17, 1.40, z - .05), (x + q * .17, 1.40, z + .06), (x + q * .42, .98, z + .08), (x + q * .36, .92, z + .08), (x + q * .15, 1.22, z + .06), (x + q * .15, 1.22, z - .05)], [(1, 2, 3, 4), (0, 5, 3, 2), (0, 1, 4, 5)], c, .55)
    for x in (-.75, .75):
        s.lampe(x, 1.98, -1.6, 'papier', '#f2e4c0')


def gebaeck(s, rnd):
    s.kiste(-1.45, 0, -1.55, 1.1, .62, -.85, '#e8e0cf', .4)
    for y in (.62, .95, 1.28):
        s.kiste(-1.45, y, -1.5, 1.1, y + .015, -.88, '#b9c4c4', .1)
    for x in (-1.45, -.18, 1.1):
        s.kiste(x - .012, .62, -.9, x + .012, 1.3, -.87, '#9aa0a0', .2)
    f = ['#c98a3f', '#e3c07a', '#a85f2a', '#efe3c4', '#d8a45a', '#7c4a26']
    for j, y in enumerate((.64, .97)):
        for q in range(5):
            x0 = -1.4 + q * .5
            s.kiste(x0, y, -1.42, x0 + .44, y + .02, -.92, '#c9ccca' if q % 2 else '#7a5232', .3)
            for i in range(4):
                for r in range(3):
                    if (q + j) % 3 == 0:
                        s.kiste(x0 + .03 + i * .105, y + .02, -1.36 + r * .15, x0 + .115 + i * .105, y + .07, -1.24 + r * .15, f[(q + j) % 6], .5)
                    else:
                        s.kugel(x0 + .07 + i * .1, y + .045, -1.32 + r * .15, .045, f[(q * 2 + j) % 6], .5, 12)
    for a, b in ((-1.4, -.05), (.05, 1.4)):
        for j, y in enumerate(s.regal(a, b, 1.0, 4, .34, -T + .02, .32)):
            reihe(s, a + .05, b - .05, y, -T + .18, .24, lambda x, y, z, i: (s.kiste(x - .1, y, z - .1, x + .1, y + .1, z + .1, ['#a3261e', '#d9c49a', '#efe6d0'][(i + j) % 3], .5), s.kiste(x - .1, y + .1, z - .1, x + .1, y + .2, z + .1, ['#efe6d0', '#a3261e', '#c7a24e'][(i + j) % 3], .5)))
    s.lampe(-.8, 1.9, -1.2, kraft=1.2); s.lampe(.4, 1.9, -1.2, kraft=1.2)


def kiosk(s, rnd):
    f = ['#b33a2e', '#e0b83a', '#2f6d4a', '#2f5f95', '#e9e4d6', '#c96a2a', '#8c3f6a', '#dcdcd6']
    s.kiste(-1.5, 0, -T + .02, -.45, 2.2, -T + .55, '#e4e8e8', .3)      # Getränkeschrank
    s.kiste(-1.44, .25, -T + .55, -.51, 2.1, -T + .555, '#c6d6da', .1, leucht=.35)
    for j in range(5):
        s.kiste(-1.44, .27 + j * .36, -T + .555, -.51, .285 + j * .36, -T + .60, '#8d9296')
        reihe(s, -1.42, -.53, .285 + j * .36, -T + .58, .078, lambda x, y, z, i: s.dreh(FLASCHE, x, y, z, ['#6a8a5a', '#b9782e', '#dfe6e6', '#7a2a22', '#c8b45a'][(i // 3 + j) % 5], 10, .15))
    for a, b, z in ((-.35, 1.5, -T + .02), (-.1, 1.4, -1.75)):
        nb = 5 if z < -2 else 2
        for j, y in enumerate(s.regal(a, b, .15, nb, .37, z, .34, '#d6d8d4', z < -2)):
            x = a + .04
            while x < b - .14:
                w, h, c = rnd.uniform(.09, .16), rnd.uniform(.14, .27), rnd.choice(f)
                for q in range(2):
                    if x + w < b - .02:
                        s.kiste(x, y, z + .1, x + w - .012, y + h, z + .3, c, .35)
                        s.kiste(x + w * .12, y + h * .4, z + .3, x + w * .78, y + h * .7, z + .302, '#f2eee2')
                        x += w
    s.lampe(-.5, 2.35, -1.3, 'rohr', kraft=1.4); s.lampe(.6, 2.35, -2.2, 'rohr', kraft=1.4)


def friseur(s, rnd):
    s.kiste(-1.5, .75, -T + .02, 1.5, .8, -T + .4, '#e6e2d8', .3)
    for i in range(3):
        x = -.98 + i * .98
        s.kiste(x - .33, .98, -T + .02, x + .33, 2.05, -T + .04, '#6e4a2e'); s.kiste(x - .29, 1.02, -T + .04, x + .29, 2.01, -T + .045, '#b9c6c8', .02)
        for q in range(4):
            s.dreh(FLASCHE, x - .22 + q * .12, .8, -T + .3, ['#e6e2d8', '#2f5f95', '#a3322a', '#23272a'][q], 10)
        if i != 1:
            z = -1.45
            s.dreh([(.26, 0), (.26, .03), (.04, .05), (.04, .42)], x, 0, z, '#9aa0a0', 20, .2)
            s.kiste(x - .27, .42, z - .27, x + .27, .55, z + .27, '#23262a', .35); s.kiste(x - .25, .55, z + .2, x + .25, 1.1, z + .29, '#23262a', .35)
            for q in (-1, 1):
                s.kiste(x + q * .29 - .035, .55, z - .24, x + q * .29 + .035, .72, z + .2, '#23262a', .35)
    s.lampe(-.6, 2.35, -1.4, 'rohr', kraft=1.6); s.lampe(.6, 2.35, -2.4, 'rohr', kraft=1.6)


def kunst(s, rnd):       # Keramik, Fächer, Papierschirme
    f = ['#e8e6dd', '#8fa596', '#33508a', '#a34a34', '#23262a', '#c9a45a', '#d6cdb6']
    for a, b in ((-1.5, -.52), (-.5, .5), (.52, 1.5)):
        for j, y in enumerate(s.regal(a, b, .55, 4, .42, -T + .02)):
            p = [VASE, SCHALE, DOSE, SCHALE][(j + round(a * 2)) % 4]
            reihe(s, a + .05, b - .05, y, -T + .18, .21, lambda x, y, z, i: s.dreh([(r, h * (1.1 if p is VASE else 1.)) for r, h in p], x, y, z, f[(i + j * 2 + round(a * 2)) % 7], 18, .15))
    for i, (x, c) in enumerate(((-.8, '#a3322a'), (.05, '#d9b45c'), (.85, '#3f6a5a'))):    # aufgespannte Schirme unter der Decke
        s.dreh([(.44, 0), (.24, .1), (.02, .17)], x, 2.02, -1.3 - .3 * (i % 2), c, 24, .5)
    s.brett(-1.1, .68, -1.5, 1., .74, -.9)
    for x in (-1.05, .95):
        s.brett(x - .03, 0, -1.45, x + .03, .68, -.95)
    for i in range(9):
        s.dreh([VASE, SCHALE, KRUG, SCHALE, DOSE][i % 5] if i % 5 != 2 else [(r * .55, h * .55) for r, h in KRUG], -.95 + i * .22, .74, -1.2 + .15 * (i % 2), f[(i * 3) % 7], 18, .15)
    s.lampe(-.45, 1.9, -1.9); s.lampe(.5, 1.9, -1.9)


def schnaps(s, rnd):     # Krüge mit rotem Tuch und roter Raute
    for r, (z, n, k, y) in enumerate(((-1.0, 5, 1.05, 0), (-1.55, 5, 1.05, .28), (-2.1, 6, .95, .56))):
        s.brett(-1.5, 0, z - .28, 1.5, y, z + .25) if y else None
        for i in range(n):
            x = -1.2 + 2.4 * i / (n - 1)
            s.dreh([(a * k * 1.15, h * k * 1.2) for a, h in KRUG], x, y, z, '#4d2f20' if (i + r) % 3 else '#6a4a30', 20, .25)
            s.dreh([(.17 * k, .46 * k), (.16 * k, .50 * k), (.09 * k, .54 * k), (.02, .55 * k)], x, y, z, '#9c1f1c', 16, .7)
            q = .095 * k
            zz = z + .2 * k + .006
            s.netz([(x - q, y + .24 * k, zz), (x, y + .24 * k - q, zz), (x + q, y + .24 * k, zz), (x, y + .24 * k + q, zz)], [(0, 1, 2, 3)], '#b0231d', .7)
    for y in s.regal(-1.4, 1.4, 1.25, 2, .42, -T + .02):
        reihe(s, -1.35, 1.35, y, -T + .18, .14, lambda x, y, z, i: s.dreh([(r * 1.2, h * 1.15) for r, h in FLASCHE], x, y, z, ['#d8d2c0', '#7a2a20', '#27424a'][(i // 3) % 3], 14, .2))
    s.lampe(-.6, 1.9, -1.5, 'papier', '#b3261e'); s.lampe(.6, 1.9, -1.5, 'papier', '#b3261e')


def cafe(s, rnd):
    s.theke(-1.4, .55, -1.7, 1.02, .6, '#5a4434', '#c9b089')
    s.kiste(-1.1, 1.02, -2.15, -.55, 1.42, -1.75, '#a9adb0', .2); s.kiste(-1.05, 1.07, -1.75, -.6, 1.2, -1.74, '#2a2c2e', .2)
    s.dreh([(.09, 0), (.06, .14), (.1, .32)], -.35, 1.02, -1.95, '#2a2c2e', 16)
    s.kiste(-.1, 1.02, -2.1, .45, 1.32, -1.78, '#c6d6da', .1)
    for i in range(6):
        s.kugel(-.02 + (i % 3) * .18, 1.09, -1.86 - (i // 3) * .12, .045, ['#c98a3f', '#7c4a26'][i % 2])
    s.tafel(-1.35, 1.7, .2, 2.4, -T + .05, '#26292a', '#e6e2d4', 5, 2, '#6e4a2e', 5)
    for y in s.regal(.4, 1.45, 1.1, 3, .38, -T + .02, .26):
        reihe(s, .45, 1.4, y, -T + .16, .13, lambda x, y, z, i: s.dreh([(r * .9, h * .9) for r, h in (DOSE if i % 2 else SCHALE)], x, y, z, ['#e8e4d8', '#8a6a48', '#3a4a44'][i % 3], 14))
    for x, z in ((.85, -.9),):
        s.dreh([(.2, 0), (.2, .02), (.025, .03), (.025, .7), (.3, .72), (.3, .74)], x, 0, z, '#4a3424', 22)
        for a in (-.52, .48):
            s.dreh([(.17, .43), (.18, .47)], x + a, 0, z + .05, '#8a5a34', 18)
            for q in range(4):
                t = q * math.pi / 2 + .7
                s.kiste(x + a + .13 * math.cos(t) - .012, 0, z + .05 + .13 * math.sin(t) - .012, x + a + .13 * math.cos(t) + .012, .43, z + .05 + .13 * math.sin(t) + .012, '#2a2420')
    for x in (-1., -.3, .4):
        s.lampe(x, 1.85, -1.65)


def waesche(s, rnd):
    f = ['#e8e8e4', '#2b3a5c', '#8d9296', '#23262a', '#a85a50', '#c9b89a', '#4f6a7a', '#dfe4ea']
    for z, y in ((-1.5, 2.1), (-2.5, 2.1)):
        s.kiste(-1.5, y, z - .012, 1.5, y + .025, z + .012, '#a9adb0', .2)
        reihe(s, -1.42, .95, y, z, .13, lambda x, y, z, i: s.netz([(x - .05, y - .08, z - .2), (x + .05, y - .08, z + .2), (x + .06, y - .95, z + .23), (x - .04, y - .95, z - .23)], [(0, 1, 2, 3)], f[(i * 3 + round(z)) % 8], .3))
    for i in range(3):
        x = -1.1 + i * .72
        s.kiste(x - .32, 0, -T + .05, x + .32, .92, -T + .7, '#e6e8e8', .3); s.dreh([(.2, 0), (.2, .02)], x, .3, -T + .72, '#5a6266', 20)
        s.kiste(x - .2, .28, -T + .7, x + .2, .68, -T + .71, '#5f6a70', .1)
    s.theke(.2, 1.4, -.95, .9, .5, '#d9d5ca', '#eceae4')
    for q in range(5):
        s.kiste(.35, .9 + q * .05, -1.35, .75, .945 + q * .05, -1.05, f[(q * 2) % 8])
    s.lampe(-.6, 2.35, -1.4, 'rohr', kraft=1.5); s.lampe(.6, 2.35, -2.2, 'rohr', kraft=1.5)


def teehaus(s, rnd):      # dunkles Holz, niedrige Tische, rote Laternen
    for i in range(5):
        x = -1.5 + i * .6
        s.brett(x, 0, -T + .02, x + .56, 2.4, -T + .06, '#5a3422')
        for j in range(6):
            s.kiste(x + .06, .95 + j * .22, -T + .06, x + .5, 1.12 + j * .22, -T + .065, '#d8c89a', .8, leucht=.25)
    for x, z in ((-.7, -1.1), (.65, -1.3), (-.05, -2.2)):
        s.brett(x - .42, .62, z - .3, x + .42, .67, z + .3)
        for a in (-.36, .36):
            s.brett(x + a - .03, 0, z - .25, x + a + .03, .62, z + .25)
        s.dreh([(.05, 0), (.075, .04), (.06, .09), (.02, .1)], x, .67, z, '#6a3a26', 16, .25)
        for a, c in ((-.2, .1), (.2, .08), (-.18, -.14), (.22, -.12)):
            s.dreh([(.018, 0), (.032, .035)], x + a, .67, z + c, '#e8e6dd', 12, .15)
        for a in (-.62, .62):
            s.brett(x + a - .16, .38, z - .16, x + a + .16, .42, z + .16)
            for c in (-.13, .13):
                s.brett(x + a - .14, 0, z + c - .015, x + a + .14, .38, z + c + .015)
    for x, z in ((-.95, -.9), (0, -1.6), (.95, -.9)):
        s.lampe(x, 1.85, z, 'papier', '#b3261e', .9)


def schirm(s, rnd):      # Ölpapierschirme aufgespannt an der Wand, Fächer auf Ständern, geschlossene Schirme in Krügen
    f = ['#a8322a', '#d8b45a', '#3f6f62', '#e6dcc2', '#3b5684', '#c9708a', '#7a4a8a', '#c8772e']
    for i in range(7):
        x, y, z, c, r = -1.32 + i * .44, 1.95 - .55 * (i % 2), -T + .45, f[i % 8], .36
        v = [(x, y, z + .16)] + [(x + r * math.cos(2 * math.pi * q / 24), y + r * math.sin(2 * math.pi * q / 24), z) for q in range(24)]
        s.netz(v, [(0, 1 + q, 1 + (q + 1) % 24) for q in range(24)], c, .45)
        for q in range(24):
            w = 2 * math.pi * q / 24
            a, d = (x + math.cos(w) * r * .99, y + math.sin(w) * r * .99, z + .007), .005
            s.netz([(x - math.sin(w) * d, y + math.cos(w) * d, z + .167), (x + math.sin(w) * d, y - math.cos(w) * d, z + .167), (a[0] + math.sin(w) * d, a[1] - math.cos(w) * d, a[2]), (a[0] - math.sin(w) * d, a[1] + math.cos(w) * d, a[2])], [(0, 1, 2, 3)], '#5a3a24')
        for (r0, r1), c2 in (((.55, .62), '#f0e8d2'), ((.93, 1.), '#3a2a20')):
            s.netz([(x + r * k * math.cos(2 * math.pi * q / 24), y + r * k * math.sin(2 * math.pi * q / 24), z + .16 * (1 - k) + .004) for k in (r0, r1) for q in range(24)], [(q, (q + 1) % 24, 24 + (q + 1) % 24, 24 + q) for q in range(24)], c2, .5)
    s.brett(-1.3, .70, -1.75, 1.3, .76, -1.05)
    for x in (-1.24, 1.24):
        s.brett(x - .03, 0, -1.7, x + .03, .70, -1.1)
    for i in range(7):          # Faltfächer
        x, y, z, c = -1.1 + i * .365, .80, -1.25 - .25 * (i % 2), f[(i * 3 + 1) % 8]
        v, n = [(x, y, z)], 12
        for q in range(n + 1):
            w = R(20 + 140 * q / n)
            v.append((x + .21 * math.cos(w), y + .21 * math.sin(w), z + (.008 if q % 2 else -.008)))
        s.netz(v, [(0, 1 + q, 2 + q) for q in range(n)], c, .6)
        s.kiste(x - .06, .76, z - .03, x + .06, .79, z + .03, '#3a2a20')
    for x, k in ((-1.25, 0), (1.2, 3)):
        s.dreh([(.13, 0), (.17, .2), (.15, .45), (.155, .47)], x, 0, -.75, '#3d5a68', 18, .2)
        for q in range(6):
            a = q * 1.05
            s.dreh([(.018, 0), (.035, .12), (.03, .5), (.012, .62)], x + .08 * math.cos(a), .3, -.75 + .08 * math.sin(a), f[(q + k) % 8], 10)
    s.lampe(-.6, 1.95, -1.4); s.lampe(.6, 1.95, -1.4)


def blumen(s, rnd):      # Eimer voller Schnittblumen auf Stufen
    f = ['#c8385a', '#e6b83a', '#e9e4ec', '#b8325a', '#d87aa0', '#7a5aa8', '#e8803a', '#f0d8dc']
    for r, (z, y) in enumerate(((-.8, .0), (-1.35, .35), (-1.9, .70))):
        if y:
            s.brett(-1.5, 0, z - .24, 1.5, y, z + .24, '#8a6a48')
        for i in range(6):
            x, c = -1.25 + i * .5 + .06 * (r % 2), f[(i * 3 + r * 2) % 8]
            s.dreh([(.11, 0), (.15, .30), (.155, .31)], x, y, z, ['#8d9296', '#4a5a52', '#c8c4b8'][(i + r) % 3], 18, .3)
            for q in range(26):
                a, d = q * 2.4, .17 * math.sqrt((q + .5) / 26)
                s.kugel(x + d * math.cos(a), y + .50 + rnd.uniform(-.05, .07) - d * .35, z + d * math.sin(a), rnd.uniform(.026, .042), c if q % 5 else '#3f6a34', .6, 8)
            s.dreh([(.10, .30), (.17, .44), (.10, .5)], x, y, z, '#35592c', 12, .8)
    for y in s.regal(-1.45, 1.45, 1.55, 2, .42, -T + .02, .26, '#8a6a48'):
        reihe(s, -1.4, 1.4, y, -T + .16, .24, lambda x, y, z, i: (s.dreh([(.05, 0), (.075, .10)], x, y, z, ['#a8623a', '#d8d2c4'][i % 2], 14), s.kugel(x, y + .17, z, .085, ['#3f6f3a', '#5a8440'][i % 2], .7, 8)))
    s.lampe(-.6, 2.35, -1.4, 'rohr', kraft=1.2); s.lampe(.6, 2.35, -2.2, 'rohr', kraft=1.2)


def brille(s, rnd):      # Optiker: beleuchtete Wandborde voller Brillen, Glastheke
    for a, b in ((-1.5, -.55), (-.45, .45), (.55, 1.5)):
        for j, y in enumerate(s.regal(a, b, .85, 5, .29, -T + .02, .18, '#e6e4de')):
            s.kiste(a + .03, y + .24, -T + .03, b - .03, y + .25, -T + .1, '#ffffff', leucht=1.2)
            def setz(x, y, z, i):
                c = ['#22262a', '#7a4a2a', '#8f2f2a', '#2f4a6a', '#a8a49a'][(i * 2 + j) % 5]
                for q in (-1, 1):
                    s.dreh([(.030, 0), (.036, .002), (.036, .008), (.030, .010)], x + q * .040, y + .03, z, c, 12)
                    s.kiste(x + q * .040 - .033, y + .025, z, x + q * .040 + .033, y + .075, z + .006, c, .3); s.kiste(x + q * .040 - .026, y + .032, z + .006, x + q * .040 + .026, y + .068, z + .008, '#cfd8dc', .1)
            reihe(s, a + .05, b - .05, y, -T + .14, .19, setz)
    s.kiste(-1.2, 0, -1.9, .9, .62, -1.4, '#d8d4c8', .4); s.kiste(-1.2, .62, -1.9, .9, .92, -1.4, '#b8c6ca', .05)
    reihe(s, -1.15, .85, .66, -1.38, .2, lambda x, y, z, i: s.kiste(x - .06, y + .05, z, x + .06, y + .09, z + .004, ['#22262a', '#7a4a2a', '#2f4a6a'][i % 3]))
    s.kiste(-.9, .92, -1.7, -.55, 1.32, -1.67, '#22262a'); s.kiste(-.87, .95, -1.67, -.58, 1.29, -1.665, '#b9c6c8', .02)
    s.lampe(-.6, 2.35, -1.4, 'rohr', kraft=1.4); s.lampe(.6, 2.35, -2.2, 'rohr', kraft=1.4)


STUBEN = {     # Art: (Bauanleitung, Farben und Licht der Stube, Belichtung)
    'tee': (tee, dict(wand='#b9a888', boden='#6a5a48', holz='#6a4028'), 0.), 'apotheke': (apotheke, dict(wand='#b9a888', boden='#6a5a48', holz='#5e3822'), .2),
    'drogerie': (drogerie, dict(wand='#e6e8e4', boden='#b9b8b0', licht=(.92, .97, 1.)), -.45), 'buch': (buch, dict(wand='#cfc6b4', boden='#7a5a40', holz='#7a5638'), .1),
    'lokal': (lokal, dict(wand='#ddd6c4', boden='#8d857a'), -.15), 'obst': (obst, dict(wand='#cfc9ba', boden='#8a8880'), -.1), 'eisen': (eisen, dict(wand='#c6c3b8', boden='#807d76', licht=(.95, .98, 1.)), -.2),
    'stoff': (stoff, dict(wand='#cdbfa2', boden='#6a4a34', holz='#6e4a30'), .15), 'gebaeck': (gebaeck, dict(wand='#e2d3b2', boden='#9a8468', holz='#8a5f3a'), -.1), 'kiosk': (kiosk, dict(wand='#e2e4e0', boden='#b0aea6', licht=(.95, .98, 1.)), -.35),
    'friseur': (friseur, dict(wand='#d9dcd6', boden='#a39c90', licht=(.98, .98, .95)), -.35), 'kunst': (kunst, dict(wand='#d2c6ac', boden='#6e5238', holz='#5a3e2a'), .1), 'schnaps': (schnaps, dict(wand='#a8937a', boden='#5a4c40', holz='#54341f'), .35),
    'cafe': (cafe, dict(wand='#c3bbab', boden='#7a6450', holz='#7a5638'), .1), 'waesche': (waesche, dict(wand='#dfe2dc', boden='#a8a69e', licht=(.95, .98, 1.)), -.3), 'teehaus': (teehaus, dict(wand='#8a6a4a', boden='#4a3424', holz='#5a3422'), .5),
    'schirm': (schirm, dict(wand='#c9bb9c', boden='#6e5238', holz='#5a3e2a'), .1), 'blumen': (blumen, dict(wand='#dcdcd0', boden='#8f8c82', licht=(.97, .98, .95)), -.15), 'brille': (brille, dict(wand='#e4e4de', boden='#a89f90', licht=(.95, .98, 1.)), -.35),
}


def male(lib, ordner, arten):
    """Fehlende Bilder rechnen; gibt {Art: Pfad} zurück"""
    os.makedirs(ordner, exist_ok=True)
    aus = {}
    for a in arten:
        aus[a] = p = os.path.join(ordner, a + '.png')
        if not os.path.exists(p):
            bau, art, bel = STUBEN[a]
            s = Stube(lib, **art)
            bau(s, random.Random(7))
            s.fertig(p, bel)
            print('Stube', a)
    return aus


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    male(a[0], a[1], a[2].split(',') if len(a) > 2 else list(STUBEN))
