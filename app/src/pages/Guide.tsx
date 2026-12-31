import { useState, type ReactNode } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { AUTO, autoUrl, DIST, distUrl, isIphone } from '../lib/health';
import { load, save } from '../lib/store';
import { Seg } from '../components/ui';

// Namen und Aussehen der Aktionen wie auf einem deutschen iPhone mit iOS 26
type Step = { key?: string; find?: string; pick?: string; card: ReactNode; where?: string; todo: ReactNode[]; in?: 1 | 2 | 3; part?: string; ends?: [string, number][] };
const V = ({ children }: { children: ReactNode }) => <span className="chip">{children}</span>;
const ROW = (k: string, v: ReactNode) => <span className="crow"><span>{k}</span>{v}</span>;
const REPEAT = <V>Objekt wiederholen</V>, REPEAT2 = <V>Objekt wiederholen 2</V>, WORT = <V>Wörterbuchwert</V>, CALC = <V>Ergebnis der Berechnung</V>;
const WENN = 'Ende von „Wenn“', RUNDE = 'Wiederholung beenden';

const read = (key: string, name: string, part?: string): Step[] => [
  { part, in: 1, find: 'Wörterbuchwert', pick: 'Wörterbuchwert abrufen', card: <><V>Wert</V> für <V>{key}</V> in {REPEAT} abrufen</>, todo: [<>Zieh die Aktion über „Wiederholung beenden“, falls sie darunter gelandet ist. Sie muss eingerückt sein.</>, <>Tippe auf <b>Schlüssel</b> und schreib <b>{key}</b>.</>, <>Tippe auf das <b>letzte Feld</b> und wähle <b>Objekt wiederholen</b>. Nimm nicht die Variable mit „Index“ im Namen.</>] },
  { in: 1, find: 'Variable', pick: 'die mit „festlegen“, nicht „abrufen“ oder „hinzufügen“', card: <>Variable „<V>{name}</V>“ auf {WORT} festlegen</>, todo: [<>Zieh sie direkt unter die Aktion davor.</>, <>Tippe auf <b>Variablenname</b> und schreib <b>{name}</b>.{name !== key && <> Hier steht mit Absicht ein anderes Wort als eben.</>}</>, <>Im zweiten Feld muss <b>Wörterbuchwert</b> stehen. Das passiert meistens von selbst.</>] },
];
const log = (key: string, typ: string, unit: string, value: ReactNode, what: string): Step => ({ key, in: 2, find: 'Health', pick: 'Health-Messung protokollieren', card: <><span>Health-Messung protokollieren</span>{ROW('Typ', <V>{typ}</V>)}{ROW('Wert', <>{value} <V>{unit}</V></>)}{ROW('Datum', <V>Angepasstes Datum</V>)}</>, todo: [<>Zieh sie <b>in</b> das „Wenn“, also direkt darunter und über „Ende von ‚Wenn‘“. Sie ist dann doppelt eingerückt.</>, <>Bei <b>Typ</b> wählst du <b>Schritte</b>. Fragt das iPhone nach dem Zugriff, tippe auf <b>Erlauben</b>.</>, <>Bei <b>Wert</b> setzt du die Variable <b>{what}</b> ein.</>, <>Bei <b>Datum</b> setzt du <b>Angepasstes Datum</b> ein, das Ergebnis vom zweiten Kasten „Datum anpassen“. Nimm nicht „Bis“: Zur Trainingszeit misst auch die Watch, und Health zählt zur selben Zeit nur eine Quelle.</>], ends: key === 'log2' ? [[WENN, 1], [RUNDE, 0]] : [[WENN, 1]] });
// Die Suche in Health kennt nur ganze Tage. Darum holt der Kurzbefehl alle Messungen von heute und prüft in einer zweiten Wiederholung, welche im Abschnitt begonnen haben
const actions = (typ: string, unit: string): Step[] => [
  { part: 'Daten vom Training holen', find: 'Wörterbuch', pick: 'Wörterbuch aus Eingabe abrufen', card: <>Wörterbuch aus <V>Kurzbefehleingabe</V> abrufen</>, todo: [<>Tippe auf <b>Eingabe</b> und wähle die Variable <b>Kurzbefehleingabe</b>.</>, <>Darüber erscheint ein Kasten „Apps und 18 weitere von Nirgendwo erhalten“. Der ist richtig, lass ihn stehen.</>] },
  { find: 'Wörterbuchwert', pick: 'Wörterbuchwert abrufen', card: <><V>Wert</V> für <V>Abschnitte</V> in <V>Wörterbuch</V> abrufen</>, todo: [<>Tippe auf <b>Schlüssel</b> und schreib <b>Abschnitte</b>, mit großem A.</>, <>Die beiden anderen Felder bleiben so.</>] },
  { find: 'Wiederholen', pick: 'Mit jedem Objekt wiederholen', card: <>Mit jedem Objekt aus {WORT} wiederholen</>, todo: [<>Steht im Feld noch „Objekte“, tippe darauf und wähle <b>Wörterbuchwert</b>.</>, <>Darunter erscheint „Wiederholung beenden“. <b>Alles Weitere kommt zwischen diese beiden Kästen.</b></>] },
  { in: 1, find: 'Nichts', pick: 'Nichts', card: <>Nichts</>, todo: [<>Zieh die Aktion über „Wiederholung beenden“. Sie muss eingerückt sein.</>, <>Sie hat keine Felder.</>] },
  { in: 1, find: 'Variable', pick: 'die mit „festlegen“, nicht „abrufen“ oder „hinzufügen“', card: <>Variable „<V>Treffer</V>“ auf <V>Nichts</V> festlegen</>, todo: [<>Zieh sie direkt unter „Nichts“.</>, <>Tippe auf <b>Variablenname</b> und schreib <b>Treffer</b>.</>, <>Im zweiten Feld muss <b>Nichts</b> stehen. So beginnt jeder Abschnitt des Trainings mit einer leeren Liste.</>] },
  ...read('Von', 'Von', 'Zeiten und Schritte merken'), ...read('Bis', 'Bis'), ...read('Dauer', 'Dauer'), ...read('Schritte', 'Neu'),
  { key: 'suche', part: 'Messungen aus dem Training heraussuchen', in: 1, find: 'Health', pick: 'Health-Messungen suchen', card: <><span><V>Health-Messungen</V> suchen, die <V>Alle</V> der folgenden Bedingungen erfüllen</span>{ROW('Typ ist', <V>{typ}</V>)}<span className="crow">Startdatum <V>ist heute</V></span>{unit !== 'Anzahl' && ROW('Einheit', <V>{unit}</V>)}</>, todo: [<>Bei <b>Typ ist</b> wählst du <b>Schritte</b>. Manchmal steht dort danach „Steps“, das ist dasselbe.</>, <>Tippe auf <b>Filter hinzufügen</b> und wähle <b>Startdatum</b>.</>, <>Hinter „Startdatum“ steht ein Vergleich. Tippe darauf und wähle <b>ist heute</b>.</>, <>Dieser Filter kennt nur ganze Tage und keine Uhrzeiten. Welche Messungen ins Training fallen, prüfen die nächsten Aktionen.</>, <>Einheit, Gruppieren, Sortieren und Beschränken lässt du, wie sie sind.</>] },
  { in: 1, find: 'Wiederholen', pick: 'Mit jedem Objekt wiederholen', card: <>Mit jedem Objekt aus <V>Health-Messungen</V> wiederholen</>, todo: [<>Das ist eine <b>zweite</b> Wiederholung in der ersten. Zieh sie direkt unter „Health-Messungen suchen“.</>, <>Im Feld muss <b>Health-Messungen</b> stehen.</>, <>Darunter erscheint ein zweites „Wiederholung beenden“. Die nächsten fünf Aktionen kommen zwischen diese beiden.</>] },
  { in: 2, find: 'Details', pick: 'die Aktion mit „Health-Messung“ im Namen', card: <><V>Startdatum</V> von {REPEAT2} abrufen</>, todo: [<>Wähle im ersten Feld <b>Startdatum</b>.</>, <>Wähle im zweiten Feld <b>Objekt wiederholen 2</b>. Das ist die mit der 2, nicht die ohne Zahl.</>] },
  { in: 2, find: 'Zeit zwischen', pick: 'die Aktion, die die Zeit zwischen zwei Datumsangaben abruft', card: <>Zeit zwischen <V>Von</V> und <V>Startdatum</V> in <V>Sekunden</V> abrufen</>, todo: [<>Setz ins erste Feld die Variable <b>Von</b> und ins zweite <b>Startdatum</b>.</>, <>Tippe auf die Einheit am Ende und wähle <b>Sekunden</b>.</>] },
  { in: 2, find: 'Wenn', pick: 'Wenn', card: <>Wenn <V>Zeit zwischen Datumsangaben</V> <V>ist zwischen</V> <V>0</V> und <V>Dauer</V></>, todo: [<>Im ersten Feld steht das Ergebnis der Aktion davor.</>, <>Wähle dahinter <b>ist zwischen</b>. Trag ins erste Feld die Zahl <b>0</b> ein und setz ins zweite die Variable <b>Dauer</b>.</>, <>Erscheint ein Kasten „Sonst“, lösch ihn mit dem x.</>] },
  { in: 3, find: 'Objekt aus Liste', pick: 'Objekt aus Liste abrufen', card: <><V>Erstes Objekt</V> aus {REPEAT2} abrufen</>, todo: [<>Zieh sie <b>in</b> das neue „Wenn“, also direkt darunter und über dessen „Ende von ‚Wenn‘“.</>, <>Vorn muss <b>Erstes Objekt</b> stehen, im letzten Feld <b>Objekt wiederholen 2</b>.</>] },
  { in: 3, find: 'Variable', pick: 'die mit „hinzufügen“', card: <><V>Objekt aus Liste</V> zu Variable „<V>Treffer</V>“ hinzufügen</>, todo: [<>Zieh sie direkt unter die Aktion davor. Sie bleibt im „Wenn“.</>, <>Tippe auf <b>Variablenname</b> und schreib <b>Treffer</b>.</>, <>Im anderen Feld muss <b>Objekt aus Liste</b> stehen. Das passiert meistens von selbst.</>], ends: [[WENN, 2], [RUNDE, 1]] },
  { part: 'Schon gezählte Schritte abziehen', in: 1, find: 'Statistik', pick: 'Statistik berechnen', card: <><V>Summe</V> von <V>Treffer</V> berechnen</>, todo: [<>Zieh sie unter das <b>innere</b> „Wiederholung beenden“. Sie ist nur einmal eingerückt.</>, <>Tippe auf <b>Durchschnitt</b> und wähle <b>Summe</b>.</>, <>Setz ins Feld dahinter die Variable <b>Treffer</b>.</>] },
  { in: 1, find: 'Hinweis', pick: 'Hinweis anzeigen', card: <>Hinweis <V>Gefunden: Summe</V> anzeigen</>, todo: [<>Schreib ins Textfeld <b>Gefunden:</b> und setz dahinter die Variable <b>Summe</b> ein.</>, <>Das Fenster zeigt dir vor jedem Eintragen, was iPhone und Watch im Training schon gezählt haben. Mit <b>Abbrechen</b> wird nichts eingetragen.</>, <>Steht dort nichts, obwohl du die Watch getragen hast, tippe auf Abbrechen und schau unten bei „Wenn etwas nicht klappt“.</>] },
  { in: 1, find: 'Datum anpassen', pick: 'Datum anpassen', card: <>Datum anpassen: <V>Anfang des Tages</V> von <V>Von</V></>, todo: [<>Zieh sie direkt unter „Hinweis anzeigen“.</>, <>Tippe auf das <b>erste blaue Wort</b> im Kasten. Es klappt eine Liste auf. Wähl den Eintrag für den <b>Anfang des Tages</b>, er steht zwischen denen für Stunde und Woche.</>, <>Als Datum setzt du die Variable <b>Von</b> ein.</>] },
  { in: 1, find: 'Datum anpassen', pick: 'Datum anpassen', card: <>Datum anpassen: <V>5 Stunden</V> zu <V>Angepasstes Datum</V> dazu</>, todo: [<>Füg die Aktion ein zweites Mal ein und zieh sie direkt unter die erste.</>, <>Lass das erste blaue Wort, wie es ist, und stell dahinter <b>5 Stunden</b> ein.</>, <>Als Datum nimmst du <b>Angepasstes Datum</b>, das Ergebnis vom Kasten darüber.</>, <>Der Eintrag landet so auf 5 Uhr morgens am Trainingstag. Zur Trainingszeit selbst misst auch die Watch, und Health zählt zur selben Zeit nur eine Quelle. Bist du um 5 Uhr oft unterwegs, stell eine andere Stundenzahl ein.</>, <>Die Tagessumme stimmt damit. Im Stundenbild von Health {unit === 'km' ? 'steht die nachgetragene Strecke' : 'stehen die nachgetragenen Schritte'} bei 5 Uhr.</>] },
  { in: 1, find: 'Berechnen', pick: 'Berechnen', card: <><V>Neu</V> <V>−</V> <V>Summe</V></>, todo: [<>Ins erste Feld die Variable <b>Neu</b>.</>, <>Tippe auf das <b>+</b> in der Mitte und wähle <b>−</b>.</>, <>Ins letzte Feld die Variable <b>Summe</b>.</>] },
  { part: 'Den Rest eintragen', in: 1, find: 'Wenn', pick: 'Wenn', card: <><span>Wenn <V>Alle</V> erfüllt sind:</span><span className="crow">{CALC} <V>ist größer als</V> <V>0</V></span><span className="crow"><V>Summe</V> <V>hat einen beliebigen Wert</V></span></>, todo: [<>Ins erste Feld die Variable <b>Ergebnis der Berechnung</b>, dahinter <b>ist größer als</b> und die Zahl <b>0</b>. Auf dem iPhone stehen die Wörter manchmal in anderer Reihenfolge.</>, <>Tippe auf das kleine <b>+</b> am Ende des Kastens. Es kommt eine zweite Bedingung dazu: Variable <b>Summe</b>, dahinter <b>hat einen beliebigen Wert</b>.</>, <>Oben im Kasten muss <b>Alle</b> stehen. Steht dort „Beliebige“, tippe darauf und ändere es. Sonst werden die Schritte doppelt eingetragen.</>, <>Erscheint ein Kasten „Sonst“, lösch ihn mit dem x oder lass ihn leer.</>] },
  log('log1', typ, unit, CALC, 'Ergebnis der Berechnung'),
  { in: 1, find: 'Wenn', pick: 'Wenn', card: <>Wenn <V>Summe</V> <V>hat keinen Wert</V></>, todo: [<>Das ist ein weiteres „Wenn“. Zieh es zwischen „Ende von ‚Wenn‘“ und das letzte „Wiederholung beenden“.</>, <>Setz die Variable <b>Summe</b> ein und wähle dahinter <b>hat keinen Wert</b>.</>, <>Es wird gebraucht, wenn iPhone und Watch im Training gar nichts gezählt haben.</>] },
  log('log2', typ, unit, <V>Neu</V>, 'Neu'),
];
const STEPS = actions('Schritte', 'Anzahl'), WEG = 'Geh- und Laufstrecke', DALL = actions(WEG, 'km');
/** „Rampe Strecke“ ist eine Kopie von „Rampe Abgleich“, nur diese drei Aktionen ändern sich */
function copy(all: Step[], typ: string, unit: string, falsch: string, auch: string): Step[] {
  const card = (k: string) => all.find(s => s.key === k)!.card;
  const dlog = (c: ReactNode, where: string, what: string): Step => ({ where, card: c, todo: [<>Tippe bei <b>Typ</b> auf „Schritte“ und wähle <b>{typ}</b>. Fragt das iPhone nach dem Zugriff, tippe auf <b>Erlauben</b>.</>, <>Hinter dem Wert muss <b>{unit}</b> stehen, nicht {falsch}.</>, <>Prüf, ob bei <b>Wert</b> noch <b>{what}</b> und bei <b>Datum</b> noch <b>Bis</b> steht. Beim Ändern des Typs kann beides verschwinden, dann setz es neu ein.</>] });
  return [
    { where: '„Health-Messungen suchen“, etwa in der Mitte', card: card('suche'), todo: [<>Tippe bei <b>Typ ist</b> auf „Schritte“ oder „Steps“ und wähle <b>{typ}</b>.{auch} Fragt das iPhone nach dem Zugriff, tippe auf <b>Erlauben</b>.</>, <>Steht dort eine <b>Einheit</b>, wähle <b>{unit}</b>.</>, <>Prüf, ob darunter noch <b>Startdatum ist heute</b> steht. Fehlt es, füg den Filter neu hinzu.</>] },
    dlog(card('log1'), 'die erste „Health-Messung protokollieren“', 'Ergebnis der Berechnung'),
    dlog(card('log2'), 'die zweite „Health-Messung protokollieren“, ganz unten', 'Neu'),
  ];
}
const DSTEPS = copy(DALL, WEG, 'km', 'm', ' Auf manchen iPhones heißt es etwas anders, zum Beispiel „Gehen + Laufen“.');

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
/** Alle Aktionen untereinander, zum Vergleichen mit dem iPhone. Die Enden von „Wenn“ und Wiederholung stehen bei der Aktion, nach der sie kommen */
const All = ({ list }: { list: Step[] }) => <div className="kball">{list.map((s, i) => <div key={i}>
  <div className={'act2 in' + (s.in ?? 0)}>{s.card}</div>{s.ends?.map(([t, n], k) => <div key={k} className={'act2 end in' + n}>{t}</div>)}</div>)}</div>;

