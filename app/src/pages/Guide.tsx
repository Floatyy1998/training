import { useState, type ReactNode } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { AUTO, autoUrl, DIST, distUrl, isIphone, KCAL, kcalUrl } from '../lib/health';
import { load, save } from '../lib/store';
import { Seg } from '../components/ui';

// Namen und Aussehen der Aktionen wie auf einem deutschen iPhone mit iOS 26
type Step = { find?: string; pick?: string; card: ReactNode; where?: string; todo: ReactNode[]; in?: 1 | 2; part?: string };
const V = ({ children }: { children: ReactNode }) => <span className="chip">{children}</span>;
const ROW = (k: string, v: ReactNode) => <span className="crow"><span>{k}</span>{v}</span>;
const REPEAT = <V>Objekt wiederholen</V>, WORT = <V>Wörterbuchwert</V>, CALC = <V>Ergebnis der Berechnung</V>;

const read = (key: string, name: string, part?: string): Step[] => [
  { part, in: 1, find: 'Wörterbuchwert', pick: 'Wörterbuchwert abrufen', card: <><V>Wert</V> für <V>{key}</V> in {REPEAT} abrufen</>, todo: [<>Zieh die Aktion über „Wiederholung beenden“, falls sie darunter gelandet ist. Sie muss eingerückt sein.</>, <>Tippe auf <b>Schlüssel</b> und schreib <b>{key}</b>.</>, <>Tippe auf das <b>letzte Feld</b> und wähle <b>Objekt wiederholen</b>. Nimm nicht die Variable mit „Index“ im Namen.</>] },
  { in: 1, find: 'Variable', pick: 'die mit „festlegen“, nicht „abrufen“ oder „hinzufügen“', card: <>Variable „<V>{name}</V>“ auf {WORT} festlegen</>, todo: [<>Zieh sie direkt unter die Aktion davor.</>, <>Tippe auf <b>Variablenname</b> und schreib <b>{name}</b>.{name !== key && <> Hier steht mit Absicht ein anderes Wort als eben.</>}</>, <>Im zweiten Feld muss <b>Wörterbuchwert</b> stehen. Das passiert meistens von selbst.</>] },
];
const log = (typ: string, unit: string, value: ReactNode, what: string): Step => ({ in: 2, find: 'Health', pick: 'Health-Messung protokollieren', card: <><span>Health-Messung protokollieren</span>{ROW('Typ', <V>{typ}</V>)}{ROW('Wert', <>{value} <V>{unit}</V></>)}{ROW('Datum', <V>Bis</V>)}</>, todo: [<>Zieh sie <b>in</b> das „Wenn“, also direkt darunter und über „Ende von ‚Wenn‘“. Sie ist dann doppelt eingerückt.</>, <>Bei <b>Typ</b> wählst du <b>Schritte</b>. Fragt das iPhone nach dem Zugriff, tippe auf <b>Erlauben</b>.</>, <>Bei <b>Wert</b> setzt du die Variable <b>{what}</b> ein.</>, <>Bei <b>Datum</b> setzt du die Variable <b>Bis</b> ein.</>] });
const actions = (typ: string, unit: string): Step[] => [
  { part: 'Daten vom Training holen', find: 'Wörterbuch', pick: 'Wörterbuch aus Eingabe abrufen', card: <>Wörterbuch aus <V>Kurzbefehleingabe</V> abrufen</>, todo: [<>Tippe auf <b>Eingabe</b> und wähle die Variable <b>Kurzbefehleingabe</b>.</>, <>Darüber erscheint ein Kasten „Apps und 18 weitere von Nirgendwo erhalten“. Der ist richtig, lass ihn stehen.</>] },
  { find: 'Wörterbuchwert', pick: 'Wörterbuchwert abrufen', card: <><V>Wert</V> für <V>Abschnitte</V> in <V>Wörterbuch</V> abrufen</>, todo: [<>Tippe auf <b>Schlüssel</b> und schreib <b>Abschnitte</b>, mit großem A.</>, <>Die beiden anderen Felder bleiben so.</>] },
  { find: 'Wiederholen', pick: 'Mit jedem Objekt wiederholen', card: <>Mit jedem Objekt aus {WORT} wiederholen</>, todo: [<>Steht im Feld noch „Objekte“, tippe darauf und wähle <b>Wörterbuchwert</b>.</>, <>Darunter erscheint „Wiederholung beenden“. <b>Alles Weitere kommt zwischen diese beiden Kästen.</b></>] },
  ...read('Von', 'Von', 'Zeiten und Schritte merken'), ...read('Bis', 'Bis'), ...read('Schritte', 'Neu'),
  { part: 'Schon gezählte Schritte abziehen', in: 1, find: 'Health', pick: 'Health-Messungen suchen', card: <><span><V>Health-Messungen</V> suchen, die <V>Alle</V> der folgenden Bedingungen erfüllen</span>{ROW('Typ ist', <V>{typ}</V>)}<span className="crow">Startdatum <V>ist zwischen</V> <V>Von</V> und <V>Bis</V></span>{unit === 'km' && ROW('Einheit', <V>km</V>)}</>, todo: [<>Bei <b>Typ ist</b> wählst du <b>Schritte</b>. Manchmal steht dort danach „Steps“, das ist dasselbe.</>, <>Tippe auf <b>Filter hinzufügen</b> und wähle <b>Startdatum</b>.</>, <>Hinter „Startdatum“ steht ein Vergleich, zum Beispiel „ist heute“. Tippe darauf und wähle <b>ist zwischen</b>.</>, <>Jetzt gibt es zwei Datumsfelder. Setz ins erste die Variable <b>Von</b> und ins zweite <b>Bis</b>.</>, <>Einheit, Gruppieren, Sortieren und Beschränken lässt du, wie sie sind.</>] },
  { in: 1, find: 'Statistik', pick: 'Statistik berechnen', card: <><V>Summe</V> von <V>Health-Messungen</V> berechnen</>, todo: [<>Tippe auf <b>Durchschnitt</b> und wähle <b>Summe</b>.</>] },
  { in: 1, find: 'Berechnen', pick: 'Berechnen', card: <><V>Neu</V> <V>−</V> <V>Summe</V></>, todo: [<>Ins erste Feld die Variable <b>Neu</b>.</>, <>Tippe auf das <b>+</b> in der Mitte und wähle <b>−</b>.</>, <>Ins letzte Feld die Variable <b>Summe</b>.</>] },
  { part: 'Den Rest eintragen', in: 1, find: 'Wenn', pick: 'Wenn', card: <><span>Wenn <V>Alle</V> erfüllt sind:</span><span className="crow">{CALC} <V>ist größer als</V> <V>0</V></span><span className="crow"><V>Summe</V> <V>hat einen beliebigen Wert</V></span></>, todo: [<>Ins erste Feld die Variable <b>Ergebnis der Berechnung</b>, dahinter <b>ist größer als</b> und die Zahl <b>0</b>. Auf dem iPhone stehen die Wörter manchmal in anderer Reihenfolge.</>, <>Tippe auf das kleine <b>+</b> am Ende des Kastens. Es kommt eine zweite Bedingung dazu: Variable <b>Summe</b>, dahinter <b>hat einen beliebigen Wert</b>.</>, <>Oben im Kasten muss <b>Alle</b> stehen. Steht dort „Beliebige“, tippe darauf und ändere es. Sonst werden die Schritte doppelt eingetragen.</>, <>Erscheint ein Kasten „Sonst“, lösch ihn mit dem x oder lass ihn leer.</>] },
  log(typ, unit, CALC, 'Ergebnis der Berechnung'),
  { in: 1, find: 'Wenn', pick: 'Wenn', card: <>Wenn <V>Summe</V> <V>hat keinen Wert</V></>, todo: [<>Das ist ein <b>zweites</b> „Wenn“. Zieh es zwischen „Ende von ‚Wenn‘“ und „Wiederholung beenden“.</>, <>Setz die Variable <b>Summe</b> ein und wähle dahinter <b>hat keinen Wert</b>.</>, <>Es wird gebraucht, wenn iPhone und Watch gar nichts gezählt haben.</>] },
  log(typ, unit, <V>Neu</V>, 'Neu'),
];
const STEPS = actions('Schritte', 'Anzahl'), WEG = 'Geh- und Laufstrecke', DALL = actions(WEG, 'km');
/** „Rampe Strecke“ ist eine Kopie von „Rampe Abgleich“, nur diese Aktionen ändern sich */
const dlog = (card: ReactNode, where: string, what: string): Step => ({ where, card, todo: [<>Tippe bei <b>Typ</b> auf „Schritte“ und wähle <b>{WEG}</b>. Fragt das iPhone nach dem Zugriff, tippe auf <b>Erlauben</b>.</>, <>Hinter dem Wert muss <b>km</b> stehen, nicht m.</>, <>Prüf, ob bei <b>Wert</b> noch <b>{what}</b> und bei <b>Datum</b> noch <b>Bis</b> steht. Beim Ändern des Typs kann beides verschwinden, dann setz es neu ein.</>] });
const DSTEPS: Step[] = [
  { where: '„Health-Messungen suchen“, etwa in der Mitte', card: DALL[9].card, todo: [<>Tippe bei <b>Typ ist</b> auf „Schritte“ oder „Steps“ und wähle <b>{WEG}</b>. Auf manchen iPhones heißt es etwas anders, zum Beispiel „Gehen + Laufen“. Fragt das iPhone nach dem Zugriff, tippe auf <b>Erlauben</b>.</>, <>Steht dort eine <b>Einheit</b>, wähle <b>km</b>.</>, <>Prüf, ob darunter noch <b>Startdatum ist zwischen Von und Bis</b> steht. Fehlt es, füg den Filter neu hinzu.</>] },
  dlog(DALL[13].card, 'die erste „Health-Messung protokollieren“', 'Ergebnis der Berechnung'),
  dlog(DALL[15].card, 'die zweite „Health-Messung protokollieren“, ganz unten', 'Neu'),
];
const KSTEPS: Step[] = [{ find: 'Health', pick: 'Health-Messung protokollieren', card: <><span>Health-Messung protokollieren</span>{ROW('Typ', <V>Aktivitätsenergie</V>)}{ROW('Wert', <><V>Kurzbefehleingabe</V> <V>kcal</V></>)}{ROW('Datum', <span className="dim">leer</span>)}</>, todo: [<>Bei <b>Typ</b> wählst du <b>Aktivitätsenergie</b>. Fragt das iPhone nach dem Zugriff, tippe auf <b>Erlauben</b>.</>, <>Bei <b>Wert</b> setzt du die Variable <b>Kurzbefehleingabe</b> ein. Dahinter muss <b>kcal</b> stehen.</>, <>Das <b>Datum</b> bleibt leer.</>, <>Darüber erscheint ein Kasten „Apps und 18 weitere von Nirgendwo erhalten“. Der ist richtig, lass ihn stehen.</>] }];

