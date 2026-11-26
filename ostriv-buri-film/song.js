// THE SONG — «Острів Бурі». node song.js  (STEMS=1 for stems, LUFS=-14 to master)
const path = require('path');
const { SR, Bus, reverb, pingpong } = require('./engine/audio/dsp');
const I = require('./engine/audio/instruments');
const MIX = require('./engine/audio/mix');
const sc = require('./score');
const { T, BEAT, DURATION, m, ev, clock } = sc;

const N = Math.ceil(DURATION * SR);
const bus = () => new Bus(N);
const drums = bus(), bass = bus(), pad = bus(), keys = bus(), lead = bus(), fx = bus(), verb = bus(), dly = bus();

const K = I.kick(), K2 = I.kick({ punch: 1.3, tail: 0.5, seed: 4 }), SN = I.snare(), CL = I.clap(), HC = [I.hat(false, 11), I.hat(false, 12)], HO = I.hat(true, 14), CR = I.crash(18);
const kicks = [];

// ---------- comic groove: bars 2-14 (bouncy), dance 22-24 (full) ----------
const groove = (b0, b1, full) => clock.eachStep(b0, b1, 16, (t, b, s) => {
  if (s % 8 === 0 || (full && s % 4 === 0) || (!full && s === 10)) { drums.addMono(K, t, 0.85); kicks.push(t); }
  if (s % 8 === 4) { drums.addMono(CL, t, 0.55); verb.addMono(CL, t, 0.25); }
  if (s % 2 === 0) drums.addMono(HC[(s / 2) % 2], t, s % 4 === 2 ? 0.2 : 0.1, -0.3);
  if (full && s % 4 === 2) drums.addMono(HO, t, 0.12, 0.3);
});
groove(2, 6, false); groove(6, 14, false);
groove(22, 24, true);

// ---------- storm: bars 14-19 heavy toms + timpani, face-off 19-22 heartbeat ----------
clock.eachStep(14, 19, 8, (t, b, s) => {
  if (s === 0 || s === 3 || s === 6) { drums.addMono(K2, t, 0.8); kicks.push(t); }
  if (s === 4) drums.addMono(SN, t, 0.4);
  if (s % 2 === 1) drums.addMono(HC[s % 2], t, 0.08, 0.2);
  if (s === 0) drums.addMono(I.timpani(m(b >= 17 ? 'E2' : 'A1')), t, 0.5);
  if (b >= 17 && (s === 2 || s === 7)) drums.addMono(I.tom(90 + s * 6, 0.25), t, 0.45);
});
for (let b = 19; b < 22; b++) for (const k of [0, 0.35]) fx.addMono(I.heartbeat ? I.heartbeat() : I.thud(60, 0.1), T(b, k), 0.5);

// ---------- bass ----------
const bassLine = (b0, b1, style) => clock.eachStep(b0, b1, 8, (t) => {
  const c = sc.chordAt(t); if (!c) return;
  const s = Math.round((clock.beatPos(t) % 4) * 2);
  const R = c.bass + 12;
  if (style === 'bounce' && (s === 0 || s === 3 || s === 4 || s === 6)) bass.addMono(I.bass(s === 4 ? R + 7 : R, BEAT * 0.4, { bright: 0.5 }), t, 0.55);
  if (style === 'drive' && s % 1 === 0) bass.addMono(I.bass(R, BEAT * 0.45, { sub: 0.9, bright: 0.25 }), t, 0.5);
  if (style === 'dance') bass.addMono(I.bass(s % 2 ? R + 12 : R, BEAT * 0.4, { sub: 0.7 }), t, 0.55);
});
bassLine(2, 14, 'bounce'); bassLine(14, 19, 'drive'); bassLine(22, 24, 'dance');
for (let b = 19; b < 22; b++) bass.addMono(I.bass(sc.chordAt(T(b)).bass, 3.6, { sub: 1, bright: 0.1 }), T(b), 0.45);

