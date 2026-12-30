# Bilder für die Bausätze der asiatischen Ladenstraßen (ladenzeile.py): Blicke in offene Läden und die Ware auf den Tischen davor.
# Stuben wie in ostasien_auslagen.py (Zimmer, von der Straße aus fotografiert); Tische sind schräge Auslagen ohne Zimmer, 28 Grad von oben gesehen:
# Das Bild liegt später auf einer einzigen schrägen Fläche. Eigene Szenen, keine Marken, keine fremden Fotos außer den CC0-Texturen der Sammlung.
import bpy, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ostasien_auslagen as OA
from ostasien_auslagen import Stube, STUBEN, reihe, R, W, H, T, DOSE, VASE, KRUG, SCHALE, FLASCHE

BUNT = ['#c8322a', '#e6b22e', '#2f6fb0', '#3f8f4a', '#e8e4d8', '#d8608a', '#7a4a9a', '#e07a2a', '#2a9a9a', '#23262a']


# ---------- Kleinteile ----------
def hemd(s, x, y, z, b, h, farbe, art='hemd', streif=None):
    """Kleidungsstück am Bügel, leicht gewölbt; y = Bügelhöhe"""
    if art == 'kleid':
        p = [(-.16, 0), (-.22, -.10), (-.17, -.16), (-.15, -.42), (-.27, -1.), (.27, -1.), (.15, -.42), (.17, -.16), (.22, -.10), (.16, 0), (.06, -.02), (0, -.07), (-.06, -.02)]
    elif art == 'hose':
        p = [(-.17, 0), (-.20, -1.), (-.03, -1.), (0, -.36), (.03, -1.), (.20, -1.), (.17, 0)]
    else:
        p = [(-.15, 0), (-.34, -.34), (-.25, -.42), (-.18, -.27), (-.19, -1.), (.19, -1.), (.18, -.27), (.25, -.42), (.34, -.34), (.15, 0), (.05, -.02), (0, -.06), (-.05, -.02)]
    v, n = [], len(p)
    for q in (0., 1.):
        v += [(x + a * b * 1.6, y + c * h, z + (.03 if abs(a) < .19 else 0.) * q - (1 - q) * .03) for a, c in p]
    m = len(v)
    v.append((x, y - h * .5, z + .055))
    s.netz(v, [(m, n + (i + 1) % n, n + i) for i in range(n)] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], farbe, .85)
    if streif:
        s.kiste(x - .10 * b * 1.6, y - h * .52, z + .045, x + .10 * b * 1.6, y - h * .34, z + .058, streif, .8)
    s.kiste(x - .004, y - .02, z - .004, x + .004, y + .06, z + .004, '#8d9296', .3)


def stange_(s, x0, x1, y, z, farben, rnd, h=.66, b=.30, schritt=.17, arten=('hemd', 'hemd', 'kleid', 'hemd')):
    s.kiste(x0, y + .05, z - .012, x1, y + .074, z + .012, '#9aa0a0', .25)
    x = x0 + .12
    while x < x1 - .1:
        hemd(s, x, y, z + rnd.uniform(-.03, .03), b * rnd.uniform(.9, 1.08), h * rnd.uniform(.85, 1.15), rnd.choice(farben), rnd.choice(arten), rnd.choice((None, None, '#f2eee2', '#23262a')))
        x += schritt * rnd.uniform(.8, 1.25)


def sandale(s, x, y, z, farbe, sohle, nei=.0, l=.23):
    for q in (-.055, .055):
        s.dreh([(.040, 0), (.043, .02), (.038, .026)], x + q, y, z, sohle, 10)
        s.dreh([(.034, 0), (.037, .02), (.033, .026)], x + q, y, z - l * .6, sohle, 10)
        s.kiste(x + q - .035, y, z - l * .6, x + q + .035, y + .024, z, sohle, .6)
        s.kiste(x + q - .040, y + .02, z - .05, x + q + .040, y + .055, z - .015, farbe, .5)


def beutel(s, x, y, z, b, h, farbe, rnd, etikett=True):
    """Prall gefüllte Tüte"""
    v = [(x - b / 2, y, z - .02), (x + b / 2, y, z - .02), (x + b / 2, y + h, z - .02), (x - b / 2, y + h, z - .02), (x - b * .42, y + h * .12, z + .05), (x + b * .42, y + h * .12, z + .05), (x + b * .42, y + h * .84, z + .04), (x - b * .42, y + h * .84, z + .04)]
    s.netz(v, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], farbe, .28)
    if etikett:
        s.kiste(x - b * .3, y + h * .45, z + .046, x + b * .3, y + h * .7, z + .052, rnd.choice(['#f2eee2', '#e6b22e', '#c8322a']), .4)


def eimer(s, x, y, z, r, h, farbe, rand=True):
    s.dreh([(r * .72, 0), (r * .96, h * .93), (r * 1.06, h * .94), (r * 1.06, h), (r * .92, h), (r * .7, h * .1)], x, y, z, farbe, 20, .35)


