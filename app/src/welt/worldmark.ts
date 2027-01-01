// Wahrzeichen (einzelne Modelle an festen Orten: Pyramide, Dom, Brücke) und Bautypen (Dorfkirche, Torii ...: ein Modell, viele Standorte) der 3D-Welt.
// Die Modelle kommen aus scripts/blender/mark.py: je Detailstufe eine GLB nur mit Geometrie und ein Atlas (Farbton mal Schatten, dazu Relief);
// große Flächen bekommen zusätzlich ein gekacheltes Foto als Feinzeichnung (zweite UV-Lage). Eigenständig: kennt World.tsx nicht.
// Stufen der Geräte: 0 lädt nur kleine Texturen und Stufen bis 8.000 Dreiecke, 1 bis 40.000, 2 und 3 alles. Geladen wird erst, was nahe genug ist.
import { weltdatei } from './weltquelle.ts';
import { BufferAttribute, DoubleSide, Group, InstancedMesh, Matrix4, Mesh, MeshStandardMaterial, NoColorSpace, Quaternion, RepeatWrapping, SRGBColorSpace, Vector3, type BufferGeometry, type Camera, type Texture, Vector2, Vector4 } from 'three';
import { Bildlader } from './bildlader';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import type { Baugrund, Eben, Place } from './worldgrund';
import type { Tier } from './worldtier';
import type { Bahn } from './worldbahn';
import { einmal, hole, holeJson } from './adresse.ts';
import { bedarf } from './worldtypbedarf.ts';
import { blickWinkel, DREH, imBild, schattenImBild } from './blickfeld.ts'; import { istFest, verdeckt, type Kasten } from './typsicht.ts'; // Kern
import { faelle } from './worldfall.ts'; // Natur2: Wasserfälle
import { beiblatt, brauchbar, brauchbareTypen } from './markpruefung.ts'; // Register: kaputte Einträge und Modelle fallen einzeln aus

type MatInfo = { /** klares Glas: Deckkraft der Scheibe; sie spiegelt den Himmel und lässt durchsehen */ glas?: number; /** durchbrochene Fläche: Art, Teilung, Stabbreite, Rand (in Kachelbreiten) */ gitter?: [number, number, number, number]; kachel?: string; breite: number; rau: number; nk: number; mittel?: number[]; /** die Kachel gibt nur Helligkeit, keine Farbe */ einfarbig?: boolean; /** gezeichnetes Bild (Schild, Laterne): die Kachel behält ihre großen Farbflächen */ bild?: boolean; /** Foto einer Quadermauer: Unterkanten der Steinreihen; je Wiederholung wird eine andere Reihe gezeigt */ reihen?: number[]; /** Foto einzelner Quader: Ausschnitt (u, v, Breite, Höhe) je Stein, nach Seitenverhältnis geordnet. uv1 zählt dann Steinlagen: v = Nummer der Lage + Anteil, u in Lagenhöhen */ steine?: number[][]; /** weicher Rand: uv1.v misst ab der Außenkante, dazwischen wird das Teil durchsichtig (Kachelbreiten) */ saum?: [number, number]; /** Foto ohne Fugen: zwei versetzte Ausschnitte mischen */ streu?: boolean; /** Legt sich auf das wirkliche Gelände: 2 Punkt für Punkt (Sand, Schuttfuß, Bodenplatten), 1 jeder Stein für sich, nur senkrecht verschoben */ lose?: 1 | 2 };
type Level = { i: number; glb: string; dreiecke: number; px: number; bytes: number; bytes_k: number; mats: string[] };
type Sheet = { id: string; name: string; art: 'mark' | 'typ'; masse: { b: number; t: number; h: number; unten: number }; r: number; mitte: [number, number]; stufen: Level[]; orm: boolean; mats: Record<string, MatInfo>; /** Licht im Schatten mal so viel, je Farbe: Vom hellen Platz davor kommt an der Schauseite mehr zurück, als der Himmel allein gibt (Rom: Fronten nach Norden und Osten). Sonst 1 */ licht?: [number, number, number]; b?: number; t?: number; h?: number; dehnbar?: { b?: [number, number]; t?: [number, number]; h?: [number, number] }; gleich?: boolean };
/** Eintrag im Register models/mark/index.json */
export type MarkEntry = { enge?: Enge[]; id: string; /** Kennung des Modells, wenn dasselbe an mehreren Stellen steht */ wie?: string; name?: string; lat: number; lon: number; /** Kompassrichtung der Modell-Nordachse in Grad */ nord: number; /** Halbmesser des Modells um seinen Ursprung */ r: number; h: number; /** so weit ist es zu sehen (m) */ sicht: number; /** Schauseite: Kompassrichtung in Grad, in die die Front blickt (Sphinx 90 = nach Osten). Fehlt sie, gibt es keine bevorzugte Seite */ front?: number;
  bytes: number[]; bytes_k: number[]; stufen: number[]; dreiecke: number[]; mitte?: [number, number]; /** Umriss [[lon, lat], ...]: hier keine erzeugten Häuser */ grund?: [number, number][]; /** Brückendeck für worldbridge: Halbmesser und Höhe über Wasser */ deck?: { r: number; h: number; /** Höhenverlauf der Fahrbahn: [Meter entlang der Modell-Nordachse ab der Mitte, Höhe über Wasser], dazwischen gerade */ profil?: [number, number][] }; /** weitere Kennungen aus dem Verzeichnis, die dieses Modell mit abdeckt */ deckt?: string[]; /** Grube: Umriss und Tiefe, falls das Gelände dort tiefer liegen soll */ mulde?: { grund: [number, number][]; tiefe: number };
  /** Höhe des Modellbodens über dem Meer. Fehlt sie, setzt sich das Modell auf das Gelände */ hoehe?: number; /** Baugrund: hier kommt das Gelände auf diese Höhe (auch mehrere Flächen, etwa Hof und Terrasse) */ eben?: Eben | Eben[]; /** Grube, die das Modell selbst auskleidet: hier wird das Gelände ausgeschnitten */ loch?: [number, number][]; /** Gelände ringsum, in dem die Karte Mauerreste als Häuser führt */ feld?: [number, number][]; /** Umrisse, in denen das Modell seinen Boden selbst mitbringt (Hof, Tempelräume): dort keine Straße zeichnen */ eigen?: [number, number][][]; /** einzelne Umrisse ringsum, an denen kein Haus entstehen soll */ weg?: [number, number][][]; /** so hoch läuft die Strecke auf dem Wahrzeichen (Wehrgang einer Mauer): Linie [lon, lat, y] und Breite, siehe worldbahn.ts */ bahn?: Bahn };
