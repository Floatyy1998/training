import { useEffect, useLayoutEffect, useRef, useState, type ReactNode, type RefObject } from 'react';
/** Schmale oder niedrige Fenster: Die Bedienung der 3D-Welt rückt zusammen. Dieselbe Grenze steht in styles.css beim Abschnitt „Bedienung der 3D-Welt“ */
/** Kamera, Grafik und Tageszeit liegen überall hinter einem Knopf: Im Bild steht nur, was man beim Fahren braucht */ export const SCHMAL = 'all';
function useSchmal() {
  const [s, setS] = useState(() => matchMedia(SCHMAL).matches);
  useEffect(() => { const q = matchMedia(SCHMAL), f = () => setS(q.matches); f(); q.addEventListener('change', f); return () => q.removeEventListener('change', f); }, []);
  return s;
}
/** Schließt ein offenes Feld beim Tippen daneben und mit Escape. Bei Escape ist per === true */
export function useZu(felder: RefObject<HTMLElement | null>[], offen: boolean, zu: (escape: boolean) => void) {
  const f = useRef(zu); useEffect(() => { f.current = zu; });
  useEffect(() => {
    if (!offen) return; const neben = (e: PointerEvent) => { if (!felder.some(x => x.current?.contains(e.target as Node))) f.current(false); }, esc = (e: KeyboardEvent) => { if (e.key === 'Escape') f.current(true); };
    document.addEventListener('pointerdown', neben, true); document.addEventListener('keydown', esc); return () => { document.removeEventListener('pointerdown', neben, true); document.removeEventListener('keydown', esc); };
  }, [offen]);
}
/** Kamera, Grafik und Tageszeit. Auf breiten Bildschirmen stehen sie frei im Bild, sonst hinter einem Knopf */
export function Weltmenue({ children }: { children: ReactNode }) {
  const schmal = useSchmal(), [an, setAn] = useState(false), offen = an && schmal, box = useRef<HTMLDivElement>(null), knopf = useRef<HTMLButtonElement>(null), feld = useRef<HTMLDivElement>(null), taste = useRef('');
  useZu([box], offen, escape => { setAn(false); if (escape) knopf.current?.focus(); });
  // Geschlossen ist es unsichtbar und für Tastatur und Vorleser nicht da. Kein inert: Daran scheitern die Prüfskripte, die die Kamera über ihr Feld umstellen
  useLayoutEffect(() => { feld.current?.querySelectorAll('select').forEach(s => { s.tabIndex = schmal && !offen ? -1 : 0; }); }, [schmal, offen]);
  // Offen liegt das Feld über der ganzen Seite: Auf dem Handy ist die Welt nur ein flacher Streifen, der es sonst abschneidet
  useLayoutEffect(() => {
    const f = feld.current; if (!f || !offen) return;
    if (f.showPopover) { f.popover = 'manual'; f.showPopover(); }
    const setz = () => { const k = knopf.current!.getBoundingClientRect(), h = f.offsetHeight, w = f.offsetWidth, unten = k.bottom + 6; f.style.left = Math.max(8, Math.min(k.left, document.documentElement.clientWidth - 8 - w)) + 'px'; f.style.top = (unten + h <= innerHeight - 8 ? unten : Math.max(8, k.top - 6 - h)) + 'px'; };
    setz(); addEventListener('resize', setz); addEventListener('scroll', setz, true);
    return () => { removeEventListener('resize', setz); removeEventListener('scroll', setz, true); f.popover = null; f.style.left = f.style.top = ''; };
  }, [offen]);
  return <div className="wmenu" ref={box}>
    <button ref={knopf} type="button" className="wmenuknopf" aria-label="Ansicht einstellen" aria-expanded={offen} onClick={() => setAn(!offen)}>Ansicht</button>
    {/* Mit den Pfeiltasten blättert man durch eine Auswahl, dabei bleibt das Feld offen */}
    <div ref={feld} className={'wmenufeld' + (offen ? ' offen' : '')} aria-hidden={schmal && !offen || undefined} onPointerDown={() => { taste.current = ''; }} onKeyDown={e => { taste.current = e.key; }} onChange={() => { if (!offen || taste.current && taste.current !== 'Enter' && taste.current !== ' ') return; setAn(false); knopf.current?.focus(); }}>{children}</div>
  </div>;
}
/** Knopf zum Schließen im Feld „Leistung und Quellen“. In schmalen Fenstern schließt auch ein Tippen daneben */
export function Weltfeldzu() {
  const ich = useRef<HTMLButtonElement>(null), zu = () => { const d = ich.current!.closest('details')!; d.open = false; d.querySelector('summary')!.focus(); };
  useEffect(() => {
    const d = ich.current!.closest('details')!, neben = (e: PointerEvent) => { if (d.open && !d.contains(e.target as Node) && matchMedia(SCHMAL).matches) d.open = false; }, esc = (e: KeyboardEvent) => { if (d.open && e.key === 'Escape') { d.open = false; d.querySelector('summary')!.focus(); } };
    document.addEventListener('pointerdown', neben, true); document.addEventListener('keydown', esc); return () => { document.removeEventListener('pointerdown', neben, true); document.removeEventListener('keydown', esc); };
  }, []);
  return <button ref={ich} type="button" className="wzu" aria-label="Schließen" onClick={zu}>×</button>;
}
