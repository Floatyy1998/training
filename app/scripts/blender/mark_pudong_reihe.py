# Die Hochhäuser von Lujiazui (Pudong, Shanghai) rund um die vier großen Türme, wie man sie vom Bund über den Fluss sieht: ein einziges leichtes Modell für die Ferne (ab 600 m).
# Umrisse aus der Karte (OpenStreetMap, ODbL). Woher die Höhe stammt, steht hinter jedem Haus; „geschätzt (Foto)“ darf jederzeit durch einen genauen Wert ersetzt werden. Farben und Abschlüsse nach Fotos vom Bund. Keine Schriften, keine Firmenzeichen.
# Dazu das Kongresshaus mit den beiden Glaskugeln am Ufer. Eigene Achsen: Nord nach +y, z oben, Meter
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_pudong import GLAS, METALL, UNTEN, _kugel  # noqa: E402
from mark_teile_asien import Gestellt, MalA, arbeite, kanten, quaderz, rahmen, welt  # noqa: E402

MITTE = (31.2385, 121.5)
# Höhe, Haut, Abschluss, Umriss gegen den Uhrzeigersinn
HAEUSER = [
    (98., 'wohn', 'flach', [(-262.1, -443.7), (-265.5, -450.7), (-253.2, -468.6), (-249.4, -470.3), (-243.6, -467.1), (-245.6, -464.3), (-233.1, -455.5), (-237.1, -449.9), (-239.5, -451.6), (-247.7, -440.0), (-253.8, -444.3)]),  # 12966760; Höhe geschätzt (Foto)
    (230., 'steinhell', 'flach', [(16.9, 328.1), (72.1, 373.4), (50.5, 399.4), (45.2, 395.1), (41.6, 399.3), (-2.2, 363.2), (1.4, 358.8), (-4.5, 353.9)]),  # Bank of Shanghai Headquarters; Höhe geschätzt (Foto)
    (269., 'graublau', 'flach', [(213.1, 481.6), (218.2, 490.1), (216.8, 499.9), (209.5, 506.6), (199.9, 507.3), (189.7, 498.1), (189.4, 488.8), (194.8, 481.1), (203.7, 478.2)]),  # One Lujiazui; Höhe geschätzt (Foto)
    (212., 'silber', 'flach', [(389.8, 236.8), (382.3, 231.8), (372.8, 216.6), (371.9, 205.1), (378.6, 191.2), (377.7, 181.7), (386.6, 163.9), (410.4, 176.8), (420.8, 193.7), (425.8, 219.5), (424.5, 235.6), (419.7, 249.9), (412.7, 259.9), (392.4, 244.4)]),  # 世界金融大厦; Höhe geschätzt (Foto)
    (126., 'gruen', 'flach', [(454.4, 351.9), (413.0, 415.5), (388.3, 399.6), (400.5, 380.8), (386.8, 371.9), (416.4, 326.4), (410.5, 322.7), (420.8, 306.8), (424.2, 309.0), (419.9, 315.6), (422.4, 317.2), (424.4, 314.1), (452.6, 332.3), (451.3, 334.3), (454.0, 337.5), (454.8, 346.1), (452.1, 350.4)]),  # 华夏银行大厦; Höhe geschätzt (Foto)
    (136., 'blau', 'flach', [(313.9, 561.7), (312.4, 584.6), (306.8, 597.1), (297.6, 605.5), (283.8, 611.5), (282.3, 600.1), (285.1, 595.8), (262.2, 582.9), (260.1, 565.5), (262.6, 548.7), (272.6, 531.9), (292.7, 537.0), (308.6, 551.5)]),  # Zhongrong Jasper Tower; Höhe geschätzt (Foto)
    (46., 'wohn', 'flach', [(-384.6, 3.6), (-386.2, 91.5), (-423.0, 117.2), (-563.1, 47.0), (-553.9, 30.1), (-557.0, 25.0), (-575.7, 32.5), (-601.5, 28.2), (-614.0, 20.5), (-619.4, 12.7), (-620.4, 3.7), (-618.1, -5.2), (-613.7, -5.3), (-611.4, -14.8), (-604.6, -26.3), (-606.9, -27.8), (-582.4, -77.1), (-430.9, -0.9)]),  # Super Brand Mall; Höhe geschätzt (Foto)
    (150., 'silber', 'flach', [(763.2, 306.7), (758.7, 321.5), (687.5, 298.0), (695.1, 278.7), (692.8, 277.9), (702.4, 250.7), (725.1, 266.7), (754.6, 272.6), (754.0, 274.6), (773.6, 280.7), (777.0, 286.4), (773.1, 298.7), (763.9, 302.3), (756.7, 300.4), (755.5, 304.2)]),  # 世纪金融大厦; Höhe geschätzt (Foto)
    (210., 'blau', 'flach', [(542.4, -224.3), (501.8, -210.4), (488.3, -250.9), (529.2, -264.4)]),  # Shanghai 21st Century Central Building; Höhe laut Karte
    (208., 'gruen', 'schraeg', [(-131.3, -246.1), (-124.8, -293.5), (-74.6, -286.6), (-81.1, -239.3)]),  # Taiping Financial Mansion; Höhe geschätzt (Foto)
    (180., 'graublau', 'flach', [(482.0, 37.0), (465.6, 30.8), (457.5, 16.4), (454.2, -20.5), (458.3, -38.0), (473.9, -47.4), (491.3, -41.1), (500.4, -25.6), (503.9, 12.9), (496.4, 30.4)]),  # Minsheng Bank; Höhe geschätzt (Foto)
    (168., 'graublau', 'flach', [(382.2, 423.7), (409.5, 441.3), (392.1, 473.2), (340.0, 484.9), (330.8, 443.3), (365.3, 435.7), (367.5, 445.7)]),  # CMBC Tower; Höhe geschätzt (Foto)
    (180., 'silber', 'flach', [(99.5, 406.6), (134.2, 434.1), (106.2, 469.2), (71.5, 441.7)]),  # Gold Mansion; Höhe aus 45 Geschossen gerechnet
    (90., 'gruen', 'flach', [(-136.7, 635.5), (-104.8, 595.6), (-66.4, 626.0), (-98.3, 666.0)]),  # DBS Building; Höhe laut Karte
    (250., 'ifc', 'schraeg', [(-286.0, -14.6), (-279.7, 1.9), (-280.2, 20.5), (-298.3, 34.5), (-317.7, 34.0), (-325.4, 24.3), (-324.1, -8.8), (-302.5, -15.5)]),  # HSBC Building; Höhe laut Karte
    (185., 'champagner', 'flach', [(-457.9, -237.3), (-450.4, -238.0), (-451.1, -245.5), (-440.4, -246.5), (-439.7, -239.1), (-434.1, -239.6), (-433.5, -233.2), (-428.3, -233.7), (-425.5, -205.1), (-431.1, -204.5), (-430.5, -198.3), (-436.0, -197.8), (-435.4, -191.0), (-443.9, -190.1), (-444.6, -196.6), (-454.4, -196.4), (-461.3, -190.1), (-469.0, -199.0), (-474.4, -214.7), (-473.4, -231.3), (-468.0, -242.5)]),  # Aurora Plaza; Höhe laut Karte
    (230., 'graublau', 'flach', [(163.1, 660.2), (160.9, 653.8), (182.3, 615.3), (187.3, 612.3), (212.6, 627.5), (214.4, 633.2), (192.4, 671.0), (186.0, 673.6)]),  # China Merchants Bank Mansion; Höhe laut Karte
    (230., 'silber', 'schraeg', [(-107.1, 312.9), (-96.7, 302.2), (-84.8, 302.8), (-36.2, 251.1), (-11.9, 296.0), (-64.5, 366.0), (-89.5, 338.1), (-104.4, 331.2), (-108.6, 322.4)]),  # 交银金融大厦; Höhe geschätzt (Foto)
    (164., 'graublau', 'flach', [(623.6, -135.1), (633.3, -112.5), (631.5, -105.9), (564.3, -79.9), (553.5, -108.0)]),  # Pudong International Information Port; Höhe aus 41 Geschossen gerechnet
    (186., 'steinhell', 'spitze', [(407.5, 124.0), (425.8, 90.1), (466.2, 111.7), (447.9, 145.6)]),  # China Merchants Tower; Höhe geschätzt (Foto)
    (165., 'silber', 'flach', [(488.2, 253.3), (495.9, 257.3), (493.5, 261.9), (496.5, 263.5), (495.1, 266.2), (500.4, 268.9), (490.7, 287.6), (486.4, 285.3), (484.9, 288.2), (481.7, 286.5), (475.3, 298.9), (437.5, 279.4), (440.7, 273.2), (435.4, 270.5), (455.1, 232.7), (489.7, 250.6)]),  # Shanghai International Tower; Höhe geschätzt (Foto)
    (151., 'graublau', 'flach', [(607.0, 301.7), (602.5, 322.8), (597.1, 329.4), (585.2, 368.8), (552.1, 356.5), (568.7, 319.6), (572.2, 300.3), (578.3, 292.9), (589.4, 292.3), (599.5, 295.7)]),  # 金穗大厦; Höhe geschätzt (Foto)
    (17., 'stein', 'flach', [(-522.0, 183.4), (-524.9, 188.7), (-535.5, 182.5), (-531.5, 174.3), (-543.7, 173.2), (-558.8, 165.4), (-562.0, 159.2), (-565.9, 157.4), (-572.4, 168.9), (-593.0, 159.2), (-565.7, 107.7), (-556.7, 112.2), (-551.9, 126.8), (-557.2, 141.4), (-553.6, 143.0), (-547.2, 141.6), (-529.5, 150.7), (-527.2, 156.1), (-523.0, 158.2), (-515.6, 149.6), (-502.5, 145.9), (-495.6, 152.0), (-514.2, 187.8)]),  # Shanghai Pudong Customs; Höhe geschätzt (Foto)
    (84., 'silber', 'flach', [(-197.6, 589.9), (-155.8, 538.1), (-121.3, 565.8), (-163.0, 617.6)]),  # Foxconn Building; Höhe aus 21 Geschossen gerechnet
    (216., 'ifc', 'flach', [(386.9, 606.5), (433.3, 614.9), (423.8, 666.9), (377.4, 658.5)]),  # Riviera TwinStar Square 1; Höhe laut Karte
    (216., 'ifc', 'flach', [(470.8, 675.3), (482.0, 624.3), (529.2, 634.5), (518.0, 685.6)]),  # Riviera TwinStar Square 2; Höhe laut Karte
    (135., 'blau', 'flach', [(511.6, -100.0), (533.6, -105.8), (542.4, -79.7), (520.7, -45.2), (489.2, -64.8)]),  # Standard Chartered Bank Building; Höhe geschätzt (Foto)
    (98., 'steinrosa', 'mansarde', [(-527.7, -67.3), (-573.8, -90.3), (-557.2, -123.2), (-511.2, -100.2)]),  # 香格里拉酒店; Höhe geschätzt (Foto)
    (172., 'graublau', 'flach', [(-409.6, -23.6), (-427.9, -25.8), (-410.1, -51.7), (-402.3, -51.0), (-402.9, -78.7), (-386.6, -70.1), (-388.2, -31.8), (-403.1, -32.7)]),  # Shangri-La; Höhe aus 43 Geschossen gerechnet
    (200., 'gruen', 'flach', [(-62.8, -341.1), (-122.5, -348.1), (-116.0, -402.7), (-56.3, -395.7)]),  # Oriental Financial Centre; Höhe laut Karte
    (260., 'ifc', 'schraeg', [(-227.5, 47.8), (-206.0, 36.9), (-191.1, 42.2), (-179.1, 71.1), (-198.3, 88.9), (-214.8, 95.9), (-225.8, 89.4), (-235.3, 71.5), (-239.1, 57.6)]),  # Two International Finance Center; Höhe laut Karte
    (198., 'gruen', 'flach', [(-217.0, -242.4), (-211.0, -255.7), (-225.1, -265.2), (-232.1, -255.8), (-241.4, -263.4), (-214.0, -302.2), (-202.0, -293.4), (-203.9, -290.8), (-194.6, -284.4), (-193.3, -286.7), (-182.5, -278.5), (-205.0, -235.2)]),  # BEA Financial Tower; Höhe laut Karte
    (172., 'gruen', 'flach', [(-430.4, -157.3), (-420.2, -168.4), (-416.9, -178.6), (-412.5, -182.4), (-401.6, -181.4), (-398.0, -176.3), (-388.5, -170.7), (-377.7, -169.9), (-375.2, -164.7), (-379.7, -159.0), (-387.8, -155.5), (-392.6, -127.0), (-399.0, -114.5), (-404.7, -112.0), (-424.1, -116.5), (-435.8, -122.4), (-437.1, -134.3)]),  # Mirae Asset Tower; Höhe geschätzt (Foto)
    (238., 'silber', 'flach', [(639.6, 499.1), (590.2, 487.9), (599.4, 447.4), (648.8, 458.6)]),  # 国寿中心大厦; Höhe laut Karte
    (256., 'graublau', 'flach', [(493.6, 494.7), (505.1, 445.5), (557.7, 457.7), (546.2, 506.9)]),  # 工银大厦; Höhe laut Karte
    (128., 'steinhell', 'kuppel', [(-237.9, 254.2), (-113.8, 387.5), (-156.6, 428.3), (-185.0, 398.7), (-177.1, 391.2), (-199.6, 358.3), (-214.5, 343.9), (-246.9, 321.2), (-254.6, 328.1), (-284.0, 296.1)]),  # China Ping'an Finance Building; Höhe geschätzt (Foto)
    (168., 'graublau', 'flach', [(-394.4, -331.4), (-308.7, -254.1), (-352.4, -208.0), (-438.5, -282.8)]),  # Citigroup Tower; Höhe aus 42 Geschossen gerechnet
    (95., 'raster', 'flach', [(-632.5, 104.7), (-597.7, 121.7), (-613.3, 153.5), (-648.1, 136.5)]),  # 520990204; Höhe geschätzt (Foto)
    (118., 'steinrosa', 'trommel', [(-557.2, 141.4), (-553.6, 143.0), (-547.2, 141.6), (-529.5, 150.7), (-527.2, 156.1), (-523.0, 158.2), (-531.5, 174.3), (-543.7, 173.2), (-558.8, 165.4), (-562.0, 159.2), (-565.9, 157.4)]),  # 520990205; Höhe aus 30 Geschossen gerechnet
    (76., 'silber', 'flach', [(-565.1, 372.6), (-562.4, 346.7), (-527.2, 350.3), (-527.7, 354.4), (-519.6, 355.2), (-522.3, 380.6), (-553.7, 377.4), (-553.3, 373.8)]),  # 803305610; Höhe geschätzt (Foto)
    (112., 'wohn', 'flach', [(-80.0, -549.4), (-77.9, -542.5), (-81.2, -528.6), (-86.2, -523.4), (-99.9, -519.3), (-112.0, -524.0), (-118.9, -534.9), (-119.6, -541.4), (-114.8, -553.4), (-103.9, -560.3), (-90.4, -559.2)]),  # 961322837; Höhe geschätzt (Foto)
    (136., 'wohn', 'flach', [(-111.4, -477.0), (-111.6, -484.2), (-122.5, -483.9), (-125.6, -495.6), (-93.0, -496.3), (-63.0, -511.8), (-61.1, -499.8), (-71.3, -494.8), (-68.2, -488.7), (-77.8, -483.9), (-80.8, -489.8), (-90.6, -484.9), (-101.7, -484.6), (-101.5, -477.3)]),  # 上海中粮海景壹号酒店公寓; Höhe geschätzt (Foto)
    (153., 'wohn', 'flach', [(-60.7, -547.0), (-47.5, -566.1), (-49.5, -586.0), (-38.9, -587.0), (-38.5, -583.1), (-36.6, -583.3), (-34.8, -565.3), (-31.4, -565.7), (-46.0, -544.7), (-47.8, -546.0), (-52.4, -539.4)]),  # 961322842; Höhe geschätzt (Foto)
    (126., 'wohn', 'flach', [(-170.4, -516.9), (-163.8, -541.6), (-149.4, -568.5), (-138.8, -564.2), (-145.0, -548.9), (-136.5, -545.5), (-140.2, -536.1), (-149.1, -539.7), (-160.0, -512.7)]),  # 961322843; Höhe geschätzt (Foto)
    (153., 'wohn', 'flach', [(-53.7, -654.5), (-48.6, -648.2), (-46.9, -649.7), (-30.7, -629.9), (-34.1, -630.0), (-34.5, -612.0), (-36.3, -612.0), (-36.4, -608.1), (-47.1, -608.3), (-46.7, -628.3), (-61.4, -646.2)]),  # 961322844; Höhe geschätzt (Foto)
    (96., 'wohn', 'flach', [(-231.8, -381.7), (-241.5, -387.3), (-243.2, -395.5), (-228.5, -419.0), (-222.3, -422.9), (-209.8, -414.8), (-212.0, -406.2), (-206.6, -402.9), (-209.7, -397.8), (-206.7, -396.0), (-211.3, -388.7), (-213.9, -390.3), (-217.3, -384.9), (-222.7, -388.2)]),  # 964405391; Höhe geschätzt (Foto)
    (96., 'wohn', 'flach', [(-272.4, -327.0), (-281.3, -333.8), (-281.8, -342.1), (-264.1, -363.5), (-257.5, -366.5), (-246.2, -356.8), (-249.5, -348.6), (-244.6, -344.6), (-248.3, -340.0), (-245.7, -337.8), (-251.1, -331.2), (-253.5, -333.1), (-257.6, -328.2), (-262.5, -332.2)]),  # 964405392; Höhe geschätzt (Foto)
    (96., 'wohn', 'flach', [(-214.8, -467.3), (-198.5, -483.2), (-172.6, -456.9), (-171.5, -444.4), (-182.1, -434.0)]),  # 964405396; Höhe geschätzt (Foto)
    (100., 'blau', 'flach', [(-606.6, 484.2), (-604.8, 462.0), (-582.5, 463.8), (-583.1, 471.6), (-574.0, 472.3), (-575.7, 493.4), (-602.8, 491.2), (-602.2, 484.5)]),  # 港务大厦-北楼; Höhe geschätzt (Foto)
    (88., 'graublau', 'flach', [(-266.4, 604.0), (-280.8, 611.0), (-290.9, 608.0), (-298.2, 602.0), (-301.4, 595.0), (-301.3, 586.6), (-293.9, 572.7), (-287.7, 577.7), (-268.0, 553.3), (-242.0, 574.6)]),  # 中国金融信息中心; Höhe geschätzt (Foto)
    (58., 'graublau', 'flach', [(-200.6, 272.1), (-204.0, 264.8), (-208.3, 266.6), (-216.9, 257.1), (-167.5, 234.7), (-159.0, 253.4)]),  # 965004762; Höhe geschätzt (Foto)
    (226., 'blau', 'flach', [(-98.0, 457.5), (-68.8, 420.4), (-42.8, 440.7), (-72.0, 477.8)]),  # 965004773; Höhe geschätzt (Foto)
    (188., 'silber', 'trommel', [(383.8, 295.0), (389.9, 298.9), (370.1, 329.8), (346.2, 314.6), (336.9, 329.0), (309.2, 311.4), (343.4, 257.9), (389.0, 286.8)]),  # Huaneng Union Tower; Höhe geschätzt (Foto)
    (203., 'silber', 'flach', [(257.8, 417.6), (259.8, 414.3), (255.9, 411.7), (258.9, 407.0), (253.9, 403.8), (265.2, 386.5), (269.7, 389.4), (272.3, 385.6), (267.4, 382.4), (283.9, 357.1), (293.3, 363.2), (297.1, 357.5), (325.1, 375.6), (314.2, 392.4), (319.0, 395.5), (314.6, 402.3), (319.2, 405.1), (301.2, 432.8), (305.0, 435.2), (292.9, 453.8), (264.9, 435.7), (271.1, 426.2)]),  # HSBC Tower; Höhe geschätzt (Foto)
    (122., 'gruen', 'spitze', [(-65.2, 694.1), (-52.6, 673.3), (-55.0, 671.2), (-19.8, 616.7), (-10.7, 628.1), (4.1, 639.3), (17.5, 643.7), (12.8, 652.0), (17.8, 655.7), (-3.7, 689.8), (-1.0, 691.8), (-9.2, 699.4), (-23.8, 722.2)]),  # Shanghai Grand Kempinski Hotel; Höhe geschätzt (Foto)
]