def laterne(s, x, y, z, r, farbe, gold='#d8a83a', hoch=.8):
    s.dreh([(r * .4, -.02), (r * .42, 0), (r * .8, r * .25 * hoch), (r, r * .8 * hoch), (r * .8, r * 1.35 * hoch), (r * .42, r * 1.6 * hoch), (r * .4, r * 1.6 * hoch + .02)], x, y, z, farbe, 18, .6)
    for q in (-.03, r * 1.6 * hoch):
        s.dreh([(r * .42, 0), (r * .44, .03)], x, y + q, z, gold, 14, .3)
    s.kiste(x - .012, y - .16, z - .012, x + .012, y - .02, z + .012, gold)
    s.kiste(x - .003, y + r * 1.6 * hoch, z - .003, x + .003, y + r * 1.6 * hoch + .25, z + .003, '#2a2a28')


def preis(s, x, y, z, rnd, grund='#f6f0d0', schrift='#b3261e', b=.13):
    s.kiste(x - b / 2, y, z, x + b / 2, y + b * .72, z + .006, grund, .6)
    for i, q in enumerate((.44, .14)):
        s.kiste(x - b * .36, y + b * q, z + .006, x + b * rnd.uniform(.1, .36), y + b * (q + .16), z + .008, schrift if i == 0 else '#23262a')


# ---------- Stuben ----------
def kleider(s, rnd):
    f = ['#c8322a', '#2b3a5c', '#e8e4d8', '#d8608a', '#3f8f8a', '#e6b22e', '#23262a', '#8a5aa0', '#7a8f5a', '#d9c8a8']
    for y, z in ((2.02, -T + .25), (1.12, -T + .35)):
        stange_(s, -1.75, 1.75, y, z, f, rnd, .72, .32, .15)
    for x in (-1.62, 1.62):
        for i in range(12):
            hemd(s, x, 1.95 - .85 * (i % 2), -2.8 + i * .22, .10, .72, f[(i * 3) % 10])
    for i in range(7):          # gefaltete Stapel auf dem Tisch
        for q in range(5):
            s.kiste(-1.1 + i * .33, .72 + q * .035, -1.75, -.83 + i * .33, .75 + q * .035, -1.4, f[(i * 3 + q) % 10], .85)
    s.brett(-1.2, .64, -1.85, 1.3, .71, -1.3); s.kiste(-1.15, 0, -1.8, 1.25, .64, -1.34, '#cbbf9f', .8)
    stange_(s, -1.3, -.3, 1.95, -.7, f, rnd, .62, .30, .2)
    s.lampe(-.6, 2.35, -1.3, 'rohr', kraft=1.6); s.lampe(.6, 2.35, -2.2, 'rohr', kraft=1.5)


def plastik(s, rnd):
    f = ['#d8322a', '#2f7fc0', '#3f9f5a', '#e8c02e', '#e87aa0', '#eceae2', '#3aa8a8', '#e0702a']
    for a, b in ((-1.75, -.62), (-.58, .58), (.62, 1.75)):
        for j, y in enumerate(s.regal(a, b, .12, 5, .46, -T + .02, .42, '#b9bcb8')):
            x = a + .18
            while x < b - .12:
                k, c = rnd.randrange(3), rnd.choice(f)
                if k == 0:
                    for q in range(3):
                        eimer(s, x, y + q * .05, -T + .24, .15, .24, c)
                elif k == 1:
                    for q in range(5):
                        s.dreh([(.10, 0), (.16, .07), (.165, .072)], x, y + q * .03, -T + .24, c, 18)
                else:
                    s.kiste(x - .14, y, -T + .08, x + .14, y + .22, -T + .40, c, .4); s.kiste(x - .15, y + .22, -T + .07, x + .15, y + .25, -T + .41, '#eceae2', .4)
                x += .34
    for i in range(9):          # Körbe und Siebe an der Decke
        s.dreh([(.10, 0), (.19, .13), (.20, .13)], -1.2 + i * .3, 1.95 + .08 * (i % 2), -1.1 - .3 * (i % 3), f[(i * 3) % 8], 16)
    for i, c in enumerate(f[:6]):
        for q in range(4 + i % 3):
            eimer(s, -1.15 + i * .46, q * .09, -1.05 - .25 * (i % 2), .19, .30, c)
    s.lampe(-.6, 2.35, -1.6, 'rohr', kraft=1.5); s.lampe(.6, 2.35, -2.3, 'rohr', kraft=1.5)


def schuhe(s, rnd):
    f = ['#23262a', '#7a4a2a', '#c8322a', '#e8e4d8', '#2b4a7a', '#c9a05a', '#d8608a', '#5a5a58']
    for a, b in ((-1.75, -.6), (-.56, .56), (.6, 1.75)):
        for y in s.regal(a, b, .25, 7, .29, -T + .02, .3, '#e2ded2'):
            x = a + .12
            while x < b - .1:
                c = rnd.choice(f)
                for q in (-.045, .045):
                    s.dreh([(.045, 0), (.048, .04), (.03, .075), (.0, .08)], x + q, y, -T + .24, c, 10, .4); s.kiste(x + q - .036, y, -T + .08, x + q + .036, y + .09, -T + .22, c, .4)
                x += .2
    s.brett(-1.2, .42, -1.6, .8, .46, -.9)
    for i in range(8):
        for j in range(2):
            sandale(s, -1.05 + i * .25, .46, -1.0 - j * .3, f[(i + j * 3) % 8], '#c9a878')
    for i in range(6):          # Kartons
        for q in range(4):
            s.kiste(1.0, q * .13, -1.7 + i * .12, 1.36, q * .13 + .12, -1.6 + i * .12, ['#d9cdb2', '#c8322a', '#2b4a7a'][(i + q) % 3])
    s.lampe(-.6, 2.35, -1.3, 'rohr', kraft=1.5); s.lampe(.6, 2.35, -2.2, 'rohr', kraft=1.5)


