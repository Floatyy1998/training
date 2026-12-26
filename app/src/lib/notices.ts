import { collection, doc, getDoc, getDocs, limit, onSnapshot, orderBy, query, setDoc, Timestamp, writeBatch, type DocumentData } from 'firebase/firestore';
import { db } from './firebase';
import { Store } from './store';
import type { Sport } from './session';

/** Jemand hat dir Respekt gegeben, ein Training von dir kommentiert oder dir auf einen Kommentar geantwortet. owner: wem das Training gehört, nur bei Antworten */
export type Notice = { id: string; kind: 'kudos' | 'comment' | 'reply'; from: string; owner?: string; aid: string; name: string; sport: Sport; text?: string; at: number };
export const kudosNotice = (aid: string, from: string) => `k_${aid}_${from}`;
export const commentNotice = (cid: string) => 'c_' + cid;
export const replyNotice = (cid: string) => 'r_' + cid;

class Notices extends Store {
  list: Notice[] = []; seen = Infinity; /** Gerade eben angekommen, für die kleine Einblendung */ fresh: Notice | null = null;
  private uid: string | null = null; private stops: (() => void)[] = []; private hide = 0;
  get unread() { return this.list.filter(n => n.at > this.seen).length; }
  stop() { this.stops.forEach(f => f()); this.stops = []; this.uid = null; this.list = []; this.seen = Infinity; this.dismiss(); }
  dismiss() { clearTimeout(this.hide); this.fresh = null; this.emit(); }
  async start(uid: string, person: (uid: string) => Promise<unknown>) {
    this.stop(); this.uid = uid; const began = Date.now(), mark = doc(db, 'users', uid, 'private', 'notices');
    try { if (!(await getDoc(mark)).exists()) await this.fill(uid); } catch { /* offline: beim nächsten Mal */ }
    if (this.uid !== uid) return;
    this.stops.push(onSnapshot(mark, s => { this.seen = s.data()?.seen ?? 0; this.emit(); }, () => {}));
    this.stops.push(onSnapshot(query(collection(db, 'users', uid, 'notices'), orderBy('at', 'desc'), limit(30)), async s => {
      const read = (id: string, d: DocumentData) => ({ ...d, id, at: (d.at as Timestamp | null)?.toMillis() ?? Date.now() }) as Notice, l = s.docs.map(d => read(d.id, d.data())), added = s.docChanges().filter(c => c.type === 'added').map(c => c.doc.id);
      await Promise.all([...new Set(l.map(n => n.from))].map(p => person(p).catch(() => null)));
      if (this.uid !== uid) return;
      this.list = l; const n = l.find(x => added.includes(x.id) && x.at > began - 3000 && x.at > this.seen);
      if (n) { clearTimeout(this.hide); this.fresh = n; this.hide = window.setTimeout(() => this.dismiss(), 8000); }
      this.emit();
    }, () => {}));
  }
  read() { const at = this.list[0]?.at ?? 0; if (!this.uid || at <= this.seen) return; this.seen = at; setDoc(doc(db, 'users', this.uid, 'private', 'notices'), { seen: at }).catch(() => {}); this.dismiss(); }
  /** Beim allerersten Mal: Was schon vor den Benachrichtigungen da war, nachtragen. Wann Respekt kam, ist nicht gespeichert, deshalb zählt der Beginn des Trainings */
  private async fill(uid: string) {
    const acts = (await getDocs(query(collection(db, 'users', uid, 'activities'), orderBy('start', 'desc'), limit(30)))).docs, have = new Set((await getDocs(collection(db, 'users', uid, 'notices'))).docs.map(d => d.id)), all: [string, DocumentData][] = [];
    await Promise.all(acts.map(async a => {
      const x = a.data(), base = { aid: a.id, name: x.name, sport: x.sport };
      for (const from of (x.kudos ?? []) as string[]) all.push([kudosNotice(a.id, from), { ...base, kind: 'kudos', from, at: Timestamp.fromMillis(x.start) }]);
      for (const c of (await getDocs(query(collection(a.ref, 'comments'), orderBy('at', 'desc'), limit(20)))).docs) { const y = c.data(); if (y.uid !== uid && !have.has(replyNotice(c.id))) all.push([commentNotice(c.id), { ...base, kind: 'comment', cid: c.id, from: y.uid, text: y.text, at: y.at }]); }
    }));
    const b = writeBatch(db); all.filter(([id]) => !have.has(id)).slice(0, 200).forEach(([id, d]) => b.set(doc(db, 'users', uid, 'notices', id), d));
    b.set(doc(db, 'users', uid, 'private', 'notices'), { seen: 0 }); await b.commit();
  }
}
export const notices = new Notices();