STEIN = ('steinhell', 'steinrosa', 'wohn', 'raster')


def _klein(P, k):
    x, y = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)
    return [(x + (a - x) * k, y + (b - y) * k) for a, b in P]


def _wand(N, P, z0, z1, mat, Q=None):
    """Haut um den Umriss (oben Q, sonst senkrecht); z1 darf eine Liste je Ecke sein"""
    Q = Q or P
    b, s = N.mal.mats[mat]['breite'], 0.
    h = z1 if isinstance(z1, list) else [z1] * len(P)
    for i in range(len(P)):
        j = (i + 1) % len(P)
        L = math.dist(P[i], P[j])
        e = 3. if mat in STEIN else 1.5  # eine Fensterachse; jede Wand beginnt an anderer Stelle der Kachel, damit sich nichts wiederholt
        w, a = max(1, round(L / e)) * e / b, i * 5 * e / b
        N.flaeche([(*P[i], z0), (*P[j], z0), (*Q[j], h[j]), (*Q[i], h[i])], mat, uv=[(a, z0 / b), (a + w, z0 / b), (a + w, h[j] / b), (a, h[i] / b)])


def _deckel(N, P, z, mat='dach'):
    N.flaeche([(*p, z[i] if isinstance(z, list) else z) for i, p in enumerate(P)], mat)