def papier(s, rnd):       # Papier- und Festware: Laternen, Fächer, Girlanden, alles rot und gold
    rot = ['#c4201c', '#d8322a', '#b01a1a', '#e0a82a', '#d8608a']
    for a, b in ((-1.75, 0), (.04, 1.75)):
        for y in s.regal(a, b, .15, 6, .37, -T + .02, .3, '#7a3a22'):
            x = a + .08
            while x < b - .08:
                w, h = rnd.uniform(.10, .22), rnd.uniform(.16, .30)
                s.kiste(x, y, -T + .08, x + w - .01, y + h, -T + .28, rnd.choice(rot), .4); s.kiste(x + w * .25, y + h * .3, -T + .28, x + w * .65, y + h * .7, -T + .284, '#e6b83a', .3)
                x += w
    for i in range(14):
        laterne(s, -1.35 + (i % 7) * .45, 1.60 + .28 * (i % 3) - .1 * (i // 7), -.6 - .7 * (i // 7) - .12 * (i % 2), .13 + .05 * (i % 3), rot[i % 3] if i % 5 else '#e0a82a')
    for i in range(11):         # Bänder und Glücksknoten
        x = -1.3 + i * .26
        s.kiste(x - .05, 1.15 - .1 * (i % 3), -1.9, x + .05, 2.2, -1.88, rot[i % 5], .6); s.kiste(x - .03, 1.35, -1.88, x + .03, 1.95, -1.875, '#e6b83a')
    s.brett(-1.25, .6, -1.6, 1.25, .66, -.95); s.kiste(-1.2, 0, -1.55, 1.2, .6, -1.0, '#8a1a18')
    for i in range(12):
        s.dreh([(.09, 0), (.10, .02), (.10, .12 + .05 * (i % 3)), (.02, .16 + .05 * (i % 3))], -1.1 + i * .2, .66, -1.25 + .12 * (i % 2), rot[i % 5], 16)
    s.lampe(-.6, 2.2, -1.2, kraft=1.3); s.lampe(.6, 2.2, -1.6, kraft=1.3)


def taschen(s, rnd):
    f = ['#7a4a2a', '#23262a', '#c8322a', '#c9a05a', '#2b4a7a', '#5f7a4a', '#d9c8a8', '#a84a6a']
    for j in range(4):
        for i in range(11):
            x, y, c = -1.72 + i * .34, .35 + j * .52, f[(i * 3 + j * 2) % 8]
            s.kiste(x - .13, y, -T + .04, x + .13, y + .24, -T + .16, c, .45); s.kiste(x - .13, y + .13, -T + .16, x + .13, y + .24, -T + .175, f[(i * 3 + j * 2 + 1) % 8], .45)
            for q in (-.09, .09):
                s.kiste(x + q - .008, y + .24, -T + .09, x + q + .008, y + .40, -T + .105, c)
            s.kiste(x - .09, y + .39, -T + .09, x + .09, y + .405, -T + .105, c)
    for k, z in enumerate((-.6, -1.5)):         # Taschen und Strohhüte hängen vorn
        for i in range(7):
            x, c = -1.2 + i * .4, f[(i * 5 + k) % 8]
            s.kiste(x - .12, 1.55, z, x + .12, 1.80, z + .09, c, .5); s.kiste(x - .01, 1.80, z + .04, x + .01, 2.45, z + .05, c)
    for i in range(6):
        s.dreh([(.21, 0), (.205, .01), (.10, .02), (.09, .10), (.0, .11)], -1.05 + i * .42, .72, -1.15, '#d8b878', 20, .8)
    s.brett(-1.3, .66, -1.45, 1.3, .72, -.85)
    s.lampe(-.6, 2.35, -1.6, 'rohr', kraft=1.4); s.lampe(.6, 2.35, -2.3, 'rohr', kraft=1.4)


def fisch(s, rnd):       # Fischhändler: Kacheln, Eistheke, Preistafeln
    s.kiste(-1.8, 0, -T + .01, 1.8, 2.4, -T + .03, '#d4e0e2', .2)
    for i in range(18):
        s.kiste(-1.8 + i * .2, 0, -T + .03, -1.795 + i * .2, 2.4, -T + .032, '#9fb4b8')
    for i in range(12):
        s.kiste(-1.8, i * .2, -T + .03, 1.8, i * .2 + .005, -T + .032, '#9fb4b8')
    for i in range(9):          # Papierstreifen mit Preisen
        x = -1.45 + i * .36
        s.kiste(x - .11, 1.45, -T + .05, x + .11, 2.15, -T + .055, '#f6f2e2' if i % 3 else '#f2d23a')
        for q in range(4):
            s.kiste(x - .06, 1.55 + q * .15, -T + .056, x + .06, 1.64 + q * .15, -T + .058, '#23262a' if q else '#c4201c')
    s.kiste(-1.5, 0, -2.0, 1.1, .85, -1.1, '#c6d2d4', .25); s.kiste(-1.5, .85, -2.0, 1.1, .90, -1.1, '#eef4f6', .3)
    for i in range(8):
        for j in range(2):
            x, z = -1.35 + i * .31, -1.3 - j * .36
            s.kiste(x - .13, .90, z - .15, x + .13, .925, z + .15, '#eceeec', .4)
            for q in range(3):
                s.kugel(x - .07 + q * .07, .95, z + rnd.uniform(-.05, .05), .04, ['#b8c0c6', '#d8705a', '#8f9aa6', '#e0a08a'][(i + j) % 4], .2)
    s.kiste(.3, 1.0, -T + .1, 1.6, 1.25, -T + .3, '#e8ecec', .3)
    s.lampe(-.6, 2.0, -1.2, kraft=1.7); s.lampe(.5, 2.0, -1.2, kraft=1.7)


def fleisch(s, rnd):       # Metzger mit Frittierbude
    s.kiste(-1.8, 0, -T + .01, 1.8, 2.4, -T + .03, '#e6e0d2', .3)
    s.kiste(-1.55, 0, -1.6, 1.15, .55, -.9, '#c4302a', .35); s.kiste(-1.55, .55, -1.6, 1.15, 1.15, -.92, '#c6d2d2', .08)
    s.kiste(-1.55, 1.15, -1.62, 1.15, 1.20, -.88, '#d6d8d8', .2)
    for y in (.60, .88):
        for i in range(7):
            x, c = -1.35 + i * .37, ['#a83a34', '#c8605a', '#7a4a26', '#d8a08a', '#b87a3a', '#9a2a2a', '#c98a3f'][(i + int(y * 10)) % 7]
            s.kiste(x - .15, y, -.93, x + .15, y + .02, -.90, '#eef0ee', .3)
            for q in range(4):
                s.kiste(x - .13 + q * .066, y + .02, -.915, x - .075 + q * .066, y + .09 + .02 * (q % 2), -.89, c, .35)
            preis(s, x, y + .11, -.90, rnd, b=.12)
    for i in range(6):
        s.tafel(-1.6 + i * .55, 1.55, -1.12 + i * .55, 2.2, -T + .05, ['#f6f0d8', '#c4201c', '#f2d23a'][i % 3], ['#23262a', '#f6f0d8', '#c4201c'][i % 3], 4, 1, None, i)
    s.kiste(-1.0, .95, -T + .3, .9, 1.4, -T + .7, '#aeb6b8', .2)
    s.lampe(-.7, 2.0, -1.0, kraft=1.8); s.lampe(.4, 2.0, -1.0, kraft=1.8)


def senbei(s, rnd):       # Reiscracker und Süßes: große Gläser, Holz, Papierlaternen
    for a, b in ((-1.75, 0), (.03, 1.75)):
        for j, y in enumerate(s.regal(a, b, .55, 4, .42, -T + .02, .36)):
            reihe(s, a + .05, b - .05, y, -T + .2, .27, lambda x, y, z, i: (s.dreh([(.09, 0), (.105, .02), (.105, .24), (.08, .27)], x, y, z, ['#c98a3f', '#7c4a26', '#e0c078', '#5a3a22', '#d89a4a'][(i * 2 + j) % 5], 18, .15), s.dreh([(.085, .27), (.09, .32), (.03, .33)], x, y, z, '#b3261e' if i % 2 else '#3a2a20', 16, .35)))
    s.brett(-1.3, 0, -1.6, 1.0, .74, -.95)
    for i in range(8):
        for q in range(2):
            beutel(s, -1.15 + i * .29, .74 + .0 * q, -1.05 - .22 * q, .24, .26, ['#d8a85a', '#b8743a', '#e6cf9a'][(i + q) % 3], rnd)
    for x in (-.95, -.1, .8):
        s.lampe(x, 1.75, -.9, 'papier', '#f2e4c0', 1.2)


NEU = {
    'kleider': (kleider, dict(wand='#cfc6b8', boden='#8a8078', licht=(1., .96, .9)), .05), 'plastik': (plastik, dict(wand='#cfd2c8', boden='#8a8880', licht=(.95, .98, 1.)), .0),
    'schuhe': (schuhe, dict(wand='#d2cabb', boden='#857a6c', licht=(1., .95, .86)), .05), 'papier': (papier, dict(wand='#a8452e', boden='#6a5a4c', holz='#6a3a22'), .35),
    'taschen': (taschen, dict(wand='#c9bda6', boden='#857a6c', licht=(1., .94, .85)), .1), 'fisch': (fisch, dict(wand='#cfdadc', boden='#7a8488', licht=(1., .95, .86)), -.1),
    'fleisch': (fleisch, dict(wand='#e2d8c6', boden='#9a9488', licht=(1., .93, .8)), -.1), 'senbei': (senbei, dict(wand='#c9b48e', boden='#5a4638', holz='#5e3a24'), .25)}
STUBEN.update(NEU)

# ---------- Tische: schräge Auslage, vorn unten bei (y = A0, z = 0), hinten oben bei (y = A1, z = -TT) ----------
BW_, A0, A1, TT, EL = 2.8, .0, .50, .80, 28.


class Tisch(Stube):
    def __init__(self, lib, licht=(1., .95, .88)):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.lib, self.n, self.m, self.sc, self.licht, self.hell, self.holz = lib, {}, {}, bpy.context.scene, licht, 1., '#7a5232'

    def stufen(self, n=3, farbe='#6a4a30'):
        """Treppe unter der Ware; gibt je Stufe (y, z hinten, z vorn)"""
        l = []
        for i in range(n):
            y, z1 = A0 + (A1 - A0) * (i + .35) / n, -TT * i / n
            self.kiste(-2, -.6, z1 - TT / n - .02, 2, y - .16, z1 - .005, farbe, .8, tex='Wood051')
            l.append((y, z1 - TT / n, z1))
        return l

    def fertig(self, pfad, bel=0.):
        sc = self.sc
        self.kiste(-3, -1.2, -TT - .40, 3, 3, -TT - .34, '#1e1a17', .9)          # dunkler Laden hinter der Ware statt Himmel
        for k, (v, f) in self.n.items():
            if v:
                me = bpy.data.meshes.new('n'); me.from_pydata(v, [], f); me.materials.append(self.m[k]); me.validate()
                me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=R(40))
                sc.collection.objects.link(bpy.data.objects.new('n', me))
        gpu(sc)
        for art, en, ort, dreh_, gr in (('AREA', 150, (0.6, -2.6, 3.0), (R(40), 0, R(12)), 3.2), ('AREA', 26, (-1.5, -2.2, 1.2), (R(65), 0, R(-35)), 1.6)):
            a = bpy.data.lights.new('l', art); a.energy, a.size, a.color = en, gr, (1., .97, .92)
            o = bpy.data.objects.new('l', a); o.location, o.rotation_euler = ort, dreh_; sc.collection.objects.link(o)
        sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True
        sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.50, .54, .60, 1)
        e = R(EL)
        hv = lambda y, z: y * math.cos(e) - z * math.sin(e)          # Höhe im Bild: oben liegt, was höher ist oder weiter hinten steht
        lo, hi = hv(A0, 0), hv(A1, -TT)
        c = bpy.data.objects.new('k', bpy.data.cameras.new('k')); c.data.type, c.data.ortho_scale = 'ORTHO', BW_
        m = (lo + hi) / 2; d = 8.
        # Blick von vorn oben: Richtung nach unten geneigt um EL
        c.location = (0, -(d * math.cos(e)) + m * math.sin(e), d * math.sin(e) + m * math.cos(e)); c.rotation_euler = (R(90) - e, 0, 0)
        sc.collection.objects.link(c); sc.camera = c
        sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = 128, True, 5
        sc.render.resolution_x, sc.render.resolution_y = 1120, round(1120 * (hi - lo) / BW_)
        sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = bel
        sc.render.image_settings.file_format, sc.render.filepath = 'PNG', pfad
        bpy.ops.render.render(write_still=True)


