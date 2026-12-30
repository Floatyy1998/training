# Zweite Hälfte von ladenzeile.py für LADEN=ginza (wird dort eingelesen und nutzt dessen Namen): Läden, Obergeschosse, Vordächer und Regeln der japanischen Einkaufsgasse
Z = Ziegel(.265, 6, .235, 6, [(0, .000), (.12, -.022), (.45, -.028), (.62, -.004), (.76, .032), (.88, .034), (1, .000)], (.82, .034, .002), (.115, .122, .130), stufe=.018, siegel='lotos', streu=.12)
ziegelmat('ziegel', Z, 22)
K.farbton('first_z', (.12, .125, .13), rau=.8, schmutz=.5, var=.15, dichte=.6)
holz('sparren', grund=.17, tint=None, farbe=(1.1, .9, .75), dichte=.5)
holz('schalung', grund=.24, tint=None, farbe=(1.1, .9, .75), dichte=.4)
holz('bretter', grund=.34, tint='wand', bretter=.18, dichte=.5)
K.farbton('automatblech', (.60, .60, .58), rau=.35, schmutz=.35, var=.04, dichte=.6)


def laden(key, stube, gewicht=1., **meta):
    b = rohling('eg_' + key, gewicht=gewicht, **meta)
    nische(b, stube, boden_='granit', decke='daemmer')
    rolle(b)
    ALLE.append(b.name)
    return b


def kiste(b, x, z, y=0., f='theke', w=.42, t=.30, h=.24):
    b.quader(x - w / 2, y, z - t / 2, x + w / 2, y + h, z + t / 2, f, ohne='hu')


def noren(b, i, y0, z=.05, cx=0., w=1.8):
    n = druck('noren%d' % i, 'x', cx - w / 2, cx + w / 2, y0, y0 + .55, rau=.85, tex='Fabric062', breite=.4, falten=.2)
    vorn(b, cx - w / 2, y0, cx + w / 2, y0 + .55, z, n, 'noren')
    Q(b, [(cx + w / 2, y0, z - .01), (cx - w / 2, y0, z - .01), (cx - w / 2, y0 + .55, z - .01), (cx + w / 2, y0 + .55, z - .01)], 'st_blau', 'norenh')
    b.stab((cx - w / 2 - .08, y0 + .55, z - .005), (cx + w / 2 + .08, y0 + .55, z - .005), .028, 'theke')


b = laden('gemuese', 'obst', 1.5)
ware(b, 'gemuese', -1.62, .20, .30, .72)
ware(b, 'gemuese', .62, 1.62, .30, .72, .5)
ware(b, 'gemuese', -1.45, -.35, .02, 1.00, -.4, n=1)
for i, x in enumerate((.72, 1.10)):
    kiste(b, x, .92, 0, 'k_blau' if i else 'theke', .36, .28, .26)
b = laden('fisch', 'fisch', 1.1)
ware(b, 'fisch', -1.62, .55, .42, .66, front='k_weiss')
for i in range(3):          # Styroporkisten
    kiste(b, 1.20, .34, .22 * i, 'k_weiss', .50, .38, .20)
eimer(b, .82, .52, .15, 1, 1)
b = laden('fleisch', 'fleisch', 1.1)          # verglaste Theke bis an die Straße, darüber wird verkauft
vorn(b, -1.60, 0, .85, .42, .22, 'k_rot', 'theke_u')
vorn(b, -1.60, .42, .85, 1.12, .22, tischbild('gebaeck', -.3, .38, .22), 'theke_v')
liegt(b, -1.60, .85, 1.12, -.35, .22, 'edelstahl', 1)
for x, s in ((-1.60, -1), (.85, 1)):
    seite(b, x, 0, 1.12, -.35, .22, 'edelstahl', s, 'theke_s')
b.quader(-1.60, .40, .22, .85, .44, .24, 'edelstahl', ohne='hlr')
for i, x in enumerate((-1.2, -.7, -.2, .35)):
    b.quader(x - .16, 1.90, .05, x + .16, 2.10, .07, ('k_gelb', 'k_weiss', 'k_rot', 'k_weiss')[i], ohne='h')
