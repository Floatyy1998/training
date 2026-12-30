# Fahrzeuge für den Verkehr (Buch verkehr, siehe moebel.py): Taxis, alter Viertürer, Kleinbus, Stadtbus, Doppeldecker, Tuk-Tuk. Eigene Formen ohne Marke, leere Kennzeichen.
# Die Autos kommen aus dem Bausatz von moebel_autos.py mit anderen Maßen. Busse haben eine eigene Karosserie (bau_bus) und ein eigenes Bild (male_bus). Vorn ist -y, das Bild gilt für beide Hälften.
import moebel_autos as AU
from moebel_autos import *
import moebel_strasse as MS, moebel_mensch as H

def wie(n, **k): return dict(AU.AUTOS[n], **k)
FLOTTE = {
    'taxi': wie('auto_stufe'), 'taxi_hoch': wie('auto_hoch'),
    'taxi_japan': dict(L=4.4, W=1.7, H=1.74, R=.305, av=.82, ah=3.56, ya=.98, yc=1.62, yd=3.98, yb=4.32, guertel=1.05, yB=2.22, oben=[(0, .72), (.08, .84), (.4, .95), (.98, 1.03), (1.5, 1.05), (4.0, 1.07), (4.3, 1.06), (4.4, .98)], wt=.17, licht=(.14, .07, .03), grill=(.4, .07), unten=(.55, .06)),
    'taxi_london': dict(L=4.86, W=1.92, H=1.87, R=.345, av=.92, ah=3.92, ya=1.36, yc=1.86, yd=4.32, yb=4.74, guertel=1.1, yB=2.62, oben=[(0, .88), (.05, .98), (.35, 1.05), (1.36, 1.1), (4.4, 1.13), (4.7, 1.11), (4.86, 1.0)], wt=.17, licht=(.105, .105, .104), grill=(.3, .15), unten=(.62, .06), boden=.02),
    'auto_alt': dict(L=4.1, W=1.6, H=1.44, R=.3, av=.74, ah=3.16, ya=1.2, yc=1.66, yd=2.82, yb=3.26, guertel=.9, yB=2.24, oben=[(0, .72), (.03, .8), (.3, .84), (1.2, .885), (3.3, .9), (4.02, .88), (4.1, .8)], wt=.15, licht=(.09, .09, .089), grill=(.4, .085), unten=(.5, .02)),
    'minibus': dict(L=4.72, W=1.7, H=1.99, R=.32, av=.72, ah=3.32, ya=.13, yc=.74, yd=4.62, yb=4.67, guertel=1.12, yB=1.78, oben=[(0, .74), (.06, .97), (.2, 1.08), (.5, 1.13), (4.5, 1.14), (4.72, 1.1)], wt=.12, kasten=True, licht=(.13, .075, .02), grill=(.36, .02), unten=(.55, .06)),
}
BUSSE = {
    'bus': dict(L=11.0, W=2.5, H=3.06, R=.48, av=2.62, ah=8.1, boden=.3, neigung=.2, scheibe=(1.0, 2.5), anzeige=(2.56, 2.86), reihen=[(1.18, 2.36)], tueren=[(.42, 1.62), (4.7, 5.95)]),
    'doppelstock': dict(L=10.4, W=2.52, H=4.36, R=.48, av=2.55, ah=7.9, boden=.28, neigung=.16, scheibe=(1.0, 2.1), anzeige=(2.2, 2.58), reihen=[(1.2, 2.06), (2.78, 3.56)], tueren=[(.4, 1.6)]),
}
SCHILDER = {'taxi': ((.92, .92, .9), (.02, .02, .02)), 'taxi_hoch': ((.92, .92, .9), (.02, .02, .02)), 'taxi_japan': ((.9, .9, .86), (.05, .08, .3)), 'taxi_london': ((.78, .36, .03), (.02, .015, .01))}
GROESSE = {**{n: 640 for n in FLOTTE}, **{n: 1536 for n in BUSSE}}
TON = dict(taxi=(.5, .3, .02), taxi_hoch=(.87, .39, .0), taxi_japan=(.012, .018, .05), taxi_london=(.008, .008, .009), auto_alt=(.42, .37, .26), minibus=(.83, .82, .78), bus=(.75, .74, .7), doppelstock=(.46, .008, .012), tuktuk=(.02, .08, .37))
GRUPPEN = [['auto_alt', 'taxi', 'taxi_hoch', 'taxi_japan', 'taxi_london', 'minibus'], ['bus', 'doppelstock'], ['tuktuk']]

