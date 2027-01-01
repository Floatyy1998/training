import { glide, type Glide } from './glide';
import { fillHr } from './metrics';
import { createUserWithEmailAndPassword, deleteUser, EmailAuthProvider, onAuthStateChanged, reauthenticateWithCredential, signInWithEmailAndPassword, signOut, type User } from 'firebase/auth';
import { arrayRemove, arrayUnion, collection, collectionGroup, deleteDoc, deleteField, doc, getCountFromServer, getDoc, getDocs, limit, onSnapshot, orderBy, query, serverTimestamp, setDoc, startAt, endAt, updateDoc, where, writeBatch, type DocumentData, type Timestamp } from 'firebase/firestore';
import { auth, db } from './firebase';
import { Store, load, save } from './store';
import { session, DEFAULTS, type Result, type RouteInfo, type Settings, type Sport } from './session';
import { decode, encode, length, sketch, ascent, type Track } from './geo';
import type { Series } from './tcx';
import { blockOk, ownPlan, type Block } from './workouts';
import type { Part } from './parts';
import { adapt, type Effort } from './adapt';
import { dayOf, fitness, formWord, matchUp, planOk, planWatch, plus, type Ride, type TrainPlan } from './coach';
import { commentNotice, kudosNotice, notices, replyNotice } from './notices';
import classicsRaw from './classics.json';
import { lookOk } from './look';
import { ARTEN, tierwahl, type Haustier } from './tierwahl';

export type Profile = { uid: string; name: string; handle: string; color: string; bio: string; /** Aussehen der Figur in der 3D-Welt, siehe look.ts */ look?: string };
export type Friendship = { id: string; other: string; incoming: boolean; ok: boolean };
/** re: Kommentar, auf den geantwortet wird. to: wer ihn geschrieben hat */
export type Comment = { id: string; uid: string; text: string; at: number; re?: string; to?: string };
export type Activity = {
  id: string; uid: string; sport: Sport; name: string; start: number; parts?: Part[]; dur: number; dist: number; up: number; kcal: number; avgW: number; np: number; maxW: number; avgCad: number; avgV: number; tss: number;
  best: Record<string, number>; steps: number; vis: 'friends' | 'private'; hrShared: boolean; kudos: string[]; done: boolean; doneKey: string | null;
  route: { key: string; name: string; poly: string } | null; workoutName: string | null; workoutId?: string | null; zones?: number[] | null;
};
export type Saved = { id: string; name: string; b: Block[] };
export type HrData = { avg: number; max: number; hr: number[] };
export type RouteDoc = { key: string; id: string; uid: string | null; name: string; sport: Sport; place: string; len: number; up: number; top: number; poly: string; pts: string; vis: RouteInfo['vis']; group?: string; land?: string; /** Vorschlag für „Mit Tier unterwegs“, frei änderbar. Fehlt er, gibt es keinen */ begleiter?: 'lama' };
/** at: Uhr des Servers, got: wann es hier ankam. still: steht gerade */
export type Live = { uid: string; sport: Sport; at: number; got: number; still?: boolean; steps?: number; up?: number; left?: number | null; start: number; dist: number; /** Ganze Runden davor, siehe session.laps */ lap?: number; elapsed: number; v: number; w: number; grade: number; routeKey: string | null; routeName: string | null; lat: number | null; lon: number | null; /** Aussehen der Figur, siehe look.ts */ look?: string | null; /** Begleittier, siehe tierwahl.ts */ pet?: string | null };
/** Was das Handy an den zweiten Bildschirm schickt */
export type Mirror = { sport: Sport; status: 'running' | 'paused'; rolling: boolean; linked: boolean; demo: boolean; dist: number; lap?: number; elapsed: number; up: number; kcal: number; v: number; grade: number; w: number | null; cad: number | null; hr: number | null; target: number | null; steps: number; left?: number | null; /** Virtueller Gang */ gear?: number | null; /** Laufendes Training */ plan?: { name: string; rest: number; left: number; note: string } | null; routeKey: string | null; routeName: string | null; /** Begleittier, siehe tierwahl.ts */ pet?: string | null };
/** Vorschlag einer Strecke für „Mit Tier unterwegs“ */
export const petHint = (key: string | null | undefined): Haustier | null => { const b = key ? classics.find(c => c.key === key)?.begleiter : null; return b && (ARTEN as readonly string[]).includes(b) ? b : null; };
/** Tier, das im eigenen Training gerade mitkommt, als Text. null: keins */
export const petNow = (): string | null => tierwahl.jetzt(session.settings, session.route?.key, petHint(session.route?.key));
export const COLORS = ['#cbb27f', '#d09a68', '#c98474', '#c9a0a0', '#a9a1c0', '#8fa9bd', '#7fb0a8', '#9dba94'];
/** Früher gespeicherte Profilfarben, gleiche Reihenfolge wie COLORS. Beim Lesen wird daraus der neue Ton */
const OLD = ['#ffd12e', '#ff9838', '#ff6a5e', '#ff8fc7', '#b79bff', '#62b2ff', '#4fd1c5', '#4fd18a'];
const person = (uid: string, d: DocumentData) => ({ uid, ...d, color: COLORS[OLD.indexOf(d.color)] ?? d.color }) as Profile;

