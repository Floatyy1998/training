import { useRef, useState } from 'react';
import { load, save } from '../lib/store';
import { weltstandVon } from '../welt/weltfreigabe';
import { useZu } from './Weltmenue';
/** Kleine Marke an Strecken: Hier gibt es die 3D-Welt, fertig oder als Vorschau */
export function Weltmarke({ k }: { k: string }) { const s = weltstandVon(k); return s === 'aus' ? null : <span className={'wmarke' + (s === 'gut' ? ' gut' : '')}>{s === 'gut' ? '3D-Welt' : '3D-Welt Vorschau'}</span>; }
/** Eine Zeile in der 3D-Welt unfertiger Strecken. In schmalen Fenstern steht dort nur „Vorschau“, der Satz kommt beim Tippen. Einmal geschlossen, bleibt sie für diese Strecke zu. Hochgeladene ohne Konto heißen alle "local", dort zählt der Name mit */
export function Welthinweis({ k, name }: { k: string | null | undefined; name?: string }) {
  const id = k && k !== 'local' ? k : 'local:' + (name ?? ''), [zu, setZu] = useState(() => load<string[]>('welt.hinweisZu', [])), [offen, setOffen] = useState(false), marke = useRef<HTMLButtonElement>(null), satz = useRef<HTMLParagraphElement>(null);
  useZu([satz, marke], offen, escape => { setOffen(false); if (escape) marke.current?.focus(); });
  if (weltstandVon(k) !== 'vorschau' || zu.includes(id)) return null;
  return <><button ref={marke} type="button" className="wtag" aria-expanded={offen} onClick={() => setOffen(!offen)}>Vorschau</button><p ref={satz} className={'whinweis' + (offen ? ' offen' : '')}><span>Vorschau: Diese Strecke ist in der 3D-Welt noch nicht fertig.</span><button type="button" aria-label="Hinweis schließen" onClick={() => { const l = [...load<string[]>('welt.hinweisZu', []).filter(x => x !== id), id].slice(-300); save('welt.hinweisZu', l); setZu(l); }}>×</button></p></>;
}
