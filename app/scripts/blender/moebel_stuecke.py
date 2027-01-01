# Die einzelnen Straßenmöbel, siehe moebel.py. Jede Funktion bekommt fein (nahe Fassung oder einfache für weit weg) und gibt ein Stueck zurück.
# Ursprung: Mitte der Standfläche. Vorn (zur Straße) ist -y. Maße müssen zu MASS in src/welt/strassenmoebel.ts passen.
from moebel_lib import *

def laterne_alt(fein):
    """Gusseiserne Laterne, 4,3 m, vierseitiges Glas"""
    s = Stueck('laterne_alt', fein)
    s.dreh([(.21, 0), (.21, .1), (.18, .13), (.17, .42), (.19, .46), (.19, .52), (.12, .6), (.1, .95), (.125, 1.0), (.125, 1.06), (.075, 1.12), (.066, 1.7), (.052, 2.9), (.08, 2.95), (.08, 3.0), (.05, 3.05), (.045, 3.2), (.09, 3.3), (.11, 3.34)] if fein else [(.2, 0), (.17, .5), (.07, 1.05), (.05, 3.2), (.11, 3.34)], 'guss', 14)
    if fein:
        s.dreh([(.215, .1), (.235, .13), (.215, .16)], 'guss', 14, zu=(False, False))
        for a in range(8): s.box(.165, .182, -.018, .018, .16, .42, 'guss', R(a * 45, 'Z'), ohne='l')   # Rippen am Sockel
        s.stab((-.32, 0, 2.98), (.32, 0, 2.98), .016, .016, 'guss', 6)
        for x in (-.32, .32): s.dreh([(.0, -.03), (.028, -.015), (.028, .015), (0, .03)], 'guss', 8, T(x, 0, 2.98), zu=(False, False))
    M = R(45, 'Z')
    s.dreh([(.155, 3.36), (.25, 3.86)], 'milch', 4, M, zu=(False, False), eckig=True)
    s.dreh([(.175, 3.33), (.175, 3.37)], 'guss', 4, M); s.dreh([(.29, 3.86), (.29, 3.9), (.2, 4.02), (.09, 4.1), (.07, 4.15), (.02, 4.2), (.032, 4.24), (0, 4.31)] if fein else [(.28, 3.86), (.08, 4.12), (0, 4.3)], 'guss', 4, M, zu=(True, False))
    if fein:
        for a in range(4): c, d = math.cos(PI / 2 * a + PI / 4), math.sin(PI / 2 * a + PI / 4); s.stab((c * .158, d * .158, 3.35), (c * .255, d * .255, 3.88), .011, .011, 'guss', 4, zu=(False, False))
    return s

def laterne_krone(fein):
    """Amsterdam: gusseiserner Mast mit runder, nach oben weiter Glaslaterne unter einem flachen Hut, 4,2 m"""
    s = Stueck('laterne_krone', fein); n = 16 if fein else 8
    s.dreh([(.2, 0), (.2, .09), (.165, .13), (.15, .5), (.17, .54), (.17, .6), (.1, .7), (.085, .98), (.11, 1.02), (.11, 1.09), (.066, 1.16), (.06, 1.9), (.074, 1.94), (.074, 1.99), (.054, 2.05), (.046, 2.82), (.075, 2.86), (.085, 2.93), (.06, 2.99), (.05, 3.03), (.085, 3.09), (.12, 3.13)] if fein else [(.19, 0), (.16, .5), (.08, .95), (.048, 2.8), (.07, 2.95), (.12, 3.13)], 'guss', n)
    s.dreh([(.12, 3.14), (.27, 3.72)], 'milch', n, zu=(False, False)); s.dreh([(.13, 3.12), (.135, 3.16), (.12, 3.18)], 'guss', n, zu=(True, False)); s.dreh([(.36, 3.7), (.375, 3.725), (.36, 3.75), (.24, 3.84), (.13, 3.9), (.06, 3.95), (.045, 3.99), (.062, 4.03), (.05, 4.07), (.018, 4.1), (.028, 4.13), (0, 4.18)] if fein else [(.36, 3.71), (.13, 3.9), (0, 4.16)], 'guss', n, zu=(True, False))
    if fein:
        for k in range(8): s.box(.12, .165, -.008, .008, .14, .5, 'guss', R(k * 45, 'Z'), ohne='l')   # Rippen am Sockel
        for k in range(4):   # Bügel außen um das Glas, unten zur Schnecke gebogen
            M = R(k * 90 + 45, 'Z'); s.rohr([(.06, 0, 2.98), (.14, 0, 3.0), (.185, 0, 3.08), (.17, 0, 3.17), (.23, 0, 3.4), (.335, 0, 3.72)], .0105, 'guss', 6, M, rund=2)
        s.stab((0, 0, 3.16), (0, 0, 3.55), .045, .05, 'licht', 8)
    return s

def amsterdammer(fein):
    """Rotbrauner Pfosten mit den drei Kreuzen der Stadt, 88 cm: schlanker Schaft, Ring, darauf eine flache Halbkugel"""
    s = Stueck('amsterdammer', fein); s.dreh([(.108, 0), (.108, .05), (.1, .07), (.079, .735), (.079, .742), (.094, .75), (.097, .765), (.094, .78), (.08, .787), (.08, .8)] + [(.08 * math.cos(a * PI / 12), .8 + .078 * math.sin(a * PI / 12)) for a in range(1, 6)] + [(0, .878)] if fein else [(.105, 0), (.08, .74), (.095, .765), (.08, .8), (.055, .855), (0, .878)], 'guss', 20, zu=(False, False))
    if fein:
        for k in range(3):
            z = .6 - .085 * k
            for a in (-45, 45): s.box(-.03, .03, -.004, .012, -.005, .005, 'guss', T(0, -.0835 - (.6 - z) * .031, z) @ R(a, 'Y'))
    return s

def lampions(fein):
    """Fünf rote Papierlaternen an einer Schnur unter einem Ladenschild. Ursprung: die Schnur"""
    s = Stueck('lampions', fein); s.box(-1.25, 1.25, -.008, .008, -.016, 0, 'schwarz', ohne='' if fein else 'uh'); i = s.zahl(); n = 9 if fein else 4; M = T(-1.0, 0, 0)
    bauch = [(.21 * math.sin(PI * (.17 + .66 * k / n)) ** .75 * (1 if k % 2 or not fein or k in (0, n) else .955), -.5 + .37 * k / n) for k in range(n + 1)]
    s.dreh(bauch, 'lampion', 16, M, zu=(False, False)); s.dreh([(.095, -.525), (.1, -.52), (.1, -.495), (.09, -.49)] if fein else [(.09, -.525), (.1, -.49)], 'schwarz', 14, M); s.dreh([(.09, -.14), (.1, -.135), (.1, -.11), (.06, -.105)] if fein else [(.1, -.14), (.08, -.105)], 'schwarz', 14, M)
    if fein: s.stab((0, 0, -.11), (0, 0, -.01), .004, .004, 'schwarz', 4, M=M)
    s.kopie(i, *[T(.5 * k, 0, 0) for k in range(1, 5)]); return s

def zweige(fein):
    """Dünne Ruten mit Kugeln, die von der Traufe über die Straße hängen, je nach Jahreszeit gefärbt. Ursprung: die Traufe, vorn ist die Straße"""
    s = Stueck('zweige', fein); rng = np.random.default_rng(7); s.stab((0, .05, -.25), (0, 0, .35), .022, .016, 'plastik', 6 if fein else 3)
    for k in range(11 if fein else 7):
        a = math.radians(-78 + 156 * (k + .5) / (11 if fein else 7)); weit = 1.35 + .85 * rng.random(); hoch = .75 + .55 * rng.random(); fall = .5 + .75 * rng.random(); P = []
        for j in range(9): t = j / 8; q = weit * t ** .85; P.append((math.sin(a) * q * .62 + .03 * math.sin(j * 2.1 + k), -math.cos(a) * q - .02, .3 + hoch * math.sin(PI * min(1, t * 1.15) * .62) - fall * t ** 2.4))
        s.rohr(P if fein else P[::4], [.008 * (1 - .6 * i / 8) for i in (range(9) if fein else range(0, 9, 4))], 'plastik', 4 if fein else 3)
        for j in range(3, 9) if fein else (4, 6, 8):
            for e in range(2 if fein else 1):
                p = Vector(P[j]) + Vector(rng.normal(0, .035, 3)) - Vector((0, 0, .02)); g = (.028 + .012 * rng.random()) * (1 if fein else 1.7); s.dreh([(0, -g), (g, 0), (0, g)], 'bluete' if (j + e + k) % 3 else 'weiss', 6 if fein else 9, T(*p), zu=(False, False))
    return s

