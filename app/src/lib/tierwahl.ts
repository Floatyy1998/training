// Begleittier: was man wählen kann, wie die Wahl als kurzer Text gespeichert wird und welches Tier gerade mitkommt.
// Die Wahl steht in den privaten Einstellungen (nur für einen selbst lesbar) und während des Trainings in den Live-Daten, die nur Freunde lesen dürfen.
// Nicht im öffentlichen Profil: Das kann jeder Angemeldete lesen, der Name des Tiers soll aber nur bei einem selbst und bei Freunden erscheinen.
import { Store, load, save } from './store.ts';

export const ARTEN = ['hund', 'lama', 'giraffe', 'elefant'] as const;
export type Haustier = typeof ARTEN[number];
export type Begleittier = { art: Haustier; /** Hund: Rasse oder Rasse-Farbe (labrador-gelb). Sonst Farbe des Tiers, leer bei nur einer Farbe */ variante: string; /** Farbe von Halsband oder Halfter und Leine */ band: string; name: string };
type Farbe = { id: string; name: string };
export type Rasse = { id: string; name: string; farben: Farbe[] };

export const ART_NAME: Record<Haustier, string> = { hund: 'Hund', lama: 'Lama', giraffe: 'Giraffe', elefant: 'Elefant' };
/** Kennungen wie in public/models/tiere/hund_<rasse>.json, der Test vergleicht beides */
export const RASSEN: Rasse[] = [
  { id: 'labrador', name: 'Labrador', farben: [{ id: 'gelb', name: 'Hellgelb' }, { id: 'schoko', name: 'Schokobraun' }, { id: 'schwarz', name: 'Schwarz' }] },
];
/** Alle Felle aus public/models/tiere/lama.json, der Test vergleicht beides. Kurze Namen, sie stehen unter kleinen Bildern */
export const LAMAFARBEN: Farbe[] = [{ id: 'rotbraun', name: 'Rotbraun' }, { id: 'weiss', name: 'Weiß' }, { id: 'creme', name: 'Creme' }, { id: 'dunkelbraun', name: 'Dunkelbraun' }, { id: 'grau', name: 'Silbergrau' }, { id: 'schwarz', name: 'Schwarz' }, { id: 'vornweissbraun', name: 'Braune Platten' }, { id: 'sattel', name: 'Heller Hals' }, { id: 'vornweiss', name: 'Vorn weiß' }, { id: 'hintenweiss', name: 'Helle Keulen' }, { id: 'gesichtweiss', name: 'Weißes Gesicht' }, { id: 'blesse', name: 'Weiße Kehle' }, { id: 'flecken', name: 'Weiße Blesse' }, { id: 'fleck', name: 'Rückenfleck' }];
/** Felle, die es nicht mehr gibt, und das ähnlichste von heute. Gespeicherte Wahlen und ältere Fassungen bei Freunden können sie noch schicken */
const FRUEHER: Record<string, string> = { gescheckt: 'vornweissbraun', wildfarben: 'creme' };
/** Leinenfarben, passend zum Rest der Seite und ohne Grün */
export const BAENDER: { farbe: string; name: string }[] = [{ farbe: '#a3222b', name: 'Rot' }, { farbe: '#24508f', name: 'Blau' }, { farbe: '#d0742c', name: 'Orange' }, { farbe: '#c9a227', name: 'Gelb' }, { farbe: '#6a3d78', name: 'Violett' }, { farbe: '#7a4b2a', name: 'Lederbraun' }, { farbe: '#22252b', name: 'Schwarz' }];
export const NAME_MAX = 20, TIER_MAX = 160;

