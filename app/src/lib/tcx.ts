import { at, type Track } from './geo.ts';
export type Series = { t: number[]; d: number[]; v: number[]; w: number[]; c: number[]; g: number[] };
const esc = (s: string) => s.replace(/[<>&"']/g, c => `&#${c.charCodeAt(0)};`);
/** TCX für Strava, Garmin Connect und Co. */
export function tcx(a: { sport: string; name: string; start: number; dur: number; dist: number; kcal: number }, s: Series, hr: number[] | null, track: Track | null) {
  const pts = s.t.map((t, i) => {
    const p = track && at(track, s.d[i]);
    return `<Trackpoint><Time>${new Date(a.start + t * 1000).toISOString()}</Time>` +
      (p ? `<Position><LatitudeDegrees>${p.lat.toFixed(6)}</LatitudeDegrees><LongitudeDegrees>${p.lon.toFixed(6)}</LongitudeDegrees></Position><AltitudeMeters>${p.ele.toFixed(1)}</AltitudeMeters>` : '') +
      `<DistanceMeters>${s.d[i].toFixed(1)}</DistanceMeters>` +
      (hr?.[i] ? `<HeartRateBpm><Value>${hr[i]}</Value></HeartRateBpm>` : '') +
      (a.sport === 'bike' ? `<Cadence>${Math.min(254, s.c[i])}</Cadence>` : '') +
      `<Extensions><TPX xmlns="http://www.garmin.com/xmlschemas/ActivityExtension/v2"><Speed>${s.v[i].toFixed(2)}</Speed>${a.sport === 'bike' ? `<Watts>${s.w[i]}</Watts>` : ''}</TPX></Extensions></Trackpoint>`;
  }).join('\n');
  const id = new Date(a.start).toISOString();
  return `<?xml version="1.0" encoding="UTF-8"?>
<TrainingCenterDatabase xmlns="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2"><Activities><Activity Sport="${a.sport === 'bike' ? 'Biking' : 'Running'}"><Id>${id}</Id><Lap StartTime="${id}"><TotalTimeSeconds>${a.dur}</TotalTimeSeconds><DistanceMeters>${a.dist.toFixed(0)}</DistanceMeters><Calories>${Math.round(a.kcal)}</Calories><Intensity>Active</Intensity><TriggerMethod>Manual</TriggerMethod><Track>
${pts}
</Track></Lap><Notes>${esc(a.name)}</Notes></Activity></Activities></TrainingCenterDatabase>`;
}
