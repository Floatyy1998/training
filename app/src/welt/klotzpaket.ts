// Die einfachen Blöcke einer Kachel, nach Hauspaket geordnet. Die echten Häuser kommen paketweise, die nächsten zuerst: Steht ein Paket auf der Bühne, gehen im selben Bild genau seine Blöcke.
// Vorher wichen alle Blöcke erst mit der letzten Lieferung der Kachel. In Gion (3300 Häuser, 38 Lieferungen) standen so 16 bis 46 s lang Klötze, in denen die fertigen Häuser steckten.

/** Ein Block im Netz der Blöcke: seine Indizes von, bis und das Paket seines Hauses (0: kein Haus in einem Paket) */
export type Block = { von: number; bis: number; nr: number };
/** Je Gruppe drei Zahlen: Nummer des Pakets, erster Index, Zahl der Indizes */
export type Klotzgruppen = Uint32Array;

/** Im Faden: ordnet die Dreiecke der Blöcke nach Paket. Was zu keinem Block gehört, zählt zu Paket 0 */
export function ordne(idx: ArrayLike<number>, bloecke: Block[]): { idx: Uint32Array; gruppen: Klotzgruppen } {
  const l = bloecke.filter(b => b.bis > b.von).sort((a, b) => a.von - b.von), alle: Block[] = []; let bei = 0;
  for (const b of l) { const von = Math.max(b.von, bei), bis = Math.min(b.bis, idx.length); if (von > bei) alle.push({ von: bei, bis: von, nr: 0 }); if (bis > von) { alle.push({ von, bis, nr: b.nr }); bei = bis; } }
  if (bei < idx.length) alle.push({ von: bei, bis: idx.length, nr: 0 });
  const nrn = [...new Set(alle.map(b => b.nr))].sort((a, b) => a - b), out = new Uint32Array(idx.length), gruppen = new Uint32Array(nrn.length * 3); let o = 0;
  nrn.forEach((nr, g) => { const start = o; for (const b of alle) if (b.nr === nr) for (let i = b.von; i < b.bis; i++) out[o++] = idx[i]; gruppen.set([nr, start, o - start], g * 3); });
  return { idx: out, gruppen };
}

/** Dasselbe ohne die Blöcke der Pakete aus der Liste: Häuser jenseits der Sichtweite brauchen keinen Platzhalter (Peking: 66.000 Dreiecke) */
export function ohne(k: { idx: Uint32Array; gruppen: Klotzgruppen }, weg: ReadonlySet<number>): { idx: Uint32Array; gruppen: Klotzgruppen } {
  const g: number[] = []; let n = 0; for (let i = 0; i + 2 < k.gruppen.length; i += 3) if (!weg.has(k.gruppen[i])) { g.push(k.gruppen[i], n, k.gruppen[i + 2]); n += k.gruppen[i + 2]; } if (n === k.idx.length) return k;
  const idx = new Uint32Array(n); for (let i = 0, q = 0; i + 2 < k.gruppen.length; i += 3) if (!weg.has(k.gruppen[i])) { idx.set(k.idx.subarray(k.gruppen[i + 1], k.gruppen[i + 1] + k.gruppen[i + 2]), g[q * 3 + 1]); q++; } return { idx, gruppen: Uint32Array.from(g) };
}

/** Auf der Seite: welche Blöcke einer Kachel noch stehen. idx ist der Index des Netzes und wird hier geändert: Ein Paket, das geht, wird zu leeren Dreiecken */
export function klotzstand(idx: Uint32Array | Uint16Array, gruppen: Klotzgruppen) {
  const offen = new Map<number, [number, number]>(), halten = new Set<number>(); for (let i = 0; i + 2 < gruppen.length; i += 3) if (gruppen[i + 2]) offen.set(gruppen[i], [gruppen[i + 1], gruppen[i + 2]]); const alle = new Set(offen.keys());
  const weg = (nr: number): [number, number] | null => { const g = offen.get(nr); if (!g) return null; offen.delete(nr); halten.delete(nr); idx.fill(0, g[0], g[0] + g[1]); return g; };
  return {
    /** Die Häuser dieses Pakets stehen: seine Blöcke gehen. Liefert den geänderten Bereich des Index (Anfang, Länge) oder null, wenn nichts zu tun war */ weg,
    /** Dieses Paket brachte kein Haus (Fehler im Faden, Bausatz fehlt): Seine Blöcke bleiben als Ersatz stehen, auch nach schluss() */ bleibt(nr: number) { if (offen.has(nr)) halten.add(nr); },
    /** Alle Lieferungen der Kachel sind da: Es gehen alle Blöcke, deren Häuser nicht ausgefallen sind. Liefert die geänderten Bereiche */ schluss(): [number, number][] { return [...offen.keys()].filter(nr => !halten.has(nr)).map(nr => weg(nr)!); },
    /** Pakete, deren Blöcke noch stehen */ offen: () => [...offen.keys()],
    /** Hatte dieses Paket je einen Block? Über 900 Häuser einer Kachel bekommen keinen */ kannte: (nr: number) => alle.has(nr),
    /** Kein Block steht mehr: Das Netz kann weg */ leer: () => !offen.size,
    /** So viele Dreiecke stehen noch */ dreiecke: () => [...offen.values()].reduce((s, g) => s + g[1], 0) / 3,
  };
}
export type Klotzstand = ReturnType<typeof klotzstand>;

/** Ein Paket kommt in mehreren Zellen auf die Bühne. Seine Blöcke dürfen erst gehen, wenn die letzte Zelle steht, und keine Zelle darf früher zu sehen sein: sonst stünden Haus und Block ineinander oder es bliebe ein Loch.
 *  Die Bühne fragt deshalb nach jeder Zelle steht(): Kommt true, gehören die nächsten Zellen der Reihe zum selben Paket und müssen im selben Bild folgen */
export function buendel<T extends object>() {
  const von = new WeakMap<T, { rest: number; fertig: () => void }>();
  return {
    /** l: die Zellen eines Pakets in der Reihenfolge, in der sie eingereiht werden. fertig läuft, sobald die letzte steht */ packe(l: T[], fertig: () => void) { if (!l.length) { fertig(); return; } const b = { rest: l.length, fertig }; for (const o of l) von.set(o, b); },
    /** o steht jetzt auf der Bühne (oder wartet verdeckt). true: Vom selben Paket fehlen noch Zellen */ steht(o: T): boolean { const b = von.get(o); if (!b) return false; von.delete(o); if (--b.rest > 0) return true; b.fertig(); return false; },
    /** Gehören beide zum selben Paket, das noch nicht ganz steht? */ gleich(a: T | undefined, b: T | undefined): boolean { const q = a && von.get(a); return !!q && q === (b && von.get(b)); },
  };
}