def tafel(fein):
    """Schmucktafel mit Fächer und Wellen, hängt an zwei Schnüren vom Draht. Von beiden Seiten gleich. Ursprung: der Draht. Das Bild malt moebel.py"""
    s = Stueck('tafel', fein); s.box(-.41, .41, -.018, .018, -1.46, -.26, 'weiss')
    for x0, x1, z0, z1 in ((-.45, .45, -.28, -.22), (-.45, .45, -1.5, -1.44), (-.45, -.39, -1.44, -.28), (.39, .45, -1.44, -.28)): s.box(x0, x1, -.032, .032, z0, z1, 'gold', fase=.006 if fein else 0)
    for x in (-.34, .34): s.stab((x, 0, -.23), (x, 0, .0), .005, .005, 'schwarz', 4 if fein else 3)
    return s

def haengelampe(fein):
    """Kopenhagen: dunkle Glocke an einem Draht quer über die Straße. Ursprung: der Draht"""
    s = Stueck('haengelampe', fein); n = 18 if fein else 8; s.stab((0, 0, -.16), (0, 0, .015), .012, .012, 'zink', 6 if fein else 3); s.dreh([(0, -.13), (.05, -.135), (.075, -.17), (.08, -.27), (.13, -.31), (.22, -.36), (.27, -.44), (.28, -.5), (.272, -.5), (.255, -.44), (.2, -.375), (.06, -.33)] if fein else [(0, -.13), (.08, -.25), (.24, -.38), (.28, -.5), (.2, -.4)], 'guss', n, zu=(False, True)); s.dreh([(0, -.52), (.09, -.5), (.12, -.43), (.1, -.36)] if fein else [(0, -.52), (.12, -.42)], 'licht', n, zu=(False, False))
    if fein: s.box(-.09, .09, -.012, .012, -.012, .02, 'zink'); s.stab((.0, .03, -.14), (.0, .03, .0), .006, .006, 'schwarz', 4)
    return s

def laterne_mast(fein):
    """Verzinkter Straßenmast mit Ausleger und flacher Leuchte, 7,6 m"""
    s = Stueck('laterne_mast', fein); s.dreh([(.085, 0), (.085, 1.25), (.07, 1.32), (.045, 6.9)] if fein else [(.08, 0), (.045, 6.9)], 'zink', 12, zu=(False, False)); i = s.zahl()
    s.rohr([(0, 0, 6.85), (0, -.04, 7.25), (0, -.25, 7.5), (0, -.75, 7.6), (0, -1.2, 7.63)] if fein else [(0, 0, 6.85), (0, -.2, 7.5), (0, -1.2, 7.63)], .035, 'zink', 8, rund=3)
    if fein: s.box(-.05, .05, -.088, -.07, .55, .95, 'zink', fase=.006); s.dreh([(.17, 0), (.17, .02), (.1, .04)], 'zink', 10, zu=(False, False))
    s.box(-.13, .13, -1.75, -1.12, 7.6, 7.68, 'grau', fase=.02); s.box(-.1, .1, -1.7, -1.2, 7.585, 7.602, 'licht', ohne='o')
    return s

def laterne_holz(fein):
    """Kyoto: Pfosten aus dunklem Holz mit Kasten aus Papier"""
    s = Stueck('laterne_holz', fein); s.box(-.05, .05, -.05, .05, 0, 1.62, 'zeder', fase=.008); s.box(-.14, .14, -.14, .14, 0, .1, 'granit', fase=.015)
    s.box(-.15, .15, -.15, .15, 1.62, 1.66, 'zeder'); s.box(-.125, .125, -.125, .125, 1.66, 2.08, 'papier', ohne='uo'); s.box(-.15, .15, -.15, .15, 2.08, 2.11, 'zeder')
    s.dreh([(.29, 2.11), (.28, 2.14), (.05, 2.27), (0, 2.28)], 'zeder', 4, R(45, 'Z'), zu=(True, False), eckig=True)
    if fein:
        for a in range(4):
            M = R(90 * a, 'Z'); s.box(-.135, -.115, -.135, -.115, 1.66, 2.08, 'zeder', M, ohne='uo'); s.box(-.006, .006, -.132, -.124, 1.66, 2.08, 'zeder', M, ohne='uoh')
            for z in (1.79, 1.94): s.box(-.12, .12, -.131, -.124, z - .006, z + .006, 'zeder', M, ohne='h')
    return s

def bank(fein, farbe='lattefarbe'):
    s = Stueck('bank', fein); lat = [(-.24, .43, 0), (-.13, .445, 0), (-.02, .445, 0), (.09, .435, 0), (.19, .56, 74), (.225, .68, 74), (.26, .8, 74)]
    if not fein: s.box(-.9, .9, -.29, .14, .41, .45, farbe); s.box(-.9, .9, -.02, .02, 0, .32, farbe, T(0, .2, .53) @ R(-14, 'X')); [s.box(x - .03, x + .03, -.24, .24, 0, .42, 'gussfest', ohne='uo') for x in (-.7, .7)]; return s
    y, z, a = lat[0]; i = s.zahl(); M0 = T(0, y, z) @ R(a, 'X'); s.box(-.9, .9, -.045, .045, -.016, .016, farbe, M0, fase=.006); s.kopie(i, *[T(0, y1, z1) @ R(a1, 'X') @ M0.inverted() for y1, z1, a1 in lat[1:]])
    i = s.zahl(); x = -.72; r = .021
    s.rohr([(x, -.3, 0), (x, -.27, .2), (x, -.3, .4), (x, -.1, .425), (x, .12, .41), (x, .19, .5), (x, .29, .88)], r, 'gussfest', 6, rund=3); s.rohr([(x, .3, 0), (x, .22, .18), (x, .14, .4)], r, 'gussfest', 6, rund=2); s.rohr([(x, -.27, .21), (x, 0, .3), (x, .22, .2)], r * .7, 'gussfest', 5, rund=3)
    s.rohr([(x, -.3, .4), (x, -.33, .56), (x, -.24, .64), (x, 0, .65), (x, .2, .66)], r * .9, 'gussfest', 6, rund=3); s.kopie(i, T(1.44, 0, 0)); s.stab((-.72, 0, .3), (.72, 0, .3), .012, .012, 'gussfest', 6)
    return s

def bank_stein(fein):
    s = Stueck('bank_stein', fein); s.box(-.8, .8, -.225, .225, .34, .45, 'granit', fase=.014); i = s.zahl(); s.box(-.66, -.42, -.17, .17, 0, .34, 'granit', fase=.012, ohne='uo'); s.kopie(i, T(1.08, 0, 0)); return s

def eimer(fein):
    s = Stueck('eimer', fein); s.dreh([(.17, .08), (.205, .1), (.215, .78), (.225, .8), (.225, .83)], 'guss', 18, zu=(True, False)); s.dreh([(.225, .83), (.19, .84), (.18, .8)], 'schwarz', 18, zu=(False, True)); s.dreh([(.06, 0), (.06, .09)], 'gussfest', 8)
    s.dreh([(.23, .98), (.225, 1.0), (.12, 1.06), (0, 1.075)], 'guss', 18, zu=(True, False))
    if fein:
        for a in range(3): s.stab((.21 * math.cos(a * 2.094), .21 * math.sin(a * 2.094), .8), (.21 * math.cos(a * 2.094), .21 * math.sin(a * 2.094), .99), .01, .01, 'guss', 5)
        for z in (.25, .62): s.dreh([(.212, z), (.222, z + .012), (.213, z + .024)], 'guss', 18, zu=(False, False))
    return s

