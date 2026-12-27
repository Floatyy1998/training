// Wahrzeichen der 3D-Welt: einzelne berühmte Bauwerke, von Hand nachgebaut und an ihrem echten Ort aufgestellt
import type { Kit, Place } from '../worldmesh';

export type Icon = {
  id: string; name: string;
  /** Mitte des Bauwerks in Grad */
  lat: number; lon: number;
  /** Umkreis in Metern, in dem die Häuser aus der Karte entfallen, weil das Wahrzeichen dort steht */
  clear: number;
  /** Kurs der eigenen x-Achse in Grad: 0 Norden, 90 Osten */
  turn: number;
  /** Führt eine Strecke über das Bauwerk (Brücke)? Dann die Höhe der Fahrbahn über dem Wasser in Metern */
  deck?: number;
  /** Baut das Wahrzeichen um den Ursprung von P. P.y ist der Boden in der Mitte. Unten etwas überstehen lassen (Sockel bis 3 m unter P.y), weil der Boden nicht eben ist */
  build: (k: Kit, P: Place) => void;
};