# ---------- Busse ----------
def felder_bus(n):
    A = BUSSE[n]; H_, W = A['H'] + .06, A['W'] / 2 + .04; E = max(A['L'] + .06, 2 * H_ + W + .06); y1 = .02; x = .02 + 2 * (W + .01)
    return dict(E=E, seite=(.02, y1 + H_ + W + .02), oben=(.02, y1 + H_ + .01), bug=(.02, y1), heck=(.03 + W, y1), rad=(x, y1), gummi=(x, y1 + 1.2), schwarz=(x + .3, y1 + 1.2), spiegel=(x + .6, y1 + 1.2))
def bau_bus(name, stufe):
    """Halber Bus (x >= 0): Ringe von unten nach oben, Radkästen ausgeschnitten"""
    A = BUSSE[name]; Lg, W, Hh, Rr = A['L'], A['W'] / 2, A['H'], A['R']; nc = {0: 6, 1: 3, 2: 1}[stufe]; nx = {0: 4, 1: 2, 2: 1}[stufe]; bm = bmesh.new(); z1 = A['scheibe'][0]
    hoehen = [(A['boden'], .05), (A['boden'] + .06, .0), (z1, 0), (Hh - .28, 0), (Hh - .16, .015), (Hh - .07, .06), (Hh - .015, .16), (Hh, .3)] if stufe == 0 else [(A['boden'], .0), (z1, 0), (Hh - .2, 0), (Hh - .04, .08), (Hh, .24)] if stufe == 1 else [(A['boden'], 0), (z1, 0), (Hh - .1, 0), (Hh, .2)]
    ringe = []
    for z, ein in hoehen:
        w = W - ein * .9 - .05 * max(0, (z - z1) / (Hh - z1)); yv = A['neigung'] * max(0, (z - z1) / (Hh - z1)) ** 1.3 + ein; yh = Lg - ein - .05 * max(0, (z - z1) / (Hh - z1)); rv, rh = .3, .2; bogen = .1; P = []; yq = lambda x: yv + bogen * (x / w) ** 2
        for a in range(nx + 1): x = (w - rv) * a / nx; P.append((x, yq(x)))
        for a in range(1, nc + 1): t = a / nc * PI / 2; P.append((w - rv + rv * math.sin(t), yq(w - rv) + rv * (1 - math.cos(t))))
        for y in (Lg * .35, Lg * .68): P.append((w, y))
        for a in range(nc + 1): t = a / nc * PI / 2; P.append((w - rh + rh * math.cos(t), yh - rh + rh * math.sin(t)))
        P.append((0, yh)); ganz = P + [(-x, y) for x, y in P[-2:0:-1]]; ringe.append([bm.verts.new((x, y - Lg / 2, z)) for x, y in ganz])
    m = len(ringe[0])
    for a in range(len(ringe) - 1):
        for i in range(m): j = (i + 1) % m; bm.faces.new([ringe[a][i], ringe[a][j], ringe[a + 1][j], ringe[a + 1][i]])
    bm.faces.new(ringe[0][::-1]); bm.faces.new(ringe[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); [me.materials.append(leer(n)) for n in ('auto', 'innen')]
    if stufe < 2:
        c = bmesh.new()
        for y in (A['av'], A['ah']):
            for q in (-1, 1): bmesh.ops.create_cone(c, cap_ends=True, segments=26 if stufe == 0 else 12, radius1=Rr + .08, radius2=Rr + .08, depth=.8, matrix=T(q * (W + .05), y - Lg / 2, Rr + .01) @ R(90, 'Y'))
        cm = bpy.data.meshes.new('c'); c.to_mesh(cm); c.free(); co = bpy.data.objects.new('c', cm); bpy.context.scene.collection.objects.link(co); cm.materials.append(bpy.data.materials['auto']); cm.materials.append(bpy.data.materials['innen'])
        for p in cm.polygons: p.material_index = 1
        nur(ob); mo = ob.modifiers.new('b', 'BOOLEAN'); mo.operation = 'DIFFERENCE'; mo.object = co; mo.solver = 'EXACT'; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(co)
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True, dist=1e-5); ex = bm.faces.layers.int.new('teil')
    def scheibe(profil, M, seg, teil, mitte):
        vs = [[bm.verts.new(M @ Vector((r * math.cos(2 * PI * i / seg), r * math.sin(2 * PI * i / seg), z))) for i in range(seg)] if r > 1e-4 else [bm.verts.new(M @ Vector((0, 0, z)))] for r, z in profil]
        for a in range(len(vs) - 1):
            for i in range(seg):
                j = (i + 1) % seg; q = [vs[a][i % len(vs[a])], vs[a][j % len(vs[a])], vs[a + 1][j % len(vs[a + 1])], vs[a + 1][i % len(vs[a + 1])]]; q = [v for b, v in enumerate(q) if v not in q[:b]]; f = bm.faces.new(q); f[ex] = teil; f.normal_update()
                if f.normal.dot(f.calc_center_median() - mitte) < 0: f.normal_flip()
    for y in (A['av'], A['ah']): scheibe([(Rr * .97, 0), (Rr, .03), (Rr, .25), (Rr * .95, .28), (Rr * .66, .285), (Rr * .6, .2 if y == A['ah'] else .27), (Rr * .3, .17 if y == A['ah'] else .3), (0, .18 if y == A['ah'] else .31)] if stufe == 0 else [(Rr, 0), (Rr, .27), (0, .25)], T(W - .32, y - Lg / 2, Rr) @ R(90, 'Y'), {0: 24, 1: 12, 2: 8}[stufe], 2, Vector((W - .2, y - Lg / 2, Rr)))
    if stufe < 2:   # Außenspiegel hängen vorn an Armen
        zs = A['scheibe'][1] - .35; g = bmesh.ops.create_cube(bm, size=1, matrix=T(W + .07, -Lg / 2 + .1, zs) @ Matrix.Diagonal((.16, .1, .34, 1))); g2 = bmesh.ops.create_cube(bm, size=1, matrix=T(W - .06, -Lg / 2 + .2, zs + .19) @ R(-35, 'Z') @ Matrix.Diagonal((.36, .035, .035, 1)))
        for q in (g, g2):
            for f in {f for v in q['verts'] for f in v.link_faces}: f[ex] = 3
    bm.normal_update(); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); uvl = bm.loops.layers.uv.new('UVMap'); F = felder_bus(name)
    for f in bm.faces:
        n = f.normal; t = f[ex]; c = f.calc_center_median()
        for l in f.loops:
            x, y, z = l.vert.co; y += Lg / 2
            if t == 0 and (f.material_index == 1 or n.z < -.75): u, v = F['schwarz'][0] + .08 + .02 * (y % 1), F['schwarz'][1] + .08 + .02 * (z % 1)
            elif t == 2:
                yr = min((A['av'], A['ah']), key=lambda q: abs(q - c.y - Lg / 2)); u, v = (F['rad'][0] + .58 + (y - yr), F['rad'][1] + .58 + (z - Rr)) if n.x > .5 else (F['gummi'][0] + .08 + .03 * (x % 1), F['gummi'][1] + .08)
            elif t == 3: u, v = F['schwarz'][0] + .08 + .02 * (y % 1), F['schwarz'][1] + .08 + .02 * (z % 1)
            elif abs(n.x) >= max(abs(n.y), abs(n.z)) * .8: u, v = F['seite'][0] + y, F['seite'][1] + z
            elif abs(n.z) >= abs(n.y): u, v = F['oben'][0] + y, F['oben'][1] + x
            else: k = 'bug' if n.y < 0 else 'heck'; u, v = F[k][0] + x, F[k][1] + z
            l[uvl].uv = (u / F['E'], v / F['E'])
    me = ob.data; bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(40)); return ob