export const classics: RouteDoc[] = (classicsRaw as { id: string; name: string; sport: string; place: string; len: number; up: number; top: number; poly: string; pts: string; group: string; land: string; begleiter?: 'lama' }[])
  .map(r => ({ ...r, sport: r.sport as Sport, key: 'c.' + r.id, uid: null, vis: 'public' as const }));

export const GROUPS = [...new Set(classics.map(c => c.group!))];

const activity = (uid: string, id: string, d: DocumentData) => ({ ...d, uid, id }) as Activity;
const routeDoc = (d: DocumentData, id: string) => ({ ...d, id, key: `${d.uid}.${id}` }) as RouteDoc;
const failText = (e: unknown) => {
  const c = (e as { code?: string }).code ?? '';
  const m: Record<string, string> = {
    'auth/email-already-in-use': 'Zu dieser E-Mail gibt es schon ein Konto. Melde dich an.', 'auth/invalid-email': 'Die E-Mail-Adresse stimmt so nicht.',
    'auth/weak-password': 'Das Passwort ist zu kurz. Nimm mindestens 8 Zeichen.', 'auth/invalid-credential': 'E-Mail oder Passwort stimmt nicht.', 'auth/wrong-password': 'Das Passwort stimmt nicht.',
    'auth/too-many-requests': 'Zu viele Versuche. Warte ein paar Minuten.', 'auth/network-request-failed': 'Keine Internetverbindung.', 'unavailable': 'Keine Internetverbindung.',
    'permission-denied': 'Dafür fehlt dir die Berechtigung.', 'resource-exhausted': 'Das Tageskontingent der Datenbank ist aufgebraucht. Morgen geht es weiter.',
  };
  return m[c] ?? (e as Error).message;
};
export { failText };

/** Trainingsplan ohne Konto, nur auf diesem Gerät */
const localPlan = () => { const p = load<unknown>('trainingsplan', null); return planOk(p) ? p : null; };

class Account extends Store {
  /** undefined: wird noch geladen */ plan: TrainPlan | null | undefined = undefined; planError = ''; private past: { uid: string; at: number; list: Promise<Ride[]> } | null = null;
  ready = false; user: User | null = null; profile: Profile | null = null; friendships: Friendship[] = []; people = new Map<string, Profile>(); live = new Map<string, Live>(); /** Früher gespeicherte Watt-Pläne. Neue kommen gerade nicht dazu */ workouts: Saved[] = local();
  private stops: (() => void)[] = []; private liveStops = new Map<string, () => void>(); private lastLive = 0; private liveOn = false; /** Wer mir zuschaut: Konto und wann die letzte Meldung ankam */ private eyeGot = new Map<string, number>(); private eyeStop?: () => void; creating = false;
  constructor() {
    super();
    onAuthStateChanged(auth, u => { if (!this.creating) this.enter(u); });
    session.subscribe(() => { this.pushLive(); this.pushMirror(); });
    setInterval(() => { if (this.live.size) this.emit(); this.pushLive(); this.pushMirror(); }, 5000);
    addEventListener('pagehide', () => { if (this.liveOn && this.user) deleteDoc(doc(db, 'live', this.user.uid)).catch(() => {}); });
  }
  private async enter(u: User | null) {
    this.stops.forEach(f => f()); this.stops = []; this.liveStops.forEach(f => f()); this.liveStops.clear();
    notices.stop(); this.user = u; this.profile = null; this.friendships = []; this.live.clear(); this.people.clear(); this.past = null; this.planError = ''; this.plan = undefined;
    if (!u) { this.workouts = local(); this.plan = localPlan(); this.ready = true; this.emit(); return; }
    try {
      this.profile = await this.person(u.uid);
      const s = await getDoc(doc(db, 'users', u.uid, 'private', 'settings'));
      if (s.exists()) session.setSettings({ ...DEFAULTS, ...s.data() });
    } catch { /* offline: Profil kommt später */ }
    if (this.user !== u) return;
    this.ready = true; this.emit(); notices.start(u.uid, id => this.person(id));
    this.stops.push(onSnapshot(query(collection(db, 'friendships'), where('members', 'array-contains', u.uid)), async snap => {
      const list = snap.docs.map(d => { const x = d.data(); return { id: d.id, other: (x.members as string[]).find(m => m !== u.uid)!, incoming: x.from !== u.uid, ok: x.status === 'ok' }; });
      await Promise.all(list.map(f => this.person(f.other).catch(() => null)));
      if (this.user !== u) return;
      this.friendships = list; this.watchLive(); this.emit();
    }, () => {}));
    const news = planWatch(), slow = setTimeout(() => { if (this.plan === undefined && !this.planError) { this.planError = 'Die Datenbank antwortet nicht. Prüf deine Internetverbindung.'; this.emit(); } }, 12000);
    // Mit includeMetadataChanges, sonst verschweigt Firebase die Bestätigung vom Server und die Seite lädt ewig
    this.stops.push(() => clearTimeout(slow), onSnapshot(doc(db, 'users', u.uid, 'private', 'plan'), { includeMetadataChanges: true }, d => {
      const x = news(d.exists(), d.metadata.fromCache, d.data()); if (!x) return; const mine = localPlan();
      if (x.none && mine) { save('trainingsplan', null); this.plan = mine; this.savePlan(mine).catch(() => save('trainingsplan', mine)); } else this.plan = x.plan;
      this.planError = ''; this.emit();
    }, e => { this.planError = failText(e); this.emit(); }));
    this.stops.push(onSnapshot(collection(db, 'users', u.uid, 'workouts'), snap => {
      this.workouts = snap.docs.map(d => ({ id: d.id, ...d.data() }) as { id: string; name: string; b: string }).map(w => ({ id: w.id, name: w.name, b: safeBlocks(w.b) })).filter(w => ownPlan(w.b)).sort((a, b) => a.name.localeCompare(b.name, 'de')); this.emit();
    }, () => {}));
  }
  get uid() { return this.user?.uid ?? null; }
  get friends() { return this.friendships.filter(f => f.ok).map(f => this.people.get(f.other)).filter((p): p is Profile => !!p); }
  get requests() { return this.friendships.filter(f => !f.ok && f.incoming); }
  relation(uid: string) { return this.friendships.find(f => f.other === uid) ?? null; }
  who(uid: string): Profile { return (uid === this.uid ? this.profile : null) ?? this.people.get(uid) ?? { uid, name: 'Gelöschtes Konto', handle: '', color: '#a3aec2', bio: '' }; }
  async person(uid: string): Promise<Profile | null> {
    const hit = this.people.get(uid); if (hit) return hit;
    const s = await getDoc(doc(db, 'users', uid)); if (!s.exists()) return null;
    const p = person(uid, s.data()); this.people.set(uid, p); return p;
  }