/** Enge Stelle, durch die der Weg führt (Tor, Tempelgang), in den Achsen des Modells: Mittellinie von a nach b [x, y], frei: Meter zu jeder Seite, hoch: lichte Höhe über dem Boden, fehlt sie, ist es oben offen */
export type Enge = { a: [number, number]; b: [number, number]; frei: number; hoch?: number };
/** Dasselbe in Metern der Welt; decke: Höhe der Decke in der Welt, null: oben offen */
export type EngeWelt = { ax: number; az: number; bx: number; bz: number; frei: number; decke: number | null };
/** Eintrag im Register models/typ/index.json */
export type TypEntry = { enge?: Enge[]; id: string; r: number; h: number; b?: number; t?: number; stufen: number[]; dreiecke: number[]; bytes: number[]; bytes_k: number[] };
/** Blickziel für die Kamera, in Metern der Welt: x, z Mitte des Grundrisses, y Fuß, h Höhe über dem Fuß, r Halbmesser um die Mitte. front: Kompassrichtung (Grad), in die die Schauseite blickt; wer von dort herschaut, sieht die Front */
export type Blickziel = { id: string; name?: string; x: number; y: number; z: number; h: number; r: number; front?: number; /** Kern L: Die Strecke läuft selbst darauf (Mauer, Brücke): zieht den Blick nicht zur Seite */ weg?: boolean };
export type { Place };
type Part = { geo: BufferGeometry; mat: MeshStandardMaterial; local: Matrix4; lose?: 1 | 2 };
/** Ein Teil, das dem Gelände folgt: Höhen, wie sie im Modell stehen (Boden = 0), und je Stein seine Punkte */
type Lage = { geo: BufferGeometry; y: Float32Array; steine: Uint32Array[] | null };
/** Löst ein Teil aus der gepackten Form, damit seine Punkte einzeln versetzt werden können. Rechnet die Lage am Knoten ein */
function lage(p: Part): Lage {
  const a = p.geo.getAttribute('position'), n = a.count, pos = new Float32Array(n * 3), y = new Float32Array(n), v = new Vector3(); for (let i = 0; i < n; i++) { v.fromBufferAttribute(a, i).applyMatrix4(p.local); v.toArray(pos, i * 3); y[i] = v.y; }
  p.geo.setAttribute('position', new BufferAttribute(pos, 3)); p.local = new Matrix4(); if (p.lose !== 1) return { geo: p.geo, y, steine: null };
  // Zusammenhängende Steine finden: Punkte an derselben Stelle gehören zusammen, dazu alles, was ein Dreieck verbindet
  const wer = new Uint32Array(n), da = new Map<string, number>(), wurzel = (i: number) => { while (wer[i] !== i) i = wer[i] = wer[wer[i]]; return i; }; for (let i = 0; i < n; i++) { const k = Math.round(pos[i * 3] * 500) + ':' + Math.round(pos[i * 3 + 1] * 500) + ':' + Math.round(pos[i * 3 + 2] * 500), j = da.get(k); if (j == null) da.set(k, i); wer[i] = j ?? i; }
  const idx = p.geo.index!; for (let i = 0; i < idx.count; i += 3) { const q = wurzel(idx.getX(i)); for (const k of [1, 2]) wer[wurzel(idx.getX(i + k))] = q; }
  const l = new Map<number, number[]>(); for (let i = 0; i < n; i++) { const w = wurzel(i), q = l.get(w); q ? q.push(i) : l.set(w, [i]); }
  return { geo: p.geo, y, steine: [...l.values()].map(q => Uint32Array.from(q)) };
}
/** Legt ein Teil auf das Gelände. x, z, cos, sin: Platz und Drehung des Modells; y0: Höhe seines Bodens. Wo noch kein Gelände geladen ist, bleibt es, wie es gebaut wurde */
function lege(l: Lage, x: number, z: number, y0: number, c: number, s: number, height: (x: number, z: number) => number | null | undefined) {
  const a = l.geo.getAttribute('position') as BufferAttribute, p = a.array as Float32Array, boden = (i: number) => { const h = height(x + p[i * 3] * c + p[i * 3 + 2] * s, z - p[i * 3] * s + p[i * 3 + 2] * c); return h == null ? null : h - y0; };
  if (!l.steine) for (let i = 0; i < a.count; i++) p[i * 3 + 1] = l.y[i] + (boden(i) ?? 0);
  else for (const q of l.steine) { let lo = Infinity, hi = -Infinity, unten = Infinity, oben = -Infinity; for (const i of q) { const h = boden(i); if (h != null) { lo = Math.min(lo, h); hi = Math.max(hi, h); } unten = Math.min(unten, l.y[i]); oben = Math.max(oben, l.y[i]); }
    // der tiefste Boden unter dem Stein zählt, sonst schwebt eine Ecke; am steilen Hang verschwindet er aber höchstens zur Hälfte
    const d = lo === Infinity ? 0 : Math.max(lo, hi - (oben - unten) * .5); for (const i of q) p[i * 3 + 1] = l.y[i] + d; }
  a.needsUpdate = true; l.geo.computeBoundingSphere();
}
/** onMaterial: wird für jedes neu gebaute Material einmal gerufen, bevor es gezeichnet wird, z. B. für den Sonnenschatten der Welt */
type Opts = { tier: Tier; base?: string; anisotropy?: number; onMaterial?: (m: MeshStandardMaterial) => void;
  /** Eine Stufe ist geladen (i: 0 fein bis 2 fern) und darf ins Bild, sobald das Versprechen erfüllt ist: hier Programme übersetzen und Bilder hochladen */ bereit?: (g: Group, i: number) => Promise<unknown>;
  /** Zweite Bühne für alles, was weiter weg ist als so viele Meter: dort verdecken es ferne Berge richtig */ fern?: { group: Group; ab: () => number; /** Kern: liegt hier Boden einer nahen Kachel? */ nah?: (x: number, z: number) => boolean } };

/** Dreiecke, die die feinste Stufe je Gerätestufe haben darf; darunter: nur kleine Texturen? */
const NAH = [13000 /* vorher 8000: 26 bekannte Bauwerke (Notre-Dame, Brandenburger Tor, Himeji …) zeigten auf Sparsam nur die grobe Fernfassung, ihre mittlere hat 8.100 bis 12.600 Dreiecke */, 40000, 1e9, 1e9], KLEIN = [true, true, false, false];
/** Abstand in Halbmessern des Modells, bis zu dem die feinste und die mittlere Stufe gezeigt werden */
const Q0 = [1.5, 2.5, 3, 4], Q1 = [5, 9, 14, 18];
/** Die feinste Stufe nie weiter weg als so viele Meter (vom Rand des Modells): dahinter flimmern feine Stufen und Fugen nur noch */
/* Kern: auf Stufe 1 170 statt 380 m. Dahinter sind es zu viele Dreiecke auf einmal (Venedig, Markusplatz) und die feine Stufe füllt mit 1024er Bildern nur den Speicher */ const FEIN = [140, 170, 460, 460];
/** Kern: So viele Dreiecke dürfen die nahen Fassungen der Bautypen zusammen haben. Im Kaiserpalast in Peking stehen über hundert Hallen beisammen */
const TYPLAST = [70000, 190000, 1e12, 1e12];

/** Kachel lesen, ohne dass sich etwas sichtbar wiederholt. Quadermauer (MARK_REIHEN): jede Steinreihe wechselt nach jeder Kachelbreite zufällig auf eine andere Reihe des Fotos, der Schnitt sieht wie eine Fuge aus.
    MARK_STREU: ein weiches Rauschen blendet zwischen zufällig verschobenen Ausschnitten. Die Ableitungen kommen von der ungestörten Lage, sonst flimmern die Schnitte. lod < 0: normale Verkleinerung */
/** Quaderwerk aus einzelnen Steinen (MARK_STEINE): jede Lage bekommt eigene, ungleich breite Blöcke, jeder Block einen ganzen fotografierten Stein, eigene Helligkeit, Neigung, Fuge und Bruchkante.
    markH und markB rechnen genau wie wurf() und fuge() in mark_gizeh.py: dort liegen die Versätze der Geometrie auf denselben Fugen. Beides nur gemeinsam ändern. */
