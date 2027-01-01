// Shader der Wahrzeichen: Ein Flicken, der eine Variable nennt, die es in der installierten three-Fassung nicht gibt (iblIrradiance), übersetzt nirgends,
// und kein Wahrzeichen ist zu sehen. Hier wird der Shader genau wie in worldmark.ts gebaut, mit den Bausteinen von three aufgelöst, der Vorübersetzer
// durchlaufen und für jede Spielart geprüft, ob jeder Name an seiner Stelle bekannt ist. Kein echter Übersetzer: Typfehler findet das nicht.
import test from 'node:test'; import assert from 'node:assert/strict';
import { registerHooks } from 'node:module'; import { readFileSync } from 'node:fs';
import { ShaderChunk, ShaderLib, Texture, type MeshStandardMaterial } from 'three';
import { GITTERARTEN } from '../../src/welt/markpruefung.ts';

// worldmark.ts bindet wie im Bau ohne Endung ein
registerHooks({ resolve(wo, ctx, weiter) { try { return weiter(wo, ctx); } catch (e) { if (wo.startsWith('.')) return weiter(wo + '.ts', ctx); throw e; } } });
/* Für Gegenproben: eine veränderte Kopie statt der echten Datei */ const { material } = await import(process.env.MARK_MATERIAL ?? '../../src/welt/worldmark.ts') as typeof import('../../src/welt/worldmark.ts');