def rad_teile(s, M, korb=True):
    """Stadtrad, fährt nach +x"""
    f = s.fein; Rr = .345; xh, xv = -.52, .53; r = .0155
    i = s.zahl()
    if f:
        s.ring((xh, 0, Rr), (0, 1, 0), Rr - .02, .02, 'gummi', 26, 6, M); s.ring((xh, 0, Rr), (0, 1, 0), Rr - .045, (.009, .014), 'zink', 26, 4, M); s.stab((xh, -.045, Rr), (xh, .045, Rr), .02, .02, 'zink', 8, M=M)
        for k in range(18): a = 2 * PI * k / 18; q = (-1) ** k; s.rohr([(xh + .018 * math.cos(a + .9 * q), .028 * q, Rr + .018 * math.sin(a + .9 * q)), (xh + .3 * math.cos(a), 0, Rr + .3 * math.sin(a))], .0019, 'stahl', 3, M, zu=(False, False))
        s.kopie(i, M @ T(xv - xh, 0, 0) @ M.inverted())
    else:
        for x in (xh, xv): s.ring((x, 0, Rr), (0, 1, 0), Rr - .022, .024, 'gummi', M=M)
    tr, sa, le, kv = (-.08, 0, .29), (-.27, 0, .83), (.38, 0, .85), (.36, 0, .92)
    s.rohr([tr, sa], r, 'lack', 8, M); s.rohr([(-.235, 0, .72), (.4, 0, .79)], r, 'lack', 8, M); s.rohr([tr, (.41, 0, .74)], r * 1.1, 'lack', 8, M); s.rohr([(.375, 0, .9), (.425, 0, .68)], r * 1.2, 'lack', 8, M)
    q = 1 if f else 0; i = s.zahl(); s.rohr([(tr[0], .02 * q, tr[2]), (xh, .055 * q, Rr)], .009, 'lack', 6, M); s.rohr([(-.225, .015 * q, .7), (xh, .055 * q, Rr)], .008, 'lack', 6, M); s.rohr([(.425, .03 * q, .68), (.47, .05 * q, .5), (xv, .05 * q, Rr)], .01, 'lack', 6, M)
    if f: s.stab((.15, .3, 1.038), (.27, .27, 1.049), .017, .017, 'schwarz', 8, M=M); s.rohr([(-.74, .05, .76), (xh, .06, Rr)], .006, 'schwarz', 5, M); s.kopie(i, M @ Matrix.Scale(-1, 4, (0, 1, 0)) @ M.inverted())
    s.stab(sa, (-.295, 0, .92), .012, .012, 'zink', 6, M=M); s.schlauch([(0, -.13, 0, .075, .02), (0, -.06, .005, .085, .032), (0, .06, 0, .045, .026), (0, .15, -.005, .02, .015)], 'schwarz', 10, M @ T(-.3, 0, .95) @ R(-90, 'Z'))
    if f:
        s.rohr([(.379, 0, .885), (.352, 0, 1.025)], .013, 'zink', 6, M); s.rohr([(.16, -.3, 1.04), (.27, -.27, 1.05), (.36, -.12, 1.02), (.36, .12, 1.02), (.27, .27, 1.05), (.16, .3, 1.04)], .0115, 'zink', 6, M, rund=2)
        s.platte([(-.6, .3), (-.03, .22), (.02, .29), (-.05, .37), (-.58, .4)], .035, 'schwarz', M @ T(0, -.05, 0)); s.stab((-.08, -.08, .29), (-.08, .08, .29), .02, .02, 'zink', 8, M=M)
        s.stab((-.08, -.085, .29), (.05, -.095, .17), .009, .009, 'zink', 5, M=M); s.stab((-.08, .085, .29), (-.21, .095, .41), .009, .009, 'zink', 5, M=M); s.box(.0, .1, -.16, -.1, .155, .175, 'schwarz', M); s.box(-.26, -.16, .1, .16, .4, .42, 'schwarz', M)
        for x, z0 in ((xh, 0), (xv, 0)): s.rohr([(x + .362 * math.cos(math.radians(a)), 0, Rr + .362 * math.sin(math.radians(a))) for a in ((20, 50, 80, 110, 140, 170, 200) if x < 0 else (45, 75, 105, 135, 165))], .012, 'lack', 5, M)
        s.box(-.78, -.36, -.06, .06, .76, .775, 'schwarz', M); s.dreh([(.0, -.03), (.035, -.02), (.04, .03)], 'licht', 8, M @ T(.47, 0, .84) @ R(90, 'Y')); s.box(-.8, -.78, -.03, .03, .7, .75, 'rot', M)
        s.rohr([(-.1, .03, .27), (-.02, .2, .02)], .009, 'zink', 5, M)
    if korb: s.dreh([(.13, 0), (.155, .02), (.19, .25), (.2, .26)] if f else [(.13, 0), (.2, .26)], 'geflecht', 12, M @ T(.55, 0, .83) @ Matrix.Scale(.82, 4, (1, 0, 0)), zu=(True, False)); s.dreh([(.185, .25), (.15, .05)], 'geflecht', 12, M @ T(.55, 0, .83) @ Matrix.Scale(.82, 4, (1, 0, 0)), zu=(False, True)) if f else None
def rad(fein): s = Stueck('rad', fein); rad_teile(s, T(0, -.1, 0) @ R(-9, 'X')); return s   # lehnt nach hinten (+y) an der Wand

def rad_frei(fein): s = Stueck('rad_frei', fein); rad_teile(s, T(0, -.04, 0) @ R(-4, 'X')); return s   # steht auf seinem Ständer

def lastenrad(fein):
    """Kopenhagen: Dreirad mit Kiste vorn, fährt nach +x. Kiste aus dunklem Sperrholz mit hellen Kanten"""
    s = Stueck('lastenrad', fein); xh, Rh, xv, Rv = -.74, .32, .45, .27; f = s.fein
    def radl(x, y, Rr, sp):
        if not f: s.ring((x, y, Rr), (0, 1, 0), Rr - .022, .025, 'gummi'); return
        s.ring((x, y, Rr), (0, 1, 0), Rr - .021, .021, 'gummi', 24, 6); s.ring((x, y, Rr), (0, 1, 0), Rr - .046, (.01, .014), 'zink', 24, 4); s.stab((x, y - .045, Rr), (x, y + .045, Rr), .024, .024, 'zink', 8)
        for k in range(sp): a = 2 * PI * k / sp; q = (-1) ** k; s.stab((x + .02 * math.cos(a + .9 * q), y + .028 * q, Rr + .02 * math.sin(a + .9 * q)), (x + (Rr - .05) * math.cos(a), y, Rr + (Rr - .05) * math.sin(a)), .002, .002, 'stahl', 3, zu=(False, False))
        s.rohr([(x + (Rr + .022) * math.cos(math.radians(a)), y, Rr + (Rr + .022) * math.sin(math.radians(a))) for a in (15, 45, 75, 105, 135, 165)], .013, 'zink', 5)
    radl(xh, 0, Rh, 16); [radl(xv, y, Rv, 14) for y in (-.37, .37)]
    x0, x1, b, z0, z1 = .02, .9, .31, .24, .74; e = .012   # Kiste, vorn etwas niedriger
    for q in (-1, 1): s._netz([(x0, q * b, z0), (x1, q * b, z0), (x1, q * b, z1 - .08), (x0, q * b, z1)], [[0, 1, 2, 3] if q < 0 else [3, 2, 1, 0]], 'sperrholz'); s._netz([(x0, q * (b - e), z0), (x1, q * (b - e), z0), (x1, q * (b - e), z1 - .08), (x0, q * (b - e), z1)], [[3, 2, 1, 0] if q < 0 else [0, 1, 2, 3]], 'sperrholz')
    s.box(x0 - .006, x0 + .006, -b, b, z0, z1, 'sperrholz'); s.box(x1 - .006, x1 + .006, -b, b, z0, z1 - .08, 'sperrholz'); s.box(x0, x1, -b, b, z0, z0 + .014, 'sperrholz')
    for x, z in ((x0, z1), (x1, z1 - .08)):
        for q in (-1, 1): s.box(x - .016, x + .016, q * b - .016, q * b + .016, z0 - .01, z + .008, 'weiss', ohne='' if f else 'uo')
    for q in (-1, 1): s.stab((x0, q * b, z1), (x1, q * b, z1 - .08), .013, .013, 'weiss', 6 if f else 4)
    s.stab((x1, -b, z1 - .08), (x1, b, z1 - .08), .013, .013, 'weiss', 6 if f else 4); s.stab((x0, -b, z1), (x0, b, z1), .013, .013, 'weiss', 6 if f else 4)
    if f: s.box(x0 + .02, x0 + .26, -b + .02, b - .02, .46, .48, 'latte', fase=.004); s.stab((xv, -.37, Rv), (xv, .37, Rv), .014, .014, 'lack', 6); s.box(x1 + .006, x1 + .02, -.05, .05, .52, .56, 'licht')
    s.rohr([(xh, .055, Rh), (-.36, .03, .29), (x0 + .1, .03, z0 - .03), (xv + .1, .0, z0 - .03)], .016, 'lack', 8 if f else 4); s.rohr([(-.36, 0, .29), (-.52, 0, .84)], .016, 'lack', 8 if f else 4); s.rohr([(-.46, 0, .62), (x0 - .1, 0, .3)], .018, 'lack', 8 if f else 4)
    s.rohr([(xh, 0, Rh), (-.47, 0, .68)], .009, 'lack', 6 if f else 3); s.stab((-.52, 0, .84), (-.55, 0, .93), .012, .012, 'zink', 6); s.schlauch([(0, -.13, 0, .08, .02), (0, -.06, .005, .09, .032), (0, .06, 0, .045, .026), (0, .15, -.005, .02, .015)], 'schwarz', 10, T(-.55, 0, .96) @ R(-90, 'Z'))
    s.rohr([(x0 - .02, -.27, .7), (x0 - .1, -.29, .98), (x0 - .13, 0, 1.0), (x0 - .1, .29, .98), (x0 - .02, .27, .7)], .013, 'lack', 8 if f else 4, rund=3 if f else 0)   # Schiebebügel statt Lenker
    if f:
        for q in (-1, 1): s.stab((x0 - .105, q * .16, .99), (x0 - .1, q * .28, .985), .018, .018, 'schwarz', 8)
        s.dreh([(.0, -.012), (.09, -.01), (.09, .01), (0, .012)], 'zink', 18, T(-.36, -.05, .29) @ R(90, 'X')); s.stab((-.36, -.09, .29), (-.26, -.1, .16), .009, .009, 'zink', 5); s.stab((-.36, .09, .29), (-.46, .1, .42), .009, .009, 'zink', 5); s.box(-.31, -.21, -.17, -.11, .145, .165, 'schwarz'); s.box(-.51, -.41, .11, .17, .41, .43, 'schwarz')
        s.box(-1.0, -.6, -.06, .06, .7, .715, 'schwarz'); s.rohr([(-.95, .05, .7), (xh, .06, Rh)], .006, 'schwarz', 5); s.rohr([(-.95, -.05, .7), (xh, -.06, Rh)], .006, 'schwarz', 5); s.box(-1.02, -1.0, -.03, .03, .63, .68, 'rot')
    return s