// ---------- pads ----------
for (const c of sc.chords) {
  if (c.t0 >= ev.black && c.t0 < ev.wake) continue;
  const storm = c.t0 >= ev.stormIn && c.t0 < ev.burst;
  const t1 = Math.min(c.t1, c.t0 < ev.black && c.t1 > ev.black ? ev.black : c.t1);
  const opts = storm ? { cutoff: 700, attack: 0.3, release: 0.8, detune: 0.3 } : c.t0 < T(2) || c.t0 >= ev.wake ? { cutoff: 1400, attack: 0.6, release: 1.4 } : { cutoff: 2200, attack: 0.04, release: 0.3 };
  for (const n of c.notes) { const { L, R } = I.padNote(n - (storm ? 12 : 0), t1 - c.t0, opts); pad.addStereo(L, R, c.t0, storm ? 0.11 : 0.07); }
}
for (const n of sc.strings) { const s = I.strings(n.midi, n.dur * 0.95, { attack: 0.4, release: 0.6 }); pad.addStereo(s.L, s.R, n.t, 0.22); verb.addStereo(s.L, s.R, n.t, 0.1); }

// ---------- keys / lead ----------
for (const n of [...sc.lullaby, ...sc.morningBox]) { const b = I.musicBox(n.midi); keys.addMono(b, n.t, 0.22); verb.addMono(b, n.t, 0.2); dly.addMono(b, n.t, 0.08); }
for (const n of sc.hook) { const x = I.marimba(n.midi, { thock: 0.2 }); lead.addMono(x, n.t, 0.42, 0.15); verb.addMono(x, n.t, 0.12); }
for (const n of sc.danceBrass) {
  const a = I.brassNote(n.midi, n.dur * 0.9), b = I.brassNote(n.midi - 12, n.dur * 0.9, { bright: 0.8, seed: 9 });
  lead.addStereo(a.L, a.R, n.t, 0.32); lead.addStereo(b.L, b.R, n.t, 0.16); verb.addStereo(a.L, a.R, n.t, 0.1);
}
// crab steps play pizzicato notes; the dance steps add a woodblock
sc.crabSteps.forEach((t, i) => { const p = I.pizz(m(['C4', 'E4', 'G4', 'E4'][i % 4])); keys.addMono(p, t, 0.5, i % 2 ? 0.4 : -0.4); });
sc.danceSteps.forEach((t, i) => fx.addMono(I.woodTick(i % 2 ? 1.2 : 0.9), t, 0.3, i % 2 ? 0.4 : -0.4));

