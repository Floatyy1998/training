// Woher Modelle und Bilder der 3D-Welt kommen (alles unter public/models und public/world).
// Ohne VITE_WELT_BASIS wie bisher von der App selbst. Mit VITE_WELT_BASIS (z. B. https://example.invalid/rampe beim Bauen) von einem eigenen Server:
// <Basis>/<Fassung>/<Pfad>. Die Fassung rechnet vite.config.ts beim Bauen aus den Inhalten aller Dateien, scripts/bau/welt-paket.mjs legt genau diesen Ordner an.
// Gilt in der Seite und in den Fäden gleich: Vite setzt die Werte in beide Bündel ein.

export const weltadresse = (quelle: string | undefined, fassung: string | undefined, pfad: string, lokal: string): string =>
  quelle ? `${quelle.replace(/\/+$/, '')}/${fassung ? fassung + '/' : ''}${pfad.replace(/^\/+/, '')}` : lokal + pfad;

/** pfad ab public/, z. B. 'models/bau/index.json'. lokal: Wurzel der App, wenn kein eigener Server eingestellt ist (Fäden geben ihre eigene mit) */
export const weltdatei = (pfad: string, lokal: string = import.meta.env?.BASE_URL ?? '/'): string =>
  weltadresse(import.meta.env?.VITE_WELT_BASIS, import.meta.env?.VITE_WELT_FASSUNG, pfad, lokal);