class Bild:
    """Zeichenfläche wie in moebel_autos.male: Farbe, Werte und Staub, Deckung aus dem Abstand zum Rand"""
    def __init__(s, F, N, alt=None):
        s.px = F['E'] / N; u = (np.arange(N) + .5) * s.px; s.X, s.Y = np.meshgrid(u, F['E'] - u); s.F = F
        if alt: s.col, s.val, s.staub = alt
        else: s.col = np.full((N, N, 3), .02, np.float32); s.val = np.zeros((N, N, 3), np.float32); s.val[..., 1] = .8; s.staub = np.zeros((N, N), np.float32)
    def feld(s, k, b, h): f = s.F[k]; s.a, s.b = s.X - f[0], s.Y - f[1]; s.im = ((s.a > -.02) & (s.a < b + .02) & (s.b > -.02) & (s.b < h + .02)).astype(np.float32); return s.a, s.b
    def leg(s, d, c, w, st=1): m = (s.im * np.clip(.5 - d / s.px, 0, 1) * st)[..., None]; s.col = s.col * (1 - m) + np.asarray(c, np.float32) * m; s.val = s.val * (1 - m) + np.asarray(w, np.float32) * m
    def recht(s, a0, a1, b0, b1, r=.02): qa, qb = np.abs(s.a - (a0 + a1) / 2) - (a1 - a0) / 2 + r, np.abs(s.b - (b0 + b1) / 2) - (b1 - b0) / 2 + r; return np.hypot(np.maximum(qa, 0), np.maximum(qb, 0)) + np.minimum(np.maximum(qa, qb), 0) - r
    def zug(s, P): d = np.full(s.a.shape, 9., np.float32); [d := np.minimum(d, (lambda ex, ey: np.hypot(s.a - x0 - ex * (t := np.clip(((s.a - x0) * ex + (s.b - y0) * ey) / (ex * ex + ey * ey), 0, 1)), s.b - y0 - ey * t))(x1 - x0, y1 - y0)) for (x0, y0), (x1, y1) in zip(P, P[1:])]; return d
