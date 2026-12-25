// Nachgebautes Bluetooth-Gerät für die Prüfungen im Browser: 'bike' oder ein Laufband
// 'run' gehorcht, 'run-nein' lehnt Start, Stopp und Tempo ab, 'run-stumm' gehorcht ohne zu antworten, 'run-ohne' hat keinen Steuerpunkt,
// 'run-fest': Tempo steuerbar, Neigung nicht
// 'run-15' meldet bis 15 %, lehnt aber alles über 12 ab. 'run-15-still' bestätigt es und tut nichts. 'run-traege' bestätigt die Neigung in den ersten 12 Sekunden nach dem Anlaufen, ohne sie zu fahren
// 'run-taub' bestätigt jeden dritten Tempobefehl nach oben, ohne ihn zu fahren
// 'run-platt' wie 'run-ohne', meldet auch keine Neigung
// 'run-timer' zählt vor dem Start selbst 3 Sekunden und überhört dabei Stopp und Pause
export const mock = kind => {
  const sent = window.__sent = []; let opened = 0;
  const belt = window.__belt = { v: 0, to: 0, inc: 0, deaf: 0, hill: false }; window.__hand = v => { belt.to = v; };
  const order = b => { if (b[0] === 7) setTimeout(() => { belt.to = 1; }, kind === 'run-timer' ? 3000 : 800); if (b[0] === 8) belt.to = 0; if (b[0] === 2) { const to = (b[1] | b[2] << 8) / 100; if (!(kind === 'run-taub' && to > belt.to && belt.hill && ++belt.deaf % 3 === 1)) belt.to = to; } if (b[0] === 3 && !(kind === 'run-15-still' && (b[1] | b[2] << 8) > 120) && !(kind === 'run-traege' && Date.now() - (belt.since ?? Date.now()) < 12000)) belt.inc = (b[1] | b[2] << 8) / 10; };
  const u = n => '0000' + n.toString(16).padStart(4, '0') + '-0000-1000-8000-00805f9b34fb';
  class C extends EventTarget { constructor(id) { super(); this.id = id; } async startNotifications() { return this; } push(b) { this.value = new DataView(Uint8Array.from(b).buffer); this.dispatchEvent(new Event('characteristicvaluechanged')); }
    async readValue() { if (this.id === u(0x2ad4)) return new DataView(Uint8Array.from([100, 0, 176, 4, 10, 0]).buffer); return new DataView(Uint8Array.from(this.id === u(0x2ad5) ? [0, 0, /^run-15/.test(kind) ? 150 : 120, 0, 5, 0] : [0, 0, 208, 7, 1, 0]).buffer); }
    async writeValueWithResponse(d) { const b = [...d]; b.at = Date.now(); sent.push(b); const no = kind === 'run-nein' && [2, 7, 8].includes(b[0]) || kind === 'run-15' && b[0] === 3 && (b[1] | b[2] << 8) > 120; if (!no) order(b); if (kind !== 'run-stumm') setTimeout(() => this.push([0x80, b[0], no ? 2 : 1]), 30); } }
  const chars = {}, svc = { getCharacteristic: async id => { if ((kind === 'run-ohne' || kind === 'run-platt') && id === u(0x2ad9) || kind === 'run-fest' && id === u(0x2ad5)) throw new DOMException('fehlt', 'NotFoundError'); return chars[id] ??= new C(id); } }, dev = new EventTarget();
  dev.name = kind === 'bike' ? 'KICKR TEST' : kind === 'run-timer' ? 'MRK-TEST' : 'BAND-TEST';
  dev.gatt = { connected: false, async connect() { if (++opened === 1) throw new DOMException('Connection attempt failed.', 'NetworkError'); this.connected = true; return this; }, disconnect() { if (!this.connected) return; this.connected = false; dev.dispatchEvent(new Event('gattserverdisconnected')); }, async getPrimaryService(s) { if (s !== u(0x1826)) throw new DOMException('kein Dienst', 'NotFoundError'); return svc; } };
  window.__drop = () => dev.gatt.disconnect();
  setInterval(() => { if (!dev.gatt.connected) return; if (kind === 'bike') chars[u(0x2ad2)]?.push([0x44, 0, 0, 0, 180, 0, 0x5e, 1]); else { const d = belt.to - belt.v; belt.v += Math.abs(d) > 100 ? d : Math.max(-.6, Math.min(.6, d)); belt.since = belt.v > .1 ? belt.since ?? Date.now() : undefined; const n = Math.round(belt.v * 100), i = Math.round(belt.inc * 10); chars[u(0x2acd)]?.push(kind === 'run-platt' || kind === 'run-fest' ? [0, 0, n & 255, n >> 8] : [8, 0, n & 255, n >> 8, i & 255, i >> 8, 0, 0]); } }, 400);
  Object.defineProperty(navigator, 'bluetooth', { value: { requestDevice: async () => dev }, configurable: true });
};