def roller(fein):
    """Motorroller, eigene Form, fährt nach -y, steht auf dem Seitenständer"""
    s = Stueck('roller', fein); M = R(6, 'Y'); f = fein; Rr = .225
    i = s.zahl(); s.ring((0, -.62, Rr), (1, 0, 0), Rr - .055, (.055, .05), 'gummi', 20, 8, M); s.dreh([(.09, -.03), (.165, -.04), (.17, 0), (.165, .04), (.09, .03)], 'zink', 14, M @ T(0, -.62, Rr) @ R(90, 'Y'))
    s.kopie(i, M @ T(0, 1.2, 0) @ M.inverted())
    # Heck, Trittbrett, Beinschild, Kotflügel
    s.schlauch([(0, -.02, .5, .1, .13), (0, .08, .52, .165, .19), (0, .3, .54, .2, .2), (0, .55, .57, .19, .17), (0, .78, .62, .13, .11), (0, .9, .65, .06, .05)], 'lack', 16, M, 2.6); s.box(-.17, .17, -.42, .06, .27, .34, 'lack', M, fase=.03); s.box(-.14, .14, -.4, .02, .34, .35, 'schwarz', M, ohne='u')
    s.schlauch([(0, .0, .74, .1, .03), (0, .12, .755, .14, .05), (0, .42, .765, .145, .055), (0, .68, .79, .115, .05), (0, .76, .79, .06, .02)], 'schwarz', 14, M, 3)
    S = [(-.4, .3, .15), (-.455, .45, .2), (-.485, .7, .21), (-.44, .92, .15), (-.4, 1.0, .1)]; V = []; F = []
    n = 7
    for y, z, w in S:
        for k in range(n): t = k / (n - 1) * 2 - 1; V.append(M @ Vector((w * t, y + .1 * t * t, z)))
    for y, z, w in S:
        for k in range(n): t = k / (n - 1) * 2 - 1; V.append(M @ Vector((w * .96 * t, y + .035 + .1 * t * t, z)))
    m = len(S) * n
    for a in range(len(S) - 1):
        for k in range(n - 1): F.append([a * n + k, a * n + k + 1, (a + 1) * n + k + 1, (a + 1) * n + k]); F.append([m + a * n + k + 1, m + a * n + k, m + (a + 1) * n + k, m + (a + 1) * n + k + 1])
        for k in (0, n - 1): q = [a * n + k, (a + 1) * n + k, m + (a + 1) * n + k, m + a * n + k]; F.append(q if k == 0 else q[::-1])
    s._netz(V, F, 'lack')
    s.schlauch([(0, -.86, .36, .03, .02), (0, -.8, .42, .065, .035), (0, -.62, .475, .075, .035), (0, -.46, .45, .065, .035)], 'lack', 10, M, 2.4); s.rohr([(0, -.62, Rr), (0, -.6, .42), (0, -.42, 1.0)], .024, 'zink', 7, M)
    # Lenkerkopf, Lampe, Griffe, Spiegel
    s.schlauch([(0, -.56, 1.0, .05, .05), (0, -.52, 1.01, .09, .075), (0, -.4, 1.02, .1, .06), (0, -.32, 1.0, .06, .03)], 'lack', 12, M, 2.4); s.dreh([(.06, 0), (.062, .012), (.03, .03), (0, .034)], 'licht', 14, M @ T(0, -.555, 1.005) @ R(90, 'X'), zu=(False, False)); s.box(-.03, .03, .885, .9, .6, .66, 'rot', M); s.box(-.09, .09, .84, .86, .4, .53, 'weiss', M @ T(0, 0, 0))
    for q in (-1, 1):
        s.stab((.09 * q, -.4, 1.02), (.31 * q, -.36, 1.03), .015, .015, 'schwarz', 7, M=M)
        if f: s.stab((.2 * q, -.38, 1.03), (.27 * q, -.42, 1.2), .006, .006, 'schwarz', 5, M=M); s.schlauch([(0, -.02, 0, .03, .02), (0, 0, 0, .062, .042), (0, .015, 0, .055, .036)], 'schwarz', 10, M @ T(.28 * q, -.42, 1.23), 2.4)
    if f: s.stab((.13, .35, .3), (.15, .95, .33), .035, .042, 'zink', 9, M=M); s.stab((.12, .1, .24), (.1, .62, .23), .05, .06, 'grau', 9, M=M); s.stab((-.12, -.02, .28), (-.2, .03, .0), .011, .011, 'zink', 5, M=M); s.box(-.15, .15, -.3, .0, .19, .27, 'schwarz', M); s.rohr([(-.12, .72, .72), (-.1, .92, .74), (.1, .92, .74), (.12, .72, .72)], .01, 'zink', 5, M, rund=2)
    return s

def topf(fein):
    """Tontopf mit einer blühenden Geranie"""
    s = Stueck('topf', fein); s.dreh([(.17, 0), (.18, .01), (.245, .33), (.262, .335), (.268, .4), (.245, .4), (.238, .36)] if fein else [(.17, 0), (.26, .4)], 'ton', 18, zu=(True, False)); s.dreh([(.24, .365), (0, .375)], 'erde', 12, zu=(False, False)); s.blaetter((0, 0, .57), .29, 150, .1, 3, spitz=1.05, flach=.8, innen=.4)
    rng = np.random.default_rng(5)
    for i in range(11 if fein else 6):
        a = i * 2.4; q = .12 + .2 * rng.random(); z = .72 + .16 * rng.random() - q * .25; c = Vector((q * math.cos(a), q * math.sin(a), z)); s.blaetter(c, .04, 15 if fein else 8, .04 if fein else .03, 30 + i, ('bluete',), spitz=1.1)
        if fein: s.rohr([(q * .5 * math.cos(a), q * .5 * math.sin(a), .5), c], .004, 'blatt2', 3, zu=(False, False))
    return s
def kasten(fein):
    """Langer Pflanzkasten aus Brettern mit kleinem Strauch"""
    s = Stueck('kasten', fein); s.box(-.55, .55, -.21, .21, .04, .42, 'brett', fase=.01, ohne='o'); s.box(-.52, .52, -.18, .18, .36, .38, 'erde', ohne='uhvlr')
    for x in (-.5, .5): s.box(x - .045, x + .045, -.222, .222, 0, .44, 'brett', fase=.006)
    for k in range(4): s.blaetter((-.38 + .255 * k, .01 * (-1) ** k, .58 + .03 * (k % 2)), .23, 105, .075, 40 + k, spitz=.7, flach=.95)
    return s

def stuhl(s, M, stoff='sitz'):
    """Bistrostuhl, schaut nach -y"""
    r = .0125; hz = 'latte'
    for x in (-1, 1): s.rohr([(.19 * x, -.2, 0), (.175 * x, -.17, .45)], r, hz, 6, M); s.rohr([(.2 * x, .24, 0), (.175 * x, .16, .45), (.185 * x, .23, .84), (.12 * x, .27, .9), (0, .275, .905)], r, hz, 6, M, rund=2)
    s.dreh([(.2, .44), (.222, .45), (.222, .465), (.2, .47), (0, .468)], stoff, 16, M, zu=(True, False))
    if s.fein: s.rohr([(.15 * math.cos(a) * 1.2, .15 * math.sin(a) * 1.2, .24) for a in np.linspace(0, 2 * PI, 13)[:-1]], .008, hz, 5, M, geschlossen=True)
    V = []; n = 6
    for z in (.6, .72, .84):
        for k in range(n): t = k / (n - 1) * 2 - 1; V.append(M @ Vector((.175 * t, .235 - .03 * t * t + (z - .6) * .12, z - .03 * t * t * (z > .8))))
    F = [q for a in range(2) for k in range(n - 1) for q in ([a * n + k, a * n + k + 1, (a + 1) * n + k + 1, (a + 1) * n + k],)]; s._netz(V, F + [q[::-1] for q in F], stoff)
