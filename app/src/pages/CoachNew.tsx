import { useMemo, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { dayOf, GOALS, goalOf, info, levelFrom, makePlan, MINUTES, mondayOf, noon, plus, WEEKS, weekInfo, type GoalId, type Level, type Wish } from '../lib/coach';
import { account, failText } from '../lib/data';
import { num } from '../lib/format';
import { session } from '../lib/session';
import { useStore } from '../lib/store';
import { Num } from '../components/Num';
import { PlanStairs } from '../components/PlanStairs';
import { Confirm, Note, Seg, useLoad } from '../components/ui';
import { dateOf, KIND } from './Coach';
const DAYS = ['Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag', 'Sonntag'], span = (m: number) => m < 60 ? `${m} Minuten` : m === 60 ? '1 Stunde' : `${num(m / 60, m % 60 ? (m % 30 ? 2 : 1) : 0)} Stunden`;
/** Plan zusammenstellen. Rechts steht sofort, was dabei herauskommt */
export function CoachNew() {
  const a = useStore(account), ftp = useStore(session).settings.ftp, nav = useNavigate(), today = dayOf(Date.now()), monday = mondayOf(today), old = a.plan, h = useLoad(() => account.history().catch(() => []), [a.uid]);
  const [goal, setGoal] = useState<GoalId>(old?.goal ?? 'ftp'), [days, setDays] = useState<number[]>(old?.days ?? [0, 60, 0, 60, 0, 90, 0]), [weeks, setWeeks] = useState(old && WEEKS.includes(old.weeks) ? old.weeks : 8), [lvl, setLvl] = useState<Level | null>(null), [tests, setTests] = useState(old?.tests ?? true), [soon, setSoon] = useState<boolean | null>(null), [err, setErr] = useState(''), [busy, setBusy] = useState(false);
  const level = lvl ?? levelFrom(h.v ?? [], today) ?? old?.level ?? 0, left = days.filter((m, i) => m && plus(monday, i) >= today).length, full = days.filter(Boolean).length, can = left > 0, now = can && (soon ?? left === full);
  const wish: Wish = { goal, weeks, start: now ? monday : plus(monday, 7), days, level, tests }, plan = useMemo(() => makePlan(wish), [goal, weeks, days, level, tests, now, today]), g = goalOf(goal), t = plan.sessions.filter(s => s.kind === 'test'), need = Math.min(...g.tests.map(r => info(r).min)), first = weekInfo(plan, 0), min = plan.sessions.reduce((s, x) => s + info(x.ref).min, 0), most = Math.max(...plan.phases.map((_, w) => weekInfo(plan, w).min)), bad = full < 2;
  const go = async () => { setBusy(true); setErr(''); try { await account.savePlan(plan); nav('/plan'); } catch (e) { setErr('Der Plan ließ sich nicht speichern. ' + failText(e)); setBusy(false); } };
  return <main className="page neu"><div><Link to="/plan" className="back">Zum Trainingsplan</Link><h1>Plan erstellen</h1></div>
    <div className="cols build"><div className="buildform">
      <fieldset className="goals"><legend>Was willst du erreichen?</legend><div>{GOALS.map(x => <label key={x.id}><input type="radio" name="ziel" checked={goal === x.id} onChange={() => setGoal(x.id)} /><b>{x.name}</b><span>{x.line}</span></label>)}</div></fieldset>
      <fieldset className="week7"><legend>Wann hast du Zeit?</legend><p className="dim">Wie lange du an diesem Tag höchstens fahren kannst. Einen Tag pro Woche lässt Rampe immer frei.</p><div className="daypick">{DAYS.map((d, i) => <label key={d} className={days[i] ? 'on' : ''}>{d}<select aria-label={d} value={days[i]} onChange={e => setDays(days.map((m, k) => k === i ? +e.target.value : m))}><option value={0}>frei</option>{MINUTES.map(m => <option key={m} value={m}>{span(m)}</option>)}</select></label>)}</div>{bad && <Note bad>Wähl mindestens zwei Tage, sonst bringt ein Plan wenig.</Note>}</fieldset>
      <fieldset><legend>Wie viele Wochen?</legend><Seg label="Wochen" value={String(weeks)} set={v => setWeeks(+v)} items={WEEKS.map(w => [String(w), String(w)] as [string, string])} /></fieldset>
      <fieldset><legend>Wie viel fährst du gerade pro Woche?</legend><Seg label="Bisheriges Training" value={String(level)} set={v => setLvl(+v as Level)} items={[['0', 'Unter 2 Stunden'], ['1', '2 bis 5 Stunden'], ['2', 'Über 5 Stunden']]} /><p className="dim">{lvl === null && levelFrom(h.v ?? [], today) !== null ? 'Vorausgewählt nach deinen letzten vier Wochen. ' : ''}Danach richtet sich, wie sanft der Plan beginnt.</p></fieldset>
      <fieldset><legend>Test und Start</legend><label className="check"><input type="checkbox" checked={tests} onChange={e => setTests(e.target.checked)} /><span><b>Am Anfang und am Ende testen</b><small>So siehst du, was der Plan gebracht hat.</small></span></label>{tests && !t.length && !bad && <Note>Der Test für dieses Ziel dauert {need} Minuten. Gib an einem Tag mehr Zeit an, sonst entfällt er.</Note>}
        <Seg label="Beginn" value={now ? 'jetzt' : 'dann'} set={v => setSoon(v === 'jetzt')} items={[...(can ? [['jetzt', 'Diese Woche'] as ['jetzt', string]] : []), ['dann', `Montag, ${dateOf(plus(monday, 7))}`]]} />
        <Num label="Deine FTP" unit="W" v={ftp} lo={50} hi={600} set={v => account.saveSettings({ ftp: v }).catch(e => setErr(failText(e)))} /><p className="dim">Alle Watt richten sich danach. Kennst du sie nicht, lass den Wert stehen und übernimm nach dem ersten FTP-Test das Ergebnis.</p></fieldset>
    </div>
    <aside className="preview"><h2>Dein Plan</h2>{bad ? <p className="dim">Sobald du zwei Tage gewählt hast, siehst du ihn hier.</p> : <><PlanStairs plan={plan} />
      <ul className="facts"><li><b>{plan.sessions.length} Trainings</b>, zusammen {num(min / 60)} Stunden, höchstens {num(most / 60, 1)} pro Woche</li><li>{plan.phases.includes('Erholung') ? 'Die Belastung steigt langsam, jede vierte Woche ist zur Erholung' : 'Die Belastung steigt langsam an'}{tests ? ', die letzte ist leichter, damit du beim Test frisch bist' : ''}</li><li>Nach einem harten Tag kommt immer ein ruhiger oder freier</li><li>Du kannst jede Einheit verschieben. Fährst du mit Pulsgurt, passt Rampe den Plan an, wenn dein Puls ungewöhnlich hoch oder niedrig ist</li>{t.length > 1 && <li>{info(t[0].ref).unit.name} am {t.map(s => dateOf(s.d)).join(', ').replace(/, ([^,]*)$/, ' und am $1')}</li>}</ul>
      <h3>So beginnt er</h3><ul className="firstweek">{first.l.map(s => <li key={s.d}><span>{DAYS[(new Date(noon(s.d)).getDay() + 6) % 7]}</span><b>{info(s.ref).unit.name}</b><small>{info(s.ref).min} Min., {KIND[s.kind]}</small></li>)}</ul></>}
      <Note bad>{err}</Note>{old ? <Confirm className="btn main big" ask="Alten Plan wirklich ersetzen?" run={go}>{busy ? 'Speichert' : 'Plan starten'}</Confirm> : <button type="button" className="btn main big" disabled={bad || busy || old === undefined} onClick={go}>{busy ? 'Speichert' : 'Plan starten'}</button>}
      <p className="dim">Hast du eine Vorerkrankung oder lange keinen Sport gemacht, sprich vorher mit deiner Ärztin oder deinem Arzt.</p></aside></div></main>;
}