def gpu(sc):
    sc.render.engine = 'CYCLES'
    p = bpy.context.preferences.addons['cycles'].preferences
    for typ in ('OPTIX', 'CUDA'):
        try:
            p.compute_device_type = typ; p.get_devices()
            if any(d.type == typ for d in p.devices):
                for d in p.devices:
                    d.use = d.type == typ
                sc.cycles.device = 'GPU'
                break
        except Exception:
            pass


def korb(s, x0, x1, y, z0, z1, farbe, h=.13, latten=False):
    d = .012
    for q in ((x0, z0, x1, z0 + d), (x0, z1 - d, x1, z1), (x0, z0, x0 + d, z1), (x1 - d, z0, x1, z1)):
        s.kiste(q[0], y - h, q[1], q[2], y + .015, q[3], farbe, .5, tex='Wood051' if latten else None)
    if not latten:
        for i in range(int((x1 - x0) / .05)):
            s.kiste(x0 + .02 + i * .05, y - h * .75, z1, x0 + .042 + i * .05, y - h * .2, z1 + .002, '#1c2024')
    s.kiste(x0, y - h, z0, x1, y - h + .01, z1, farbe)


def haufen(s, x0, x1, y, z0, z1, r, farben, rnd, lagen=2, form=1.):
    for l in range(lagen):
        e = l * r * .9
        z = z1 - .015 - r - e
        while z > z0 + r * .8 + e:
            x = x0 + .015 + r + e + rnd.uniform(0, r * .6)
            while x < x1 - r * .8 - e:
                k = rnd.uniform(.9, 1.08)
                s.dreh([(r * k * math.sin(R(a)), r * k * form * (1 - math.cos(R(a)))) for a in (12, 40, 70, 100, 130, 168)], x + rnd.uniform(-.1, .1) * r, y - r * .8 + l * r * 1.25 + rnd.uniform(-.1, .1) * r, z, rnd.choice(farben), 12, .38)
                x += r * 2.02
            z -= r * 1.85


