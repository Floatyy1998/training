// Aussehen der eigenen Figur in der 3D-Welt: welcher Mensch, Hautton, Schnitt, Muster und Farben der Kleidung.
// Steht als kurzer Text im Profil und in der Live-Position, damit Freunde und Zuschauer dieselbe Figur sehen.

/** Die Menschen zur Auswahl. Die Kennung steht in gespeicherten Profilen, also nie ändern, nur anhängen */
export const PEOPLE = [
  { id: 'm01', g: 'm' }, { id: 'm02', g: 'm' }, { id: 'm03', g: 'm' }, { id: 'm04', g: 'm' }, { id: 'm05', g: 'm' }, { id: 'm06', g: 'm' }, { id: 'm07', g: 'm' }, { id: 'm08', g: 'm' },
  { id: 'f01', g: 'f' }, { id: 'f02', g: 'f' }, { id: 'f03', g: 'f' }, { id: 'f04', g: 'f' }, { id: 'f05', g: 'f' }, { id: 'f06', g: 'f' }, { id: 'f07', g: 'f' }, { id: 'f08', g: 'f' },
] as const satisfies readonly { id: string; g: 'm' | 'f' }[];
export type PersonId = typeof PEOPLE[number]['id'];
export const PATTERNS = ['Einfarbig', 'Brustband', 'Ärmel abgesetzt', 'Streifen'] as const;
/** Hautton: 2 ist der Ton des gewählten Menschen, darunter dunkler, darüber heller */
export const TONES = ['Viel dunkler', 'Dunkler', 'Wie im Bild', 'Heller', 'Viel heller'] as const;
/** Farben für die Kleidung */
export const KIT_COLORS = ['#f4f6f9', '#c3cad6', '#8a93a3', '#14161b', '#1d2b4a', '#2f5fa8', '#7fb6e6', '#8a4fc0', '#d94f8a', '#c8372d', '#e8742c', '#f0c038', '#cbb27f', '#c98474', '#8fa9bd', '#6b4a35'] as const;

export type Look = {
  person: PersonId; /** 0 bis 4 */ tone: number; /** 0 bis 3, siehe PATTERNS */ pattern: number;
  /** Rad: lange Ärmel */ long: boolean; /** Rad: Brille */ glasses: boolean; /** Laufen: Trägerhemd statt Shirt */ singlet: boolean; /** Laufen: lange Hose statt kurzer */ tights: boolean; /** Laufen: Kappe */ cap: boolean;
  /** Farben als #rrggbb: Oberteil, Hose, Schuhe, Helm oder Kappe, Absetzfarbe */ jersey: string; shorts: string; shoes: string; head: string; accent: string;
};

const HEX = /^#[0-9a-f]{6}$/, FORM = /^1\.([mf][0-9]{2})\.([0-4])([0-3])([0-9a-f]{2})((?:\.[0-9a-f]{6}){5})$/;
/** Höchste Länge des gespeicherten Textes. Die Regeln der Datenbank prüfen dieselbe Form */
export const LOOK_MAX = 64;
const hash = (s: string) => { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return h >>> 0; };

/** Figur für alle, die noch nichts gewählt haben: das Oberteil in der Profilfarbe. seed (etwa die Kennung des Kontos) streut die Menschen, damit nicht alle gleich aussehen */
export function defaultLook(profileColor: string, seed = ''): Look {
  const c = HEX.test(profileColor) ? profileColor : '#c3cad6';
  return { person: PEOPLE[seed ? hash(seed) % PEOPLE.length : 0].id, tone: 2, pattern: 0, long: false, glasses: true, singlet: false, tights: false, cap: false, jersey: c, shorts: '#14161b', shoes: '#f4f6f9', head: '#f4f6f9', accent: '#c3cad6' };
}

export function encode(l: Look): string {
  const flags = (l.long ? 1 : 0) | (l.glasses ? 2 : 0) | (l.singlet ? 4 : 0) | (l.tights ? 8 : 0) | (l.cap ? 16 : 0);
  return `1.${l.person}.${l.tone}${l.pattern}${flags.toString(16).padStart(2, '0')}.${[l.jersey, l.shorts, l.shoes, l.head, l.accent].map(c => c.slice(1)).join('.')}`;
}

/** Liest den gespeicherten Text. Alles, was nicht genau passt, ergibt die Figur für Unentschlossene */
export function decode(s: string | null | undefined, profileColor: string, seed = ''): Look {
  const m = typeof s === 'string' && s.length <= LOOK_MAX ? FORM.exec(s) : null, p = m && PEOPLE.find(x => x.id === m[1]);
  if (!m || !p) return defaultLook(profileColor, seed);
  const f = parseInt(m[4], 16), [jersey, shorts, shoes, head, accent] = m[5].slice(1).split('.').map(c => '#' + c);
  return { person: p.id, tone: +m[2], pattern: +m[3], long: !!(f & 1), glasses: !!(f & 2), singlet: !!(f & 4), tights: !!(f & 8), cap: !!(f & 16), jersey, shorts, shoes, head, accent };
}

/** Aussehen eines Sportlers, so wie es überall gezeigt wird. Wer nichts gewählt hat, bekommt aus seiner Kennung immer denselben Menschen, in der Welt wie in der Vorschau */
export const lookVon = (p: { uid: string; color: string; look?: string | null }): string => lookOk(p.look) ? p.look : encode(defaultLook(p.color, p.uid));

const GAST = 'figur.gast';
/** Ohne Konto liegt die Wahl nur auf diesem Gerät */
export function gastLook(): string | null { try { const s = localStorage.getItem(GAST); return lookOk(s) ? s : null; } catch { return null; } }
export function merkeGastLook(s: string) { try { localStorage.setItem(GAST, s); return true; } catch { return false; } }

/** Prüft einen gespeicherten Text, ohne ihn zu lesen: für Daten aus der Datenbank */
export const lookOk = (s: unknown): s is string => typeof s === 'string' && s.length <= LOOK_MAX && FORM.test(s) && PEOPLE.some(p => p.id === s.slice(2, 5));
export const gender = (id: PersonId) => PEOPLE.find(p => p.id === id)!.g;