const STEINE = `
float markV( vec2 p ) { vec2 e = floor( p ), t = smoothstep( 0.0, 1.0, p - e ); return mix( mix( markZ( e ), markZ( e + vec2( 1.0, 0.0 ) ), t.x ), mix( markZ( e + vec2( 0.0, 1.0 ) ), markZ( e + 1.0 ), t.x ), t.y ); }
#ifdef MARK_STEINE
uniform vec4 markS[ MARK_STEINE ];
vec4 mS; vec2 mUv, mA, mB, mN; float mL, mM, mG;
float markH( int a, int b ) { uint h = uint( a ) * 374761393u + uint( b ) * 668265263u; h = ( h ^ ( h >> 13u ) ) * 1274126177u; h ^= h >> 16u; return float( h & 65535u ) / 65535.0; }
float markB( int k, int id ) { return float( k ) + ( markH( k, id ) - .5 ) * .76; }
void markBlock( vec2 uv ) {
	vec2 a = dFdx( uv ), b = dFdy( uv ); float fw = max( length( a ), length( b ) ), nah = 1.0 - smoothstep( .25, .9, fw ), mitte = 1.0 - smoothstep( 1.0, 3.5, fw );
	vec2 z = vec2( markV( uv * 1.9 ), markV( uv * 1.9 + 19.7 ) ), q = uv + ( z - .5 ) * vec2( .09, .11 ) * nah;
	int id = int( floor( q.y ) ); float f = q.y - float( id ), cw = 1.1 + .55 * markH( 7919, id ), x = q.x / cw; int k = int( floor( x ) );
	if ( x < markB( k, id ) ) k --; else if ( x >= markB( k + 1, id ) ) k ++;
	float b0 = markB( k, id ), b1 = markB( k + 1, id ), p = ( x - b0 ) / ( b1 - b0 ), w = ( b1 - b0 ) * cw, r1 = markH( k + 3001, id ), r2 = markH( k + 6007, id ), r3 = markH( k + 9001, id ), r4 = markH( k + 12007, id );
	vec4 s = markS[ int( clamp( ( w - .6 ) * .5 + ( r1 - .5 ) * .55, 0.0, .999 ) * float( MARK_STEINE ) ) ]; mM = r2 < .5 ? - 1.0 : 1.0; mS = s;
	// die dunklen Ränder des Fotos bleiben draußen; die Grundhelligkeit der Steine wird unten weitgehend angeglichen (mG), sonst wirkt die Wand wie ein Schachbrett
	float pi = mix( .05, .95, p ); mUv = s.xy + s.zw * vec2( mM < 0.0 ? 1.0 - pi : pi, mix( .05, .97, f ) ); mG = .74 * ( 1.0 - smoothstep( .2, .8, fw ) ); mA = a * vec2( mM * s.z / w, s.w ); mB = b * vec2( mM * s.z / w, s.w );
	float js = markH( ( p < .5 ? k : k + 1 ) + 15013, id ), seite = p < .5 ? - 1.0 : 1.0, dx = min( p, 1.0 - p ) * w, dy = 1.0 - f;
	// Helligkeit: jeder Block anders, wenige auffallend dunkel oder hell; darüber große, weiche Bahnen und Flecken über viele Lagen
	float t = .92 + .16 * r3; if ( r4 < .05 ) t *= .85; else if ( r4 > .95 ) t *= 1.08;
	mL = mix( 1.0, t, mitte ) * ( 1.0 + ( markV( uv * vec2( .085, .11 ) ) - .5 ) * .34 + ( markV( uv * vec2( .3, .055 ) + 7.0 ) - .5 ) * .26 );
	// Fugen verschieden breit und tief, viele fast geschlossen; Schatten am Fuß jeder Lage; einzelne Blöcke sind ausgebrochen und liegen im Schatten der Lage darüber
	float g = .006 + .05 * js * js, fu = smoothstep( g, g + .045 + fw, dx ), bo = smoothstep( - .02, .13 + fw, f + ( z.x - .5 ) * .1 );
	mL *= mix( 1.0, mix( mix( .93, .42, js ), 1.0, fu ) * mix( .55, 1.0, bo ), nah ); if ( r2 > .95 ) mL *= mix( 1.0, mix( .9, .55, smoothstep( .1, .95, f ) ), mitte );
	// abgewitterte Oberkanten und Ecken
	float r = .5 * fract( r3 * 7.0 + ( seite > 0.0 ? .37 : 0.0 ) ), e = 1.0 - smoothstep( - .05, .05 + fw, dx * .8 + dy - r * r * 1.9 + ( z.y - .5 ) * .22 ); mL *= 1.0 - .13 * e * nah;
	mN = ( vec2( r1, r2 ) - .5 ) * vec2( .3, .22 ) * mitte + nah * ( vec2( seite * smoothstep( .15, 0.0, dx ) * .5, smoothstep( .2, 0.0, dy ) * .65 - smoothstep( .09, 0.0, f ) * .3 ) + e * vec2( seite * .5, .7 ) );
}
#endif
#ifdef MARK_SAUM
uniform vec2 markSaum;
#endif
`;
/** Durchbrochene Flächen (Fachwerk, Geländer): Löcher aus Formeln statt aus einem Bild, siehe foto(gitter=...) in mark.py */
const GITTER = `#ifdef MARK_GITTER
uniform vec4 markG;
/** Anteil eines Stabs der Breite w im Bildpunkt, Stäbe alle p; Abstand x, Punktgröße f: nah scharf, in der Ferne der Mittelwert, dadurch flimmert nichts */
float markStab( float x, float p, float w, float f ) { float d = abs( fract( x / p + .5 ) - .5 ) * p; return mix( clamp( ( min( d + f * .5, w * .5 ) - max( d - f * .5, - w * .5 ) ) / f, 0.0, 1.0 ), min( 1.0, w / p ), smoothstep( .5, 1.1, f / p ) ); }
float markKante( float d, float f ) { return clamp( d / f + .5, 0.0, 1.0 ); }
float markGitter( vec2 u ) {
	float p = markG.x, w = markG.y, e = markG.z, a = ( u.x - u.y ) * .7071, b = ( u.x + u.y ) * .7071, fx = max( fwidth( u.x ), 1e-5 ), fy = max( fwidth( u.y ), 1e-5 ), g = 0.0;
#if MARK_GITTER == 1 || MARK_GITTER == 2
	g = 1.0 - ( 1.0 - markStab( a, p * .7071, w, max( fwidth( a ), 1e-5 ) ) ) * ( 1.0 - markStab( b, p * .7071, w, max( fwidth( b ), 1e-5 ) ) );
#endif
#if MARK_GITTER == 2
	if ( e > 0.0 ) g = 1.0 - ( 1.0 - g ) * ( 1.0 - markStab( u.y, p, e, fy ) );
#endif
#if MARK_GITTER == 3
	g = markStab( u.x, p, w, fx );
#endif
#if MARK_GITTER == 4
	vec2 c = vec2( fract( u.x / p ) * p - p * .5, u.y - .6 ); float r = length( c ), fr = max( fx, fy );
	g = 1.0 - ( 1.0 - markStab( u.x, p, w, fx ) ) * ( 1.0 - mix( markKante( w * .4 - abs( r - .27 ), fr ), .3, smoothstep( .3, .9, fr / p ) ) ) * ( 1.0 - markStab( u.x + p * .5, p, w * .6, fx ) * markKante( .33 - u.y, fy ) );
#endif
#if MARK_GITTER == 5
	vec2 c = vec2( abs( fract( u.x ) - .5 ), max( 0.0, .5 - w * .5 + e - u.y ) ); g = mix( 1.0 - markKante( .5 - w * .5 - length( c ), max( fx, fy ) ), w + .1, smoothstep( .5, 1.1, max( fx, fy ) ) );
#endif
#if MARK_GITTER == 1 || MARK_GITTER == 3 || MARK_GITTER == 4
	g = 1.0 - ( 1.0 - g ) * ( 1.0 - max( markKante( e - u.y, fy ), markKante( u.y - 1.0 + e, fy ) ) );
#endif
	return g;
}
#endif
`;
const KACHEL = `
float markZ( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }
vec3 markHol( sampler2D s, vec2 o, vec2 a, vec2 b, float lod ) { return lod < 0.0 ? textureGrad( s, o, a, b ).rgb : textureLod( s, o, lod ).rgb; }
#ifdef MARK_REIHEN
uniform float markR[ MARK_REIHEN + 1 ];
#endif
vec3 markBild( sampler2D s, vec2 uv, float lod ) {
	vec2 a = dFdx( uv ), b = dFdy( uv );
#if defined( MARK_REIHEN )
	float v = uv.y - markR[ 0 ], n = floor( v ), f = v - n + markR[ 0 ]; int r = 0;
	for ( int i = 1; i < MARK_REIHEN; i ++ ) if ( f >= markR[ i ] ) r = i;
	float id = n * 8.0 + float( r ), c = floor( uv.x + markZ( vec2( id, 7.0 ) ) ); int q = int( markZ( vec2( c, id ) ) * float( MARK_REIHEN ) );
	return markHol( s, vec2( uv.x + markZ( vec2( id + 31.0, c ) ), mix( markR[ q ], markR[ q + 1 ], ( f - markR[ r ] ) / ( markR[ r + 1 ] - markR[ r ] ) ) ), a, b, lod );
#elif defined( MARK_STREU )
	vec2 g = uv * .8, e = floor( g ), t = smoothstep( 0.0, 1.0, g - e );
	float k = mix( mix( markZ( e ), markZ( e + vec2( 1.0, 0.0 ) ), t.x ), mix( markZ( e + vec2( 0.0, 1.0 ) ), markZ( e + 1.0 ), t.x ), t.y ) * 8.0, i = floor( k );
	return mix( markHol( s, uv + sin( vec2( 3.0, 7.0 ) * i ), a, b, lod ), markHol( s, uv + sin( vec2( 3.0, 7.0 ) * ( i + 1.0 ) ), a, b, lod ), smoothstep( .25, .75, k - i ) );
#else
	return markHol( s, uv, a, b, lod );
#endif
}`;

/** Material: Atlas (uv) trägt Farbton, Alter und Schatten, die Kachel (uv1) die Feinzeichnung; Farbe = Atlas * Kachel / grobe Kachelfarbe.
    Geteilt wird durch die stark verkleinerte Kachel (Mip-Stufe mit 8 Bildpunkten), nicht nur durch ihren Mittelwert: so fallen genau die großen Flecken weg, an denen man die Wiederholung sieht. */