  async signUp(email: string, password: string, name: string, handle: string) {
    this.creating = true;
    try {
      const { user } = await createUserWithEmailAndPassword(auth, email, password);
      try { await this.createProfile(user.uid, name, handle); }
      catch (e) { await deleteUser(user).catch(() => {}); throw (e as { code?: string }).code === 'permission-denied' ? new Error('Dieser Benutzername ist schon vergeben.') : e; }
      this.creating = false; await this.enter(user);
    } finally { this.creating = false; }
  }
  async createProfile(uid: string, name: string, handle: string) {
    if ((await getDoc(doc(db, 'handles', handle))).exists()) throw new Error('Dieser Benutzername ist schon vergeben.');
    const b = writeBatch(db);
    b.set(doc(db, 'handles', handle), { uid });
    b.set(doc(db, 'users', uid), { name, handle, color: COLORS[Math.floor(Math.random() * COLORS.length)], bio: '', createdAt: serverTimestamp() });
    // Eigene Trainings vom Gerät mitnehmen
    local().forEach(w => b.set(doc(db, 'users', uid, 'workouts', w.id), { name: w.name, b: JSON.stringify(w.b) }));
    await b.commit();
  }
  signIn = (email: string, password: string) => signInWithEmailAndPassword(auth, email, password);
  async signOut() { await this.stopLive(); await signOut(auth); }
  async updateProfile(p: Partial<Pick<Profile, 'name' | 'color' | 'bio' | 'look'>>) { await updateDoc(doc(db, 'users', this.uid!), p); this.profile = { ...this.profile!, ...p }; this.people.set(this.uid!, this.profile); this.emit(); }
  async saveSettings(s: Partial<Settings>) { session.setSettings(s); if (this.uid) await setDoc(doc(db, 'users', this.uid, 'private', 'settings'), session.settings); if (s.live === false) await this.stopLive(); }

  /** Trainingsplan speichern oder mit null beenden. Mit Konto liegt er im privaten Bereich, sonst nur auf diesem Gerät */
  async savePlan(p: TrainPlan | null) {
    if (this.uid) { const ref = doc(db, 'users', this.uid, 'private', 'plan'); await (p ? setDoc(ref, p) : deleteDoc(ref)); } else save('trainingsplan', p);
    this.plan = p; this.emit();
  }
  /** Eigene Trainings des letzten Jahres für die Auswertung. Zehn Minuten lang aus dem Speicher, damit nicht jeder Besuch alles neu lädt */
  history(fresh = false): Promise<Ride[]> {
    const uid = this.uid; if (!uid) return Promise.resolve([]); const h = this.past; if (!fresh && h?.uid === uid && Date.now() - h.at < 6e5) return h.list;
    const since = new Date(plus(dayOf(Date.now()), -371) + 'T00:00').getTime(), list = Promise.all([this.activities(uid, 800, since), getDoc(doc(db, 'users', uid, 'private', 'tests'))]).then(([l, t]) => l.map((a): Ride => ({ ...a, testResult: t.data()?.[a.id] ?? null }))), me = { uid, at: Date.now(), list }; this.past = me; list.catch(() => { if (this.past === me) this.past = null; }); return list;
  }

