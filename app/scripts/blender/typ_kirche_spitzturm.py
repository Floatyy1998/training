# Bautyp kirche_spitzturm: mitteleuropäische Dorf- und Stadtkirche. Verputztes Langhaus mit Schieferdach und Strebepfeilern, Spitzbogenfenster,
# eingezogener Chor mit dreiseitigem Schluss, Sakristei, im Westen der Turm mit Portal, Schallfenstern, Uhr und achtseitigem Spitzhelm.
# Achsen: x quer, y längs (Turm im Westen = -y, Chor im Osten = +y), z oben. Nennmaß: Schiff 14 m breit, 43 m lang mit Turm und Chor, 51 m hoch.
# Aufruf: blender -b --factory-startup -P typ_kirche_spitzturm.py -- <Texturensammlung> <Ausgabeordner>
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente  # noqa: E402

BS, Y0, Y1, TR, FI = 7., -10., 16., 9.2, 16.2  # halbe Schiffbreite, Schiff von/bis, Traufe, First
BC, YC, YA, FC = 4.8, 22., 26.5, 14.0  # halbe Chorbreite, Ende des geraden Chors, Scheitel des Chorschlusses, First des Chors
BT, YT, HT, SP = 3.3, -16.6, 27., 49.  # halbe Turmbreite, Westwand des Turms, Traufe des Turms, Helmspitze
UNTEN, SOCKEL = -1.6, .9  # so tief reichen die Wände in den Boden; Höhe des Steinsockels


def fenster(u, z=3.0, b=1.5, h=3.6, **kw):
    return dict(u=u, z=z, b=b, h=h, bogen='spitz', fuell='glas', masswerk='stein', **kw)  # Maßwerk: Mittelpfosten, zwei Teilbögen, Kreis


