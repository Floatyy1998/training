// Reine Auswertung der Bluetooth-Pakete, ohne Browser testbar
export type Bike = { v?: number; cad?: number; w?: number };
export function indoorBike(d: DataView): Bike {
  const f = d.getUint16(0, true); let i = 2; const r: Bike = {};
  if (!(f & 1)) { r.v = d.getUint16(i, true) / 360; i += 2; }
  if (f & 2) i += 2;
  if (f & 4) { r.cad = d.getUint16(i, true) / 2; i += 2; }
  if (f & 8) i += 2;
  if (f & 16) i += 3;
  if (f & 32) i += 2;
  if (f & 64) r.w = d.getInt16(i, true);
  return r;
}

export type Tread = { v?: number; dist?: number; incline?: number; kcal?: number; time?: number };
export function treadmill(d: DataView): Tread {
  const f = d.getUint16(0, true); let i = 2; const r: Tread = {};
  // Tempo pro km belegt je nach Auslegung der Norm 1 oder 2 Byte: an der Paketlänge erkennen
  const pace = +!!(f & 32) + +!!(f & 64);
  const rest = 2 + (f & 1 ? 0 : 2) + (f & 2 ? 2 : 0) + (f & 4 ? 3 : 0) + (f & 8 ? 4 : 0) + (f & 16 ? 4 : 0)
    + (f & 128 ? 5 : 0) + (f & 256 ? 1 : 0) + (f & 512 ? 1 : 0) + (f & 1024 ? 2 : 0) + (f & 2048 ? 2 : 0) + (f & 4096 ? 4 : 0);
  const paceBytes = d.byteLength >= rest + 2 * pace ? 2 : 1;
  if (!(f & 1)) { r.v = d.getUint16(i, true) / 360; i += 2; }
  if (f & 2) i += 2;
  if (f & 4) { r.dist = d.getUint16(i, true) + (d.getUint8(i + 2) << 16); i += 3; }
  if (f & 8) { const s = d.getInt16(i, true); if (s !== 0x7FFF) r.incline = s / 10; i += 4; }
  if (f & 16) i += 4;
  i += pace * paceBytes;
  if (f & 128) { const e = d.getUint16(i, true); if (e !== 0xFFFF) r.kcal = e; i += 5; }
  if (f & 256) i += 1;
  if (f & 512) i += 1;
  if (f & 1024) r.time = d.getUint16(i, true);
  return r;
}

export type Crank = { n: number; t: number; at: number } | null;
/** Cycling Power: Watt, dazu Trittfrequenz aus dem Kurbelzähler */
export function cyclingPower(d: DataView, last: Crank, now: number): { w: number; cad?: number; crank: Crank } {
  const f = d.getUint16(0, true), w = d.getInt16(2, true); let i = 4;
  if (f & 1) i += 1;
  if (f & 4) i += 2;
  if (f & 16) i += 6;
  if (!(f & 32)) return { w, crank: last };
  const n = d.getUint16(i, true), t = d.getUint16(i + 2, true);
  if (!last) return { w, crank: { n, t, at: now } };
  const dn = (n - last.n) & 0xffff, dt = (t - last.t) & 0xffff;
  if (dn && dt) { const r = dn / dt * 1024 * 60; return { w, cad: r < 250 ? r : undefined, crank: { n, t, at: now } }; }
  return { w, cad: now - last.at > 2500 ? 0 : undefined, crank: last };
}
export const heartRate = (d: DataView) => d.getUint8(0) & 1 ? d.getUint16(1, true) : d.getUint8(1);

const i16 = (v: number) => [v & 255, v >> 8 & 255];
export const cmdPower = (w: number) => [0x05, ...i16(Math.round(w))];
/** Simulation: Wind 0, Steigung in %, Rollwiderstand 0,004, Luft 0,51 */
export const cmdGrade = (g: number) => [0x11, 0, 0, ...i16(Math.round(g * 100)), 40, 51];
// Eigener Kanal von Wahoo im Dienst für die Leistung. Jeder KICKR kennt ihn, auch die ohne FTMS. Dieselben Werte wie bei cmdGrade, nur anders verpackt
export const wahooOpen = [0x20, 0xEE, 0xFC];
export const wahooPower = (w: number) => [0x42, ...i16(Math.round(w))];
/** Simulation einschalten: Gewicht von Fahrer und Rad, Rollwiderstand 0,004, Luft 0,51. Nach festen Watt nötig, bevor wieder eine Steigung gilt */
export const wahooSim = (kg: number) => [0x43, ...i16(Math.round(kg * 100)), ...i16(40), ...i16(510)];
export const wahooCalm = [0x47, ...i16(32768)];
export const wahooGrade = (g: number) => [0x46, ...i16(Math.max(0, Math.min(65535, Math.round((g / 100 + 1) * 32768))))];
/** Tempo des Laufbands in km/h */
export const cmdSpeed = (kmh: number) => { const n = Math.round(kmh * 100); return [0x02, n & 255, n >> 8]; };
export const cmdStart = [0x07], cmdStop = [0x08, 1], cmdPause = [0x08, 2];
export const cmdIncline = (g: number) => [0x03, ...i16(Math.round(g * 10))];