function Name({ n }: { n: string }) {
  const [ok, setOk] = useState(false);
  return <div className="kbname"><code>{n}</code><button className="btn small" onClick={() => navigator.clipboard.writeText(n).then(() => setOk(true), () => {})}>{ok ? 'Kopiert' : 'Namen kopieren'}</button></div>;
}
function Steps({ list, id }: { list: Step[]; id: string }) {
  const key = 'kb-' + id, [done, setDone] = useState<number[]>(() => load<number[]>(key, []));
  const set = (d: number[]) => { setDone(d); save(key, d); }, next = list.findIndex((_, i) => !done.includes(i));
  return <><ol className="kb">{list.map((s, i) => { const ok = done.includes(i); return <li key={i} className={(ok ? 'ok' : '') + (i === next ? ' next' : '')}>
    {s.part && <h3>{s.part}</h3>}
    <label className="check"><input type="checkbox" checked={ok} onChange={() => set(ok ? done.filter(x => x !== i) : [...done, i])} /><span><b>{s.where ? 'Änderung' : 'Aktion'} {i + 1} von {list.length}</b>{s.where && <small>Such im Kurzbefehl: {s.where}</small>}{s.find && <small>Such nach „{s.find}“ und tippe auf: {s.pick}</small>}</span></label>
    <ol className="kbtodo">{s.todo.map((t, k) => <li key={k}>{t}</li>)}</ol>
    <p className="dim">So sieht es danach aus:</p><div className={'act2 in' + (s.in ?? 0)}>{s.card}</div></li>; })}</ol>
    {done.length > 0 && <button className="link" onClick={() => set([])}>Alle Haken entfernen</button>}</>;
}
/** Alle Aktionen untereinander, zum Vergleichen mit dem iPhone */
const All = ({ list }: { list: Step[] }) => <div className="kball">{list.map((s, i) => <div key={i}>
  {i === 14 && <div className="act2 in1 end">Ende von „Wenn“</div>}<div className={'act2 in' + (s.in ?? 0)}>{s.card}</div></div>)}<div className="act2 in1 end">Ende von „Wenn“</div><div className="act2 end">Wiederholung beenden</div></div>;

