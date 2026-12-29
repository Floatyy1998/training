# Hunde: Körperform aus Maßen der Rasse. Alles in Metern, x links, y oben, z vorn, der Boden ist y = 0 und die Körpermitte z = 0.
# Der Körper entsteht als weiche Vereinigung von Muskeln und Knochenpartien (Abstandsfeld), daraus zieht OpenVDB ein glattes Netz.
# So sitzen Haut, Gelenke und Knochen der Bewegung bei jeder Rasse von selbst richtig aufeinander.
import math
import numpy as np

V = lambda *a: np.array(a, dtype=float)


def glatt(a, b, k):
    """Weiches Minimum zweier Abstandsfelder, k ist die Breite des Übergangs in Metern"""
    h = np.clip(k - np.abs(a - b), 0, None) / k
    return np.minimum(a, b) - h * h * h * k / 6


def norm(v):
    return v / (np.linalg.norm(v) or 1)


# ---------- Formen: jede ist eine Funktion Punkte (N,3) -> Abstand (N) ----------
def kegel(a, b, ra, rb, quer=1.0, bauch=0.0):
    """Runder Kegel von a nach b. quer staucht ihn in x, bauch wölbt die Mitte (Muskel)"""
    a, b = V(*a), V(*b); d = b - a; ll = float(d @ d) or 1e-9; s = V(1 / quer, 1, 1)
    def f(P):
        t = np.clip((P - a) @ d / ll, 0, 1); r = ra + (rb - ra) * t + bauch * np.sin(np.pi * t)
        o = (P - a - t[:, None] * d) * s
        return (np.sqrt((o * o).sum(1)) - r) * min(1, quer)
    r = max(ra, rb) + abs(bauch); f.box = np.minimum(a, b) - r * max(1, quer), np.maximum(a, b) + r * max(1, quer)
    return f


def ei(c, r, dreh=None):
    """Ellipsoid. dreh ist eine 3x3-Matrix, deren Zeilen die eigenen Achsen sind"""
    c, r = V(*c), V(*r)
    def f(P):
        q = P - c
        if dreh is not None: q = q @ dreh.T
        k0 = np.sqrt(((q / r) ** 2).sum(1)) + 1e-9; k1 = np.sqrt(((q / r ** 2) ** 2).sum(1)) + 1e-9
        return k0 * (k0 - 1) / k1
    f.box = c - r.max(), c + r.max()
    return f


def rx(grad):
    """Achsen, um die Querachse geneigt: positiv kippt die lange Achse oben nach hinten"""
    a = math.radians(grad); c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def rumpf(st, n=2.0):
    """Schlauch entlang z: st = [(z, Rückenhöhe, Bauchhöhe, halbe Breite, Höhe der breitesten Stelle 0..1), ...] von hinten nach vorn"""
    st = np.array(st, dtype=float); zz = np.linspace(st[0, 0], st[-1, 0], 240)
    # glatte Kurve durch die Stützstellen (Catmull-Rom), damit Rücken und Bauch keine Knicke haben
    def kurve(y):
        x = st[:, 0]; m = np.gradient(y, x); i = np.clip(np.searchsorted(x, zz) - 1, 0, len(x) - 2); h = x[i + 1] - x[i]; t = (zz - x[i]) / h
        return (2 * t ** 3 - 3 * t ** 2 + 1) * y[i] + (t ** 3 - 2 * t ** 2 + t) * h * m[i] + (-2 * t ** 3 + 3 * t ** 2) * y[i + 1] + (t ** 3 - t ** 2) * h * m[i + 1]
    T, B, W, K = (kurve(st[:, i]) for i in range(1, 5))
    def f(P):
        z = np.clip(P[:, 2], zz[0], zz[-1]); t, b, w, k = (np.interp(z, zz, a) for a in (T, B, W, K))
        c = b + (t - b) * k; dy = P[:, 1] - c; h = np.where(dy > 0, t - c, c - b); x = np.abs(P[:, 0]); dz = np.abs(P[:, 2] - z)
        w = np.maximum(w, 1e-3); h = np.maximum(h, 1e-3)
        k1 = np.sqrt((x / w ** 2) ** 2 + (dy / h ** 2) ** 2) + 1e-9; k0 = np.sqrt((x / w) ** 2 + (dy / h) ** 2) + 1e-9
        if n != 2: kn = ((x / w) ** n + (np.abs(dy) / h) ** n) ** (1 / n) + 1e-9; k1 = k1 * kn / k0; k0 = kn
        d = np.where(k0 > .3, k0 * (k0 - 1) / k1, -np.minimum(w, h) * .7)
        return np.where(dz > 0, np.sqrt(np.maximum(d, 0) ** 2 + dz ** 2), d)
    f.box = V(-9, -9, -9), V(9, 9, 9)
    return f


