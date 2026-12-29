# Festgemachte Boote für moebel.py: offenes Motorboot, Motorboot unter blauer Plane, flaches Ruderboot, Hausboot, dazu ein einfacher Pfahl zum Festmachen.
# Eigene Formen, keine Marke. Die Wasserlinie liegt auf Höhe 0, der Bug zeigt nach -y (auf der Seite +z).
from moebel_lib import *

def rumpf(s, L, W, F, sprung, aussen, innen, rand, kiel=-.26, heck=.86, spitz=.52, boden=-.03, dicke=.045):
    """Schale aus Querschnitten: L Länge, W Breite, F Bordhöhe hinten, sprung: um so viel höher liegt der Bug. innen=None: ohne Innenseite. Rückgabe: Stelle t (0 Bug, 1 Heck) zu y, halber Breite, Bordhöhe"""
    N = 15 if s.fein else 6; P = [(0, 0), (.45, .04), (.78, .2), (.94, .52), (1, 1)] if s.fein else [(0, 0), (.86, .28), (1, 1)]; n = len(P)
    def ort(t):
        u = min(1, t / spitz); b = W / 2 * (1 - (1 - u) ** 2.3) * (1 - (1 - heck) * max(0, (t - spitz) / (1 - spitz)) ** 2); return -L / 2 + t * L, max(b, .012), F + sprung * (1 - t) ** 2.2
    def reihe(t, weg, unten):
        y, b, zh = ort(t); v = min(1, t / .28); zk = kiel * v ** .7 + (F * .35) * (1 - v); b = max(b - weg, .004); h = [(b * px, y + .42 * (1 - pz) * (1 - t) ** 5 - (weg if t == 1 else 0), max(lerp(zk, zh, pz) + weg * (pz < 1), unten)) for px, pz in P]; return [(-x, a, z) for x, a, z in h[:0:-1]] + h
    ts = [(i / N) ** 1.25 for i in range(N + 1)]; m = 2 * n - 1; A = [q for t in ts for q in reihe(t, 0, -9)]
    s._netz(A, [[i * m + k, (i + 1) * m + k, (i + 1) * m + k + 1, i * m + k + 1] for i in range(N) for k in range(m - 1)], aussen); s.face(A[N * m:], aussen, (0, 1, 0))
    if innen:
        B = [q for t in ts for q in reihe(t, dicke, boden)]; s._netz(B, [[i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k] for i in range(N) for k in range(m - 1)], innen); s.face(B[N * m:], innen, (0, -1, 0))
    for q in (-1, 1):   # Dollbord
        K = [Vector((q * (ort(t)[1] - dicke * .4), ort(t)[0], ort(t)[2])) for t in ts]
        if s.fein: s.rohr(K, .034, rand, 6)
        else: s._netz([p + Vector((d, 0, .02)) for p in K for d in (-.04, .04)], [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(N)], rand)
    y, b, zh = ort(1); s.box(-b, b, y - .05, y + .012, zh - .05, zh + .028, rand, fase=.008); return ort
def bank(s, ort, t, m='latte', tief=.24, unter=.13):
    y, b, zh = ort(t); s.box(-b + .035, b - .035, y - tief / 2, y + tief / 2, zh - unter - .03, zh - unter, m, fase=.006)
def motor(s, ort, haube='schwarz'):
    y, b, zh = ort(1); s.schlauch([(0, y + .02, zh + .2, .1, .1), (0, y + .06, zh + .22, .15, .17), (0, y + .26, zh + .23, .155, .18), (0, y + .4, zh + .2, .11, .12)], haube, 12, p=3.2); s.box(-.07, .07, y + .06, y + .2, -.35, zh + .08, 'schwarz', fase=.015); s.box(-.12, .12, y - .07, y + .07, zh - .16, zh + .1, 'grau', fase=.01)
    if s.fein: s.stab((0, y + .02, zh + .24), (.06, y - .42, zh + .3), .016, .02, 'schwarz', 6)
def fender(s, ort, ts=(.42, .72)):
    for t in ts:
        for q in (-1, 1): y, b, zh = ort(t); s.dreh([(.02, 0), (.065, .05), (.07, .22), (.065, .38), (.02, .43)], 'weiss', 9, T(q * (b + .075), y, zh - .5)); s.fein and s.stab((q * (b + .06), y, zh - .08), (q * (b - .02), y, zh + .03), .007, .007, 'tuchfest', 4)

