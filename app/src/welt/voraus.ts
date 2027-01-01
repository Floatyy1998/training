// Wie weit voraus die Kacheln der 3D-Welt bestellt werden
/** Meter entlang der Strecke. tempo in m/s, bauzeit: gemessene Sekunden je Kachel samt ihrer Häuser. So weit, wie die Figur kommt, während zwei Kacheln entstehen, und zehn Sekunden Luft für die Häuser */
export const vorausWeite = (tempo: number, bauzeit: number): number => Math.max(350, Math.min(3200, tempo * (bauzeit * 2 + 10)));
