// Grafikstufen der 3D-Welt: ein Maßstab für alle Teile (Häuser, Pflanzen, Gras, Licht, Figuren, Luftbild).
// 0 Sparsam: Handys und alte Büro-Laptops. 1 Mittel: Laptops mit eingebauter Grafik. 2 Hoch: Spiele-PC. 3 Ultra: starke Grafikkarte.
export type Tier = 0 | 1 | 2 | 3;
export const TIERS = ['Sparsam', 'Mittel', 'Hoch', 'Ultra'] as const;
export type TierChoice = 'auto' | Tier;
const KEY = 'welt.grafik';

/** Was die Grafikkarte über sich sagt, z. B. "ANGLE (NVIDIA, NVIDIA GeForce RTX 5080 …)". Leer, wenn der Browser es verschweigt. */
export function gpuName(gl: WebGLRenderingContext | WebGL2RenderingContext | null): string {
  if (!gl) return '';
  try { const e = gl.getExtension('WEBGL_debug_renderer_info'); return String(e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER)) || ''; } catch { return ''; }
}

/** Handy oder Tablet? Auch das iPad, das sich als Mac ausgibt */
export const mobil = (): boolean => { if (typeof navigator === 'undefined') return false; const n = navigator; return /Android|iPhone|iPad|iPod/i.test(n.userAgent || '') || (n.maxTouchPoints > 1 && /Macintosh/.test(n.userAgent || '')); };
/** Höchste Stufe, die ein Gerät bekommt, auch von Hand gewählt. Handys und Tablets höchstens Mittel: Auf „Hoch" schließt selbst ein iPhone 17 Pro Max die Seite (Speicher, vom Nutzer am 30.12. gemeldet), Mittel läuft dort mit 50 bis 60 Bildern */
export const topTier = (mobile: boolean): Tier => mobile ? 1 : 3;

export type Device = { gpu: string; cores: number; memory: number; mobile: boolean; width: number };
export function device(gl: WebGLRenderingContext | WebGL2RenderingContext | null): Device {
  const n = navigator as Navigator & { deviceMemory?: number };
  return { gpu: gpuName(gl), cores: n.hardwareConcurrency || 4, memory: n.deviceMemory || 4, mobile: mobil(), width: Math.max(innerWidth, innerHeight) };
}

/** Schätzt die Stufe aus dem Gerät. Im Zweifel eine Stufe zu niedrig: der Regler unten hebt sie an, wenn Luft ist. */
export function guessTier(d: Device): Tier {
  const g = d.gpu.toLowerCase(), num = (re: RegExp) => { const m = g.match(re); return m ? +m[1] : 0; };
  if (/swiftshader|llvmpipe|software|basic render/.test(g)) return 0;
  if (d.mobile) { // Handys und Tablets: nur die stärksten bekommen Mittel
    const apple = num(/apple a(\d+)/), adreno = num(/adreno[^0-9]*(\d{3})/);
    return (apple >= 15 || adreno >= 730 || /apple m\d/.test(g) || /mali-g7[1-9][0-9]|immortalis/.test(g)) && d.memory >= 4 ? 1 : 0;
  }
  const rtx = num(/rtx\s*a?(\d{4})/), gtx = num(/gtx\s*(\d{3,4})/), rx = num(/rx\s*(\d{3,4})/), arc = num(/arc[^0-9]*a?(\d{3})/), m = num(/apple m(\d)/);
  if (rtx) return rtx % 1000 >= 70 || rtx >= 4060 ? 3 : 2;                  // RTX xx70 und besser, sowie 4060 aufwärts
  if (rx >= 6700 && rx < 10000 || rx >= 7600) return 3;
  if (rx >= 5500 || gtx >= 1060 && gtx < 2000 || gtx >= 1650 || gtx === 980 || gtx === 1070 || gtx === 1080) return 2;
  if (rx >= 470 || gtx >= 950 || arc >= 380) return arc >= 700 || rx >= 570 ? 2 : 1;
  if (m) return /max|ultra/.test(g) || m >= 3 ? 2 : 1;
  if (/apple gpu/.test(g)) return d.cores >= 10 ? 2 : 1;                      // Safari nennt den Chip nicht
  if (/iris.*xe|radeon.*(680m|780m|880m|890m)|arc/.test(g)) return 1;
  if (/intel|uhd|hd graphics|radeon.*(vega|graphics)|mali|adreno|powervr/.test(g)) return d.cores >= 8 && d.memory >= 8 ? 1 : 0;
  if (!g) return d.cores >= 8 && d.width > 1200 ? 1 : 0;                     // unbekannt: vorsichtig
  return d.cores >= 12 ? 2 : 1;
}

