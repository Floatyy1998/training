import { useState } from 'react';
import { trainer, WAYS, type Way } from '../lib/ble';
import { debug } from '../lib/debug';
import { useStore } from '../lib/store';
import { Confirm, Seg } from './ui';

/** Mitschnitt und Auswertung für die Fehlersuche, nur im Debug-Modus zu sehen. small: Leiste während der Fahrt */
export function DebugBox({ small }: { small?: boolean }) {
  const d = useStore(debug), [copied, setCopied] = useState(false); useStore(trainer);
  if (!d.on) return null;
  const file = <button className="btn small main" onClick={() => d.download()}>Als Datei speichern</button>, all = d.check.findings();
  const way = <Seg label="Steuerung" value={trainer.way} set={v => trainer.setWay(v)} items={WAYS.map(w => [w, w === 'auto' ? 'Automatisch' : w] as [Way, string])} />;
  if (small) {
    // Während der Fahrt nur das Wichtigste zum gerade benutzten Kanal: erst was nicht stimmt, dann was noch fehlt
    const now = all.filter(f => f.way === trainer.wayNow), f = now.findLast(x => x.level === 'bad') ?? now.find(x => x.level === 'open');
    return <div className="debugbar"><b>Debug</b><span>{trainer.wayNow ? `Steuerung über ${trainer.wayNow}` : 'Kein Trainer'}</span>{way}{file}<p className={f?.level === 'bad' ? 'bad' : ''}>{!now.length ? 'Tritt los, dann vergleicht Rampe Soll und Messung.' : f ? (f.level === 'bad' ? 'Auffällig: ' : '') + f.text : 'Alles kommt so an, wie es soll. Du kannst aufhören.'}</p></div>;
  }
  return <section className="debugbox"><h2>Debug-Modus</h2>
    <p>Rampe schreibt mit, was zwischen der Seite und deinem Trainer passiert, und vergleicht selbst, ob ankommt, was ankommen soll. Fahr einfach los: Während der Fahrt steht unten, was noch fehlt. Speichere danach die Datei und schick sie weiter.</p>
    {all.length > 0 && <ul className="found">{all.map((f, i) => <li key={i} className={f.level}><b>{f.level === 'ok' ? 'In Ordnung' : f.level === 'bad' ? 'Auffällig' : 'Offen'}</b> {f.way}: {f.text}</li>)}</ul>}
    <p className="dim">In der Datei stehen Gerätename, Browser, Strecke, Gewicht, Watt, Trittfrequenz und Tempo, aber kein Puls und kein Name. Sie bleibt auf deinem Gerät, bis du sie selbst verschickst. Der Debug-Modus ist nur an, wenn <b>?debug</b> in der Adresse steht.</p>
    <div className="field">Steuerung des Trainers{way}</div>
    <div className="row">{file}<button className="btn small" onClick={() => navigator.clipboard.writeText(d.text).then(() => { setCopied(true); setTimeout(() => setCopied(false), 2000); }, () => {})}>{copied ? 'Kopiert' : 'Kopieren'}</button><Confirm className="btn small" ask="Wirklich leeren?" run={() => d.clear()}>Leeren</Confirm><Confirm className="btn small" ask="Mitschnitt löschen und beenden?" run={() => d.stop()}>Debug-Modus beenden</Confirm></div>
    <details><summary>Mitschnitt ansehen, {d.lines.length} Zeilen</summary><pre>{d.lines.slice(-200).join('\n')}</pre></details></section>;
}