OBST = [(['#d9781e', '#e08a2a'], .042), (['#a81f1c', '#b8302a', '#c44a30'], .040), (['#d8b43a', '#e0c04a'], .048), (['#6f9a3a', '#5f8a2e'], .050), (['#8fae4a', '#a8bc5a'], .038), (['#6a2a4a', '#5a2440'], .026), (['#c8562a', '#d86a3a'], .045), (['#e0a8a0', '#d88a7a'], .044)]
GEM = [(['#3f7a34', '#4a8a3a'], .055, 1.), (['#c8322a', '#d03a2a'], .034, 1.), (['#d8752a', '#d0682a'], .024, 1.), (['#4a2a5a', '#3a2248'], .034, 1.3), (['#d8d4bc', '#e2dcc8'], .050, .9), (['#a8c878', '#8fb85a'], .080, .9), (['#b89a6a', '#a8885a'], .036, .9), (['#3f8a3a', '#57a045'], .030, 1.6)]


def t_obst(s, rnd, satz=OBST, kiste='#b98d5a', latten=True):
    for r, (y, z0, z1) in enumerate(s.stufen()):
        x, i = -1.42, 0
        while x < 1.4:
            b = rnd.uniform(.38, .50)
            f, d, *q = satz[(i * 3 + r * 2) % len(satz)]
            korb(s, x, x + b - .02, y, z0 + .02, z1 - .01, kiste if latten else ['#2f6fb0', '#3f9f5a', '#d8c02e'][(i + r) % 3], latten=latten)
            haufen(s, x, x + b - .02, y, z0 + .02, z1 - .01, d, f, rnd, 2, q[0] if q else 1.)
            preis(s, x + b * .5, y + .03, z1 - .03, rnd)
            x += b; i += 1


