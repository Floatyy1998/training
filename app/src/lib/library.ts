import { totalTime, planSteps, type TestKind, type Workout } from './workouts.ts';

export type CatId = 'kurz' | 'grundlage' | 'tempo' | 'sweetspot' | 'schwelle' | 'vo2max' | 'tests';
export type Cat = { id: CatId; name: string; /** Eine Zeile für die Übersicht */ line: string; /** Bereich in Prozent der FTP */ pct?: [number, number]; color?: string; text: string };
export const CATS: Cat[] = [
  { id: 'grundlage', name: 'Grundlage', line: 'Lang und ruhig', pct: [56, 75], color: '#8296b5', text: 'Längere Einheiten in Leistungszone 2, in anderen Apps heißen sie Endurance. Du kannst dich dabei noch gut unterhalten. Sie bauen die aerobe Ausdauer auf, die alles andere trägt.' },
  { id: 'tempo', name: 'Tempo', line: 'Zügig und gleichmäßig', pct: [76, 87], color: '#e0cc98', text: 'Gleichmäßige Belastung in Leistungszone 3. Sie macht die Muskeln ausdauernd, und du erholst dich trotzdem schnell davon.' },
  { id: 'sweetspot', name: 'Sweetspot', line: 'Knapp unter der Schwelle', pct: [88, 94], color: '#d9b674', text: 'Knapp unterhalb der Schwelle bringt jede Minute viel, ohne dich so müde zu machen wie echtes Schwellentraining. Zwei solcher Einheiten pro Woche reichen.' },
  { id: 'schwelle', name: 'Schwelle', line: 'Hebt deine FTP', pct: [95, 105], color: '#d2a04f', text: 'Training in Leistungszone 4, in anderen Apps Threshold. Es hebt deine FTP, also die Leistung, die du etwa eine Stunde halten kannst.' },
  { id: 'vo2max', name: 'VO₂max', line: 'Kurz und sehr hart', pct: [106, 120], color: '#c8713a', text: 'Harte Intervalle in Leistungszone 5. Du atmest am Anschlag und nimmst so viel Sauerstoff auf, wie du kannst. Komm ausgeruht und lass danach einen ruhigen Tag folgen.' },
  { id: 'kurz', name: 'Unter 35 Minuten', line: 'Kurz und wirksam, wenn die Zeit knapp ist', text: 'Alles hier ist in weniger als 35 Minuten geschafft, Ein- und Ausfahren eingerechnet.' },
  { id: 'tests', name: 'Tests', line: 'FTP, Maximalpuls und Bestwerte messen', text: 'Aus deiner FTP rechnet Rampe die Watt aller Trainings aus. Miss sie alle sechs bis acht Wochen, am besten ausgeruht und immer mit demselben Test. Nach dem Fahren bekommst du das Ergebnis und kannst es übernehmen.' },
];
export type Unit = { id: string; cat: CatId | 'locker'; name: string; text: string; plan: string; test?: TestKind };
type Row = [id: string, name: string, text: string, plan: string, test?: TestKind];
const W = '10m 45>70', C = '5m 50>40';
const ROWS: Record<CatId, Row[]> = {
  kurz: [
    ['ausrollen', 'Beine ausschütteln', 'Ganz leicht kurbeln, zum Beispiel am Tag nach einer harten Einheit.', '4m 35>50, 13m 50 Locker kurbeln, 3m 45>35'],
    ['tabata', 'Tabata', 'Acht Mal 20 Sekunden hart mit nur 10 Sekunden Pause. Die vier Minuten ziehen sich.', '10m 45>80, 2m 50, 8x(20s 150, 10s 40), 6m 50>40'],
    ['spinning', '30/30', 'Zwölf Mal 30 Sekunden hart, 30 Sekunden locker. Ein guter Einstieg in schnelle Intervalle.', '8m 45>80, 2m 50, 12x(30s 120, 30s 50), 4m 50>40'],
    ['sprints', 'Acht Sprints', 'Zehn Sekunden mit allem, was du hast, dann knapp zwei Minuten Ruhe. In den Sprints fährst du frei.', '8m 45>75, 8x(10s ~200 Sprint, 1m50s 50), 4m 50>40'],
    ['kraft', 'Schwerer Gang, kurz', 'Vier Mal drei Minuten kräftig treten mit nur 55 Umdrehungen. Bei Knieschmerzen lieber leichter schalten.', '7m 45>75, 4x(3m 88 Mit 55 U/min, 2m 50), 3m 50>40'],
    ['schwelle', 'Zwölf Minuten Schwelle', 'Ein einziger Block an der Schwelle. Kurz genug für die Mittagspause.', '8m 45>80, 2m 50, 12m 98, 6m 50>40'],
    ['pyramide', 'Kleine Pyramide', 'Eine, zwei, drei, zwei, eine Minute. Die Pausen sind so lang wie die Belastung davor.', '7m 45>80, 1m 50, 1m 112, 1m 50, 2m 107, 2m 50, 3m 103, 3m 50, 2m 107, 2m 50, 1m 112, 4m 50>40'],
    ['feierabend', 'Feierabendrunde', 'Ruhig fahren und den Kopf frei bekommen, mit kleinen Wellen gegen die Langeweile.', '5m 45>65, 4x(4m 68, 1m 75), 5m 55>40'],
    ['zwei', 'Vier Mal zwei Minuten', 'Zwei Minuten hart, zwei Minuten Pause, vier Mal.', '8m 45>80, 2m 50, 4x(2m 115, 2m 50), 4m 50>40'],
    ['tempo', 'Zwanzig Minuten Tempo', 'Zügig und gleichmäßig, ohne eine einzige Pause.', '5m 45>70, 20m 82, 5m 55>40'],
    ['minuten', 'Zehn Mal eine Minute', 'Der Klassiker für wenig Zeit: eine Minute hart, eine Minute locker.', '7m 45>80, 1m 50, 10x(1m 115, 1m 50), 4m 50>40'],
    ['sweetspot', 'Zwei Mal acht Minuten', 'Sweetspot in kurz. Viel Wirkung, wenig Müdigkeit.', '7m 45>75, 2x(8m 90, 3m 50), 3m 50>40'],
    ['vierzig', '40/20 in zwei Serien', '40 Sekunden hart, 20 Sekunden locker, sechs Mal. Dann drei Minuten Pause und noch einmal.', '8m 45>80, 2m 50, 2x(6x(40s 115, 20s 50), 3m 50), 4m 50>40'],
  ],
  grundlage: [
    ['stunde', 'Eine Stunde ruhig', 'Einmal einstellen und fahren. Die ideale Einheit für Serien und Podcasts.', '8m 45>65, 47m 68, 5m 55>40'],
    ['wellen', 'Sanfte Wellen', 'Alle vier Minuten ein wenig mehr oder weniger, immer im ruhigen Bereich.', '8m 45>62, 6x(4m 62, 4m 72), 4m 55>40'],
    ['kurbeln', 'Schnell kurbeln', 'In jeder sechsten Minute trittst du mit über 100 Umdrehungen. Das schult einen runden Tritt.', '7m 45>65, 8x(5m 66, 1m 66 Über 100 U/min), 5m 55>40'],
    ['antritte', 'Grundlage mit Antritten', 'Ruhig fahren und alle zehn Minuten zehn Sekunden kräftig antreten. Hält die Beine wach.', '10m 45>65, 6x(9m50s 67, 10s ~170 Antritt), 5m 55>40'],
    ['stufen', 'Drei Stufen', 'Alle 20 Minuten etwas mehr. Am Ende bist du am oberen Rand der Grundlage.', '10m 45>60, 20m 62, 20m 67, 20m 73, 5m 55>40'],
    ['kraft', 'Schwerer Gang', 'Fünf Minuten langsam und kräftig treten, fünf Minuten locker. Kraft, ohne außer Atem zu kommen.', '10m 45>65, 6x(5m 74 Mit 60 U/min, 5m 62), 5m 55>40'],
    ['neunzig', '90 Minuten am Stück', 'Der Standard für gute Ausdauer. Iss und trink unterwegs.', '10m 45>65, 75m 67, 5m 55>40'],
    ['huegel', 'Drei lange Hügel', 'Jede Runde endet mit zehn Minuten am oberen Rand der Grundlage.', '8m 45>65, 3x(15m 65, 10m 74), 7m 55>40'],
    ['zwei-stunden', 'Zwei Stunden', 'Zwei lange Blöcke mit einer kurzen Trinkpause dazwischen.', '10m 45>65, 50m 66, 4m 50, 50m 66, 6m 55>40'],
    ['lange-wellen', 'Lange Wellen', 'Zwei Stunden, die schneller vergehen, weil sich alle paar Minuten etwas ändert.', '10m 45>64, 5x(12m 64, 8m 73), 10m 55>40'],
    ['zweieinhalb', 'Zweieinhalb Stunden', 'Vier Mal eine halbe Stunde. Stell dir genug zu essen und zu trinken bereit.', '10m 45>65, 4x(30m 67, 3m 50), 8m 55>40'],
    ['drei-stunden', 'Drei Stunden', 'Die lange Ausfahrt für drinnen, wenn es draußen nicht geht.', '10m 45>65, 5x(30m 65, 2m 50), 10m 55>40'],
  ],
  tempo: [
    ['einstieg', 'Drei Mal sieben Minuten', 'Zum Kennenlernen: So fühlt sich Tempo an.', `${W}, 3x(7m 78, 3m 55), ${C}`],
    ['dreissig', '30 Minuten am Stück', 'Eine halbe Stunde zügig, ohne Pause. Gut für das Gefühl, wie viel du halten kannst.', `${W}, 30m 80, ${C}`],
    ['zwei-15', 'Zwei Mal 15 Minuten', 'Der erste Schritt zu langen Tempoblöcken.', `${W}, 2x(15m 82, 5m 55), ${C}`],
    ['kraft', 'Schwerer Gang', 'Vier Mal sechs Minuten mit etwa 60 Umdrehungen, wie an einem langen Berg.', `${W}, 4x(6m 82 Mit 60 U/min, 4m 55), ${C}`],
    ['drei-10', 'Drei Mal zehn Minuten', 'Am oberen Rand des Bereichs, dafür mit kurzen Blöcken.', `${W}, 3x(10m 85, 4m 55), ${C}`],
    ['fuenfundvierzig', '45 Minuten am Stück', 'Lange ruhig bleiben, während es zügig ist. Eine gute Vorbereitung auf lange Anstiege.', `${W}, 45m 79, ${C}`],
    ['treppe', 'Treppe', 'Alle sechs Minuten eine Stufe höher, dann Pause und noch einmal von vorn.', `${W}, 2x(6m 76, 6m 81, 6m 86, 5m 55), ${C}`],
    ['drei-12', 'Drei Mal zwölf Minuten', 'Solides Tempotraining für jede Woche.', `${W}, 3x(12m 82, 4m 55), ${C}`],
    ['zwei-20', 'Zwei Mal 20 Minuten', 'Der Klassiker unter den Tempoeinheiten.', `${W}, 2x(20m 82, 5m 55), ${C}`],
    ['wechsel', 'Tempowechsel', 'Innerhalb des Bereichs hin und her, wie in einer Gruppe, die nicht ganz gleichmäßig fährt.', `${W}, 2x(4x(3m 78, 2m 86), 5m 55), ${C}`],
    ['spitzen', 'Tempo mit Spitzen', 'Alle fünf Minuten 30 Sekunden kräftiger, danach sofort wieder ins Tempo.', `${W}, 2x(4x(4m30s 80, 30s 105 Spitze), 5m 55), ${C}`],
    ['kraft-lang', 'Schwerer Gang, lang', 'Drei Mal zehn Minuten mit etwa 60 Umdrehungen. Schalte schwer und tritt rund, nicht ruckartig.', `${W}, 3x(10m 84 Mit 60 U/min, 5m 55), ${C}`],
    ['drei-20', 'Drei Mal 20 Minuten', 'Eine Stunde Tempo in einer Einheit. Dafür solltest du die kürzeren schon kennen.', `${W}, 3x(20m 80, 5m 55), ${C}`],
  ],
  sweetspot: [
    ['vier-6', 'Vier Mal sechs Minuten', 'Kurze Blöcke, kurze Pausen. Der einfachste Einstieg.', `${W}, 4x(6m 90, 3m 50), ${C}`],
    ['drei-8', 'Drei Mal acht Minuten', 'Etwas länger am Stück, dafür nur drei Blöcke.', `${W}, 3x(8m 90, 4m 50), ${C}`],
    ['takt', 'Acht Mal vier Minuten', 'Nur eine Minute Pause dazwischen. Dadurch kommt viel Zeit im Sweetspot zusammen.', `${W}, 8x(4m 92, 1m 55), ${C}`],
    ['zwei-15', 'Zwei Mal 15 Minuten', 'Zwei ruhige, lange Blöcke. Finde einen Rhythmus und bleib dabei.', `${W}, 2x(15m 90, 5m 50), ${C}`],
    ['drei-10', 'Drei Mal zehn Minuten', 'Die Standardeinheit im Sweetspot.', `${W}, 3x(10m 90, 5m 50), ${C}`],
    ['vier-8', 'Vier Mal acht Minuten', '32 Minuten im Sweetspot, gut verdaulich aufgeteilt.', `${W}, 4x(8m 91, 4m 50), ${C}`],
    ['drei-12', 'Drei Mal zwölf Minuten', 'Der nächste Schritt nach drei Mal zehn.', `${W}, 3x(12m 91, 4m 50), ${C}`],
    ['leiter', 'Leiter', 'Die Blöcke werden kürzer und dafür härter: zwölf, zehn, acht, sechs Minuten.', `${W}, 12m 88, 4m 50, 10m 90, 4m 50, 8m 92, 4m 50, 6m 94, ${C}`],
    ['wechsel', 'Rauf und runter', 'Alle zwei Minuten zwischen unterem und oberem Rand. Das lenkt ab und trainiert den Wechsel.', `${W}, 3x(3x(2m 88, 2m 94), 5m 50), ${C}`],
    ['kraft', 'Schwerer Gang', 'Fünf Mal fünf Minuten mit nur 55 Umdrehungen. Bei Knieschmerzen lieber leichter schalten.', `${W}, 5x(5m 90 Mit 55 U/min, 4m 50), ${C}`],
    ['zwei-20', 'Zwei Mal 20 Minuten', 'Der Klassiker. Wer das sauber schafft, ist gut in Form.', `${W}, 2x(20m 90, 8m 50), ${C}`],
    ['vier-10', 'Vier Mal zehn Minuten', 'Am oberen Rand des Bereichs. Die letzten Minuten werden zäh.', `${W}, 4x(10m 93, 5m 50), ${C}`],
    ['drei-15', 'Drei Mal 15 Minuten', '45 Minuten im Sweetspot. Iss vorher etwas.', `${W}, 3x(15m 90, 5m 50), ${C}`],
    ['drei-20', 'Drei Mal 20 Minuten', 'Eine ganze Stunde im Sweetspot, für Geübte.', `${W}, 3x(20m 88, 6m 50), ${C}`],
  ],
  schwelle: [
    ['drei-6', 'Drei Mal sechs Minuten', 'Der sanfteste Weg an die Schwelle.', `${W}, 3x(6m 98, 4m 50), ${C}`],
    ['vier-5', 'Vier Mal fünf Minuten', 'Genau an deiner FTP, in überschaubaren Blöcken.', `${W}, 4x(5m 100, 3m 50), ${C}`],
    ['drei-8', 'Drei Mal acht Minuten', 'Die Schwelle etwas länger halten, mit guter Pause.', `${W}, 3x(8m 97, 5m 50), ${C}`],
    ['acht-3', 'Acht Mal drei Minuten', 'Knapp über der FTP mit kurzen Pausen. Vergeht schnell, bleibt hängen.', `${W}, 8x(3m 104, 1m30s 50), ${C}`],
    ['ueber-unter', 'Über und unter', 'Zwei Minuten knapp unter, eine knapp über der Schwelle. Du lernst, dich unter Last zu erholen.', `${W}, 3x(3x(2m 95 Knapp unter der Schwelle, 1m 105 Knapp über der Schwelle), 5m 50), ${C}`],
    ['fuenf-5', 'Fünf Mal fünf Minuten', 'Leicht über der FTP. Die letzten beiden Blöcke zählen.', `${W}, 5x(5m 102, 3m 50), ${C}`],
    ['zwei-15', 'Zwei Mal 15 Minuten', 'Zwei lange Blöcke knapp unter der FTP.', `${W}, 2x(15m 96, 6m 50), ${C}`],
    ['pyramide', 'Pyramide', 'Vier, sechs, acht, sechs, vier Minuten. In der Mitte am längsten, außen am härtesten.', `${W}, 4m 102, 3m 50, 6m 99, 3m 50, 8m 96, 3m 50, 6m 99, 3m 50, 4m 102, ${C}`],
    ['drei-10', 'Drei Mal zehn Minuten', 'Die Standardeinheit, um die FTP zu heben.', `${W}, 3x(10m 97, 5m 50), ${C}`],
    ['harter-start', 'Harter Start', 'Jeder Block beginnt mit einer Minute darüber, wie ein Angriff am Fuß des Berges.', `${W}, 4x(1m 105 Harter Start, 7m 96, 4m 50), ${C}`],
    ['vier-8', 'Vier Mal acht Minuten', 'Viel Zeit an der Schwelle. Eine der wirksamsten Einheiten, wenn du sie durchhältst.', `${W}, 4x(8m 99, 4m 50), ${C}`],
    ['ueber-unter-lang', 'Über und unter, lang', 'Zwei Serien von je 15 Minuten ohne echte Pause. Für Geübte.', `${W}, 2x(5x(2m 95 Knapp unter der Schwelle, 1m 105 Knapp über der Schwelle), 7m 50), ${C}`],
    ['zwei-20', 'Zwei Mal 20 Minuten', 'Der Klassiker unter den Schwellentrainings.', `${W}, 2x(20m 95, 8m 50), ${C}`],
  ],
  vo2max: [
    ['sechs-2', 'Sechs Mal zwei Minuten', 'Kurz genug, um jedes Intervall sauber zu fahren.', `${W}, 6x(2m 115, 2m 50), ${C}`],
    ['zwoelf-1', 'Zwölf Mal eine Minute', 'Am oberen Rand des Bereichs, mit ebenso langen Pausen.', `${W}, 12x(1m 120, 1m 50), ${C}`],
    ['zwei-serien', '30/30 in zwei Serien', '30 Sekunden hart, 30 Sekunden locker, 13 Mal am Stück. So kommst du lange an den Anschlag.', `${W}, 2x(13x(30s 120, 30s 50), 5m 50), ${C}`],
    ['vier-4', 'Vier Mal vier Minuten', 'Das bekannte Intervalltraining aus Norwegen, mit drei Minuten lockerer Pause.', `${W}, 4x(4m 108, 3m 50), ${C}`],
    ['fuenf-3', 'Fünf Mal drei Minuten', 'Die Standardeinheit für die Sauerstoffaufnahme.', `${W}, 5x(3m 112, 3m 50), ${C}`],
    ['dreissig-15', '30/15 in drei Serien', '30 Sekunden hart, nur 15 Sekunden locker. Bekannt aus Studien mit Radsportlern um Bent Rønnestad.', `${W}, 3x(13x(30s 118, 15s 50), 3m 50), ${C}`],
    ['pyramide', 'Pyramide', 'Von einer bis vier Minuten und wieder zurück. Je kürzer, desto härter.', `${W}, 1m 120, 1m 50, 2m 115, 2m 50, 3m 110, 3m 50, 4m 107, 4m 50, 3m 110, 3m 50, 2m 115, 2m 50, 1m 120, ${C}`],
    ['acht-2', 'Acht Mal zwei Minuten', '16 Minuten Belastung. Die Pausen sind knapp, geh das erste Intervall ruhig an.', `${W}, 8x(2m 114, 2m 50), ${C}`],
    ['vierzig-20', '40/20 in drei Serien', '40 Sekunden hart, 20 Sekunden locker, acht Mal. Dann vier Minuten durchatmen.', `${W}, 3x(8x(40s 115, 20s 50), 4m 50), ${C}`],
    ['serien', '30/30 in drei Serien', 'Drei Serien mit je zehn kurzen Belastungen.', `${W}, 3x(10x(30s 120, 30s 50), 5m 50), ${C}`],
    ['fuenf-4', 'Fünf Mal vier Minuten', 'Einer mehr als beim Klassiker aus Norwegen.', `${W}, 5x(4m 107, 3m 50), ${C}`],
    ['sechs-3', 'Sechs Mal drei Minuten', '18 Minuten Belastung mit vollen Pausen. Nur ausgeruht.', `${W}, 6x(3m 111, 3m 50), ${C}`],
    ['vier-5', 'Vier Mal fünf Minuten', 'Lange Intervalle am unteren Rand des Bereichs, mit ebenso langen Pausen.', `${W}, 4x(5m 106, 5m 50), ${C}`],
  ],
  tests: [
    ['stufentest', 'Stufentest', 'Jede Minute 20 Watt mehr, bis nichts mehr geht. Der schnellste FTP-Test, und du musst dir nichts einteilen.', '5m 45 Einfahren, @100+20, 5m 40', 'ramp'],
    ['stufentest-sanft', 'Stufentest, sanft', 'Beginnt bei 50 Watt und steigt um 10 Watt pro Minute. Passt besser, wenn deine FTP unter etwa 150 Watt liegt.', '3m 35 Einfahren, @50+10, 5m 35', 'ramp'],
    ['zwanzig-kurz', '20-Minuten-Test, kurz', 'Der bekannte FTP-Test mit kurzem Einfahren. Fahr die 20 Minuten so gleichmäßig und so stark, wie du kannst.', '8m 45>85, 3m 50, 3m 110 Vorbelasten, 4m 50, 20m !~103 20 Minuten Vollgas, 6m 50>40', 'min20'],
    ['zwanzig', '20-Minuten-Test', 'Die ausführliche Fassung: Fünf harte Minuten vorweg nehmen die erste Frische, dann zählt es.', '15m 45>75, 3x(1m 95 Schnelle Beine, 1m 50), 5m 50, 5m ~112 Fünf Minuten hart, 8m 50, 20m !~103 20 Minuten Vollgas, 8m 50>40', 'min20'],
    ['acht', '8-Minuten-Test', 'Zwei Mal acht Minuten Vollgas, der bessere Versuch zählt. Leichter einzuteilen, zeigt bei manchen etwas zu viel an.', '12m 45>80, 3m 50, 2x(8m !~110 Acht Minuten Vollgas, 10m 50), 3m 45>35', 'min8'],
    ['stunde', '60-Minuten-Test', 'Der ehrlichste FTP-Test, denn genau so ist sie gemeint. Dafür brauchst du viel Willen.', '15m 45>85, 3m 50, 60m !~98 60 Minuten Vollgas, 7m 50>40', 'min60'],
    ['critical-power', 'Critical Power', 'Drei und zwölf Minuten Vollgas mit 30 Minuten Ruhe dazwischen. Zeigt, welche Leistung du sehr lange halten könntest.', '12m 45>80, 4m 50, 3m !~120 Drei Minuten Vollgas, 30m 45 Locker erholen, 12m !~106 Zwölf Minuten Vollgas, 5m 50>40', 'cp'],
    ['fuenf', '5-Minuten-Test', 'Deine Leistung an der Grenze der Sauerstoffaufnahme.', '12m 45>85, 4m 50, 5m !~115 Fünf Minuten Vollgas, 9m 50>40', 'min5'],
    ['eine', '1-Minuten-Test', 'Eine Minute alles. Danach weißt du, was du am kurzen Stich leisten kannst.', '12m 45>85, 5m 50, 1m !~170 Eine Minute Vollgas, 10m 50>40', 'min1'],
    ['sprint', 'Sprinttest', 'Drei Sprints mit langer Pause. Es zählen die besten fünf Sekunden.', '12m 45>80, 3m 50, 3x(15s !~220 Sprint, 4m45s 50), 4m 50>40', 'sprint'],
    ['profil', 'Leistungsprofil', 'Fünf Sekunden, eine Minute, fünf Minuten und 20 Minuten in einer Einheit. Zeigt, ob du eher Sprinter oder Dauerläufer bist.', '15m 45>80, 3m 50, 15s !~220 Sprint, 5m 50, 1m !~160 Eine Minute Vollgas, 8m 50, 5m !~112 Fünf Minuten Vollgas, 12m 50, 20m !~100 20 Minuten Vollgas, 6m 50>40', 'profil'],
    ['maximalpuls', 'Maximalpuls', 'Zehn Minuten immer härter, die letzte alles, am Ende im Stehen. Nur gesund und ausgeruht, und mit Pulsgurt.', '15m 45>80, 3m 55, 8m !~95 Hart und steigern, 1m30s !~115 Alles geben, 30s !~160 Im Stehen sprinten, 7m 50>35', 'puls'],
  ],
};
export const LIBRARY: Unit[] = (Object.keys(ROWS) as CatId[]).flatMap(cat => ROWS[cat].map(([id, name, text, plan, test]) => ({ id, cat, name, text, plan, ...(test && { test }) })));
/** Einheiten einer Kategorie, kurze zuerst. Tests stehen in der Reihenfolge, in der man sie braucht */
export const unitsOf = (cat: CatId) => { const l = LIBRARY.filter(u => u.cat === cat), t = (u: Unit) => totalTime(planSteps(u.plan, 200)); return cat === 'tests' ? l : l.sort((a, b) => t(a) - t(b)); };
/** Lockere Fahrt mit beliebiger Dauer, für ruhige Tage im Trainingsplan */
export const lockerUnit = (min: number): Unit => ({ id: String(min), cat: 'locker', name: `Locker fahren, ${min} Minuten`, text: 'Ganz entspannt, du kannst dich dabei gut unterhalten. Ruhige Tage machen die harten erst wirksam.', plan: `5m 45>62, ${min - 10}m 65, 5m 55>40` });
/** Einheit zu „kategorie/name“ oder „locker/minuten“ */
export const unitByRef = (ref: string): Unit | null => { const [cat, id] = ref.split('/'); if (cat === 'locker') return /^\d{2,3}$/.test(id) && +id >= 20 && +id <= 300 ? lockerUnit(+id) : null; return LIBRARY.find(u => u.cat === cat && u.id === id) ?? null; };
export const toWorkout = (u: Unit): Workout => ({ id: `${u.cat}/${u.id}`, name: u.name, plan: u.plan, ...(u.test && { test: u.test }) });