LACK, SW, GLAS, CHROM = ((.88, .88, .88), (1, .28, .12)), ((.016, .016, .017), (0, .55, 0)), ((.024, .028, .032), (0, .05, 0)), ((.55, .56, .57), (0, .22, .85))
ZIFFER = {'2': [(0, .8), (.12, 1), (.4, 1), (.5, .75), (0, 0), (.5, 0)], '4': [(.38, 0), (.38, 1), (0, .3), (.52, .3)], '7': [(0, 1), (.5, 1), (.18, 0)], 'T': [(0, 1), (.5, 1), (.25, 1), (.25, 0)], 'A': [(0, 0), (.25, 1), (.5, 0), (.4, .36), (.1, .36)], 'X': [(0, 0), (.5, 1), (.25, .5), (0, 1), (.5, 0)], 'I': [(.25, 0), (.25, 1)]}
def schrift(B, text, x, z, h, farbe, dick=.09, schritt=.72):
    for i, c in enumerate(text): B.leg(B.zug([(x + (i * schritt + p) * h, z + q * h) for p, q in ZIFFER[c]]) - dick * h, farbe, (0, .3, 0))
def male_bus(name, N):
    A = BUSSE[name]; F = felder_bus(name); B = Bild(F, N); Lg, W, Hh, Rr = A['L'], A['W'] / 2, A['H'], A['R']; zs, ze = A['scheibe'], A['anzeige']; doppel = name == 'doppelstock'
    # Seite
    a, z = B.feld('seite', Lg, Hh); B.leg(a * 0 - 1, *LACK); hinten = Lg - (.55 if not doppel else .9)
    for i, (z0, z1) in enumerate(A['reihen']):
        v = .3 if i == 0 else .16; h = hinten if i == 0 else Lg - .35; B.leg(B.recht(v, h, z0 - .04, z1 + .04, .09), *SW); n = 6 if not doppel else 7; b = (h - v - .1) / n
        for k in range(n): x0 = v + .05 + b * k; B.leg(B.recht(x0 + .03, x0 + b - .03, z0, z1, .06), *GLAS); B.leg(np.maximum(np.abs(z - z1 + .32) - .008, B.recht(x0 + .03, x0 + b - .03, z0, z1, .06)), (.05, .05, .05), (0, .4, .2))
    for x0, x1 in A['tueren']:
        B.leg(B.recht(x0, x1, .36, A['reihen'][0][1] + .06, .05), *SW); m = (x0 + x1) / 2
        for p, q in ((x0, m), (m, x1)): B.leg(B.recht(p + .05, q - .05, .48, A['reihen'][0][1] - .02, .06), *GLAS); B.leg(B.recht(p + .08, p + .11, .9, 1.5, .01), (.7, .5, .05), (0, .3, 0))
    for x in np.arange(1.9, Lg - .4, 1.18): B.leg(np.maximum(np.abs(a - x) - .003, z - A['reihen'][0][0] + .1), (.03, .03, .03), (0, .7, 0), .7)
    B.leg(np.abs(z - .72) - .004, (.03, .03, .03), (0, .7, 0), .7); B.leg(np.abs(z - A['reihen'][0][0] + .1) - .004, (.03, .03, .03), (0, .7, 0), .6); B.leg(z - .4, *SW)
    if doppel: B.leg(np.abs(z - 2.42) - .012, (.8, .74, .58), (0, .35, 0)); B.leg(np.abs(z - 3.78) - .008, (.03, .03, .03), (0, .6, 0), .6)
    else: B.leg(np.abs(z - 2.62) - .01, (.03, .03, .03), (0, .6, 0), .5); [B.leg(B.recht(Lg - 1.6 + .02, Lg - .5, .62 + .05 * k, .64 + .05 * k, .004), *SW) for k in range(8)]
    for y in (A['av'], A['ah']): d = np.hypot(a - y, z - Rr - .01); B.leg(d - Rr - .13, *SW); B.leg(d - Rr - .08, (.006, .006, .006), (0, .9, 0))
    for x in (.3, 3.4, 5.2, 6.7, Lg - .35): B.leg(B.recht(x, x + .09, .78, .82, .01), (.75, .28, .02), (0, .2, 0))
    B.leg(B.recht(-.05, .16, .62, .86, .05), (.5, .52, .54), (0, .08, .4)); B.leg(B.recht(Lg - .1, Lg + .05, .8, 1.35, .03), (.36, .012, .01), (0, .1, 0))
    n1 = rausch(a, z, .9, 3); B.staub = np.where(B.im > 0, np.clip((1.1 - z) / .9, 0, 1) ** 1.6 * (.1 + .65 * n1) + .05 * n1, B.staub)
    # Dach
    a, b = B.feld('oben', Lg, W); B.leg(a * 0 - 1, *LACK); [B.leg(np.abs(a - x) - .006, (.1, .1, .1), (0, .7, 0), .5) for x in np.arange(1.2, Lg, 1.55)]
    for x in ((3.2, 7.1) if not doppel else (4.5,)): B.leg(B.recht(x - .42, x + .42, -.5, .38, .06), (.42, .43, .43), (0, .5, .1)); B.leg(np.abs(B.recht(x - .42, x + .42, -.5, .38, .06)) - .012, *SW)
    if not doppel: B.leg(B.recht(4.3, 6.2, -1, .72, .05), (.55, .56, .56), (0, .5, .1)); [B.leg(B.recht(4.4 + .11 * k, 4.44 + .11 * k, -1, .55, .01), *SW) for k in range(15)]
    n1 = rausch(a, b, 1.1, 5); B.staub = np.where(B.im > 0, .08 + .3 * np.clip(n1 - .2, 0, 1), B.staub)
    # Bug
    a, z = B.feld('bug', W, Hh); B.leg(a * 0 - 1, *LACK); B.leg(B.recht(-1, W - .05, zs[0] - .05, (ze if not doppel else zs)[1] + .06, .14), *SW); B.leg(B.recht(-1, W - .1, zs[0], zs[1], .1), *GLAS)
    if doppel: B.leg(B.recht(-1, W - .06, 2.72, 3.66, .14), *SW); B.leg(B.recht(-1, W - .11, 2.78, 3.6, .1), *GLAS); B.leg(B.recht(-1, W - .35, ze[0], ze[1], .04), *SW)
    B.leg(B.zug([(0, zs[0] + .02), (.75, zs[0] + .16)]) - .012, (.01, .01, .01), (0, .6, 0)); B.leg(B.recht(-1, W - .4, .36, .5, .03), *SW); B.leg(np.abs(z - .58) - .004, (.03, .03, .03), (0, .7, 0))
    B.leg(B.recht(W - .52, W - .08, .62, .84, .07), (.5, .52, .54), (0, .08, .4)); B.leg(B.recht(W - .5, W - .1, .64, .82, .06), (.1, .1, .11), (0, .1, .3)); [B.leg(np.hypot(a - W + q, z - .73) - .07, (.85, .87, .9), (0, .05, .2)) for q in (.4, .2)]; B.leg(B.recht(-1, .262, .4, .51, .008), (.72, .72, .7), (0, .4, 0)); B.leg(z - .35, *SW)
    n1 = rausch(a, z, .6, 7); B.staub = np.where(B.im > 0, np.clip((.95 - z) / .8, 0, 1) ** 1.4 * (.1 + .5 * n1) + .05 * n1, B.staub)
    # Heck
    a, z = B.feld('heck', W, Hh); B.leg(a * 0 - 1, *LACK); o = A['reihen'][-1]; B.leg(B.recht(-1, W - .2, o[0] + .2, o[1] + .05, .1), *SW); B.leg(B.recht(-1, W - .25, o[0] + .25, o[1], .08), *GLAS); B.leg(np.abs(B.recht(-1, W - .22, .52, 1.22, .04)) - .005, (.03, .03, .03), (0, .7, 0))
    for k in range(9): B.leg(B.recht(-1, W - .4, .8 + .042 * k, .82 + .042 * k, .004), *SW)
    B.leg(B.recht(W - .2, W - .05, .78, 1.4, .04), (.36, .012, .01), (0, .1, 0)); B.leg(B.recht(W - .18, W - .07, 1.0, 1.1, .02), (.72, .7, .66), (0, .1, 0)); B.leg(B.recht(W - .18, W - .07, 1.12, 1.22, .02), (.75, .28, .02), (0, .1, 0)); B.leg(B.recht(-1, .262, .6, .71, .008), (.72, .72, .7), (0, .4, 0)); B.leg(z - .42, *SW)
    n1 = rausch(a, z, .6, 9); B.staub = np.where(B.im > 0, np.clip((1.9 - z) / 1.6, 0, 1) ** 1.3 * (.15 + .6 * n1) + .08 * n1, B.staub)
    # Rad
    a, b = B.feld('rad', 1.16, 1.16); a = a - .58; b = b - .58; r = np.hypot(a, b); th = np.arctan2(b, a); B.leg(r - .53, (.022, .022, .023), (0, .88, 0)); B.leg(r - Rr * .66, (.42, .43, .44), (0, .45, .5)); B.leg(np.abs(r - Rr * .6) - .012, (.1, .1, .1), (0, .6, .3)); B.leg(np.hypot(r - Rr * .47, (((th / (2 * PI) * 8) % 1) - .5) * 2 * PI / 8 * r) - .035, (.012, .012, .013), (0, .8, 0)); B.leg(np.hypot(r - Rr * .22, (((th / (2 * PI) * 10) % 1) - .5) * 2 * PI / 10 * r) - .014, (.12, .12, .12), (0, .5, .6)); B.leg(r - Rr * .13, (.2, .2, .21), (0, .4, .5)); B.staub = np.where((B.im > 0) & (r < .56), .1 + .25 * rausch(a, b, .2, 11), B.staub)
    B.val[..., 1] = np.clip(B.val[..., 1] + B.staub * .6, 0, 1); return B.col, B.val, B.staub

