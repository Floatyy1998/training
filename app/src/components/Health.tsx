import { useState } from 'react';
import { num } from '../lib/format';
import { AUTO, autoUrl, HAND, handUrl, isIphone, missing } from '../lib/health';
import type { Part } from '../lib/parts';
import { load, save } from '../lib/store';
import { Seg } from './ui';

type Way = 'auto' | 'hand';
const clock = (ms: number) => new Date(ms).toLocaleTimeString('de-DE', { hour: '2-digit', minute: '2-digit' });
/** Schritte eines Trainings an Apple Health übergeben */
export function Health({ id, steps, parts }: { id: string; steps: number; parts: Part[] }) {
  const [way, setWay] = useState<Way>(() => load<Way>('healthweg', 'auto')), [counted, setCounted] = useState(''), [sent, setSent] = useState(() => load<string[]>('health', []).includes(id));
  const auto = way === 'auto', n = missing(steps, +counted), today = new Date(parts[0].von).toDateString() === new Date().toDateString();
  const hand = () => { save('health', [...load<string[]>('health', []).filter(x => x !== id), id].slice(-300)); setSent(true); };
  if (/Android/.test(navigator.userAgent)) return null;
  return <section className="health"><h2>Schritte in Apple Health</h2>
    {!isIphone() ? <p>Öffne dieses Training auf deinem iPhone. Dort trägst du die Schritte mit einem Knopf in Health ein.</p> : <>
      <Seg<Way> label="Schon gezählte Schritte" value={way} set={w => { setWay(w); save('healthweg', w); }} items={[['auto', 'Automatisch abziehen'], ['hand', 'Selbst abziehen']]} />
      {auto ? <p>{num(steps)} Schritte, gegangen {parts.map(p => `${clock(p.von)} bis ${clock(p.bis)}`).join(', ')} Uhr. Der Kurzbefehl zieht ab, was iPhone und Watch in dieser Zeit gezählt haben, und trägt nur den Rest ein.{parts.length > 1 && ' Schritte aus deinen Pausen bleiben, wie sie sind.'}</p>
        : <div className="form"><label>Schon von iPhone oder Watch gezählt<input inputMode="numeric" value={counted} placeholder="0" maxLength={6} onChange={e => setCounted(e.target.value.replace(/\D/g, ''))} /><small>Steht in Health unter Schritte. Vergleiche den Wert vor und nach dem Training, sonst zählen Schritte doppelt. Schritte aus Pausen rechnest du nicht mit.</small></label></div>}
      {auto ? <a className={'btn big' + (sent ? '' : ' main')} href={autoUrl(steps, parts)} onClick={hand}>Fehlende Schritte {sent ? 'noch einmal ' : ''}eintragen</a>
        : n > 0 ? <a className={'btn big' + (sent ? '' : ' main')} href={handUrl(n)} onClick={hand}>{num(n)} Schritte {sent ? 'noch einmal ' : ''}eintragen</a> : <p>Es fehlen keine Schritte.</p>}
      {sent && <p role="status">An den Kurzbefehl übergeben. Schau in Health nach, ob die Schritte da sind.</p>}
      {!auto && !today && <p>Das Training war nicht heute. Health trägt die Schritte trotzdem für heute ein.</p>}
      {auto && <p className="dim">Warte nach dem Training ein paar Minuten, bis die Watch ihre Schritte ans iPhone übertragen hat.</p>}
      <details key={way}><summary>Einmal einrichten</summary>{auto ? <><p>Öffne die App Kurzbefehle, tippe auf das Plus und füge diese Aktionen der Reihe nach hinzu. Je nach iOS heißen sie etwas anders.</p><ol>
        <li><b>Wörterbuch aus Eingabe abrufen.</b> Eingabe: „Kurzbefehleingabe“</li>
        <li><b>Wörterbuchwert abrufen.</b> Schlüssel: Abschnitte</li>
        <li><b>Mit jedem Objekt wiederholen.</b> Objekte: der Wert aus Schritt 2. Die Schritte 4 bis 11 gehören in diese Schleife.</li>
        <li><b>Wörterbuchwert abrufen.</b> Schlüssel: Von, aus „Wiederholungsobjekt“</li>
        <li><b>Wörterbuchwert abrufen.</b> Schlüssel: Bis, aus „Wiederholungsobjekt“</li>
        <li><b>Wörterbuchwert abrufen.</b> Schlüssel: Schritte, aus „Wiederholungsobjekt“</li>
        <li><b>Health-Messungen suchen.</b> Art ist „Schritte“, Startdatum liegt zwischen dem Wert aus Schritt 4 und dem aus Schritt 5.</li>
        <li><b>Statistik berechnen.</b> Summe der Health-Messungen</li>
        <li><b>Berechnen.</b> Wert aus Schritt 6 minus Summe</li>
        <li><b>Wenn</b> das Ergebnis größer als 0 ist:</li>
        <li><b>Health-Messung protokollieren.</b> Art „Schritte“, Wert: das Ergebnis, Datum: der Wert aus Schritt 5. Die Aktion muss zwischen „Wenn“ und „Sonst“ stehen.</li>
        <li>Nenne den Kurzbefehl genau „{AUTO}“.</li></ol></> : <ol>
        <li>Öffne die App Kurzbefehle und tippe auf das Plus.</li>
        <li>Füge die Aktion „Health-Messung protokollieren“ hinzu.</li>
        <li>Wähle als Art „Schritte“ und als Wert die Variable „Kurzbefehleingabe“.</li>
        <li>Nenne den Kurzbefehl genau „{HAND}“.</li></ol>}
        <p>Komm danach hierher zurück und tippe auf den Knopf. Beim ersten Mal fragt das iPhone nach der Erlaubnis.</p></details></>}
  </section>;
}
