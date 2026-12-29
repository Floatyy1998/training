import { useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { account, failText } from '../lib/data';
import { session } from '../lib/session';
import { useStore } from '../lib/store';
import { time } from '../lib/format';
import { avg, normalized, tss, zoneColor, ZONES } from '../lib/metrics';
import { parseTime, PARTS, perSecond, totalTime, unfold, type Block } from '../lib/workouts';
import { Load } from '../components/Load';
import { Num } from '../components/Num';
import { Confirm, Fig, Note } from '../components/ui';
import { Start } from './Workouts';
const MAX = 2000, clone = (b: Block[]) => b.map(z => [...z] as Block), r5 = (ftp: number, f: number) => Math.round(ftp * f / 5) * 5;
type Draft = { name: string; b: Block[] };
const fresh = (ftp: number): Draft => ({ name: '', b: [[1, 600, r5(ftp, .55), 0, r5(ftp, .5)], [1, 300, r5(ftp, .45), 0, r5(ftp, .5)]] });
// Gespeichert wird noch nicht. Der Entwurf bleibt aber, solange die Seite offen ist, auch über das Training hinweg
let kept: Draft | null = null;

export function Create() {
  const a = useStore(account), ftp = useStore(session).settings.ftp, [draft, setDraft] = useState<Draft>(() => kept ?? fresh(ftp)), [past, setPast] = useState<Block[][]>([]), [sel, setSel] = useState(0), [err, setErr] = useState('');
  const box = useRef<HTMLDivElement>(null), drag = useRef<{ x: number; y: number; wide: boolean; j: number; k: number; s: number; w: number; px: number; ph: number; hi: number; from: Block[] } | null>(null), [scale, setScale] = useState<number | null>(null);
  const keep = (d: Draft) => { kept = d; setDraft(d); }, edit = (f: (b: Block[]) => void) => { const b = clone(draft.b); setPast(p => [...p.slice(-60), draft.b]); f(b); keep({ ...draft, b }); }, take = (d: Draft) => { setPast([]); setSel(0); keep(d); };
  const steps = unfold(draft.b), sum = totalTime(steps), hi = scale ?? Math.max(ftp * 1.3, ...steps.map(z => z.w * 1.12)), sec = perSecond(steps), np = sum < 40000 ? normalized(sec) : 0;
  const down = (e: React.PointerEvent, i: number) => { e.preventDefault(); const z = steps[i], q = e.currentTarget.getBoundingClientRect(), b = box.current!; setSel(z.j); b.setPointerCapture(e.pointerId); drag.current = { x: e.clientX, y: e.clientY, wide: e.clientX > q.right - (q.width > 26 ? 12 : q.width * .4), j: z.j, k: z.part, s: z.s, w: z.w, px: b.clientWidth / (sum || 1), ph: b.clientHeight / hi, hi, from: draft.b }; };
  const move = (e: React.PointerEvent) => { const d = drag.current; if (!d) return; const dx = e.clientX - d.x, dy = d.y - e.clientY; if (Math.abs(d.wide ? dx : dy) < 4) return; const v = d.wide ? Math.min(35995, Math.max(15, Math.round((d.s + dx / d.px) / 15) * 15)) : Math.min(MAX, Math.max(0, Math.round((d.w + dy / d.ph) / 5) * 5)), b = clone(draft.b); b[d.j][d.wide ? d.k : d.k + 1] = v; setScale(Math.max(d.hi, v * 1.05)); keep({ ...draft, b }); };
  const up = () => { const d = drag.current; drag.current = null; setScale(null); if (d && draft.b !== d.from) setPast(p => [...p.slice(-60), d.from]); };
  const at = Math.min(sel + 1, draft.b.length); let x = 0;
  return <main className="page"><div><Link to="/trainings" className="back">Alle Kategorien</Link><div className="titlerow"><h1>Eigenes Training</h1><Start off={!draft.b.length} w={() => ({ id: 'eigenes', name: draft.name.trim() || 'Eigenes Training', b: clone(draft.b) })} /></div></div>
    <p className="dim">Speichern geht noch nicht. Dein Plan bleibt, bis du die Seite schließt oder neu lädst.</p>
    <div className="wbar"><label className="grow">Name<input value={draft.name} placeholder="Eigenes Training" maxLength={40} onChange={e => keep({ ...draft, name: e.target.value })} /></label>
      {a.workouts.length > 0 && <label>Früher gespeichert<select value="" onChange={e => { const w = a.workouts.find(q => q.id === e.target.value); if (w) take({ name: w.name, b: clone(w.b) }); }}><option value="">Plan laden</option>{a.workouts.map(w => <option key={w.id} value={w.id}>{w.name}, {time(totalTime(unfold(w.b)))}</option>)}</select></label>}
      <div className="row"><button className="btn" disabled={!past.length} onClick={() => { keep({ ...draft, b: past[past.length - 1] }); setPast(past.slice(0, -1)); }}>Rückgängig</button><Confirm className="btn" ask="Alles verwerfen?" run={() => take(fresh(ftp))}>Neu anfangen</Confirm></div></div>
    <Note bad>{err}</Note>
    <dl className="figs wide"><Fig k="Dauer" v={time(sum)} /><Fig k="Watt im Schnitt" v={Math.round(avg(sec))} /><Load v={Math.round(tss(sum, np, ftp))} /><Num label="Deine FTP" unit="W" v={ftp} lo={50} hi={600} set={v => account.saveSettings({ ftp: v }).catch(e => setErr(failText(e)))} /></dl>
    <section><div ref={box} className="canvas" onPointerMove={move} onPointerUp={up} onPointerCancel={up}>{steps.map((z, i) => { const l = x; x += z.s; return <i key={i} className={z.j === sel ? 'sel' : ''} onPointerDown={e => down(e, i)} style={{ left: l / sum * 100 + '%', width: `calc(${z.s / sum * 100}% - 2px)`, height: Math.max(3, z.w / hi * 100) + '%', background: zoneColor(z.w, ftp) }}>{z.s / sum > .045 && z.w / hi > .14 && <span>{z.w}</span>}</i>; })}<u style={{ bottom: ftp / hi * 100 + '%' }}><span>FTP {ftp}</span></u></div>
      <p className="dim">Zieh einen Balken hoch oder runter für die Watt, am rechten Rand für die Dauer.</p>
      <ul className="legend">{ZONES.map(z => <li key={z[1]}><i style={{ background: z[1] }} />{z[2]}</li>)}</ul></section>
    <section><h2>Block hinzufügen</h2><div className="row parts">{PARTS.map(([name, n, d, f, p]) => <button key={name} className="btn" onClick={() => { edit(b => { b.splice(at, 0, [n, d, r5(ftp, f), p, r5(ftp, .5)]); }); setSel(at); }}><i style={{ background: ZONES.find(q => f <= q[0])![1] }} />{name}</button>)}</div>{draft.b.length > 0 && <p className="dim">Er kommt hinter den markierten Block.</p>}</section>
    <ol className="blocks">{draft.b.map((z, j) => <li key={j} className={j === sel ? 'sel' : ''} onClick={() => setSel(j)}>
      <div className="times"><button aria-label="Einmal weniger" disabled={z[0] <= 1} onClick={() => edit(b => { b[j][0]--; })}>−</button><b>{z[0]} ×</b><button aria-label="Einmal mehr" disabled={z[0] >= 99} onClick={() => edit(b => { b[j][0]++; })}>+</button></div>
      <Part name={z[3] ? 'Belastung' : 'Fahren'} s={z[1]} w={z[2]} ftp={ftp} set={(k, v) => edit(b => { b[j][k ? 2 : 1] = v; })} />
      {z[3] ? <Part name="Erholung" s={z[3]} w={z[4]} ftp={ftp} set={(k, v) => edit(b => { b[j][k ? 4 : 3] = v; })} drop={() => edit(b => { b[j][3] = 0; })} /> : <button className="addrest" onClick={() => edit(b => { b[j][3] = 60; b[j][4] = r5(ftp, .5); })}>Erholung hinzufügen</button>}
      <div className="tools"><button aria-label="Block nach vorn" disabled={!j} onClick={e => { e.stopPropagation(); edit(b => { [b[j], b[j - 1]] = [b[j - 1], b[j]]; }); setSel(j - 1); }}>↑</button><button aria-label="Block nach hinten" disabled={j === draft.b.length - 1} onClick={e => { e.stopPropagation(); edit(b => { [b[j], b[j + 1]] = [b[j + 1], b[j]]; }); setSel(j + 1); }}>↓</button><button aria-label="Block kopieren" onClick={() => edit(b => { b.splice(j + 1, 0, [...z] as Block); })}>⧉</button><button aria-label="Block löschen" onClick={e => { e.stopPropagation(); edit(b => { b.splice(j, 1); }); setSel(Math.max(0, j - 1)); }}>×</button></div></li>)}</ol>
  </main>;
}
function Part({ name, s, w, ftp, set, drop }: { name: string; s: number; w: number; ftp: number; set: (watt: boolean, v: number) => void; drop?: () => void }) {
  return <div className="part" style={{ background: zoneColor(w, ftp) }}><span>{name}</span><Cell label={name + ' Dauer'} text={time(s)} parse={parseTime} lo={name === 'Erholung' ? 1 : 5} hi={35999} v={s} by={15} set={v => set(false, v)} /><Cell label={name + ' Watt'} text={String(w)} parse={t => /^\d{1,4}$/.test(t.trim()) ? +t : null} lo={0} hi={MAX} v={w} by={5} set={v => set(true, v)} />W{drop && <button aria-label="Erholung entfernen" onClick={drop}>×</button>}</div>;
}
function Cell({ label, text, parse, lo, hi, v, by, set }: { label: string; text: string; parse: (t: string) => number | null; lo: number; hi: number; v: number; by: number; set: (v: number) => void }) {
  const [t, setT] = useState<string | null>(null), ok = (n: number | null): n is number => n !== null && n >= lo && n <= hi;
  const done = () => { if (t === null) return; const n = parse(t); if (ok(n) && n !== v) set(n); setT(null); };
  return <input aria-label={label} value={t ?? text} aria-invalid={t !== null && !ok(parse(t))} onFocus={e => e.target.select()} onChange={e => setT(e.target.value)} onBlur={done} onKeyDown={e => { if (e.key === 'Enter') e.currentTarget.blur(); const d = e.key === 'ArrowUp' ? by : e.key === 'ArrowDown' ? -by : 0; if (d) { e.preventDefault(); setT(null); set(Math.min(hi, Math.max(lo, (t !== null ? parse(t) ?? v : v) + d))); } }} />;
}
