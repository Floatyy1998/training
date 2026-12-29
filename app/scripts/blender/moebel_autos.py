# Geparkte Autos für moebel.py: Kleinwagen, Kombi, Kastenwagen und japanischer Kurzwagen. Eigene Formen, keine Marke, leere Kennzeichen.
# Die Karosserie entsteht aus Querschnitten, Fenster, Fugen, Leuchten und Räder werden scharf ins Bild gerechnet: jede Bildfläche ist eine gerade Ansicht (Seite, Dach, Bug, Heck, Rad).
# y läuft von vorn (0) nach hinten (Länge), im Netz ist die Wagenmitte der Ursprung und vorn ist -y. Alle drei Fassungen benutzen dasselbe Bild.
from moebel_lib import *

AUTOS = {
    'auto_klein': dict(L=4.0, W=1.74, H=1.48, R=.305, av=.74, ah=3.3, ya=.95, yc=1.74, yd=3.3, yb=3.86, guertel=.96, yB=2.12, oben=[(0, .62), (.1, .7), (.5, .82), (.95, .93), (1.3, .955), (3.3, .985), (3.8, .98), (4.0, .93)], wt=.23, licht=(.16, .072, .06), grill=(.3, .022), unten=(.5, .07)),
    'auto_kombi': dict(L=4.56, W=1.84, H=1.58, R=.335, av=.86, ah=3.62, ya=1.12, yc=1.94, yd=4.02, yb=4.44, guertel=1.02, yB=2.42, oben=[(0, .7), (.1, .8), (.6, .92), (1.12, .99), (1.5, 1.015), (4.0, 1.05), (4.4, 1.04), (4.56, .98)], wt=.23, licht=(.23, .05, .028), grill=(.42, .05), unten=(.62, .06), radlauf=True),
    'auto_stufe': dict(L=4.6, W=1.8, H=1.45, R=.32, av=.88, ah=3.64, ya=1.16, yc=2.04, yd=3.06, yb=3.9, guertel=.98, yB=2.42, oben=[(0, .64), (.1, .75), (.6, .87), (1.16, .95), (1.5, .97), (3.4, 1.0), (3.9, 1.0), (4.42, .98), (4.6, .88)], wt=.25, licht=(.25, .044, .03), grill=(.34, .075), unten=(.6, .05)),
    'auto_hoch': dict(L=4.6, W=1.88, H=1.72, R=.37, av=.9, ah=3.62, ya=1.12, yc=1.76, yd=4.08, yb=4.44, guertel=1.13, yB=2.4, oben=[(0, .84), (.08, .95), (.5, 1.04), (1.12, 1.1), (1.5, 1.125), (4.1, 1.15), (4.45, 1.14), (4.6, 1.05)], wt=.2, licht=(.17, .075, .03), grill=(.44, .1), unten=(.66, .075), radlauf=True, boden=.07),
    'transporter': dict(L=5.2, W=1.96, H=2.08, R=.33, av=.86, ah=4.05, ya=.52, yc=1.3, yd=5.1, yb=5.16, guertel=1.16, yB=2.0, oben=[(0, .74), (.08, .88), (.3, 1.0), (.55, 1.12), (.9, 1.17), (5.0, 1.18), (5.2, 1.15)], wt=.13, kasten=True, licht=(.15, .1, .04), grill=(.5, .05), unten=(.7, .09), radlauf=True),
    'kei': dict(L=3.4, W=1.48, H=1.8, R=.265, av=.52, ah=2.92, ya=.24, yc=.74, yd=3.26, yb=3.35, guertel=1.02, yB=1.62, oben=[(0, .66), (.05, .8), (.16, .94), (.3, 1.0), (.8, 1.03), (3.2, 1.05), (3.4, 1.0)], wt=.11, licht=(.1, .095, .09), grill=(.26, .02), unten=(.4, .07)),
}
def kurve(P, y): return float(np.interp(y, [p[0] for p in P], [p[1] for p in P]))
def rundung(e, r): e = min(max(e, 0), r); return r * (1 - math.sqrt(max(0, 1 - (1 - e / r) ** 2)))

def leer(n):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes = True; return m

