import { useId } from 'react';
import { SCALE } from '../lib/workouts';
/** Vor dem Start alle Watt eines Trainings gemeinsam anpassen. 100 %: genau wie vorgesehen */
export function Intensity({ v, set, free }: { v: number; set: (v: number) => void; /** Es gibt Abschnitte, in denen der Trainer keine Watt hält */ free?: boolean }) {
  const id = useId(), [lo, hi] = SCALE, go = (n: number) => set(Math.min(hi, Math.max(lo, n)));
  return <div className="intensity"><label htmlFor={id}>Leistung</label>{v !== 100 && <button type="button" className="link" onClick={() => set(100)}>Zurück auf 100 %</button>}<output htmlFor={id}>{v} %</output>
    <div className="slide"><button type="button" className="btn" aria-label="1 Prozent weniger" disabled={v <= lo} onClick={() => go(v - 1)}>−</button><span><input id={id} type="range" min={lo} max={hi} step="1" value={v} aria-valuetext={`${v} Prozent`} onChange={e => go(+e.target.value)} /></span><button type="button" className="btn" aria-label="1 Prozent mehr" disabled={v >= hi} onClick={() => go(v + 1)}>+</button></div>
    <p className="dim">{v === 100 ? 'Alle Watt genau wie vorgesehen.' : `Alle Watt ${Math.abs(v - 100)} % ${v > 100 ? 'höher' : 'niedriger'} als vorgesehen.`}{free && ' In freien Abschnitten ändert sich nur der Richtwert.'}</p></div>;
}
