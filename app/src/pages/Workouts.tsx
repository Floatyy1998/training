import { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { account, failText } from '../lib/data';
import { session } from '../lib/session';
import { useStore } from '../lib/store';
import { time } from '../lib/format';
import { bestAvg, normalized, tss, zoneColor, ZONES } from '../lib/metrics';
import { parseTime, PARTS, totalTime, unfold, type Block, type Workout } from '../lib/workouts';
import { zone2 } from '../lib/zone2';
import { z2Minutes, Zone2Setup } from '../components/Zone2';
import { Num } from '../components/Num';
import { Confirm, Icon, Note } from '../components/ui';
const MAX = 2000, clone = (b: Block[]) => b.map(z => [...z] as Block), uid = () => crypto.randomUUID().slice(0, 12);

/** Pulsgeregeltes Training für Rad und Laufband */
function TrueZone2() {
  const nav = useNavigate(), [m, setM] = useState(z2Minutes), go = (sport: 'bike' | 'run') => { if (session.sport !== sport) { session.setSport(sport); session.setRoute(null); } session.setWorkout(zone2(sport, session.settings.ftp, m)); nav('/fahren'); };
  return <section className="z2card"><h2>True Zone 2</h2><p>Lange und locker, für die Grundlagenausdauer. Dein Puls regelt mit: Kommt er in die Nähe von Zone 3, sinken auf dem Rad die Watt, auf dem Laufband das Tempo. Danach geht es wieder zurück, nie über den Startwert.</p>
    <Zone2Setup sport={null} minutes={m} set={setM} /><p className="dim">Du brauchst einen Pulsgurt oder eine Uhr, die den Puls sendet.</p>
    <div className="row"><button className="btn main big" onClick={() => go('bike')}><Icon n="bike" />Auf dem Rad</button><button className="btn main big" onClick={() => go('run')}><Icon n="run" />Auf dem Laufband</button></div></section>;
}

export function Workouts() {
  const a = useStore(account), s = useStore(session), nav = useNavigate(), ftp = s.settings.ftp, [id, setId] = useState<string | null>(null), [err, setErr] = useState('');
  const cur = a.workouts.find(w => w.id === id) ?? a.workouts[0] ?? null, [draft, setDraft] = useState<Workout | null>(cur), [past, setPast] = useState<Block[][]>([]), [sel, setSel] = useState(0);
  const dirty = useRef<Workout | null>(null), timer = useRef(0), box = useRef<HTMLDivElement>(null);
  const drag = useRef<{ x: number; y: number; wide: boolean; j: number; k: number; s: number; w: number; px: number; ph: number; hi: number; from: Block[] } | null>(null), [scale, setScale] = useState<number | null>(null);
  const flush = () => { clearTimeout(timer.current); const w = dirty.current; dirty.current = null; if (w) account.saveWorkout(w).catch(e => setErr('Nicht gespeichert: ' + failText(e))); };
  useEffect(() => { if (!dirty.current) setDraft(cur); }, [cur?.id, JSON.stringify(cur?.b), cur?.name]);
  useEffect(() => { setPast([]); setSel(0); }, [cur?.id]);
  useEffect(() => flush, []);
  const keep = (w: Workout) => { setDraft(w); dirty.current = w; clearTimeout(timer.current); timer.current = window.setTimeout(flush, 700); };
  const edit = (f: (b: Block[]) => void) => { if (!draft) return; const b = clone(draft.b); setPast(p => [...p.slice(-60), draft.b]); f(b); keep({ ...draft, b }); };
  const open = (w: string) => { flush(); setId(w); };
  const add = (name: string, b: Block[]) => { flush(); const w = { id: uid(), name, b }; account.saveWorkout(w).catch(e => setErr(failText(e))); setDraft(w); setId(w.id); };
  const r5 = (f: number) => Math.round(ftp * f / 5) * 5;
  if (!draft) return <main className="page"><h1>Trainings</h1><TrueZone2 /><h2>Watt-Pläne fürs Rad</h2><button className="btn main big" onClick={() => add('Neues Training', [[1, 600, r5(.55), 0, r5(.5)]])}>Neues Training anlegen</button><Note bad>{err}</Note></main>;
  const steps = unfold(draft.b), sum = totalTime(steps), hi = scale ?? Math.max(ftp * 1.3, ...steps.map(z => z.w * 1.12)), secs = steps.flatMap(z => Array<number>(Math.min(z.s, 36000)).fill(z.w)), np = sum < 40000 ? normalized(secs) : 0;
  const down = (e: React.PointerEvent, i: number) => { e.preventDefault(); const z = steps[i], q = e.currentTarget.getBoundingClientRect(), b = box.current!; setSel(z.j); b.setPointerCapture(e.pointerId); drag.current = { x: e.clientX, y: e.clientY, wide: e.clientX > q.right - (q.width > 26 ? 12 : q.width * .4), j: z.j, k: z.part, s: z.s, w: z.w, px: b.clientWidth / (sum || 1), ph: b.clientHeight / hi, hi, from: draft.b }; };
  const move = (e: React.PointerEvent) => { const d = drag.current; if (!d) return; const dx = e.clientX - d.x, dy = d.y - e.clientY; if (Math.abs(d.wide ? dx : dy) < 4) return; const v = d.wide ? Math.min(35995, Math.max(15, Math.round((d.s + dx / d.px) / 15) * 15)) : Math.min(MAX, Math.max(0, Math.round((d.w + dy / d.ph) / 5) * 5)), b = clone(draft.b); b[d.j][d.wide ? d.k : d.k + 1] = v; setScale(Math.max(d.hi, v * 1.05)); keep({ ...draft, b }); };
  const up = () => { const d = drag.current; drag.current = null; setScale(null); if (d && draft.b !== d.from) setPast(p => [...p.slice(-60), d.from]); };
  let x = 0;
  return <main className="page"><h1>Trainings</h1><TrueZone2 /><div className="titlerow"><h2>Watt-Pläne fürs Rad</h2><button className="btn main big" disabled={!draft.b.length} onClick={() => { flush(); session.setSport('bike'); session.setWorkout(draft); nav('/fahren'); }}>Diesen Plan fahren</button></div>
    <div className="wbar"><label>Plan<select value={draft.id} onChange={e => open(e.target.value)}>{!a.workouts.some(w => w.id === draft.id) && <option value={draft.id}>{draft.name}</option>}{a.workouts.map(w => <option key={w.id} value={w.id}>{w.id === draft.id ? draft.name : w.name}</option>)}</select></label><label className="grow">Name<input value={draft.name} maxLength={40} onChange={e => keep({ ...draft, name: e.target.value })} onBlur={e => { if (!e.target.value.trim()) keep({ ...draft, name: 'Ohne Namen' }); }} /></label>
      <div className="row"><button className="btn" onClick={() => add('Neues Training', [[1, 600, r5(.55), 0, r5(.5)]])}>Neu</button><button className="btn" onClick={() => add((draft.name + ' Kopie').slice(0, 40), clone(draft.b))}>Kopieren</button><button className="btn" disabled={!past.length} onClick={() => { keep({ ...draft, b: past[past.length - 1] }); setPast(past.slice(0, -1)); }}>Rückgängig</button><Confirm className="btn" ask="Wirklich löschen?" run={() => { clearTimeout(timer.current); dirty.current = null; const next = a.workouts.find(w => w.id !== draft.id) ?? null; account.deleteWorkout(draft.id).catch(e => setErr(failText(e))); setId(next?.id ?? null); setDraft(next); }}>Löschen</Confirm></div></div>
    <Note bad>{err}</Note>
    <dl className="figs wide"><div className="fig"><dt>Dauer</dt><dd>{time(sum)}</dd></div><div className="fig"><dt>Watt im Schnitt</dt><dd>{Math.round(steps.reduce((q, z) => q + z.s * z.w, 0) / (sum || 1))}</dd></div><div className="fig"><dt>Belastung</dt><dd>{Math.round(tss(sum, np, ftp))}</dd></div><div className="fig"><dt>Beste 5 Minuten</dt><dd>{Math.round(bestAvg(secs, 300))} <small>W</small></dd></div><Num label="Deine FTP" v={ftp} lo={50} hi={600} set={v => account.saveSettings({ ftp: v }).catch(e => setErr(failText(e)))} /></dl>
    <div ref={box} className="canvas" onPointerMove={move} onPointerUp={up} onPointerCancel={up}>{steps.map((z, i) => { const l = x; x += z.s; return <i key={i} className={z.j === sel ? 'sel' : ''} onPointerDown={e => down(e, i)} style={{ left: l / sum * 100 + '%', width: `calc(${z.s / sum * 100}% - 2px)`, height: Math.max(3, z.w / hi * 100) + '%', background: zoneColor(z.w, ftp) }}>{z.s / sum > .045 && z.w / hi > .14 && <span>{z.w}</span>}</i>; })}<u style={{ bottom: ftp / hi * 100 + '%' }}><span>FTP {ftp}</span></u></div>
    <p className="dim">Zieh einen Balken hoch oder runter, um die Watt zu ändern, oder am rechten Rand für die Dauer. Die Farben zeigen die Belastung im Verhältnis zu deiner FTP, also der Leistung, die du etwa eine Stunde halten kannst.</p>
    <ul className="legend">{ZONES.map(z => <li key={z[1]}><i style={{ background: z[1] }} />{z[2]}</li>)}</ul>
    <ol className="blocks">{draft.b.map((z, j) => <li key={j} className={j === sel ? 'sel' : ''} onClick={() => setSel(j)}>
      <div className="times"><button aria-label="Einmal weniger" disabled={z[0] <= 1} onClick={() => edit(b => { b[j][0]--; })}>−</button><b>{z[0]} ×</b><button aria-label="Einmal mehr" disabled={z[0] >= 99} onClick={() => edit(b => { b[j][0]++; })}>+</button></div>
      <Part name={z[3] ? 'Belastung' : 'Fahren'} s={z[1]} w={z[2]} ftp={ftp} set={(k, v) => edit(b => { b[j][k ? 2 : 1] = v; })} />
      {z[3] ? <Part name="Erholung" s={z[3]} w={z[4]} ftp={ftp} set={(k, v) => edit(b => { b[j][k ? 4 : 3] = v; })} drop={() => edit(b => { b[j][3] = 0; })} /> : <button className="addrest" onClick={() => edit(b => { b[j][3] = 60; b[j][4] = r5(.5); })}>Erholung hinzufügen</button>}
      <div className="tools"><button aria-label="Block nach vorn" disabled={!j} onClick={e => { e.stopPropagation(); edit(b => { [b[j], b[j - 1]] = [b[j - 1], b[j]]; }); setSel(j - 1); }}>↑</button><button aria-label="Block nach hinten" disabled={j === draft.b.length - 1} onClick={e => { e.stopPropagation(); edit(b => { [b[j], b[j + 1]] = [b[j + 1], b[j]]; }); setSel(j + 1); }}>↓</button><button aria-label="Block kopieren" onClick={() => edit(b => { b.splice(j + 1, 0, [...z] as Block); })}>⧉</button><button aria-label="Block löschen" onClick={() => edit(b => { b.splice(j, 1); })}>×</button></div></li>)}</ol>
    <div className="row parts">{PARTS.map(([name, n, d, f, p]) => <button key={name} className="btn" onClick={() => { edit(b => { b.push([n, d, r5(f), p, r5(.5)]); }); setSel(draft.b.length); }}><i style={{ background: ZONES.find(q => f <= q[0])![1] }} />{name}</button>)}</div>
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