def bau(name, stufe):
    """Halber Wagen (x >= 0), stufe 0 fein, 1 mittel, 2 fern"""
    A = AUTOS[name]; Lg, W, H, Rr = A['L'], A['W'], A['H'], A['R']; bm = bmesh.new(); tief = lambda y: .19 + .06 * (math.exp(-y / .22) + math.exp(-(Lg - y) / .22)) + (.05 if name not in ('auto_klein', 'auto_stufe') else 0) + A.get('boden', 0)
    ys = [0, .012, .04, .09, .17, .28, .42, .58] if stufe == 0 else [0, .05, .16, .42] if stufe == 1 else [0, .12]; mitte = {0: 13, 1: 6, 2: 3}[stufe]; ys = ys + [lerp(ys[-1], Lg - ys[-1], k / mitte) for k in range(1, mitte)] + [Lg - y for y in ys[::-1]]
    prof = [(0, 0), (.6, 0), (.9, .015), (.975, .1), (.998, .3), (1, .5), (.985, .7), (.965, .82), (.935, .91), (.88, .965), (.72, .99), (.4, 1), (0, 1.0)] if stufe == 0 else [(0, 0), (.92, .01), (1, .35), (.985, .7), (.93, .92), (.7, .99), (0, 1)] if stufe == 1 else [(0, 0), (.95, 0), (1, .45), (.93, .95), (0, 1)]
    ringe = []
    for y in ys:
        e = min(y, Lg - y); b = W / 2 - .9 * rundung(e, .34) - .03 * (1 - min(1, e / .9)); z0 = tief(y) + .5 * rundung(e, .1); z1 = kurve(A['oben'], y) - .8 * rundung(e, .09); wo = 0
        ringe.append([(b * px, y - Lg / 2 + (0 if y not in (0, Lg) else 0), z0 + (z1 - z0) * pz + .02 * (1 - px * px) * (pz > .95)) for px, pz in prof])
    k = len(prof); V = [[bm.verts.new(p) for p in r] for r in ringe]; Vl = [[(r[i] if ringe[a][i][0] == 0 else bm.verts.new((-ringe[a][i][0], ringe[a][i][1], ringe[a][i][2]))) for i in range(k)] for a, r in enumerate(V)]
    for a in range(len(ys) - 1):
        for i in range(k - 1):
            for S, f in ((V, False), (Vl, True)):
                q = [S[a][i], S[a][i + 1], S[a + 1][i + 1], S[a + 1][i]]; q = [v for j, v in enumerate(q) if v not in q[:j]]
                if len(q) > 2: bm.faces.new(q if not f else q[::-1])
    for a, um in ((0, True), (len(ys) - 1, False)): q = V[a] + Vl[a][-2:0:-1]; bm.faces.new(q[::-1] if um else q)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); [me.materials.append(leer(n)) for n in ('auto', 'innen')]
    if stufe == 0:   # Radkästen ausschneiden
        c = bmesh.new()
        for y in (A['av'], A['ah']):
            for q in (-1, 1): bmesh.ops.create_cone(c, cap_ends=True, segments=26, radius1=Rr + .055, radius2=Rr + .055, depth=.5, matrix=T(q * (W / 2 + .01), y - Lg / 2, Rr + .01) @ R(90, 'Y'))
        cm = bpy.data.meshes.new('c'); c.to_mesh(cm); c.free(); co = bpy.data.objects.new('c', cm); bpy.context.scene.collection.objects.link(co); cm.materials.append(bpy.data.materials['auto']); cm.materials.append(bpy.data.materials['innen'])
        for p in cm.polygons: p.material_index = 1
        nur(ob); mo = ob.modifiers.new('b', 'BOOLEAN'); mo.operation = 'DIFFERENCE'; mo.object = co; mo.solver = 'EXACT'; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(co)
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True, dist=1e-5); ex = bm.faces.layers.int.new('teil'); bm.normal_update()
    g, zr = A['guertel'], H
    # unter dem Aufbau versteckte Haube weglassen
    weg = [f for f in bm.faces if f.normal.z > .8 and all(v.co.x < W / 2 - .2 and A['ya'] + .25 < v.co.y + Lg / 2 < A['yb'] - .12 for v in f.verts)]; bmesh.ops.delete(bm, geom=weg, context='FACES')
    # Aufbau: Ringe von unten nach oben
    wb = W / 2 - .095; wt = W / 2 - A['wt']; tt = [0, .3, .6, .85] if stufe == 0 else [0, .5, .88] if stufe == 1 else [0]; lagen = [(lerp(g - .09, zr - .06, t), lerp(A['ya'], A['yc'] - .02, t ** .92), lerp(A['yb'], A['yd'] + .02, t ** 1.1), lerp(wb, wt, t ** 1.25), 0) for t in tt]; o = (A['yc'], A['yd'], wt)
    # Die Dachkante läuft in weitem Bogen aus, sonst wirkt der Aufbau wie ein Kasten
    oben = lambda z: (lambda t: (z, lerp(A['ya'], A['yc'] - .02, t ** .92), lerp(A['yb'], A['yd'] + .02, t ** 1.1), lerp(wb, wt, t ** 1.25), 0))((z - g + .09) / (zr - .06 - g + .09))
    lagen += [oben(zr - .1), (zr - .057, o[0] - .018, o[1] + .018, o[2] - .004, 0), (zr - .028, o[0] + .028, o[1] - .02, o[2] - .032, 0), (zr - .01, o[0] + .085, o[1] - .065, o[2] - .083, 0), (zr, o[0] + .17, o[1] - .14, o[2] - .165, 0)] if stufe == 0 else [(zr - .05, o[0], o[1], o[2], 0), (zr - .004, o[0] + .06, o[1] - .05, o[2] - .09, 0)] if stufe == 1 else [(zr - .02, o[0], o[1], o[2] - .02, 0)]
    nx, nc, ns = (5, 4, 7) if stufe == 0 else (2, 1, 3) if stufe == 1 else (1, 0, 1); R0 = []
    for z, yv, yh, w, _ in lagen:
        rc = .15 if nc else 0; pts = []; bv, bh = .13, .06; tv = lambda x: yv + bv * (x / w) ** 2; th = lambda x: yh - bh * (x / w) ** 2
        for a in range(nx + 1): x = (w - rc) * a / nx; pts.append((x, tv(x)))
        for a in range(1, nc + 1): t = a / nc * PI / 2; pts.append((w - rc + rc * math.sin(t), tv(w - rc) + rc * (1 - math.cos(t))))
        y0 = pts[-1][1]; y1 = th(w - rc) - rc
        for a in range(1, ns): pts.append((w, lerp(y0, y1, a / ns)))
        for a in range(nc + 1 if nc else 1): t = a / max(nc, 1) * PI / 2; pts.append((w - rc + rc * math.cos(t), y1 + rc * math.sin(t)))
        for a in range(nx - 1, -1, -1): x = (w - rc) * a / nx; pts.append((x, th(x)))
        R0.append([bm.verts.new((x, y - Lg / 2, z)) for x, y in pts])
    m = len(R0[0]); neu = []
    for a in range(len(R0) - 1):
        for i in range(m - 1): neu.append(bm.faces.new([R0[a][i], R0[a][i + 1], R0[a + 1][i + 1], R0[a + 1][i]]))
    top = R0[-1]; reihen = [(.5, .014), (0, .02)] if stufe == 0 else [(0, .014)]
    for px, dz in reihen:
        mid = [top[0]] + [bm.verts.new((v.co.x * px, v.co.y, zr + dz)) for v in top[1:-1]] + [top[-1]]
        for i in range(m - 1):
            q = [top[i], top[i + 1], mid[i + 1], mid[i]]; q = [v for j, v in enumerate(q) if v not in q[:j]]
            if len(q) > 2: neu.append(bm.faces.new(q))
        top = mid
    for v in {v for q in neu for v in q.verts}:   # das Dach wölbt sich auch der Länge nach
        t = min(1, max(0, (v.co.y + Lg / 2 - A['yc']) / (A['yd'] - A['yc']))); v.co.z += (.026 if not A.get('kasten') else .012) * math.sin(PI * t) * max(0, (v.co.z - g) / (zr - g)) ** 2
    for f in neu:
        f[ex] = 1; f.normal_update(); c = f.calc_center_median()
        if f.normal.dot(c - Vector((0, 0, .9))) < 0: f.normal_flip()
    def scheibe(profil, M, seg, teil):
        n0 = []; vs = [[bm.verts.new(M @ Vector((r * math.cos(2 * PI * i / seg), r * math.sin(2 * PI * i / seg), z))) for i in range(seg)] if r > 1e-4 else [bm.verts.new(M @ Vector((0, 0, z)))] for r, z in profil]
        for a in range(len(vs) - 1):
            for i in range(seg): j = (i + 1) % seg; q = [vs[a][i % len(vs[a])], vs[a][j % len(vs[a])], vs[a + 1][j % len(vs[a + 1])], vs[a + 1][i % len(vs[a + 1])]]; q = [v for b, v in enumerate(q) if v not in q[:b]]; f = bm.faces.new(q); f[ex] = teil; n0.append(f)
        return n0
    for y in (A['av'], A['ah']):   # Räder: Lauffläche, Flanke, vertiefte Felge
        M = T(W / 2 - .2, y - Lg / 2, Rr) @ R(90, 'Y'); scheibe([(Rr * .96, .0), (Rr, .03), (Rr, .15), (Rr * .95, .178), (Rr * .74, .182), (Rr * .7, .165), (Rr * .55, .15), (0, .158)] if stufe == 0 else [(Rr, 0), (Rr, .16), (Rr * .9, .178), (0, .17)] if stufe == 1 else [(Rr, .02), (Rr, .178), (0, .178)], M, {0: 24, 1: 12, 2: 8}[stufe], 2)
    if stufe < 2:   # Außenspiegel
        for f in scheibe([(0, -.1), (.062, -.08), (.075, 0), (.06, .075), (0, .09)] if stufe == 0 else [(.07, -.08), (.07, .08), (0, .085)], T(W / 2 + .045, A['ya'] + .42 - Lg / 2, g + .06) @ R(90, 'Y') @ Matrix.Scale(.75, 4, (0, 1, 0)), 10 if stufe == 0 else 5, 3): pass
    bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f[ex] in (2, 3)])
    for f in bm.faces:
        if f[ex] == 2:
            c = f.calc_center_median(); y = min((A['av'], A['ah']), key=lambda q: abs(q - Lg / 2 - c.y)); q = Vector((W / 2 - .12, y - Lg / 2, Rr))
            if f.normal.dot(c - q) < 0: f.normal_flip()
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); uvl = bm.loops.layers.uv.new('UVMap'); F = felder(name)
    for f in bm.faces:
        n = f.normal; t = f[ex]; c = f.calc_center_median()
        for l in f.loops:
            x, y, z = l.vert.co; y += Lg / 2; ka = .05 if t == 1 else 0
            if t == 0 and f.material_index == 1 or t == 0 and n.z < -.75: u, v = F['schwarz'][0] + .05 + .02 * (y % 1), F['schwarz'][1] + .05 + .02 * z
            elif t == 2:
                yr = min((A['av'], A['ah']), key=lambda q: abs(q - c.y - Lg / 2))
                if abs(n.x) > .5 and n.x > 0: u, v = F['rad'][0] + .36 + (y - yr), F['rad'][1] + .36 + (z - Rr)
                else: u, v = F['gummi'][0] + .05 + .03 * (x % 1), F['gummi'][1] + .05
            elif t == 3: u, v = F['spiegel'][0] + .05 + .1 * (z - g), F['spiegel'][1] + .05
            elif abs(n.x) >= max(abs(n.y), abs(n.z)) * .8: u, v = F['seite'][0] + y, F['seite'][1] + z + ka
            elif abs(n.z) >= abs(n.y): u, v = F['oben'][0] + y, F['oben'][1] + x
            elif n.y < 0: u, v = F['bug'][0] + x, F['bug'][1] + z + ka
            else: u, v = F['heck'][0] + x, F['heck'][1] + z + ka
            l[uvl].uv = (u / F['E'], v / F['E'])
    me = ob.data; bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(52)); return ob