# ---------- Rassen ----------
# H Widerrist, lang: Rumpflänge im Verhältnis zur Höhe, brust: Tiefe der Brust, breit: halbe Breite des Brustkorbs, bein: Dicke der Läufe,
# kruppe: wie weit die Kruppe abfällt, hals: Länge und Winkel, kopf: Maße in Metern, ohr und rute: Form
RASSEN = {
    'golden': dict(name='Golden Retriever', H=.58, lang=1.06, brust=.50, breit=.112, bein=1.04, kruppe=.03, taille=.10, hals=(.225, 40), halsdick=.076, winkel=1.0, kopfneig=-7,
                   kopf=dict(L=.240, W=.130, HO=.108, F=.110, FB=.080, FS=.068, FHB=.076, FHS=.065, stirn=.018, lefze=.012, backe=.9), ohr='haenge', ohrmass=(.100, .074), rute='saebel_hoch', rutelang=.36, rutedick=.020),
    'schaefer': dict(name='Deutscher Schäferhund', H=.62, lang=1.13, brust=.47, breit=.106, bein=1.0, kruppe=.10, taille=.11, hals=(.245, 40), halsdick=.074, winkel=1.12, kopfneig=-12,
                     kopf=dict(L=.262, W=.124, HO=.108, F=.130, FB=.074, FS=.050, FHB=.070, FHS=.048, stirn=.012, lefze=.004, backe=.8), ohr='steh', ohrmass=(.118, .078), rute='haenge', rutelang=.42, rutedick=.020),
    'husky': dict(name='Husky', H=.57, lang=1.06, brust=.47, breit=.106, bein=1.0, kruppe=.04, taille=.10, hals=(.205, 44), halsdick=.078, winkel=1.0, kopfneig=-12,
                  kopf=dict(L=.236, W=.128, HO=.106, F=.112, FB=.070, FS=.046, FHB=.066, FHS=.046, stirn=.018, lefze=.003, backe=1.0), ohr='steh_rund', ohrmass=(.088, .072), rute='sichel', rutelang=.36, rutedick=.020),
    'jack': dict(name='Jack Russell', H=.31, lang=1.05, brust=.50, breit=.060, bein=1.12, kruppe=.02, taille=.08, hals=(.108, 52), halsdick=.040, winkel=.95, kopfneig=-10,
                 kopf=dict(L=.168, W=.092, HO=.078, F=.074, FB=.052, FS=.036, FHB=.048, FHS=.034, stirn=.012, lefze=.003, backe=1.0), ohr='kipp', ohrmass=(.068, .056), rute='hoch', rutelang=.125, rutedick=.011),
    'dackel': dict(name='Dackel', H=.23, lang=1.95, brust=.70, breit=.066, bein=1.35, kruppe=.04, taille=.08, hals=(.108, 46), halsdick=.042, winkel=.9, kopfneig=-12,
                   kopf=dict(L=.186, W=.084, HO=.072, F=.094, FB=.046, FS=.030, FHB=.046, FHS=.030, stirn=.005, lefze=.004, backe=.7), ohr='haenge_lang', ohrmass=(.100, .064), rute='saebel_hoch', rutelang=.21, rutedick=.012),
    'misch': dict(name='Mischling', H=.48, lang=1.08, brust=.47, breit=.086, bein=1.02, kruppe=.04, taille=.10, hals=(.185, 45), halsdick=.059, winkel=1.0, kopfneig=-12,
                  kopf=dict(L=.212, W=.112, HO=.094, F=.100, FB=.064, FS=.047, FHB=.060, FHS=.045, stirn=.015, lefze=.005, backe=.9), ohr='kipp', ohrmass=(.094, .068), rute='kringel', rutelang=.30, rutedick=.016),
}