def cafe(fein):
    s = Stueck('cafe', fein); s.dreh([(.3, .715), (.305, .72), (.305, .74), (.29, .745), (0, .745)], 'weiss', 20, zu=(True, False)); s.dreh([(.035, .03), (.022, .1), (.022, .68), (.06, .715)], 'gussfest', 8, zu=(False, False))
    i = s.zahl(); s.rohr([(0, 0, .09), (0, -.15, .05), (0, -.24, .0)], .015, 'gussfest', 6, rund=2); s.kopie(i, R(120, 'Z'), R(240, 'Z'))
    i = s.zahl(); stuhl(s, T(.52, .02, 0) @ R(-100, 'Z')); s.kopie(i, R(180, 'Z') @ T(0, -.02, 0)); return s
def cafe_schirm(fein):
    """Tisch mit vier Stühlen unter einem Sonnenschirm"""
    s = Stueck('cafe_schirm', fein); s.box(-.38, .38, -.38, .38, .715, .74, 'latte', fase=.008); s.box(-.03, .03, -.03, .03, .02, .715, 'gussfest', T(.12, .12, 0)); s.box(-.27, .27, -.27, .27, 0, .025, 'gussfest', fase=.008)
    i = s.zahl(); stuhl(s, T(0, .66, 0)); s.kopie(i, *[R(90 * k + 7 * (-1) ** k, 'Z') for k in (1, 2, 3)])
    s.stab((0, 0, 0), (0, 0, 2.72), .024, .02, 'latte', 8); s.dreh([(.24, 0), (.24, .07), (.04, .1)], 'granit', 12); n = 8; P = []
    for k in range(n): a = 2 * PI * k / n; P.append((math.cos(a), math.sin(a)))
    mitte = lambda k, r, z: Vector(((P[k][0] + P[(k + 1) % n][0]) / 2 * r, (P[k][1] + P[(k + 1) % n][1]) / 2 * r, z)); i = s.zahl(); k = 0; a, b = P[0], P[1]; o = Vector((0, 0, 2.7)); A, B, C = Vector((a[0] * 1.42, a[1] * 1.42, 2.2)), Vector((b[0] * 1.42, b[1] * 1.42, 2.2)), mitte(0, 1.42, 2.235); D, E, G = Vector((a[0] * .75, a[1] * .75, 2.46)), Vector((b[0] * .75, b[1] * .75, 2.46)), mitte(0, .75, 2.445); q = Vector((0, 0, -.17))
    # Ober- und Unterseite aus denselben Dreiecken und mit Abstand, sonst schneiden sie sich
    F = [[o, D, G], [o, G, E], [D, A, C], [D, C, G], [G, C, B], [G, B, E], [A, A + q, C + q], [A, C + q, C], [C, C + q, B + q], [C, B + q, B]]
    for f in F: s.face(f, 'tuch'); s.face([Vector((v.x * .99, v.y * .99, v.z - .012)) for v in f[::-1]], 'tuch')
    if fein: s.stab((0, 0, 2.3), (a[0] * 1.4, a[1] * 1.4, 2.19), .008, .008, 'latte', 4, zu=(False, False))
    s.kopie(i, *[R(45 * k, 'Z') for k in range(1, 8)]); s.dreh([(.03, 2.69), (.035, 2.74), (0, 2.8)], 'latte', 8, zu=(False, False)); return s

def poller(fein):
    s = Stueck('poller', fein); s.dreh([(.09, 0), (.09, .06), (.075, .09), (.064, .16), (.056, .7), (.074, .74), (.074, .77), (.05, .8), (.07, .86), (.062, .92), (.03, .955), (0, .96)] if fein else [(.085, 0), (.06, .72), (.07, .86), (0, .96)], 'guss', 14, zu=(False, False)); return s

def briefkasten(fein):
    s = Stueck('briefkasten', fein); s.box(-.05, .05, -.04, .04, 0, .72, 'gussfest', fase=.008); s.box(-.24, .24, -.16, .18, .72, 1.22, 'lack', fase=.02, ohne='o'); s.dreh([(.17, -.24), (.17, .24)], 'lack', 16, T(0, .01, 1.22) @ R(90, 'Y')); s.box(-.12, .12, -.13, .13, 0, .025, 'gussfest')
    if fein: s.box(-.19, .19, -.185, -.155, 1.2, 1.235, 'schwarz', T(0, 0, -.02)); s.box(-.2, .2, -.2, -.13, 1.225, 1.24, 'lack', T(0, .01, 0) @ R(0, 'X')); s.box(-.13, .13, -.168, -.158, .86, 1.04, 'plan'); s.dreh([(.012, 0), (.012, .012)], 'zink', 8, T(.19, -.16, .95) @ R(90, 'X'))
    return s

def haltestelle(fein):
    """Wartehaus: Stahlrahmen, Glas mit Milchstreifen, Bank, Fahrplan ohne lesbare Schrift"""
    s = Stueck('haltestelle', fein); i = s.zahl(); s.box(-1.75, -1.69, .56, .62, 0, 2.36, 'grau', fase=.008, ohne='uo'); s.kopie(i, T(1.72, 0, 0), T(3.44, 0, 0), T(0, -1.02, 0))
    s.box(-1.85, 1.85, -.75, .75, 2.36, 2.46, 'grau', fase=.02); s.box(-1.8, 1.8, -.7, .7, 2.345, 2.36, 'weiss', ohne='o')
    i = s.zahl(); s.box(-1.68, -.05, .585, .6, .25, 2.2, 'glas'); s.box(-1.68, -.05, .58, .605, 1.12, 1.24, 'milch'); s.kopie(i, T(1.73, 0, 0)); s.box(-1.73, -1.715, -.38, .55, .25, 2.2, 'glas')
    s.box(-1.3, .5, .12, .5, .44, .475, 'latte', fase=.008); [s.box(x - .025, x + .025, .2, .56, .3, .44, 'grau') for x in (-1.1, .3)]
    s.box(.85, 1.55, .54, .58, .8, 1.8, 'grau', fase=.008); s.box(.89, 1.51, .532, .54, .84, 1.76, 'plan', ohne='h'); return s

def traverse(s, z, w, m, t=.07, iso=3, vorn=-.12):
    s.box(-w, w, vorn - t / 2, vorn + t / 2, z - t / 2, z + t / 2, m, fase=.006); i = s.zahl()
    s.dreh([(.02, 0), (.045, .03), (.03, .06), (.05, .09), (.03, .12), (.04, .15), (.02, .18)] if s.fein else [(.045, 0), (.03, .18)], 'porzellan', 10, T(-w + .08, vorn, z + t / 2)); s.kopie(i, *[T((2 * w - .16) * k / (iso - 1), 0, 0) for k in range(1, iso)])
def mast(s, h, r0, r1, m, teile=6):
    """Mast aus gleichen Abschnitten, die sich im Bild einen Platz teilen"""
    i = s.zahl(); n = teile if s.fein else 1; seg = 12; rr = [lerp(r0, r1, k / n) for k in range(n + 1)]
    for k in range(n): s.dreh([(rr[k], h * k / n), (rr[k + 1], h * (k + 1) / n)], m, seg, zu=(False, k == n - 1))
    if n > 1:   # Abschnitte 2 bis n verweisen auf den ersten
        s.bm.faces.index_update(); s.bm.faces.ensure_lookup_table()
        for k in range(1, n):
            for j in range(seg): s.bm.faces[i + k * seg + j][s.orig] = (i + j + 1) * (-1) ** k   # jeder zweite steht im Bild kopf, so passen die Ränder aneinander
def mast_beton(fein, trafo=False):
    s = Stueck('mast_trafo' if trafo else 'mast_beton', fein); mast(s, 10.4, .17, .1, 'betonalt'); traverse(s, 9.75, .85, 'zink'); traverse(s, 9.05, .6, 'zink', iso=2)
    s.box(-.5, .5, -.16, -.1, 6.9, 6.96, 'zink')
    if fein:
        for k in range(12): z = 2.2 + .42 * k; q = 1 if k % 2 else -1; s.stab((q * .1, 0, z), (q * .3, 0, z), .009, .009, 'zink', 5)
        s.box(-.11, .11, -.32, -.14, 6.3, 6.75, 'grau', fase=.02); s.box(-.09, .09, -.26, -.14, 1.5, 1.8, 'grau', fase=.01); s.rohr([(.02, -.17, 6.3), (.02, -.175, 1.8)], .018, 'plastik', 5); s.dreh([(.178, 1.0), (.178, 2.0)], 'gelb' if False else 'betonalt', 12, zu=(False, False))
    if trafo:
        i = s.zahl(); s.dreh([(.2, 7.55), (.27, 7.6), (.27, 8.35), (.2, 8.42), (.08, 8.45)], 'grau', 14, T(-.42, 0, 0)); s.dreh([(.02, 8.4), (.05, 8.45), (.03, 8.5), (.05, 8.55), (.02, 8.62)], 'porzellan', 8, T(-.36, -.08, 0)); s.box(-.15, 0, -.05, .05, 7.75, 7.83, 'zink'); s.kopie(i, Matrix.Scale(-1, 4, (1, 0, 0)))
    return s
