# Kleinbauten der 3D-Welt: Hütte, Schuppen, Garage, Unterstand, Pavillon, Marktstand, Kiosk, Toilette, Trafo, Wartehaus, Scheune, Kapelle.
#   blender -b --factory-startup --threads 3 -P scripts/blender/klein.py -- [atlas] [teile]
# Schreibt public/models/klein: klein.json, klein.bin (Formen in drei Stufen) und klein_c/n(_k).webp (ein Atlas mit 24 Stoffen für alle Teile und alle Gegenden).
# Die Formen sind keine festen Netze: Jede Ecke ist eine Summe aus halber Länge X, halber Tiefe Y, Wandhöhe H, Dachanstieg YS (= Y mal Neigung S) und festen Metern.
# So passt src/welt/worldklein.ts jedes Teil auf seinen Umriss, ohne dass Türen, Pfosten oder Bänke gezerrt werden. Schatten in den Ecken (AO) rechnet dieses Skript je Ecke.
# Fotos: gemeinsame Kacheln der App, alle CC0 (Quellen in public/models/klein/quellen.txt)
import bpy, sys, os, json, math, random
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
APP = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); M = APP + '/public/models/'; AUS = M + 'klein/'; os.makedirs(AUS, exist_ok=True)
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; ALLES = not args

# ---------- Atlas ----------
# Name, Breite einer Wiederholung in Metern, Datei (ohne _c/_n), Quelle
ZELLEN = [('bretter', 2.0, 'bau/alpen_holz', 'weathered_planks, Poly Haven'), ('stuelp', 2.2, 'bau/osteuropa_k_bretter', 'WoodSiding, ambientCG'), ('block', 2.2, 'bau/alpen_block', 'WoodSiding011, ambientCG'), ('holz', 1.2, 'mark/kachel/Wood051', 'Wood051, ambientCG'),
  ('bruch', 2.5, 'mark/kachel/castle_wall_slates', 'castle_wall_slates, Poly Haven'), ('quader', 2.2, 'mark/kachel/sandstone_blocks_05', 'sandstone_blocks_05, Poly Haven'), ('feld', 2.2, 'mark/kachel/coral_stone_wall', 'coral_stone_wall, Poly Haven'), ('putz', 2.4, 'mark/kachel/plastered_wall', 'plastered_wall, Poly Haven'),
  ('adobe', 2.4, 'bau/anden_k_lehm', 'wie Bausatz anden, CC0'), ('schindel', 2.4, 'mark/kachel/roof_slates_02', 'roof_slates_02, Poly Haven'), ('biber', 1.8, 'mark/kachel/clay_roof_tiles_03', 'clay_roof_tiles_03, Poly Haven'), ('hohl', 2.6, 'mark/kachel/clay_roof_tiles', 'clay_roof_tiles, Poly Haven'),
  ('stroh', 2.2, 'bau/anden_k_stroh', 'reed_roof_04, Poly Haven'), ('welle', 2.0, 'bau/gewerbe_k_welle', 'wie Bausatz gewerbe, CC0'), ('pappe', 2.4, 'bau/osteuropa_k_pappe', 'wie Bausatz osteuropa, CC0'), ('matte', 1.8, 'bau/tropen_k_matte', 'wie Bausatz tropen, CC0'),
  ('kawara', 1.25, 'mark/kachel/asien_hongawara', 'eigene Zeichnung'), ('schiefer', 2.2, 'mark/kachel/grey_roof_tiles_02', 'grey_roof_tiles_02, Poly Haven'), ('tor', 0, '', 'gerechnet'), ('tuch', 1.4, '', 'gerechnet'),
  ('glas', 0, '', 'gerechnet'), ('beton', 3.0, 'mark/kachel/Concrete034', 'Concrete034, ambientCG'), ('glatt', 1.0, '', 'gerechnet'), ('bambus', .5, '', 'gerechnet')]
SP, ZE, RA = 4, 512, 32; IN = ZE - 2 * RA; MITTE = .35
lin = lambda v: np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4); srgb = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.clip(v, 1e-6, None) ** (1 / 2.4) - .055)

def lies(pfad):
    im = bpy.data.images.load(pfad); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[:, :, :3]
def klein(a, n):
    h, w = a.shape[:2]; ys = np.linspace(0, h, n + 1); xs = np.linspace(0, w, n + 1); c = np.cumsum(np.cumsum(np.pad(a.astype(np.float64), ((1, 0), (1, 0), (0, 0))), 0), 1)
    def an(y, x): # Summe bis zu gebrochenen Grenzen
        y0 = np.minimum(y.astype(int), h - 1); x0 = np.minimum(x.astype(int), w - 1); fy = (y - y0)[:, None, None]; fx = (x - x0)[None, :, None]; return (c[y0][:, x0] * (1 - fy) + c[y0 + 1][:, x0] * fy) * (1 - fx) + (c[y0][:, x0 + 1] * (1 - fy) + c[y0 + 1][:, x0 + 1] * fy) * fx
    s = an(ys, xs); return (s[1:, 1:] - s[:-1, 1:] - s[1:, :-1] + s[:-1, :-1]) / ((h / n) * (w / n))
def weich(a, sig):
    h, w = a.shape[:2]; f = np.exp(-2 * (math.pi * sig) ** 2 * (np.fft.fftfreq(h)[:, None] ** 2 + np.fft.fftfreq(w)[None, :] ** 2)); return np.stack([np.fft.ifft2(np.fft.fft2(a[:, :, k]) * f).real for k in range(a.shape[2])], 2)
def relief(h, st): # Höhenbild (Meter-frei) in Normalen; Zeile 0 ist unten
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * st; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * st; n = np.stack([-gx, -gy, np.ones_like(h)], 2); return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5
def rausch(n, sig, seed): r = np.random.default_rng(seed).standard_normal((n, n, 1)); r = weich(r, sig)[:, :, 0]; return r / r.std()

def gerechnet(name):
    n = IN; v, u = np.mgrid[0:n, 0:n] / n; g = np.ones((n, n, 3))
    if name == 'glatt': f = 1 + .035 * rausch(n, 14, 1) + .02 * rausch(n, 2, 2); return g * f[:, :, None] * MITTE, relief(rausch(n, 3, 3), .02)
    if name == 'tor': # Schwingtor: senkrechte Sicken, Rahmen, waagrechte Teilung, unten Schmutz
        k = .5 + .5 * np.cos(u * math.pi * 2 * 22); rand = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); r = np.clip((rand - .02) / .006, 0, 1); h = k * r * .5 + (1 - r); f = (.8 + .22 * k * r + .2 * (1 - r)) * np.where(np.abs(v - .5) < .006, .55, 1) * np.where((rand < .024) & (rand > .018), .55, 1) * (1 - .3 * np.exp(-v * 14) * (1 + .4 * rausch(n, 9, 4))) * (1 + .02 * rausch(n, 20, 5)); return g * f[:, :, None] * MITTE, relief(h, 1.5)
    if name == 'tuch': # gewebte Bahn mit Streifen, wie Beduinenzelte und Marktplanen
        w = .5 + .25 * np.sin(u * math.pi * 2 * 110) + .25 * np.sin(v * math.pi * 2 * 110); s = np.sin(u * math.pi * 2 * 3); st = np.where(np.abs((u * 3) % 1 - .5) < .13, .45, np.where(np.abs((u * 3) % 1 - .16) < .025, .6, 1.12)); f = (.86 + .28 * w) * st * (1 + .06 * rausch(n, 26, 6)); return g * f[:, :, None] * MITTE, relief(w + .8 * rausch(n, 30, 7), .35)
    if name == 'bambus': # Stangen
        k = 10; x = (u * k) % 1; rohr = np.sqrt(np.clip(1 - (2 * x - 1) ** 2, 0, 1)); nr = np.floor(u * k); ph = (nr * .37) % 1; kn = np.abs(((v * 2 + ph) % 1) - .5); f = (.35 + .75 * rohr) * np.where(kn < .012, .6, 1) * (1 + .12 * np.sin(nr * 7.3)) * (1 + .05 * rausch(n, 5, 8)); return g * f[:, :, None] * MITTE, relief(rohr + .15 * (kn < .02), 3)
    if name == 'glas': # dunkler Raum mit halbem Vorhang, oben spiegelt der Himmel
        h = np.clip((v - .1) * 1.1, 0, 1)[:, :, None]; c = np.array([.035, .038, .04]) + h ** 1.5 * np.array([.12, .16, .2]) + .02 * np.clip(rausch(n, 40, 9), 0, 2)[:, :, None]; falte = .75 + .25 * np.sin(u * 70 + 2 * np.sin(u * 9)); vor = np.clip((np.abs(u - .5) - (.2 + .16 * v)) / .02, 0, 1)[:, :, None] * .62; return c * (1 - vor) + vor * (falte[:, :, None] * np.array([.42, .4, .35])), np.dstack([g[:, :, 0] * .5, g[:, :, 0] * .5, g[:, :, 0]])

