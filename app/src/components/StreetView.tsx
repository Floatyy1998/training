import { useEffect, useRef, useState } from 'react';
import { length, type Track } from '../lib/geo';
import { details, sharpTiles, type Info } from '../lib/street';
import { apart, headingAt, REACH, shotAt, type Shot } from '../lib/streetpick';
import type { Follow } from './MapView';

const VERT = 'attribute vec2 a;varying vec2 p;void main(){p=a;gl_Position=vec4(a,0.,1.);}';
/** Flache Bilder füllen den Ausschnitt, 360-Grad-Bilder werden in Laufrichtung entzerrt */
const FRAG = `precision highp float;varying vec2 p;uniform sampler2D t;uniform float pano,zoom,view,img,pan,mid,mixv;uniform vec3 fwd,side;uniform mat3 rot;
void main(){vec3 c;
if(pano>.5){float w=clamp(.62*view,.7,1.45)/zoom;vec3 r=rot*normalize(fwd+side*(p.x-mid)*w+vec3(0.,0.,p.y*w/view-.05));c=texture2D(t,vec2(fract(.5+atan(r.x,r.z)/6.2831853),.5+asin(clamp(r.y,-1.,1.))/3.1415927)).rgb;}
else{vec2 s=view>img?vec2(1.,img/view):vec2(view/img,1.);s/=zoom;vec2 room=(1.-s)*.5;c=texture2D(t,vec2(.5+.5*p.x*s.x+clamp(pan,-room.x,room.x),.5-.5*p.y*s.y-room.y*.45)).rgb;}
gl_FragColor=vec4(c,mixv);}`;
type Tex = { state: 'load' | 'ok' | 'bad'; tex?: WebGLTexture; ratio: number; info?: Info; used: number };
const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const MONTHS = new Intl.DateTimeFormat('de-DE', { month: 'long', year: 'numeric' });