/** Kacheln mit Fenstern: Felder je Kachel waagrecht und senkrecht, Oberkante und Unterkante der Scheibe im Feld */
const SCHEIBEN: Record<string, string> = { shib_glas: 'vec4( 8.0, 3.0, .0125, .7875 )', shib_band: 'vec4( 6.0, 3.0, .14, .635 )', shib_laden: 'vec4( 3.0, 3.0, .02, .965 )', /* NY: */ ny_glas: 'vec4( 8.0, 3.0, .007, .793 )', ny_kalk: 'vec4( 8.0, 3.0, .075, .6 )' };
/* Register: exportiert für tests/welt/markshader.test.ts */
export function material(m: MatInfo, c: Texture, n: Texture, orm: Texture | null, kc: Texture | null, kn: Texture | null, k: number, fein: boolean, licht?: [number, number, number]): MeshStandardMaterial {
  const mat = new MeshStandardMaterial({ roughness: orm ? 1 : m.rau, metalness: 0, normalMap: n, aoMap: c, aoMapIntensity: 0 }), inv = new Vector3(1, 1, 1);
  if (orm) mat.roughnessMap = orm;
  if (m.glas != null) { mat.transparent = true; mat.opacity = m.glas; mat.depthWrite = false; mat.metalness = 1; } // klares Glas (Louvre-Pyramide): Himmel spiegelt, dahinter scheint durch
  let kn2: Texture | null = null;
  if (kc && m.mittel) { const t = kc.clone(); t.channel = 1; t.repeat.set(k, k); t.needsUpdate = true; mat.map = t; inv.set(1 / m.mittel[0], 1 / m.mittel[1], 1 / m.mittel[2]); if (m.einfarbig) { const l = .2126 * m.mittel[0] + .7152 * m.mittel[1] + .0722 * m.mittel[2]; inv.set(.2126 / l, .7152 / l, .0722 / l); mat.defines = { MARK_MONO: '' }; } if (m.bild) mat.defines = { ...mat.defines, MARK_BILD: '' }; if (kn && m.nk > 0) { kn2 = kn; mat.defines = { ...mat.defines, MARK_KN: '' }; }
    if (m.steine) mat.defines = { ...mat.defines, MARK_STEINE: m.steine.length }; else if (m.reihen) mat.defines = { ...mat.defines, MARK_REIHEN: m.reihen.length }; else if (m.streu && fein) mat.defines = { ...mat.defines, MARK_STREU: '' };
    if (m.saum) { mat.defines = { ...mat.defines, MARK_SAUM: '' }; mat.transparent = true; mat.depthWrite = false; } else if (m.gitter) { mat.defines = { ...mat.defines, MARK_GITTER: m.gitter[0], ...(fein ? {} : { MARK_KORN: '' }) }; mat.side = DoubleSide; mat.alphaToCoverage = fein; } else if (m.lose === 2) { mat.polygonOffset = true; mat.polygonOffsetFactor = 0; mat.polygonOffsetUnits = -4; /* ein Faktor verschöbe die Fläche je nach Blickwinkel verschieden weit */ } }
  /* Shibuya: hinter diesen Glasfassaden brennt nachts Licht (NACHT_ENDE in worldnacht.ts) */ const scheibe = mat.map && SCHEIBEN[m.kachel ?? '']; if (scheibe) mat.defines = { ...mat.defines, NACHT_SCHEIBE: scheibe };
  mat.onBeforeCompile = s => {
    s.uniforms.markLicht = { value: new Vector3(...(licht ?? [1, 1, 1])) };
    s.uniforms.markInv = { value: inv }; s.uniforms.markKn = { value: kn2 }; s.uniforms.markNk = { value: m.nk }; if (m.reihen) s.uniforms.markR = { value: [...m.reihen, m.reihen[0] + 1] }; if (m.steine) s.uniforms.markS = { value: m.steine.map(v => new Vector4(v[0], v[1], v[2], v[3])) }; if (m.gitter) s.uniforms.markG = { value: new Vector4(m.gitter[1], m.gitter[2], m.gitter[3], 0) }; if (m.saum) s.uniforms.markSaum = { value: new Vector2(m.saum[0], m.saum[1]) };
    s.fragmentShader = s.fragmentShader.replace('#include <map_pars_fragment>', '#include <map_pars_fragment>\nuniform vec3 markInv; uniform vec3 markLicht;\n#ifdef USE_MAP' + KACHEL + STEINE + GITTER + '\n#endif\n#ifdef MARK_KN\nuniform sampler2D markKn; uniform float markNk;\n#endif')
      .replace('#include <lights_fragment_maps>', '#include <lights_fragment_maps>\n#ifdef RE_IndirectDiffuse\n\tirradiance *= markLicht;\n#endif')
      .replace('#include <map_fragment>', '#if defined( MARK_STEINE )\n\tmarkBlock( vMapUv );\n#if defined( MARK_MONO )\n\tdiffuseColor.rgb *= dot( markHol( map, mUv, mA, mB, -1.0 ), markInv ) * mL * mix( 1.0, 1.0 / max( dot( markHol( map, mS.xy + mS.zw * .5, mA, mB, log2( float( textureSize( map, 0 ).x ) ) - 3.0 ), markInv ), .25 ), mG );\n#else\n\tdiffuseColor.rgb *= markHol( map, mUv, mA, mB, -1.0 ) * markInv * mL * mix( vec3( 1.0 ), 1.0 / max( markHol( map, mS.xy + mS.zw * .5, mA, mB, log2( float( textureSize( map, 0 ).x ) ) - 3.0 ) * markInv, vec3( .25 ) ), mG );\n#endif\n#elif defined( USE_MAP )\n\t{ vec3 kf = markBild( map, vMapUv, -1.0 ) * markInv, kg = markBild( map, vMapUv, log2( float( textureSize( map, 0 ).x ) ) - 3.0 ) * markInv;\n#if defined( MARK_BILD )\n\tdiffuseColor.rgb *= kf;\n#elif defined( MARK_MONO )\n\tdiffuseColor.rgb *= ( kf.r + kf.g + kf.b ) / mix( 1.0, kg.r + kg.g + kg.b, .85 );\n#else\n\tdiffuseColor.rgb *= kf / mix( vec3( 1.0 ), kg, .85 );\n#endif\n\t}\n#endif\n#ifdef MARK_SAUM\n\tdiffuseColor.a *= smoothstep( markSaum.x, markSaum.y, vMapUv.y + ( markV( vMapUv * 1.1 ) - .5 ) * 1.5 );\n#endif\n#ifdef MARK_GITTER\n\t{ float g = markGitter( vMapUv );\n#ifdef MARK_KORN\n\tif ( g < .15 + .7 * fract( 52.9829189 * fract( dot( floor( gl_FragCoord.xy ), vec2( .06711056, .00583715 ) ) ) ) ) discard;\n#else\n\tif ( g < .02 ) discard; diffuseColor.a = g;\n#endif\n\t}\n#endif\n\tdiffuseColor.rgb *= texture2D( aoMap, vAoMapUv ).rgb;')
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n#ifdef MARK_KN\n\t{\n#ifdef MARK_STEINE\n\tvec3 kn = markHol( markKn, mUv, mA, mB, -1.0 ) * 2.0 - 1.0; kn.xy = kn.xy * vec2( mM, 1.0 ) * markNk + mN;\n#else\n\tvec3 kn = markBild( markKn, vMapUv, -1.0 ) * 2.0 - 1.0; kn.xy *= markNk;\n#endif\n\t normal = normalize( getTangentFrame( - vViewPosition, normal, vMapUv ) * kn ); }\n#endif');
  };
  mat.customProgramCacheKey = () => 'mark' + (mat.map ? 1 : 0) + (kn2 ? 1 : 0) + (orm ? 1 : 0) + (m.einfarbig ? 1 : 0) + '-' + (mat.defines?.MARK_REIHEN ?? 0) + 'b' + (mat.defines?.MARK_STEINE ?? 0) + (m.bild ? 'p' : '') + (m.glas != null ? 'd' : '') + (m.saum ? 'r' : '') + (m.gitter ? 'g' + m.gitter[0] : '') + (fein ? '' : 'k') + ('MARK_STREU' in (mat.defines ?? {}) ? 's' : '') + (scheibe ? 'l' + m.kachel : '');
  mat.userData.eigen = mat.map;  // die Kopie der Kachel gehört diesem Material
  return mat;
}