def mast_knaeuel(fein):
    """Mast aus Süd- und Südostasien: aufgerollte Leitungen und Kästen am Mast"""
    s = mast_beton(fein); s.name = 'mast_knaeuel'; rng = np.random.default_rng(3)
    for k, (x, z, g) in enumerate(((-.3, 6.35, .34), (.26, 6.1, .3), (-.12, 5.75, .27), (.34, 6.6, .24)) if fein else ((-.3, 6.35, .34), (.26, 6.1, .3))):
        for e in range(2 if fein else 1): s.ring((x + rng.normal(0, .03), -.24 - .035 * e, z + rng.normal(0, .04)), (rng.normal(0, .12), 1, rng.normal(0, .12)), g * (1 - .12 * e), .013 if fein else .028, 'schwarz', 16, 3)
    for x, z, m in ((-.2, 5.2, 'grau'), (.16, 5.32, 'plastik'), (.2, 4.85, 'grau')): s.box(x - .11, x + .11, -.33, -.15, z, z + .32, m, fase=.012 if fein else 0)
    if fein:
        for x, z in ((-.2, 5.2), (.16, 5.32), (.2, 4.85)): s.rohr([(x, -.25, z), (x * .6, -.3, z - .25), (0, -.2, z - .6), (.02, -.18, 2.6)], .012, 'schwarz', 4, rund=2)
    return s

def mast_holz(fein, dose=False):
    s = Stueck('mast_dose' if dose else 'mast_holz', fein); mast(s, 9, .14, .095, 'mastholz'); traverse(s, 8.6, .95, 'mastholz', .1)
    if fein: s.rohr([(-.6, -.12, 8.56), (0, -.13, 8.0)], .016, 'zink', 5); s.rohr([(.6, -.12, 8.56), (0, -.13, 8.0)], .016, 'zink', 5); s.box(-.06, .06, -.15, -.13, 1.6, 1.8, 'zink')
    if dose:   # runder Trafo, wie er in Amerika am Mast hängt
        s.dreh([(.17, 6.75), (.23, 6.79), (.23, 7.5), (.19, 7.56), (.05, 7.6)], 'grau', 14, T(0, -.4, 0)); s.box(-.04, .04, -.2, -.1, 6.95, 7.03, 'zink'); s.box(-.04, .04, -.2, -.1, 7.28, 7.36, 'zink'); s.dreh([(.02, 7.55), (.045, 7.6), (.03, 7.65), (.045, 7.7), (.02, 7.76)], 'porzellan', 8, T(.07, -.4, 0))
        if fein: s.rohr([(.07, -.4, 7.76), (.2, -.2, 8.3), (.6, -.12, 8.62)], .008, 'schwarz', 5)
    return s

def automat(fein):
    """Getränkeautomat ohne Marke. Die Auslage malt moebel.py auf"""
    # Die Auslage liegt 6 cm tief hinter einem Rahmen, davor stehen die Leisten mit den Preisen
    s = Stueck('automat', fein); s.box(-.5, .5, -.28, .37, .06, 1.83, 'lack', fase=.018); s.box(-.48, .48, -.33, .35, 0, .06, 'schwarz', ohne='uo'); s.box(-.45, .45, -.3, -.27, .89, 1.73, 'plan', ohne='h')
    i = s.zahl(); s.box(-.5, -.44, -.36, -.27, .06, 1.83, 'lack', fase=.012); s.kopie(i, T(.94, 0, 0)); s.box(-.45, .45, -.36, -.27, 1.72, 1.828, 'lack', fase=.01); s.box(-.45, .45, -.36, -.27, .062, .9, 'lack', fase=.01)
    for k in range(3): z = .97 + .255 * k; s.box(-.44, .44, -.335, -.295, z - .055, z - .008, 'plan', ohne='h')
    if fein: s.box(-.44, .44, -.385, -.355, .72, .88, 'grau', fase=.008); s.box(.3, .42, -.4, -.38, .74, .86, 'schwarz'); s.box(.16, .27, -.395, -.38, .78, .83, 'zink', fase=.004); s.box(-.36, .2, -.372, -.35, .22, .46, 'schwarz', fase=.01); s.box(-.38, .22, -.39, -.36, .46, .485, 'grau'); s.box(.3, .42, -.375, -.355, .25, .4, 'schwarz', fase=.006); s.dreh([(.02, 0), (.02, .012)], 'zink', 8, T(.36, -.36, .6) @ R(90, 'X'))
    return s

def kiste(s, M, w=.56, d=.38, h=.2, m='kiste', inhalt=None, saat=1):
    t = .012; L3 = 3 if s.fein else 1; i = s.zahl()
    for k in range(L3): z0 = h * k / L3 + .008; z1 = h * (k + 1) / L3 - .008; s.box(-w / 2, w / 2, -d / 2, -d / 2 + t, z0, z1, m, M); s.box(-w / 2, w / 2, d / 2 - t, d / 2, z0, z1, m, M); s.box(-w / 2, -w / 2 + t, -d / 2, d / 2, z0, z1, m, M); s.box(w / 2 - t, w / 2, -d / 2, d / 2, z0, z1, m, M)
    s.box(-w / 2, w / 2, -d / 2, d / 2, 0, .012, m, M)
    if inhalt:
        s.box(-w / 2 + t, w / 2 - t, -d / 2 + t, d / 2 - t, h * .5, h * .72, inhalt, M, ohne='uhvlr'); rng = np.random.default_rng(saat)
        if s.fein:
            nx, ny = 7, 5; r = w / nx * .5
            for a in range(nx):
                for b in range(ny): x = -w / 2 + (a + .5) * w / nx; y = -d / 2 + (b + .5) * d / ny; z = h * .7 + r * .5 + .02 * rng.random(); s.dreh([(r * .98, -.2 * r), (r * .8, .55 * r), (0, r)], inhalt, 5, M @ T(x + rng.normal(0, .004), y + rng.normal(0, .004), z) @ R(rng.random() * 60, 'Z'), zu=(False, False))
