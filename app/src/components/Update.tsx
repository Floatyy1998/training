import { Component, type ReactNode } from 'react';
import { session } from '../lib/session';

const KEY = 'neu-geladen';
/** Nach einem Update fehlen einem offenen Tab die alten Dateien: einmal neu laden, aber nie mitten im Training */
export function watchUpdates() {
  addEventListener('vite:preloadError', () => {
    if (session.status !== 'idle') return;
    try { if (Date.now() - Number(sessionStorage.getItem(KEY) ?? 0) < 30000) return; sessionStorage.setItem(KEY, String(Date.now())); } catch { return; }
    location.reload();
  });
}
export class Boundary extends Component<{ children: ReactNode }, { error: Error | null }> {
  state = { error: null as Error | null };
  static getDerivedStateFromError(error: Error) { return { error }; }
  render() {
    const e = this.state.error; if (!e) return this.props.children;
    const busy = session.status !== 'idle';
    return <main className="page mid"><h1>Diese Seite lädt gerade nicht</h1>
      <p>{busy ? 'Dein Training läuft im Hintergrund weiter. Geh zurück zum Training und lade die Seite erst neu, wenn du fertig bist.' : 'Meist gibt es eine neue Version oder die Verbindung ist weg. Neu laden hilft.'}</p>
      <div className="row">{busy ? <button className="btn main big" onClick={() => history.back()}>Zurück zum Training</button> : <button className="btn main big" onClick={() => location.reload()}>Neu laden</button>}</div>
      <p className="dim">{e.message}</p></main>;
  }
}
