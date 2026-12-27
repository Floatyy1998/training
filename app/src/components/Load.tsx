import { useRef } from 'react';
/** Grobe Einordnung für ein einzelnes Training: bis zu diesem Wert */
const LEVELS: [number, string, string][] = [[50, 'unter 50', 'Leicht, am nächsten Tag kaum zu spüren'], [100, '50 bis 99', 'Ordentliches Training'], [150, '100 bis 149', 'Hart, danach besser ein ruhiger Tag'], [Infinity, 'ab 150', 'Sehr hart, die Müdigkeit kann mehrere Tage anhalten']];
/** Kennzahl Belastung. Antippen erklärt, was sie bedeutet */
export function Load({ v }: { v: number }) {
  const box = useRef<HTMLDialogElement>(null), mine = LEVELS.findIndex(l => v < l[0]);
  return <div className="fig load"><dt><button type="button" aria-haspopup="dialog" onClick={() => box.current?.showModal()}>Belastung (TSS)<i aria-hidden="true">?</i></button></dt><dd>{v}</dd>
    <dialog ref={box} aria-label="Was heißt Belastung?" onClick={e => { if (e.target === e.currentTarget) e.currentTarget.close(); }}><div>
      <h2>Was heißt Belastung?</h2><p>Sie zeigt, wie anstrengend ein Training insgesamt ist, berechnet aus Dauer und Watt. Eine Stunde genau an deiner FTP ergibt 100. Andere Apps nennen den Wert TSS, das steht für Training Stress Score.</p>
      <ul>{LEVELS.map(([, range, text], i) => <li key={range} aria-current={i === mine || undefined}><b>{range}</b><span>{text}{i === mine && <small>Dieses Training: {v}</small>}</span></li>)}</ul>
      <p className="dim">Die Einteilung ist ein grober Richtwert. Sie passt nur, wenn deine FTP stimmt.</p><button type="button" className="btn main" onClick={() => box.current?.close()}>Schließen</button></div></dialog></div>;
}
