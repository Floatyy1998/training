// „Deine Figur": so sieht man in der 3D-Welt aus. Links dreht sich die Figur, rechts wählt man Mensch, Hautton, Schnitt, Muster und Farben. Jede Änderung wird gleich gespeichert
import { weltdatei } from '../../welt/weltquelle';
import { useEffect, useRef, useState } from 'react';
import { DirectionalLight, Group, HemisphereLight, NeutralToneMapping, PerspectiveCamera, PMREMGenerator, Scene, SRGBColorSpace, WebGLRenderer } from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { figure, type Figure } from '../../welt/avatar';
import { entpackenAn } from '../../welt/entpacken';
entpackenAn();
import { account, failText } from '../../lib/data';
import { decode, encode, gastLook, KIT_COLORS, merkeGastLook, PATTERNS, PEOPLE, TONES, type Look } from '../../lib/look';
import { session } from '../../lib/session';
import { useStore } from '../../lib/store';
import { Seg } from '../ui';

type Sport = 'bike' | 'run';
const DIR = weltdatei('models/people/'), NAMES = ['Weiß', 'Silber', 'Grau', 'Schwarz', 'Nachtblau', 'Blau', 'Hellblau', 'Violett', 'Pink', 'Rot', 'Orange', 'Gelb', 'Sand', 'Altrosa', 'Stahlblau', 'Braun'];

/** Die drehende Figur. Sie lässt sich mit dem Finger oder der Maus drehen. Eine neue Figur ersetzt die alte erst, wenn sie fertig geladen ist */
function Preview({ look, sport, color }: { look: Look; sport: Sport; color: string }) {
  const box = useRef<HTMLDivElement>(null), want = useRef({ look, sport, color }), [fail, setFail] = useState(false), key = encode(look) + sport + color;
  want.current = { look, sport, color };
  const swap = useRef<() => void>(() => {});
  useEffect(() => {
    const el = box.current!; let gl: WebGLRenderer;
    try { gl = new WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'low-power' }); } catch { setFail(true); return; }
    gl.outputColorSpace = SRGBColorSpace; gl.toneMapping = NeutralToneMapping; gl.setPixelRatio(Math.min(devicePixelRatio, 2)); el.append(gl.domElement);
    const scene = new Scene(), cam = new PerspectiveCamera(30, 1, .1, 50), turn = new Group(), pm = new PMREMGenerator(gl), room = new RoomEnvironment(), env = pm.fromScene(room, .04).texture; pm.dispose();
    scene.environment = env; scene.environmentIntensity = .55; const sun = new DirectionalLight('#fff1dc', 2.6); sun.position.set(-2.2, 3.4, 3); scene.add(turn, sun, new HemisphereLight('#dbe8f8', '#5d6470', .5));
    let now: Figure | null = null, next: Figure | null = null, dead = false, raf = 0, last = performance.now(), spin = .5, drag: number | null = null, idle = 0;
    swap.current = () => {
      const { look, sport, color } = want.current, f = figure(sport, color, false, look, 2); next?.dispose(); next = f;
      f.ready.then(() => { if (dead || next !== f) return; if (now) { turn.remove(now.root); now.dispose(); } now = f; next = null; turn.add(f.root); f.root.position.z = sport === 'bike' ? -.05 : 0; cam.position.set(0, sport === 'bike' ? 1.15 : 1.08, sport === 'bike' ? 4.25 : 3.85); cam.lookAt(0, sport === 'bike' ? .88 : .94, 0); });
    };
    swap.current();
    const size = () => { const w = el.clientWidth, h = el.clientHeight; if (!w || !h) return; gl.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); }, ro = new ResizeObserver(size); ro.observe(el); size();
    const down = (e: PointerEvent) => { drag = e.clientX; el.setPointerCapture(e.pointerId); }, move = (e: PointerEvent) => { if (drag === null) return; spin += (e.clientX - drag) * .012; drag = e.clientX; idle = 2.5; }, up = () => { drag = null; };
    el.addEventListener('pointerdown', down); el.addEventListener('pointermove', move); el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
    const frame = (t: number) => {
      raf = requestAnimationFrame(frame); const dt = Math.min(.05, (t - last) / 1000); last = t; if (document.hidden) return;
      if (idle > 0) idle -= dt; else if (drag === null) spin += dt * .45; turn.rotation.y = spin;
      const s = want.current.sport; now?.update(dt, s === 'bike' ? 7.5 : 2.9, s === 'bike' ? 84 : null); gl.render(scene, cam);
    };
    raf = requestAnimationFrame(frame);
    return () => { dead = true; cancelAnimationFrame(raf); ro.disconnect(); el.removeEventListener('pointerdown', down); el.removeEventListener('pointermove', move); el.removeEventListener('pointerup', up); el.removeEventListener('pointercancel', up); now?.dispose(); next?.dispose(); env.dispose(); room.dispose(); gl.dispose(); gl.forceContextLoss(); gl.domElement.remove(); };
  }, []);
  // Kurz warten, damit beim Durchklicken der Farben nicht jede Zwischenstufe geladen wird
  useEffect(() => { const t = setTimeout(() => swap.current(), 120); return () => clearTimeout(t); }, [key]);
  return <div className="lookview" ref={box} role="img" aria-label="Vorschau deiner Figur. Zum Drehen ziehen.">{fail && <p className="dim">Die Vorschau braucht 3D-Grafik, die dieser Browser gerade nicht anbietet. Deine Auswahl wird trotzdem gespeichert.</p>}</div>;
}

