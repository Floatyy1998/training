import { useEffect, useMemo, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { canUndo, move, slots, undo } from '../lib/adapt';
import { between, dayOf, delay, ease, fitness, formWord, goalOf, info, matchUp, noon, plus, weekAt, weekInfo, weekly, type FormWord, type Kind, type Planned, type Ride, type State, type TrainPlan } from '../lib/coach';
import { account, failText } from '../lib/data';
import { hours } from '../lib/format';
import { toWorkout } from '../lib/library';
import { sample } from '../lib/sample';
import { session } from '../lib/session';
import { useStore } from '../lib/store';
import { planSteps } from '../lib/workouts';
import { Load } from '../components/Load';
import { Plan } from '../components/Plan';
import { PlanNav } from '../components/PlanNav';
import { PlanStairs } from '../components/PlanStairs';
import { Confirm, Fig, Icon, Note, useLoad } from '../components/ui';
import { Start } from './Workouts';

export const KIND: Record<Kind, string> = { test: 'Test', hart: 'Hart', lang: 'Lange Fahrt', locker: 'Locker' };
const DATE = new Intl.DateTimeFormat('de-DE', { day: 'numeric', month: 'long' }), SHORT = new Intl.DateTimeFormat('de-DE', { day: 'numeric', month: 'numeric' }), WD = new Intl.DateTimeFormat('de-DE', { weekday: 'long' });
export const dateOf = (d: string) => DATE.format(noon(d));
type Item = Planned & { state: State; ride: Ride | null };

/** Trainingsplan mit allem, was die gefahrenen Trainings dazu sagen */
export function Coach() {
  const a = useStore(account), [q] = useSearchParams(), demo = q.has('beispiel'), ex = useMemo(() => demo ? sample() : null, [demo]), h = useLoad(() => ex ? Promise.resolve(ex.rides) : account.history(), [a.uid, ex]);
  // Falls das Anpassen nach dem Speichern nicht geklappt hat, zum Beispiel ohne Verbindung
  useEffect(() => { if (!ex && a.uid && a.plan && h.v) account.tune().catch(() => {}); }, [ex, a.uid, !!a.plan, h.v]);
  const today = dayOf(Date.now()), plan = ex ? ex.plan : a.plan, rides = h.v ?? [], items: Item[] = useMemo(() => { if (!plan) return []; const m = matchUp(plan, rides, today); return plan.sessions.map((s, i) => ({ ...s, ...m[i] })); }, [plan, h.v, today]);
  if (plan === undefined && !a.planError || h.busy && !h.v && !h.e) return <main className="page"><h1>Trainingsplan</h1><p className="dim">Lädt</p></main>;
  const word = formWord(fitness(rides, today)), insight = (a.uid || ex) && <section className="toinsight"><div><h2>{word.name}</h2><p>{word.text}</p></div><Link to={'/plan/auswertung' + (demo ? '?beispiel' : '')} className="btn big">Zur Auswertung</Link></section>;
  return <main className="page coach"><PlanNav demo={demo} />
    {ex && <Note>Das ist ein Beispiel mit erfundenen Werten. <Link to="/plan/neu">Eigenen Plan erstellen</Link></Note>}
    {a.planError && !ex && <Note bad>Dein Plan lässt sich gerade nicht laden. {a.planError}</Note>}
    {h.e && <Note bad>Deine Trainings lassen sich gerade nicht laden, deshalb fehlt die Auswertung. {failText(h.e)}</Note>}
    {plan ? <Current plan={plan} items={items} rides={rides} word={word} today={today} demo={!!ex} insight={insight} /> : !a.planError && <section className="invite"><h1>Trainingsplan</h1><p>Sag, was du verbessern willst und wann du Zeit hast. Rampe stellt dir die passenden Trainings zusammen, plant Erholung ein, passt sich an deine Tagesform an und misst mit einem Test am Anfang und am Ende, was es gebracht hat.</p><div className="row"><Link to="/plan/neu" className="btn main big">Plan erstellen</Link>{!rides.length && <Link to="/plan?beispiel" className="btn big">Beispiel ansehen</Link>}</div></section>}
    {!a.uid && !ex && plan && <Note>Ohne Konto bleibt der Plan nur auf diesem Gerät, und gefahrene Trainings werden nicht abgehakt. <Link to="/anmelden" state={{ to: '/plan' }}>Anmelden</Link></Note>}
    {!plan && insight}
  </main>;
}

function Current({ plan, items, rides, word, today, demo, insight }: { insight: React.ReactNode; plan: TrainPlan; items: Item[]; rides: Ride[]; word: FormWord; today: string; demo: boolean }) {
  const goal = goalOf(plan.goal), now = weekAt(plan, today), over = now >= plan.weeks, at = Math.max(0, Math.min(plan.weeks - 1, now)), [pick, setPick] = useState<number | null>(null), sel = Math.min(pick ?? at, plan.weeks - 1), w = weekInfo(plan, sel), [err, setErr] = useState('');
  const all = weekly(rides, today, Math.max(1, now + 1)), rode = plan.phases.map((_, i) => all.find(x => x.from === plus(plan.start, i * 7))?.tss ?? 0), list = items.filter(s => s.d >= w.from && s.d < plus(w.from, 7)), past = items.filter(s => s.d < today || s.ride), done = past.filter(s => s.ride).length, test = items.find(s => s.kind === 'test' && s.d >= today && !s.ride);
  const keep = (p: TrainPlan | null) => account.savePlan(p).then(() => { setErr(''); setPick(null); }, e => setErr(failText(e))), recent = plan.changes?.at(-1) && between(dayOf(plan.changes.at(-1)!.at), today) <= 7 ? plan.changes.at(-1)! : null, older = (plan.changes ?? []).filter(c => c !== recent).reverse(), shift = demo ? undefined : (s: Item, to: string) => keep(move(plan, s, to)), tuned = (s: Item) => !!plan.changes?.some(c => c.after.some(x => x.d === s.d && x.ref === s.ref)), missed = items.filter(s => s.state === 'verpasst' && s.d >= plus(today, -10)).length;
  return <>
    <header className="titlerow"><div><h1>{goal.name}</h1><p>{over ? `Geschafft, der Plan über ${plan.weeks} Wochen ist zu Ende.` : now < 0 ? `Los geht es am ${dateOf(items[0]?.d ?? plan.start)}, der Plan dauert ${plan.weeks} Wochen.` : `Woche ${now + 1} von ${plan.weeks}.${past.length ? ` ${done} von ${past.length} Trainings gefahren.` : ''}${test ? test.d === today ? ' Heute ist Test.' : ` Nächster Test am ${dateOf(test.d)}.` : ''}`}</p></div>{over && !demo && <Link to="/plan/neu" className="btn main big">Neuen Plan erstellen</Link>}</header>
    <Note bad>{err}</Note>
    <div className="planboard"><section aria-label="Alle Wochen"><PlanStairs plan={plan} rode={rode} now={over ? undefined : now} sel={sel} set={setPick} /><div className="keys"><span><i className="box soll" />Geplante Belastung</span><span><i className="box ist" />Gefahren</span></div></section>
      <section className="pweek"><h2>{sel === now ? 'Diese Woche' : `Woche ${sel + 1}`}</h2><p className="dim">{SHORT.format(noon(w.from))} bis {SHORT.format(noon(plus(w.from, 6)))}, {PHASE[w.phase]}</p>
        {list.length ? <ul>{list.map(s => <Row key={s.d + s.ref} s={s} today={today} week={sel === now} tuned={tuned(s)} plan={plan} items={items} shift={shift} />)}</ul> : <p>In dieser Woche ist nichts geplant.</p>}
        {sel === now && list.some(s => s.state !== 'fertig') && <p className="dim">{demo ? '' : 'Passt ein Tag nicht, verschieb die Einheit mit den Pfeilen. '}Fährst du sie einfach an einem anderen Tag dieser Woche, zählt sie auch.</p>}{older.length > 0 && <details><summary>Frühere Anpassungen</summary><ul className="older">{older.map(c => <li key={c.at + c.text}><small>{dateOf(dayOf(c.at))}</small><p>{c.text}</p></li>)}</ul></details>}</section>
      <div className="planside">{!over && <Today items={items} word={word} today={today} demo={demo} plan={plan} shift={shift} />}{recent && <div className="note adapted" role="status"><b>Plan angepasst</b><p>{recent.text}</p>{!demo && canUndo(plan, recent, today, d => items.some(s => s.d === d && s.ride)) && <Confirm className="btn small" ask="Wirklich zurücknehmen?" run={() => keep(undo(plan, recent))}>Zurücknehmen</Confirm>}</div>}{insight}
    {!demo && !over && <section className="change"><h2>Etwas dazwischengekommen?</h2><p>{missed > 1 ? `In den letzten zehn Tagen sind ${missed} Trainings ausgefallen. ` : ''}Warst du krank oder im Urlaub, verschieb den Plan. Alles, was noch offen ist, rückt dann eine Woche nach hinten.</p>
      <div className="row"><Confirm className="btn" ask="Wirklich verschieben?" run={() => keep(delay(plan, today, items.map(s => !!s.ride)))}>Eine Woche verschieben</Confirm><Link to="/plan/neu" className="btn">Neuen Plan erstellen</Link><Confirm className="btn quiet" ask="Plan wirklich löschen?" run={() => keep(null)}>Plan löschen</Confirm></div></section>}</div></div>
  </>;
}
const PHASE: Record<TrainPlan['phases'][number], string> = { Aufbau: 'Aufbau: Dein Körper gewöhnt sich an die Belastung', Steigerung: 'Steigerung: Die Einheiten werden länger und härter', Zuspitzung: 'Zuspitzung: die härtesten Einheiten für dein Ziel', Erholung: 'Erholung: Jetzt wirst du stärker, also fahr wirklich weniger', Abschluss: 'Abschluss: wenig Belastung, damit du beim Test frisch bist', Pause: 'Pause: Der Plan geht danach weiter' };

type Shift = ((s: Item, to: string) => Promise<void>) | undefined;
/** Neuen Tag wählen. Der beste ist markiert, Nachteile stehen dabei */
function Days({ s, plan, items, today, shift, close }: { s: Item; plan: TrainPlan; items: Item[]; today: string; shift: Shift; close: () => void }) {
  const l = slots(plan, s, today, x => items.some(i => i.d === x.d && i.ride)); return <div className="days" role="group" aria-label="Neuer Tag">{l.length ? l.map(x => <button key={x.d} type="button" className={x.best ? 'best' : ''} onClick={() => { shift?.(s, x.d); close(); }}><b>{x.d === today ? 'Heute' : WD.format(noon(x.d))}</b><small>{SHORT.format(noon(x.d))}</small><span>{[x.best && 'Passt am besten', x.swap && `Tauscht mit „${info(x.swap.ref).unit.name}“`, x.tight && 'Zwei harte Tage hintereinander'].filter(Boolean).join('. ') || 'Frei'}</span></button>) : <p>Bis zum Wochenende ist kein passender Tag mehr frei.</p>}<button type="button" className="btn quiet small" onClick={close}>Abbrechen</button></div>;
}
function Row({ s, today, week, tuned, plan, items, shift }: { s: Item; today: string; week: boolean; tuned: boolean; plan: TrainPlan; items: Item[]; shift: Shift }) {
  const [open, setOpen] = useState(false), can = shift && !s.ride && (s.d >= today || week);
  const { unit, min, tss } = info(s.ref), ftp = useStore(session).settings.ftp, late = s.state === 'verpasst' && week;
  const text = s.state === 'fertig' ? 'Gefahren' : s.state === 'anders' ? 'Anders gefahren' : s.state === 'heute' ? 'Heute' : late ? 'Noch nachholen' : s.state === 'verpasst' ? 'Ausgefallen' : KIND[s.kind];
  return <li className={(can ? 'can ' : '') + s.state + (s.d === today ? ' isnow' : '')}><Link to={'/trainings/' + s.ref}><span className="wd">{WD.format(noon(s.d))}<small>{SHORT.format(noon(s.d))}</small></span><Plan steps={planSteps(unit.plan, ftp).filter(z => !z.ladder || z.w < ftp * 1.4)} ftp={ftp} hi={ftp * 1.4} line={false} /><span className="nm"><b>{s.state === 'anders' && s.ride ? s.ride.name : unit.name}</b><small>{s.ride ? `${hours(s.ride.dur)}, Belastung ${Math.round(s.ride.tss)}` : `${min} Min., Belastung ${tss}`}{tuned && ', angepasst'}</small></span><span className="st">{text}</span></Link>{can && <button type="button" className="mv" aria-expanded={open} aria-label={`„${unit.name}“ verschieben`} title="Verschieben" onClick={() => setOpen(!open)}><Icon n="move" /></button>}{open && <Days s={s} plan={plan} items={items} today={today} shift={shift} close={() => setOpen(false)} />}</li>;
}

function Today({ items, word, today, demo, plan, shift }: { items: Item[]; word: FormWord; today: string; demo: boolean; plan: TrainPlan; shift: Shift }) {
  const [open, setOpen] = useState(false);
  const mine = items.find(s => s.d === today), s = mine && !mine.ride ? mine : items.find(x => x.d > today && !x.ride), ftp = useStore(session).settings.ftp; if (!s) return null;
  const { unit, min, tss } = info(s.ref), now = s === mine, soft = now ? ease(s, word) : null, days = Math.round((noon(s.d) - noon(today)) / 864e5), u2 = soft ? info(soft).unit : null;
  return <section className="ptoday"><h2>{now ? 'Heute' : days === 1 ? 'Morgen' : days < 7 ? `Am ${WD.format(noon(s.d))}` : `Am ${dateOf(s.d)}`}</h2>{!now && <p className="dim">{mine?.ride ? 'Das Training für heute hast du geschafft.' : 'Heute ist frei. Erholung gehört zum Plan.'}</p>}
    <div className="bigplan"><Plan steps={planSteps(unit.plan, ftp).filter(z => !z.ladder || z.w < ftp * 1.4)} ftp={ftp} line={false} /></div><h3><Link to={'/trainings/' + s.ref}>{unit.name}</Link></h3><p>{unit.text}</p>
    <dl className="figs"><Fig k="Dauer" v={min} u="Min." /><Load v={tss} /><Fig k="Art" v={KIND[s.kind]} /></dl>
    {soft && u2 && <Note>Du bist gerade sehr müde. Fahr heute lieber locker und hol die harte Einheit später in der Woche nach. <Link to={'/trainings/' + soft}>{u2.name}</Link></Note>}
    {now && !demo && <><Start w={() => toWorkout(unit)} />{open ? <Days s={s} plan={plan} items={items} today={today} shift={shift} close={() => setOpen(false)} /> : <button type="button" className="btn later" onClick={() => setOpen(true)}>Heute keine Zeit</button>}</>}</section>;
}