def t_gemuese(s, rnd):
    t_obst(s, rnd, GEM, latten=False)


def t_fisch(s, rnd):
    for r, (y, z0, z1) in enumerate(s.stufen(3, '#b9c4c8')):
        x, i = -1.42, 0
        while x < 1.4:
            b = .46
            s.kiste(x, y - .12, z0 + .02, x + b - .02, y - .02, z1 - .01, '#eef0ee', .7)
            for q in range(90):         # Eis
                s.kiste(*(lambda u, v: (u, y - .03, v, u + .025, y - .005 + rnd.uniform(0, .015), v + .025))(x + .02 + rnd.random() * (b - .08), z0 + .04 + rnd.random() * (z1 - z0 - .09)), '#f4fafc', .12)
            k = (i + r * 2) % 4
            for q in range({0: 4, 1: 7, 2: 3, 3: 8}[k]):
                xf, zf = x + .05 + q * (b - .1) / {0: 4, 1: 7, 2: 3, 3: 8}[k] + .02, (z0 + z1) / 2
                if k == 3:
                    s.kugel(xf, y + .01, zf + rnd.uniform(-.06, .06), .032, '#c8503a', .3)
                elif k == 2:
                    s.kiste(xf - .05, y, zf - .07, xf + .06, y + .03, zf + .07, '#e07a5a', .3)
                else:       # ganze Fische schräg nebeneinander
                    l, w = .11, .022 if k else .034
                    c, h_ = ('#8a98a4', '#d2dade') if k else ('#c85a4a', '#eab8a8')
                    s.netz([(xf, y, zf + l), (xf - w, y + .012, zf + l * .4), (xf, y + .035, zf + l * .3), (xf + w, y + .012, zf + l * .4), (xf - w * .5, y + .01, zf - l * .7), (xf, y + .028, zf - l * .7), (xf + w * .5, y + .01, zf - l * .7), (xf - w, y + .015, zf - l), (xf + w, y + .015, zf - l)],
                           [(0, 2, 1), (1, 2, 5, 4), (4, 5, 7)], c, .15)
                    s.netz([(xf, y, zf + l), (xf, y + .035, zf + l * .3), (xf + w, y + .012, zf + l * .4), (xf, y + .028, zf - l * .7), (xf + w * .5, y + .01, zf - l * .7), (xf + w, y + .015, zf - l)], [(0, 2, 1), (1, 2, 4, 3), (3, 4, 5)], h_, .15)
            preis(s, x + b * .5, y + .02, z1 - .03, rnd, '#fffbe8')
            x += b; i += 1


def t_tueten(s, rnd):
    f = ['#d8a85a', '#c8322a', '#e6b22e', '#3f8f4a', '#8a5a2a', '#e8dcc0', '#d8608a', '#e07a2a', '#5a3a22']
    for r, (y, z0, z1) in enumerate(s.stufen(3, '#8a6a48')):
        x, i = -1.4, 0
        while x < 1.38:
            c, b = f[(i * 2 + r * 4) % 9], rnd.uniform(.17, .24)
            for q in range(3):
                beutel(s, x + b / 2, y - .15 + .02 * q, z1 - .05 - q * .075, b - .01, .23, c, rnd)
            x += b; i += 1


def t_trocken(s, rnd):       # offene Säcke und Schüsseln: Pilze, Nüsse, Chili, Linsen, Tee
    f = [('#7a4a2a', .022), ('#a82a1c', .018), ('#c9a060', .020), ('#4a3a2a', .026), ('#d8c08a', .015), ('#6f8a3a', .014), ('#c8743a', .020), ('#8a2a2a', .018)]
    for r, (y, z0, z1) in enumerate(s.stufen(3, '#7a5a3a')):
        for i in range(7):
            x, (c, d), rr = -1.2 + i * .40, f[(i * 3 + r) % 8], .185 if r else .195
            z = (z0 + z1) / 2
            s.dreh([(rr * .85, -.16), (rr, -.02), (rr * 1.04, .0), (rr * .97, .012), (rr * .9, -.01)], x, y, z, ['#d8ccb0', '#cbbd9c', '#d8322a', '#2f6fb0'][(i + r) % 4], 20, .8)
            s.dreh([(rr * .93, -.02), (rr * .6, .045), (rr * .2, .075), (.0, .08)], x, y, z, c, 20, .8)
            for q in range(170):
                a, e = q * 2.4, math.sqrt((q + .5) / 170) * rr * .9
                s.kugel(x + e * math.cos(a), y + .078 - e * .5 + rnd.uniform(-.004, .008), z + e * .72 * math.sin(a), d * rnd.uniform(.7, 1.1), c if q % 4 else f[(i * 3 + r + 2) % 8][0] if d > .021 else c, .7, 6)
            preis(s, x, y + .06, z + .10, rnd, b=.12)