b = laden('senbei', 'senbei', 1.2)
ware(b, 'gebaeck', -1.62, .30, .40, .56)
for i in range(4):          # Bonbongläser auf der Kiste
    dreh(b, [(.085, 0), (.09, .20), (.06, .23), (.06, .26), (0, .27)], .82 + (i % 2) * .30, .24 + .24 * (i // 2), .52, ('stroh', 'k_rot', 'k_gelb', 'k_gruen')[i], 'glas2', 8, -180, 180)
b.quader(.62, 0, .08, 1.34, .52, .62, 'theke', ohne='hu')
noren(b, 0, 1.75, .07)
b = laden('tee', 'tee', 1.1)
ware(b, 'trocken', -1.62, -.30, .36, .54, .2)
b.quader(.30, 0, .10, 1.10, .60, .56, 'theke', ohne='hu')
for i in range(3):
    dreh(b, [(.10, 0), (.10, .28), (.105, .28), (.105, .33), (0, .33)], .46 + i * .25, .33, .60, ('st_gruen', 'k_rot', 'st_schwarz')[i], 'teedose', 9, -180, 180)
topf(b, 1.48, .30, 1, 1.2, 'topfblau')
b = laden('keramik', 'kunst', 1.2)
ware(b, 'keramik', -1.62, .10, .38, .62)
ware(b, 'keramik', .60, 1.62, .38, .62, .4)
kiste(b, -1.2, .82, 0, 'theke', .5, .3, .22), kiste(b, .95, .82, 0, 'theke', .5, .3, .22)
b = laden('kuchen', 'gebaeck', 1.3)
ware(b, 'gebaeck', -1.62, .62, .52, .40)
hocker(b, 1.20, .40, 'theke', .40, .32)
noren(b, 2, 1.75, .07)
b = laden('blumen', 'blumen', 1.)
for i in range(9):          # Eimer und Töpfe voller Pflanzen auf zwei Stufen
    x = -1.48 + i * .37
    if i in (4, 5):
        continue
    topf(b, x, .34 + .10 * (i % 2), i, 1.25, ('metall', 'ton', 'k_weiss')[i % 3])
for i, x in enumerate((-1.30, -.85, 1.05, 1.48)):
    topf(b, x, .82, i * 2 + 1, .95, ('ton', 'topfblau')[i % 2])
b = laden('dagashi', 'kiosk', 1.3)
ware(b, 'tueten', -1.62, .10, .36, .60)
ware(b, 'tueten', .70, 1.62, .36, .60, .6)
for i in range(12):
    x = -1.50 + i * .27
    b.quader(x - .06, 1.62 + .1 * (i % 3), .05, x + .06, 2.12, .075, ('st_gelb', 'st_rot', 'st_gruen', 'st_weiss', 'st_hblau')[i % 5], ohne='h')
b = laden('kleid', 'kleider', 1.2)
reihe_kleider(b, -XI + .03, .25, 2.08, .10, 4)
reihe_kleider(b, .45, XI - .03, 1.42, .50, 9, .74)
for x in (.52, 1.60):
    b.stab((x, 0, .50), (x, 1.46, .50), .03, 'edelstahl')
ware(b, 'stoffe', -1.62, -.30, .42, .60)
b = laden('schuh', 'schuhe', .9)
ware(b, 'schuhe', -1.62, -.10, .34, .64)
ware(b, 'schuhe', .60, 1.62, .34, .64, .5)
b = laden('korb', 'taschen', 1.)
ware(b, 'keramik', -1.62, -.50, .34, .56, -.2)
for i, (x, z, r) in enumerate(((.62, .30, .20), (1.10, .34, .24), (1.45, .72, .17), (.80, .76, .15))):          # Körbe ineinander
    for q in range(3):
        dreh(b, [(r * .75, 0), (r, .22 if not q else .07), (r * 1.05, .24 if not q else .09)] + ([(r * .9, .06), (0, .05)] if q == 2 else []), x, z, .19 * (q > 0) + .06 * q, 'stroh', 'korb%d' % (q > 0), 9, -180, 180)
for i in range(5):          # Besen und Kehrwische
    x = -1.35 + i * .28
    b.stab((x, 1.35, .08), (x, 2.12, .08), .02, 'theke')
    dreh(b, [(.10, 0), (.03, .30), (0, .32)], x, .08, 1.08, 'stroh', 'besen', 6, -180, 180)
b = rohling('eg_lokal', gewicht=1.1)          # Lokal: Schiebetüren aus Holzgitter, davor der Noren
ALLE.append(b.name)
vorn(b, -XI, 0, XI, YS, -.16, stubenglas('lokal', 0., .10, glas=.25, hell=1.3, dichte=.8, mass=MASS), 'lokalglas')
seite(b, -XI, 0, YS, -.16, 0, PF, 1, 'loks'), seite(b, XI, 0, YS, -.16, 0, PF, -1, 'loks')
liegt(b, -XI, XI, YS, -.16, 0, PF, -1, 'loko')
qk(b, -XI, 0, -.16, XI, .62, -.08, 'theke', 'hlr', 'lokbr')
for i in range(5):
    x = -XI + i * 2 * XI / 4
    qk(b, x - .035, .0, -.16, x + .035, YS, -.07, 'altholz', 'hou', 'lokst')
staebe(b, -XI + .04, XI - .04, .022, .115, .62, 2.02, -.155, -.12, 'altholz', 'lokgit', flanken=False)
qk(b, -XI, 2.0, -.16, XI, 2.08, -.06, 'altholz', 'hlr', 'lokq')
noren(b, 1, 1.52, .04, .0)
topf(b, -1.45, .24, 1, 1.2, 'topfblau'), topf(b, 1.45, .24, 0, 1.1)


def wohnfront(name, art, gewicht):
    """Haustür mit Glasfeld links, geputzte oder verbretterte Wand rechts: Platz für den Getränkeautomaten und Topfpflanzen"""
    b = rohling(name, art == 'laden', gewicht=gewicht)
    xt = -.15
    seite(b, -XI, 0, YS, -.14, 0, PF, 1, 'haus_s'), seite(b, xt, 0, YS, -.14, 0, PF, -1, 'haus_s')
    liegt(b, -XI, xt, YS, -.14, 0, PF, -1, 'haus_o')
    vorn(b, -XI, 0, xt, YS, -.14, 'glas', 'hausglas')
    n = 2
    for i in range(n):
        x0, x1 = -XI + i * (xt + XI) / n, -XI + (i + 1) * (xt + XI) / n
        rahmen(b, x0, .02, x1, YS - .02, -.14, -.10, .07, 'theke', key='schieb')
        qk(b, x0 + .07, .02, -.14, x1 - .07, .52, -.115, 'theke', 'hulr', 'schbr')
        staebe(b, x0 + .07, x1 - .07, .02, .10, .52, YS - .09, -.138, -.115, 'theke', 'schst', flanken=False)
    vorn(b, xt, 0, XI, YS, 0, 'bretter' if art == 'laden' else 'laib', 'hauswand')
    topf(b, .10, .26, 1, 1.15, 'topfblau')
    if art != 'laden':
        for i, (x, g) in enumerate(((.55, 1.), (.95, 1.25), (1.38, .95))):
            topf(b, x, .28, i, g, ('ton', 'topfblau', 'k_weiss')[i])
    return b


wohnfront('eg_getraenke', 'laden', 1.6)
wohnfront('eg_haus', 'tuer', 2.)
b = rohling('eg_zu', gewicht=.5)
vorn(b, -XI, 0, XI, YS - .26, -.06, 'rollo', 'rolltor')
rolle(b)


def ginza_oben():
    # ---------- Obergeschosse ----------
    def fenster(name, w, h, sitz, gewicht, rahm, gelaender=None, **meta):
        LO = loch(w, h)
        b = K.teil(name, 'og', loch=LO, sitz=sitz, gewicht=gewicht, art='fenster', **meta)
        b.laibung(LO, .10, 'laib' if rahm == 'alu' else 'sparren', unten=False)
        b.fenster(LO, .07, rahm, 'glas', nx=2, ny=1, rb=.045)
        rahmen(b, -w / 2 - .07, -.05, w / 2 + .07, h + .07, 0, .035, .07, rahm, innen=False, key='fra')
        if gelaender:
            for x0, z0, x1, z1 in ((-w / 2 - .10, .30, w / 2 + .10, .30), (-w / 2 - .10, 0, -w / 2 - .10, .30), (w / 2 + .10, 0, w / 2 + .10, .30)):
                for y in (-.02, .55):
                    b.stab((x0, y, z0), (x1, y, z1), .035, gelaender)
            n = round(w / .12)
            for i in range(n + 1):
                x = -w / 2 - .10 + i * (w + .20) / n
                duennstab(b, (x, 0, .30), (x, .55, .30), .02, gelaender)
        return b
    fenster('og_fenster', 1.75, 1.15, .85, 2., 'alu', 'eisen')
    b = fenster('og_fenster_t', 1.75, 1.15, .85, 1.4, 'alu', 'eisen', familie='og_fenster')          # Töpfe und Wäsche am Geländer
    b.quader(-.95, -.05, .02, .95, -.02, .30, 'theke', ohne='h')
    for i, (x, g) in enumerate(((-.66, .8), (-.25, .65), (.55, .85))):
        topf_an(b, x, -.02, .16, i, g)
    b = fenster('og_holz', 1.9, 1.20, .80, 1.8, 'sparren', 'sparren')
    staebe(b, -.90, .90, .022, .12, .05, 1.15, -.075, -.055, 'sparren', 'fgit', flanken=False)
    b = fenster('og_klein', 1.05, .85, 1.10, .9, 'alu')
    b = fenster('og_waesche', 1.75, 1.15, .85, .8, 'alu', None)
    for s in (-1, 1):
        b.stab((s * 1.0, 1.25, 0), (s * 1.0, 1.25, .48), .022, 'edelstahl')
    waesche(b, -1.05, 1.05, 1.25, .44, 7)
    # ---------- Vordächer ----------
    meta = dict(ebene=[1], gruppe='vordach', an=['laden'], anteil=.96, vorn=1, bank=0, ecke=0)
    vordach(Z, 'lauf_ziegel', -.05, .85, 21, dict(gewicht=2.6, kernton='#4a4d50', **meta), sp=.40)
    for n_, m_, g_, to in (('b', 'pl_blauweiss', 1.3, '#7f90b8'), ('r', 'pl_rotweiss', 1.5, '#b8786c'), ('g', 'pl_gruenweiss', 1.3, '#7fa890'), ('o', 'pl_orange', .9, '#c08a58')):
        plane('lauf_markise_' + n_, m_, g_, 1.20, .42, .18, ton=to, yo=-.06, anteil=.96)
    plane('lauf_blech', 'grauwell', .9, 1.10, .26, blech=True, ton='#80868a', yo=-.08, anteil=.96)
    # ---------- Schilder ----------
    for k, _, _, namen in LAEDEN:
        for i, (w, *_) in enumerate(namen):
            b = K.teil('anbau_schild_%s%d' % (k, i), 'anbau', platz='mitte', geschosse='og', ueber=['eg_' + k], hoehe=.07 + .010 * i, anteil=1 if i else .7, einmal=1, vorn=1, wort=w if i < len(namen) - 1 else 0, fern=1)
            schildkasten(b, 's_%s%d' % (k, i), -SW_ / 2, 0, SW_ / 2, SH_, .0, .14)
    for i, (k, w, *_) in enumerate(AUSL):
        b = K.teil('anbau_ausleger_' + k, 'anbau', platz='grenze', geschosse='og', hoehe=.85 + .18 * (i % 3), anteil=.20, einmal=1, vorn=1, wort=w)
        nasenschild(b, 'v_' + k, .14, .14 + AW, 0, AH, .13)
    for i, (w, *_) in enumerate(NOBORI):          # Fahnen quer zur Straße am Mast mit schwerem Fuß
        b = K.teil('anbau_nobori_%d' % i, 'anbau', platz='grenze', hoehe=0, anteil=.24, einmal=1, vorn=1, beiLaden=1, wort=w)
        z0 = .52
        b.stab((0, .05, z0 + .47), (0, 2.42, z0 + .47), .026, 'k_weiss')
        b.stab((0, 2.40, z0 - .02), (0, 2.40, z0 + .47), .018, 'k_weiss')
        dreh(b, [(.17, 0), (.17, .07), (.04, .10), (.04, .16), (0, .16)], 0, z0 + .47, 0, 'k_weiss', 'fuss', 8, -180, 180)
        for s in (-1, 1):
            za, zb = z0 + .45, z0
            m = druck('nobori%d' % i, 'z', *((za, zb) if s > 0 else (zb, za)), .83, 2.38, rau=.85, tex='Fabric062', breite=.4, falten=.16)
            p = [(s * .004, .83, za), (s * .004, .83, zb), (s * .004, 2.38, zb), (s * .004, 2.38, za)] if s > 0 else [(s * .004, .83, zb), (s * .004, .83, za), (s * .004, 2.38, za), (s * .004, 2.38, zb)]
            o = jh.platz(b, ('nobori', i, s))
            b.flaeche(p, m, [(o, 0), (o + .45, 0), (o + .45, 1.55), (o, 1.55)])
    for i, (mat, kap) in enumerate((('k_rot', 'dunkel'), ('k_weiss', 'dunkel'))):
        b = K.teil('anbau_lampion_%s' % 'rw'[i], 'anbau', platz='grenze', hoehe=1.55, anteil=.42 - .16 * i, vorn=1, beiLaden=1, wort=0)
        lampion(b, 0, .66, .26, .15, mat, kap, 10, 2.6)
        b.stab((0, .70, 0), (0, .70, .28), .02, 'eisen')
    for i in range(3):          # Getränkeautomat neben der Haustür
        b = K.teil('anbau_automat_%d' % i, 'anbau', platz='mitte', an=['eg_getraenke'], hoehe=0, anteil=.5 if i < 2 else 1, vorn=1, einmal=1, wort=0, boden=1)
        x0 = .52
        b.quader(x0, .06, .06, x0 + 1.0, 1.89, .72, 'automatblech', ohne='hvu')
        vorn(b, x0, .06, x0 + 1.0, 1.89, .72, druck('automat%d' % i, 'x', x0, x0 + 1.0, .06, 1.89, rau=.25, schmutz=.25, dichte=1.5), 'automat%d' % i)
        b.quader(x0 + .04, 0, .10, x0 + .96, .06, .68, 'dunkel', ohne='hu')
    for n in (3, 7, 11, 14):
        b = K.teil('anbau_schild_nr_%d' % n, 'anbau', platz='mitte', an=['eg_haus'], hoehe=1.55, anteil=.6, einmal=1, vorn=1, beiLaden=0, wort=0)
        vorn(b, -.04, 0, .20, .16, .012, druck('nr_%d' % n, 'x', -.04, .20, 0, .16, rau=.3, schmutz=.35, dichte=1.6))
        b.quader(-.04, 0, 0, .20, .16, .0118, 'metall', ohne='hv')
    # ---------- Kabel, Klima ----------
    buendel('lauf_kabel', 5, 2.28, .10, .7, 4, [1], .03)
    b = K.teil('anbau_klima', 'anbau', platz='grenze', hoehe=.75, anteil=.30, geschosse='og')
    klima(b, 0, 0)
    b.stab((-.44, .20, .03), (-.44, -.70, .03), .035, 'pvc')
    b = K.teil('anbau_klima_seite', 'anbau', platz='grenze', hoehe=.05, anteil=.45, geschosse='eg', vorn=-1, wort=0)
    klima(b, 0, 0, gestell=False)
    b = K.teil('anbau_rohr', 'anbau', platz='rand', dehnen=1, anteil=.8)
    b.stab((0, 0, .06), (0, 5., .06), .07, 'altholz')
    # ---------- Traufe, Sockel, Regeln ----------
    traufe(Z, .55, 24, rund=False, sp=.40, d=.06, balken=(-.20, -.08, .05), stirnbrett='sparren', mat_balken='sparren')
    b = K.teil('band', 'band', breite=2.0)
    b.profil([(0, -.10), (.03, -.10), (.03, .06), (0, .06)], 0, 2.0, 'sparren')
    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)
    b.profil([(.03, 0), (.03, .35), (0, .36)], 0, 2.0, 'beton')
    AKZ = ['#5a4030', '#3a322c', '#7a5a3c', '#4a4640']
    j = lambda n, br, orm=False: {'c': n + '_c.webp', 'c_k': n + '_c_k.webp', 'breite': br, 'n': {'clay_plaster': 'machiya_wand'}.get(n, n) + '_n.webp', **({'orm': n + '_orm.webp'} if orm else {})}
    K.kacheln.update({'putz': j('japan_k_putz', 1.1), 'holzwand': j('weathered_planks', 2.0), 'band': j('japan_k_band', 2.11), 'dach': j('machiya_kawara', 2.12, True)})
    wand = {'name': 'putz', 'kachel': 'putz', 'abplatzen': 0, 'feucht': .4, 'algen': .12, 'flecken': .40, 'laufspuren': .7, 'gewicht': 2.2, 'farben': ['#d9ccb0', '#cfc0a2', '#e2dac6', '#c9b896', '#d4cdbd', '#bfb29a']}
    waende = [{'name': 'holzwand', 'kachel': 'holzwand', 'abplatzen': 0, 'feucht': .3, 'algen': .06, 'flecken': .3, 'laufspuren': .5, 'gewicht': 1.6, 'farben': ['#8a6f58', '#75604e', '#a08468', '#6a5a4e']},
              {'name': 'band', 'kachel': 'band', 'abplatzen': 0, 'feucht': .2, 'algen': .06, 'flecken': .25, 'laufspuren': .5, 'gewicht': .7, 'farben': ['#c6b9a6', '#a89a88', '#b8b6ae', '#9c8874']}]
    K.regeln = {
        'feld': [3.0, 4.3], 'geschoss': OG, 'erdgeschoss': HE, 'rand': .12, 'wand': wand, 'waende': waende, 'farben': {'wand': wand['farben'], 'akzent': AKZ}, 'brandwand': {'farbe': '#a89c88', 'art': 'putz'},
        'dach': {'form': 'sattel', 'zurStrasse': -1, 'neigung': 24, 'ueberstand': .55, 'ortgang': .16, 'giebelfenster': 0, 'kachel': 'dach', 'farbe': '#ffffff', 'farben': ['#ffffff', '#e8e9ec', '#c9b8a8', '#d4d7dc', '#b8c2c8'], 'kamine': 0, 'flecken': .2, 'flechten': .06, 'raster': 0},
        'haus': {'breite': [3.8, 6.6], 'traufsprung': .7}, 'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': 0, 'tueren': {'abstand': 60, 'mitte': 0, 'wand': 3.0}, 'hof': {'fenster': .6}, 'glas': {'spiegel': .15}}
    kw = dict(wand=L_('#d9ccb0'), akzent=L_(AKZ[0]), feld=BW, eg=HE, og=OG)
    kw2 = {**kw, 'hoehe': 560}
    schluss(AKZ, [([['eg_gemuese', 'eg_keramik', 'eg_getraenke', 'eg_senbei', 'eg_fisch'], ['og_fenster+anbau_schild_gemuese0', 'og_holz+anbau_schild_keramik0+anbau_ausleger_cha', 'og_waesche', 'og_fenster_t+anbau_schild_senbei0', 'og_klein+anbau_schild_fisch0+anbau_klima']], {**kw, 'hoehe': 800}),
                  ([['eg_tee', 'eg_kuchen', 'eg_blumen', 'eg_dagashi', 'eg_kleid']], kw2), ([['eg_schuh', 'eg_korb', 'eg_lokal', 'eg_fleisch', 'eg_haus']], kw2)], PNG, grund=.66)