def haus(N, h, haut, oben, P, st):
    x, y = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)
    r = min(math.dist((x, y), p) for p in P)
    if oben == 'schraeg':  # Dachkante steigt quer über den Grundriss
        d = [(p[0] - x) * .6 - (p[1] - y) * .8 for p in P]
        m = max(map(abs, d)) or 1.
        z = [h - 9. + 9. * e / m for e in d]
        _wand(N, P, UNTEN, z, haut)
        _deckel(N, P, z)
        return
    kopf = {'mansarde': 12., 'kuppel': 0., 'spitze': 0., 'trommel': 14.}.get(oben, 9. if h > 120 else 5.)
    if h > 160 and st < 2 and haut not in STEIN and int(h) % 3 == 0:
        zf = round(h * .16) * 4.  # Technikgeschoss, nur bei einzelnen Türmen
        _wand(N, P, UNTEN, zf, haut)
        _wand(N, P, zf, zf + 4., 'fuge')
        _wand(N, P, zf + 4., h - kopf, haut)
    else:
        _wand(N, P, UNTEN, h - kopf, haut)
    if oben == 'mansarde':
        Q = _klein(P, .80)
        _wand(N, P, h - kopf, h, 'ziegelrot', Q)
        _deckel(N, Q, h)
        return
    _deckel(N, P, h - kopf)
    if oben == 'trommel':  # runder Aufsatz mit ausladendem Dachkranz
        n = (24, 16, 10)[st]
        N.dreh([(r * .72, h - kopf), (r * .72, h - 6.), (r * 1.02, h - 3.4), (r * 1.02, h - 2.2), (r * .5, h), (0., h + 2.)], haut if haut in STEIN else 'metall', n=n, mitte=(x, y), zu=False)
        N.dreh([(.6, h + 1.), (.2, h + 24.)], 'metall', n=5, mitte=(x, y), zu=False)
    elif oben == 'kuppel':
        pass
    elif oben == 'spitze':
        for k, (f, d) in enumerate(((.78, 8.), (.52, 8.), (.28, 7.))):
            Q = _klein(P, f)
            _wand(N, Q, h + 8. * k, h + 8. * k + d, haut)
            _deckel(N, Q, h + 8. * k + d)
        N.dreh([(1.4, h + 22.), (.25, h + 46.)], 'metall', n=6, mitte=(x, y), zu=False)
    else:
        Q = _klein(P, .84)
        _wand(N, Q, h - kopf, h, 'fuge' if int(h) % 4 == 2 else haut)
        _deckel(N, Q, h)
        if st < 2:
            for a, b in kanten(P):  # heller Dachrand
                F, L = rahmen(a, b)
                quaderz(N, F, -L / 2, L / 2, -.8, .25, h - kopf - .4, h - kopf + 1.2, 'metall', 'u')


