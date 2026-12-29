// Kleine Pflanzen an Häusern: Blumenampeln, Buchskugeln, Blumenkästen, Kübel, Balkongrün. Die Teile der Bausätze tragen nur Anker (Feld pflanzen: [[art, x, y, z, groesse, drehung], …]),
// worldkitbau.ts liefert daraus je Haus sechs Zahlen je Pflanze: Nummer in dieser Liste, x, y, z, Größe, Drehung. Ohne three.js, weil auch der Hintergrundfaden die Liste liest.
/** Neue Arten nur hinten anhängen. Nullpunkt: Ampel am Haken oben, Kasten Hinterkante unten in der Mitte (Größe = Länge in Metern), Kugel und Topf am Boden in der Mitte, Bougainvillea am Boden an der Wand (1,7 m breit, 2,6 m hoch) */
export const HAUSPFLANZEN: readonly string[] = ['ampel_rot', 'ampel_lila', 'ampel_weiss', 'kugel', 'kasten_rot', 'kasten_rosa', 'kasten_bunt', 'kasten_gruen', 'topf_buchs', 'topf_strauch', 'bougainvillea', 'topf_japan'];
/** Zahlen je Pflanze in der Lieferung */
export const HAUSPFLANZE_ZAHLEN = 6;
/** Ein Kasten ist aus Stücken von 50 cm gebaut, die sich etwas strecken: so passt er unter jedes Fenster. Gibt Zahl und Streckung zurück */
export const kastenstuecke = (lang: number): [number, number] => { const n = Math.max(1, Math.round(lang / .5)); return [n, lang / n / .5]; };