  async efforts(): Promise<Record<string, Effort>> { if (!this.uid) return {}; const d = await getDoc(doc(db, 'users', this.uid, 'private', 'effort')); return (d.data() ?? {}) as Record<string, Effort>; }
  private tuning: Promise<void> | null = null;
  /** Trainingsplan an die neuen Trainings anpassen. Läuft nach dem Speichern und beim Öffnen des Plans */
  tune() { return this.tuning ??= this.retune().finally(() => { this.tuning = null; }); }
  private async retune() {
    const uid = this.uid, p = this.plan; if (!uid || !p) return; const [rides, eff] = await Promise.all([this.history(), this.efforts()]); if (this.uid !== uid || this.plan !== p) return;
    const today = dayOf(Date.now()), m = matchUp(p, rides, today), s = session.settings, q = adapt(p, p.sessions.map((x, i) => ({ ...x, ...m[i] })), rides, eff, formWord(fitness(rides, today)), today, s.ftp, s.hrMax);
    if (q !== p) await this.savePlan(q);
  }

  async search(text: string) {
    const q = text.trim().toLowerCase().replace(/^@/, ''); if (q.length < 2) return [];
    const s = await getDocs(query(collection(db, 'users'), orderBy('handle'), startAt(q), endAt(q + '\uf8ff'), limit(10)));
    const r = s.docs.map(d => person(d.id, d.data())).filter(p => p.uid !== this.uid);
    r.forEach(p => this.people.set(p.uid, p)); return r;
  }
  async befriend(uid: string) {
    const members = [this.uid!, uid].sort();
    await setDoc(doc(db, 'friendships', members.join('_')), { members, from: this.uid, status: 'pending', at: serverTimestamp() });
  }
  accept = (f: Friendship) => updateDoc(doc(db, 'friendships', f.id), { status: 'ok' });
  unfriend = (f: Friendship) => deleteDoc(doc(db, 'friendships', f.id));