def pingan(N, st):
    """Sandsteinturm neben dem Fernsehturm: abgestufter Kopf mit Säulenkranz und blauer Kuppel"""
    P = [(-246., 296.), (-196., 268.), (-148., 322.), (-190., 356.)]
    x, y = -194., 312.
    _wand(N, _klein(P, 1.25), UNTEN, 36., 'steinhell')
    _deckel(N, _klein(P, 1.25), 36.)
    for f, a, b in ((1., 36., 108.), (.84, 108., 128.), (.66, 128., 142.)):
        Q = _klein(P, f)
        _wand(N, Q, a, b, 'steinhell')
        _deckel(N, Q, b)
        if st < 2:
            for p, q in kanten(Q):
                F, L = rahmen(p, q)
                quaderz(N, F, -L / 2 - .6, L / 2 + .6, -.5, 1., b - 2.4, b + .8, 'stein')
    n = (28, 18, 10)[st]
    N.dreh([(15., 142.), (15., 151.), (16.4, 151.6), (16.4, 153.)], 'stein', n=n, mitte=(x, y), zu=False)
    N.dreh([(15.4, 153.)] + [(15.2 * math.cos(math.radians(a)), 153. + 15. * math.sin(math.radians(a))) for a in (15, 32, 50, 68, 84)] + [(1.4, 170.), (.3, 178.)], 'kuppel', n=n, mitte=(x, y), zu=False)


