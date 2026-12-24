// Prüft die Zugriffsregeln gegen das echte Projekt mit drei Wegwerfkonten, die am Ende gelöscht werden: node scripts/rules-check.ts
import { initializeApp } from 'firebase/app';
import { createUserWithEmailAndPassword, deleteUser, getAuth, type User } from 'firebase/auth';
import { addDoc, arrayUnion, collection, collectionGroup, deleteDoc, doc, getDoc, getDocs, initializeFirestore, limit, orderBy, query, serverTimestamp, setDoc, terminate, updateDoc, where, writeBatch, type Firestore } from 'firebase/firestore';
const cfg = { projectId: 'rampe-training', apiKey: 'AIzaSyBzyB-22iXKN7JdBphnotjj9yIvIPqfIuI', authDomain: 'rampe-training.firebaseapp.com', appId: '1:176811304357:web:75056f21dc6d0b0baab44c' };
const tag = Date.now().toString(36); let bad = 0, n = 0;
type P = { db: Firestore; user: User; uid: string; h: string };
const mk = async (k: string): Promise<P> => { const app = initializeApp(cfg, k), db = initializeFirestore(app, {}), h = `test_${k}_${tag}`; const { user } = await createUserWithEmailAndPassword(getAuth(app), `${h}@example.com`, 'Test-' + crypto.randomUUID()); const b = writeBatch(db); b.set(doc(db, 'handles', h), { uid: user.uid }); b.set(doc(db, 'users', user.uid), { name: 'Test ' + k, handle: h, color: '#ffd12e', bio: '', createdAt: serverTimestamp() }); await b.commit(); return { db, user, uid: user.uid, h }; };
const check = async (name: string, want: boolean, f: () => Promise<unknown>) => { n++; let got = true, msg = ''; try { await f(); } catch (e) { got = false; msg = (e as { code?: string }).code + ' ' + (e as Error).message.slice(0, 160); } if (got !== want) { bad++; console.log('FALSCH', name, want ? 'sollte gehen:' : 'sollte verboten sein', msg); } else if (!want && !msg.startsWith('permission-denied')) { bad++; console.log('FALSCHER GRUND', name, msg); } };
const [a, b, c] = await Promise.all(['a', 'b', 'c'].map(mk));
const act = (p: P, uid: string, id: string) => doc(p.db, 'users', uid, 'activities', id), base = { sport: 'bike', name: 'Test', start: Date.now(), dur: 100, dist: 1000, up: 10, kudos: [], doneKey: 'bike:c.test', hrShared: false };
const fid = [a.uid, b.uid].sort(), fr = (p: P) => doc(p.db, 'friendships', fid.join('_')), feed = (p: P, uid: string) => getDocs(query(collection(p.db, 'users', uid, 'activities'), where('vis', '==', 'friends'), orderBy('start', 'desc'), limit(10)));
try {
  await check('fremder Benutzername', false, () => { const w = writeBatch(c.db); w.set(doc(c.db, 'handles', a.h), { uid: c.uid }); return w.commit(); });
  await check('zweiter Benutzername', false, () => setDoc(doc(c.db, 'handles', 'x' + c.h.slice(0, 18)), { uid: c.uid }));
  await check('Benutzernamen wechseln', false, () => updateDoc(doc(c.db, 'users', c.uid), { handle: a.h }));
  await check('Suche', true, () => getDocs(query(collection(c.db, 'users'), orderBy('handle'), limit(10))));
  await check('alle Profile auf einmal', false, () => getDocs(collection(c.db, 'users')));
  await check('fremdes Profil ändern', false, () => updateDoc(doc(c.db, 'users', a.uid), { name: 'x' }));
  await check('Einstellungen sichern', true, () => setDoc(doc(a.db, 'users', a.uid, 'private', 'settings'), { weight: 70 }));
  await check('fremde Einstellungen', false, () => getDoc(doc(b.db, 'users', a.uid, 'private', 'settings')));
  await check('Training sichern', true, async () => { const w = writeBatch(a.db); w.set(act(a, a.uid, 'offen'), { ...base, vis: 'friends' }); w.set(doc(act(a, a.uid, 'offen'), 'data', 'series'), { t: [0] }); w.set(doc(act(a, a.uid, 'offen'), 'data', 'hr'), { hr: [1] }); w.set(doc(act(a, a.uid, 'offen'), 'data', 'own'), { name: 'geheim' }); w.set(act(a, a.uid, 'privat'), { ...base, vis: 'private' }); w.set(doc(act(a, a.uid, 'privat'), 'data', 'series'), { t: [0] }); await w.commit(); });
  await check('erfundener Respekt', false, () => setDoc(act(a, a.uid, 'k'), { ...base, vis: 'friends', kudos: [b.uid] }));
  await check('Live senden', true, () => setDoc(doc(a.db, 'live', a.uid), { at: serverTimestamp(), dist: 1 }));
  await check('vor Freundschaft lesen', false, () => getDoc(act(b, a.uid, 'offen'))); await check('vor Freundschaft Liste', false, () => feed(b, a.uid)); await check('vor Freundschaft live', false, () => getDoc(doc(b.db, 'live', a.uid)));
  await check('Freundschaft erzwingen', false, () => setDoc(fr(b), { members: fid, from: b.uid, status: 'ok', at: serverTimestamp() }));
  await check('Anfrage in fremdem Namen', false, () => setDoc(fr(c), { members: fid, from: a.uid, status: 'pending', at: serverTimestamp() }));
  await check('Anfrage', true, () => setDoc(fr(b), { members: fid, from: b.uid, status: 'pending', at: serverTimestamp() }));
  await check('eigene Anfrage annehmen', false, () => updateDoc(fr(b), { status: 'ok' })); await check('offen lesen', false, () => getDoc(act(b, a.uid, 'offen')));
  await check('annehmen', true, () => updateDoc(fr(a), { status: 'ok' })); await check('fremde Freundschaft lesen', false, () => getDoc(fr(c)));
  await check('Freund liest', true, () => getDoc(act(b, a.uid, 'offen'))); await check('Freund Liste', true, async () => { if ((await feed(b, a.uid)).size !== 1) throw new Error('falsche Anzahl'); });
  await check('Freund Bestzeit', true, async () => { if ((await getDocs(query(collection(b.db, 'users', a.uid, 'activities'), where('doneKey', '==', 'bike:c.test'), where('vis', '==', 'friends'), orderBy('dur'), limit(1)))).size !== 1) throw new Error('falsche Anzahl'); });
  await check('eigene Bestzeit', true, () => getDocs(query(collection(a.db, 'users', a.uid, 'activities'), where('doneKey', '==', 'bike:c.test'), orderBy('dur'), limit(1))));
  await check('Woche mit Zeitfilter', true, () => getDocs(query(collection(b.db, 'users', a.uid, 'activities'), where('vis', '==', 'friends'), where('start', '>=', 1), orderBy('start', 'desc'), limit(10))));
  await check('Freund Verlauf', true, () => getDoc(doc(act(b, a.uid, 'offen'), 'data', 'series'))); await check('Freund Puls', false, () => getDoc(doc(act(b, a.uid, 'offen'), 'data', 'hr'))); await check('Freund private Strecke', false, () => getDoc(doc(act(b, a.uid, 'offen'), 'data', 'own')));
  await check('Freund liest privat', false, () => getDoc(act(b, a.uid, 'privat'))); await check('Verlauf privat', false, () => getDoc(doc(act(b, a.uid, 'privat'), 'data', 'series'))); await check('Freund ungefiltert', false, () => getDocs(collection(b.db, 'users', a.uid, 'activities')));
  await check('Freund live', true, () => getDoc(doc(b.db, 'live', a.uid))); await check('Fremder live', false, () => getDoc(doc(c.db, 'live', a.uid))); await check('Fremder liest', false, () => getDoc(act(c, a.uid, 'offen')));
  await check('Respekt', true, () => updateDoc(act(b, a.uid, 'offen'), { kudos: arrayUnion(b.uid) })); await check('Respekt für andere', false, () => updateDoc(act(b, a.uid, 'offen'), { kudos: arrayUnion(c.uid) })); await check('Freund ändert Zeit', false, () => updateDoc(act(b, a.uid, 'offen'), { dur: 1 })); await check('eigene Zeit fälschen', false, () => updateDoc(act(a, a.uid, 'offen'), { dur: 1 }));
  await check('Kommentar', true, () => addDoc(collection(act(b, a.uid, 'offen'), 'comments'), { uid: b.uid, text: 'Stark', at: serverTimestamp() })); await check('Kommentare lesen', true, () => getDocs(query(collection(act(b, a.uid, 'offen'), 'comments'), orderBy('at')))); await check('Kommentar als anderer', false, () => addDoc(collection(act(b, a.uid, 'offen'), 'comments'), { uid: a.uid, text: 'x', at: serverTimestamp() })); await check('Fremder kommentiert', false, () => addDoc(collection(act(c, a.uid, 'offen'), 'comments'), { uid: c.uid, text: 'x', at: serverTimestamp() }));
  const route = (id: string, vis: string) => setDoc(doc(a.db, 'users', a.uid, 'routes', id), { uid: a.uid, name: 'T', sport: 'bike', vis, pts: '' }), rr = (p: P, id: string) => getDoc(doc(p.db, 'users', a.uid, 'routes', id));
  await check('Strecken', true, () => Promise.all([route('p', 'private'), route('f', 'friends'), route('o', 'public')])); await check('Strecke privat', false, () => rr(b, 'p')); await check('Strecke Freund', true, () => rr(b, 'f')); await check('Strecke Fremder', false, () => rr(c, 'f')); await check('Strecke offen', true, () => rr(c, 'o'));
  await check('Freund Streckenliste', true, () => getDocs(query(collection(b.db, 'users', a.uid, 'routes'), where('vis', '==', 'friends')))); await check('offene Strecken aller', true, async () => { if ((await getDocs(query(collectionGroup(c.db, 'routes'), where('vis', '==', 'public'), limit(60)))).size < 1) throw new Error('leer'); }); await check('private Strecken aller', false, () => getDocs(query(collectionGroup(c.db, 'routes'), where('vis', '==', 'private'), limit(60))));
  await check('entfreunden', true, () => deleteDoc(fr(b))); await check('danach lesen', false, () => getDoc(act(b, a.uid, 'offen')));
} finally {
  const cs = await getDocs(collection(act(a, a.uid, 'offen'), 'comments')).catch(() => null); await Promise.all(cs?.docs.map(d => deleteDoc(d.ref)) ?? []);
  for (const id of ['offen', 'privat']) { for (const k of ['series', 'hr', 'own']) await deleteDoc(doc(act(a, a.uid, id), 'data', k)); await deleteDoc(act(a, a.uid, id)); }
  await Promise.all(['p', 'f', 'o'].map(r => deleteDoc(doc(a.db, 'users', a.uid, 'routes', r)))); await deleteDoc(doc(a.db, 'users', a.uid, 'private', 'settings')); await deleteDoc(doc(a.db, 'live', a.uid)); await deleteDoc(fr(a)).catch(() => {});
  for (const p of [a, b, c]) { const w = writeBatch(p.db); w.delete(doc(p.db, 'handles', p.h)); w.delete(doc(p.db, 'users', p.uid)); await w.commit(); await deleteUser(p.user); await terminate(p.db); }
}
console.log(`${n - bad} von ${n} Regelprüfungen richtig, Testkonten gelöscht`); process.exit(bad ? 1 : 0);