  // Aktivitäten
  async saveActivity(r: Result, name: string, vis: 'friends' | 'private') {
    const u = this.uid!, ref = doc(collection(db, 'users', u, 'activities')), hidden = !!r.route && r.route.vis === 'private', s = session.settings;
    const route = r.route && { key: r.route.key, name: r.route.name, poly: r.route.poly };
    const { series, hr, avgHr, maxHr, demo: _d, route: _r, test: _t, effort, testResult, laps, ...rest } = r; this.past = null;
    const b = writeBatch(db);
    b.set(ref, { ...rest, name: hidden && name === r.route!.name ? (r.sport === 'bike' ? 'Private Strecke' : 'Privater Lauf') : name, vis, hrShared: s.shareHr, kudos: [], route: hidden ? null : route, /* Mehrere Runden: Die Zeit gilt für das ganze Training und taugt nicht als Bestzeit der Strecke */ doneKey: r.done && !laps && route && !hidden ? `${r.sport}:${route.key}` : null });
    b.set(doc(ref, 'data', 'series'), series);
    if (hr) b.set(doc(ref, 'data', 'hr'), { avg: avgHr, max: maxHr, hr });
    if (hidden) b.set(doc(ref, 'data', 'own'), { route, name });
    // Puls und Testergebnis gehören nicht ins Training, das Freunde lesen können
    if (testResult) b.set(doc(db, 'users', u, 'private', 'tests'), { [ref.id]: testResult }, { merge: true });
    if (effort) b.set(doc(db, 'users', u, 'private', 'effort'), { [ref.id]: effort }, { merge: true });
    await b.commit(); this.past = null; this.tune().catch(() => {}); return ref.id;
  }
  async activities(uid: string, n = 30, since?: number) {
    const c = collection(db, 'users', uid, 'activities'), mine = uid === this.uid;
    const s = await getDocs(query(c, ...(mine ? [] : [where('vis', '==', 'friends')]), ...(since ? [where('start', '>=', since)] : []), orderBy('start', 'desc'), limit(n)));
    return s.docs.map(d => activity(uid, d.id, d.data()));
  }
  async feed() {
    const ids = [this.uid!, ...this.friends.map(f => f.uid)];
    const all = await Promise.all(ids.map(id => this.activities(id, 12).catch(() => [] as Activity[])));
    return all.flat().sort((a, b) => b.start - a.start).slice(0, 40);
  }
  async activity(uid: string, id: string) {
    const ref = doc(db, 'users', uid, 'activities', id), s = await getDoc(ref); if (!s.exists()) return null;
    const a = activity(uid, id, s.data()), mine = uid === this.uid;
    const [ser, hr, own] = await Promise.all([getDoc(doc(ref, 'data', 'series')), mine || a.hrShared ? getDoc(doc(ref, 'data', 'hr')).catch(() => null) : null, mine ? getDoc(doc(ref, 'data', 'own')) : null]);
    if (own?.exists()) { a.route = own.data().route; a.name = own.data().name; }
    const puls = (hr?.data() ?? null) as HrData | null; /* ältere Trainings: Aussetzer auf 0 zwischen zwei Messungen der Uhr schließen, höchstens 15 Sekunden */ if (puls?.hr?.length) puls.hr = fillHr(puls.hr, Math.max(1, Math.ceil(15 / Math.max(1, a.dur / puls.hr.length))));
    return { a, series: (ser.data() ?? null) as Series | null, hr: puls };
  }
  async kudos(a: Activity, on: boolean) {
    const b = writeBatch(db), me = this.uid!, n = doc(db, 'users', a.uid, 'notices', kudosNotice(a.id, me)); b.update(doc(db, 'users', a.uid, 'activities', a.id), { kudos: on ? arrayUnion(me) : arrayRemove(me) });
    if (on) b.set(n, { kind: 'kudos', from: me, aid: a.id, name: a.name, sport: a.sport, at: serverTimestamp() }); else b.delete(n); await b.commit();
  }
  setVis = (a: Activity, vis: 'friends' | 'private') => updateDoc(doc(db, 'users', a.uid, 'activities', a.id), { vis });
  async deleteActivity(a: Activity) {
    this.past = null;
    const ref = doc(db, 'users', a.uid, 'activities', a.id), [c, n] = await Promise.all([getDocs(collection(ref, 'comments')), getDocs(query(collection(db, 'users', a.uid, 'notices'), where('aid', '==', a.id)))]), b = writeBatch(db);
    c.docs.forEach(d => { const to = d.data().to; if (to && to !== a.uid) b.delete(doc(db, 'users', to, 'notices', replyNotice(d.id))); });
    [...c.docs, ...n.docs].forEach(d => b.delete(d.ref)); ['series', 'hr', 'own'].forEach(k => b.delete(doc(ref, 'data', k))); b.delete(ref); if (a.sport === 'bike') ['effort', 'tests'].forEach(k => b.set(doc(db, 'users', a.uid, 'private', k), { [a.id]: deleteField() }, { merge: true })); await b.commit(); this.past = null;
  }
  comments(a: { uid: string; id: string }, fn: (c: Comment[]) => void) {
    return onSnapshot(query(collection(db, 'users', a.uid, 'activities', a.id, 'comments'), orderBy('at'), limit(100)), async s => {
      const l = s.docs.map(d => ({ id: d.id, uid: d.data().uid as string, text: d.data().text as string, re: d.data().re as string | undefined, to: d.data().to as string | undefined, at: (d.data().at as Timestamp | null)?.toMillis() ?? Date.now() }));
      await Promise.all([...new Set(l.flatMap(c => c.to ? [c.uid, c.to] : [c.uid]))].map(u => this.person(u).catch(() => null))); this.counts.set(a.id, l.length); fn(l);
    }, () => {});
  }
  /** Zuletzt bekannte Zahl der Kommentare je Training */
  counts = new Map<string, number>();
  async commentCount(a: Activity) { const n = (await getCountFromServer(collection(db, 'users', a.uid, 'activities', a.id, 'comments'))).data().count; this.counts.set(a.id, n); return n; }
  /** Eine Antwort (re) meldet sich nur bei dem, dem man antwortet. Wie bei jedem Kommentar erfährt es auch, wem das Training gehört */
  async comment(a: Activity, text: string, re?: Comment) {
    const me = this.uid!, c = doc(collection(db, 'users', a.uid, 'activities', a.id, 'comments')), n = { from: me, aid: a.id, cid: c.id, name: a.name, sport: a.sport, text, at: serverTimestamp() };
    const send = (tell: boolean) => { const b = writeBatch(db); b.set(c, { uid: me, text, at: serverTimestamp(), ...(re && { re: re.id, to: re.uid }) });
      if (tell) b.set(doc(db, 'users', re!.uid, 'notices', replyNotice(c.id)), { ...n, kind: 'reply', owner: a.uid });
      if (a.uid !== me && !(tell && re!.uid === a.uid)) b.set(doc(db, 'users', a.uid, 'notices', commentNotice(c.id)), { ...n, kind: 'comment' }); return b.commit(); };
    // Darf der andere das Training nicht mehr sehen, geht die Antwort trotzdem raus, nur ohne Nachricht an ihn
    if (re && re.uid !== me) await send(true).catch(e => { if (e.code !== 'permission-denied') throw e; return send(false); }); else await send(false);
  }
  async uncomment(a: Activity, c: Comment) { const b = writeBatch(db); b.delete(doc(db, 'users', a.uid, 'activities', a.id, 'comments', c.id)); b.delete(doc(db, 'users', a.uid, 'notices', commentNotice(c.id))); if (c.to) b.delete(doc(db, 'users', c.to, 'notices', replyNotice(c.id))); await b.commit(); }