def kongress(N, st):
    """Kongresshaus am Ufer: langer heller Bau mit Säulenreihe, an beiden Enden eine große Glaskugel"""
    P = [(-624.9, 153.6), (-650., 197.), (-770., 128.), (-743.4, 83.8)]
    _wand(N, P, UNTEN, 34., 'saal')
    _deckel(N, P, 34.)
    if st < 2:
        for i in (1, 3):
            F, L = rahmen(P[i], P[(i + 1) % 4])
            quaderz(N, F, -L / 2 - 1., L / 2 + 1., -.6, 1.6, 31., 34.8, 'stein', 'h')
            m = 17
            for k in range(m + 1):
                u = -L / 2 + L * k / m
                quaderz(N, F, u - .8, u + .8, 0., 1.3, 3., 31., 'stein', 'hou')
    for (x, y), r in (((-766., 88.), 21.), ((-664., 243.), 25.)):
        N.dreh([(r * 1.05, UNTEN), (r * 1.05, 8.), (r * .9, 8.6), (0., 8.7)], 'stein', n=(32, 20, 12)[st], mitte=(x, y), zu=False)
        _kugel(Gestellt(N, x, y, 0.), r, 8. + r * .86, 8.4, 8. + r * 1.859, 'kugel', (32, 20, 12)[st], (12, 8, 5)[st])


