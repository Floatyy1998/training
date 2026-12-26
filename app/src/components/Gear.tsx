import { RATIOS } from '../lib/gears';
import { num } from '../lib/format';

/** Aktueller Gang als Zahl und als Treppe von leicht nach schwer */
export function Gear({ gear }: { gear: number }) {
  return <p className="gear" aria-label={`Gang ${gear} von ${RATIOS.length}, Übersetzung ${num(RATIOS[gear - 1], 2)}`}><b key={gear}>Gang {gear}</b>
    <span aria-hidden="true">{RATIOS.map((r, i) => <i key={r} data-on={i + 1 === gear || undefined} data-in={i + 1 < gear || undefined} style={{ height: 22 + 78 * i / (RATIOS.length - 1) + '%' }} />)}</span></p>;
}