type Tab = 'steps' | 'dist';
export function Guide() {
  const from = (useLocation().state as { from?: string; tab?: string } | null), [tab, setTab] = useState<Tab>(from?.tab === 'dist' ? 'dist' : 'steps'), dist = tab === 'dist', steps = !dist, what = dist ? WEG : 'Schritte', phone = isIphone();
  const test = () => { const part = [{ von: Date.now() - 60000, bis: Date.now(), m: 1 }]; return dist ? distUrl(100, part) : autoUrl(1, part); };
  return <main className="page mid guide"><h1>Kurzbefehle einrichten</h1>
    <p>Eine Website darf nicht selbst in Apple Health schreiben. Das übernimmt ein Kurzbefehl auf deinem iPhone, den du einmal anlegst. Danach reicht nach jedem Training ein Tipp.</p>
    {from?.from && <Link to={from.from}>Zurück zum Training</Link>}
    <Seg label="Welcher Kurzbefehl" value={tab} set={setTab} items={[['steps', 'Schritte'], ['dist', 'Strecke']]} />
    <p>{dist ? 'Eine Kopie von „Rampe Abgleich“ mit 3 Änderungen, etwa 5 Minuten. Er trägt deine Kilometer ein und zieht vorher ab, was iPhone und Watch im Training schon gemessen haben.' : `${STEPS.length} Aktionen, etwa 25 Minuten. Er trägt deine Schritte ein und zieht vorher ab, was iPhone und Watch im Training schon gezählt haben. Hak jede Aktion ab, dann findest du nach dem Wechsel zwischen den Apps deine Stelle wieder.`}</p>
    <p className="dim">Hast du {dist ? '„Rampe Strecke“' : 'den Kurzbefehl'} vor dem 31.12.2026 angelegt? Der Aufbau von damals zieht nichts ab und trägt mit Watch alles doppelt ein. {dist ? 'Bring zuerst „Rampe Abgleich“ auf den neuen Stand, lösch „Rampe Strecke“ und kopier ihn neu.' : 'Vergleich ihn unten bei „Vergleichen“ und ergänz, was fehlt: die Kästen mit Treffer und Dauer, „ist heute“ in der Suche, die zweite Wiederholung, das Fenster „Gefunden:“ und die zwei Kästen „Datum anpassen“ mit „Angepasstes Datum“ in beiden Kästen „Health-Messung protokollieren“.'} Kalorien haben keinen eigenen Abgleich mehr, „Rampe Kalorien Abgleich“ kannst du löschen.</p>

    {!steps ? <section key={tab + 'a'}><h2>Kurzbefehl kopieren</h2><ol className="kbtodo">
      <li>Öffne auf dem iPhone die App <b>Kurzbefehle</b>. Du brauchst dort den fertigen Kurzbefehl <b>{AUTO}</b>. Hast du ihn noch nicht, richte ihn zuerst ein: <button className="link" onClick={() => { setTab('steps'); scrollTo(0, 0); }}>Zur Anleitung für die Schritte</button></li>
      <li>Halte <b>{AUTO}</b> in der Übersicht gedrückt und tippe auf <b>Duplizieren</b>. Das Original bleibt, wie es ist.</li>
      <li>Öffne die <b>Kopie</b> zum Bearbeiten. Tippe oben auf den Namen, dann auf <b>Umbenennen</b>, und gib ihr genau diesen Namen:</li></ol><Name n={DIST} /></section>
    : <section key={tab + 'a'}><h2>Neuen Kurzbefehl anlegen</h2><ol className="kbtodo">
      <li>Öffne auf dem iPhone die App <b>Kurzbefehle</b>. Fehlt sie, lade sie aus dem App Store.</li><li>Tippe auf das <b>Plus</b>.</li>
      <li>Tippe oben auf den Namen, dann auf <b>Umbenennen</b>, und gib ihm genau diesen Namen, mit Leerzeichen und großen Anfangsbuchstaben:</li></ol><Name n={AUTO} /></section>}

    <section><h2>Diese Handgriffe brauchst du immer wieder</h2><dl className="kbhow">
      <dt>Eine Aktion hinzufügen</dt><dd>Tippe unten auf <b>Suchen</b>, gib den Namen ein und tippe auf den Treffer. Neue Aktionen landen ganz unten.</dd>
      <dt>Eine Variable einsetzen</dt><dd>Alles in <V>Blau</V> ist ein Feld. Tippe darauf. Über der Tastatur erscheint eine Leiste mit Variablen, dort wählst du sie aus. Fehlt sie, tippe auf <b>Variable auswählen</b> und dann auf das kleine Feld unter der Aktion, aus der sie kommt. Den Namen einer Variable selbst einzutippen funktioniert nicht.</dd>
      {steps && <><dt>Eine Aktion verschieben</dt><dd>Halte den Kasten gedrückt, bis er sich löst, und zieh ihn an die richtige Stelle. Was in einer Wiederholung oder einem „Wenn“ steckt, ist eingerückt.</dd></>}</dl></section>

    <section key={tab + 'b'}><h2>{steps ? 'Die Aktionen der Reihe nach' : 'Diese drei Stellen ändern'}</h2>{!steps && <p>Alles andere bleibt gleich, auch das Wort „Schritte“ beim Schlüssel im Wörterbuch.</p>}<Steps key={tab} id={tab + '2'} list={dist ? DSTEPS : STEPS} /></section>
    <section><h2>Vergleichen</h2><p>So muss der ganze Kurzbefehl aussehen. Achte vor allem auf die Einrückung.</p><All list={dist ? DALL : STEPS} /></section>

    <section><h2>Kurzbefehle in Health nach oben stellen</h2><p>Sonst zählt Health den neuen Eintrag in der Summe nicht mit, sobald iPhone oder Watch in derselben Zeit etwas gemessen haben.</p><ol className="kbtodo"><li>Öffne die App <b>Health</b> und such nach <b>{what}</b>.</li><li>Scroll ganz nach unten und tippe auf <b>Datenquellen & Zugriff</b>, dann oben auf <b>Bearbeiten</b>.</li><li>Zieh <b>Kurzbefehle</b> an den drei Strichen ganz nach oben und tippe auf <b>Fertig</b>.</li></ol><p className="dim">Erscheint Kurzbefehle dort noch nicht, mach zuerst den Test unten und komm dann hierher zurück.</p></section>

    <section key={tab + 'c'}><h2>Testen</h2>
      {phone ? <><p>Leg das iPhone eine Minute hin, ohne zu gehen. Tippe dann auf den Knopf. Es erscheint das Fenster „Gefunden:“, dort tippst du auf <b>OK</b>. Der Kurzbefehl trägt {dist ? '0,1 km' : 'einen Schritt'} ein. Schau danach in Health bei <b>{what}</b> unter „Alle Daten anzeigen“ nach. Dort muss <b>genau ein</b> neuer Eintrag von Kurzbefehle stehen. Du kannst ihn wieder löschen.</p>
        <a className="btn big main" href={test()} onClick={e => { e.currentTarget.href = test(); }}>{dist ? '0,1 km' : '1 Schritt'} zum Test eintragen</a>
        <p>Der beste Test ist ein echtes Training mit Watch: Hinter „Gefunden:“ muss dann ungefähr stehen, was die Watch im Training {dist ? 'gemessen' : 'gezählt'} hat{dist ? ', und zwar in Kilometern' : ''}.</p></> : <p>Öffne diese Seite auf deinem iPhone, dort steht hier ein Knopf zum Testen.</p>}
      <p>Drück nicht auf Play in der App Kurzbefehle. Dort fehlen die Daten vom Training.</p></section>

    <section><h2>Wenn etwas nicht klappt</h2><dl className="kbhow">
      <dt>„Kurzbefehl nicht gefunden“</dt><dd>Der Name stimmt nicht genau. Kopier ihn oben und füg ihn ein.</dd>
      <dt>Hinter „Gefunden:“ steht nichts, obwohl die Watch {dist ? 'gemessen' : 'gezählt'} hat</dt><dd>Tippe auf Abbrechen und prüf vier Stellen. In „Health-Messungen suchen“ muss <b>Startdatum ist heute</b> stehen. Im inneren „Wenn“ muss hinten die Variable <b>Dauer</b> stehen. Bei „Summe berechnen“ muss die Variable <b>Treffer</b> stehen. Und Kurzbefehle muss in Health lesen dürfen: Tippe in Health oben rechts auf dein Bild, dann auf <b>Apps</b> und <b>Kurzbefehle</b>, und schalte dort alles ein. Lade außerdem die Seite mit dem Training einmal neu.</dd>
      <dt>Hinter „Gefunden:“ steht eine riesige oder eine negative Zahl</dt><dd>Bei „Summe berechnen“ steht nicht die Variable <b>Treffer</b>.{dist && ' Steht dort die Strecke in Metern statt Kilometern, fehlt in „Health-Messungen suchen“ die Einheit km.'}</dd>
      <dt>Der Kurzbefehl braucht lange</dt><dd>Er prüft jede Messung von heute einzeln. Das dauert einige Sekunden, an Tagen mit sehr vielen Messungen länger.</dd>
      <dt>Der Eintrag ist da, zählt oben in der Summe aber nicht mit</dt><dd>Health bevorzugt dann eine andere Quelle, zum Beispiel dein iPhone. Such in Health nach <b>{what}</b>, scroll ganz nach unten und tippe auf <b>Datenquellen & Zugriff</b>, dann oben auf <b>Bearbeiten</b>. Zieh <b>Kurzbefehle</b> an den drei Strichen ganz nach oben und tippe auf <b>Fertig</b>. Die Reihenfolge gilt nur für diese eine Art. Trag nichts noch einmal ein, sonst zählt es doppelt.</dd>
      <dt>Die Summe steigt um weniger, als eingetragen wurde</dt><dd>Der Eintrag liegt auf einer Uhrzeit, zu der auch die Watch gemessen hat. Health zählt zur selben Zeit nur eine Quelle und lässt die Messung der Watch weg. In beiden Kästen „Health-Messung protokollieren“ muss bei Datum <b>Angepasstes Datum</b> stehen, nicht „Bis“. Warst du um 5 Uhr unterwegs, stell im zweiten Kasten „Datum anpassen“ eine andere Stundenzahl ein. Lösch danach den Eintrag in Health und trag neu ein.</dd>
      <dt>„Der Health-Zugriff ist deaktiviert“</dt><dd>Öffne Health, such nach <b>{what}</b>, scroll ganz nach unten zu <b>Datenquellen & Zugriff</b> und schalte <b>Kurzbefehle</b> ein. Bleibt die Meldung, starte das iPhone neu. Hilft auch das nicht, lade die App Kurzbefehle neu aus dem App Store. Prüf vorher in den Einstellungen unter deinem Namen und iCloud, ob Kurzbefehle eingeschaltet ist, sonst gehen deine Kurzbefehle verloren.</dd>
      {dist && <><dt>Die Zahl ist viel zu groß oder zu klein</dt><dd>Irgendwo steht m statt km. Prüf die Einheit an allen drei geänderten Stellen und lösch den falschen Eintrag in Health.</dd></>}
      <dt>{dist ? 'Die Strecke steht' : 'Die Schritte stehen'} doppelt da</dt><dd>Im „Wenn“ mit den zwei Bedingungen fehlt die zweite, oder dort steht „Beliebige“ statt „Alle“. Oder du hast zweimal eingetragen: Der Kurzbefehl erkennt seinen eigenen Eintrag von vorher nicht. Lösch den älteren in Health, er steht bei 5 Uhr. Stand hinter „Gefunden:“ nichts, lies den Punkt dazu weiter oben.</dd>
      <dt>Es wird nichts eingetragen</dt><dd>Prüf das letzte „Wenn“ mit „hat keinen Wert“ und ob alle Aktionen über dem letzten „Wiederholung beenden“ stehen. Haben iPhone und Watch im Training selbst schon genug {dist ? 'Strecke gemessen' : 'Schritte gezählt'}, gibt es auch nichts einzutragen.</dd>
      <dt>{dist ? 'Es ist zu wenig Strecke' : 'Es sind zu wenige Schritte'}</dt><dd>Hattest du Watch und iPhone beide am Körper, zählen beide dasselbe, und es wird zu viel abgezogen. Leg das iPhone beim Laufen ab.</dd>
      <dt>Das Training ging über Mitternacht</dt><dd>Der Kurzbefehl sieht nur die Messungen von heute. Was vor Mitternacht {dist ? 'gemessen' : 'gezählt'} wurde, zieht er nicht ab.</dd>
      <dt>Du hast dich vertippt</dt><dd>In Health kannst du Einträge unter „Alle Daten anzeigen“ nach links wischen und löschen.</dd></dl></section>
    {from?.from && <Link to={from.from} className="btn big">Zurück zum Training</Link>}
  </main>;
}