# ---------- Autos: Zugaben zum Bild und das Dachschild ----------
def schildfeld(n): F = alt_felder(n); return F['rad'][0] + .76, .04   # freie Ecke im Bild: 1,1 m breit
def male(name, N):
    if name in BUSSE: return male_bus(name, N)
    A = AU.AUTOS[name]; F = alt_felder(name); B = Bild(F, N, alt_male(name, N)); Lg, W, Hh, g = A['L'], A['W'] / 2, A['H'], A['guertel']
    if name == 'minibus':   # Fenster bis hinten
        a, b = B.feld('seite', Lg, Hh); z0, z1 = g + .1, Hh - .13; B.leg(B.recht(A['yB'] + .06, Lg - .22, z0 - .03, z1 + .03, .06), *SW); b0 = (Lg - .28 - A['yB'] - .06) / 3; [B.leg(B.recht(A['yB'] + .09 + b0 * k, A['yB'] + .03 + b0 * (k + 1), z0, z1, .05), *GLAS) for k in range(3)]; B.leg(np.maximum.reduce([np.abs(b - .78) - .03, .3 - a, a - Lg + .2]), (.035, .06, .16), (0, .3, .1), .8)
    if name == 'auto_alt':   # Stoßstangen aus Chrom, Zierleiste
        a, b = B.feld('seite', Lg, Hh)
        for q in (B.recht(-.1, .2, .42, .53, .03), B.recht(Lg - .2, Lg + .1, .42, .53, .03)): B.leg(q, *CHROM)
        B.leg(np.maximum.reduce([np.abs(b - .66) - .008, .25 - a, a - Lg + .25]), *CHROM)
        for k in ('bug', 'heck'): B.feld(k, W, Hh); B.leg(B.recht(-1, W + .1, .42, .53, .03), *CHROM); B.leg(np.abs(B.b - .43) - .008, *SW)
    if name in ('taxi_japan', 'taxi_london'): B.feld('bug', W, Hh); zl = kurve(A['oben'], .12) - .015 - A['licht'][1]; [B.leg(np.maximum(np.abs(B.b - zl + .07 * k * (1 if name == 'taxi_japan' else 0) - (0 if name == 'taxi_japan' else 0)) - .006, B.a - A['grill'][0]), *CHROM) for k in ((-1, 0, 1) if name == 'taxi_japan' else ())]; [B.leg(np.maximum(np.abs(B.a - x) - .006, np.abs(B.b - zl) - A['grill'][1] + .01), *CHROM) for x in (np.arange(.02, .3, .045) if name == 'taxi_london' else ())]
    if name in SCHILDER:
        hell, dunkel = SCHILDER[name]; x, y = schildfeld(name); F['schild'] = (x, y); B.feld('schild', .62, .2); B.leg(B.a * 0 - 1, hell, (0, .3, 0)); schrift(B, 'TAXI', .135, .045, .115, dunkel, .075); B.leg(-B.recht(.012, .608, .012, .188, .02), dunkel, (0, .4, 0)); B.staub = np.where(B.im > 0, .03, B.staub)
    return B.col, B.val, B.staub
