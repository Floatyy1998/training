// Google Street View. Abgerechnet wird jeder neue Betrachter, die Suche nach Bildern ist frei. Betrachter werden deshalb wiederverwendet.
// Google erlaubt nicht, Bilder oder ein Verzeichnis davon zu speichern: gesucht wird immer erst beim Fahren
import { Store } from './store';

type LatLng = { lat(): number; lng(): number };
type Found = { data: { location: { pano: string; latLng: LatLng } } };
export type Pano = { setPano(id: string): void; setPov(p: { heading: number; pitch: number }): void; setZoom(z: number): void };
type Lib = { StreetViewService: new () => { getPanorama(q: object): Promise<Found> }; StreetViewPanorama: new (el: HTMLElement, o: object) => Pano };
type Win = { google?: { maps: { importLibrary(n: string): Promise<Lib> } }; gm_authFailure?: () => void; rampeMaps?: () => void };

const KEY = import.meta.env.VITE_GOOGLE as string | undefined;
class Google extends Store { off = !KEY; stop() { if (!this.off) { this.off = true; this.emit(); } } }
/** off: kein Schlüssel, abgelehnt oder Tageslimit erreicht. Dann übernehmen die anderen Bilder */
export const google = new Google();

let lib: Promise<Lib> | null = null, service: InstanceType<Lib['StreetViewService']> | null = null;
export function loadGoogle() {
  return lib ??= new Promise<void>((ok, no) => {
    const w = window as unknown as Win, s = document.createElement('script'); w.gm_authFailure = () => google.stop(); w.rampeMaps = ok;
    s.src = `https://maps.googleapis.com/maps/api/js?key=${KEY}&v=quarterly&language=de&loading=async&callback=rampeMaps`; s.async = true; s.onerror = () => { s.remove(); lib = null; no(new Error('Google Maps lädt nicht')); }; document.head.append(s);
  }).then(() => (window as unknown as Win).google!.maps.importLibrary('streetView'));
}
/** Nächstes Bild von Google selbst, nur im Freien, im Umkreis von 20 m, sonst null */
export async function findPano(lat: number, lng: number) {
  const l = await loadGoogle(); service ??= new l.StreetViewService();
  try { const { location } = (await service.getPanorama({ location: { lat, lng }, radius: 20, preference: 'nearest', sources: ['google', 'outdoor'] })).data; return { id: location.pano, lat: location.latLng.lat(), lon: location.latLng.lng() }; }
  catch (e) { if ((e as { code?: string }).code === 'ZERO_RESULTS' || /ZERO_RESULTS/.test(String(e))) return null; throw e; }
}
export type View = { el: HTMLElement; pano: Pano };
const views: View[] = [];
export async function view(i: number): Promise<View> {
  const l = await loadGoogle();
  if (!views[i]) { const el = document.createElement('div'); el.className = 'gview'; views[i] = { el, pano: new l.StreetViewPanorama(el, { disableDefaultUI: true, linksControl: false, panControl: false, addressControl: false, clickToGo: false, scrollwheel: false, showRoadLabels: false, motionTracking: false, motionTrackingControl: false, zoom: .3, pov: { heading: 0, pitch: 0 } }) }; }
  return views[i];
}
