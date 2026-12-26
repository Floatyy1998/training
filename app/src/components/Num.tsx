import { useState } from 'react';
/** Mit `clear` darf das Feld auch leer sein */
export function Num({ label, v, lo, hi, set, unit, clear }: { label: string; v: number | null; lo: number; hi: number; set: (v: number) => void; unit?: string; clear?: () => void }) {
  const [t, setT] = useState<string | null>(null), none = t === null ? v === null : !!clear && !t.trim(), n = t === null ? v ?? NaN : +t.replace(',', '.'), bad = !none && !(n >= lo && n <= hi);
  return <label className="numfield"><span>{label}</span><span><input inputMode="decimal" value={t ?? String(v ?? '').replace('.', ',')} aria-invalid={bad} onFocus={e => e.target.select()} onChange={e => setT(e.target.value)} onBlur={() => { if (none) { if (v !== null) clear?.(); } else if (!bad && n !== v) set(n); setT(null); }} onKeyDown={e => { if (e.key === 'Enter') e.currentTarget.blur(); }} />{unit}</span>{bad && <small role="alert">{lo} bis {hi}</small>}</label>;
}