/** Lädt Beiblätter, Texturen und Stufen aus einem Modellordner und merkt sie sich */
function lager(base: string, kachelBase: string, aniso: number, onMaterial?: (m: MeshStandardMaterial) => void) {
  const sheets = new Map<string, Promise<Sheet>>(), tex = new Map<string, Promise<Texture>>(), loader = new Bildlader(), glb = new GLTFLoader();
  const pic = (url: string, color: boolean, repeat = false) => { let p = tex.get(url); if (!p) tex.set(url, p = loader.loadAsync(url).then(t => { t.colorSpace = color ? SRGBColorSpace : NoColorSpace; t.anisotropy = aniso; if (repeat) t.wrapS = t.wrapT = RepeatWrapping; return t; })); return p; };
  const sheet = (id: string) => { let p = sheets.get(id); if (!p) sheets.set(id, p = hole(base + id + '.json').then(r => { if (!r.ok) throw new Error('Beiblatt fehlt: ' + id); return r.json().then(j => /* Register: */ beiblatt<Sheet>(j, id)); })); return p; };
  /** Eine Detailstufe als Teile (Geometrie, Material, Lage im Modell) */
  /** halb: Relief und Glanz großer Stufen nur in halber Kantenlänge (Bautypen) */
  async function level(id: string, i: number, small: boolean, halb = false): Promise<Part[]> {
    const s = await sheet(id), L = s.stufen.find(l => l.i === i)!, k = small ? '_k' : '', stem = base + L.glb.replace('.glb', ''), kz = small || (halb && L.px > 1024) ? '_k' : '';
    const names = [...new Set(L.mats.map(n => s.mats[n]?.kachel).filter((x): x is string => !!x))];
    const [g, c, n, orm, ...kach] = await Promise.all([glb.loadAsync(base + L.glb), pic(`${stem}_c${k}.webp`, true), pic(`${stem}_n${kz}.webp`, false), s.orm ? pic(`${stem}_orm${kz}.webp`, false) : null,
      ...names.flatMap(t => [pic(`${kachelBase}${t}_c${k}.webp`, true, true), pic(`${kachelBase}${t}_n${k}.webp`, false, true).catch(() => null)])]);
    const parts: Part[] = []; g.scene.updateMatrixWorld(true);
    g.scene.traverse(o => { const me = o as Mesh; if (!me.isMesh) return; const mi = s.mats[me.name.replace(/_\d+$/, '')] ?? s.mats[me.name] ?? { breite: 1, rau: .8, nk: 0 }, j = mi.kachel ? names.indexOf(mi.kachel) : -1, kk = Number(me.userData.k) || 1;
      const kn = j < 0 ? null : kach[j * 2 + 1] as Texture | null; let knc: Texture | null = null; if (kn) { knc = kn.clone(); knc.channel = 1; knc.repeat.set(kk, kk); knc.needsUpdate = true; }
      const mat = material(mi, c!, n!, orm, j < 0 ? null : kach[j * 2] as Texture, knc, kk, !small, s.licht); onMaterial?.(mat);
      parts.push({ geo: me.geometry, mat, local: me.matrixWorld.clone(), lose: mi.lose }); });
    return parts;
  }
  /** Gibt die eigenen Bilder einer Stufe frei (die Kacheln teilen sich alle und bleiben). Nur rufen, wenn kein Teil der Stufe mehr lebt */
  async function frei(id: string, i: number) { const L = (await sheet(id)).stufen.find(l => l.i === i)!, stem = base + L.glb.replace('.glb', '') + '_'; for (const [url, p] of tex) if (url.startsWith(stem)) { tex.delete(url); void p.then(t => t.dispose(), () => {}); } }
  return { sheet, level, frei, dispose() { for (const p of tex.values()) void p.then(t => t.dispose(), () => {}); tex.clear(); sheets.clear(); } };
}
const freePart = (p: Part) => { p.geo.dispose(); (p.mat.userData.eigen as Texture | undefined)?.dispose(); p.mat.dispose(); };
/** Welche Stufe bei Abstand q (in Halbmessern)? Die gröbste ist immer erlaubt */
function pick(levels: number[], tris: number[], tier: Tier, q: number, d: number) {
  const ok = levels.filter((_, j) => tris[j] <= NAH[tier] || j === levels.length - 1), far = levels[levels.length - 1];
  return q < Q0[tier] && d < FEIN[tier] ? ok[0] : q < Q1[tier] ? (ok.find(i => i >= 1) ?? far) : far;
}

/** Rechnet enge Stellen eines Modells in die Welt um; q: Lage des Modells */
const engeWelt = (l: Enge[] | undefined, q: Matrix4): EngeWelt[] => (l ?? []).map(e => { const a = new Vector3(e.a[0], 0, -e.a[1]).applyMatrix4(q), b = new Vector3(e.b[0], e.hoch ?? 0, -e.b[1]).applyMatrix4(q), n = Math.hypot(e.b[0] - e.a[0], e.b[1] - e.a[1]) || 1, m = q.elements, dx = (e.b[1] - e.a[1]) / n * e.frei, dz = (e.b[0] - e.a[0]) / n * e.frei; return { ax: a.x, az: a.z, bx: b.x, bz: b.z, frei: Math.hypot(m[0] * dx + m[8] * dz, m[2] * dx + m[10] * dz), decke: e.hoch == null ? null : b.y }; });