def boot_offen(fein):
    s = Stueck('boot_offen', fein); o = rumpf(s, 5.6, 1.9, .46, .3, 'bootslack', 'weiss', 'latte'); bank(s, o, .42); bank(s, o, .64); bank(s, o, .9, tief=.42); motor(s, o)
    N = 6 if fein else 2; ts = [.012 + .2 * i / N for i in range(N + 1)]; K = [(q * max(.004, o(t)[1] - .03), o(t)[0], o(t)[2] - .012) for t in ts for q in (-1, 1)]; s._netz(K, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(N)], 'latte'); y, b, zh = o(ts[-1]); u = b * .66; Q = [(-u, -.02), (u, -.02), (b * .86, zh * .45), (b - .05, zh - .012), (-b + .05, zh - .012), (-b * .86, zh * .45)]; [s.face([(a, y + d, c) for a, c in Q], 'latte', (0, d, 0)) for d in (-.012, .012)]   # Schott, unten schmal wie der Rumpf
    if fein: fender(s, o); s.dreh([(.035, 0), (.03, .09), (.05, .1), (.05, .115)], 'zink', 8, T(0, o(.1)[0], o(.1)[2] - .01)); s.ring((.2, o(.3)[0] + .2, .02), (0, 0, 1), .15, .02, 'tuchfest', 14, 5); s.dreh([(.1, 0), (.12, .24)], 'rot', 12, T(-.35, o(.8)[0], -.02)); s.stab((.5, o(.36)[0], .14), (.42, o(.88)[0], .2), .02, .02, 'latte', 6)
    return s
def boot_plane(fein):
    s = Stueck('boot_plane', fein); o = rumpf(s, 5.3, 1.86, .48, .28, 'lattefarbe', None, 'gummi'); motor(s, o, 'weiss'); N = 18 if fein else 6; U = [-1, -.985, -.7, -.36, 0, .36, .7, .985, 1] if fein else [-1, -.97, 0, .97, 1]; m = len(U); V = []
    for i in range(N + 1):
        t = lerp(.02, .985, i / N); y, b, zh = o(t); hoch = .36 * max(0, math.sin(PI * min(1, t * .86 + .1))) ** .7
        for u in U: a = abs(u); V.append((math.copysign(b + (.05 if a == 1 else .03), u) * (1 if a == 1 else a) if a else 0, y, zh - .13 - .02 * math.sin(t * 60) if a == 1 else zh + .035 + hoch * (1 - a ** 1.5) - (.028 * abs(math.sin(t * 5 * PI)) * (1 - a) * 1.6 if fein else 0) + (.012 * math.sin(t * 41 + u * 6) * a if fein else 0)))
    s._netz(V, [[i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k] for i in range(N) for k in range(m - 1)], 'tuchblau')
    for e, w in ((0, (0, -1, .3)), (N, (0, 1, .3))): s.face(V[e * m:(e + 1) * m], 'tuchblau', w)
    if fein:
        for t in (.25, .5, .75):   # Gurte über der Plane
            i = round((t - .02) / .965 * N); K = [Vector(p) + Vector((0, 0, .006)) for p in V[i * m:(i + 1) * m]]; s._netz([p + Vector((0, d, 0)) for p in K for d in (-.016, .016)], [[2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1] for k in range(m - 1)], 'tuchfest')
        fender(s, o, (.35, .75))
    return s
def boot_ruder(fein):
    """Flacher Kahn aus Holz, wie er in Lagunen und auf Kanälen liegt"""
    s = Stueck('boot_ruder', fein); o = rumpf(s, 5.2, 1.3, .3, .34, 'lattefarbe', 'latte', 'latte', kiel=-.12, heck=.62, spitz=.46, boden=-.05, dicke=.03); bank(s, o, .36, tief=.2, unter=.1); bank(s, o, .62, tief=.2, unter=.1); bank(s, o, .9, tief=.34, unter=.08)
    for q in (-1, 1): s.stab((q * .22, o(.2)[0] + .1, .24), (q * .3, o(.86)[0], .23), .022, .02, 'latte', 6); s.box(q * .3 - .07, q * .3 + .07, o(.86)[0] - .02, o(.86)[0] + .5, .215, .235, 'latte', fase=.004)
    if fein: s.ring((-.1, o(.75)[0], -.03), (0, 0, 1), .16, .02, 'tuchfest', 14, 5); s.dreh([(.09, 0), (.11, .2)], 'gruen', 10, T(.2, o(.5)[0], -.045)); [s.box(-.5, .5, o(t)[0] - .02, o(t)[0] + .02, -.045, -.02, 'latte') for t in (.45, .54, .72)]
    return s