def _reihe(M, st):
    N = M.netz('reihe%d' % st)
    for h, haut, oben, P in HAEUSER:
        if oben == 'kuppel':
            pingan(N, st)
        else:
            haus(N, h, haut, oben, P, st)
    kongress(N, st)
    return N


def himmel(k, c):
    """Was die Glastürme spiegeln: unten Ufer und Nachbarhäuser (dunkel), nach oben immer mehr heller Himmel; dazu weiche Wolkenfelder und senkrechte Bahnen vom Nachbarturm"""
    y = k.plus(k.y, k.mal(k.plus(k.rauschen(.012, 2, versatz=4.3), -.5), 60.))
    c = k.farbmal(c, k.mix(k.spanne(y, 0., 70., weich=True), (.40, .44, .47), (.82, .85, .87)))
    c = k.mix(k.spanne(y, 60., 260., 0., .62), c, (.50, .62, .72))
    c = k.mix(k.spanne(k.rauschen(.016, 3, versatz=8.1, sy=1.7), .50, .66, 0., .34, weich=True), c, (.66, .72, .76))
    return k.farbmal(c, k.mix(k.spanne(k.rauschen(.030, 2, versatz=2.7, sy=.10), .50, .62, weich=True), (1., 1., 1.), (.70, .74, .78)))