def hell(n, ao):
    """Das Dachschild fehlt beim Backen der Schatten, dort gilt volle Helligkeit"""
    if n not in SCHILDER: return ao
    B = Bild(alt_felder(n), ao.shape[0]); x, y = schildfeld(n); m = (B.X > x - .03) & (B.X < x + .65) & (B.Y > y - .03) & (B.Y < y + .23); ao = ao.copy(); ao[m] = 1; return ao
def zusatz(name, ob, stufe):
    """Was nicht gespiegelt werden darf. Kommt nach dem Spiegeln dazu"""
    if name not in SCHILDER: 
        if name not in BUSSE: return
    bm = bmesh.new(); bm.from_mesh(ob.data); uvl = bm.loops.layers.uv.active
    if name in BUSSE:   # Liniennummer
        bm.free(); return
    A = AU.AUTOS[name]; F = alt_felder(name); x0, y0 = schildfeld(name); ym = (A['yc'] + A['yd']) / 2 - A['L'] / 2 - (.35 if name == 'taxi_london' else .1); z = A['H'] + .012; b, t, h, s = (.3, .075, .17, .035); ecken = lambda y: [(-b, y, z), (b, y, z), (b - s, y * 1 + (.03 if y < ym else -.03), z + h), (-b + s, y + (.03 if y < ym else -.03), z + h)]; v, r = [[bm.verts.new(p) for p in ecken(y)] for y in (ym - t, ym + t)]
    def fl(vs, uv):
        f = bm.faces.new(vs); f.smooth = False
        for l, (p, q) in zip(f.loops, uv): l[uvl].uv = ((x0 + p) / F['E'], (y0 + q) / F['E'])
    fl([v[0], v[1], v[2], v[3]], ((0, 0), (.62, 0), (.6, .2), (.02, .2))); fl([r[1], r[0], r[3], r[2]], ((0, 0), (.62, 0), (.6, .2), (.02, .2))); rand = ((.03, .04), (.09, .04), (.09, .16), (.03, .16)); fl([v[1], r[1], r[2], v[2]], rand); fl([r[0], v[0], v[3], r[3]], rand); fl([v[3], v[2], r[2], r[3]], rand); bm.normal_update(); bm.to_mesh(ob.data); bm.free()