/** Von Foto zu Foto entlang der Strecke. Zwischen zwei Bildern fährt die Kamera ein Stück ins Bild hinein */
export default function StreetView({ track, shots, follow, inset = 0, shown, onReady, onFail }: { track: Track; shots: Shot[]; follow: Follow; inset?: number; shown: boolean; onReady: (on: boolean) => void; onFail: () => void }) {
  const cv = useRef<HTMLCanvasElement>(null), [credit, setCredit] = useState<Info | null>(null);
  const now = useRef({ track, shots, inset, follow: { ...follow, t: 0 }, onReady, onFail }), s = now.current;
  s.track = track; s.shots = shots; s.inset = inset; s.follow = { ...follow, t: performance.now() }; s.onReady = onReady; s.onFail = onFail;
  useEffect(() => {
    const c = cv.current!, gl = c.getContext('webgl', { antialias: false, alpha: false, powerPreference: 'high-performance' }); if (!gl) { s.onFail(); return; }
    const prog = gl.createProgram()!; for (const [k, src] of [[gl.VERTEX_SHADER, VERT], [gl.FRAGMENT_SHADER, FRAG]] as const) { const h = gl.createShader(k)!; gl.shaderSource(h, src); gl.compileShader(h); gl.attachShader(prog, h); }
    gl.linkProgram(prog); if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) { s.onFail(); return; }
    gl.useProgram(prog); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.bindAttribLocation(prog, 0, 'a'); const loc = gl.getAttribLocation(prog, 'a'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    const U = Object.fromEntries(['pano', 'zoom', 'view', 'img', 'pan', 'mid', 'mixv', 'fwd', 'side', 'rot'].map(n => [n, gl.getUniformLocation(prog, n)])), still = calm();
    const infos = new Map<string, Info>(), asked = new Set<string>(), texs = new Map<string, Tex>(); let live = true, face = NaN, raf = 0, last = performance.now(), pos = -1, vel = 0, cur = -1, old = -1, turned = 0, loads = 0, lag = .5, fails = 0, ready = false, checked = 0;
    const heading = (d: number) => headingAt(s.track, d);
    const drop = (id: string) => { const x = texs.get(id); if (x?.tex) gl.deleteTexture(x.tex); texs.delete(id); };
    const ask = async (from: number) => {
      const ids = s.shots.slice(from, from + 40).map(x => x.id).filter(x => !asked.has(x)); if (!ids.length) return; ids.forEach(x => asked.add(x));
      try { for (const x of await details(ids)) infos.set(x.id, x); for (const x of ids) if (!infos.has(x)) texs.set(x, { state: 'bad', ratio: 1, used: Infinity }); fails = 0; }
      catch { setTimeout(() => ids.forEach(x => asked.delete(x)), 3000); if (++fails > 4 && live) s.onFail(); }
    };
    const fetchTex = async (i: number) => {
      const shot = s.shots[i], info = infos.get(shot.id); if (!info || texs.has(shot.id)) return;
      // Bilder, die laut Berechnung doch zur Seite zeigen, überspringen
      if (!info.pano && apart(info.dir, heading(shot.d)) > 60) { texs.set(shot.id, { state: 'bad', ratio: 1, used: Infinity }); return; }
      const x: Tex = { state: 'load', ratio: 1, info, used: performance.now() }; texs.set(shot.id, x); loads++;
      try {
        const image = async (u: string) => { const r = await fetch(u, { signal: AbortSignal.timeout(20000) }); if (!r.ok) throw new Error(String(r.status)); return createImageBitmap(await r.blob()); };
        // Rundum-Bilder am großen Bildschirm scharf aus Kacheln, solange das Tempo dafür Zeit lässt
        const sharp = info.pano && c.clientWidth > 900 && vel < 4 && lag < 3 ? await sharpTiles(info) : null, parts = sharp ? await Promise.all(sharp.tiles.map(q => image(q.url))) : [await image(info.pano || c.width > 1100 ? info.big : info.small)];
        if (!live) { parts.forEach(b => b.close()); return; }
        x.tex = gl.createTexture()!; gl.bindTexture(gl.TEXTURE_2D, x.tex); const b = parts[0], size = sharp ?? b;
        if (sharp) { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, sharp.width, sharp.height, 0, gl.RGB, gl.UNSIGNED_BYTE, null); parts.forEach((q, k) => { const o = sharp.tiles[k]; if (o.x * 1024 + q.width <= sharp.width && o.y * 1024 + q.height <= sharp.height) gl.texSubImage2D(gl.TEXTURE_2D, 0, o.x * 1024, o.y * 1024, gl.RGB, gl.UNSIGNED_BYTE, q); }); }
        else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, b);
        for (const [k, v] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]] as const) gl.texParameteri(gl.TEXTURE_2D, k, v);
        x.ratio = size.width / size.height; parts.forEach(q => q.close()); x.state = 'ok'; lag += ((performance.now() - x.used) / 1000 - lag) * .3; x.used = performance.now();
      } catch { x.state = 'bad'; x.used = performance.now(); infos.delete(shot.id); asked.delete(shot.id); }
      finally { loads--; }
    };
    const state = (i: number) => texs.get(s.shots[i]?.id)?.state;
    /** Nächstes Bild: bei hohem Tempo größere Schritte, damit jedes gut eine halbe Sekunde steht */
    const after = (i: number) => { const need = s.shots[i].d + vel * .7; let j = i + 1; while (j < s.shots.length && (s.shots[j].d < need || state(j) === 'bad')) j++; return j < s.shots.length ? j : -1; };
    const draw = (i: number, mix: number) => {
      const shot = s.shots[i], x = texs.get(shot.id)!, gone = Math.max(-12, Math.min(22, pos - shot.d)), side = ((face - x.info!.dir) % 360 + 540) % 360 - 180; x.used = performance.now();
      gl.bindTexture(gl.TEXTURE_2D, x.tex!); gl.uniform1f(U.pano, x.info!.pano ? 1 : 0); const h = face * Math.PI / 180; gl.uniform3f(U.fwd, Math.sin(h), Math.cos(h), 0); gl.uniform3f(U.side, Math.cos(h), -Math.sin(h), 0); gl.uniformMatrix3fv(U.rot, false, x.info!.rot); gl.uniform1f(U.zoom, still ? 1 : Math.max(1, Math.min(1.35, 1.04 * 75 / (75 - gone)))); gl.uniform1f(U.view, c.width / c.height); gl.uniform1f(U.img, x.ratio);
      gl.uniform1f(U.pan, Math.max(-.3, Math.min(.3, side / 75))); gl.uniform1f(U.mid, s.inset / c.clientWidth); gl.uniform1f(U.mixv, mix); gl.drawArrays(gl.TRIANGLES, 0, 3);
    };
    const frame = (t: number) => {
      raf = requestAnimationFrame(frame); const dt = Math.min(.1, (t - last) / 1000); last = t; if (gl.isContextLost()) { s.onFail(); return; }
      const f = s.follow, est = Math.min(length(s.track), f.d + f.v * Math.min(1.5, (t - f.t) / 1000)); vel += (f.v - vel) * (1 - Math.exp(-dt * 2)); pos = pos < 0 || Math.abs(est - pos) > 200 ? est : pos + (est - pos) * (1 - Math.exp(-dt * 5));
      if (t - checked > 120) {
        checked = t; let i = shotAt(s.shots, pos); while (i > 0 && state(i) === 'bad' && pos - s.shots[i - 1].d <= REACH) i--;
        const start = i >= 0 ? i : s.shots.findIndex(x => x.d > pos);
        if (start >= 0) {
          ask(start); if (s.shots[start + 25] && !asked.has(s.shots[start + 25].id)) ask(start + 25);
          // Dauert das Laden, gleich die Bilder holen, bei denen man dann sein wird
          const lead = vel * Math.min(10, lag), first = lead > 12 ? s.shots.findIndex(x => x.d >= pos + lead) : start, want = first < 0 ? [] : [first]; for (let k = 0, j = first; j >= 0 && k < 4; k++) { j = after(j); if (j < 0) break; want.push(j); }
          for (const j of want) if (loads < 3) fetchTex(j);
          const keep = new Set([...want, cur, old].map(j => s.shots[j]?.id)); for (const [id, x] of texs) if (!keep.has(id) && (x.state === 'ok' && t - x.used > 12000 || x.state === 'bad' && t - x.used > 15000)) drop(id);
          // Ist das passende Bild noch unterwegs, das letzte geladene davor nehmen
          if (i >= 0 && state(i) !== 'ok') { let j = i; while (j > 0 && state(j) !== 'ok' && pos - s.shots[j - 1].d <= REACH) j--; if (state(j) === 'ok' && (cur < 0 || j > cur)) i = j; }
          // Weiterschalten, sobald man an der Stelle ist und das Bild da ist
          if (i >= 0 && i !== cur && state(i) === 'ok' && (cur < 0 || t - turned > 500) && (cur < 0 || i < cur || s.shots[i].d >= s.shots[cur].d + vel * .7)) { old = cur >= 0 && state(cur) === 'ok' && Math.abs(s.shots[i].d - s.shots[cur].d) < 80 ? cur : -1; cur = i; turned = t; setCredit(texs.get(s.shots[i].id)!.info!); }
        }
        const good = cur >= 0 && state(cur) === 'ok' && Math.abs(pos - s.shots[cur].d) <= REACH + 20; if (good !== ready) { ready = good; s.onReady(good); }
      }
      const to = heading(pos); face = Number.isNaN(face) || Math.abs(est - pos) > 100 ? to : face + (((to - face) % 360 + 540) % 360 - 180) * (1 - Math.exp(-dt * (vel > 4 ? 4 : 1.8)));
      if (cur < 0 || state(cur) !== 'ok') return;
      const r = Math.min(2, devicePixelRatio || 1) * (c.clientWidth > 2600 ? .75 : 1), w = Math.round(c.clientWidth * r), h = Math.round(c.clientHeight * r); if (!w || !h) return; if (c.width !== w || c.height !== h) { c.width = w; c.height = h; } gl.viewport(0, 0, w, h);
      const m = Math.min(1, (t - turned) / (still ? 1 : vel > 4 ? 300 : 650)); if (m >= 1) old = -1; if (old >= 0 && state(old) === 'ok') { draw(old, 1); draw(cur, m * m * (3 - 2 * m)); } else draw(cur, 1);
    };
    raf = requestAnimationFrame(frame);
    return () => { live = false; cancelAnimationFrame(raf); for (const id of [...texs.keys()]) drop(id); gl.getExtension('WEBGL_lose_context')?.loseContext(); };
  }, [shots]);
  return <div className={'street' + (shown ? ' on' : '')}><canvas ref={cv} aria-label="Straßenbild an deiner Position" role="img" />
    {credit && shown && <a className="credit" href={`https://www.mapillary.com/app/?pKey=${credit.id}`} target="_blank" rel="noreferrer">Foto: {credit.by || 'Mapillary'}, {MONTHS.format(credit.at)}, Mapillary, CC BY-SA</a>}</div>;
}