function Colors({ label, value, set, first }: { label: string; value: string; set: (c: string) => void; first?: string }) {
  const list = first && !(KIT_COLORS as readonly string[]).includes(first) ? [first, ...KIT_COLORS] : [...KIT_COLORS];
  return <div className="lookrow"><h3>{label}</h3><div className="swatches small" role="group" aria-label={label}>{list.map(c => <button type="button" key={c} style={{ background: c }} aria-label={c === first && list.length > KIT_COLORS.length ? 'Deine Profilfarbe' : NAMES[(KIT_COLORS as readonly string[]).indexOf(c)]} aria-pressed={c === value} onClick={() => set(c)} />)}</div></div>;
}

export default function LookPicker() {
  const a = useStore(account), s = useStore(session), color = a.profile?.color ?? '#d5dce8', da = a.uid ? a.profile?.look : gastLook();
  const [look, setLook] = useState<Look>(() => decode(da, color, a.uid ?? '')), [sport, setSport] = useState<Sport>(s.sport === 'run' ? 'run' : 'bike'), [state, setState] = useState<'' | 'saving' | 'saved' | string>(''), timer = useRef(0), touched = useRef(false), offen = useRef<string | null>(null);
  // Solange hier nichts gewählt wurde, zählt das Gespeicherte, auch wenn das Profil erst später lädt. Ohne Gespeichertes trägt das Oberteil die Profilfarbe
  useEffect(() => { if (!touched.current) setLook(decode(da, color, a.uid ?? '')); }, [color, da, a.uid]);
  const sichern = () => { clearTimeout(timer.current); const l = offen.current; if (!l) return; offen.current = null; if (!account.uid) { setState(merkeGastLook(l) ? 'saved' : 'Dieser Browser lässt gerade nichts speichern.'); return; } account.updateProfile({ look: l }).then(() => { if (!offen.current) setState('saved'); }, e => setState(failText(e))); };
  // Wer gleich nach der Wahl weitergeht oder neu lädt, verliert sie nicht
  useEffect(() => { addEventListener('pagehide', sichern); return () => { removeEventListener('pagehide', sichern); sichern(); }; }, []);
  const set = (p: Partial<Look>) => { const l = { ...look, ...p }; touched.current = true; setLook(l); setState('saving'); offen.current = encode(l); clearTimeout(timer.current); timer.current = window.setTimeout(sichern, 500); };
  const bike = sport === 'bike', pair = <T extends string>(label: string, value: T, items: [T, string][], on: (v: T) => void) => <div className="lookrow"><h3>{label}</h3><Seg label={label} value={value} set={on} items={items} /></div>;
  return <div className="lookpick">
    <div className="lookstage"><Preview look={look} sport={sport} color={color} /><Seg label="Sportart der Vorschau" value={sport} set={setSport} items={[['bike', 'Auf dem Rad'], ['run', 'Beim Laufen']]} />
      <p className="dim" role="status">{state === 'saving' ? 'Speichert' : state === 'saved' ? a.uid ? 'Gespeichert. Freunde sehen dich jetzt so.' : 'Auf diesem Gerät gespeichert.' : state ? `Das Speichern hat nicht geklappt. ${state}` : 'Zieh an der Figur, um sie zu drehen.'}</p></div>
    <div className="lookopts">
      <div className="lookrow"><h3>Wer bist du?</h3><div className="lookpeople" role="group" aria-label="Figur wählen">{PEOPLE.map((p, i) => <button type="button" key={p.id} aria-pressed={p.id === look.person} aria-label={`${p.g === 'f' ? 'Frau' : 'Mann'} ${i % 8 + 1}`} onClick={() => set({ person: p.id })}><img crossOrigin="anonymous" src={`${DIR}${p.id}.webp`} alt="" loading="lazy" width={80} height={100} /></button>)}</div></div>
      {pair('Hautton', String(look.tone), TONES.map((t, i) => [String(i), t]), v => set({ tone: +v }))}
      {bike ? <>{pair('Ärmel', look.long ? '1' : '0', [['0', 'Kurz'], ['1', 'Lang']], v => set({ long: v === '1' }))}{pair('Brille', look.glasses ? '1' : '0', [['1', 'Mit Brille'], ['0', 'Ohne']], v => set({ glasses: v === '1' }))}</>
        : <>{pair('Oberteil', look.singlet ? '1' : '0', [['0', 'Shirt'], ['1', 'Trägerhemd']], v => set({ singlet: v === '1' }))}{pair('Hose', look.tights ? '1' : '0', [['0', 'Kurz'], ['1', 'Lang']], v => set({ tights: v === '1' }))}{pair('Kappe', look.cap ? '1' : '0', [['0', 'Ohne'], ['1', 'Mit Kappe']], v => set({ cap: v === '1' }))}</>}
      {pair('Muster', String(look.pattern), PATTERNS.map((t, i) => [String(i), t]), v => set({ pattern: +v }))}
      <Colors label={bike ? 'Trikot' : 'Oberteil'} value={look.jersey} set={jersey => set({ jersey })} first={color} />
      <Colors label="Absetzfarbe" value={look.accent} set={accent => set({ accent })} />
      <Colors label="Hose" value={look.shorts} set={shorts => set({ shorts })} />
      <Colors label="Schuhe" value={look.shoes} set={shoes => set({ shoes })} />
      <Colors label={bike ? 'Helm' : 'Kappe'} value={look.head} set={head => set({ head })} />
      <p className="dim">Rad und Laufen teilen sich Mensch, Hautton, Muster und Farben. Ärmel, Brille, Oberteil, Hose und Kappe gelten nur für die jeweilige Sportart.</p>
    </div>
  </div>;
}