// ---------- fx ----------
const thunder = (t, g, seed) => { fx.addMono(I.subBoom(2.4, 70, 28), t, g); fx.addMono(I.noiseSweep(2.2, 1800, 120, { q: 0.6, pink: true, shape: (x) => Math.exp(-x * 3) }), t, g * 0.9); verb.addMono(I.thud(55, 0.3), t, g * 0.4); };
thunder(ev.thunderFar, 0.25);
fx.addMono(I.paperFwip(1.0, 3), T(2) - 0.05, 0.3); // eyes open
fx.addMono(I.noiseSweep(0.45, 600, 5000, { q: 1.2, pink: true }), T(4) - 0.25, 0.35); // whip
fx.addMono(I.tvClick(), T(4, 0), 0.4);
fx.addMono(I.ting ? I.ting(m('E6')) : I.pop(1.4), T(4, 0.5), 0.25);
fx.addMono(I.bwomp(), T(5, 0), 0.45); // "Піжама. Звичайний."
fx.addMono(I.woodTick(0.6), ev.hatch, 0.5);
fx.addMono(I.noiseSweep(2, 3000, 300, { q: 1, pink: true }), ev.hatch, 0.35); // falling wind
fx.addMono(I.pop(0.7), ev.pillowPop, 0.5); fx.addMono(I.boing(), ev.pillowPop + 0.02, 0.25);
fx.addMono(I.thud(70, 0.12), ev.land, 0.8); fx.addMono(I.subBoom(0.8), ev.land, 0.4); drums.addMono(CR, ev.land, 0.2);
fx.addMono(I.woodTick(1.6), ev.crack, 0.5);
fx.addMono(I.pop(1.1), ev.poof, 0.7); fx.addMono(I.noiseSweep(0.3, 4000, 800, { q: 0.8, pink: true }), ev.poof, 0.3);
fx.addMono(I.pop(1.6), ev.bite, 0.4);
fx.addMono(I.pop(0.5), ev.bubble, 0.6); fx.addMono(I.boing(), ev.bubble, 0.3);
fx.addMono(I.noiseSweep(0.4, 600, 5000, { q: 1.2, pink: true }), T(12) - 0.25, 0.3);
fx.addMono(I.thwack(), ev.clawOut, 0.4);
thunder(ev.stormIn, 0.7); drums.addMono(CR, ev.stormIn, 0.3);
fx.addMono(I.noiseSweep(1.0, 200, 3000, { q: 0.7, pink: true }), ev.stormIn - 0.5, 0.25);
thunder(ev.bolt1, 0.55); thunder(ev.bolt2, 0.55); for (const b of [ev.bolt1, ev.bolt2]) { fx.addMono(I.thwack(), b, 0.7); fx.addMono(I.tvClick(), b, 0.6); }
thunder(ev.hit, 0.8); drums.addMono(CR, ev.hit, 0.3);
fx.addMono(I.thud(90, 0.1), ev.box2, 0.5); fx.addMono(I.thud(100, 0.1), ev.box3, 0.5);
fx.addMono(I.thwack(), ev.split, 0.5); fx.addMono(I.pop(0.8), ev.split, 0.7); fx.addMono(I.tvClick(), ev.split, 0.5); fx.addMono(I.noiseSweep(0.5, 6000, 500, { q: 1, pink: true }), ev.split, 0.3);
fx.addMono(I.bell ? I.bell(880, 1.2, 2, 1.4) : I.pop(2), ev.reveal, 0.25);
drums.addMono(CR, ev.burst, 0.45); fx.addMono(I.subBoom(1.6), ev.burst, 0.6); kicks.push(ev.burst);
fx.addMono(I.chipNoise('snare', 3), ev.glitch, 0.6); fx.addMono(I.tvClick(), ev.glitch, 0.5);
for (let i = 0; i < 6; i++) fx.addMono(I.pulse(m('C3') + (i % 3) * 7, 0.06, { duty: 0.25 }), ev.glitch + 0.08 + i * 0.07, 0.25);
thunder(T(24, 2), 0.6);
fx.addMono(I.chipNoise('snare', 5), ev.banner, 0.5); fx.addMono(I.pulse(m('E5'), 0.25, { duty: 0.5 }), ev.banner, 0.3);
fx.addMono(I.paperFwip(1.1, 7), ev.wake - 0.04, 0.35);
fx.addMono(I.thud(110, 0.08), ev.door, 0.6); fx.addMono(I.pop(1.0), ev.door, 0.6);
for (const t of ev.buzz) { fx.addMono(I.pulse(m('A1'), 0.32, { duty: 0.5 }), t, 0.35); fx.addMono(I.pulse(m('A2'), 0.32, { duty: 0.3 }), t, 0.15); }
fx.addMono(I.thud(60, 0.15), ev.end, 0.7); fx.addMono(I.tvClick(), ev.end, 0.6);

// ---------- mix ----------
MIX.sidechain([pad, bass], kicks.filter((t) => t >= T(14)), { depth: 0.45 });
const stems = { drums, bass, pad, keys, lead, fx, verb: reverb(verb, { room: 0.82, damp: 0.35 }), dly: pingpong(dly, BEAT * 0.75, 0.35, 3500) };
const GAIN = { drums: 0.42, bass: 0.7, pad: 2.2, keys: 0.95, lead: 1.1, fx: 0.9, verb: 1, dly: 1 };
const out = path.join(__dirname, 'out');
const mix = MIX.mixdown(stems, GAIN, { stemDir: process.env.STEMS ? out : null });
MIX.highpass(mix, 22);
MIX.gate(mix, ev.black, ev.wake - 0.06); // the storm closes: total silence
MIX.gate(mix, ev.end + 0.35, DURATION);
const M = MIX.master(mix, parseFloat(process.env.DRIVE || '0.8'), undefined, { lufs: process.env.LUFS ? parseFloat(process.env.LUFS) : -14 });
MIX.writeWav(path.join(out, 'music.wav'), mix);
console.log(`wrote out/music.wav (${DURATION.toFixed(2)}s${M.lufs !== undefined ? `, ${M.lufs.toFixed(1)} LUFS` : ''})`);
