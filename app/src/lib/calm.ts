// Ruhige Watt-Anzeige bei festen Watt: Mittel der letzten zwei Sekunden. Nur für die Anzeige, aufgezeichnet und gerechnet wird mit den echten Werten. Ohne Browser testbar

/** So viele Sekunden zählt die Anzeige zurück. Kurz gehalten: Ein Wechsel im Plan ist nach zwei Sekunden ganz zu sehen */
export const CALM_S = 2;
export class Calm {
  private seen: { t: number; w: number }[] = [];
  /** t in Sekunden */
  add(t: number, w: number | null) { if (w === null) { this.seen = []; return; } this.seen.push({ t, w }); while (this.seen.length > 1 && t - this.seen[0].t > CALM_S) this.seen.shift(); }
  /** Mittel über die gemerkten Werte, null ohne Werte */
  get value() { return this.seen.length ? Math.round(this.seen.reduce((s, x) => s + x.w, 0) / this.seen.length) : null; }
  clear() { this.seen = []; }
}
