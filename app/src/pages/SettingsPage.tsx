import { useState } from 'react';
import { Link } from 'react-router-dom';
import { account, COLORS, failText } from '../lib/data';
import { session, type Settings } from '../lib/session';
import { useStore } from '../lib/store';
import { Avatar, Note, Seg } from '../components/ui';
import { Num } from './Workouts';
export function SettingsPage() {
  const a = useStore(account), s = useStore(session).settings, [err, setErr] = useState(''), [name, setName] = useState(a.profile?.name ?? ''), [bio, setBio] = useState(a.profile?.bio ?? ''), [ok, setOk] = useState(false), [pw, setPw] = useState(''), [kill, setKill] = useState(false), [busy, setBusy] = useState(false);
  const set = (p: Partial<Settings>) => { setErr(''); account.saveSettings(p).catch(e => setErr(failText(e))); };
  const box = (k: 'live' | 'shareHr' | 'sound', t: string, d: string) => <label className="check"><input type="checkbox" checked={s[k]} onChange={e => set({ [k]: e.target.checked })} /><span><b>{t}</b><small>{d}</small></span></label>;
  return <main className="page mid"><h1>Einstellungen</h1><Note bad>{err}</Note>
    {a.profile && <section><h2>Profil</h2><form className="form" onSubmit={e => { e.preventDefault(); account.updateProfile({ name: name.trim() || a.profile!.name, bio: bio.trim() }).then(() => setOk(true), x => setErr(failText(x))); }}><div className="row"><Avatar p={{ ...a.profile, name: name || a.profile.name }} big /><div className="swatches" role="group" aria-label="Deine Farbe">{COLORS.map((c, i) => <button type="button" key={c} style={{ background: c }} aria-label={`Farbe ${i + 1}`} aria-pressed={a.profile!.color === c} onClick={() => account.updateProfile({ color: c }).catch(x => setErr(failText(x)))} />)}</div></div>
      <label>Name<input value={name} required maxLength={40} onChange={e => { setName(e.target.value); setOk(false); }} /></label><label>Über dich<input value={bio} maxLength={160} onChange={e => { setBio(e.target.value); setOk(false); }} /></label><button className="btn main">{ok ? 'Profil gespeichert' : 'Profil speichern'}</button></form></section>}
    <section><h2>Körper und Rad</h2><p className="dim">Daraus berechnet Rampe Tempo, Energie und Zonen. Diese Werte sieht nur du selbst.</p><div className="nums4"><Num label="FTP" unit="W" v={s.ftp} lo={50} hi={600} set={ftp => set({ ftp })} /><Num label="Gewicht" unit="kg" v={s.weight} lo={30} hi={220} set={weight => set({ weight })} /><Num label="Rad" unit="kg" v={s.bikeWeight} lo={4} hi={40} set={bikeWeight => set({ bikeWeight })} /><Num label="Schrittlänge" unit="cm" v={s.stride} lo={20} hi={200} set={stride => set({ stride })} /></div></section>
    <section><h2>Sichtbarkeit</h2><Seg label="Neue Trainings" value={s.vis} set={vis => set({ vis })} items={[['friends', 'Neue Trainings für Freunde'], ['private', 'Neue Trainings nur für mich']]} />{box('live', 'Live sichtbar beim Trainieren', 'Freunde sehen, dass du gerade fährst, und dich auf der Karte. Private Strecken bleiben verborgen.')}{box('shareHr', 'Puls mit Freunden teilen', 'Gilt für neue Trainings. Ohne Haken siehst nur du deinen Puls.')}</section>
    <section><h2>Ton</h2>{box('sound', 'Signaltöne', 'Drei Töne vor jedem Wechsel im Watt-Plan.')}</section>
    {a.user ? <section><h2>Konto</h2><p className="dim">Angemeldet als {a.user.email}</p><div className="row"><button className="btn" onClick={() => account.signOut()}>Abmelden</button><button className="btn quiet" onClick={() => setKill(!kill)}>Konto löschen</button></div>
      {kill && <form className="form danger" onSubmit={e => { e.preventDefault(); setBusy(true); account.deleteAccount(pw).catch(x => { setErr(failText(x)); setBusy(false); }); }}><p>Das löscht dein Profil, alle Trainings, Strecken und Freundschaften. Es gibt kein Zurück.</p><label>Passwort zur Bestätigung<input type="password" required autoComplete="current-password" value={pw} onChange={e => setPw(e.target.value)} /></label><button className="btn danger" disabled={busy}>{busy ? 'Löscht' : 'Konto endgültig löschen'}</button></form>}</section> : <p><Link to="/anmelden">Melde dich an</Link>, damit die Werte auf allen Geräten gelten.</p>}
  </main>;
}