// ---------- Textform ----------
// 1.<art>.<variante>.<band>.<name>. Der Name steht nur in ASCII, Umlaute und Akzente als %C3%BC: So prüft in den Zugriffsregeln derselbe Ausdruck Zeichen und Länge
const ZEICHEN = "(?:[A-Za-z0-9 '-]|%C3%[89AB][0-9A-F]|%C[45]%[89AB][0-9A-F])";
export const TIERFORM = new RegExp(`^1[.](hund|lama|giraffe|elefant)[.]([a-z]{0,16}(?:-[a-z]{1,16})?)[.]([0-9a-f]{6})[.](${ZEICHEN}{0,${NAME_MAX}})$`);
const ERLAUBT = /[^A-Za-z0-9 '\u00c0-\u017f-]/g, HEX = /^#[0-9a-f]{6}$/;

/** Name für Speicher und Anzeige: nur Buchstaben, Ziffern, Leerzeichen, Bindestrich und Apostroph, höchstens 20 Zeichen. Beim Tippen bleibt ein Leerzeichen am Ende stehen */
export function nameRein(s: string, tippen = false): string { const t = s.normalize('NFC').replace(/[\u2019\u2018`\u00b4]/g, "'").replace(/\s+/g, ' ').replace(ERLAUBT, ''), v = tippen ? t.replace(/^ /, '') : t.trim(); return [...v].slice(0, NAME_MAX).join(''); }

export function varianteOk(art: Haustier, v: string): boolean {
  if (art === 'hund') { const [r, f] = v.split('-'), x = RASSEN.find(k => k.id === r); return !!x && (f === undefined || x.farben.some(k => k.id === f)); }
  return art === 'lama' ? LAMAFARBEN.some(f => f.id === v) : v === '';
}
export const standard = (art: Haustier): Begleittier => ({ art, variante: art === 'hund' ? 'labrador-gelb' : art === 'lama' ? LAMAFARBEN[0].id : '', band: BAENDER[0].farbe, name: '' });
export function schreibTier(t: Begleittier): string { const band = HEX.test(t.band) ? t.band : BAENDER[0].farbe, variante = varianteOk(t.art, t.variante) ? t.variante : standard(t.art).variante; return `1.${t.art}.${variante}.${band.slice(1)}.${encodeURIComponent(nameRein(t.name)).replace(/%20/g, ' ')}`; }
/** Liest die Textform. Alles Unbekannte, Beschädigte oder Fehlende heißt: kein Tier. Eine Farbe, die es nicht mehr gibt, wird durch die übliche ersetzt */
export function liesTier(s: unknown): Begleittier | null {
  if (typeof s !== 'string' || s.length > TIER_MAX) return null; const m = TIERFORM.exec(s); if (!m) return null; const art = m[1] as Haustier; let name = '';
  try { name = nameRein(decodeURIComponent(m[4])); } catch { return null; }
  return { art, variante: varianteOk(art, m[2]) ? m[2] : art === 'lama' && Object.hasOwn(FRUEHER, m[2]) ? FRUEHER[m[2]] : art === 'hund' && RASSEN.some(r => r.id === m[2].split('-')[0]) ? m[2].split('-')[0] : standard(art).variante, band: '#' + m[3], name };
}
export const tierOk = (s: unknown): s is string => liesTier(s) !== null;
/** Welches Modell und welche Farbe geladen wird */
export function modell(t: Begleittier): { art: string; variante?: string } { if (t.art !== 'hund') return { art: t.art, variante: t.variante || undefined }; const [r, f] = t.variante.split('-'); return { art: 'hund_' + r, variante: f ?? RASSEN.find(x => x.id === r)?.farben[0].id }; }
/** Bild des echten Modells für die Auswahl, erzeugt von scripts/welt/tier-bilder.mjs */
export const tierbild = (t: Pick<Begleittier, 'art' | 'variante'>): string => { const m = modell({ ...t, band: '', name: '' }); return `models/tiere/bild/${m.art}${m.variante ? '-' + m.variante : ''}.webp`; };

// ---------- Welches Tier kommt mit? ----------
/** Was in den Einstellungen gemerkt wird */
export type TierMerk = { petOn?: boolean; /** Textform wie oben */ pet?: string };
/** Vorschlag einer Strecke (Lama-Wanderung). Änderungen daran gelten nur für diese Strecke und überschreiben die gemerkte Wahl nie */
type Eigen = { key: string; on: boolean; pet: string };
export type Wahl = { on: boolean; tier: Begleittier };
const FEST = 'tierStrecke';

class Tierwahl extends Store {
  private eigen: Eigen | null = (() => { const e = load<Eigen | null>(FEST, null); return e && typeof e === 'object' && typeof e.key === 'string' && tierOk(e.pet) ? { key: e.key, on: e.on === true, pet: e.pet } : null; })();
  /** Was für diese Strecke gerade eingestellt ist. vorschlag: Feld begleiter der Strecke */
  wahl(merk: TierMerk, key: string | null | undefined, vorschlag: string | null | undefined): Wahl {
    const alt = liesTier(merk.pet); if (vorschlag && key && (ARTEN as readonly string[]).includes(vorschlag)) {
      if (this.eigen?.key === key) return { on: this.eigen.on, tier: liesTier(this.eigen.pet)! };
      const art = vorschlag as Haustier; return { on: true, tier: alt?.art === art ? alt : { ...standard(art), band: alt?.band ?? BAENDER[0].farbe } }; }
    return { on: merk.petOn === true, tier: alt ?? standard('hund') };
  }
  /** Ändert die Wahl. Rückgabe: was in die Einstellungen gehört, oder null, wenn es nur für diese Strecke gilt */
  setze(w: Wahl, key: string | null | undefined, vorschlag: string | null | undefined): Required<TierMerk> | null {
    const pet = schreibTier(w.tier); if (vorschlag && key) { this.eigen = { key, on: w.on, pet }; save(FEST, this.eigen); this.emit(); return null; }
    this.emit(); return { petOn: w.on, pet };
  }
  /** Tier, das gerade wirklich mitkommt, als Text für Live-Daten, Brücke und Welt. null: keins */
  jetzt(merk: TierMerk, key: string | null | undefined, vorschlag: string | null | undefined): string | null { const w = this.wahl(merk, key, vorschlag); return w.on ? schreibTier(w.tier) : null; }
}
export const tierwahl = new Tierwahl();
