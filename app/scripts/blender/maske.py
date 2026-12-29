# Erneuert die kleinen Farbmasken (<bausatz>_form_k.webp, Stufe 0) aus den vorhandenen großen (<bausatz>_form.webp), ohne neu zu backen.
# Aufruf: blender -b -P scripts/blender/maske.py -- <ordner> <name...|alle> [--ohne a,b] [--sichern <ordner>] [--rau <kachel_orm.webp,...>]
# Schon erneuerte Masken (verlustfrei gespeichert) bleiben, wie sie sind; ein zweiter Aufruf ändert also nichts. Neue Bausätze bekommen die richtige Maske gleich in rampe.py (maske_halb).
import os
import shutil
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rampe import lade, maske_halb, schreibe

arg = sys.argv[sys.argv.index('--') + 1:]
wahl = {}
for schalter in ('--ohne', '--sichern', '--rau'):
    if schalter in arg:
        i = arg.index(schalter)
        wahl[schalter] = arg[i + 1]
        del arg[i:i + 2]
ordner, *namen = arg
ohne = wahl.get('--ohne', '').split(',')
sicher = wahl.get('--sichern')


def verlustfrei(pfad):
    with open(pfad, 'rb') as f:
        return f.read(16)[12:16] == b'VP8L'


def klasse(b):
    return np.where(b > .75, 2, np.where(b > .25, 1, 0))


if namen == ['alle']:
    namen = sorted(f[:-len('_form_k.webp')] for f in os.listdir(ordner) if f.endswith('_form_k.webp'))
if sicher:
    os.makedirs(sicher, exist_ok=True)
neu = 0
for n in namen:
    gross, klein = os.path.join(ordner, n + '_form.webp'), os.path.join(ordner, n + '_form_k.webp')
    if n in ohne:
        print('MASKE', n, 'ausgelassen')
        continue
    if not os.path.exists(gross) or not os.path.exists(klein):
        print('MASKE', n, 'fehlt')
        continue
    if verlustfrei(klein):
        print('MASKE', n, 'schon richtig')
        continue
    stand = os.path.getmtime(gross)
    m = maske_halb(lade(gross, daten=True)[:, :, :3])
    alt = lade(klein, daten=True)
    if alt.shape[:2] != m.shape[:2]:
        print('MASKE', n, 'andere Größe', alt.shape[:2], m.shape[:2])
        continue
    probe = os.path.join(ordner, n + '_form_k.neu.webp')
    schreibe(probe, m, 100)
    if not verlustfrei(probe) or os.path.getmtime(gross) != stand:
        os.remove(probe)
        print('MASKE', n, 'nicht ersetzt: Speichern fehlgeschlagen oder Bausatz gerade neu eingebaut')
        continue
    vor, falsch = os.path.getsize(klein), 100 * (klasse(alt[:, :, 2]) != klasse(m[:, :, 2])).mean()
    if sicher:
        shutil.copy2(klein, os.path.join(sicher, n + '_form_k.webp'))
    os.replace(probe, klein)
    neu += 1
    print('MASKE', n, 'erneuert: %d KB -> %d KB, %.1f %% der Punkte waren falsch' % (vor // 1024, os.path.getsize(klein) // 1024, falsch))
print('MASKE erneuert insgesamt:', neu)

for f in filter(None, wahl.get('--rau', '').split(',')):   # Rauheit einer Kachel messen (Grünkanal): unter etwa .3 spiegelt ein Dach wie nasser Lack
    g = lade(os.path.join(ordner, f), daten=True)[:, :, 1]
    print('RAU', f, 'kleinster %.2f, 1 %% unter %.2f, Mitte %.2f, Anteil unter .3: %.1f %%' % (g.min(), np.percentile(g, 1), np.median(g), 100 * (g < .3).mean()))