def sockel(k, c):
    """Unten dunkler: Vordächer, Bäume und Schatten der Nachbarn"""
    return k.farbmal(c, k.mix(k.spanne(k.y, 2., 34., weich=True), (.62, .62, .62), (1., 1., 1.)))


def kamm(mehr=3.):
    """Baugrund: die Umrisse aller Türme, 3 m weiter, aneinandergehängt durch Wege ohne Breite. So verschwinden alle Kartenhäuser unter einem Turm, alles dazwischen bleibt stehen"""
    mitte = lambda P: (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))
    teile = []
    for h_, haut, _, P in HAEUSER + [(0, '', 0, [(x - 14., y - 14.), (x + 14., y - 14.), (x + 14., y + 14.), (x - 14., y + 14.)]) for x, y in ((-194., 312.), (-697., 140.), (-766., 88.), (-664., 243.))]:
        if (h_, haut) == (118., 'steinrosa'):  # steht auf dem Flachbau (17 m); zwei Umrisse übereinander höben sich auf
            continue
        m = mitte(P)
        teile.append([(x + (x - m[0]) / math.dist((x, y), m) * mehr, y + (y - m[1]) / math.dist((x, y), m) * mehr) for x, y in P])
    aus = []
    for P in teile:
        aus += P + [P[0]]
    return aus + [P[0] for P in teile[-2::-1]]


