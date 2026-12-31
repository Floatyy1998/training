import { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { km, num } from '../lib/format';
import { activeKcal, autoUrl, distUrl, HAND, handUrl, isIphone, KCAL, kcalUrl, missing } from '../lib/health';
import type { Part } from '../lib/parts';
import { session } from '../lib/session';
import { load, save } from '../lib/store';
import { Seg } from './ui';

type Way = 'auto' | 'hand';
type KWay = 'nein' | 'ja';
const clock = (ms: number) => new Date(ms).toLocaleTimeString('de-DE', { hour: '2-digit', minute: '2-digit' });
const Setup = ({ tab }: { tab: 'steps' | 'dist' }) => <Link to="/kurzbefehle" state={{ from: useLocation().pathname, tab }}>Beim ersten Mal: Kurzbefehl einrichten</Link>;
/** Schritte eines Trainings an Apple Health übergeben */
export function Health({ id, steps, parts }: { id: string; steps: number; parts: Part[] }) {
  const [way, setWay] = useState<Way>(() => load<Way>('healthweg', 'auto')), [counted, setCounted] = useState(''), [sent, setSent] = useState(() => load<string[]>('health', []).includes(id));
  const auto = way === 'auto', n = missing(steps, +counted), today = new Date(parts[0].von).toDateString() === new Date().toDateString();
  const hand = () => { save('health', [...load<string[]>('health', []).filter(x => x !== id), id].slice(-300)); setSent(true); };
  if (/Android/.test(navigator.userAgent)) return null;
  return <section className="health steps"><h2>Schritte in Apple Health</h2>
    {!isIphone() ? <p>Öffne dieses Training auf deinem iPhone. Dort trägst du die Schritte mit einem Knopf in Health ein.</p> : <>
      <Seg<Way> label="Schon gezählte Schritte" value={way} set={w => { setWay(w); save('healthweg', w); }} items={[['auto', 'Automatisch abziehen'], ['hand', 'Selbst abziehen']]} />
      {auto ? <p>{num(steps)} Schritte, gegangen {parts.map(p => `${clock(p.von)} bis ${clock(p.bis)}`).join(', ')} Uhr. Der Kurzbefehl zieht ab, was iPhone und Watch in dieser Zeit gezählt haben, und trägt nur den Rest ein.{parts.length > 1 && ' Schritte aus deinen Pausen bleiben, wie sie sind.'}</p>
        : <div className="form"><label>Schon von iPhone oder Watch gezählt<input inputMode="numeric" value={counted} placeholder="0" maxLength={6} onChange={e => setCounted(e.target.value.replace(/\D/g, ''))} /><small>Steht in Health unter Schritte. Vergleiche den Wert vor und nach dem Training, sonst zählen Schritte doppelt. Schritte aus Pausen rechnest du nicht mit.</small></label></div>}
      {auto ? <a className={'btn big' + (sent ? '' : ' main')} href={autoUrl(steps, parts)} onClick={hand}>Fehlende Schritte {sent ? 'noch einmal ' : ''}eintragen</a>
        : n > 0 ? <a className={'btn big' + (sent ? '' : ' main')} href={handUrl(n)} onClick={hand}>{num(n)} Schritte {sent ? 'noch einmal ' : ''}eintragen</a> : <p>Es fehlen keine Schritte.</p>}
      {sent && <p role="status">An den Kurzbefehl übergeben. Schau in Health nach, ob die Schritte da sind. Trägst du noch einmal ein, lösch dort vorher den alten Eintrag, sonst zählt er doppelt. Er steht bei 5 Uhr.</p>}
      {!auto && !today && <p>Das Training war nicht heute. Health trägt die Schritte trotzdem für heute ein.</p>}
      {auto && <p className="dim">Warte nach dem Training ein paar Minuten, bis die Watch ihre Schritte ans iPhone übertragen hat. Tippe nur einmal, sonst zählt es doppelt.</p>}
      {auto ? <Setup tab="steps" /> : <details><summary>Einmal einrichten</summary><ol>
        <li>Öffne die App Kurzbefehle und tippe auf das Plus.</li>
        <li>Füge die Aktion „Health-Messung protokollieren“ hinzu.</li>
        <li>Wähle als Art „Schritte“ und als Wert die Variable „Kurzbefehleingabe“.</li>
        <li>Nenne den Kurzbefehl genau „{HAND}“.</li></ol>
        <p>Komm danach hierher zurück und tippe auf den Knopf. Beim ersten Mal fragt das iPhone nach der Erlaubnis.</p></details>}</>}
  </section>;
}
/** Gelaufene Strecke an Apple Health übergeben. Der Kurzbefehl zieht ab, was iPhone und Watch schon gemessen haben */
export function Distance({ id, dist, parts }: { id: string; dist: number; parts: Part[] }) {
  const [sent, setSent] = useState(() => load<string[]>('healthkm', []).includes(id));
  const hand = () => { save('healthkm', [...load<string[]>('healthkm', []).filter(x => x !== id), id].slice(-300)); setSent(true); };
  if (/Android/.test(navigator.userAgent)) return null;
  return <section className="health dist"><h2>Strecke in Apple Health</h2>
    {!isIphone() ? <p>Öffne dieses Training auf deinem iPhone. Dort trägst du die Kilometer mit einem Knopf in Health ein.</p> : <>
      <p>{km(dist, 2)} km. Der Kurzbefehl zieht ab, was iPhone und Watch in dieser Zeit schon gemessen haben, und trägt nur den Rest ein.</p>
      <a className={'btn big' + (sent ? '' : ' main')} href={distUrl(dist, parts)} onClick={hand}>Fehlende Strecke {sent ? 'noch einmal ' : ''}eintragen</a>
      {sent && <p role="status">An den Kurzbefehl übergeben. Schau in Health nach, ob die Kilometer da sind. Trägst du noch einmal ein, lösch dort vorher den alten Eintrag, sonst zählt er doppelt. Er steht bei 5 Uhr.</p>}
      <Setup tab="dist" /></>}
  </section>;
}
/** Verbrannte Kalorien an Apple Health übergeben, von dort liest sie zum Beispiel Yazio. Einen Abgleich wie bei den Schritten gibt es nicht: Die Watch schreibt am Tag tausende Einträge, und der Kurzbefehl braucht Minuten, um sie zu prüfen. Darum fragt die App, ob die Watch dabei war */
export function Kcal({ id, kcal, dur, start }: { id: string; kcal: number; dur: number; start: number }) {
  const [watch, setWatch] = useState<KWay>(() => load<KWay>('healthkcalwatch', 'nein')), [sent, setSent] = useState(() => load<string[]>('healthkcal', []).includes(id));
  const active = activeKcal(kcal, dur, session.settings.weight), today = new Date(start).toDateString() === new Date().toDateString();
  const hand = () => { save('healthkcal', [...load<string[]>('healthkcal', []).filter(x => x !== id), id].slice(-300)); setSent(true); };
  if (/Android/.test(navigator.userAgent)) return null;
  return <section className="health kcal"><h2>Kalorien in Apple Health</h2>
    {!isIphone() ? <p>Öffne dieses Training auf deinem iPhone. Dort trägst du die Kalorien mit einem Knopf in Health ein. Apps wie Yazio lesen sie von dort.</p> : <>
      <p>{num(active)} kcal durch das Training. Was dein Körper auch in Ruhe verbraucht, ist schon abgezogen.</p>
      <Seg<KWay> label="Apple Watch beim Training getragen" value={watch} set={w => { setWatch(w); save('healthkcalwatch', w); }} items={[['nein', 'Nein'], ['ja', 'Ja']]} />
      {watch === 'ja' ? <p>Dann hat die Watch ihre Kalorien für diese Zeit schon selbst in Health eingetragen. Trag hier nichts ein, sonst zählen sie doppelt.</p> : <>
        {active <= 0 ? <p>Es fehlen keine Kalorien.</p> : <a className={'btn big' + (sent ? '' : ' main')} href={kcalUrl(active)} onClick={hand}>{num(active)} kcal {sent ? 'noch einmal ' : ''}eintragen</a>}
        {sent && <p role="status">An den Kurzbefehl übergeben. Schau in Health nach, ob die Kalorien da sind.</p>}
        {!today && <p>Das Training war nicht heute. Health trägt die Kalorien trotzdem für heute ein.</p>}
        <details><summary>Einmal einrichten</summary><ol>
          <li>Öffne die App Kurzbefehle und tippe auf das Plus.</li>
          <li>Füge die Aktion „Health-Messung protokollieren“ hinzu.</li>
          <li>Wähle als Typ „Aktivitätsenergie“ und als Wert die Variable „Kurzbefehleingabe“. Dahinter muss kcal stehen, das Datum bleibt leer.</li>
          <li>Nenne den Kurzbefehl genau „{KCAL}“.</li></ol>
          <p>Komm danach hierher zurück und tippe auf den Knopf. Beim ersten Mal fragt das iPhone nach der Erlaubnis.</p></details></>}</>}
  </section>;
}
