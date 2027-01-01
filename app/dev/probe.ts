// Probe für die Werkstatt: ein kleines Haus mit Kuppel und Turm, zeigt alle Bausteine
import { beam, box, cyl, gable, hip, lathe, place, rgb, type Kit } from '../src/welt/worldmesh';
export const scenes = {
  haus: (k: Kit) => { const P = place(0, 0, 0, 90); box(k.plaster, P, -6, 6, 0, 5, -4, 4, [.85, .82, .74], { top: false }); gable(k.roof, P, -6, 6, -4, 4, 5, 3, .5, rgb('#a5613f')); box(k.stone, P, 7, 10, 0, 9, -1.5, 1.5, [1, 1, 1]); hip(k.roof, P, 7, 10, -1.5, 1.5, 9, 3, .3, rgb('#4a4f57'), .4);
    box(k.brick, P, -12, -8, 0, 4, -2, 2, [1, 1, 1]); lathe(k.metal, P, -10, 0, [[2.2, 4], [2.1, 5], [1.5, 6], [.7, 6.6], [0, 6.8]], 20, rgb('#b08d57')); cyl(k.concrete, P, 13, 0, 0, 6, .5, .4, 12, [.8, .8, .8]); beam(k.metal, [13, 6, 0], [7, 12, 0], .12, .12, [.7, .7, .72]); box(k.glass, P, -3, 3, 1, 3.5, 4.02, 4.06, [.9, .9, .9]); box(k.trim, P, -.6, .6, 0, 2.2, -4.08, -4.02, rgb('#6e2f2a')); },
};