def felder(name):
    """Lage der Ansichten im Bild, in Metern von links unten"""
    A = AUTOS[name]; H, W, Lg = A['H'] + .1, A['W'] / 2 + .04, A['L'] + .06; E = max(Lg + .02, 2 * H + W + .06); y1 = .02; y2 = y1 + H + .01; y3 = y2 + W + .01; x = .02 + 2 * (W + .01)
    return dict(E=E, seite=(.02, y3), oben=(.02, y2), bug=(.02, y1), heck=(.03 + W, y1), rad=(x, y1), gummi=(x, y1 + .74), schwarz=(x + .12, y1 + .74), spiegel=(x + .24, y1 + .74))

def rausch(a, b, weite, saat=1):
    """Weiches Rauschen von 0 bis 1 in drei Größen"""
    G = np.random.default_rng(saat).random((64, 64)).astype(np.float32); out = 0
    for k, g in ((1, .55), (2.3, .3), (5.1, .15)):
        u, v = a / weite * k + 7 * k, b / weite * k + 3 * k; i, j = np.floor(u).astype(int), np.floor(v).astype(int); s, t = u - i, v - j; s, t = s * s * (3 - 2 * s), t * t * (3 - 2 * t); q = lambda p, o: G[(i + p) % 64, (j + o) % 64]; out = out + g * ((q(0, 0) * (1 - s) + q(1, 0) * s) * (1 - t) + (q(0, 1) * (1 - s) + q(1, 1) * s) * t)
    return out