def t_schuhe(s, rnd):
    f = ['#23262a', '#7a4a2a', '#c8322a', '#e8e4d8', '#2b4a7a', '#c9a05a', '#d8608a', '#3f8f8a']
    for r, (y, z0, z1) in enumerate(s.stufen(4, '#c9c2b0')):
        for i in range(13):
            sandale(s, -1.32 + i * .22, y - .155, z1 - .02, f[(i * 3 + r * 2) % 8], ['#c9a878', '#3a2a20', '#e0d8c4'][(i + r) % 3], l=.24)


def t_stoffe(s, rnd):       # Stoffballen und gefaltete Tücher
    f = ['#7c1f26', '#c7a24e', '#2b3a5c', '#d8cdb4', '#4c6a58', '#c85a72', '#8c7a9a', '#e4dcc8', '#26333a', '#d8743c', '#2a8a8a', '#a8322a']
    for r, (y, z0, z1) in enumerate(s.stufen(3, '#5e4430')):
        x, i = -1.4, 0
        while x < 1.35:
            b = rnd.uniform(.22, .32)
            for q in range(5):
                c = f[(i * 5 + q * 2 + r * 3) % 12]
                s.kiste(x + rnd.uniform(0, .012), y - .16 + q * .036, z0 + .02, x + b - .02, y - .127 + q * .036, z1 - .015 - rnd.uniform(0, .02), c, .85)
                if q == 4:
                    for w in range(4):
                        s.kiste(x + .02 + w * .06, y - .127 + q * .036, z0 + .03, x + .045 + w * .06, y - .1262 + q * .036, z1 - .04, f[(i + 5 + r) % 12], .85)
            x += b; i += 1


def t_plastik(s, rnd):
    f = ['#d8322a', '#2f7fc0', '#3f9f5a', '#e8c02e', '#e87aa0', '#eceae2', '#3aa8a8', '#e0702a']
    for r, (y, z0, z1) in enumerate(s.stufen(3, '#9a9a94')):
        for i in range(8):
            x, z, c, k = -1.22 + i * .35, (z0 + z1) / 2, f[(i * 3 + r * 5) % 8], (i + r) % 4
            if k == 0:
                for q in range(4):
                    s.dreh([(.10, 0), (.155, .07), (.165, .072), (.15, .06), (.09, .008)], x, y - .16 + q * .028, z, c, 22, .35)
            elif k == 1:
                eimer(s, x, y - .16, z, .13, .20, c)
            elif k == 2:
                korb(s, x - .15, x + .15, y - .03, z - .11, z + .11, c)
                for q in range(5):
                    s.dreh([(.02, 0), (.028, .03), (.028, .13), (.012, .16)], x - .11 + q * .055, y - .12, z, f[(q + i) % 8], 10)
            else:
                for q in range(6):
                    s.kiste(x - .13, y - .16 + q * .03, z - .10, x + .13, y - .135 + q * .03, z + .10, f[(q + i) % 8], .4)


def t_eisen(s, rnd):
    f = ['#8d9296', '#5a6266', '#b2752a', '#33506b', '#a3271f', '#c9b04a']
    for r, (y, z0, z1) in enumerate(s.stufen(3, '#6a6e70')):
        x, i = -1.4, 0
        while x < 1.35:
            b = .27
            korb(s, x, x + b - .015, y - .02, z0 + .02, z1 - .01, ['#3f6a8c', '#8f3a2a', '#6f7a5a'][(i + r) % 3], .12, True)
            k = (i * 2 + r) % 4
            for q in range(26):
                u, v, c = x + .03 + rnd.random() * (b - .1), z0 + .05 + rnd.random() * (z1 - z0 - .12), f[(k + q % 2) % 6]
                if k == 0:
                    s.dreh([(.022, 0), (.024, .018), (.010, .019)], u + .02, y - .05 + rnd.random() * .03, v, c, 8, .25)
                elif k == 1:
                    s.kiste(u, y - .05, v, u + .09, y - .03 + rnd.random() * .03, v + .014, c, .3)
                elif k == 2:
                    s.kiste(u, y - .05, v, u + .016, y - .02 + rnd.random() * .03, v + .11, c, .3)
                else:
                    s.dreh([(.015, 0), (.034, .01), (.030, .035), (.012, .04)], u + .02, y - .05, v, c, 10, .2)
            x += b; i += 1


