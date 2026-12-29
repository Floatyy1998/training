// Wann die 3D-Welt gezeigt wird. Der Normalfall: alles rund um die Figur steht. Auf langsamen Geräten und Leitungen gibt es einen Notstart, der nur Boden unter
// der Figur verlangt. Fehlt sogar der, entsteht nebenher eine einfache Fassung der Kacheln. Bis dahin zeigt das Ladebild die Gegend von oben, nie einen leeren Himmel.
export type Lage = {
  /** Millisekunden seit dem ersten Versuch. Ein Sprung zu einer anderen Stelle stellt die Uhr nur zurück, wenn die Welt schon stand */ seit: number;
  /** Alle nötigen Kacheln mit Straßen und Häusern, dazu die Ferne */ alles: boolean; /** Fenster und Gesimse rund um die Figur */ nah: boolean;
  /** Unter der Figur und auf den nächsten Metern liegt Boden */ boden: boolean;
  /** Eigene Figur samt Rad und Tier ist geladen */ figur: boolean; /** Programme der Grafikkarte: 0 noch nicht angefangen, 1 werden übersetzt, 2 fertig */ programme: 0 | 1 | 2;
};
export type Start = { zeigen: boolean; /** Programme jetzt übersetzen */ uebersetzen: boolean; /** Schon zeichnen, noch hinter dem Ladebild */ malen: boolean; /** Einfache Fassung der fehlenden Kacheln bestellen */ einfach: boolean; /** Kein Faden hat Boden geliefert: Die Seite legt selbst eine schlichte Fläche unter die Strecke */ notboden: boolean };
/** Ab hier genügt der Boden; so lange wartet der Notstart noch auf die geladene Figur und auf die Programme. Danach stehen die einfache Figur (mit Rad) und notfalls ein kurzer Ruck */
export const NOT = 20000, FIGUR = 23000, PROGRAMME = 25000, FRUEH = 9000;
export function start(l: Lage): Start {
  const not = l.seit > NOT && l.boden, gleich = l.alles && l.seit > 60;
  return {
    zeigen: gleich && l.nah && l.figur && l.programme > 1 || not && (l.figur || l.seit > FIGUR) && (l.programme > 1 || l.seit > PROGRAMME),
    /* Schon vor dem Notstart, sobald Boden da ist: sonst kämen die Sekunden dafür noch obendrauf */ uebersetzen: gleich || l.boden && l.seit > FRUEH, malen: gleich || not, einfach: !l.boden && l.seit > FRUEH, notboden: !l.boden && l.seit > NOT,
  };
}

/** Was eine nahe Kachel gerade ist: state 'ok' heißt, ihr Boden steht. leer: Das Verzeichnis der Bausätze fehlte, alle Häuser stehen aus. wege: Straßen stehen aus. nah: Hauslieferungen rund um die Figur stehen aus. late und left: Hauslieferungen und Teile insgesamt */
export type Kachelstand = { state: string; leer?: boolean; wege?: unknown; nah?: number; late?: number; left?: number };
/** Zählt die Kachel als fertig? Nie, solange Straßen oder Häuser ausstehen. frisch: Sie entstand für diesen Start, dann genügen die Häuser rund um die Figur; eine ältere muss ganz stehen */
export const kachelSteht = (c: Kachelstand | undefined, frisch: boolean): boolean => !!c && c.state === 'ok' && !c.leer && !c.wege && (frisch ? !c.nah : !c.late && !c.left);
