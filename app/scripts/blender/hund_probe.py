# Hunde, schnelle Ansicht der reinen Körperform (ohne Fell): Silhouette und Ton von der Seite, von vorn und schräg
# Aufruf: blender -b --factory-startup -P hund_probe.py -- <Ordner> <Rasse,...> [Voxel in mm]
import os, sys, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from hund_netz import koerper, neu, szene, bild
from hund_form import Hund

arg = sys.argv[sys.argv.index('--') + 1:]; out, ids = arg[0], arg[1].split(','); vox = float(arg[2]) / 1000 if len(arg) > 2 else .004
os.makedirs(out, exist_ok=True)
for id in ids:
    t = time.time(); szene(); h = Hund(id); o = koerper(h, vox * (h.H / .6) ** .5); H = h.H; print('NETZ', id, len(o.data.vertices), 'Ecken', round(time.time() - t, 1), 's')
    for name, von, zu, sil in (('sil', (4, H * .62, 0), (0, H * .62, 0), True), ('seite', (4, H * .62, 0), (0, H * .62, 0), False), ('schraeg', (2.2, H * 1.2, 3.2), (0, H * .62, 0), False), ('vorn', (0, H * .8, 4), (0, H * .65, 0), False)):
        bild(os.path.join(out, f'{id}-{name}.png'), von, zu, H * (2.3 if id != 'dackel' else 3.4), sil, (700, 560))
    bild(os.path.join(out, f'{id}-kopf.png'), h.kopf(.8, .1, 1.0) , h.kopf(0, 0, h.r['kopf']['L'] * .5), h.r['kopf']['L'] * 1.7, False, (700, 560))
print('FERTIG')