export function tierChoice(): TierChoice {
  try { const v = localStorage.getItem(KEY); return v === '0' || v === '1' || v === '2' || v === '3' ? Math.min(+v, topTier(mobil())) as Tier /* eine früher gewählte, zu hohe Stufe stürzt sonst bei jedem Öffnen wieder ab */ : 'auto'; } catch { return 'auto'; }
}
export function setTierChoice(c: TierChoice) { try { if (c === 'auto') localStorage.removeItem(KEY); else localStorage.setItem(KEY, String(c)); } catch { /* privates Fenster */ } }

/** Regelt im Betrieb nach: ruckelt es dauerhaft, eine Stufe runter; läuft es lange sehr flüssig, eine Stufe hoch (höchstens bis zur Obergrenze).
 *  Nur bei "Automatisch". `frame(ms, arbeit)` einmal je Bild aufrufen; `on` meldet die neue Stufe.
 *  arbeit: so lange rechnen Prozessor und Grafikkarte wirklich an einem Bild (ms). Browser bremsen von sich aus, etwa im Stromsparmodus oder an Bildschirmen mit 30 Hz: gleichmäßige 33 ms, obwohl das Gerät fast nichts tut.
 *  Dann bringt eine kleinere Stufe nichts, und es bleibt bei der jetzigen. */
export function governor(start: Tier, top: Tier, on: (t: Tier) => void, auto = true) {
  let tier = start, slow = 0, fast = 0, quiet = 4000, avg = 16, downs = 0, streu = 0, last = Infinity;
  /** gleichmäßiger Takt, und die Arbeit füllt ihn nicht einmal gut zur Hälfte */
  const gebremst = () => streu < Math.max(1.5, avg * .08) && last < avg * .55;
  return {
    get tier() { return tier; }, /** Der Browser bremst, nicht das Gerät */ get gebremst() { return gebremst(); },
    frame(ms: number, arbeit = Infinity) {
      if (ms > 250) return;                                                    // Tab im Hintergrund oder Ladepause zählt nicht
      streu += (Math.abs(ms - avg) - streu) * .05; avg += (ms - avg) * .05; last = Number.isFinite(last) && Number.isFinite(arbeit) ? last + (arbeit - last) * .05 : arbeit; if (!auto) return;
      if (quiet > 0) { quiet -= ms; return; }                                  // nach jedem Wechsel erst zur Ruhe kommen lassen
      slow = avg > 24 && !gebremst() ? slow + ms : Math.max(0, slow - ms * 2); fast = avg < 11 ? fast + ms : 0;
      if (slow > 3000 && tier > 0) { tier = (tier - 1) as Tier; downs++; slow = fast = 0; quiet = 5000; on(tier); }
      else if (fast > 20000 && tier < top && downs < 2) { tier = (tier + 1) as Tier; slow = fast = 0; quiet = 8000; on(tier); } // nach zwei Abstufungen nicht mehr hochpendeln
    },
  };
}

/** Wie lange die Grafikkarte an einem Bild rechnet: Marke hinter die Befehle setzen und nachsehen, wann sie durch ist. Auf etwa 3 ms genau und eher zu hoch. `miss` nach dem Zeichnen rufen, gemessen wird nur ab und zu */
export function grafikzeit(gl: WebGL2RenderingContext) {
  let ms = Infinity, offen = false, nr = 0;
  return { get ms() { return ms; }, miss() {
    if (offen || nr++ % 10) return; const marke = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0), ab = performance.now(); if (!marke) return; gl.flush(); offen = true;
    const sieh = () => { const d = performance.now() - ab; if (d < 400 && !gl.isContextLost() && gl.getSyncParameter(marke, gl.SYNC_STATUS) !== gl.SIGNALED) { setTimeout(sieh, 2); return; } gl.deleteSync(marke); offen = false; ms = Number.isFinite(ms) ? ms + (d - ms) * .3 : d; }; setTimeout(sieh, 2);
  } };
}
