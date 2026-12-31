// Werte im Training finden: mit Strecke stehen sie breit in der Leiste im Bild (.whud), am Handy hochkant in der Leiste über dem Bild (.wfest), sonst in der Tafel (.trio, .lead). Die Selektoren treffen nur, was zu sehen ist
/** Tafel oder Leiste, je nachdem, was zu sehen ist */
export const tafel = p => p.locator('.whud:visible, .wfest:visible, .trio:visible').first();
/** Ein Wert neben dem großen, name wie in der Leiste und der Tafel */
export const wert = (p, name) => p.locator(`:is(.whud, .wfest) .wv:has(> span:text-is("${name}")) > b:visible, .trio > div:has(> h2:text-is("${name}")) > b:visible`).first();
export const gang = p => p.locator(':is(.whud, .wfest) .wv:has(> span:text-is("Gang")) > b:visible, .lead .gear b:visible').first();
/** Kein Gang, weder in der Tafel noch in der Leiste, und keine Schaltknöpfe */
export const ohneGang = async p => await p.locator('.gear, .shifter, :is(.whud, .wfest) .wv:has(> span:text-is("Gang"))').count() === 0;
export const ziel = (p, w) => p.locator(`:is(.whud, .wfest) .wmain em:text-is("Ziel ${w}"):visible, .lead p:text-is("Ziel ${w} Watt"):visible`);
