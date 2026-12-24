import { sendPasswordResetEmail } from 'firebase/auth';
import { useState } from 'react';
import { useLocation } from 'react-router-dom';
import { auth } from '../lib/firebase';
import { account, failText } from '../lib/data';
import { Note } from '../components/ui';

export function Auth({ finish }: { finish?: boolean }) {
  const loc = useLocation(), [fresh, setFresh] = useState(!!finish || !!(loc.state as { neu?: boolean } | null)?.neu);
  const [f, setF] = useState({ email: '', pw: '', name: '', handle: '' }), [err, setErr] = useState(''), [info, setInfo] = useState(''), [busy, setBusy] = useState(false);
  const up = (k: keyof typeof f) => (e: React.ChangeEvent<HTMLInputElement>) => setF({ ...f, [k]: k === 'handle' ? e.target.value.toLowerCase().replace(/[^a-z0-9_]/g, '') : e.target.value });
  const go = async (e: React.FormEvent) => {
    e.preventDefault(); setErr(''); setInfo('');
    if (fresh && f.handle.length < 3) return setErr('Der Benutzername braucht mindestens 3 Zeichen.');
    if (fresh && !finish && f.pw.length < 8) return setErr('Das Passwort braucht mindestens 8 Zeichen.');
    setBusy(true);
    try {
      if (finish) { await account.createProfile(account.uid!, f.name.trim(), f.handle); location.reload(); }
      else if (fresh) await account.signUp(f.email.trim(), f.pw, f.name.trim(), f.handle);
      else await account.signIn(f.email.trim(), f.pw);
    } catch (x) { setErr(failText(x)); }
    setBusy(false);
  };
  const reset = async () => {
    setErr(''); setInfo(''); if (!f.email.trim()) return setErr('Trag zuerst deine E-Mail-Adresse ein.');
    try { await sendPasswordResetEmail(auth, f.email.trim()); setInfo('Wenn es zu dieser Adresse ein Konto gibt, ist eine E-Mail zum Zurücksetzen unterwegs. Schau auch im Spam-Ordner nach.'); } catch (x) { setErr(failText(x)); }
  };
  return <main className="page narrow"><h1>{finish ? 'Noch ein Schritt' : fresh ? 'Konto anlegen' : 'Anmelden'}</h1>
    {finish && <p>Dein Konto hat noch kein Profil. Offline? Dann verbinde dich und <button className="link" onClick={() => location.reload()}>lade neu</button>.</p>}
    <form onSubmit={go} className="form">
      {fresh && <><label>Name<input required maxLength={40} autoComplete="name" value={f.name} onChange={up('name')} /></label>
        <label>Benutzername<input required maxLength={20} autoComplete="username" autoCapitalize="none" value={f.handle} onChange={up('handle')} /><small>Darüber finden dich deine Freunde. Kleinbuchstaben, Ziffern und _</small></label></>}
      {!finish && <><label>E-Mail<input required type="email" autoComplete="email" value={f.email} onChange={up('email')} /></label>
        <label>Passwort<input required type="password" autoComplete={fresh ? 'new-password' : 'current-password'} value={f.pw} onChange={up('pw')} />{fresh && <small>Mindestens 8 Zeichen</small>}</label></>}
      <Note bad>{err}</Note><Note>{info}</Note>
      <button className="btn main big" disabled={busy}>{finish ? 'Profil anlegen' : fresh ? 'Konto anlegen' : 'Anmelden'}</button>
    </form>
    {finish ? <button className="link" onClick={() => account.signOut()}>Abmelden</button> : <p className="alt"><button className="link" onClick={() => { setFresh(!fresh); setErr(''); }}>{fresh ? 'Ich habe schon ein Konto' : 'Neues Konto anlegen'}</button>{!fresh && <button className="link" onClick={reset}>Passwort vergessen</button>}</p>}
  </main>;
}