def hausboot(fein):
    s = Stueck('hausboot', fein); L, W = 15.6, 4.1; N = 7 if fein else 2; um = []
    for q, a0 in ((1, 0), (-1, 1)): um += [(q * (W / 2 - .9 * (1 - math.cos(t * PI / 2))), -L / 2 + .9 - .9 * math.sin(t * PI / 2)) for t in ([k / N for k in range(N + 1)] if q > 0 else [1 - k / N for k in range(N + 1)])]
    um = [(W / 2, L / 2)] + um + [(-W / 2, L / 2)]; n = len(um); V = [(x * f, y, z) for z, f in ((-.5, .96), (.12, 1), (.78, 1)) for x, y in um]
    s._netz(V, [[r * n + k, r * n + (k + 1) % n, (r + 1) * n + (k + 1) % n, (r + 1) * n + k][::-1] for r in range(2) for k in range(n)], ['schwarz' if r else 'algen' for r in range(2) for _ in range(n)]); s.face(V[2 * n:], 'brett', (0, 0, 1))
    for k in range(n):   # Scheuerleiste
        a, b = Vector(V[2 * n + k]), Vector(V[2 * n + (k + 1) % n])
        if fein and (b - a).length > .02: s.stab(a, b, .05, .05, 'eisen', 5)
    y0, y1, x1, z0, z1 = -5.6, 6.6, 1.62, .78, 2.95; s.box(-x1, x1, y0, y1, z0, z1, 'lattefarbe', ohne='uo'); s.box(-x1 - .16, x1 + .16, y0 - .2, y1 + .2, z1, z1 + .13, 'grau', fase=.02); s.box(-x1 - .02, x1 + .02, y0 - .02, y1 + .02, z0, z0 + .12, 'schwarz', ohne='uo')
    i = s.zahl()   # ein Fenster, die übrigen teilen sich seinen Platz im Bild
    s.box(x1 - .01, x1 + .05, -5.0, -3.6, 1.55, 2.6, 'weiss', ohne='l', fase=.012); s.box(x1 + .04, x1 + .056, -4.9, -4.34, 1.65, 2.5, 'glas', ohne='l'); s.box(x1 + .04, x1 + .056, -4.26, -3.7, 1.65, 2.5, 'glas', ohne='l'); M = [T(0, d, 0) for d in (2.3, 4.6, 6.9, 9.2)]; D = R(180, 'Z') @ T(0, -.0, 0); s.kopie(i, *M, *[T(0, .4, 0) @ D @ T(0, d, 0) for d in (0, 2.3, 4.6, 6.9, 9.2) if d != 4.6])
    s.box(-.5, .5, y0 - .05, y0 + .02, z0, z0 + 2.0, 'latte', fase=.01); s.box(-.36, .36, y0 - .065, y0 - .04, z0 + .95, z0 + 1.8, 'glas'); s.box(-1.4, -.7, y0 - .04, y0 + .02, 1.6, 2.5, 'glas'); s.box(.7, 1.4, y0 - .04, y0 + .02, 1.6, 2.5, 'glas')
    s.dreh([(.09, 0), (.09, .7), (.15, .72), (.15, .8), (0, .88)], 'zink', 10, T(.9, 3.6, z1 + .12)); s.box(-.9, .5, -1.6, .2, z1 + .12, z1 + .3, 'weiss', fase=.02); s.box(-.82, .42, -1.52, .12, z1 + .29, z1 + .31, 'glas')
    for x, y, h, b in ((-1.45, -6.4, .42, .5), (1.45, -6.5, .42, .42), (1.35, 7.2, .42, .5), (-1.4, 7.1, .42, .4)):   # Kübel mit Büschen
        s.dreh([(.17, 0), (.22, .34)], 'ton', 10, T(x, y, .78)); rng = np.random.default_rng(int(y * 10 + x * 3) + 99)
        for k in range(26 if fein else 5): a, e, r = rng.random() * 2 * PI, rng.random() * 1.2 + .1, b * (.5 + .5 * rng.random()) * (1 if fein else 1.1); p = Vector((x + math.cos(a) * math.cos(e) * r * .8, y + math.sin(a) * math.cos(e) * r * .8, .78 + .36 + math.sin(e) * r)); w = (.13 if fein else .3); u = Vector((-math.sin(a), math.cos(a), .2)).normalized() * w; v = Vector((math.cos(a) * .5, math.sin(a) * .5, .8)).normalized() * w; q = [p - u - v, p + u - v, p + u * .5 + v, p - u * .5 + v]; m = ('blatt1', 'blatt2', 'blatt3')[k % 3]; s.face(q, m); s.face(q[::-1], m)
    if fein: s.rohr([(-1.95, -7.0, .78), (-1.95, -7.0, 1.7), (-1.95, -5.7, 1.7), (-1.95, -5.7, .78)], .02, 'zink', 6)
    return s
def pfahl(fein):
    s = Stueck('pfahl', fein); s.dreh([(.1, -1.4), (.105, .2), (.1, 1.5), (.085, 2.1), (.03, 2.17)], ['algen', 'eiche', 'eiche', 'eiche'], 10, R(3.5, 'X') @ R(2, 'Y')); return s

STUECKE = {'boot_offen': (boot_offen, 1024, 512, .4), 'boot_plane': (boot_plane, 1024, 512, .4), 'boot_ruder': (boot_ruder, 512, 512, .4), 'hausboot': (hausboot, 1024, 512, .4), 'pfahl': (pfahl, 256, 128, .5)}

def nachmalen(name, x, y, z, col, val, rausch):
    """Algenrand an der Wasserlinie, verwitterter Lack. Rückgabe: Staub"""
    n = rausch(x + y, z * 1.4, .5, 23); g = np.clip((.09 + .05 * n - z) / .09, 0, 1) * (z > -.6); g = np.where(name == 'pfahl', np.clip((.45 + .2 * n - z) / .3, 0, 1), g)[..., None] * .8; col[:] = col * (1 - g) + np.array((.03, .04, .018)) * g; val[..., 0] *= 1 - g[..., 0]; val[..., 1] = np.clip(val[..., 1] + .25 * (n - .4), .05, 1); return .04 + .2 * np.clip(n - .35, 0, 1) + .12 * np.clip((.3 - z) / .3, 0, 1) * n