def reihe(lib, aus):
    M = MalA('lujiazui-reihe', lib, aus, name='Hochhäuser von Lujiazui', gross=14., atlas=(2048, 1024, 512), orm=True)
    M.winkel = 30.
    G = dict(rau=.6, dichte=.5, **GLAS, mehr=himmel)
    for n, tex, hell, f in (('ifc', 'asien_bandglas', .46, (.93, 1.01, 1.05)), ('silber', 'asien_vorhang', .40, (.95, 1.01, 1.05)), ('graublau', 'asien_vorhang', .37, (.87, 1.01, 1.13)), ('blau', 'asien_vorhang', .34, (.74, 1.01, 1.27)),
                            ('gruen', 'asien_vorhang', .32, (.80, 1.05, 1.04)), ('champagner', 'asien_vorhang', .46, (1.12, 1.02, .70))):
        M.foto(n, tex, 48., hell=hell, farbe=f, **G)
    M.foto('kugel', 'asien_taipei', 16., hell=.20, farbe=(.74, 1.08, 1.12), rau=.6, dichte=.5, **GLAS)
    S = dict(schmutz=.15, var=.05, streifen=.08, kante=0., dichte=.45, bild=True)
    M.foto('steinhell', 'asien_lochwand', 48., hell=.42, farbe=(1.07, 1.0, .90), rau=1., mehr=sockel, **S)
    M.foto('steinrosa', 'asien_lochwand', 48., hell=.35, farbe=(1.13, .99, .88), rau=1., mehr=sockel, **S)
    M.foto('wohn', 'asien_lochwand', 38.4, hell=.46, farbe=(1.03, 1.0, .95), rau=1., mehr=sockel, **S)
    M.foto('saal', 'asien_jinmao', 24., hell=.42, farbe=(1.06, 1.0, .92), rau=1., **S)
    M.foto('raster', 'asien_lochwand', 60., hell=.52, farbe=(1.0, 1.0, .98), rau=1., **S)
    M.farbton('fuge', (.040, .050, .058), rau=.4, schmutz=.1, var=.08, streifen=0., kante=0., dichte=.3)
    M.farbton('metall', (.42, .43, .44), rau=.45, **METALL)
    M.farbton('stein', (.52, .48, .41), rau=.8, **METALL)
    M.farbton('ziegelrot', (.24, .105, .070), rau=.8, **METALL)
    M.farbton('kuppel', (.075, .12, .17), rau=.4, **METALL)
    M.farbton('dach', (.18, .185, .19), rau=.9, schmutz=.3, var=.08, streifen=0., kante=0., dichte=.15)
    for st in (0, 1, 2):
        M.stufe(st, _reihe(M, st), kaefig=(.4, 1., 2.5)[st])
    w = welt(*MITTE, 0.)
    M.fertig(*MITTE, name_lokal='陆家嘴', sicht=9000, ao=.5, grund=[w(*p) for p in kamm()])


ALLE = {'reihe': reihe}
if __name__ == '__main__':
    arbeite(ALLE, argumente())