// ---------- Vorübersetzer ----------
type Makros = Map<string, string | null>;  // null: Makro mit Klammern
const einbinden = (s: string): string => s.replace(/^[ \t]*#include +<([\w.]+)>/gm, (_, n: string) => { const c = (ShaderChunk as Record<string, string>)[n]; assert.ok(c != null, 'Baustein fehlt: ' + n); return einbinden(c); });
const ausrollen = (w: string, m: Makros, tief = 0): string => tief > 20 ? w : w.replace(/\b[A-Za-z_]\w*\b/g, n => { const v = m.get(n); return v == null || v === n ? n : ausrollen(v, m, tief + 1); });
function wahr(b: string, m: Makros): boolean {
  const t = ausrollen(b.replace(/\bdefined\s*(\(\s*(\w+)\s*\)|(\w+))/g, (_, _a, x, y) => m.has(x ?? y) ? '1' : '0'), m).replace(/\b[A-Za-z_]\w*\b/g, '0');
  assert.match(t, /^[\d\s()&|!=<>+\-*/.]+$/, 'Bedingung nicht lesbar: ' + b);
  return !!new Function(`return (${t});`)();
}
function vorab(quelle: string, m: Makros): string {
  const aus: string[] = [], stapel: { an: boolean; war: boolean; aussen: boolean }[] = []; let an = true;
  for (const zeile of quelle.replace(/\\\n/g, ' ').replace(/\/\*[\s\S]*?\*\//g, ' ').replace(/\/\/.*$/gm, '').split('\n')) {
    const d = /^\s*#\s*(\w+)\s*(.*?)\s*$/.exec(zeile);
    if (!d) { if (an) aus.push(zeile); continue; }
    const [, was, rest] = d;
    if (was === 'ifdef' || was === 'ifndef' || was === 'if') { const w: boolean = an && (was === 'if' ? wahr(rest, m) : m.has(rest) === (was === 'ifdef')); stapel.push({ an: w, war: w, aussen: an }); an = w; }
    else if (was === 'elif') { const s = stapel.at(-1)!; an = s.an = s.aussen && !s.war && wahr(rest, m); s.war ||= an; }
    else if (was === 'else') { const s = stapel.at(-1)!; an = s.an = s.aussen && !s.war; s.war = true; }
    else if (was === 'endif') { const s = stapel.pop(); assert.ok(s, '#endif zu viel'); an = s.aussen; }
    else if (an && was === 'define') { const q = /^(\w+)(\()?\s*(.*)$/.exec(rest)!; m.set(q[1], q[2] ? null : q[3]); }
    else if (an && was === 'undef') m.delete(rest);
  }
  assert.equal(stapel.length, 0, '#endif fehlt');
  return aus.map(z => ausrollen(z, m)).join('\n');
}

// ---------- Namen ----------
const TYPEN = 'void float int uint bool vec2 vec3 vec4 ivec2 ivec3 ivec4 uvec2 uvec3 uvec4 bvec2 bvec3 bvec4 mat2 mat3 mat4 mat2x3 mat3x2 mat3x4 mat4x3 sampler2D samplerCube sampler3D sampler2DArray sampler2DShadow samplerCubeShadow sampler2DArrayShadow isampler2D usampler2D'.split(' ');
const WORTE = new Set((TYPEN.join(' ') + ' uniform varying attribute const in out inout flat smooth centroid layout location precision highp mediump lowp struct if else for while do return break continue discard switch case default true false invariant ' +
  'radians degrees sin cos tan asin acos atan sinh cosh tanh pow exp log exp2 log2 sqrt inversesqrt abs sign floor trunc round roundEven ceil fract mod modf min max clamp mix step smoothstep isnan isinf floatBitsToUint floatBitsToInt uintBitsToFloat intBitsToFloat packHalf2x16 unpackHalf2x16 ' +
  'length distance dot cross normalize faceforward reflect refract matrixCompMult outerProduct transpose determinant inverse lessThan lessThanEqual greaterThan greaterThanEqual equal notEqual any all not ' +
  'texture textureLod textureGrad textureSize texelFetch textureProj textureOffset texture2D textureCube texture2DGradEXT texture2DLodEXT dFdx dFdy fwidth gl_Position gl_FragCoord gl_FragColor gl_FrontFacing gl_PointSize gl_PointCoord gl_InstanceID gl_VertexID gl_FragDepth').split(' '));
/** Was der Quelltext benutzt, ohne es dort bekannt zu machen, und was doppelt bekannt gemacht wird */
function unbekannt(code: string, klammerMakros: string[] = []): string[] {
  const t = code.match(/[A-Za-z_]\w*|\d*\.?\d+(?:[eE][+-]?\d+)?[uUfF]?|0x[0-9a-fA-F]+u?|\S/g) ?? [], typen = new Set(TYPEN), bereiche: Set<string>[] = [new Set(klammerMakros)], schlecht = new Set<string>();
  const name = (x?: string) => !!x && /^[A-Za-z_]/.test(x), kennt = (x: string) => bereiche.some(b => b.has(x));
  let tiefe = 0, kopf: Set<string> | null = null, liste = -1;
  const mache = (x: string) => { const b = kopf ?? bereiche.at(-1)!; if (b.has(x) && b !== bereiche[0] && tiefe === 0) schlecht.add('doppelt: ' + x); b.add(x); };
  for (let i = 0; i < t.length; i++) {
    const x = t[i];
    if (x === '(' || x === '[') tiefe++;
    else if (x === ')' || x === ']') tiefe--;
    else if (x === '{') { bereiche.push(kopf ?? new Set()); kopf = null; liste = -1; }
    else if (x === '}') bereiche.pop();
    else if (x === ';') { liste = -1; if (tiefe === 0 && bereiche.length === 1) kopf = null; }
    else if (x === ',' && liste === tiefe && name(t[i + 1]) && !typen.has(t[i + 1]) && !WORTE.has(t[i + 1])) mache(t[++i]);
    else if (x === 'struct') { const n = t[++i]; typen.add(n); bereiche[0].add(n); let o = 0; do { i++; if (t[i] === '{') o++; if (t[i] === '}') o--; } while (o > 0); if (name(t[i + 1])) mache(t[++i]); }
    else if (name(x) && typen.has(x) && name(t[i + 1])) {
      const n = t[++i];
      if (t[i + 1] === '(' && bereiche.length === 1 && tiefe === 0) { bereiche[0].add(n); kopf = new Set(); }  // Funktion: ihre Werte gelten im Rumpf
      else { mache(n); liste = kopf ? -1 : tiefe; }
    } else if (name(x) && t[i - 1] !== '.' && !WORTE.has(x) && !kennt(x) && !kopf?.has(x)) schlecht.add(x);
  }
  return [...schlecht];
}

// ---------- Vorspann wie in three (WebGLProgram) ----------
const KOPF_V = 'uniform mat4 modelMatrix, modelViewMatrix, projectionMatrix, viewMatrix; uniform mat3 normalMatrix; uniform vec3 cameraPosition; uniform bool isOrthographic;\nattribute vec3 position, normal; attribute vec2 uv;\n#ifdef USE_UV1\nattribute vec2 uv1;\n#endif\n#ifdef USE_INSTANCING\nattribute mat4 instanceMatrix;\n#endif\n';
const KOPF_F = 'uniform mat4 viewMatrix; uniform vec3 cameraPosition; uniform bool isOrthographic;\n#include <colorspace_pars_fragment>\nvec4 linearToOutputTexel( vec4 value ) { return value; }\nfloat luminance( const in vec3 rgb ) { return rgb.r; }\n#ifdef TONE_MAPPING\n#include <tonemapping_pars_fragment>\nvec3 toneMapping( vec3 color ) { return color; }\n#endif\n';

type Stoff = Parameters<typeof material>[0];
function baue(m: Stoff, o: { map: boolean; kn: boolean; orm: boolean; fein: boolean; env: boolean; licht?: [number, number, number] }) {
  const bild = () => new Texture(), mat = material(m, bild(), bild(), o.orm ? bild() : null, o.map ? bild() : null, o.kn ? bild() : null, 1, o.fein, o.licht) as MeshStandardMaterial;
  const s = { uniforms: {} as Record<string, unknown>, defines: {}, vertexShader: ShaderLib.standard.vertexShader, fragmentShader: ShaderLib.standard.fragmentShader };
  mat.onBeforeCompile(s as never, null as never);
  const d: Record<string, unknown> = { ...mat.defines, USE_NORMALMAP: '', USE_NORMALMAP_TANGENTSPACE: '', NORMALMAP_UV: 'uv', USE_AOMAP: '', AOMAP_UV: 'uv', USE_UV1: '', USE_FOG: '', FOG_EXP2: '', USE_INSTANCING: '', TONE_MAPPING: '',
    USE_SHADOWMAP: '', SHADOWMAP_TYPE_PCF: '', NUM_DIR_LIGHTS: 1, NUM_DIR_LIGHT_SHADOWS: 1, NUM_HEMI_LIGHTS: 1, NUM_POINT_LIGHTS: 0, NUM_SPOT_LIGHTS: 0, NUM_RECT_AREA_LIGHTS: 0, NUM_POINT_LIGHT_SHADOWS: 0, NUM_SPOT_LIGHT_SHADOWS: 0, NUM_SPOT_LIGHT_MAPS: 0, NUM_SPOT_LIGHT_COORDS: 0, NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS: 0, NUM_LIGHT_PROBE_GRIDS: 0, NUM_CLIPPING_PLANES: 0, UNION_CLIPPING_PLANES: 0 };
  if (mat.map) Object.assign(d, { USE_MAP: '', MAP_UV: 'uv1' });
  if (mat.roughnessMap) Object.assign(d, { USE_ROUGHNESSMAP: '', ROUGHNESSMAP_UV: 'uv' });
  if (o.env) Object.assign(d, { USE_ENVMAP: '', ENVMAP_TYPE_PMREM: '', ENVMAP_MODE_REFLECTION: '', ENVMAP_BLENDING_NONE: '', CUBEUV_TEXEL_WIDTH: '0.001', CUBEUV_TEXEL_HEIGHT: '0.001', CUBEUV_MAX_MIP: '8.0', ENVMAP_MAX_LOD: '8.0' });
  if (mat.side === 2) d.DOUBLE_SIDED = '';
  if (!mat.transparent) d.OPAQUE = '';
  const makros = () => new Map<string, string | null>(Object.entries(d).map(([k, v]) => [k, String(v)]));
  const ueber = (q: string) => { const m = makros(), code = vorab(einbinden(q), m); return { code, klammer: [...m].filter(([, v]) => v === null).map(([k]) => k) }; };
  return { s, fragment: ueber(KOPF_F + s.fragmentShader), vertex: ueber(KOPF_V + s.vertexShader) };
}

const grund = { breite: 1, rau: .8, nk: 1, kachel: 'x', mittel: [.2, .2, .2] };
const SPIELARTEN: [string, Partial<Stoff>][] = [['schlicht', {}], ['einfarbig', { einfarbig: true }], ['bild', { bild: true }], ['reihen', { reihen: [0, .3, .6] }], ['streu', { streu: true }], ['steine', { steine: [[0, 0, 1, 1], [0, 0, 1, 1]] }],
  ['steine einfarbig', { steine: [[0, 0, 1, 1]], einfarbig: true }], ['saum', { saum: [0, 1] }], ['lose', { lose: 2 }], ['glas', { glas: .3 }], ['Fensterkachel', { kachel: 'shib_glas' }],
  ...GITTERARTEN.map(a => ['gitter ' + a, { gitter: [a, 1, .1, .1] }] as [string, Partial<Stoff>])];

test('Jede Spielart des Wahrzeichen-Materials: jeder Name im Shader ist bekannt, jeder eigene Wert wird übergeben', () => {
  const fehler = new Map<string, string>(); let n = 0;
  for (const [art, teil] of SPIELARTEN) for (const map of [true, false]) for (const env of [true, false]) for (const [kn, orm, fein] of [[true, true, true], [false, false, false], [true, false, false], [false, true, true]]) {
    const wie = `${art}, ${map ? 'mit' : 'ohne'} Kachel, ${env ? 'mit' : 'ohne'} Himmelsbild, kn ${kn}, orm ${orm}, fein ${fein}`;
    const { s, fragment: F, vertex: V } = baue({ ...grund, ...teil } as Stoff, { map, kn, orm, fein, env, licht: [2, 2, 2] }); n++;
    const fragment = F.code, vertex = V.code;
    for (const [wo, q] of [['Fragment', F], ['Vertex', V]] as const) for (const x of unbekannt(q.code, q.klammer)) if (!fehler.has(wo + ': ' + x)) fehler.set(wo + ': ' + x, wie);
    for (const [, u] of fragment.matchAll(/uniform \w+ (mark\w+)/g)) if (!(u in s.uniforms)) fehler.set('ohne Wert: ' + u, wie);
    for (const [, v] of fragment.matchAll(/varying \w+ (\w+)/g)) if (!new RegExp(`varying \\w+ ${v}\\b`).test(vertex)) fehler.set('kommt nicht vom Vertex-Shader: ' + v, wie);
    // replace() schweigt, wenn three eine Stelle umbenennt: die Flicken müssen wirklich drin sein
    assert.ok(s.fragmentShader.includes('uniform vec3 markInv') && s.fragmentShader.includes('markLicht;\n') && s.fragmentShader.includes('diffuseColor.rgb *= texture2D( aoMap'), 'Flicken greift nicht: ' + wie);
    if (map) assert.ok(/markBild|markBlock/.test(fragment), 'Kachel fehlt im Shader: ' + wie);
    assert.ok(/\*= markLicht;/.test(fragment), 'markLicht wirkt nicht: ' + wie);
    assert.equal(fragment.includes('MARK_'), false);
  }
  assert.ok(n > 200);
  assert.deepEqual([...fehler].map(([f, wie]) => `${f}  (${wie})`), []);
});

test('Die Prüfung findet, was der Übersetzer nicht kennt', () => {
  assert.deepEqual(unbekannt('uniform vec3 a; void main() { float x = 1.0, y = x; y += a.x; }'), []);
  assert.deepEqual(unbekannt('void f( in float p ) { p; } void main() { p; iblIrradiance *= 2.0; }'), ['p', 'iblIrradiance']);
  assert.deepEqual(unbekannt('void main() { { float q = 1.0; } q = 2.0; }'), ['q']);
});

test('Die Gitterarten der Registerprüfung sind die des Shaders', () => {
  const s = readFileSync('src/welt/worldmark.ts', 'utf8'), arten = [...new Set([...s.matchAll(/MARK_GITTER == (\d+)/g)].map(m => +m[1]))].sort((a, b) => a - b);
  assert.deepEqual(arten, GITTERARTEN);
});