DRECK = (.2, .165, .12)
def male(name, N):
    """Farbe (linear), Werte (Anteil Wagenfarbe, Rauheit, Metall) und Staub der Ansichten, N × N Bildpunkte, Zeile 0 oben"""
    A = AUTOS[name]; F = felder(name); E = F['E']; px = E / N; u = (np.arange(N) + .5) * px; X, Y = np.meshgrid(u, E - u); col = np.full((N, N, 3), .02, np.float32); val = np.zeros((N, N, 3), np.float32); val[..., 1] = .8; staub = np.zeros((N, N), np.float32); LH, LV, LR = A['licht']; GH, GV = A['grill']; UH, UV = A['unten']
    Lg, W, H, Rr, g = A['L'], A['W'], A['H'], A['R'], A['guertel']; k = lambda d: np.clip(.5 - d / px, 0, 1)   # Deckung aus dem Abstand zum Rand
    def leg(m, c, w):
        nonlocal col, val
        m = m[..., None]; col = col * (1 - m) + np.asarray(c, np.float32) * m; val = val * (1 - m) + np.asarray(w, np.float32) * m
    lack, sw, glas = ((.88, .88, .88), (1, .26, .15)), ((.016, .016, .017), (0, .62, 0)), ((.022, .026, .03), (0, .045, 0))
    def recht(a, b, ca, cb, ha, hb, r=0): qa, qb = np.abs(a - ca) - ha + r, np.abs(b - cb) - hb + r; return np.hypot(np.maximum(qa, 0), np.maximum(qb, 0)) + np.minimum(np.maximum(qa, qb), 0) - r
    def zug(a, b, P):
        d = np.full(a.shape, 9., np.float32)
        for (x0, y0), (x1, y1) in [q for q in zip(P, P[1:]) if q[0] != q[1]]: ex, ey = x1 - x0, y1 - y0; t = np.clip(((a - x0) * ex + (b - y0) * ey) / (ex * ex + ey * ey), 0, 1); d = np.minimum(d, np.hypot(a - x0 - ex * t, b - y0 - ey * t))
        return d
    def linie(m, a, b, P, w=.0045, staerke=.9): d = zug(a, b, P); q = m * np.clip((w - d) / px + .5, 0, 1) * staerke; leg(q, (.02, .02, .02), (0, .7, 0))
    T0 = lambda z: np.clip((z - g) / (H - .06 - g), 0, 1); vorn = lambda z: A['ya'] + (A['yc'] - A['ya']) * T0(z) ** .92; hinten = lambda z: A['yb'] + (A['yd'] - A['yb']) * T0(z) ** 1.1; breit = lambda z: (W / 2 - .095) + ((W / 2 - A['wt']) - (W / 2 - .095)) * T0(z) ** 1.25
    zu = .3; kasten = A.get('kasten')
    # ---- Seite
    a, b = X - F['seite'][0], Y - F['seite'][1]; im = ((a > -.01) & (a < Lg + .01) & (b > 0) & (b < H + .1)).astype(np.float32); kab = b > g + .02; z = np.where(kab, b - .05, b); leg(im, *lack)
    yC = A['ah'] - .02; s0 = A['ya'] + (.34 if not kasten else .28)
    fz0, fz1 = g + .035, H - .115; fb = np.maximum.reduce([vorn(z) + .15 - a, a - (hinten(z) - (.2 if not kasten else .1)), fz0 - z, z - fz1]); fb = np.maximum(fb, a - A['yB'] + .03) if kasten else fb
    innen = im * kab; leg(innen * k(fb - .014), *sw); leg(innen * k(fb + .004), *glas)
    if not kasten: leg(innen * k(np.maximum(np.abs(a - A['yB'] - .02) - .042, fb)), *sw); leg(innen * k(np.maximum(np.abs(a - yC + .12) - .012, fb)), *sw)
    unt = im * (~kab)
    linie(unt, a, z, [(s0, g), (s0 - .06, .72), (s0 - .02, .36), (s0 + .06, .33)]); linie(unt, a, z, [(s0 + .06, .33), (A['yB'], .33), (yC - .42 if not kasten else A['yB'], .33)]); linie(im, a, z, [(A['yB'], H - .12 if kasten else g), (A['yB'], .33)])
    if not kasten: linie(unt, a, z, [(yC, g), (yC - .02, .82), (yC - .28, .6), (yC - .42, .33)]); linie(unt, a, z, [(.36, .62), (.3, .3)], .003); linie(unt, a, z, [(Lg - .5, g), (Lg - .46, .6), (Lg - .4, .3)], .003, .6)
    else: linie(im, a, z, [(A['yB'] + .12, .33), (A['yB'] + .12, H - .16), (A['yB'] + 1.25, H - .16), (A['yB'] + 1.25, .33)], .004); linie(im, a, z, [(A['yB'] + .1, g - .05), (Lg - .25, g - .05)], .006, .8)
    for y in ((A['yB'] - .17, yC - .2) if not kasten else (A['yB'] - .17, A['yB'] + .3)): leg(unt * k(recht(a, z, y, g - .1, .085, .017, .016)), (.55, .55, .55), (.75, .3, .3)); leg(unt * k(recht(a, z, y, g - .125, .07, .006, .005)), (.03, .03, .03), (0, .6, 0))
    leg(unt * k(z - .3), *sw)
    for y in (A['av'], A['ah']): d = np.hypot(a - y, z - Rr - .01); leg(unt * k(d - Rr - .085), *(sw if A.get('radlauf') else ((.8, .8, .8), (1, .3, .1)))); leg(unt * k(d - Rr - .056), (.006, .006, .006), (0, .9, 0))
    zl = kurve(A['oben'], .12) - .015 - LV; LS = .1 + .6 * LH; leg(unt * k(np.maximum(recht(a, z, LS - .07, zl, LS, LV, LR), -(a - .02))), (.5, .52, .54), (0, .08, .4)); leg(unt * k(np.maximum(recht(a, z, LS - .1, zl, LS - .07, LV * .6, LR * .7), -(a - .03))), (.1, .1, .11), (0, .1, .3))
    rz0, rz1 = (g - .3, g - .04) if not kasten else (.72, 1.12); leg(unt * k(recht(a, z, Lg - .04, (rz0 + rz1) / 2, .17 if not kasten else .11, (rz1 - rz0) / 2, .04)), (.36, .012, .01), (0, .1, 0)); leg(unt * k(recht(a, z, Lg - .02, (rz0 + rz1) / 2, .13 if not kasten else .08, .012, .008)), (.16, .006, .005), (0, .1, 0)); leg(unt * k(recht(a, z, .5 if not kasten else 1.9, .74, .035, .014, .01)) * (0 if not kasten else 1), (.7, .25, .02), (0, .2, 0))
    # Eine leichte Kante unter den Griffen fängt das Licht
    leg(unt * k(np.maximum.reduce([np.abs(z - g + .165 + .02 * (a / Lg)) - .004, .5 - a, a - Lg + .4])) * .5, (1, 1, 1), (1, .24, .15)); leg(unt * k(np.maximum.reduce([np.abs(z - g + .177 + .02 * (a / Lg)) - .007, .5 - a, a - Lg + .4])) * .4, (.6, .6, .6), (1, .3, .15))
    n1 = rausch(a, b, .5, 3); rad = np.minimum(np.abs(np.hypot(a - A['av'], z - Rr) - Rr - .1), np.abs(np.hypot(a - A['ah'] - .05, z - Rr) - Rr - .12)); staub = np.where(im > 0, np.clip((.8 - z) / .62, 0, 1) ** 1.6 * (.12 + .75 * n1) + np.exp(-rad / .13) * .28 * n1 + .05 * n1, staub)
    # ---- Von oben
    a, b = X - F['oben'][0], Y - F['oben'][1]; im = ((a > -.01) & (a < Lg + .01) & (b > -.02) & (b < W / 2 + .02)).astype(np.float32); leg(im, *lack); inv = lambda y, y0, y1: np.clip((y - y0) / (y1 - y0), 0, 1); tv = inv(a, A['ya'], A['yc']) ** (1 / .92); th = inv(a, A['yb'], A['yd']) ** (1 / 1.1); wv = breit(g + tv * (H - .06 - g)); wh = breit(g + th * (H - .06 - g)); bv = a - .13 * (b / W * 2) ** 2; bh = a + .06 * (b / W * 2) ** 2
    linie(im * (a < A['ya']), a, b, [(.12, 0), (.15, W / 2 - .3), (.3, W / 2 - .17), (A['ya'] + .02, W / 2 - .13)]); leg(im * k(np.maximum(np.abs(bv - A['ya'] + .03) - .05, b - W / 2 + .13)), *sw)
    d = np.maximum.reduce([A['ya'] + .03 - bv, bv - A['yc'] + .04, b - wv + .075]); leg(im * k(d - .02), *sw); leg(im * k(d), *glas); d = np.maximum.reduce([A['yd'] + .07 - bh, bh - A['yb'] + .03, b - wh + .11]); leg(im * k(d - .018), *sw); leg(im * k(d), *glas)
    if name == 'auto_kombi':
        d = recht(a, b, (A['yc'] + A['yd']) / 2 - .35, 0, .42, .36, .04); leg(im * k(d - .012), *sw); leg(im * k(d), *glas); leg(im * k(recht(a, b, (A['yc'] + A['yd']) / 2, W / 2 - .3, .85, .016, .012)), (.05, .05, .05), (0, .4, .3))
    if kasten: linie(im, a, b, [(1.5, .45), (5.0, .45)], .006, .35)
    n1 = rausch(a, b, .7, 5); staub = np.where(im > 0, .03 + .2 * np.clip(n1 - .25, 0, 1) + .1 * np.clip((a - A['yb']) / .3, 0, 1) * n1, staub)
    # ---- Bug
    a, b = X - F['bug'][0], Y - F['bug'][1]; im = ((a > -.02) & (a < W / 2 + .01) & (b > 0) & (b < H + .1)).astype(np.float32); kab = b > g + .02; z = np.where(kab, b - .05, b); leg(im, *lack); w = breit(z)
    d = np.maximum.reduce([g + .04 - z, z - H + .1, a - w + .075]); leg(im * kab * k(d - .02), *sw); leg(im * kab * k(d), *glas); unt = im * (~kab)
    zu0 = .3 + UV + A.get('boden', 0) + .02; leg(unt * k(recht(a, z, 0, zu0, UH, UV, .03)), *sw); zg = zl - max(0, GV - LV); leg(unt * k(recht(a, z, 0, zg, GH, GV, min(.02, GV * .8))), *sw); leg(unt * k(np.abs(recht(a, z, 0, zg, GH, GV, min(.02, GV * .8))) - .005), (.5, .5, .5), (0, .2, .8))
    for q in np.arange(-GV + .025, GV - .01, .03): leg(unt * k(np.maximum(np.abs(z - zg - q) - .004, a - GH + .015)), (.09, .09, .09), (0, .3, .4))
    x0 = W / 2 - LH - .05; leg(unt * k(recht(a, z, x0, zl, LH, LV, LR)), (.5, .52, .54), (0, .08, .4)); leg(unt * k(recht(a, z, x0, zl, LH - .025, LV - .018, LR * .7)), (.1, .1, .11), (0, .1, .3)); LL = min(.042, LV * .66)
    for q in ((-LH * .4, LH * .35) if LH > .12 else (0,)): leg(unt * k(np.hypot(a - x0 - q, z - zl) - LL), (.85, .87, .9), (0, .05, .2)); leg(unt * k(np.hypot(a - x0 - q, z - zl) - LL * .55), (.3, .31, .33), (0, .05, .6))
    leg(unt * k(np.hypot(a - UH - .08, z - zu0) - .035) * (UH < .62), (.55, .56, .58), (0, .1, .3)); zk = zu0 + UV + .055; leg(unt * k(recht(a, z, 0, zk, .262, .056, .008)), (.72, .72, .7), (0, .4, 0)); leg(unt * k(z - .3), *sw)
    n1 = rausch(a, b, .4, 7); staub = np.where(im > 0, np.clip((.75 - z) / .6, 0, 1) ** 1.4 * (.1 + .55 * n1) + .06 * n1, staub)
    # ---- Heck
    a, b = X - F['heck'][0], Y - F['heck'][1]; im = ((a > -.02) & (a < W / 2 + .01) & (b > 0) & (b < H + .1)).astype(np.float32); kab = b > g + .02; z = np.where(kab, b - .05, b); leg(im, *lack); w = breit(z); unt = im * (~kab)
    d = np.maximum.reduce([g + .06 - z, z - H + .16, a - w + .13]); d = np.maximum(d, .05 - a) if kasten else d; leg(im * kab * k(d - .018), *sw); leg(im * kab * k(d), *glas); linie(im, a, z, [(W / 2 - .16, H - .1), (W / 2 - .15, .62), (W / 2 - .3, .56), (0, .56)]); linie(im, a, z, [(0, H - .1), (0, .56)], .004) if kasten else None
    leg(unt * k(recht(a, z, W / 2 - .12, (rz0 + rz1) / 2, .19 if not kasten else .075, (rz1 - rz0) / 2, .04)), (.36, .012, .01), (0, .1, 0)); leg(unt * k(recht(a, z, W / 2 - .14, (rz0 + rz1) / 2 - .02, .14 if not kasten else .05, .022, .01)), (.72, .7, .66), (0, .1, 0)); leg(unt * k(recht(a, z, 0, .7 if not kasten else .66, .262, .058, .008)), (.72, .72, .7), (0, .4, 0)); leg(unt * k(z - .37), *sw)
    n1 = rausch(a, b, .4, 9); staub = np.where(im > 0, np.clip((1.0 - z) / .8, 0, 1) ** 1.3 * (.12 + .6 * n1) + .08 * n1, staub)
    # ---- Rad, Gummi, Spiegel
    a, b = X - F['rad'][0] - .36, Y - F['rad'][1] - .36; r = np.hypot(a, b) / Rr; th = np.arctan2(b, a); leg(k((r - 1.04) * Rr), (.022, .022, .023), (0, .88, 0)); leg(k((np.abs(r - .84) - .012) * Rr), (.04, .04, .04), (0, .8, 0)); leg(k((r - .71) * Rr), (.5, .51, .52), (0, .3, .7)); n = {'auto_kombi': 7, 'auto_stufe': 10, 'auto_hoch': 6}.get(name, 5); q = np.abs(((th / (2 * PI) * n) % 1) - .5) * 2 * PI / n * r; loch = np.minimum(q - (.09 + .05 * r), np.minimum(.64 - r, r - .2)); leg(k(-loch * Rr), (.012, .012, .013), (0, .8, 0)); leg(k((np.abs(r - .06) - .05) * Rr) * 0 + k((r - .09) * Rr), (.2, .2, .21), (0, .35, .5))
    leg(((X > F['spiegel'][0] - .02) & (X < F['spiegel'][0] + .2) & (Y > F['spiegel'][1] - .02) & (Y < F['spiegel'][1] + .16)).astype(np.float32), *lack); staub = np.where(r < 1.05, .05 + .12 * rausch(a, b, .15, 11), staub * .45); val[..., 1] = np.clip(val[..., 1] + staub * .7, 0, 1); return col, val, staub