alt_felder, alt_male, alt_bau = AU.felder, AU.male, AU.bau
def felder(n): return felder_bus(n) if n in BUSSE else alt_felder(n)

# ---------- Tuk-Tuk ----------
MATS.update({'plane': ('Fabric062', .6, (.10, .10, .11), False, .8, 0, 0), 'polster': ('Fabric076', .22, (.42, .05, .05), False, .55, 0, 0), 'riffel': ('Metal061C', .5, (.6, .62, .64), False, .45, .6, 0)})
def tuktuk(fein):
    """Dreirad mit Dach, Fahrer vorn, Bank hinten"""
    s = Stueck('tuktuk', fein); I = Matrix(); f = fein; spiegel = Matrix.Scale(-1, 4, (1, 0, 0))
    MS.rad_moped(s, -1.12, .25, .055, I, speichen=False); i = s.zahl(); MS.rad_moped(s, .82, .26, .065, T(.56, 0, 0), speichen=False); s.kopie(i, spiegel)
    MS.bogen(s, -1.12, .25, .3, 10, 165, .075, 'lack', I, 9, .02); s.rohr([(0, -1.0, .3), (0, -.98, .7), (0, -.86, 1.02)], .024, 'chrom', 8)
    # Boden, Bug, Seiten
    s.box(-.56, .56, -.86, 1.22, .30, .36, 'riffel', fase=.01); MS.schale(s, [(-.94, .36, .30, .05), (-1.0, .52, .42, .09), (-.99, .72, .5, .12), (-.92, .93, .54, .13), (-.86, 1.0, .55, .13)], 'lack', I, .04, 9)
    i = s.zahl(); s.box(.56, .62, -.78, -.70, .34, 1.0, 'lack', fase=.01); s.schlauch([(.60, .28, .56, .05, .22), (.61, .4, .6, .06, .27), (.62, .82, .66, .075, .34), (.61, 1.18, .66, .06, .32), (.59, 1.26, .66, .03, .26)], 'lack', 10, p=5); s.box(.545, .6, -.3, .3, .30, .44, 'lack', fase=.01); s.rohr([(.57, -.02, .42), (.6, -.02, .8), (.6, .3, .84)], .014, 'chrom', 6, rund=2); s.kopie(i, spiegel)
    s.box(-.6, .6, 1.19, 1.27, .36, .98, 'lack', fase=.02); s.box(-.5, .5, 1.262, 1.275, .42, .6, 'schwarz', fase=.004); s.box(-.19, .19, 1.27, 1.282, .66, .78, 'weiss'); i = s.zahl(); s.box(.44, .56, 1.262, 1.285, .64, .84, 'rot', fase=.01); s.kopie(i, spiegel); s.rohr([(-.56, 1.34, .4), (-.56, 1.36, .46), (.56, 1.36, .46), (.56, 1.34, .4)], .02, 'chrom', 7)
    # Bank und Fahrersitz
    s.schlauch([(0, .46, .64, .5, .05), (0, .5, .67, .53, .08), (0, .95, .67, .53, .08), (0, 1.0, .66, .5, .06)], 'polster', 14, p=6); s.box(-.53, .53, .5, 1.15, .36, .6, 'schwarz'); s.box(-.53, .53, 1.0, 1.12, .7, 1.2, 'polster', R(0, 'X'), fase=.04); s.schlauch([(0, -.33, .68, .22, .04), (0, -.28, .70, .25, .06), (0, .04, .70, .25, .06), (0, .08, .69, .22, .045)], 'leder', 12, p=5); s.box(-.22, .22, -.28, .05, .36, .66, 'schwarz')
    # Scheibe, Streben, Dach
    s.rohr([(-.55, -.86, 1.0), (-.54, -.62, 1.66), (.54, -.62, 1.66), (.55, -.86, 1.0)], .02, 'chrom', 7); s.stab((0, -.855, 1.0), (0, -.62, 1.66), .012, .012, 'chrom', 6); i = s.zahl(); s.rohr([(.6, 1.2, .95), (.58, 1.2, 1.66)], .02, 'chrom', 7); s.rohr([(.6, .32, .85), (.58, .3, 1.68)], .017, 'chrom', 7); s.rohr([(.56, -.62, 1.66), (.58, .3, 1.68), (.58, 1.24, 1.66)], .017, 'chrom', 6); s.kopie(i, spiegel)
    n, m = (9, 7) if f else (3, 3); V = [Vector((lerp(-.66, .66, b / (m - 1)), lerp(-.86, 1.36, a / (n - 1)), 1.70 + .1 * (1 - (lerp(-1, 1, b / (m - 1))) ** 2) + .03 * math.sin(PI * a / (n - 1)))) for a in range(n) for b in range(m)]; F = [[a * m + b, a * m + b + 1, (a + 1) * m + b + 1, (a + 1) * m + b] for a in range(n - 1) for b in range(m - 1)]; s._netz(V, F, 'lack'); s._netz([v - Vector((0, 0, .02)) for v in V], [q[::-1] for q in F], 'plane')
    s.box(-.66, .66, -.875, -.855, 1.60, 1.735, 'lack', fase=.006); s.box(-.24, .24, -.885, -.874, 1.625, 1.71, 'gelb'); i = s.zahl(); s.box(.645, .665, -.87, 1.37, 1.61, 1.71, 'lack', fase=.005); s.kopie(i, spiegel); s.box(-.66, .66, 1.355, 1.375, 1.61, 1.71, 'lack', fase=.005); s.box(-.54, .54, 1.205, 1.215, 1.22, 1.64, 'plane')
    # Lampen, Lenker, Spiegel, Fahrer
    MS.lampen(s, I, -1.03, .74, .1, .1); i = s.zahl(); MS.lampen(s, T(.36, .07, 0), -1.0, .74, .055, .055); s.dreh([(.03, 0), (.03, .02)], 'orange', 8, T(.44, -.835, .9) @ R(90, 'X')); s.rohr([(.52, -.84, 1.05), (.68, -.9, 1.16)], .007, 'chrom', 5); s.box(.62, .76, -.915, -.9, 1.14, 1.25, 'schwarz', fase=.01); s.kopie(i, spiegel)
    s.rohr([(-.30, -.52, 1.0), (-.14, -.72, .99), (0, -.8, .98), (.14, -.72, .99), (.30, -.52, 1.0)], .014, 'schwarz', 6); s.box(-.09, .09, -.82, -.72, .95, 1.03, 'schwarz', fase=.015)
    mass, K = MS.reiter(s, 'Male_Adult_10', 630, (0, -.1, .80), [(.29, -.5, 1.0), (-.29, -.5, 1.0)], [(.16, -.58, .37), (-.16, -.58, .37)], farben=('#3f6fa8', '#2b2d33'), masken='ma10', neigung=0); return s

AU.AUTOS.clear(); AU.AUTOS.update({**FLOTTE, **BUSSE}); AU.felder = felder; AU.male = male; AU.bau = lambda n, k: bau_bus(n, k) if n in BUSSE else alt_bau(n, k); MS.GRUPPEN = GRUPPEN; MS.TON.update(TON)
def buch(): return {'tuktuk': (tuktuk, 1024, 1024, .3)}
