// Aus den Namen der Kartenkacheln den Ort bestimmen, an dem man gerade ist
export type Named = { kind: 'street' | 'sight' | 'place'; cls: string; rank: number; name: string; lines: [number, number][][] };
export type Spot = { street: string | null; area: string | null };

/** Abstand vom Nullpunkt zu einem Linienzug in Metern */
export function away(lines: [number, number][][]) {
  let m = Infinity;
  for (const l of lines) for (let i = 0; i < l.length; i++) {
    const [ax, ay] = l[Math.max(0, i - 1)], [bx, by] = l[i], dx = bx - ax, dy = by - ay, n = dx * dx + dy * dy, k = n ? Math.max(0, Math.min(1, -(ax * dx + ay * dy) / n)) : 0;
    m = Math.min(m, Math.hypot(ax + dx * k, ay + dy * k));
  }
  return m;
}

/** Lesbarer Name: deutsch, sonst in lateinischer Schrift. Straßen bleiben, wie sie dort heißen */
export function label(p: Record<string, unknown>, kind: Named['kind']): string | null {
  const s = (k: string) => typeof p[k] === 'string' && p[k] ? p[k] as string : null, raw = s('name:de') ?? (kind === 'street' ? null : s('name:en')) ?? s('name:latin') ?? s('name:en') ?? s('name');
  if (!raw || !/\p{Script=Latin}/u.test(raw)) return null;
  // Viertel in Japan sind durchnummeriert, „Yanaka 3“ ist einfach Yanaka
  return kind === 'place' ? raw.replace(/ \d+$/, '') : raw;
}

const REACH: Record<string, number> = { suburb: 1500, quarter: 900, neighbourhood: 900, village: 3000, town: 4000, city: 8000, hamlet: 2000 }, PART = ['suburb', 'quarter', 'neighbourhood'];
/** Die Namen liegen in Metern um den Standort. `last` ist die Straße von eben, damit die Anzeige an Kreuzungen nicht springt */
export function pick(all: Named[], last: string | null = null): Spot {
  const near = all.map(n => ({ ...n, m: away(n.lines) })).sort((a, b) => a.m - b.m);
  const streets = near.filter(n => n.kind === 'street' && n.m <= 35), stay = streets.find(n => n.name === last), first = streets[0]?.m <= 25 ? streets[0] : undefined;
  const street = (stay && (!first || stay.m < first.m + 12) ? stay : first)?.name ?? near.find(n => n.kind === 'sight' && n.m <= 80 && n.name.length <= 32)?.name ?? null;
  const places = near.filter(n => n.kind === 'place' && n.m <= (REACH[n.cls] ?? 0)), own = places[0];
  // Großstädte bestehen aus vielen Orten: Zum Viertel gehört die wichtigste Stadt in der Nähe, nicht die nächste
  const city = near.filter(n => n.kind === 'place' && n.cls === 'city' && n.m <= 15000).sort((a, b) => a.rank - b.rank || a.m - b.m)[0];
  let area: string | null = null;
  if (own) area = PART.includes(own.cls) ? own.name + (city && !own.name.includes(city.name) ? ', ' + city.name : '') : own.cls === 'city' && city ? (city.name === own.name || own.rank <= city.rank ? own.name : `${own.name}, ${city.name}`) : (own.m > (own.cls === 'hamlet' ? 500 : 1200) ? 'bei ' : '') + own.name;
  return { street: street === own?.name ? null : street, area };
}
