import { useEffect, useRef, useState } from 'react';
import { km, num, time } from '../lib/format';
import { zoneAt } from '../lib/metrics';
import { session } from '../lib/session';
import { useStore } from '../lib/store';

const HOLD = 1200;
/** Statt das Handy zu sperren: schwarzer Bildschirm, der Berührungen schluckt. Seite und Bluetooth laufen weiter */
export function Dark({ close }: { close: () => void }) {
  const s = useStore(session), [held, setHeld] = useState(false), [seen, setSeen] = useState(true), hold = useRef(0), dim = useRef(0), box = useRef<HTMLDivElement>(null);
  const max = s.settings.hrMax, zone = s.hr !== null && max !== null ? zoneAt(s.hr, max) : 0;
  const lost = s.device.state !== 'on', stop = () => { clearTimeout(hold.current); setHeld(false); };
  const show = () => { setSeen(true); clearTimeout(dim.current); dim.current = window.setTimeout(() => setSeen(false), 5000); };
  useEffect(() => {
    show(); const el = box.current!, no = (e: Event) => e.preventDefault(); el.addEventListener('touchmove', no, { passive: false }); el.addEventListener('contextmenu', no);
    el.querySelector('button')!.focus({ preventScroll: true });
    return () => { clearTimeout(hold.current); clearTimeout(dim.current); el.removeEventListener('touchmove', no); el.removeEventListener('contextmenu', no); };
  }, []);
  // Alle halbe Minute ein Stück versetzt, damit sich nichts einbrennt
  const n = Math.floor(Date.now() / 30000), x = (n * 7 % 5 - 2) * 9, y = (n * 11 % 7 - 3) * 11;
  return <div ref={box} className={'dark' + (seen || held || lost ? ' seen' : '')} role="dialog" aria-modal="true" aria-label="Dunkler Bildschirm" onPointerDown={show}>
    <div className="darknums" style={{ transform: `translate(${x}px,${y}px)` }}>
      <strong>{s.sport === 'bike' ? `${s.shownPower ?? '–'} W` : `${num(s.v * 3.6, 1)} km/h`}</strong><p>{time(s.elapsed)} und {km(s.dist, 2)} km</p>
      {s.shifted !== null && <p>Gang {s.shifted}</p>}
      {s.hr !== null && <p>Puls {s.hr}{max !== null && (zone ? `, Zone ${zone}` : ', unter Zone 1')}</p>}
      {lost ? <p className="bad" role="alert">Die Verbindung zum Gerät ist weg. Die Seite verbindet neu.</p> : s.status === 'paused' ? <p>Pause</p> : s.autoPaused && <p>Zeit steht</p>}</div>
    <div className="darkfoot">{!s.awake && <p>Das Handy könnte sich selbst sperren. Stell in den Einstellungen unter „Anzeige & Helligkeit“ die automatische Sperre auf „Nie“.</p>}
      <button type="button" className={held ? 'held' : ''} onPointerDown={e => { e.currentTarget.setPointerCapture(e.pointerId); clearTimeout(hold.current); setHeld(true); hold.current = window.setTimeout(close, HOLD); }} onPointerUp={stop} onPointerCancel={stop}
        onClick={e => { if (e.detail === 0) close(); }}><span>Zum Entsperren halten</span></button></div>
  </div>;
}