export type Marks = ReturnType<typeof marks>;
/** Wahrzeichen. base: Ordner models/ (mit Schrägstrich am Ende). Erst ready abwarten, dann near/along fragen und load rufen; update jedes Bild. */
export function marks(o: Opts) {
  let tier = o.tier, dead = false; const group = new Group(); group.name = 'wahrzeichen';
  const root = o.base ?? weltdatei('models/'), L = lager(root + 'mark/', root + 'mark/kachel/', o.anisotropy ?? 4, o.onMaterial);
  type M = { e: MarkEntry; node: Group; x: number; z: number; seated: boolean; lv: Map<number, Group | 'wait' | 'fail'>; on: number; tris: number };
  let stand = 1;  // zählt hoch, wenn neues Gelände da ist: dann legen sich Sand und Steine neu
  const all = new Map<string, M>(); let index: MarkEntry[] = []; /* Natur2: Wasserfälle laufen mit den Wahrzeichen mit. spur: Punkte der Strecke aus along() */ const WF = faelle({ tier, fern: o.fern }); let spur: [number, number][] = []; group.add(WF.group);
  const ready: Promise<MarkEntry[]> = /* Kern: hakt das Netz, nach 2 s noch einmal; sonst stünde die ganze Strecke ohne Wahrzeichen */ holeJson<MarkEntry[]>(root + 'mark/index.json', [2000]).then(l => index = /* Register: */ brauchbar<MarkEntry>(l), e => { einmal('Verzeichnis der Wahrzeichen', e); return []; });
  const kLat = 110950, flat = (e: MarkEntry, lat: number, lon: number) => Math.hypot((e.lat - lat) * kLat, (e.lon - lon) * 111320 * Math.cos(lat * Math.PI / 180));
  /** Wahrzeichen, deren Rand höchstens radius Meter entfernt ist */
  const near = (lat: number, lon: number, radius: number) => index.filter(e => flat(e, lat, lon) - e.r <= radius);
  /** Wahrzeichen entlang einer Strecke aus [lat, lon]: alle, die von irgendeinem Punkt aus zu sehen sind (oder näher als radius) */
  const along = (pts: [number, number][], radius?: number) => (spur = pts, index).filter(e => { const lim = (radius ?? e.sicht) + e.r, step = Math.max(1, Math.floor(pts.length / 400)); for (let i = 0; i < pts.length; i += step) if (flat(e, pts[i][0], pts[i][1]) <= lim) return true; return false; });
  function want(m: M, i: number) {
    if (m.lv.has(i)) return; m.lv.set(i, 'wait');
    L.level(m.e.wie ?? m.e.id, i, KLEIN[tier]).then(parts => { if (dead || !all.has(m.e.id) || m.lv.get(i) !== 'wait') { parts.forEach(freePart); return; }
      const g = new Group(); g.userData.lagen = parts.filter(p => p.lose).map(lage); for (const p of parts) { const me = new Mesh(p.geo, p.mat); me.applyMatrix4(p.local); me.userData.lose = p.lose; me.receiveShadow = true; me.castShadow = !p.mat.transparent; g.add(me); } g.userData.parts = parts;
      const da = () => { if (dead || !all.has(m.e.id) || m.lv.get(i) !== 'wait') { parts.forEach(freePart); return; } g.visible = false; m.node.add(g); m.lv.set(i, g); }; o.bereit ? o.bereit(g, i).then(da, da) : da(); }).catch(x => { /* Register: */ m.lv.set(i, 'fail'); console.warn('Wahrzeichen ' + m.e.id + ', Stufe ' + i + ' ausgelassen:', x); });
  }
  /** Stellt Wahrzeichen auf. toLocal: von (lat, lon) nach [x, z] der Welt, wie worldgeo.toLocal */
  function load(entries: MarkEntry[], toLocal: (lat: number, lon: number) => [number, number]) { /* Natur2: */ WF.load(spur, toLocal);
    for (const e of entries) try /* Register: */ { if (all.has(e.id)) continue; const [x, z] = toLocal(e.lat, e.lon), node = new Group(); node.name = e.id; node.position.set(x, 0, z); node.rotation.y = -e.nord * Math.PI / 180; node.visible = false; group.add(node);
      const m: M = { e, node, x, z, seated: false, lv: new Map(), on: -1, tris: 0 }; all.set(e.id, m); want(m, e.stufen[e.stufen.length - 1]); } catch (x) { console.warn('Wahrzeichen ' + e.id + ' ausgelassen:', x); }
  }
  const drop = (m: M) => { for (const g of m.lv.values()) if (typeof g !== 'string') { (g.userData.parts as Part[]).forEach(freePart); m.node.remove(g); } m.lv.clear(); m.on = -1; };
  /** Jedes Bild: wählt die Detailstufe nach Abstand, lädt nach, setzt die Modelle auf den Boden. height(x, z): Geländehöhe oder null, solange dort noch nichts geladen ist */
  function update(camera: Camera, height?: (x: number, z: number) => number | null | undefined, /** Shibuya: Höhe genau auf den gezeichneten Dreiecken, für Teile, die dem Gelände folgen */ genau = height) {
    const c = camera.position; let frisch = true; /* Natur2: */ WF.update(camera, genau);
    for (const m of all.values()) try /* Register: */ {
      const e = m.e;
      if (!m.seated && e.hoehe != null) { m.node.position.y = e.hoehe; m.seated = true; }
      if (!m.seated && height) { let y = Infinity, okay = true; const s = e.r * .55; for (const [dx, dz] of [[0, 0], [s, 0], [-s, 0], [0, s], [0, -s]]) { const h = height(m.x + dx, m.z + dz); if (h == null) { okay = false; break; } y = Math.min(y, h); } if (okay) { m.node.position.y = y; m.seated = true; } }
      const d = Math.max(0, Math.hypot(c.x - m.x, c.y - m.node.position.y - e.h / 2, c.z - m.z) - e.r);
      if (d > e.sicht || (height && !m.seated)) { m.node.visible = false; continue; }
      if (o.fern) { const ab = o.fern.ab(), weit = d > ab * (m.node.parent === o.fern.group ? .92 : 1) && /* Kern: Auf einer nahen Kachel bleibt es in der nahen Bühne, sonst malt deren Boden darüber */ !o.fern.nah?.(m.x, m.z), heim = weit ? o.fern.group : group; if (m.node.parent !== heim) heim.add(m.node); }
      const hy = m.on >= 0 && m.on <= 1 ? .87 : 1, i = pick(e.stufen, e.dreiecke, tier, d / e.r * hy, d * hy); want(m, i);
      // zeigen, was da ist: die gewünschte Stufe, sonst die nächstgröbere geladene, sonst die nächstfeinere
      let show = -1; for (const j of [i, ...e.stufen.filter(j => j > i), ...e.stufen.filter(j => j < i).reverse()]) if (typeof m.lv.get(j) === 'object') { show = j; break; }
      m.node.visible = show >= 0; if (show !== m.on) { for (const [j, g] of m.lv) if (typeof g !== 'string') g.visible = j === show; m.on = show; m.tris = show < 0 ? 0 : e.dreiecke[e.stufen.indexOf(show)]; }
      // Sand und lose Steine auf das wirkliche Gelände legen: nur aus der Nähe, nach neuem Gelände noch einmal, je Bild höchstens ein Modell
      if (frisch && genau && show >= 0 && d < 700) { const g = m.lv.get(show) as Group, l = g.userData.lagen as Lage[]; if (l.length && g.userData.stand !== stand) { g.userData.stand = stand; frisch = false; const w = m.node.rotation.y; for (const q of l) lege(q, m.x, m.z, m.node.position.y, Math.cos(w), Math.sin(w), genau); } }
      // feinere Stufen wieder freigeben, wenn man weit weg ist
      if (d / e.r > Q1[tier] * 2) for (const [j, g] of m.lv) if (typeof g !== 'string' && j !== show && j < e.stufen[e.stufen.length - 1]) { (g.userData.parts as Part[]).forEach(freePart); m.node.remove(g); m.lv.delete(j); }
    } catch (x) { /* Register: dieses eine Wahrzeichen geht, das Bild läuft weiter */ console.warn('Wahrzeichen ' + m.e.id + ' ausgelassen:', x); m.node.removeFromParent(); all.delete(m.e.id); }
  }
  return {
    group, ready, near, along, load, update,
    /** Umrisse [[lon, lat], ...] der aufgestellten Wahrzeichen: dort soll der Kachelbau keine Häuser erzeugen */
    suppress: () => [...all.values()].map(m => m.e.grund).filter((g): g is [number, number][] => !!g),
    /** Brückendecks der aufgestellten Wahrzeichen, passend für worldbridge.DECKS */
    decks: () => [...all.values()].filter(m => m.e.deck).map(m => ({ lat: m.e.lat, lon: m.e.lon, r: m.e.deck!.r, deck: m.e.deck!.h, profil: m.e.deck!.profil, nord: m.e.nord })),
    /** Gruben und Senken, die das Gelände an aufgestellten Wahrzeichen bekommen sollte */
    pits: () => [...all.values()].map(m => m.e.mulde).filter((g): g is NonNullable<MarkEntry['mulde']> => !!g),
    /** Alles, was der Kachelbau über den Boden dieser Wahrzeichen wissen muss (Init.grund in world.worker.ts) */
    boden(): Baugrund { const e = [...all.values()].map(m => m.e), da = <T>(l: (T | undefined)[]) => l.filter((q): q is T => !!q); return { aus: [...da(e.map(q => q.grund)), ...da(e.map(q => q.weg)).flat(), /* Natur2: kein Wald im Wasserfall */ ...WF.ringe()], eben: da(e.map(q => q.eben)).flat().filter(q => Array.isArray(q?.ring) && q.ring.length > 2 && q.hoehe != null), loch: da(e.map(q => q.loch)), feld: da(e.map(q => q.feld)), eigen: da(e.map(q => q.eigen)).flat(), bahn: da(e.map(q => q.bahn)) }; },
    /** Enge Stellen der aufgestellten Wahrzeichen, für die Kamera: wo zwischen Wänden nur frei Meter je Seite bleiben */
    engen: (): EngeWelt[] => [...all.values()].flatMap(m => { if (!m.e.enge) return []; m.node.updateMatrix(); return engeWelt(m.e.enge, m.node.matrix); }),
    /** Darf hier ein Zielbogen oder Kilometertor stehen? Nein, wenn ein Wahrzeichen näher als 40 m ist oder in Laufrichtung (hx, hz) dahinter liegt: Das Tor stünde mitten im Bild. Solange nichts geladen ist: ja */
    freieSicht: (x: number, z: number, hx: number, hz: number) => { const l = Math.hypot(hx, hz) || 1; for (const m of all.values()) { const dx = m.node.position.x - x, dz = m.node.position.z - z, d = Math.hypot(dx, dz), vor = (dx * hx + dz * hz) / l; if (d - m.e.r < 40 || vor > 0 && d - m.e.r < 150 && vor / d > .9) return false; } return true; },
    /** Nach neuem Gelände noch einmal auf den Boden setzen */
    reseat() { stand++; /* Natur2: */ WF.reseat(); for (const m of all.values()) if (m.e.hoehe == null) m.seated = false; },
    remove(ids: string[]) { for (const id of ids) { const m = all.get(id); if (m) { drop(m); m.node.removeFromParent(); all.delete(id); } } },
    set(p: { tier?: Tier }) { /* Natur2: */ WF.set(p); if (p.tier != null && p.tier !== tier) { const small = KLEIN[tier] !== KLEIN[p.tier]; tier = p.tier; if (small) for (const m of all.values()) { drop(m); want(m, m.e.stufen[m.e.stufen.length - 1]); } } },
    /** Blickziele der aufgestellten Wahrzeichen (für die Kamera, die sich einem nahen Wahrzeichen zuwendet) */
    ziele: (): Blickziel[] => [/* Natur3: */ ...WF.ziele(), ...[...all.values()].map(m => { const [mx, my] = m.e.mitte ?? [0, 0], w = -m.e.nord * Math.PI / 180, c = Math.cos(w), q = Math.sin(w); return { id: m.e.id, name: m.e.name, x: m.node.position.x + mx * c - my * q, y: m.node.position.y, z: m.node.position.z - mx * q - my * c, h: m.e.h, r: m.e.r, front: m.e.front, weg: !!(m.e.bahn || m.e.deck) }; })],
    stats: () => { let shown = 0, tris = 0, wait = 0; for (const m of all.values()) { if (m.node.visible) { shown++; tris += m.tris; } for (const g of m.lv.values()) if (g === 'wait') wait++; } return { tier, marks: all.size, shown, tris, loading: wait }; },
    dispose() { dead = true; /* Natur2: */ WF.dispose(); for (const m of all.values()) { drop(m); m.node.removeFromParent(); } all.clear(); group.clear(); L.dispose(); },
  };
}

