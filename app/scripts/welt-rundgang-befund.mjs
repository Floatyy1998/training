// Was an einer Stelle des Rundgangs nicht stimmt. sperrt() nennt nur, was eine Strecke in der App auf 'aus' setzt
export const sperrt = e => { const l = []; if (e.abgebrochen) return l; /* sagt nichts über die Welt */
  if (!e.weltDa) l.push('Welt wird nicht bereit' + (e.offen ? ` (${e.offen.slice(0, 60)})` : '')); if (e.kacheln?.gescheitert) l.push(`${e.kacheln.gescheitert} Kacheln gescheitert`); if (e.seitenfehler?.length) l.push('Seitenfehler: ' + e.seitenfehler[0].slice(0, 70)); if (e.weltDa && e.fps < 20) l.push(`nur ${e.fps} Bilder/s`); return l; };
/** Alles Auffällige, auch was nicht sperrt */
export const befund = e => { if (e.abgebrochen) return ['abgebrochen']; const l = sperrt(e); if (e.weltDa && e.bereitMs === null) l.push(`lädt noch (${(e.offen ?? '').slice(0, 60)})`); if (e.notkachel) l.push('einfache Fassung im Bild'); if (e.fehler?.length) l.push(`${e.fehlerZahl} Fehler: ${e.fehler[0].slice(0, 70)}`);
  if (e.wasserKarte && !e.aufBruecke) l.push('Weg über Wasser ohne Brücke'); if (e.hausKarte) l.push('Weg durch ein Haus der Karte'); if (e.haeuser40 >= 5 && e.hauspaketeWelt === 0) l.push(`Häuser fehlen (Karte ${e.haeuser40})`); return l; };