class Hund:
    """Gelenke, Formen und Knochen einer Rasse in der Ruhelage (stehend)"""
    def __init__(s, id):
        s.id = id; s.r = R = RASSEN[id]; H = s.H = R['H']; Lg = H * R['lang']; s.Lg = Lg; w = R['winkel']; kurz = id == 'dackel'
        b = s.b = R['bein'] * (H / .6 if H > .4 else (.34 if kurz else .56))
        # Seitenansicht: Vorderbein unter dem Widerrist, Hinterbein hinter der Hüfte
        vz = Lg * .5 - H * (.20 if not kurz else .34); hz = -Lg * .5 + H * (.17 if not kurz else .30)
        br = R['breit']; bv = br * (.70 if not kurz else .80); bh = br * (.62 if not kurz else .75); s.bv, s.bh = bv, bh
        J = s.J = {}
        J['schulterblatt'] = V(br * .30, H * .955, vz - H * .015); J['bug'] = V(br * .82, H * (.665 if not kurz else .60), vz + H * .165)
        J['ellbogen'] = V(bv * 1.02, H * (.515 if not kurz else .44), vz - H * .02); J['hand'] = V(bv * .98, H * (.195 if not kurz else .20), vz + H * .005)
        J['vballen'] = V(bv, H * .060 if not kurz else H * .085, vz + H * .035); J['vzehe'] = V(bv, J['vballen'][1] * .55, J['vballen'][2] + .052 * b)
        J['huefte'] = V(br * .52, H * (.775 if not kurz else .74), hz + H * .055); J['knie'] = V(bh * 1.08, H * (.505 if not kurz else .46), hz + H * .19 * w)
        J['sprung'] = V(bh * .95, H * (.262 if not kurz else .27), hz - H * .095 * w); J['hballen'] = V(bh * .97, H * .055 if not kurz else H * .08, hz - H * .045 * w); J['hzehe'] = V(bh * .97, J['hballen'][1] * .55, J['hballen'][2] + .050 * b)
        s.vz, s.hz = vz, hz; kr = R['kruppe']; s.brust_y = H * (1 - R['brust'])
        # Wirbelsäule von der Kruppe bis zum Hals
        s.sp = [V(0, H * (.90 - kr * .5), hz + H * .02), V(0, H * .895, hz + (vz - hz) * .30), V(0, H * .875, hz + (vz - hz) * .62), V(0, H * .845, vz - H * .02)]
        hl, hw = R['hals']; hw = math.radians(hw); h0 = V(0, H * .84, vz + H * .075); h1 = h0 + V(0, math.sin(hw), math.cos(hw)) * hl * .5; h2 = h0 + V(0, math.sin(hw * 1.02), math.cos(hw * 1.02)) * hl
        s.hals = [h0, h1, h2]
        K = R['kopf']; ne = math.radians(R['kopfneig']); s.kv = V(0, math.sin(ne), math.cos(ne)); s.ku = V(0, math.cos(ne), -math.sin(ne)); s.ko = h2 + s.kv * (-K['L'] * .05) + s.ku * (K['HO'] * .16)
        s.kopf = lambda x, u, f: V(x, 0, 0) + s.ko + s.ku * u + s.kv * f
        # Rute
        rb = V(0, H * (.885 - kr), -Lg * .5 + H * .045); rl = R['rutelang']; n = 15; s.rute = [rb]; form = R['rute']
        for i in range(1, n + 1):
            t = i / n
            a = {'haenge': -72 + 34 * t, 'saebel_hoch': -14 + 16 * t, 'sichel': 58 + 128 * t ** 1.3, 'hoch': 62 + 22 * t, 'kringel': 50 + 170 * t}[form] if i > 1 else {'haenge': -52, 'saebel_hoch': -18, 'sichel': 40, 'hoch': 52, 'kringel': 38}[form]
            a = math.radians(a); s.rute.append(s.rute[-1] + V(.012 * t * t if form in ('sichel', 'kringel') else 0, math.sin(a), -math.cos(a)) * rl / n)
        s.krallen = []; s.lid = []; s.formen()

    def formen(s):
        """Teile je Knochen: (Knochen, Form, weicher Übergang)"""
        J, H, R, b, br = s.J, s.H, s.r, s.b, s.r['breit']; vz, hz = s.vz, s.hz; Lg = s.Lg; kr = R['kruppe']; by = s.brust_y; tl = R['taille']; s.teile = T = []
        add = lambda k, f, w=.03: T.append((k, f, w * (H / .6) ** .8))
        # Rumpf: Kruppe, Lende, Brustkorb, Vorbrust
        hinten = -Lg * .5 + H * .02; vorn = Lg * .5 - H * .015
        add('rumpf', rumpf([
            (hinten, H * (.835 - kr), H * (.735 - kr * .6), br * .34, .5), (hinten + H * .07, H * (.90 - kr * .75), H * (.655 - kr * .3), br * .66, .52), (hz + H * .10, H * (.945 - kr * .35), H * (.60 + tl * .25), br * .80, .55),
            (hz + (vz - hz) * .42, H * .955, H * (.53 + tl), br * .84, .56), (hz + (vz - hz) * .66, H * .952, by + H * .055, br * .99, .56), (vz - H * .10, H * .960, by, br * 1.0, .58), (vz + H * .02, H * .972, by + H * .012, br * .93, .60), (vz + H * .13, H * .935, by + H * .085, br * .74, .56), (vorn, H * .84, by + H * .185, br * .44, .5)]), .03)
        for sx in (1, -1):
            m = V(sx, 1, 1); P = {k: v * m for k, v in J.items()}; L = 'L' if sx > 0 else 'R'
            # Vorhand: Schulterblatt mit Muskeln, Oberarm mit Trizeps, Unterarm, Mittelfuß
            add('schulter' + L, ei((br * .70 * sx, H * .775, vz + H * .035), (br * .36, H * .165, H * .105), rx(24)), .05)
            add('oberarm' + L, kegel(P['bug'] - V(.018 * sx, 0, .012), P['ellbogen'] + V(-.010 * sx, .012, 0), .036 * b, .035 * b, .74), .06)
            add('oberarm' + L, ei(P['ellbogen'] + V(-.012 * sx, .075 * b, -.030 * b), (.026 * b, .085 * b, .050 * b), rx(-24)), .05)
            add('unterarm' + L, kegel(P['ellbogen'], P['hand'], .0315 * b, .0205 * b, .82, .003 * b), .022); add('unterarm' + L, ei(P['ellbogen'] + V(0, .012 * b, -.030 * b), (.013 * b, .022 * b, .016 * b)), .02)
            add('unterarm' + L, ei(P['ellbogen'] * .72 + P['hand'] * .28 + V(.004 * sx, 0, .010 * b), (.021 * b, .062 * b, .024 * b), rx(3)), .03)
            add('hand' + L, ei(P['hand'], (.0205 * b, .024 * b, .0215 * b)), .02); add('hand' + L, kegel(P['hand'], P['vballen'] + V(0, .006, 0), .0185 * b, .0185 * b, 1.06), .016)
            s.pfote(add, 'pfoteV' + L, P['vballen'], b * 1.04, sx)
            # Hinterhand: Keule, Schenkel, Sprunggelenk
            add('oberschenkel' + L, ei(((br * .56 + .004) * sx, H * .70, hz + H * .055), (br * .40, H * .165, H * .150), rx(18)), .05)
            add('oberschenkel' + L, kegel(P['huefte'] + V(.004 * sx, 0, 0), P['knie'] + V(-.004 * sx, 0, -.012 * b), .070 * b, .043 * b, .60, .008 * b), .05)
            add('oberschenkel' + L, ei(P['knie'] * .45 + P['huefte'] * .55 + V(-.004 * sx, -.012, -.070 * b), (.030 * b, .090 * b, .046 * b), rx(26)), .05)
            add('unterschenkel' + L, kegel(P['knie'], P['sprung'] + V(0, .008, .010 * b), .0385 * b, .0185 * b, .72), .03); add('unterschenkel' + L, ei(P['knie'] * .62 + P['sprung'] * .38 + V(0, 0, -.006 * b), (.022 * b, .060 * b, .028 * b), rx(-46 * R['winkel'])), .03)
            # Achillessehne bis zum Fersenbein
            add('unterschenkel' + L, kegel(P['knie'] * .42 + P['sprung'] * .58 + V(0, .012 * b, -.026 * b), P['sprung'] + V(0, .026 * b, -.020 * b), .013 * b, .0095 * b, .8), .016)
            add('mittelfuss' + L, ei(P['sprung'] + V(0, .012 * b, -.010 * b), (.0165 * b, .026 * b, .021 * b), rx(12)), .016); add('mittelfuss' + L, kegel(P['sprung'], P['hballen'] + V(0, .006, 0), .0180 * b, .0165 * b, .92), .016)
            s.pfote(add, 'pfoteH' + L, P['hballen'], b * .94, sx)
        # Hals: an der Kehle schmaler, zum Rumpf breit
        h0, h1, h2 = s.hals; hd = R['halsdick']
        add('hals1', kegel(h0 + V(0, -H * .055, -H * .02), h1, hd * 1.34, hd * 1.0, .84), .06); add('hals2', kegel(h1, h2 + V(0, -.004, 0), hd * 1.0, hd * .80, .88), .05)
        add('hals1', ei(h0 + V(0, -H * .16, H * .035), (br * .52, H * .125, H * .085), rx(20)), .06)
        s.kopfform(add)
        for i in range(len(s.rute) - 1):
            d = R['rutedick']; add('rute%d' % (min(4, i // 3) + 1), kegel(s.rute[i], s.rute[i + 1], d * (1.25 - .75 * i / 15), d * (1.25 - .75 * (i + 1) / 15)), .002 if i else .03)

    def pfote(s, add, k, p, b, sx):
        """Vier Zehen und der Ballen. Die beiden mittleren Zehen stehen weiter vorn"""
        y = p[1]; zy = max(.0125 * b, y * .42)
        add(k, ei((p[0], y * .62, p[2] + .004 * b), (.026 * b, y * .60, .029 * b)), .012)
        for q, vor, gr in ((-.021, .020, .92), (-.0078, .034, 1.0), (.0078, .034, 1.0), (.021, .020, .92)):
            c = V(p[0] + q * b, zy, p[2] + vor * b); add(k, ei(c, (.0102 * b * gr, zy, .0190 * b * gr), rx(-10)), .0045)
            add(k, kegel(V(p[0] + q * b * .8, y * 1.05, p[2] + .006 * b), c + V(0, zy * .45, 0), .0105 * b, .0088 * b), .008)
            s.krallen.append((k, c + V(0, zy * .02, .0165 * b * gr), .0036 * b, .0125 * b))

    def kopfform(s, add):
        K, c = s.r['kopf'], s.kopf; L, W, HO, F = K['L'], K['W'], K['HO'], K['F']; A = np.array([V(1, 0, 0), s.ku, s.kv]); S = L - F  # S: vom Hinterhaupt bis zum Stopp
        E = lambda p, r, w=.02: add('kopf', ei(c(*p), r, A), w); st = K['stirn']
        E((0, 0, S * .50), (W * .47, HO * .47, S * .60)); E((0, HO * .10, S * .16), (W * .30, HO * .34, S * .34), .03)          # Hirnschädel, Hinterhaupt
        for sx in (1, -1):
            E((W * .20 * sx, HO * .20 + st * .25, S * .80), (W * .19, HO * .17, S * .22), .03)         # Brauen
            E((W * .33 * sx, -HO * .16, S * .62), (W * .19 * K['backe'], HO * .30, S * .36), .025)    # Jochbein und Backe
            E((W * .24 * sx, -HO * .36, S * .52), (W * .17, HO * .17, S * .38))                       # Kieferwinkel
        # Fang als Schlauch vom Stopp bis zur Nase: oben gerade, vorn kantig. Darunter der Unterkiefer, die Kerbe dazwischen ist die Maulspalte
        y0 = HO * .115 - st * .8; fb, fs, hb, hs, lf = K['FB'], K['FS'], K['FHB'], K['FHS'], K['lefze']; m = lambda t, a, b: a + (b - a) * t
        def lokal(g, lo, hi):
            f = lambda P: g((P - s.ko) @ A.T); e = np.array([s.kopf(x, u, v) for x in (lo[0], hi[0]) for u in (lo[1], hi[1]) for v in (lo[2], hi[2])]); f.box = e.min(0), e.max(0); return f
        kasten = V(-fb, y0 - hb * 1.6, S * .2), V(fb, y0 + hb, L + .02)
        st_oben = [(S * .70, y0 + st * .5, y0 - hb * .80, fb * .46, .42)] + [(S * .92 + (L - .010 - S * .92) * t, y0 + st * .16 * (1 - t) ** 3, y0 - m(t, hb, hs) * .80 - lf * math.sin(math.pi * min(1, t * 1.15)) , m(t ** .75, fb, fs) * .5, .40) for t in (0, .25, .5, .75, .93)] + [(L - .002, y0 - hs * .06, y0 - hs * .66, fs * .40, .5)]
        add('kopf', lokal(rumpf(st_oben, 2.7), *kasten), .016)
        st_unten = [(S * .42, y0 - hb * .55, y0 - hb * 1.02, fb * .46, .5), (S * .95, y0 - hb * .66, y0 - hb * 1.13, fb * .40, .5), (L - F * .55, y0 - m(.45, hb, hs) * .70, y0 - m(.45, hb, hs) * 1.12, m(.45, fb, fs) * .37, .5), (L - F * .20, y0 - hs * .72, y0 - hs * 1.08, fs * .33, .5), (L - F * .10, y0 - hs * .76, y0 - hs * .98, fs * .22, .5)]
        add('kopf', lokal(rumpf(st_unten, 2.4), *kasten), .005); E((0, -HO * .36, S * .50), (W * .24, HO * .18, S * .42), .03)
        s.maul = y0 - hb * .80, y0 - hs * .72; s.nase = c(0, y0 - hs * .20, L - .003); s.naser = V(fs * .30, hs * .25, fs * .17); add('kopf', ei(s.nase - s.kv * .003, s.naser, A), .006)
        # Augen: mandelförmig, leicht nach außen. Die Lider sind ein Wulst um den Augapfel
        s.augenr = .0110 * (W / .125) ** .55
        for sx in (1, -1): s.lid.append((c(W * .240 * sx, HO * .125 + st * .10, S * .975 - W * .012), norm(s.kv * .80 + V(sx, 0, 0) * .56 + s.ku * .10)))

    # ---------- Feld ----------
    def feld(s, P):
        d = np.full(len(P), .06)
        for k, f, w in s.teile:                                                                      # nur dort rechnen, wo das Teil überhaupt wirkt
            lo, hi = f.box; m = np.flatnonzero(((P > lo - w - .012) & (P < hi + w + .012)).all(1))
            if len(m): d[m] = glatt(d[m], f(P[m]), w)
        a = s.augenr
        for p, bl in s.lid:                                                                          # Augenhöhle mit Lidern
            q = P - p; r = np.sqrt((q * q).sum(1)); nah = r < a * 3
            if not nah.any(): continue
            v = q[nah] @ bl; hoch = q[nah] @ s.ku; quer = np.sqrt(np.maximum(r[nah] ** 2 - v ** 2 - hoch ** 2, 0))
            wulst = np.sqrt((np.sqrt((quer / 1.12) ** 2 + (hoch / .80) ** 2) - a * .86) ** 2 + (v - a * .50) ** 2) - a * .26
            loch = np.sqrt((quer / 1.10) ** 2 + (hoch / .76) ** 2 + (v * .75 - a * .5) ** 2) - a * .86
            d[nah] = -glatt(-glatt(d[nah], wulst, .006), loch, .003)
        n = s.naser; q = P - s.nase; nah = (q * q).sum(1) < (n.max() * 2.5) ** 2                      # Nasenlöcher
        if nah.any():
            e = d[nah]
            for sx in (1, -1):
                m = s.nase + V(n[0] * .52 * sx, 0, 0) + s.ku * n[1] * .05 + s.kv * n[2] * .92; g = ei(m, (n[0] * .26, n[1] * .30, n[2] * .55), np.array([V(1, 0, 0), s.ku, s.kv]))(P[nah]); e = -glatt(-e, g, .0015)
            d[nah] = e
        return d
