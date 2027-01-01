// Welche Detailstufen eines Bautyps gebraucht werden: Seine Bilder sind groß (2048² je Farbe), deshalb lädt ein Typ erst, wenn ein Bau von ihm in Sichtweite steht,
// und die feine Stufe erst, wenn einer nah genug ist. Freigegeben wird mit Abstand zur Ladegrenze, damit nichts hin und her lädt. Reine Rechnung, ohne three.
/** dmin: Abstand zum nächsten Bau des Typs (Infinity: keiner steht), dn: bis hier die feine Stufe, dmax: bis hier überhaupt zu sehen; hat: was geladen ist oder gerade lädt */
export function bedarf(dmin: number, dn: number, dmax: number, hat: { nah: boolean; fern: boolean }): { nah: boolean; fern: boolean } {
  return { nah: dmin < dn + (hat.nah ? 300 : 150), fern: dmin < dmax + (hat.fern ? 500 : 200) };
}