  /** Bestzeiten auf einer Strecke: du und deine Freunde, je Person die schnellste */
  async times(key: string, sport: Sport) {
    const k = `${sport}:${key}`, ids = [this.uid!, ...this.friends.map(f => f.uid)];
    const r = await Promise.all(ids.map(id => getDocs(query(collection(db, 'users', id, 'activities'), where('doneKey', '==', k), ...(id === this.uid ? [] : [where('vis', '==', 'friends')]), orderBy('dur'), limit(1))).then(s => s.docs.map(d => activity(id, d.id, d.data())), () => [])));
    return r.flat().sort((a, b) => a.dur - b.dur);
  }

  // Strecken
  async myRoutes(uid = this.uid!) {
    const c = collection(db, 'users', uid, 'routes');
    const s = await Promise.all(uid === this.uid ? [getDocs(c)] : [getDocs(query(c, where('vis', '==', 'friends')))]);
    return s.flatMap(x => x.docs.map(d => routeDoc(d.data(), d.id))).sort((a, b) => a.name.localeCompare(b.name, 'de'));
  }
  async friendRoutes() { return (await Promise.all(this.friends.map(f => this.myRoutes(f.uid).catch(() => [])))).flat(); }
  async publicRoutes() { const s = await getDocs(query(collectionGroup(db, 'routes'), where('vis', '==', 'public'), limit(60))); return s.docs.map(d => routeDoc(d.data(), d.id)).filter(r => r.uid !== this.uid); }
  async route(key: string): Promise<RouteDoc | null> {
    if (key.startsWith('c.')) return classics.find(c => c.key === key) ?? null;
    const [uid, id] = key.split('.'); if (!uid || !id || !this.uid) return null;
    const s = await getDoc(doc(db, 'users', uid, 'routes', id)); return s.exists() ? routeDoc(s.data(), id) : null;
  }
  async addRoute(name: string, sport: Sport, vis: RouteInfo['vis'], t: Track) {
    const ref = doc(collection(db, 'users', this.uid!, 'routes'));
    await setDoc(ref, { uid: this.uid, name, sport, vis, place: '', len: Math.round(length(t)), up: Math.round(ascent(t.ele)), top: Math.round(Math.max(...t.ele)), poly: sketch(t), pts: encode(t) });
    return `${this.uid}.${ref.id}`;
  }
  updateRoute = (r: RouteDoc, p: Partial<Pick<RouteDoc, 'name' | 'vis' | 'sport'>>) => updateDoc(doc(db, 'users', r.uid!, 'routes', r.id), p);
  deleteRoute = (r: RouteDoc) => deleteDoc(doc(db, 'users', r.uid!, 'routes', r.id));