export type Types = ReturnType<typeof types>;
/** Bautypen: ein Modell je Typ, an vielen Stellen vervielfältigt. place() darf mehrmals gerufen werden (z. B. je Kachel); update jedes Bild. */
export function types(o: Opts) {
  let tier = o.tier, dead = false, stamp = 0, offen = 0, lauf = 0; const wann = new Map<string, number>(), group = new Group(); group.name = 'bautypen';
  const root = o.base ?? weltdatei('models/'), L = lager(root + 'typ/', root + 'mark/kachel/', o.anisotropy ?? 4, o.onMaterial);
  let index: TypEntry[] = []; const ready: Promise<TypEntry[]> = /* Kern: ein zweiter Versuch nach 2 s */ holeJson<TypEntry[]>(root + 'typ/index.json', [2000]).then(l => index = /* Register: */ brauchbareTypen<TypEntry>(l), e => { einmal('Verzeichnis der Bautypen', e); return []; });
  type Satz = { parts: Part[]; meshes: InstancedMesh[] };
  type Slot = { stufe: number; satz?: Satz; /** läuft gerade ein Laden: seine Nummer */ laedt?: number; fehlt?: boolean };
  type T = { e: TypEntry; sheet: Sheet; at: Matrix4[]; pos: Vector3[]; near: Slot; far: Slot; cap: number; dirty: boolean; key: string[]; /** Plätze auf unebenem Boden: ohne die losen Steine, die dort schweben würden */ kahl: Set<Matrix4> };
  const all = new Map<string, T>(), M = new Matrix4(), V = new Vector3(), Qn = new Quaternion(), S = new Vector3(), UP = new Vector3(0, 1, 0), last = new Vector3(1e9, 0, 0); let lastDreh = 9;
  const lim = (v: number, r?: [number, number]) => Math.max(r?.[0] ?? .6, Math.min(r?.[1] ?? 1.7, v));
  /** So weit sind Bautypen überhaupt zu sehen */
  const WEIT = [450, 700, 900, 1100];
  const build = (t: T, parts: Part[], shadow: boolean): Satz => ({ parts, meshes: parts.map(p => { const me = new InstancedMesh(p.geo, p.mat, t.cap); me.count = 0; me.frustumCulled = false; me.castShadow = shadow && !p.mat.transparent; me.receiveShadow = true; me.name = t.e.id; me.userData.lose = p.lose; /* Kern: Im Bild nur, was die Kamera sieht; im Schatten auch, was seinen Schatten ins Bild wirft (Auswahl in update) */ me.onBeforeShadow = () => { me.count = me.userData.schatten ?? me.count; }; me.onAfterShadow = () => { me.count = me.userData.bild ?? me.count; }; return me; }) });
  const free = (s?: Satz) => { if (!s) return; for (const me of s.meshes) { me.removeFromParent(); me.dispose(); } s.parts.forEach(freePart); };
  const saetze = (t: T) => [t.near.satz, t.far.satz].filter((s): s is Satz => !!s);
  /** Lädt eine Stufe eines Typs. Wird sie währenddessen abbestellt (drop), verfällt das Ergebnis samt Bildern */
  async function lade(t: T, slot: Slot) {
    const id = t.e.id, nr = slot.laedt = ++lauf, gilt = () => !dead && all.get(id) === t && slot.laedt === nr;
    /* verfallen: Bilder nur wegräumen, wenn nicht schon ein neuer Lauf dieselben bestellt hat */ const weg = () => { const jetzt = [t.near, t.far].find(q => q.stufe === slot.stufe); if (!jetzt || jetzt.laedt == null && !jetzt.satz) void L.frei(id, slot.stufe); };
    offen++;
    try {
      const parts = await L.level(id, slot.stufe, KLEIN[tier], true);
      if (!gilt()) { parts.forEach(freePart); weg(); return; }
      const satz = build(t, parts, slot === t.near);
      if (o.bereit) { const g = new Group(); g.add(...satz.meshes); await o.bereit(g, 1).catch(() => {}); if (!gilt()) { free(satz); weg(); return; } }
      free(slot.satz); slot.satz = satz; slot.laedt = undefined; group.add(...satz.meshes); t.dirty = true;
    } catch (x) { if (gilt()) { slot.laedt = undefined; slot.fehlt = true; } console.warn('Bautyp ' + id, x); } finally { offen--; }
  }
  /** Nimmt eine Stufe weg und gibt ihre Bilder frei. Lädt sie noch, räumt der Lauf selbst auf */
  function drop(t: T, slot: Slot) { const laedt = slot.laedt != null; slot.laedt = undefined; if (!slot.satz && !laedt) return; free(slot.satz); slot.satz = undefined; t.dirty = true; if (!laedt) void L.frei(t.e.id, slot.stufe); }
  /** Mehr Standorte als Plätze: neue Netze aus denselben Teilen */
  function weite(t: T) { for (const slot of [t.near, t.far]) { const alt = slot.satz; if (!alt) continue; for (const me of alt.meshes) { me.removeFromParent(); me.dispose(); } slot.satz = build(t, alt.parts, slot === t.near); group.add(...slot.satz.meshes); } }
  /** Stellt Bauten auf. key: Name der Gruppe (z. B. Kachel), um sie mit clear(key) wieder wegzunehmen */
  async function place(list: Place[], key = '') {
    const w = wann.get(key) ?? 0; await ready; const touched = new Set<T>();
    for (const p of list) { const e = index.find(x => x.id === p.typ); if (!e) continue; let t = all.get(p.typ);
      if (!t) { const sheet = await L.sheet(p.typ).catch(x => { /* Register: */ einmal('Bautyp ' + p.typ, x); return null; }); if (dead || (wann.get(key) ?? 0) !== w) return; if (!sheet) continue; t = all.get(p.typ) ?? { e, sheet, at: [], pos: [], near: { stufe: pick(e.stufen, e.dreiecke, tier, 0, 0) }, far: { stufe: e.stufen[e.stufen.length - 1] }, cap: 0, dirty: true, key: [], kahl: new Set() }; all.set(p.typ, t); }
      const s = t.sheet, b = s.b ?? s.masse.b, d = s.t ?? s.masse.t, h = s.h ?? s.masse.h; let sx = p.w ? lim(p.w / b, s.dehnbar?.b) : 0, sz = p.d ? lim(p.d / d, s.dehnbar?.t) : 0, sy = p.h ? lim(p.h / h, s.dehnbar?.h ?? (s.gleich ? s.dehnbar?.b : undefined)) : 0;
      if (s.gleich) sx = sy = sz = sx || sz || sy || 1; else { sx ||= sz || 1; sz ||= sx; sy ||= lim(Math.sqrt(sx * sz), s.dehnbar?.h); }
      const at = new Matrix4().compose(V.set(p.x, p.y, p.z), Qn.setFromAxisAngle(UP, p.yaw), S.set(sx, sy, sz)); if (p.hang) { const q = at.elements; for (const i of [0, 4, 8]) q[i + 1] += p.hang[0] * q[i] + p.hang[1] * q[i + 2]; }
      t.at.push(at); t.pos.push(new Vector3(p.x, p.y, p.z)); t.key.push(key); if (p.ohneLose) t.kahl.add(at); touched.add(t); }
    for (const t of touched) { t.dirty = true; if (t.at.length > t.cap) { t.cap = Math.max(8, t.at.length * 2); weite(t); } }
  }
  /** Jedes Bild: lädt und gibt frei, was die Abstände verlangen, und verteilt die Standorte auf feine und grobe Stufe (nur wenn sich die Kamera 4 m bewegt hat oder etwas neu ist) */
  function update(camera: Camera) {
    const c = camera.position, dreh = blickWinkel(), moved = last.distanceToSquared(c) > 16 || /* Kern: */ Math.abs(Math.sin((dreh - lastDreh) / 2)) > Math.sin(DREH * Math.PI / 360); if (!moved && ![...all.values()].some(t => t.dirty)) return; last.copy(c); lastDreh = dreh; stamp++;
    let grenze = Infinity; { const l: { d: number; n: number }[] = []; let s = 0; for (const t of all.values()) if (t.near.satz && t.far.satz) { const n = t.e.dreiecke[t.e.stufen.indexOf(t.near.stufe)] ?? 0, dn = t.e.r * Q0[tier] * 2 + 40; for (const p of t.pos) { const d = p.distanceTo(c); if (d < dn) { l.push({ d, n }); s += n; } } } if (s > TYPLAST[tier]) { l.sort((a, b) => a.d - b.d); let n = 0; for (const q of l) if ((n += q.n) > TYPLAST[tier]) { grenze = q.d; break; } } }
    /* Kern: Was ganz hinter geschlossenen Hallen steht, wird nicht gezeichnet (typsicht.ts; Peking: die Hälfte). ab: je Typ, ab welcher Nummer seine Plätze in der Liste stehen */ let zu: Uint8Array | null = null; const ab = new Map<T, number>(); { const l: Kasten[] = []; let fest = 0; for (const t of all.values()) { ab.set(t, l.length); const f = istFest(t.e.id), s = t.sheet, b = s.b ?? s.masse.b, tief = s.t ?? s.masse.t, h = s.h ?? s.masse.h; if (f) fest += t.at.length; for (const m of t.at) l.push({ m: m.elements, b, t: tief, h, fest: f }); } if (fest > 20) zu = verdeckt(l, c.x, c.y, c.z, 1500); }
    for (const t of all.values()) { t.dirty = false; const r = t.e.r, erst = ab.get(t)!, dn = r * Q0[tier] * 2 + 40, dmax = Math.max(WEIT[tier], t.e.h * 90), einzig = t.near.stufe === t.far.stufe;
      let dmin = Infinity; for (const p of t.pos) dmin = Math.min(dmin, p.distanceTo(c));
      const will = bedarf(dmin, dn, dmax, { nah: !!(t.near.satz || t.near.laedt), fern: !!(t.far.satz || t.far.laedt) });
      // hat ein Typ nur eine Stufe, ist sie die nahe und gilt bis zur Sichtgrenze
      for (const [slot, soll] of [[t.near, einzig ? will.fern : will.nah], [t.far, !einzig && will.fern]] as const) { if (!soll) drop(t, slot); else if (!slot.satz && slot.laedt == null && !slot.fehlt) void lade(t, slot); }
      const near = t.near.satz, far = t.far.satz, dg = Math.min(dn, grenze); for (const set of saetze(t)) for (const me of set.meshes) me.count = 0;
      /* Kern: drei Durchgänge, damit die Plätze nach Gebrauch sortiert liegen: im Bild und im Schatten, nur im Bild, nur im Schatten */ const art = t.at.map((m, i) => { const e = m.elements, k = Math.hypot(e[0], e[1], e[2]), k2 = Math.hypot(e[8], e[9], e[10]), R = r * Math.max(k, k2, 1) + 6 /* so weit läuft die Kamera bis zur nächsten Auswahl, mit Rand */, p = t.pos[i], b = !zu?.[erst + i] && imBild(p.x, p.z, R), s = Math.hypot(p.x - c.x, p.z - c.z) < R + 190 /* so weit reicht die Schattenkarte */ && schattenImBild(p.x, p.z, R, t.e.h * Math.hypot(e[4], e[5], e[6]) + 5); return b ? s ? 0 : 1 : s ? 2 : 3; });
      for (let gang = 0; gang < 3; gang++) { for (let i = 0; i < t.at.length; i++) { if (art[i] !== gang) continue; const d = t.pos[i].distanceTo(c), set: Satz | null | undefined = d < dg || !far && d < dn ? near ?? far : d < dmax ? (einzig ? near : far ?? near) : null; if (!set) continue; const kahl = t.kahl.has(t.at[i]);
        for (let j = 0; j < set.parts.length; j++) { if (kahl && set.parts[j].lose === 1) continue; const me = set.meshes[j]; me.setMatrixAt(me.count++, M.multiplyMatrices(t.at[i], set.parts[j].local)); } }
        for (const set of saetze(t)) for (const me of set.meshes) { const u = me.userData; if (!gang) u.schatten = me.count; else if (gang === 1) u.bild = me.count; else { if (me.count > u.bild) u.schatten = me.count; me.count = u.bild; } } }
      for (const set of saetze(t)) for (const me of set.meshes) me.instanceMatrix.needsUpdate = true; }
  }
  return {
    group, ready, place, update,
    /** Gibt es diesen Bautyp als Modell? (erst nach ready) */
    has: (typ: string) => index.some(e => e.id === typ),
    /** Enge Stellen (Brückentürme, Stadttore), wie bei den Wahrzeichen */
    engen: (): EngeWelt[] => [...all.values()].flatMap(t => t.e.enge ? t.at.flatMap(q => engeWelt(t.e.enge, q)) : []),
    /** Nimmt die Bauten einer Gruppe (oder alle) wieder weg */
    clear(key?: string) { if (key != null) wann.set(key, (wann.get(key) ?? 0) + 1); for (const t of all.values()) { if (key == null) { t.at = []; t.pos = []; t.key = []; t.kahl.clear(); } else for (let i = t.at.length - 1; i >= 0; i--) if (t.key[i] === key) { t.kahl.delete(t.at[i]); t.at.splice(i, 1); t.pos.splice(i, 1); t.key.splice(i, 1); } t.dirty = true; } },
    set(p: { tier?: Tier }) { if (p.tier != null && p.tier !== tier) { tier = p.tier; for (const t of all.values()) { drop(t, t.near); drop(t, t.far); t.near = { stufe: pick(t.e.stufen, t.e.dreiecke, tier, 0, 0) }; t.far = { stufe: t.far.stufe }; t.dirty = true; } } },
    /** Blickziele unter den aufgestellten Bautypen: alles, was mindestens min Meter hoch ist (Kirchen, Türme, Tore). Die Front der Typen ist die Modellseite -y, also der Eingang */
    ziele: (min = 15): Blickziel[] => { const l: Blickziel[] = []; for (const t of all.values()) t.at.forEach((m, i) => { const q = m.elements, h = t.e.h * Math.hypot(q[4], q[5], q[6]); if (h < min) return; l.push({ id: t.e.id, x: t.pos[i].x, y: t.pos[i].y, z: t.pos[i].z, h, r: t.e.r * Math.max(Math.hypot(q[0], q[2]), Math.hypot(q[8], q[10])), front: (Math.atan2(q[8], -q[10]) * 180 / Math.PI + 360) % 360 }); }); return l; },
    stats: () => { let n = 0, tris = 0; for (const t of all.values()) { n += t.at.length; for (const s of saetze(t)) s.meshes.forEach((me, j) => { tris += me.count * (s.parts[j].geo.index?.count ?? 0) / 3; }); } return { tier, types: all.size, loading: offen, placed: n, tris: Math.round(tris), stamp }; },
    dispose() { dead = true; for (const t of all.values()) { free(t.near.satz); free(t.far.satz); } all.clear(); group.clear(); L.dispose(); },
  };
}
