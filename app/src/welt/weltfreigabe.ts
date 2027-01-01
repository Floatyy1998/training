import tafel from './weltfreigabe.json' with { type: 'json' };
/** gut: ansehen und freigeben tut ein Mensch. vorschau: läuft, ist aber nicht fertig. aus: Die 3D-Welt wird für diese Strecke nicht angeboten */
export type Weltstand = 'gut' | 'vorschau' | 'aus';
const TAFEL = tafel as Record<string, Weltstand>;
/** Stand der 3D-Welt einer Strecke. Von Hand gepflegt in weltfreigabe.json (id ohne "c."), was dort fehlt, ist Vorschau. Eigene Strecken sind immer Vorschau */
export const weltstand = (routeId: string, eigeneStrecke: boolean): Weltstand => !eigeneStrecke && Object.hasOwn(TAFEL, routeId) ? TAFEL[routeId] : 'vorschau';
/** Dasselbe aus dem Schlüssel der App: "c.<id>" sind mitgelieferte Strecken, alles andere haben Nutzer hochgeladen */
export const weltstandVon = (key: string | null | undefined): Weltstand => key?.startsWith('c.') ? weltstand(key.slice(2), false) : weltstand(key ?? '', true);
/** Gibt es schon freigegebene Strecken? Vorher hätte der Filter nichts zu zeigen */
export const hatGute = Object.values(TAFEL).includes('gut');