def t_keramik(s, rnd):
    f = ['#e8e6dd', '#8fa596', '#33508a', '#a34a34', '#3a3d42', '#c9a45a', '#d6cdb6', '#5a7a94']
    for r, (y, z0, z1) in enumerate(s.stufen(3, '#7a5a3a')):
        for i in range(10):
            x, z, c, k = -1.28 + i * .285, (z0 + z1) / 2, f[(i * 3 + r * 2) % 8], (i + r * 2) % 4
            if k == 0:
                for q in range(5):
                    s.dreh([(.045, 0), (.105, .055), (.110, .056), (.10, .05), (.04, .008)], x, y - .16 + q * .022, z, c, 22, .15)
            elif k == 1:
                s.dreh([(a * 1.1, h * .8) for a, h in VASE], x, y - .16, z, c, 20, .15)
            elif k == 2:
                for u in (-.06, .06):
                    for v in (-.06, .05):
                        s.dreh([(.028, 0), (.042, .012), (.044, .085), (.038, .085), (.034, .02)], x + u, y - .16, z + v, f[(i + r + int(u > 0)) % 8], 14, .15)
            else:
                s.dreh([(.06, 0), (.13, .02), (.135, .024), (.12, .02), (.02, .008)], x, y - .15, z, c, 24, .15)
                s.dreh([(.05, 0), (.075, .06), (.05, .12), (.02, .125), (.02, .145)], x, y - .13, z, f[(i + 4) % 8], 18, .15)
            preis(s, x + .02, y - .16, z1 - .02, rnd, b=.08)


def t_gebaeck(s, rnd):
    f = ['#c98a3f', '#a85f2a', '#e3c07a', '#d8a45a', '#7c4a26', '#efe3c4']
    for r, (y, z0, z1) in enumerate(s.stufen(3, '#a8825a')):
        for i in range(7):
            x = -1.4 + i * .405
            s.kiste(x, y - .16, z0 + .02, x + .385, y - .135, z1 - .015, ['#d6d8d4', '#8a5a34', '#2a2420'][(i + r) % 3], .35)
            c, k = f[(i * 2 + r) % 6], (i + r) % 3
            for u in range(4):
                for v in range(2):
                    X_, Z_ = x + .055 + u * .092, z0 + .085 + v * .115
                    if k == 0:
                        s.dreh([(.040, 0), (.046, .012), (.038, .032), (.0, .042)], X_, y - .135, Z_, c, 14, .45)
                    elif k == 1:
                        s.kiste(X_ - .038, y - .135, Z_ - .045, X_ + .038, y - .095, Z_ + .045, c, .5); s.kiste(X_ - .038, y - .095, Z_ - .045, X_ + .038, y - .088, Z_ + .045, f[(i + 3) % 6], .3)
                    else:
                        s.dreh([(.018, 0), (.040, .006), (.040, .022), (.016, .026)], X_, y - .135, Z_, c, 16, .5)
            preis(s, x + .19, y - .135, z1 - .03, rnd, '#fffbe8')


def t_papier(s, rnd):
    rot = ['#c4201c', '#d8322a', '#b01a1a', '#e0a82a', '#d8608a', '#e8641e']
    for r, (y, z0, z1) in enumerate(s.stufen(3, '#5a2a1c')):
        x, i = -1.4, 0
        while x < 1.35:
            b, c = rnd.uniform(.15, .27), rot[(i * 2 + r) % 6]
            if i % 3 == 1:
                laterne(s, x + b / 2, y - .13, (z0 + z1) / 2, min(.10, b * .45), c, hoch=.95)
            else:
                h = rnd.uniform(.10, .19)
                s.kiste(x, y - .16, z0 + .03, x + b - .012, y - .16 + h, z1 - .02, c, .35); s.kiste(x + b * .2, y - .16 + h * .25, z1 - .02, x + b * .7, y - .16 + h * .75, z1 - .015, '#e6b83a', .3)
                s.kiste(x + b * .15, y - .16 + h, z0 + .06, x + b * .8, y - .158 + h, z1 - .06, '#e6b83a', .3)
            x += b; i += 1


TISCHE = {'obst': (t_obst, -.15), 'gemuese': (t_gemuese, -.2), 'fisch': (t_fisch, -.6), 'tueten': (t_tueten, -.4), 'trocken': (t_trocken, -.15), 'schuhe': (t_schuhe, -.1), 'stoffe': (t_stoffe, -.15),
          'plastik': (t_plastik, -.4), 'eisen': (t_eisen, .25), 'keramik': (t_keramik, -.25), 'gebaeck': (t_gebaeck, -.1), 'papier': (t_papier, -.15)}


def male_tische(lib, ordner, arten):
    os.makedirs(ordner, exist_ok=True)
    aus = {}
    for a in arten:
        aus[a] = p = os.path.join(ordner, 'tisch_' + a + '.png')
        if not os.path.exists(p):
            bau, bel = TISCHE[a]
            s = Tisch(lib); bau(s, random.Random(11)); s.fertig(p, bel); print('Tisch', a, flush=True)
    return aus


if __name__ == '__main__':          # nur die Bilder: blender -b --factory-startup -P ladenzeile_stuben.py -- <Sammlung> <Ordner> [arten]
    import sys
    a = sys.argv[sys.argv.index('--') + 1:]
    w = a[2].split(',') if len(a) > 2 else None
    OA.male(a[0], a[1], [k for k in ('obst', 'eisen', 'stoff', 'gebaeck', 'kiosk', 'lokal', 'cafe', 'apotheke', 'kunst', 'tee', 'blumen', *NEU) if not w or k in w])
    male_tische(a[0], a[1], [k for k in TISCHE if not w or 't_' + k in w])