def atlas():
    zl = math.ceil(len(ZELLEN) / SP); C = np.zeros((zl * ZE, SP * ZE, 3)); N = np.zeros_like(C)
    for i, (name, br, datei, _) in enumerate(ZELLEN):
        if datei:
            c = lin(klein(lies(M + datei + '_c.webp'), IN)); g = weich(c, IN / 7); mi = c.mean((0, 1)); c = c / (mi * (g / mi) ** .7); c = c / c.mean((0, 1)) * MITTE; c = MITTE + (c - MITTE) * (.45 if name == 'pappe' else 1); f = M + datei + '_n.webp'; n = klein(lies(f), IN) if os.path.exists(f) else relief(c.mean(2), 2)
            if not os.path.exists(f): print('ohne Relief:', name)
        else: c, n = gerechnet(name)
        r, q = divmod(i, SP); y0 = (zl - 1 - r) * ZE # Bildzeile 0 ist unten, Zelle 0 liegt oben links
        for Z, a in ((C, c), (N, n)): Z[y0:y0 + ZE, q * ZE:(q + 1) * ZE] = np.pad(a, ((RA, RA), (RA, RA), (0, 0)), 'wrap')
        print(name, 'heller als 1:', round(float((c > 1).mean()) * 100, 2), '%')
    for a, art, q in ((srgb(np.clip(C, 0, 1)), 'c', 82), (np.clip(N, 0, 1), 'n', 80)):
        for k, t in (('', 1), ('_k', 2)):
            b = a if t == 1 else a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, 3).mean((1, 3)); h, w = b.shape[:2]; im = bpy.data.images.new('a', w, h, alpha=False); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.dstack([b, np.ones((h, w))]).astype(np.float32).ravel()); im.filepath_raw = AUS + f'klein_{art}{k}.webp'; im.file_format = 'WEBP'; im.save(quality=q); print(im.filepath_raw, os.path.getsize(im.filepath_raw) // 1024, 'KB')
    open(AUS + 'quellen.txt', 'w', encoding='utf8').write('Stoffe im Atlas klein_c/klein_n, alle CC0 1.0 (Poly Haven, ambientCG) oder selbst gerechnet:\n' + '\n'.join(f'{n}: {q}' for n, _, _, q in ZELLEN) + '\n')

# ---------- Formen ----------
# Rechenform je Achse: [X, Y, H, YS, S, 1]
def E(i): a = np.zeros(6); a[i] = 1; return a
X, Y, H, YS, S, m = [E(i) for i in range(6)]; FUSS = -30 * m
SLOTS = ['wand', 'giebel', 'sockel', 'dach', 'holz', 'tuer', 'lack', 'glas', 'boden', 'metall', 'tuch', 'dunkel', 'tor', 'unter', 'schild', 'kreuz', 'b1', 'b2', 'b3', 'b4', 'b5']
LAENGS, PASST = 32, 64 # Merker: Maserung läuft von Ecke 0 nach 1; Bild genau einpassen

class Bau:
    def __init__(s, l, nenn): s.l = l; s.f = []; Xn, Yn, Hn, Sn = nenn; s.w = np.array([Xn, Yn, Hn, Yn * Sn, Sn, 1.0])
    def zahl(s, a): return float(a @ s.w)
    def punkt(s, p): return Vector([s.zahl(np.where(np.abs(a + 30 * m) < 1e-6, 0, a) if np.allclose(a, FUSS) else a) if not np.allclose(a, FUSS) else -.4 for a in p])
    def face(s, pts, slot, merk=0): s.f.append(([tuple(np.array(c, float) for c in p) for p in pts], SLOTS.index(slot) | merk))
    def quader(s, a, b, slot, ohne='', merk=0, slots={}):
        (x0, y0, z0), (x1, y1, z1) = a, b; P = lambda i, j, k: ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k])
        for n, q in (('v', [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)]), ('h', [(1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)]), ('r', [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]), ('l', [(0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)]), ('o', [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]), ('u', [(0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0)])):
            if n in ohne: continue
            p = [P(*t) for t in q]
            if merk & LAENGS: # Maserung entlang der längsten Seite
                L = [(s.punkt(p[(i + 1) % 4]) - s.punkt(p[i])).length for i in (0, 1)]
                if L[1] > L[0]: p = p[1:] + p[:1]
            s.face(p, slots.get(n, slot), merk)
    def pfosten(s, x, y, d, z1, z0=FUSS, slot='holz', ohne='u'): s.quader((x - d / 2 * m, y - d / 2 * m, z0), (x + d / 2 * m, y + d / 2 * m, z1), slot, ohne + ('o' if s.l else ''), LAENGS)
    def balken(s, p, q, w, h, slot='holz', ohne='', n=4):
        a, b = s.punkt(p), s.punkt(q); d = (b - a).normalized(); up = Vector((0, 0, 1)) if abs(d.z) < .95 else Vector((0, 1, 0)); r = d.cross(up).normalized(); o = r.cross(d)
        if n == 4: E4 = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        else: E4 = [(math.cos(t) * w / 2, math.sin(t) * w / 2) for t in [2 * math.pi * k / n for k in range(n)]]
        V = [[tuple(c + (r[i] * u + o[i] * v) * m for i, c in enumerate(P)) for u, v in E4] for P in (p, q)]
        for k in range(len(E4)):
            j = (k + 1) % len(E4); s.face([V[0][k], V[1][k], V[1][j], V[0][j]], slot, LAENGS)
        if n == 4:
            if 'a' not in ohne: s.face(V[0], slot, LAENGS)
            if 'e' not in ohne: s.face(V[1][::-1], slot, LAENGS)
    # Wand in einer Ebene: seite -y, +y, -x, +x; u läuft entlang x bzw. y. loecher: (u0, u1, z0, z1, Tiefe)
    def wand(s, seite, u0, u1, z0, z1, loecher=(), slot='wand', vor=0.0, linien=(), laib=None):
        e = {'-y': -Y, '+y': Y, '-x': -X, '+x': X}[seite]; vz = -1 if seite[0] == '-' else 1; quer = seite[1] == 'x'
        def P(u, z, t=0.0): c = e + (vor - t) * vz * m; return (c, u, z) if quer else (u, c, z)
        dreh = (seite in ('+y', '-x')); us = [u0, u1]; zs = [z0, z1] + [z for z in linien if s.zahl(z0 if not np.allclose(z0, FUSS) else 0 * m) + .02 < s.zahl(z) < s.zahl(z1) - .02]
        for (a, b, c, d, t) in loecher: us += [a, b]; zs += [z for z in (c, d) if s.zahl(z1) - .01 > s.zahl(z) > (-.2 if np.allclose(z0, FUSS) else s.zahl(z0) + .01)]
        nz = lambda z: -.4 if np.allclose(z, FUSS) else s.zahl(z)
        def eindeutig(l, k): l = sorted(l, key=k); r = [l[0]]; [r.append(q) for q in l[1:] if k(q) - k(r[-1]) > .004]; return r
        us = eindeutig(us, s.zahl); zs = eindeutig(zs, nz)
        def quad(ua, ub, za, zb, ta=0.0): p = [P(ua, za, ta), P(ub, za, ta), P(ub, zb, ta), P(ua, zb, ta)]; return [p[1], p[0], p[3], p[2]] if dreh else p
        for i in range(len(us) - 1):
            for j in range(len(zs) - 1):
                um, zm = (s.zahl(us[i]) + s.zahl(us[i + 1])) / 2, (nz(zs[j]) + nz(zs[j + 1])) / 2
                if any(s.zahl(a) < um < s.zahl(b) and s.zahl(c) < zm < s.zahl(d) for (a, b, c, d, t) in loecher): continue
                s.face(quad(us[i], us[i + 1], zs[j], zs[j + 1]), slot)
        if s.l == 0 or laib: # Laibungen
            for (a, b, c, d, t) in loecher:
                d2 = d if s.zahl(d) < s.zahl(z1) else z1; c2 = c if s.zahl(c) > nz(z0) else z0
                if s.zahl(d2) <= nz(c2): continue
                for (ua, ub) in ((a, a), (b, b)):
                    q = [P(ua, c2, 0), P(ua, c2, t), P(ua, d2, t), P(ua, d2, 0)]; links = (ua is a) != dreh; s.face(q if links else [q[1], q[0], q[3], q[2]], laib or slot)
                if d2 is d: q = [P(a, d, t), P(b, d, t), P(b, d, 0), P(a, d, 0)]; s.face(q if dreh else [q[1], q[0], q[3], q[2]], laib or slot)
                if c2 is c and s.zahl(c) > .1: q = [P(a, c, 0), P(b, c, 0), P(b, c, t), P(a, c, t)]; s.face([q[1], q[0], q[3], q[2]] if dreh else q, laib or slot)
        return P, quad
    # Vier Wände mit Giebeln. offen: Löcher je Seite; hs: Sockelhöhe
    def kasten(s, offen={}, hs=.45, giebel=True, pult=False, sockel='sockel', slot='wand', vor=.05):
        L = lambda k: offen.get(k, []) if s.l < 2 else []; li = [.75 * m, H - .3 * m] if s.l == 0 else []
        for k in ('-y', '+y', '-x', '+x'):
            u = X if k[1] == 'y' else Y; ob = H + 2 * YS if pult and k == '-y' else H
            s.wand(k, -u, u, (hs * m if hs and s.l < 2 else FUSS), ob, L(k), slot, linien=li)
            if hs and s.l < 2:
                s.wand(k, -u - vor * m, u + vor * m, FUSS, hs * m, L(k), sockel, vor=vor)
                if s.l == 0: # Absatz oben auf dem Sockel, an Öffnungen unterbrochen
                    gr = sorted([s.zahl(q) for q in ()]); st = [(-u - vor * m, u + vor * m)]
                    for (a, b, c, d, t) in L(k):
                        if s.zahl(c) < hs - .01: st = [w for (p, q) in st for w in (((p, a), (b, q)) if s.zahl(p) < s.zahl(a) and s.zahl(b) < s.zahl(q) else ((p, q),))]
                    e = {'-y': -Y, '+y': Y, '-x': -X, '+x': X}[k]; vz = -1 if k[0] == '-' else 1
                    for (p, q) in st:
                        P = lambda u_, t: ((e + t * vz * m, u_, hs * m) if k[1] == 'x' else (u_, e + t * vz * m, hs * m)); f = [P(p, vor), P(q, vor), P(q, 0), P(p, 0)]; s.face(f[::-1] if k in ('+y', '-x') else f, sockel)
            if k[1] == 'x' and pult: p = [(X * (1 if k[0] == '+' else -1), -Y, H), (X * (1 if k[0] == '+' else -1), Y, H), (X * (1 if k[0] == '+' else -1), -Y, H + 2 * YS)]; s.face(p if k[0] == '+' else [p[1], p[0], p[2]], 'giebel')
            elif k[1] == 'x' and giebel:
                e = X * (1 if k[0] == '+' else -1); o = 0 * m; t1, t2 = [(e, -Y, H), (e, o, H), (e, o, H + YS)], [(e, o, H), (e, Y, H), (e, o, H + YS)]
                for t in (t1, t2): s.face(t if k[0] == '+' else [t[1], t[0], t[2]], 'giebel')
    def sattel(s, ue=.4, uo=.35, d=.09, sparren=5, ort=.16, kappe=.24):
        x0, x1 = -X - uo * m, X + uo * m; o = 0 * m; fz = H - ue * S; kz = H + YS; D = d * m
        for v in (-1, 1):
            ye = (Y + ue * m) * v; p = lambda x, y, z: (x, y, z); a, b = (x0, x1) if v < 0 else (x1, x0); my = (Y * .5 + ue / 2 * m) * v; mz = H + .5 * YS - ue / 2 * S
            if s.l == 0: s.face([p(a, ye, fz + D), p(b, ye, fz + D), p(b, my, mz + D), p(a, my, mz + D)], 'dach'); s.face([p(a, my, mz + D), p(b, my, mz + D), p(b, o, kz + D), p(a, o, kz + D)], 'dach')
            else: s.face([p(a, ye, fz + D), p(b, ye, fz + D), p(b, o, kz + D), p(a, o, kz + D)], 'dach')
            s.face([p(a, ye, fz), p(b, ye, fz), p(b, ye, fz + D), p(a, ye, fz + D)], 'dach')
            if s.l < 2: s.face([p(b, ye, fz), p(a, ye, fz), p(a, o, kz), p(b, o, kz)], 'unter')
            for e in (-1, 1): # Ortgang
                x = (X + uo * m) * e; i = s.l < 2 and ort; t = [(x, ye, fz - (ort - d) * m if i else fz), (x, o, kz - (ort - d) * m if i else kz), (x, o, kz + D), (x, ye, fz + D)]; s.face(t if v * e < 0 else [t[1], t[0], t[3], t[2]], 'holz' if ort else 'dach', LAENGS if ort else 0)
                if i and s.l == 0: xi = x - .035 * e * m; t = [(xi, ye, fz - (ort - d) * m), (xi, o, kz - (ort - d) * m), (xi, o, kz), (xi, ye, fz)]; s.face(t if v * e > 0 else [t[1], t[0], t[3], t[2]], 'holz', LAENGS)
            if s.l == 0:
                for k in range(sparren): x = X * (-1 + 2 * k / max(1, sparren - 1)) * .94; s.balken((x, (Y + (ue - .03) * m) * v, fz + .03 * S - .06 * m - .045 * S), (x, (Y - .12 * m) * v, H + .12 * S - .06 * m - .045 * S), .08, .11, ohne='e')
        if s.l < 2 and kappe:
            for v in (-1, 1): a, b = (x0, x1) if v < 0 else (x1, x0); s.face([(a, kappe / 2 * v * m, kz + D - kappe / 2 * S + .025 * m), (b, kappe / 2 * v * m, kz + D - kappe / 2 * S + .025 * m), (b, o, kz + D + .035 * m), (a, o, kz + D + .035 * m)], 'dach' if not ort else 'holz', LAENGS)
    def pult(s, ue=.3, uo=.25, d=.08, vorn=.4): # hoch an der Vorderseite
        x0, x1 = -X - uo * m, X + uo * m; D = d * m; yv, yh = -Y - vorn * m, Y + ue * m; zv, zh = H + 2 * YS + vorn * S, H - ue * S
        s.face([(x0, yv, zv + D), (x1, yv, zv + D), (x1, yh, zh + D), (x0, yh, zh + D)], 'dach')
        if s.l < 2: s.face([(x0, yh, zh), (x1, yh, zh), (x1, yv, zv), (x0, yv, zv)], 'unter')
        t = .08 * m if s.l < 2 else 0 * m
        s.face([(x0, yv, zv - t), (x1, yv, zv - t), (x1, yv, zv + D), (x0, yv, zv + D)], 'holz', LAENGS); s.face([(x1, yh, zh - t), (x0, yh, zh - t), (x0, yh, zh + D), (x1, yh, zh + D)], 'holz', LAENGS)
        s.face([(x1, yv, zv - t), (x1, yh, zh - t), (x1, yh, zh + D), (x1, yv, zv + D)], 'holz', LAENGS); s.face([(x0, yh, zh - t), (x0, yv, zv - t), (x0, yv, zv + D), (x0, yh, zh + D)], 'holz', LAENGS)
        if s.l == 0:
            for k in range(4): x = X * (-1 + 2 * k / 3) * .92; s.balken((x, yv + .03 * m, zv - .05 * m), (x, yh - .03 * m, zh - .05 * m), .07, .1)
    def walm(s, ue=.6, d=.09, grate=True):
        o = 0 * m; u = ue * m; fz = H - ue * S; kz = H + YS; D = d * m; A, B_, C, F = [(X * i + u * i, Y * j + u * j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; r0, r1 = (-X + Y, o), (X - Y, o)
        seiten = [(A, B_, r1, r0), (B_, C, r1), (C, F, r0, r1), (F, A, r0)]
        for q in seiten:
            s.face([(*q[0], fz + D), (*q[1], fz + D)] + [(*p, kz + D) for p in q[2:]], 'dach'); s.face([(*q[0], fz - .04 * m), (*q[1], fz - .04 * m), (*q[1], fz + D), (*q[0], fz + D)], 'holz', LAENGS)
            if s.l < 2: s.face(([(*q[1], fz), (*q[0], fz)] + [(*p, kz) for p in q[2:][::-1]]), 'unter')
        if grate and s.l == 0:
            for c, r in ((A, r0), (B_, r1), (C, r1), (F, r0)): s.balken((*c, fz + D + .02 * m), (*r, kz + D + .03 * m), .16, .07, 'dach', ohne='e')
            s.balken((r0[0] - .1 * m, o, kz + D + .06 * m), (r1[0] + .1 * m, o, kz + D + .06 * m), .2, .16, 'dach')
    # Tür: Rahmen, Blatt, Querbretter mit Bändern, Griff. u Mitte, w Breite
    def tuer(s, seite, u, w, h, t=.14, flg=1, slot='tuer', rahmen='holz', baender=True):
        e = {'-y': -Y, '+x': X, '-x': -X, '+y': Y}[seite]; vz = -1 if seite[0] == '-' else 1; quer = seite[1] == 'x'
        def K(ua, ub, za, zb, ta, tb, sl, merk=0, ohne=''): # Quader vor der Wandfläche, t nach außen
            c0, c1 = sorted((ta * vz, tb * vz)); hint = {'-y': 'h', '+y': 'v', '-x': 'r', '+x': 'l'}[seite]
            if quer: s.quader((e + c0 * m, ua, za * m), (e + c1 * m, ub, zb * m), sl, ohne + hint, merk)
            else: s.quader((ua, e + c0 * m, za * m), (ub, e + c1 * m, zb * m), sl, ohne + hint, merk)
        a, b = u - w / 2, u + w / 2
        K(a, b, .02, h, -t - .03, -t + .02, slot, 0 if slot == 'tuer' else 0, 'lruo' if not quer else 'vhuo')
        if s.l: return
        r = .07 * m
        for (p, q) in ((a - r, a + .02 * m), (b - .02 * m, b + r)): K(p, q, 0, h + .07, -t, .025, rahmen, LAENGS, 'u')
        K(a, b, h - .02, h + .07, -t, .025, rahmen, LAENGS)
        for f in range(flg):
            p, q = a + (b - a) * (f / flg) + .03 * m, a + (b - a) * ((f + 1) / flg) - .03 * m
            if baender:
                for z in (.3, h - .35): K(p, q, z, z + .1, -t + .02, -t + .045, rahmen, LAENGS)
            K(q - .1 * m if f == 0 else p + .06 * m, q - .06 * m if f == 0 else p + .1 * m, 1.0, 1.14, -t + .02, -t + .07, 'metall')
        K(a - .12 * m, b + .12 * m, -.35, .02, -.1, .28, 'boden')
    def fenster(s, seite, u, w, z0, z1, t=.12, laeden=True, kreuz=True):
        e = {'-y': -Y, '+x': X, '-x': -X, '+y': Y}[seite]; vz = -1 if seite[0] == '-' else 1; quer = seite[1] == 'x'; hint = {'-y': 'h', '+y': 'v', '-x': 'r', '+x': 'l'}[seite]
        def K(ua, ub, za, zb, ta, tb, sl, merk=0, ohne=''):
            c0, c1 = sorted((ta * vz, tb * vz)); A = (e + c0 * m, ua, za * m) if quer else (ua, e + c0 * m, za * m); C = (e + c1 * m, ub, zb * m) if quer else (ub, e + c1 * m, zb * m); s.quader(A, C, sl, ohne + hint, merk)
        a, b = u - w / 2, u + w / 2; c = e - (t) * vz * m; p = [(c, a, z0 * m), (c, b, z0 * m), (c, b, z1 * m), (c, a, z1 * m)] if quer else [(a, c, z0 * m), (b, c, z0 * m), (b, c, z1 * m), (a, c, z1 * m)]; s.face([p[1], p[0], p[3], p[2]] if seite in ('+y', '-x') else p, 'glas', PASST)
        if s.l: return
        r = .055 * m; L = LAENGS
        K(a, a + r, z0, z1, -t, -t + .05, 'lack', L); K(b - r, b, z0, z1, -t, -t + .05, 'lack', L); K(a, b, z0, z0 + .055, -t, -t + .05, 'lack', L); K(a, b, z1 - .055, z1, -t, -t + .05, 'lack', L)
        if kreuz: K(u - .02 * m, u + .02 * m, z0, z1, -t, -t + .035, 'lack', L); K(a, b, (z0 + z1) / 2 - .015, (z0 + z1) / 2 + .015, -t, -t + .035, 'lack', L)
        K(a - .06 * m, b + .06 * m, z0 - .05, z0, -t, .06, 'holz', L)
        if laeden:
            for (p, q) in ((a - w * .52, a - .02 * m), (b + .02 * m, b + w * .52)):
                K(p, q, z0 - .02, z1 + .02, .01, .045, 'tor' if False else 'lack')
                for z in (z0 + .1, z1 - .18): K(p + .02 * m, q - .02 * m, z, z + .07, .045, .06, 'lack', L)
    def bank(s, x0, x1, y0, y1, z=.45, slot='holz', beine=2, lehne=None):
        s.quader((x0, y0, (z - .06) * m), (x1, y1, z * m), slot, '', LAENGS)
        if s.l == 0:
            for k in range(beine): x = x0 + .15 * m + (x1 - x0 - .3 * m) * (k / max(1, beine - 1)); s.quader((x - .05 * m, y0 + .04 * m, -.2 * m), (x + .05 * m, y1 - .04 * m, (z - .06) * m), slot, 'uo', LAENGS)
    def platte(s, ueber=.25, z=.06, slot='boden'): s.quader((-X - ueber * m, -Y - ueber * m, FUSS), (X + ueber * m, Y + ueber * m, z * m), 'sockel', 'u', 0, {'o': slot})

o0 = 0 * m
def loch(u, w, z0, z1, t=.14): return (u - w / 2, u + w / 2, z0 * m, z1 * m, t)

def huette(b):
    tu, fe = -.42 * X, .42 * X; b.kasten({'-y': [loch(tu, .92 * m, -.1, 1.98), loch(fe, .86 * m, 1.0, 1.75, .12)], '+x': [loch(o0, .7 * m, 1.05, 1.7, .12)], '-x': [loch(o0, .7 * m, 1.05, 1.7, .12)]}, hs=.5)
    b.sattel(ue=.55, uo=.5, d=.12, sparren=6)
    if b.l < 2:
        b.tuer('-y', tu, .92 * m, 1.98); b.fenster('-y', fe, .86 * m, 1.0, 1.75); b.fenster('+x', o0, .7 * m, 1.05, 1.7, laeden=False); b.fenster('-x', o0, .7 * m, 1.05, 1.7, laeden=False)
        kx, ky = .5 * X, .45 * Y; b.quader((kx - .22 * m, ky - .22 * m, H + .2 * YS), (kx + .22 * m, ky + .22 * m, H + YS + .55 * m), 'sockel', 'u'); b.quader((kx - .28 * m, ky - .28 * m, H + YS + .55 * m), (kx + .28 * m, ky + .28 * m, H + YS + .62 * m), 'boden')
        b.bank(fe - .75 * m, fe + .75 * m, -Y - .5 * m, -Y - .14 * m)
    if b.l == 0:
        for k in (-1, 1):
            for j in (-1, 1): b.quader(((X + .015 * m) * k - (.1 * m if k > 0 else o0), (Y + .015 * m) * j - (.1 * m if j > 0 else o0), .5 * m), ((X + .015 * m) * k + (o0 if k > 0 else .1 * m), (Y + .015 * m) * j + (o0 if j > 0 else .1 * m), H), 'holz', 'uo', LAENGS)

def schuppen(b):
    tu = -.2 * X; w = .55 * X + .35 * m; b.kasten({'-y': [loch(tu, w, -.1, 1.9, .06)], '+x': [loch(o0, .5 * m, 1.35, 1.75, .1)]}, hs=.16, giebel=False, pult=True, sockel='boden', vor=.03); b.pult()
    if b.l < 2: b.tuer('-y', tu, w, 1.9, t=.05, flg=2); b.fenster('+x', o0, .5 * m, 1.35, 1.75, t=.08, laeden=False, kreuz=False)
    if b.l == 0:
        for k in (-1, 1):
            for j in (-1, 1): b.quader(((X + .02 * m) * k - (.09 * m if k > 0 else o0), (Y + .02 * m) * j - (.09 * m if j > 0 else o0), .16 * m), ((X + .02 * m) * k + (o0 if k > 0 else .09 * m), (Y + .02 * m) * j + (o0 if j > 0 else .09 * m), H + (2 * YS if j < 0 else o0)), 'holz', 'uo', LAENGS)
        # Brennholz an der Seite: Reihen von Scheiten, Stirnseiten nach außen
        rnd = random.Random(4)
        for r in range(4):
            for k in range(7 - r % 2): y = -.62 * Y + (1.24 * Y) * ((k + .5 * (r % 2)) / 6.0); d = .115 + .03 * rnd.random(); b.balken((-X - .02 * m, y, (.09 + r * .125) * m), (-X - (.3 + .05 * rnd.random()) * m, y, (.09 + r * .125) * m), d * 1.15, 0, 'holz', n=5); 
        for r in range(4):
            for k in range(7 - r % 2):
                y = -.62 * Y + (1.24 * Y) * ((k + .5 * (r % 2)) / 6.0); q = [(-X - .33 * m, y + math.cos(t) * .062 * m, (.09 + r * .125 + math.sin(t) * .062) * m) for t in (.4, 1.97, 3.54, 5.11)]; b.face(q[::-1], 'schild')

def garage(b):
    a, c = -X + .3 * m, X - .3 * m; b.kasten({'-y': [(a, c, -.1 * m, 2.1 * m, .16)], '+y': [loch(o0, .7 * m, 1.45, 1.85, .1)]}, hs=.22, giebel=False, vor=.02)
    if b.l < 2: b.wand('-y', a, c, .0 * m, 2.1 * m, (), 'tor', vor=-.14); f = b.f.pop(); b.f.append((f[0], SLOTS.index('tor') | PASST)); b.fenster('+y', o0, .7 * m, 1.45, 1.85, t=.09, laeden=False, kreuz=False)
    if b.l == 0:
        for (p, q) in ((a - .05 * m, a + .03 * m), (c - .03 * m, c + .05 * m)): b.quader((p, -Y - .02 * m, o0), (q, -Y + .14 * m, 2.14 * m), 'lack', 'uh', LAENGS)
        b.quader((a, -Y - .02 * m, 2.06 * m), (c, -Y + .14 * m, 2.14 * m), 'lack', 'h', LAENGS); b.quader((-.09 * m, -Y + .08 * m, .85 * m), (.09 * m, -Y + .14 * m, .9 * m), 'metall', 'h'); b.quader((-.6 * m, -Y - .19 * m, 2.24 * m), (-.45 * m, -Y, 2.34 * m), 'metall', 'h')
        b.balken((X - .12 * m, Y + .06 * m, o0), (X - .12 * m, Y + .06 * m, H), .08, 0, 'metall', n=6)
    # Flachdach mit Blende, an den Seiten bündig: Reihen schließen aneinander
    b.quader((-X, -Y - .22 * m, H), (X, Y + .1 * m, H + .26 * m), 'metall', 'o' if b.l < 2 else 'u'); 
    if b.l < 2: b.quader((-X, -Y - .24 * m, H + .26 * m), (X, Y + .12 * m, H + .3 * m), 'metall', 'uo'); b.face([(-X, -Y - .24 * m, H + .3 * m), (X, -Y - .24 * m, H + .3 * m), (X, Y + .12 * m, H + .3 * m), (-X, Y + .12 * m, H + .3 * m)], 'dach')

def unterstand(b):
    b.platte(.15, .08); d = .15; b.sattel(ue=.5, uo=.45, d=.1, sparren=6)
    xs = (-X + .1 * m, X - .1 * m); ys = (-Y + .1 * m, Y - .1 * m)
    for x in xs:
        for y in ys: b.pfosten(x, y, d, H - .02 * m)
    if b.l < 2: b.pfosten(o0, ys[1], d, H - .02 * m)
    # Rückwand und halbe Seitenwände aus Brettern, mit Dicke
    zo = 1.75 if b.l < 2 else 1.8; b.quader((-X + .17 * m, Y - .14 * m, .1 * m), (X - .17 * m, Y - .09 * m, zo * m), 'wand', 'u' if b.l == 0 else 'uolr')
    for k in (-1, 1): p, q = sorted((k * (1), k * (1))); b.quader((X * k - (.13 * m if k > 0 else -.08 * m), -Y * .25, .1 * m), (X * k - (.08 * m if k > 0 else -.13 * m), Y - .17 * m, 1.05 * m), 'wand', 'u'); b.quader((X * k - (.15 * m if k > 0 else -.05 * m), -Y * .25 - .03 * m, 1.05 * m), (X * k - (.05 * m if k > 0 else -.15 * m), Y - .17 * m, 1.11 * m), 'holz', 'u', LAENGS) if b.l == 0 else None
    for y in ys: b.quader((-X - .3 * m, y - .08 * m, H - .17 * m), (X + .3 * m, y + .08 * m, H + .01 * m), 'holz', '', LAENGS) if b.l < 2 else None
    if b.l == 0:
        for x in xs: b.quader((x - .07 * m, -Y, H - .02 * m), (x + .07 * m, Y, H + .13 * m), 'holz', '', LAENGS); b.pfosten(x, o0, .12, H + YS - .1 * m, H + .1 * m)
        b.quader((-X - .35 * m, -.07 * m, H + YS - .2 * m), (X + .35 * m, .07 * m, H + YS - .04 * m), 'holz', '', LAENGS)
        for x, v in ((xs[0], 1), (xs[1], -1)):
            b.balken((x, ys[0], H - .75 * m), (x + .6 * v * m, ys[0], H - .15 * m), .09, .09); b.balken((x, ys[0], H - .75 * m), (x, ys[0] + .6 * m, H - .1 * m), .09, .09)
        # Tisch
        b.quader((-.75 * m, -.35 * Y - .32 * m, .7 * m), (.75 * m, -.35 * Y + .32 * m, .76 * m), 'holz', '', LAENGS)
        for x in (-.5, .5): b.quader((x * m - .06 * m, -.35 * Y - .22 * m, .06 * m), (x * m + .06 * m, -.35 * Y + .22 * m, .7 * m), 'holz', 'uo', LAENGS)
        b.quader((-.35 * m, Y - .165 * m, 1.05 * m), (.35 * m, Y - .14 * m, 1.55 * m), 'schild', 'h')
    b.bank(-X + .2 * m, X - .2 * m, Y - .62 * m, Y - .2 * m, .46, beine=3)

def pavillon(b):
    b.platte(.3, .14); b.walm(.75, .1); d = .16
    for i in (-1, 1):
        for j in (-1, 1): b.pfosten((X - .1 * m) * i, (Y - .1 * m) * j, d, H)
    if b.l < 2:
        for j in (-1, 1): b.quader((-X - .2 * m, (Y - .1 * m) * j - .07 * m, H - .2 * m), (X + .2 * m, (Y - .1 * m) * j + .07 * m, H), 'holz', '', LAENGS); b.quader(((X - .1 * m) * j - .07 * m, -Y - .2 * m, H - .2 * m), ((X - .1 * m) * j + .07 * m, Y + .2 * m, H), 'holz', '', LAENGS)
    if b.l == 0:
        for v in (-1, 1): # Sparren sieht man von unten
            for k in (-.7, -.24, .24, .7): e = (1 - abs(k)) * .93; b.balken((X * k, (Y + .7 * m) * v, H - .75 * S - .05 * m), (X * k, Y * (1 - e) * v, H + e * YS - .06 * S - .1 * m), .06, .08, ohne='e'); b.balken(((X + .7 * m) * v, Y * k, H - .75 * S - .05 * m), (X * v - Y * e * v, Y * k, H + e * YS - .06 * S - .1 * m), .06, .08, ohne='e')
        for i in (-1, 1):
            for j in (-1, 1): b.quader(((X - .1 * m) * i - .16 * m, (Y - .1 * m) * j - .16 * m, .13 * m), ((X - .1 * m) * i + .16 * m, (Y - .1 * m) * j + .16 * m, .3 * m), 'sockel', 'u')
        # Geländer hinten und seitlich
        for z in (.8, .62): b.quader((-X + .15 * m, Y - .13 * m, z * m), (X - .15 * m, Y - .07 * m, (z + .07) * m), 'holz', '', LAENGS)
    b.bank(-X + .2 * m, X - .2 * m, Y - .56 * m, Y - .18 * m, .45, beine=3)
    if b.l < 2:
        for k in (-1, 1): p, q = sorted((.18, .56)); a, c = ((X * k - q * k * m), (X * k - p * k * m)) if k > 0 else ((X * k + p * m), (X * k + q * m)); b.quader((a, -Y * .7, .39 * m), (c, Y - .6 * m, .45 * m), 'holz', '', LAENGS); [b.quader((a + .05 * m, y - .05 * m, .1 * m), (c - .05 * m, y + .05 * m, .39 * m), 'holz', 'uo') for y in (-Y * .5, Y * .45)] if b.l == 0 else None

def stand(b): # Bude aus Stein oder Lehm hinten, davor ein Sonnentuch auf Stangen
    yv = .05 * Y; h = H
    def mauer(x0, y0, x1, y1, z): b.quader((x0, y0, FUSS), (x1, y1, z), 'wand', 'u')
    mauer(-X, Y - .3 * m, X, Y, h); mauer(-X, yv, -X + .3 * m, Y - .3 * m, h); mauer(X - .3 * m, yv, X, Y - .3 * m, h)
    if b.l < 2: b.quader((-X - .05 * m, yv - .05 * m, h), (X + .05 * m, Y + .05 * m, h + .1 * m), 'dach', '', 0, {'v': 'holz', 'u': 'unter'})
    else: b.quader((-X, yv, h), (X, Y, h + .1 * m), 'dach', 'u')
    if b.l == 0:
        for k in range(7): x = X * (-1 + 2 * k / 6) * .9; b.balken((x, yv - .3 * m, h - .05 * m), (x, yv + .3 * m, h - .05 * m), .1, 0, n=5)
    # Tuch: Bahnen mit Durchhang, an drei Stangen
    n, q = (6, 3) if b.l == 0 else (2, 2) if b.l == 1 else (1, 1); y0, y1 = yv + .1 * m, -Y; zz = lambda i, j: h + (.13 - .3 * j / q) * m - ((.16 * math.sin(math.pi * ((i / n * 2) % 1)) + .05) * math.sin(math.pi * (j / q) * .8 + .2) if n > 2 else 0) * m; G = [[(X * (-1.04 + 2.08 * i / n), y0 + (y1 - y0) * (j / q), zz(i, j)) for j in range(q + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(q): p = [G[i][j + 1], G[i + 1][j + 1], G[i + 1][j], G[i][j]]; b.face(p, 'tuch'); b.face([p[1], p[0], p[3], p[2]], 'tuch') if b.l < 2 else None
        p, r = G[i][q], G[i + 1][q]; u = lambda v, t: (v[0], v[1] - .01 * m, v[2] - t * m)
        if b.l < 2: b.face([u(p, .22 if i % 2 else .16), u(r, .16 if i % 2 else .22), r, p], 'tuch'); b.face([u(r, .16 if i % 2 else .22), u(p, .22 if i % 2 else .16), p, r], 'tuch')
    for x in (-X * .98, o0, X * .98): b.balken((x, -Y + .03 * m, -.3 * m), (x, -Y + .03 * m, h - .16 * m), .075, 0, n=5 if b.l == 0 else 3)
    if b.l < 2: b.quader((-X + .4 * m, yv - .55 * m, .05 * m), (X - .4 * m, yv - .02 * m, .8 * m), 'tuch', 'u', 0, {'o': 'holz'}); b.face([(-X + .3 * m, Y - .31 * m, 0 * m), (X - .3 * m, Y - .31 * m, 0 * m), (X - .3 * m, Y - .31 * m, h), (-X + .3 * m, Y - .31 * m, h)], 'dunkel')
    if b.l == 0: # Ware: Krüge, Schachteln, Tücher
        rnd = random.Random(9)
        for k in range(15):
            x = (-X + .55 * m) + (2 * X - 1.1 * m) * (k / 14); y = yv + (-.42 + .28 * rnd.random()) * m; w, hh = .07 + .06 * rnd.random(), .08 + .2 * rnd.random(); sl = 'b%d' % (1 + k % 5)
            if k % 3 == 0:
                r = [(0, .05), (.35, .085), (.75, .06), (1, .045)]; N = 5
                for (h0, r0), (h1, r1) in zip(r, r[1:]):
                    for t in range(N): c = lambda t, r_, z: (x + math.cos(t * 2 * math.pi / N) * r_ * m, y + math.sin(t * 2 * math.pi / N) * r_ * m, (.8 + z * .3) * m); b.face([c(t, r0, h0), c(t + 1, r0, h0), c(t + 1, r1, h1), c(t, r1, h1)], 'b2' if k % 2 else 'wand')
            else: b.quader((x - w * m, y - .08 * m, .8 * m), (x + w * m, y + .08 * m, (.8 + hh) * m), sl, 'u')
        for k, sl in ((-.72, 'b1'), (-.3, 'b3'), (.15, 'b2'), (.62, 'b4')): b.quader((X * k - .33 * m, Y - .36 * m, 1.0 * m), (X * k + .33 * m, Y - .32 * m, 1.95 * m), 'tuch' if sl in ('b1', 'b4') else sl, 'h')
        b.quader((-X - .03 * m, yv + .25 * m, .75 * m), (-X, Y - .3 * m, 1.9 * m), 'tuch', 'r'); b.quader((X, yv + .25 * m, .85 * m), (X + .03 * m, Y - .3 * m, 1.95 * m), 'tuch', 'l')
        for x in (-X + .55 * m, X - .6 * m): b.quader((x - .16 * m, -Y + .35 * m, o0), (x + .16 * m, -Y + .67 * m, .42 * m), 'holz', 'u', LAENGS)

def kiosk(b):
    a, c = -.68 * X, .68 * X; z0, z1 = 1.0, 2.05; b.kasten({'-y': [(a, c, z0 * m, z1 * m, .5)], '+x': [loch(.1 * Y, .8 * m, -.1, 1.98)]}, hs=.3, giebel=False); b.walm(.4, .09, True)
    if b.l < 2:
        b.wand('-y', a, c, z0 * m, z1 * m, (), 'dunkel', vor=-.5); b.tuer('+x', .1 * Y, .8 * m, 1.98)
        b.quader((a - .1 * m, -Y - .32 * m, (z0 - .05) * m), (c + .1 * m, -Y + .1 * m, z0 * m), 'holz', '', LAENGS)
        # Klappe hochgestellt
        ya, za, yb, zb = -Y - .02 * m, 2.12 * m, -Y - .95 * m, 2.3 * m
        b.face([(a, yb, zb + .04 * m), (c, yb, zb + .04 * m), (c, ya, za + .04 * m), (a, ya, za + .04 * m)], 'lack'); b.face([(a, ya, za), (c, ya, za), (c, yb, zb), (a, yb, zb)], 'lack'); b.face([(a, yb, zb), (c, yb, zb), (c, yb, zb + .04 * m), (a, yb, zb + .04 * m)], 'lack')
        for x, r in ((a, 0), (c, 1)): p = [(x, yb, zb), (x, ya, za), (x, ya, za + .04 * m), (x, yb, zb + .04 * m)]; b.face(p if r else [p[1], p[0], p[3], p[2]], 'lack')
    if b.l == 0:
        for x in (a + .05 * m, c - .05 * m): b.balken((x, -Y - .03 * m, 1.55 * m), (x, -Y - .85 * m, 2.27 * m), .035, .035, 'metall')
        rnd = random.Random(3)
        for r, z in enumerate((1.3, 1.62)):
            b.quader((a, -Y + .28 * m, (z - .03) * m), (c, -Y + .49 * m, z * m), 'holz', 'h', LAENGS)
            p = .01 # Ware: Schachteln, Dosen, Stapel dicht an dicht, mit kleinen Lücken
            while p < .96: w = .025 + .055 * rnd.random(); hh = .1 + .17 * rnd.random(); q = min(.99, p + w); sl = rnd.choice(['b1', 'b2', 'b3', 'b4', 'b5', 'b5', 'schild', 'holz', 'tuer', 'sockel', 'schild']); b.quader((a + (c - a) * p, -Y + .3 * m, z * m), (a + (c - a) * q, -Y + (.4 + .06 * rnd.random()) * m, (z + hh) * m), sl, 'uh'); p = q + (.006 if rnd.random() < .7 else .035)
        for k in range(5): x = a + (c - a) * ((k + .4 + .2 * (k % 2)) / 5); b.quader((x - .13 * m, -Y - .16 * m, z0 * m), (x + .1 * m, -Y + .1 * m, (z0 + .07 + .05 * (k % 3)) * m), ('schild', 'b5', 'holz', 'b1', 'schild')[k], 'u')
        b.quader((-.55 * X, -Y - .04 * m, 2.42 * m), (.55 * X, -Y, 2.42 * m + .0 * m + .001 * m), 'lack', 'hou')
        b.fenster('-x', o0, .6 * m, 1.25, 1.85, laeden=False) if False else None
        for k in (-1, 1):
            for j in (-1, 1): b.quader(((X + .02 * m) * k - (.1 * m if k > 0 else o0), (Y + .02 * m) * j - (.1 * m if j > 0 else o0), .3 * m), ((X + .02 * m) * k + (o0 if k > 0 else .1 * m), (Y + .02 * m) * j + (o0 if j > 0 else .1 * m), H), 'lack', 'uo', LAENGS)
        b.quader((X * .8 - .16 * m, -Y - .03 * m, 1.05 * m), (X * .8 + .12 * m, -Y, 1.65 * m), 'schild', 'h')

def klo(b):
    t0, t1 = -.55 * X, .55 * X; f = [loch(x, .5 * m, 1.85, 2.15, .1) for x in (-.15 * X, .15 * X)]; b.kasten({'-y': [loch(t0, .88 * m, -.1, 2.02), loch(t1, .88 * m, -.1, 2.02)] + f, '+y': [loch(x, .6 * m, 1.8, 2.15, .1) for x in (-.5 * X, .5 * X)], '+x': [loch(o0, .6 * m, 1.8, 2.15, .1)]}, hs=.35, vor=.03); b.sattel(ue=.4, uo=.35, d=.1, sparren=5)
    if b.l < 2:
        for x in (t0, t1): b.tuer('-y', x, .88 * m, 2.02, slot='lack', baender=False)
        for x in (-.15 * X, .15 * X): b.fenster('-y', x, .5 * m, 1.85, 2.15, t=.09, laeden=False, kreuz=False)
        for x in (-.5 * X, .5 * X): b.fenster('+y', x, .6 * m, 1.8, 2.15, t=.09, laeden=False, kreuz=False)
        b.fenster('+x', o0, .6 * m, 1.8, 2.15, t=.09, laeden=False, kreuz=False)
    if b.l == 0:
        for x, dame in ((t0, 1), (t1, 0)): # Schild mit Figur
            u = x + (.72 if dame else -.72) * m; y = -Y - .02 * m; b.quader((u - .13 * m, y, 1.4 * m), (u + .13 * m, -Y, 1.72 * m), 'b3', 'h'); y2 = y - .004 * m; q = lambda *p: b.face([(u + px * m, y2, pz * m) for px, pz in p], 'b5')
            q((-.022, 1.62), (.022, 1.62), (.022, 1.67), (-.022, 1.67)); q((-.06, 1.49), (.06, 1.49), (.02, 1.605), (-.02, 1.605)) if dame else q((-.045, 1.5), (.045, 1.5), (.045, 1.605), (-.045, 1.605)); q((-.03, 1.43), (-.008, 1.43), (-.008, 1.5), (-.03, 1.5)); q((.008, 1.43), (.03, 1.43), (.03, 1.5), (.008, 1.5))
        b.quader((-.15 * m, -Y - .3 * m, .5 * m), (.15 * m, -Y, 1.15 * m), 'metall', 'h'); b.balken((X - .12 * m, -Y - .06 * m, o0), (X - .12 * m, -Y - .06 * m, H - .1 * m), .08, 0, 'metall', n=6)

def trafo(b):
    w = .9 * X; u = -.25 * X; b.kasten({'-y': [loch(u, w, .12, 1.95, .07)], '+x': [loch(o0, .55 * Y, .5, 1.1, .05)]}, hs=.12, giebel=False, sockel='boden', vor=.06); b.quader((-X - .18 * m, -Y - .18 * m, H), (X + .18 * m, Y + .18 * m, H + .14 * m), 'dach', 'u' if b.l == 2 else '')
    if b.l < 2:
        b.tuer('-y', u, w, 1.95, t=.05, flg=2, slot='lack', rahmen='metall', baender=False)
        b.wand('+x', -.275 * Y, .275 * Y, .5 * m, 1.1 * m, (), 'metall', vor=-.04)
    if b.l == 0:
        for f in (-.25, .25): # feine Lüftung oben und unten im Türblatt
            for z in [.3 + .045 * i for i in range(6)] + [1.5 + .045 * i for i in range(6)]: b.face([(u + w * f - .17 * m, -Y + .028 * m, z * m), (u + w * f + .17 * m, -Y + .028 * m, z * m), (u + w * f + .17 * m, -Y + .012 * m, (z + .022) * m), (u + w * f - .17 * m, -Y + .012 * m, (z + .022) * m)][::1], 'metall')
        for z in [.52 + .065 * i for i in range(9)]: b.face([(X - .01 * m, -.27 * Y, z * m), (X - .01 * m, .27 * Y, z * m), (X - .035 * m, .27 * Y, (z + .05) * m), (X - .035 * m, -.27 * Y, (z + .05) * m)], 'metall')
        y = -Y + .02 * m; k = u - w * .25; b.face([(k - .12 * m, y, 1.12 * m), (k + .12 * m, y, 1.12 * m), (k, y, 1.33 * m)], 'b2'); b.face([(k - .012 * m, y - .004 * m, 1.15 * m), (k + .02 * m, y - .004 * m, 1.19 * m), (k + .005 * m, y - .004 * m, 1.27 * m)], 'dunkel')
        b.quader((X * .72 - .12 * m, -Y - .015 * m, 1.45 * m), (X * .72 + .12 * m, -Y, 1.6 * m), 'b5', 'h')

def trafoturm(b):
    b.kasten({'-y': [loch(o0, 1.0 * m, -.1, 2.1)]}, hs=.5, giebel=False); b.walm(.35, .1)
    if b.l < 2: b.tuer('-y', o0, 1.0 * m, 2.1, slot='lack', rahmen='sockel', baender=False); b.quader((-X - .05 * m, -Y - .05 * m, H - 1.5 * m), (X + .05 * m, Y + .05 * m, H - 1.38 * m), 'sockel', ''); [b.face([(-.35 * m, (Y + .01 * m) * v, H - 1.05 * m), (.35 * m, (Y + .01 * m) * v, H - 1.05 * m), (.35 * m, (Y + .01 * m) * v, H - .5 * m), (-.35 * m, (Y + .01 * m) * v, H - .5 * m)][::-v], 'dunkel') for v in (-1, 1)]
    if b.l == 0:
        for v in (-1, 1):
            b.balken((-X * .8, (Y + .22 * m) * v, H - 1.2 * m), (X * .8, (Y + .22 * m) * v, H - 1.2 * m), .07, .07, 'metall')
            for k in (-.6, 0, .6): b.balken((X * k, (Y + .22 * m) * v, H - 1.17 * m), (X * k, (Y + .22 * m) * v, H - .98 * m), .1, 0, 'b5', n=6); b.balken((X * k, Y * v, H - 1.2 * m), (X * k, (Y + .22 * m) * v, H - 1.2 * m), .04, .04, 'metall')
        b.face([(-.12 * m, -Y + .1 * m, 1.45 * m), (.12 * m, -Y + .1 * m, 1.45 * m), (o0, -Y + .1 * m, 1.66 * m)], 'b2')

def warte(b): # Wartehaus an der Straße
    b.platte(.1, .07); b.quader((-X - .1 * m, -Y - .25 * m, H), (X + .1 * m, Y + .1 * m, H + .11 * m), 'metall', '', 0, {'o': 'dach'})
    for i in (-1, 1):
        for j in ((-1, 1) if b.l < 2 else (1,)): b.pfosten((X - .06 * m) * i, (Y - .06 * m) * j, .08, H, slot='metall')
    b.quader((-X + .1 * m, Y - .075 * m, .25 * m), (X - .1 * m, Y - .045 * m, 2.1 * m), 'lack', '' if b.l == 0 else 'lrou')
    for k in (-1, 1): a, c = sorted((.075, .045)); b.quader(((X * k - c * m) if k > 0 else (X * k + a * m), -Y * .5, .25 * m), ((X * k - a * m) if k > 0 else (X * k + c * m), Y - .1 * m, 2.1 * m), 'lack', '' if b.l == 0 else 'uo') if False else None
    for k in (-1, 1): x0, x1 = ((X - .075 * m), (X - .045 * m)) if k > 0 else ((-X + .045 * m), (-X + .075 * m)); b.quader((x0, -Y * .5, .25 * m), (x1, Y - .1 * m, 2.1 * m), 'lack', '' if b.l == 0 else 'uo')
    if b.l == 0:
        for k in (-.5, 0, .5): b.quader((X * k - .025 * m, Y - .085 * m, .08 * m), (X * k + .025 * m, Y - .035 * m, H), 'metall', 'u')
        for z in (.22, 1.1, 2.08): b.quader((-X + .08 * m, Y - .085 * m, z * m), (X - .08 * m, Y - .035 * m, (z + .045) * m), 'metall', '')
        for k in range(3): b.quader((-X * .75, Y - (.52 - .13 * k) * m, .43 * m), (X * .45, Y - (.42 - .13 * k) * m, .47 * m), 'holz', '', LAENGS)
        for x in (-.6, .3): b.quader((X * x - .03 * m, Y - .5 * m, .05 * m), (X * x + .03 * m, Y - .16 * m, .43 * m), 'metall', 'uo')
        b.quader((X * .6, Y - .1 * m, 1.05 * m), (X * .6 + .5 * m, Y - .078 * m, 1.75 * m), 'b5', 'h'); b.quader((X * .6 + .04 * m, Y - .104 * m, 1.45 * m), (X * .6 + .46 * m, Y - .1 * m, 1.7 * m), 'b2', 'h')
    elif b.l == 1: b.quader((-X * .75, Y - .52 * m, .43 * m), (X * .45, Y - .16 * m, .47 * m), 'holz', '', LAENGS)

def carport(b): # freies Dach auf Holzpfosten
    b.quader((-X - .15 * m, -Y - .15 * m, H), (X + .15 * m, Y + .15 * m, H + .16 * m), 'holz', 'o', LAENGS, {'u': 'unter'}); b.face([(-X - .15 * m, -Y - .15 * m, H + .16 * m), (X + .15 * m, -Y - .15 * m, H + .16 * m), (X + .15 * m, Y + .15 * m, H + .16 * m), (-X - .15 * m, Y + .15 * m, H + .16 * m)], 'dach')
    for i in (-1, 1):
        for j in (-1, 1): b.pfosten((X - .1 * m) * i, (Y - .1 * m) * j, .14, H)
        if b.l < 2: b.pfosten(o0, (Y - .1 * m) * i, .14, H); b.quader((-X, (Y - .1 * m) * i - .06 * m, H - .18 * m), (X, (Y - .1 * m) * i + .06 * m, H), 'holz', 'o', LAENGS)
    if b.l == 0:
        for k in range(6): x = X * (-1 + 2 * k / 5) * .96; b.quader((x - .04 * m, -Y - .1 * m, H - .1 * m), (x + .04 * m, Y + .1 * m, H), 'holz', 'o', LAENGS)
        for i in (-1, 1):
            for j in (-1, 1): p = ((X - .1 * m) * i, (Y - .1 * m) * j); b.balken((*p, H - .7 * m), (p[0] - .55 * i * m, p[1], H - .14 * m), .08, .08)

def scheune(b):
    w = 1.5 * m + .22 * X; b.kasten({'-y': [loch(o0, w * 1.1, -.1, 2.75, .1)], '+x': [loch(o0, 1.0 * m, -.1, 2.0)], '-x': [loch(o0, .8 * m, 1.5, 2.1, .1)]}, hs=.8); b.sattel(ue=.65, uo=.55, d=.13, sparren=9)
    if b.l < 2: b.tuer('-y', o0, w * 1.1, 2.75, t=.09, flg=2); b.tuer('+x', o0, 1.0 * m, 2.0); b.fenster('-x', o0, .8 * m, 1.5, 2.1, laeden=False)
    if b.l < 2:
        for k in (-1, 1): # Ladeluke im Giebel
            x = (X + .03 * m) * k; p = [(x, -.45 * m, H + .15 * YS), (x, .45 * m, H + .15 * YS), (x, .45 * m, H + .15 * YS + .95 * m), (x, -.45 * m, H + .15 * YS + .95 * m)]; b.face(p if k > 0 else [p[1], p[0], p[3], p[2]], 'tuer')
    if b.l == 0:
        for f in (-1, 1): # Streben auf den Torflügeln
            a, c = (w * .55 * f - .08 * m * f, w * .05 * f); b.balken((a, -Y + .055 * m, .42 * m), (c, -Y + .055 * m, 2.42 * m), .1, .04)
        for k in (-1, 1):
            for j in (-1, 1): b.quader(((X + .02 * m) * k - (.16 * m if k > 0 else o0), (Y + .02 * m) * j - (.16 * m if j > 0 else o0), .8 * m), ((X + .02 * m) * k + (o0 if k > 0 else .16 * m), (Y + .02 * m) * j + (o0 if j > 0 else .16 * m), H), 'holz', 'uo', LAENGS)

def kapelle(b): # Wegkapelle, Giebel mit Bogen nach +x
    r = .5; z1 = 1.55; b.kasten({'+x': [loch(o0, 2 * r * m, .3, z1 + r, .3)]}, hs=.3); b.sattel(ue=.25, uo=.22, d=.1, sparren=4, ort=.12)
    if b.l < 2:
        n = 8 if b.l == 0 else 4; P = lambda t: (r * math.cos(t), z1 + r * math.sin(t))
        for i in range(n): # Zwickel über dem Bogen und seine Laibung
            (u0, a0), (u1, a1) = P(math.pi * i / n), P(math.pi * (i + 1) / n); b.face([(X, u1 * m, a1 * m), (X, u0 * m, a0 * m), (X, u0 * m, (z1 + r) * m), (X, u1 * m, (z1 + r) * m)], 'wand'); b.face([(X, u0 * m, a0 * m), (X, u1 * m, a1 * m), (X - .3 * m, u1 * m, a1 * m), (X - .3 * m, u0 * m, a0 * m)], 'sockel')
        b.face([(X - .3 * m, -r * m, .3 * m), (X - .3 * m, r * m, .3 * m), (X - .3 * m, r * m, (z1 + r) * m), (X - .3 * m, -r * m, (z1 + r) * m)], 'dunkel')
        k = (X - .1 * m, o0); z = H + YS; b.quader((k[0] - .03 * m, -.03 * m, z + .05 * m), (k[0] + .03 * m, .03 * m, z + .75 * m), 'kreuz', 'u'); b.quader((k[0] - .025 * m, -.2 * m, z + .46 * m), (k[0] + .025 * m, .2 * m, z + .52 * m), 'kreuz')
    if b.l == 0:
        for i in range(9): u = -r + 2 * r * (i + .5) / 9; b.quader((X - .14 * m, (u - .012) * m, .32 * m), (X - .116 * m, (u + .012) * m, (z1 + math.sqrt(r * r - u * u) * .98) * m), 'metall', 'uol')
        for z in (.55, 1.3): b.quader((X - .15 * m, -r * m, z * m), (X - .11 * m, r * m, (z + .035) * m), 'metall', 'l')
        b.quader((X - .29 * m, -.32 * m, .3 * m), (X - .2 * m, .32 * m, .95 * m), 'b5', 'ul'); b.quader((X - .28 * m, -.13 * m, 1.0 * m), (X - .24 * m, .13 * m, 1.55 * m), 'b2', 'l'); b.quader((X, -.7 * m, FUSS), (X + .4 * m, .7 * m, .15 * m), 'boden', 'ul')

# Name: Bau, halbe Länge, halbe Tiefe, Wandhöhe, Neigung
TEILE = {'huette': (huette, 2.7, 2.0, 2.45, .5), 'schuppen': (schuppen, 1.6, 1.3, 1.95, .1), 'garage': (garage, 1.55, 2.9, 2.35, 0), 'unterstand': (unterstand, 2.2, 1.5, 2.25, .55), 'pavillon': (pavillon, 1.8, 1.6, 2.35, .6), 'stand': (stand, 1.9, 1.7, 2.25, 0), 'kiosk': (kiosk, 1.6, 1.25, 2.5, .35), 'klo': (klo, 2.4, 1.6, 2.45, .5), 'trafo': (trafo, 1.4, 1.1, 2.2, 0), 'trafoturm': (trafoturm, 1.4, 1.4, 7.5, .9), 'warte': (warte, 2.0, .85, 2.35, 0), 'carport': (carport, 1.6, 2.4, 2.3, 0), 'scheune': (scheune, 5.5, 4.0, 3.5, .75), 'kapelle': (kapelle, 1.5, 1.2, 2.5, 1.0)}

def schatten(b):
    V, F = [], []
    for p, _ in b.f:
        i = len(V); V += [b.punkt(q) for q in p]; F.append(tuple(range(i, i + len(p))))
    g = 40; i = len(V); V += [Vector(q) for q in ((-g, -g, 0), (g, -g, 0), (g, g, 0), (-g, g, 0))]; F.append((i, i + 1, i + 2, i + 3)); baum = BVHTree.FromPolygons(V, F, epsilon=0.0); rnd = random.Random(1); R = []
    for k in range(64): u, t = (k + .5) / 64, k * 2.39996; r = math.sqrt(u); R.append(Vector((r * math.cos(t), r * math.sin(t), math.sqrt(1 - u))))
    out = []
    for p, _ in b.f:
        q = [b.punkt(v) for v in p]; n = (q[1] - q[0]).cross(q[2] - q[0]); n = n.normalized() if n.length > 1e-9 else Vector((0, 0, 1)); c = sum(q, Vector()) / len(q); t = n.orthogonal().normalized(); s = n.cross(t); o = []
        def probe(a):
            frei = 0; a = a + n * .012; a.z = max(a.z, .02)
            for r in R:
                d = t * r.x + s * r.y + n * r.z; tr = baum.ray_cast(a, d, 4.0); frei += 1 if tr[0] is None else min(1, tr[3] / 4.0) ** .5 * (.75 if tr[2] == len(b.f) else .55)
            return (frei / len(R)) ** .9
        kern = probe(c) # Ecken stecken oft in einem Balken: dann zählt, was ein Stück daneben zu sehen ist
        for v in q: o.append(max(.2, .5 * probe(v.lerp(c, .16)) + .5 * max(probe(v.lerp(c, .38)), .8 * kern)))
        out.append(o)
    return out

def teile():
    K, B8, Fz, meta = [], [], [], {}; nv = nf = 0
    for name, (fn, x, y, h, s) in TEILE.items():
        st = []
        for l in range(3):
            b = Bau(l, (x, y, h, s)); fn(b); ao = schatten(b); v0, f0, dr = nv, nf, 0
            for (p, sl), o in zip(b.f, ao):
                for v, a in zip(p, o):
                    (ax, ay, az) = v; assert abs(ax[2:5]).max() < 1e-9 and abs(ay[2:5]).max() < 1e-9 and abs(ay[0]) < 1e-9 and abs(az[0]) < 1e-9 and abs(az[1]) < 1e-9, (name, l, v)
                    K.append([round(ax[0] * 8000), round(ax[1] * 8000), round(ax[5] * 1000), round(ay[1] * 8000), round(ay[5] * 1000), round(az[2] * 8000), round(az[3] * 8000), round(az[4] * 8000), round(az[5] * 1000)]); B8.append([round(a * 255), sl])
                Fz.append(len(p)); nv += len(p); nf += 1; dr += len(p) - 2
            st.append([f0, nf - f0, v0, nv - v0, dr])
        meta[name] = {'nenn': [x, y, h, s], 'stufen': st}; print(name.ljust(12), 'Dreiecke', [q[4] for q in st])
    with open(AUS + 'klein.bin', 'wb') as f: f.write(np.array(K, np.int16).tobytes()); f.write(np.array(B8, np.uint8).tobytes()); f.write(np.array(Fz, np.uint8).tobytes())
    json.dump({'ecken': nv, 'flaechen': nf, 'slots': SLOTS, 'zellen': {n: [i, br] for i, (n, br, _, _) in enumerate(ZELLEN)}, 'raster': [SP, math.ceil(len(ZELLEN) / SP), IN / ZE], 'teile': meta}, open(AUS + 'klein.json', 'w'), separators=(',', ':')); print('klein.bin', os.path.getsize(AUS + 'klein.bin') // 1024, 'KB')

if ALLES or 'atlas' in args: atlas()
if ALLES or 'teile' in args: teile()