type Tab = 'kcal' | 'steps' | 'dist';
export function Guide() {
  const from = (useLocation().state as { from?: string; tab?: Tab } | null), [tab, setTab] = useState<Tab>(from?.tab ?? 'kcal'), kcal = tab === 'kcal', dist = tab === 'dist', steps = tab === 'steps', what = dist ? WEG : steps ? 'Schritte' : 'Aktivitätsenergie', phone = isIphone();
  const test = () => { const part = [{ von: Date.now() - 60000, bis: Date.now(), m: 1 }]; return dist ? distUrl(100, part) : steps ? autoUrl(1, part) : kcalUrl(1); };
  return <main className="page mid guide"><h1>Kurzbefehle einrichten</h1>
    <p>Eine Website darf nicht selbst in Apple Health schreiben. Das übernimmt ein Kurzbefehl auf deinem iPhone, den du einmal anlegst. Danach reicht nach jedem Training ein Tipp.</p>
    {from?.from && <Link to={from.from}>Zurück zum Training</Link>}
    <Seg label="Welcher Kurzbefehl" value={tab} set={setTab} items={[['kcal', 'Kalorien'], ['steps', 'Schritte'], ['dist', 'Strecke']]} />
    <p>{dist ? 'Eine Kopie von „Rampe Abgleich“ mit 3 Änderungen, etwa 5 Minuten. Er trägt deine Kilometer ein und zieht vorher ab, was iPhone und Watch schon gemessen haben.' : steps ? `${STEPS.length} Aktionen, etwa 15 Minuten. Er trägt deine Schritte ein und zieht vorher ab, was iPhone und Watch schon gezählt haben. Hak jede Aktion ab, dann findest du nach dem Wechsel zwischen den Apps deine Stelle wieder.` : 'Nur eine Aktion, etwa 2 Minuten. Er trägt die verbrannten Kalorien ein. Apps wie Yazio lesen sie dann aus Health.'}</p>

    {dist ? <section key="da"><h2>Kurzbefehl kopieren</h2><ol className="kbtodo">
      <li>Öffne auf dem iPhone die App <b>Kurzbefehle</b>. Du brauchst dort den fertigen Kurzbefehl <b>{AUTO}</b>. Hast du ihn noch nicht, richte ihn zuerst ein: <button className="link" onClick={() => { setTab('steps'); scrollTo(0, 0); }}>Zur Anleitung für die Schritte</button></li>
      <li>Halte <b>{AUTO}</b> in der Übersicht gedrückt und tippe auf <b>Duplizieren</b>. Das Original bleibt, wie es ist.</li>
      <li>Öffne die <b>Kopie</b> zum Bearbeiten. Tippe oben auf den Namen, dann auf <b>Umbenennen</b>, und gib ihr genau diesen Namen:</li></ol><Name n={DIST} /></section>
    : <section key={tab + 'a'}><h2>Neuen Kurzbefehl anlegen</h2><ol className="kbtodo">
      <li>Öffne auf dem iPhone die App <b>Kurzbefehle</b>. Fehlt sie, lade sie aus dem App Store.</li><li>Tippe auf das <b>Plus</b>.</li>
      <li>Tippe oben auf den Namen, dann auf <b>Umbenennen</b>, und gib ihm genau diesen Namen, mit Leerzeichen und großen Anfangsbuchstaben:</li></ol><Name n={steps ? AUTO : KCAL} /></section>}

    <section><h2>Diese Handgriffe brauchst du immer wieder</h2><dl className="kbhow">
      <dt>Eine Aktion hinzufügen</dt><dd>Tippe unten auf <b>Suchen</b>, gib den Namen ein und tippe auf den Treffer. Neue Aktionen landen ganz unten.</dd>
      <dt>Eine Variable einsetzen</dt><dd>Alles in <V>Blau</V> ist ein Feld. Tippe darauf. Über der Tastatur erscheint eine Leiste mit Variablen, dort wählst du sie aus. Fehlt sie, tippe auf <b>Variable auswählen</b> und dann auf das kleine Feld unter der Aktion, aus der sie kommt. Den Namen einer Variable selbst einzutippen funktioniert nicht.</dd>
      {steps && <><dt>Eine Aktion verschieben</dt><dd>Halte den Kasten gedrückt, bis er sich löst, und zieh ihn an die richtige Stelle. Was in einer Wiederholung oder einem „Wenn“ steckt, ist eingerückt.</dd></>}</dl></section>

    <section key={tab + 'b'}><h2>{dist ? 'Diese drei Stellen ändern' : steps ? 'Die Aktionen der Reihe nach' : 'Die Aktion'}</h2>{dist && <p>Alles andere bleibt gleich, auch das Wort „Schritte“ beim Schlüssel im Wörterbuch.</p>}<Steps key={tab} id={tab} list={dist ? DSTEPS : steps ? STEPS : KSTEPS} /></section>
    {!kcal && <section><h2>Vergleichen</h2><p>So muss der ganze Kurzbefehl aussehen. Achte vor allem auf die Einrückung.</p><All list={dist ? DALL : STEPS} /></section>}

    <section key={tab + 'c'}><h2>Testen</h2>
      {phone ? <><p>{kcal ? 'Der Knopf trägt 1 kcal ein.' : `Leg das iPhone eine Minute hin, ohne zu gehen. Der Knopf trägt dann ${dist ? '0,1 km' : 'einen Schritt'} ein.`} Schau danach in Health bei <b>{what}</b> unter „Alle Daten anzeigen“ nach. Dort muss <b>genau ein</b> neuer Eintrag von Kurzbefehle stehen. Du kannst ihn wieder löschen.</p>
        <a className="btn big main" href={test()} onClick={e => { e.currentTarget.href = test(); }}>{dist ? '0,1 km' : steps ? '1 Schritt' : '1 kcal'} zum Test eintragen</a></> : <p>Öffne diese Seite auf deinem iPhone, dort steht hier ein Knopf zum Testen.</p>}
      <p>Drück nicht auf Play in der App Kurzbefehle. Dort fehlen die Daten vom Training.</p></section>

    <section><h2>Wenn etwas nicht klappt</h2><dl className="kbhow">
      <dt>„Kurzbefehl nicht gefunden“</dt><dd>Der Name stimmt nicht genau. Kopier ihn oben und füg ihn ein.</dd>
      <dt>Der Eintrag ist da, zählt oben in der Summe aber nicht mit</dt><dd>Health bevorzugt dann eine andere Quelle, zum Beispiel dein iPhone. Such in Health nach <b>{what}</b>, scroll ganz nach unten und tippe auf <b>Datenquellen & Zugriff</b>, dann oben auf <b>Bearbeiten</b>. Zieh <b>Kurzbefehle</b> an den drei Strichen ganz nach oben und tippe auf <b>Fertig</b>. Die Reihenfolge gilt nur für diese eine Art. Trag nichts noch einmal ein, sonst zählt es doppelt.</dd>
      <dt>„Der Health-Zugriff ist deaktiviert“</dt><dd>Öffne Health, such nach <b>{what}</b>, scroll ganz nach unten zu <b>Datenquellen & Zugriff</b> und schalte <b>Kurzbefehle</b> ein. Bleibt die Meldung, starte das iPhone neu. Hilft auch das nicht, lade die App Kurzbefehle neu aus dem App Store. Prüf vorher in den Einstellungen unter deinem Namen und iCloud, ob Kurzbefehle eingeschaltet ist, sonst gehen deine Kurzbefehle verloren.</dd>
      {dist && <><dt>Die Zahl ist viel zu groß oder zu klein</dt><dd>Irgendwo steht m statt km. Prüf die Einheit an allen drei geänderten Stellen und lösch den falschen Eintrag in Health.</dd></>}
      {!kcal ? <><dt>{dist ? 'Die Strecke steht' : 'Die Schritte stehen'} doppelt da</dt><dd>Im ersten „Wenn“ fehlt die zweite Bedingung, oder dort steht „Beliebige“ statt „Alle“.</dd>
        <dt>Es wird nichts eingetragen</dt><dd>Prüf das zweite „Wenn“ mit „hat keinen Wert“ und ob alle Aktionen über „Wiederholung beenden“ stehen. Hat das iPhone in der Zeit selbst schon genug {dist ? 'Strecke gemessen' : 'Schritte gezählt'}, gibt es auch nichts einzutragen.</dd>
        <dt>{dist ? 'Es ist zu wenig Strecke' : 'Es sind zu wenige Schritte'}</dt><dd>Hattest du Watch und iPhone beide am Körper, zählen beide dasselbe, und es wird zu viel abgezogen. Leg das iPhone beim Laufen ab.</dd></>
        : <dt>Es wird 0 eingetragen</dt>}{kcal && <dd>Bei „Wert“ steckt nicht die Variable Kurzbefehleingabe.</dd>}
      <dt>Du hast dich vertippt</dt><dd>In Health kannst du Einträge unter „Alle Daten anzeigen“ nach links wischen und löschen.</dd></dl></section>
    {from?.from && <Link to={from.from} className="btn big">Zurück zum Training</Link>}
  </main>;
}
