import MapView from '../components/MapView';
import { LiveList } from '../components/LiveList';
import { account } from '../lib/data';
import { useStore } from '../lib/store';
export function LivePage() {
  const a = useStore(account), pins = a.liveNow.filter(l => l.lat !== null && l.lon !== null).map(l => { const p = a.who(l.uid); return { id: l.uid, lat: l.lat!, lon: l.lon!, color: p.color, name: p.name }; });
  return <main className="livepage"><MapView pins={pins} /><aside><h1>Livekarte</h1><LiveList full /><p className="dim">Du siehst Freunde, die gerade trainieren. Wer eine private Strecke fährt, erscheint nur in der Liste. Ob du selbst live sichtbar bist, stellst du in den Einstellungen ein.</p></aside></main>;
}