def kirche(M, name, st):
    N = M.netz(name)
    fein, auf = (7, 3, 2)[st], st < 2  # Bogenpunkte; mit Öffnungen?
    grob = lambda ls: ls if st == 0 else [{k: v for k, v in l.items() if k not in ('masswerk', 'lamellen', 'gewaende', 'sprosse')} for l in ls]  # Kleinteile nur ganz nah, sonst gebacken
    def wand(a, b, z1, luecken=(), mat='putz', z0=SOCKEL, **kw):
        N.wand(a, b, z0, z1, mat, grob(luecken) if auf else (), tiefe=.38, laibung='stein', plan=M.plan((b[1] - a[1], a[0] - b[0], 0.)), fein=fein, **kw)
        if z0 == SOCKEL:  # Sockel aus Stein, steht etwas vor und reicht in den Boden
            dx, dy = b[0] - a[0], b[1] - a[1]
            l = math.hypot(dx, dy)
            nx, ny = dy / l * .07, -dx / l * .07
            N.flaeche([(a[0] + nx, a[1] + ny, UNTEN), (b[0] + nx, b[1] + ny, UNTEN), (b[0] + nx, b[1] + ny, SOCKEL), (a[0] + nx, a[1] + ny, SOCKEL)], 'stein')
            N.flaeche([(a[0] + nx, a[1] + ny, SOCKEL), (b[0] + nx, b[1] + ny, SOCKEL), (b[0], b[1], SOCKEL + .07), (a[0], a[1], SOCKEL + .07)], 'stein')
    # Langhaus: Südwand (außen -x ... hier Ostseite = +x), Nordwand, Giebel
    ys = [-6.6, -0.5, 5.6, 11.7]
    wand((BS, Y0), (BS, Y1), TR, [fenster(y - Y0) for y in ys])  # Wand auf +x, läuft nach +y: außen ist +x
    wand((-BS, Y1), (-BS, Y0), TR, [fenster(Y1 - y) for y in ys])
    wand((-BS, Y0), (-BT, Y0), TR)
    wand((BT, Y0), (BS, Y0), TR)
    wand((BS, Y1), (BC, Y1), TR)
    wand((-BC, Y1), (-BS, Y1), TR)
    # Giebeldreiecke über der Traufe (West hinter dem Turm, Ost über dem Chor)
    N.flaeche([(-BS, Y0, TR), (BS, Y0, TR), (0, Y0, FI)], 'putz')
    N.flaeche([(BS, Y1, TR), (-BS, Y1, TR), (0, Y1, FI)], 'putz')
    # Dach mit Überstand
    ue, dz = .45, .45
    for s in (-1, 1):
        p = [(s * (BS + ue), Y0 - .25, TR - dz), (s * (BS + ue), Y1 + .25, TR - dz), (0, Y1 + .25, FI + .12), (0, Y0 - .25, FI + .12)]
        N.schraeg(p if s > 0 else list(reversed(p)), 'dach')
        q = [(s * (BS + ue), Y0 - .25, TR - dz), (s * BS, Y0 - .25, TR - dz - .02), (s * BS, Y1 + .25, TR - dz - .02), (s * (BS + ue), Y1 + .25, TR - dz)]  # Untersicht der Traufe
        N.flaeche(q if s > 0 else list(reversed(q)), 'stein')
    # Strebepfeiler zwischen den Fenstern und an den Ecken
    if st < 2:
        for s in (-1, 1):
            for y in [Y0 + .5, -3.55, 2.55, 8.65, Y1 - .5]:
                x0, x1 = (BS, BS + 1.15) if s > 0 else (-BS - 1.15, -BS)
                N.quader(x0, y - .38, UNTEN, x1, y + .38, 5.6, 'stein', ohne='uo' + ('w' if s > 0 else 'e'))
                a, b = (x1, x0) if s > 0 else (x0, x1)  # a außen, b an der Wand
                N.schraeg([(a, y - .38, 5.6), (a, y + .38, 5.6), (b, y + .38, 7.3), (b, y - .38, 7.3)] if s > 0 else [(a, y + .38, 5.6), (a, y - .38, 5.6), (b, y - .38, 7.3), (b, y + .38, 7.3)], 'stein')
                for yy, o in ((y - .38, -1), (y + .38, 1)):
                    t = [(a, yy, 5.6), (b, yy, 7.3), (b, yy, 5.6)]
                    N.flaeche(t if (o * s) < 0 else list(reversed(t)), 'stein')
    # Chor: zwei gerade Wände und dreiseitiger Schluss
    ec = [(BC, Y1), (BC, YC), (BC * .42, YA), (-BC * .42, YA), (-BC, YC), (-BC, Y1)]
    for i, (a, b) in enumerate(zip(ec, ec[1:])):
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        wand(a, b, TR, [fenster(l / 2, z=3.2, b=1.25, h=3.4)] if i != 4 else [])  # Nordwand des Chors verdeckt die Sakristei
    fc = (0, Y1, FC)
    fe = (0, YC - .4, FC)
    d = [(x * (1 + ue / BC), y + (ue if y > Y1 else 0), TR - dz) for x, y in ec]
    N.schraeg([d[0], d[1], fe, fc], 'dach')
    N.schraeg([d[4], d[5], fc, fe], 'dach')
    for a, b in zip(d[1:4], d[2:5]):
        N.schraeg([a, b, fe], 'dach')
    # Sakristei im Norden des Chors (-x) mit Pultdach
    sx0, sx1, sy0, sy1 = -BC - 4.6, -BC, Y1 + 1., YC - .6
    wand((sx0, sy0), (sx1, sy0), 3.2, [dict(u=2.3, z=.05, b=1.1, h=2.05, bogen='recht', fuell='holz', gewaende='stein', rahmen=.18)], z0=UNTEN)
    wand((sx0, sy1), (sx0, sy0), 3.2, [dict(u=(sy1 - sy0) / 2, z=1.3, b=.9, h=1.2, bogen='recht', fuell='glas')])
    wand((sx1, sy1), (sx0, sy1), 3.2)
    N.schraeg([(sx0 - .3, sy0 - .3, 3.0), (sx0 - .3, sy1 + .3, 3.0), (sx1, sy1 + .3, 5.4), (sx1, sy0 - .3, 5.4)][::-1], 'dach')
    for yy, o in ((sy0, 1), (sy1, -1)):
        t = [(sx0, yy, 3.2), (sx1, yy, 3.2), (sx1, yy, 5.3)]
        N.flaeche(t if o > 0 else list(reversed(t)), 'putz')
    # Turm: vier Wände vom Boden bis zur Traufe; Portal im Westen, darüber Fenster, Uhr, Schallfenster
    schall = dict(z=20.2, b=1.6, h=2.6, bogen='spitz', fuell='laden', lamellen='holz', tief=.36)  # Schallöffnung mit schrägen Brettern
    tw = [((-BT, YT), (BT, YT)), ((BT, YT), (BT, Y0)), ((BT, Y0), (-BT, Y0)), ((-BT, Y0), (-BT, YT))]  # West, Süd(+x), Ost, Nord
    for i, (a, b) in enumerate(tw):
        lu = [dict(schall, u=BT)]
        if i == 0:
            lu += [dict(u=BT, z=.14, b=2.5, h=2.6, bogen='spitz', fuell='holz', tief=.65, sprosse='laden', gewaende='stein', rahmen=.34, steil=.8),  # Portal mit Gewände, zwei Türflügel
                   dict(u=BT, z=9.4, b=1.2, h=2.3, bogen='spitz', fuell='glas', masswerk='stein')]
        elif i != 2:
            lu += [dict(u=BT, z=10.4, b=.7, h=1.5, bogen='spitz', fuell='glas')]
        if i == 2:
            N.wand(a, b, FI - 1.5, HT, 'putz', grob(lu) if auf else (), tiefe=.38, laibung='stein', plan=M.plan((b[1] - a[1], a[0] - b[0], 0.)), fein=fein)  # nur über dem Kirchendach sichtbar
        else:
            wand(a, b, HT, lu, z0=UNTEN if i == 0 else SOCKEL)
        if st < 2:  # Gesimse rund um den Turm
            dx, dy = (b[0] - a[0]) / (2 * BT), (b[1] - a[1]) / (2 * BT)
            nx, ny = dy, -dx
            for z, v in ((TR + .3, .09), (18.9, .09), (HT - .35, .2)):
                if i == 2 and z < FI:
                    continue
                p0 = (a[0] - dx * v + nx * v, a[1] - dy * v + ny * v)
                p1 = (b[0] + dx * v + nx * v, b[1] + dy * v + ny * v)
                N.flaeche([(p0[0], p0[1], z), (p1[0], p1[1], z), (p1[0], p1[1], z + .32), (p0[0], p0[1], z + .32)], 'stein')
                N.flaeche([(p0[0], p0[1], z + .32), (p1[0], p1[1], z + .32), (b[0], b[1], z + .42), (a[0], a[1], z + .42)], 'stein')
                N.flaeche([(a[0], a[1], z - .1), (b[0], b[1], z - .1), (p1[0], p1[1], z), (p0[0], p0[1], z)], 'stein')
            if i != 2:  # Uhr: dunkles Zifferblatt mit goldenem Ring und Zeigern
                mx, my = (a[0] + b[0]) / 2 + nx * .05, (a[1] + b[1]) / 2 + ny * .05
                kreis = lambda r, t=0., n=20: [(mx + dx * r * math.cos(2 * math.pi * k / n) + nx * t, my + dy * r * math.cos(2 * math.pi * k / n) + ny * t, 16.6 + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
                N.flaeche(kreis(1.12), 'gold')
                N.flaeche(kreis(1.0, .02), 'uhr')
                for w, lg in ((R90 * .35, .62), (-R90 * 1.2, .88)):  # Zeiger
                    c, s_ = math.cos(w), math.sin(w)
                    z = lambda u, q, t=.04: (mx + dx * (u * c - q * s_) + nx * t, my + dy * (u * c - q * s_) + ny * t, 16.6 + u * s_ + q * c)
                    N.flaeche([z(-.1, -.035), z(lg, -.035), z(lg, .035), z(-.1, .035)], 'gold')
    # Helm: vom Viereck über Eckschrägen ins Achteck, dann acht Flächen zur Spitze
    yc = (YT + Y0) / 2
    e, z8 = BT + .28, HT + 4.6
    a8 = e * (SP - z8) / (SP - HT)
    r8 = a8 / math.cos(math.pi / 8)
    okt = [(r8 * math.cos(math.pi / 8 + math.pi / 4 * k), yc + r8 * math.sin(math.pi / 8 + math.pi / 4 * k), z8) for k in range(8)]
    eck = [(e, yc + e, HT), (-e, yc + e, HT), (-e, yc - e, HT), (e, yc - e, HT)]  # NO, NW, SW, SO: Ecke k liegt bei 45 + 90 k Grad
    sp = (0, yc, SP)
    if st == 2:
        for k in range(4):
            N.schraeg([eck[(k + 3) % 4], eck[k], sp], 'dach')
    else:
        for k in range(4):
            N.schraeg([eck[k], okt[2 * k + 1], okt[2 * k]], 'dach')  # Eckschräge
            N.schraeg([eck[k], eck[(k + 1) % 4], okt[(2 * k + 2) % 8], okt[2 * k + 1]], 'dach')  # Seite über der Wand
        for k in range(8):
            N.schraeg([okt[k], okt[(k + 1) % 8], sp], 'dach')
    N.flaeche(list(reversed(eck)), 'stein')  # Untersicht des Helmrands
    if st < 2:  # Kugel und Kreuz
        N.dreh([(.0, SP - .4), (.16, SP - .2), (.3, SP + .25), (.16, SP + .62), (.04, SP + .75)], 'gold', n=10, mitte=(0, yc), zu=False)
        N.quader(-.05, yc - .05, SP + .7, .05, yc + .05, SP + 2.7, 'gold', ohne='u')
        N.quader(-.62, yc - .05, SP + 1.85, .62, yc + .05, SP + 1.97, 'gold')
    N.quader(-2.3, YT - 1.2, UNTEN, 2.3, YT + .02, .14, 'stein', ohne='un')  # Stufe vor dem Portal
    if st < 2:
        N.quader(-2.75, YT - 1.75, UNTEN, 2.75, YT - 1.2, .0, 'stein', ohne='un')
    N.schiebe(0., -(YT + YA) / 2)
    return N


R90 = math.pi / 2


def main(lib, aus):
    M = Mal('kirche_spitzturm', lib, aus, name='Kirche mit Spitzturm', art='typ', atlas=(2048, 1024, 512), gross=1.6, glatt=30., orm=True)
    M.foto('putz', 'plastered_wall', 2.5, einfarbig=True, hell=.72, farbe=(1.05, 1., .90), schmutz=.2, var=.03, streifen=.12, moos=.05, patina=0., kante=.012)  # ruhiger, gepflegter Kalkputz in warmem Weiß: nur leichte Schmutzfahnen unter Gesimsen und am Sockel
    M.foto('stein', 'sandstone_blocks_05', 2.0, hell=.34, farbe=(1.12, 1., .82), schmutz=.5, var=.1, streifen=.3, moos=.3, kante=.015)
    M.foto('dach', 'roof_slates_02', 2.0, hell=.085, farbe=(.95, 1., 1.08), schmutz=.3, var=.12, streifen=.25, moos=.0, patina=.3, kante=.01, dreck=(.05, .06, .04))
    M.farbton('glas', (.018, .024, .034), rau=.08, schmutz=.2, var=.25, streifen=.1, kante=0, glanz=1., dichte=1.)
    M.farbton('holz', (.085, .045, .022), rau=.7, schmutz=.4, var=.2, streifen=.4, kante=.008, dichte=1.)
    M.farbton('laden', (.045, .034, .026), rau=.8, schmutz=.3, var=.2, streifen=.5, kante=0, dichte=.8)
    M.farbton('uhr', (.02, .024, .04), rau=.4, schmutz=.2, var=.05, streifen=.1, kante=0, dichte=1.5)
    M.farbton('gold', (.78, .56, .14), rau=.3, schmutz=.25, var=.08, streifen=.1, kante=0, dichte=1.5)
    for st in (0, 1, 2):
        M.stufe(st, kirche(M, 'kirche%d' % st, st), kaefig=(.05, .15, .6)[st])
    M.fertig(b=2 * BS, t=YA - YT, h=SP + 2.7, gleich=False, dehnbar={'b': [.7, 1.5], 't': [.7, 1.5], 'h': [.7, 1.35]}, vorn='-y', hinweis='Turm bei -y (Westen), Chor bei +y: nord = Kompassrichtung der Längsachse zum Chor hin')


if __name__ == '__main__':
    a = argumente()
    main(a[0], a[1])
