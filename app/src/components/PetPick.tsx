import { weltdatei } from '../welt/weltquelle';
import { useEffect, useRef, useState } from 'react';
import { account, failText, petHint } from '../lib/data';
import { session } from '../lib/session';
import { useStore } from '../lib/store';
import { ARTEN, ART_NAME, BAENDER, LAMAFARBEN, NAME_MAX, RASSEN, nameRein, standard, tierbild, tierwahl, type Begleittier, type Haustier } from '../lib/tierwahl';
import { Note, Seg } from './ui';

// Vierzehn Felle als kleine Bilder: drei nebeneinander auf dem Handy, sieben auf dem großen Bildschirm
const FELLE = { gridTemplateColumns: 'repeat(auto-fill,minmax(94px,1fr))', gap: 8, marginTop: 8 } as const, FELLKNOPF = { fontSize: 15, fontWeight: 560, paddingBottom: 8 } as const;

/** Tierauswahl vor dem Start: erst das Kästchen, dann Tier, Fell, Name und Leine. Einzige Stelle, an der man das einstellt */
export function PetPick() {
  const s = useStore(session); useStore(tierwahl); const key = s.route?.key, hint = petHint(key), w = tierwahl.wahl(s.settings, key, hint), t = w.tier, [err, setErr] = useState(''), [name, setName] = useState(t.name);
  // Beim Tippen nicht jeden Buchstaben einzeln ins Konto schreiben, beim Verlassen der Seite aber nichts verlieren
  const late = useRef<ReturnType<typeof setTimeout> | null>(null), keep = () => { if (late.current) { clearTimeout(late.current); late.current = null; account.saveSettings({}).catch(e => setErr(failText(e))); } };
  const put = (on: boolean, tier: Begleittier) => { const m = tierwahl.setze({ on, tier }, key, hint); if (!m) return; setErr(''); session.setSettings(m); if (late.current) clearTimeout(late.current); late.current = setTimeout(keep, 900); };
  useEffect(() => () => { if (late.current) { clearTimeout(late.current); account.saveSettings({}).catch(() => {}); } }, []);
  useEffect(() => { if (nameRein(name) !== t.name) setName(t.name); }, [t.name, key]);
  // Jedes Tier merkt sich sein Fell, solange die Seite offen ist. Name und Leine bleiben beim Wechsel
  const fell = useRef<Partial<Record<Haustier, string>>>({}); fell.current[t.art] = t.variante;
  const art = (a: Haustier) => put(true, { ...t, art: a, variante: fell.current[a] ?? standard(a).variante });
  const [rasse, farbe] = t.variante.split('-'), r = t.art === 'hund' ? RASSEN.find(x => x.id === rasse) ?? RASSEN[0] : null, bild = (a: Haustier) => tierbild({ art: a, variante: a === t.art ? t.variante : fell.current[a] ?? standard(a).variante });
  return <section className="pet">
    <label className="check"><input type="checkbox" checked={w.on} onChange={e => put(e.target.checked, t)} /><span><b>Mit Tier unterwegs</b><small>{hint === 'lama' ? 'Diese Strecke ist eine Lama-Wanderung, deshalb ist das Lama schon ausgewählt. Du kannst das ändern.' : 'Ein Hund, ein Lama, eine Giraffe oder ein Elefant begleitet dich an der Leine.'}</small></span></label>
    {w.on && <div className="petopts">
      <div className="petkinds" role="group" aria-label="Tier">{ARTEN.map(a => <button key={a} type="button" aria-pressed={a === t.art} onClick={() => art(a)}><img crossOrigin="anonymous" src={weltdatei(bild(a))} alt="" width="320" height="240" onError={e => { e.currentTarget.style.visibility = 'hidden'; }} onLoad={e => { e.currentTarget.style.visibility = ''; }} /><b>{ART_NAME[a]}</b></button>)}</div>
      <div className="petmore">
        {r && RASSEN.length > 1 && <div className="field">Rasse<Seg label="Rasse" value={r.id} set={v => put(true, { ...t, variante: `${v}-${RASSEN.find(x => x.id === v)!.farben[0].id}` })} items={RASSEN.map(x => [x.id, x.name])} /></div>}
        {r && <div className="field">{RASSEN.length > 1 ? 'Fell' : `Fell vom ${r.name}`}<Seg label="Fell" value={farbe ?? r.farben[0].id} set={v => put(true, { ...t, variante: `${r.id}-${v}` })} items={r.farben.map(f => [f.id, f.name])} /></div>}
        {t.art === 'lama' && <div className="field" style={{ gridColumn: '1/-1' }}>Fell<div className="petkinds" role="group" aria-label="Fell" style={FELLE}>{LAMAFARBEN.map(f => <button key={f.id} type="button" aria-pressed={f.id === t.variante} style={FELLKNOPF} onClick={() => put(true, { ...t, variante: f.id })}><img crossOrigin="anonymous" loading="lazy" src={weltdatei(tierbild({ art: 'lama', variante: f.id }))} alt="" width="320" height="240" onError={e => { e.currentTarget.style.visibility = 'hidden'; }} onLoad={e => { e.currentTarget.style.visibility = ''; }} /><span>{f.name}</span></button>)}</div></div>}
        <label className="field">Name, wenn du magst<input value={name} maxLength={NAME_MAX} autoComplete="off" onChange={e => { const v = nameRein(e.target.value, true); setName(v); put(true, { ...t, name: nameRein(v) }); }} onBlur={() => { setName(t.name); keep(); }} /><small>Den Namen sehen nur du und deine Freunde.</small></label>
        <div className="field">Farbe der Leine<div className="swatches small" role="group" aria-label="Farbe der Leine">{BAENDER.map(b => <button key={b.farbe} type="button" title={b.name} aria-label={b.name} aria-pressed={b.farbe === t.band} style={{ background: b.farbe }} onClick={() => put(true, { ...t, band: b.farbe })} />)}</div></div>
        <p className="dim">Unterwegs siehst du dein Tier in der Ansicht „Welt“.{!s.route && ' Dafür brauchst du eine Strecke.'}</p>
        {t.art === 'hund' && <p className="dim credit">Hundemodell nach <a href="https://sketchfab.com/3d-models/dog-a89b49b3d9c647a8805d8d5287f47f48" target="_blank" rel="noreferrer">„Dog“ von Yury Misiyuk</a>, <a href="https://creativecommons.org/licenses/by/4.0/deed.de" target="_blank" rel="noreferrer">CC BY 4.0</a>, von uns verändert.</p>}
      </div>
      <Note bad>{err}</Note>
    </div>}
  </section>;
}
