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

export type Device = { gpu: string; cores: number; memory: number; mobile: boolean; width: number };
export function device(gl: WebGLRenderingContext | WebGL2RenderingContext | null): Device {
  const n = navigator as Navigator & { deviceMemory?: number };
  return { gpu: gpuName(gl), cores: n.hardwareConcurrency || 4, memory: n.deviceMemory || 4, mobile: /Android|iPhone|iPad|iPod/i.test(n.userAgent) || (n.maxTouchPoints > 1 && /Macintosh/.test(n.userAgent)), width: Math.max(innerWidth, innerHeight) };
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
  try { const v = localStorage.getItem(KEY); return v === '0' || v === '1' || v === '2' || v === '3' ? +v as Tier : 'auto'; } catch { return 'auto'; }
}
export function setTierChoice(c: TierChoice) { try { if (c === 'auto') localStorage.removeItem(KEY); else localStorage.setItem(KEY, String(c)); } catch { /* privates Fenster */ } }

/** Regelt im Betrieb nach: ruckelt es dauerhaft, eine Stufe runter; läuft es lange sehr flüssig, eine Stufe hoch (höchstens bis zur Obergrenze).
 *  Nur bei "Automatisch". `frame(ms)` einmal je Bild aufrufen; `on` meldet die neue Stufe. */
export function governor(start: Tier, top: Tier, on: (t: Tier) => void, auto = true) {
  let tier = start, slow = 0, fast = 0, quiet = 4000, avg = 16, downs = 0;
  return {
    get tier() { return tier; },
    frame(ms: number) {
      if (!auto || ms > 250) return;                                           // Tab im Hintergrund oder Ladepause zählt nicht
      avg += (ms - avg) * .05;
      if (quiet > 0) { quiet -= ms; return; }                                  // nach jedem Wechsel erst zur Ruhe kommen lassen
      slow = avg > 24 ? slow + ms : Math.max(0, slow - ms * 2); fast = avg < 11 ? fast + ms : 0;
      if (slow > 3000 && tier > 0) { tier = (tier - 1) as Tier; downs++; slow = fast = 0; quiet = 5000; on(tier); }
      else if (fast > 20000 && tier < top && downs < 2) { tier = (tier + 1) as Tier; slow = fast = 0; quiet = 8000; on(tier); } // nach zwei Abstufungen nicht mehr hochpendeln
    },
  };
}