  // Live
  private watchLive() {
    const want = new Set(this.friends.map(f => f.uid));
    for (const [id, stop] of this.liveStops) if (!want.has(id)) { stop(); this.liveStops.delete(id); this.live.delete(id); }
    for (const id of want) if (!this.liveStops.has(id)) this.liveStops.set(id, onSnapshot(doc(db, 'live', id), s => {
      if (s.exists()) {
        // Nur die erste Meldung kann alt sein. Danach zählt die Ankunft, damit falsch gehende Uhren nicht stören
        const x = s.data({ serverTimestamps: 'estimate' }), at = (x.at as Timestamp).toMillis(), was = this.live.get(id);
        this.live.set(id, { ...x, uid: id, at, got: !was ? Math.min(at, Date.now()) : was.at === at ? was.got : Date.now() } as Live);
      } else { this.live.delete(id); this.glides.delete(id); }
      this.emit();
    }, () => { this.liveStops.delete(id); this.live.delete(id); setTimeout(() => { if (this.user) this.watchLive(); }, 5000); })); // abgelehnte Abfrage später neu versuchen
  }
  get liveNow() { return [...this.live.values()].filter(l => Date.now() - l.got < 45000); }
  /** Freunde, die meinem Training gerade zuschauen. Wer sich 50 s nicht meldet, zählt nicht mehr */
  get eyes() { const t = Date.now(); return [...this.eyeGot].filter(([, g]) => t - g < 50000).map(([id]) => this.who(id)); }
  private watchEyes() { this.eyeStop?.(); let first = true; this.eyeStop = onSnapshot(collection(db, 'live', this.uid!, 'eyes'), s => { for (const c of s.docChanges()) { if (c.type === 'removed') this.eyeGot.delete(c.doc.id); else { const at = (c.doc.data({ serverTimestamps: 'estimate' }).at as Timestamp | undefined)?.toMillis() ?? 0; /* Nur die erste Meldung kann alt sein */ this.eyeGot.set(c.doc.id, first ? Math.min(Date.now(), at) : Date.now()); } } first = false; this.emit(); }, () => {}); }
  /** Zuschauen melden, solange die Seite offen und sichtbar ist. Liefert das Aufräumen */
  watch(uid: string) { const me = this.uid; if (!me || uid === me) return () => {}; const d = doc(db, 'live', uid, 'eyes', me), put = () => { if (document.visibilityState === 'visible') setDoc(d, { at: serverTimestamp() }).catch(() => {}); }, weg = () => { deleteDoc(d).catch(() => {}); }, i = window.setInterval(put, 20000); put(); document.addEventListener('visibilitychange', put); addEventListener('pagehide', weg); return () => { clearInterval(i); document.removeEventListener('visibilitychange', put); removeEventListener('pagehide', weg); weg(); }; }
  private glides = new Map<string, Glide & { key: string }>();
  /** Wo ist jemand jetzt? Zwischen zwei Meldungen läuft die Position mit dem letzten Tempo weiter */
  where(l: Live, total = Infinity): Glide {
    const now = Date.now(), key = l.start + ' ' + l.routeKey, was = this.glides.get(l.uid);
    const g = glide(was?.key === key ? was : undefined, Math.min(total, l.dist - (l.lap && isFinite(total) ? l.lap * total : 0) + l.v * Math.min(20, (now - l.got) / 1000)), l.v, now), r = { ...g, d: Math.min(total, g.d) };
    this.glides.set(l.uid, { ...r, key }); return r;
  }
  private sent = { d: 0, v: 0, still: false }; private rest = 0; private liveBusy = false; private soon: number | undefined;
  private pushLive() {
    const s = session, on = s.status !== 'idle' && !s.demo && s.settings.live && !!this.uid && !!this.profile;
    if (!on) { if (this.liveOn && s.status === 'idle') this.stopLive(); return; }
    // In der Pause bleibt man bis zu 10 Minuten sichtbar
    const now = Date.now(), move = s.status === 'running' && !s.autoPaused && s.device.state === 'on', v = move ? s.v : 0, gap = now - this.lastLive;
    if (move) this.rest = 0; else { if (!this.liveOn) return; this.rest ||= now; if (now - this.rest > 600000) { this.stopLive(); return; } }
    // Zuschauer rechnen selbst weiter. Neu schicken, sobald ihre Rechnung nicht mehr stimmt, sonst nur ab und zu
    const run = s.sport === 'run', off = Math.abs(s.dist - this.sent.d - this.sent.v * gap / 1000);
    const due = !this.liveOn || (!move !== this.sent.still ? gap >= 1000 : !move ? gap >= 28000 : gap >= 3000 && (off > (run ? 2 : 6) || Math.abs(v - this.sent.v) > .5 || gap >= (run ? 10000 : 5000)));
    // Pause und Weiter gleich nachreichen, wenn es gerade zu früh ist
    if (!due || this.liveBusy) { if (this.liveOn && !move !== this.sent.still) this.soon ??= window.setTimeout(() => { this.soon = undefined; this.pushLive(); }, 500); return; }
    if (!this.liveOn) this.watchEyes(); this.lastLive = now; this.liveOn = true; this.liveBusy = true; this.sent = { d: s.dist, v, still: !move };
    // Private Strecken verraten nie ihren Ort
    const pet = petNow(), open = s.route && s.route.vis !== 'private' ? s.route : null, p = open ? { lat: at5(open.track, s.pos, 'lat'), lon: at5(open.track, s.pos, 'lon') } : { lat: null, lon: null };
    setDoc(doc(db, 'live', this.uid!), { sport: s.sport, at: serverTimestamp(), start: s.start, dist: Math.round(s.dist * 10) / 10, ...(s.laps ? { lap: s.laps } : {}), elapsed: Math.round(s.elapsed), v: Math.round(v * 100) / 100, still: !move, steps: run ? s.stepCount : 0, up: Math.round(s.up), left: s.route?.vis !== 'private' ? s.left : null, w: move ? Math.round(s.shownPower ?? 0) : 0, grade: Math.round(s.grade * 10) / 10, routeKey: open?.key ?? null, routeName: open?.name ?? null, ...(pet ? { pet } : {}), ...(lookOk(this.profile?.look) ? { look: this.profile!.look } : {}), ...p }).catch(() => {}).finally(() => { this.liveBusy = false; });
  }
  private async stopLive() { if (!this.liveOn || !this.uid) return; this.liveOn = false; this.lastLive = 0; this.liveBusy = false; this.eyeStop?.(); this.eyeStop = undefined; this.eyeGot.clear(); await deleteDoc(doc(db, 'live', this.uid)).catch(() => {}); }