def stand(fein):
    """Marktstand: Holzgestell, Stoffdach, Obstkisten"""
    s = Stueck('stand', fein); i = s.zahl(); s.box(-1.08, -1.03, -.62, -.57, 0, 2.05, 'brett', ohne='uo'); s.kopie(i, T(2.11, 0, 0)); i = s.zahl(); s.box(-1.08, -1.03, .57, .62, 0, 2.4, 'brett', ohne='uo'); s.kopie(i, T(2.11, 0, 0))
    n = 6; V = []; m = 5
    for a in range(m + 1):
        for b in range(n + 1): u = a / m; x = -1.15 + 2.3 * b / n; V.append(Vector((x, lerp(-.95, .75, u), lerp(2.0, 2.45, u) - .05 * math.sin(PI * u) - .035 * math.sin(PI * b / n) + (.012 if b % 2 else 0))))
    F = [q for a in range(m) for b in range(n) for q in ([a * (n + 1) + b, a * (n + 1) + b + 1, (a + 1) * (n + 1) + b + 1], [a * (n + 1) + b, (a + 1) * (n + 1) + b + 1, (a + 1) * (n + 1) + b])]; mm = ['tuch' if (k // 2 % n) % 2 == 0 else 'tuchfest' for k in range(len(F))]; s._netz(V, F, mm); s._netz([v - Vector((0, 0, .014)) for v in V], [q[::-1] for q in F], mm)
    for b in range(n): x0 = -1.15 + 2.3 * b / n; x1 = x0 + 2.3 / n; z = V[b].z, V[b + 1].z; q = [Vector((x0, -.955, z[0])), Vector((x1, -.955, z[1])), Vector((x1, -.965, z[1] - .17)), Vector((x0, -.965, z[0] - .17))]; m1 = 'tuch' if b % 2 == 0 else 'tuchfest'; q = [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]; [(s.face(d, m1), s.face([v + Vector((0, .012, 0)) for v in d[::-1]], m1)) for d in q]
    s.box(-1.05, 1.05, -.6, .5, .66, .7, 'brett', T(0, 0, 0)); s.box(-1.05, 1.05, -.61, -.59, .12, .66, 'tuchfest', ohne='uo')
    if fein: s.box(-1.05, 1.05, .0, .5, .7, .84, 'brett', ohne='u')
    for k, (x, y, z, m) in enumerate([(-.74, -.38, .7, 'orange'), (-.12, -.38, .7, 'rot'), (.5, -.38, .7, 'gelb'), (-.6, .22, .84, 'gruen'), (.05, .22, .84, 'orange'), (.7, .22, .84, 'gruen')]):
        if fein or k < 3: kiste(s, T(x + .06, y, z) @ R(9, 'X'), .58, .38, .16, inhalt=m, saat=k)
    if fein: kiste(s, T(-.55, -.85, 0) @ R(5, 'Z'), .5, .34, .2, inhalt='gelb', saat=9); kiste(s, T(.3, -.86, 0) @ R(-4, 'Z'), .5, .34, .2, inhalt='rot', saat=10)
    return s
def kisten(fein):
    s = Stueck('kisten', fein); kiste(s, T(-.2, .05, 0)); kiste(s, T(-.19, .04, .205) @ R(4, 'Z')); kiste(s, T(-.21, .06, .41) @ R(-3, 'Z'), inhalt='orange', saat=2)
    if fein: kiste(s, T(.33, .1, 0) @ R(88, 'Z'), .5, .34, .22, 'brett')
    s.dreh([(.13, 0), (.15, .02), (.185, .24), (.2, .26), (.19, .27), (.17, .24)] if fein else [(.14, 0), (.19, .26)], 'geflecht', 16, T(.32, .08, .225), zu=(True, False)); s.dreh([(.175, .2), (0, .22)], 'gruen', 12, T(.32, .08, .225), zu=(False, False)); return s

def hocker(fein):
    """Garküche auf dem Gehweg wie in Hanoi: niedriger Tisch und fünf kleine Plastikhocker, darauf Schalen, Stäbchen und eine Kanne"""
    s = Stueck('hocker', fein); s.box(-.34, .34, -.25, .25, .455, .475, 'stahl', fase=.005); s.box(-.3, .3, -.21, .21, .425, .455, 'plastik', ohne='o')
    for x in (-.28, .28):
        for y in (-.19, .19): s.stab((x * 1.08, y * 1.1, 0), (x, y, .43), .013, .013, 'zink', 6 if fein else 3, zu=(False, False))
    def einer(M):
        s.box(-.13, .13, -.13, .13, .268, .285, 'lack', M, fase=.006)
        for a in range(4): # vier schräge Wangen mit Bogen dazwischen
            m = M @ R(90 * a, 'Z'); s._netz([m @ Vector(p) for p in ((-.128, -.128, .268), (.128, -.128, .268), (.134, -.134, .2), (-.134, -.134, .2), (-.152, -.152, 0), (-.105, -.152, 0), (-.095, -.134, .2), (.095, -.134, .2), (.105, -.152, 0), (.152, -.152, 0))], [[0, 3, 6, 7, 2, 1][::-1], [3, 4, 5, 6][::-1], [7, 8, 9, 2][::-1]], 'lack')
            if fein: s._netz([m @ Vector(p) for p in ((-.12, -.12, .268), (.12, -.12, .268), (.126, -.126, .2), (-.126, -.126, .2), (-.144, -.144, 0), (-.105, -.144, 0), (-.095, -.126, .2), (.095, -.126, .2), (.105, -.144, 0), (.144, -.144, 0))], [[0, 3, 6, 7, 2, 1], [3, 4, 5, 6], [7, 8, 9, 2]], 'lack')
    i = s.zahl(); einer(T(-.18, -.46, 0) @ R(8, 'Z')); s.kopie(i, *[T(x + .18, y + .46, 0) @ T(-.18, -.46, 0) @ R(w, 'Z') @ T(.18, .46, 0) for x, y, w in ((.26, -.5, -14), (.58, .02, 80), (-.6, .06, 96), (.05, .47, 5))])
    if fein:
        i = s.zahl(); s.dreh([(.03, .476), (.035, .48), (.065, .515), (.072, .53), (.066, .53), (.03, .492), (0, .49)], 'porzellan', 14, T(-.18, -.1, 0), zu=(False, False)); s.kopie(i, T(.33, .02, 0), T(.2, .19, 0)); s.dreh([(.045, .476), (.05, .5), (.05, .59), (.03, .62), (.012, .63), (0, .632)], 'stahl', 12, T(.02, .1, 0), zu=(False, False))
        s.dreh([(.028, .476), (.032, .56), (.026, .56)], 'rot', 10, T(-.23, .13, 0), zu=(True, False))
        for k in range(6): a = k * 1.05; s.stab((-.23, .13, .5), (-.23 + .03 * math.cos(a), .13 + .03 * math.sin(a), .68), .003, .003, 'latte', 3)
    return s

def auslage(fein):
    """Ware vor einem offenen Laden: Stufenregal mit Körben und Kisten, darüber hängende Beutel an einer Stange. Hinten ist die Hauswand"""
    s = Stueck('auslage', fein)
    for y0, y1, z in ((-.36, -.02, .3), (0, .3, .62)): s.box(-.86, .86, y0, y1, z - .03, z, 'brett', fase=.006); s.box(-.84, .84, y0 + .005, y0 + .02, 0 if y0 < -.1 else .3, z - .03, 'tuchfest', ohne='uo')
    for x in (-.84, .84): s.box(x - .02, x + .02, .26, .3, 0, 1.95, 'brett', ohne='uo'); s.box(x - .015, x + .015, -.34, .28, .02, .06, 'brett')
    s.stab((-.84, .27, 1.9), (.84, .27, 1.9), .014, .014, 'zink', 6 if fein else 3)
    for k, (x, w) in enumerate(((-.56, 'orange'), (.02, 'gruen'), (.58, 'gelb'))): kiste(s, T(x, -.19, .3) @ R(8, 'X'), .5, .3, .15, inhalt=w, saat=21 + k)
    korb = [(.12, 0), (.14, .02), (.17, .13), (.18, .14), (.17, .15), (.155, .13)] if fein else [(.13, 0), (.175, .14)]
    for k, (x, w) in enumerate(((-.6, 'rot'), (-.2, 'gelb'), (.2, 'rot'), (.6, 'gruen'))): s.dreh(korb, 'geflecht', 14, T(x, .15, .62), zu=(True, False)); s.dreh([(.16, .11), (.09, .17), (0, .19)], w, 12, T(x, .15, .62), zu=(False, False))
    rng = np.random.default_rng(4)
    for k in range(9 if fein else 5): # Beutel und Tücher an der Stange
        x = -.74 + 1.48 * k / (8 if fein else 4); h = .3 + .25 * rng.random(); b = .055 + .03 * rng.random(); m = ('rot', 'papier', 'gelb', 'tuchblau', 'gruen')[k % 5]; s.box(x - b, x + b, .235, .3, 1.86 - h, 1.86, m, R(0, 'Z'), fase=.02)
    return s

def bricola(fein):
    """Drei Eichenpfähle, oben mit Eisenband. Höhe 0 ist die Wasserfläche"""
    s = Stueck('bricola', fein); i = 0
    for k in range(3):
        a = k * 2.094 + .5; f = Vector((.38 * math.cos(a), .38 * math.sin(a), -1.6)); o = Vector((.115 * math.cos(a), .115 * math.sin(a), 2.25 + .12 * k)); m = lambda t: f.lerp(o, t); q = s.zahl()
        s.stab(m(0), m(.46), .135, .13, 'algen', 9, (False, False)); s.stab(m(.46), m(.52), .13, .128, 'algen', 9, (False, False)); s.stab(m(.52), m(1), .128, .115, 'eiche', 9, (False, True))
    s.dreh([(.265, 1.72), (.268, 1.8)], 'eisen', 12, zu=(False, False)); s.dreh([(.262, 1.8), (.259, 1.72)], 'eisen', 12, zu=(False, False)); return s
def palina(fein): s = Stueck('palina', fein); s.dreh([(.065, -1.6), (.065, 0), (.062, .5), (.06, 1), (.058, 1.5), (.056, 2), (.055, 2.45)] if fein else [(.065, -1.6), (.055, 2.45)], 'weiss', 10); s.dreh([(.055, 2.45), (.08, 2.48), (.085, 2.55), (.05, 2.63), (0, 2.66)], 'gelb', 10, zu=(True, False)); return s

def brunnen(fein):
    """Venezianischer Brunnenstein: achteckige Stufe, runder Stein mit Wulst, viereckiger Kranz, Eisendeckel"""
    s = Stueck('brunnen', fein); s.dreh([(.95, 0), (.95, .13), (.92, .15)], 'istrien', 8, R(22.5, 'Z')); s.dreh([(.5, .15), (.56, .17), (.58, .24), (.53, .28), (.55, .5), (.57, .7), (.6, .78), (.64, .82), (.64, .86)] if fein else [(.55, .15), (.64, .86)], 'istrien', 24, zu=(False, True)); s.box(-.58, .58, -.58, .58, .86, 1.03, 'istrien', fase=.03); s.dreh([(.44, 1.03), (.44, 1.055), (.4, 1.065), (0, 1.075)], 'eisen', 20, zu=(False, False))
    if fein:
        i = s.zahl(); s.dreh([(.12, -.03), (.12, .01), (.09, .025), (.06, .012), (0, .03)], 'istrien', 12, T(0, -.545, .52) @ R(90, 'X'), zu=(False, False)); s.kopie(i, *[R(90 * k, 'Z') for k in (1, 2, 3)]); s.box(-.41, .41, -.02, .02, 1.07, 1.085, 'eisen'); s.box(-.02, .02, -.41, .41, 1.07, 1.085, 'eisen')
    return s
def trog(fein):
    """Alpenbrunnen: ausgehöhlter Stamm auf Steinen, Holzsäule mit Rohr"""
    s = Stueck('trog', fein); t = .07; s.schlauch([(0, -.95, .36, .3, .24), (0, .95, .36, .3, .24)], 'holz', 16, R(90, 'Z'), 5, (True, True)); s.box(-.88, .88, -.22, .22, .5, .605, 'schwarz', ohne='o'); s.box(-.88, .88, -.22, .22, .545, .55, 'wasser', T(0, 0, .055), ohne='uhvlr'); s.box(-.97, .97, -.31, -.215, .58, .612, 'holz', fase=.01); s.box(-.97, .97, .215, .31, .58, .612, 'holz', fase=.01); s.box(-.97, -.87, -.22, .22, .58, .612, 'holz'); s.box(.87, .97, -.22, .22, .58, .612, 'holz')
    for x in (-.65, .65): s.box(x - .16, x + .16, -.3, .3, 0, .14, 'granit', fase=.03)
    s.box(-.085, .085, .31, .48, 0, 1.25, 'holz', fase=.012); s.dreh([(.135, 1.25), (0, 1.36)], 'holz', 4, T(0, .395, 0) @ R(45, 'Z'), zu=(True, False)); s.rohr([(0, .33, 1.0), (0, .1, 1.0), (0, .02, .96)], .018, 'eisen', 7)
    if fein: s.rohr([(0, .02, .95), (0, .0, .7), (0, .0, .6)], .007, 'licht', 5)
    return s
def wegkreuz(fein):
    s = Stueck('wegkreuz', fein); s.box(-.07, .07, -.06, .06, 0, 2.45, 'holz', fase=.01); s.box(-.52, .52, -.05, .05, 1.72, 1.84, 'holz', fase=.01)
    for q in (-1, 1): s.box(0, .78, -.17, .17, -.014, .014, 'brett', T(0, 0, 2.6) @ R(38 if q > 0 else 142, 'Y'), fase=.004)
    s.box(-.17, .17, -.15, .15, 0, .16, 'granit', fase=.04)
    if fein: s.box(-.16, .16, -.09, -.06, 1.3, 1.33, 'holz'); s.blaetter((0, -.13, 1.42), .09, 60, .06, 8, spitz=.8); [s.blaetter((x, -.18, 1.46 + z), .02, 9, .035, 60 + k, ('rot',), spitz=1) for k, (x, z) in enumerate([(-.07, 0), (.02, .05), (.08, .0)])]; s.box(-.05, .05, -.075, -.055, 1.98, 2.06, 'weiss')
    return s
def heuballen(fein): s = Stueck('heuballen', fein); M = T(0, 0, .64) @ R(90, 'Y'); s.dreh([(.5, -.6), (.62, -.585), (.65, -.5), (.655, 0), (.65, .5), (.62, .585), (.5, .6), (0, .59)] if fein else [(.63, -.6), (.63, .6)], 'stroh', 36 if fein else 14, M @ T(0, 0, 0)); return s
def tonkrug(fein): s = Stueck('tonkrug', fein); s.dreh([(.12, 0), (.14, .01), (.25, .22), (.305, .46), (.29, .64), (.2, .78), (.15, .83), (.15, .86), (.185, .89), (.185, .91), (.14, .905), (.12, .8)] if fein else [(.13, 0), (.3, .46), (.15, .84), (.18, .91)], 'ton', 28 if fein else 14, zu=(True, False)); s.dreh([(.125, .82), (0, .81)], 'schwarz', 10, zu=(False, False)); return s
def schaltkasten(fein):
    s = Stueck('schaltkasten', fein); s.box(-.39, .39, -.155, .155, .1, 1.15, 'grau', fase=.01); s.box(-.37, .37, -.14, .14, 0, .1, 'betonalt', ohne='uo'); s.box(-.41, .41, -.175, .175, 1.15, 1.19, 'grau', fase=.012)
    if fein:
        s.box(-.003, .003, -.158, -.15, .13, 1.12, 'schwarz'); s.box(.03, .05, -.17, -.15, .6, .74, 'schwarz')
        for x in (-.2, .2):
            for k in range(4): s.box(x - .1, x + .1, -.158, -.15, 1.0 + .025 * k, 1.01 + .025 * k, 'schwarz')
    return s
def hydrant(fein):
    s = Stueck('hydrant', fein); s.dreh([(.15, 0), (.15, .04), (.105, .06), (.1, .42), (.125, .44), (.125, .48), (.105, .5), (.1, .58), (.07, .66), (.03, .69), (.03, .74), (0, .745)] if fein else [(.13, 0), (.11, .5), (.03, .74)], 'lack', 14, zu=(False, False))
    for a, r, l in ((0, .045, .17), (180, .045, .17), (-90, .06, .17)): s.dreh([(r * .8, .08), (r * .8, l - .04), (r * 1.15, l - .04), (r * 1.15, l), (r * .4, l + .005), (r * .4, l + .025)], 'lack', 8, T(0, 0, .36) @ R(a, 'Z') @ R(90, 'Y'))
    return s
def buegel(fein): s = Stueck('buegel', fein); s.rohr([(-.36, 0, 0), (-.36, 0, .62), (-.32, 0, .74), (-.2, 0, .78), (.2, 0, .78), (.32, 0, .74), (.36, 0, .62), (.36, 0, 0)], .024, 'zink', 9, zu=(False, False)); [s.dreh([(.05, 0), (.05, .008)], 'zink', 8, T(x, 0, 0)) for x in (-.36, .36)] if fein else None; return s

# Name: (Bauplan, Breite und Höhe des Felds im Bild für die nahe Fassung, Anteil der Dreiecke in der mittleren Fassung)
STUECKE = {
    'laterne_alt': (laterne_alt, 512, 512, .4), 'laterne_mast': (laterne_mast, 256, 512, .4), 'laterne_holz': (laterne_holz, 256, 256, .4), 'bank': (bank, 512, 512, .3), 'bank_stein': (bank_stein, 256, 256, .4), 'eimer': (eimer, 256, 256, .4),
    'rad': (rad, 1024, 512, .22), 'rad_frei': (rad_frei, 1024, 512, .22), 'lastenrad': (lastenrad, 1024, 512, .25), 'laterne_krone': (laterne_krone, 256, 512, .4), 'amsterdammer': (amsterdammer, 128, 256, .5), 'haengelampe': (haengelampe, 256, 256, .4), 'roller': (roller, 512, 512, .35), 'topf': (topf, 512, 256, .3), 'kasten': (kasten, 512, 256, .3), 'cafe': (cafe, 512, 512, .3), 'cafe_schirm': (cafe_schirm, 512, 512, .25), 'poller': (poller, 128, 256, .4), 'briefkasten': (briefkasten, 256, 256, .4), 'haltestelle': (haltestelle, 512, 512, .5),
    'mast_beton': (mast_beton, 512, 256, .35), 'mast_trafo': (lambda f: mast_beton(f, True), 512, 256, .35), 'mast_knaeuel': (mast_knaeuel, 512, 512, .35), 'lampions': (lampions, 256, 256, .35), 'zweige': (zweige, 256, 256, .3), 'tafel': (tafel, 512, 1024, .6), 'mast_holz': (mast_holz, 512, 256, .35), 'mast_dose': (lambda f: mast_holz(f, True), 512, 256, .35), 'automat': (automat, 512, 512, .5), 'stand': (stand, 512, 1024, .1), 'bricola': (bricola, 512, 256, .5), 'palina': (palina, 256, 256, .5),
    'brunnen': (brunnen, 512, 512, .35), 'trog': (trog, 512, 256, .4), 'wegkreuz': (wegkreuz, 256, 256, .35), 'heuballen': (heuballen, 256, 256, .4), 'kisten': (kisten, 512, 256, .95), 'hocker': (hocker, 512, 256, .3), 'auslage': (auslage, 512, 512, .25), 'tonkrug': (tonkrug, 256, 256, .4), 'schaltkasten': (schaltkasten, 256, 256, .4), 'hydrant': (hydrant, 128, 256, .4), 'buegel': (buegel, 128, 128, .5),
}
