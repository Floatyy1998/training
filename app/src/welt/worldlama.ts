// Lamas von Machu Picchu: In echt weiden dort rund zwei Dutzend zahme Tiere auf den Terrassen neben dem Weg. Die Weideregeln der Welt lassen sie weg, weil die Ruinen in der Karte als Häuser zählen
// und die Terrassen ein eigenes Modell sind (machu-picchu-hang): das Gelände darunter liegt tiefer. Darum feste Plätze, auf den Terrassen mit der Höhe der Grasstufe.
// Lagen und Höhen aus scripts/blender/mark_machupicchu.py (obere). Reine Rechnung ohne three.
import type { Zustand } from './tiere/tierleib';

/** Breite, Länge, Höhe des Bodens über dem Meer (0: das Gelände der Welt), Blickrichtung, was das Tier tut */
export const LAMAPLAETZE: readonly [number, number, number, number, Zustand][] = [
  [-13.1654854, -72.5434742, 2429.86, .1, 'Grasen'], [-13.1654264, -72.5435358, 2431.96, 2.6, 'Umsehen'], [-13.1653799, -72.5434822, 2429.86, -.3, 'Grasen'], [-13.1652, -72.54338, 0, 1.4, 'Grasen'], [-13.1651344, -72.5436694, 2427.76, -.3, 'Stehen'],
  [-13.1648219, -72.5435716, 0, .6, 'Grasen'], [-13.1648655, -72.5436605, 0, -1.2, 'Umsehen'], [-13.1648179, -72.5437354, 0, 2.4, 'Liegen'], [-13.1649648, -72.5438242, 2425.66, -1.7, 'Grasen'], [-13.1648982, -72.5439292, 2425.66, 1.3, 'Liegen'],
  [-13.1646688, -72.5439374, 0, -.9, 'Grasen'], [-13.1647031, -72.5440118, 0, 1.9, 'Grasen'], [-13.1647632, -72.5441817, 2425.66, .4, 'Stehen'], [-13.164568, -72.5442162, 0, -2.2, 'Grasen'], [-13.1646925, -72.5444164, 2427.76, -1.3, 'Umsehen'],
];
export const beiMachuPicchu = (lat: number, lon: number) => lat > -13.2 && lat < -13.12 && lon > -72.58 && lon < -72.49;
export type Fest = { x: number; z: number; /** Meter über dem Meer, 0: Gelände */ nn: number; yaw: number; tun: Zustand; seed: number };
/** Die festen Tiere in Weltmetern, je nächster Station der Strecke (höchstens 60 m entfernt). Leer außerhalb von Machu Picchu */
export function festeLamas(lat0: number, lon0: number, stationen: readonly { x: number; z: number }[]): Map<number, Fest[]> {
  const aus = new Map<number, Fest[]>(); if (!beiMachuPicchu(lat0, lon0)) return aus;
  const kx = 111320 * Math.cos(lat0 * Math.PI / 180), kz = 110540; // wie frameOf in worldgeo.ts
  LAMAPLAETZE.forEach(([lat, lon, nn, yaw, tun], k) => { const x = (lon - lon0) * kx, z = (lat0 - lat) * kz; let i = -1, d = 60; stationen.forEach((s, q) => { const e = Math.hypot(s.x - x, s.z - z); if (e < d) { d = e; i = q; } }); if (i < 0) return; const l = aus.get(i) ?? []; l.push({ x, z, nn, yaw, tun, seed: k * 37 + 5 }); aus.set(i, l); });
  return aus;
}