  // Zweiter Bildschirm: Das Gerät mit Bluetooth schickt nur, solange anderswo jemand mit demselben Konto zuschaut
  private viewers: (() => void) | null = null; private wanted = 0; private mirrored = 0; private sending = false; private sentGear: number | null = null;
  private pushMirror() {
    const s = session, uid = this.uid;
    if (!uid || !this.profile || s.status === 'idle') {
      if (this.viewers) { this.viewers(); this.viewers = null; this.wanted = 0; if (this.mirrored && uid) deleteDoc(doc(db, 'users', uid, 'private', 'screen')).catch(() => {}); this.mirrored = 0; }
      return;
    }
    this.viewers ??= onSnapshot(doc(db, 'users', uid, 'private', 'viewer'), d => {
      const at = (d.data({ serverTimestamps: 'estimate' })?.at as Timestamp | undefined)?.toMillis() ?? 0; this.wanted = Date.now() - at < 120000 ? Date.now() + 90000 : 0; this.pushMirror();
    }, () => { this.viewers = null; });
    // Ohne Netz nichts aufstauen: erst wieder schicken, wenn das Letzte angekommen ist
    if (Date.now() > this.wanted || this.sending || Date.now() - this.mirrored < (s.shifted === this.sentGear ? 2000 : 600)) return;
    this.mirrored = Date.now(); this.sending = true; this.sentGear = s.shifted;
    const m: Mirror = { sport: s.sport, status: s.status === 'paused' ? 'paused' : 'running', rolling: !s.autoPaused, linked: s.device.state === 'on', demo: s.demo, dist: Math.round(s.dist * 10) / 10, lap: s.laps, elapsed: Math.round(s.elapsed), up: Math.round(s.up), kcal: Math.round(s.kcal), v: Math.round(s.v * 100) / 100, grade: Math.round(s.grade * 10) / 10, w: s.shownPower, cad: s.cadence === null ? null : Math.round(s.cadence), hr: s.hr, target: s.target, steps: s.sport === 'run' ? s.stepCount : 0, left: s.left, gear: s.shifted, plan: s.planNow, routeKey: s.route?.key ?? null, routeName: s.route?.name ?? null, pet: petNow() };
    setDoc(doc(db, 'users', uid, 'private', 'screen'), { ...m, at: serverTimestamp() }).catch(() => {}).finally(() => { this.sending = false; });
  }
  /** Am großen Bildschirm zuschauen. null: gerade läuft nichts */
  watchMirror(fn: (m: Mirror | null) => void) {
    const uid = this.uid!, me = doc(db, 'users', uid, 'private', 'viewer'), here = () => { setDoc(me, { at: serverTimestamp() }).catch(() => {}); }; here();
    const beat = setInterval(here, 40000), bye = () => { deleteDoc(me).catch(() => {}); }; addEventListener('pagehide', bye);
    const stop = onSnapshot(doc(db, 'users', uid, 'private', 'screen'), d => {
      const x = d.data({ serverTimestamps: 'estimate' }), old = !x || Date.now() - (x.at as Timestamp).toMillis() > 90000; fn(old ? null : x as Mirror);
    }, () => fn(null));
    return () => { clearInterval(beat); removeEventListener('pagehide', bye); stop(); bye(); };
  }

  /** Konto samt allen Daten löschen */
  async deleteAccount(password: string) {
    const u = this.user!, uid = u.uid, handle = this.profile?.handle;
    await reauthenticateWithCredential(u, EmailAuthProvider.credential(u.email!, password));
    const friendships = this.friendships; this.stops.forEach(f => f()); this.stops = []; this.liveStops.forEach(f => f()); this.liveStops.clear();
    const acts = await getDocs(collection(db, 'users', uid, 'activities'));
    for (const d of acts.docs) await this.deleteActivity(activity(uid, d.id, d.data()));
    for (const c of ['routes', 'workouts', 'notices', 'private']) for (const d of (await getDocs(collection(db, 'users', uid, c))).docs) await deleteDoc(d.ref);
    // Hat der andere die Freundschaft schon gelöscht, lehnen die Regeln ab: dann ist nichts mehr zu tun
    for (const f of friendships) await deleteDoc(doc(db, 'friendships', f.id)).catch(e => { if (e.code !== 'permission-denied') throw e; });
    await deleteDoc(doc(db, 'live', uid));
    if (handle) { const b = writeBatch(db); b.delete(doc(db, 'handles', handle)); b.delete(doc(db, 'users', uid)); await b.commit(); }
    localStorage.clear(); await deleteUser(u);
  }
}
const at5 = (t: Track, d: number, k: 'lat' | 'lon') => { let i = 0; while (i < t.d.length - 1 && t.d[i] < d) i++; return Math.round(t[k][i] * 1e5) / 1e5; };
const safeBlocks = (s: string) => { try { const b = JSON.parse(s); return Array.isArray(b) ? b.filter(blockOk) : []; } catch { return []; } };
function local(): Saved[] {
  try { const l = JSON.parse(localStorage.getItem('workouts') ?? ''); if (Array.isArray(l)) return l.filter(w => w?.id && typeof w.name === 'string' && Array.isArray(w.b) && w.b.every(blockOk) && ownPlan(w.b)); } catch { /* nichts gespeichert */ }
  return [];
}
const cache = new Map<string, Track>();
export function toInfo(r: RouteDoc): RouteInfo { let t = cache.get(r.pts); if (!t) { t = decode(r.pts); cache.set(r.pts, t); } return { key: r.key, name: r.name, vis: r.vis, poly: r.poly, track: t }; }
export const account = new Account();
