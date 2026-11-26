// THE FILM — «Острів Бурі». Every frame is a pure function of t.
(function () {
  const U = globalThis.U, S = globalThis.SCORE, Studio = globalThis.Studio, R = globalThis.R, Subs = globalThis.Subs, G = globalThis.G;
  const { T, ev, clock, SCENES } = S;
  const { clamp, lerp, ease } = U;
  const W = G.W, H = G.H;
  const OUT = '#1d1b2e';
  const seg = (t, a, b) => clamp((t - a) / (b - a));
  const pulse = (t, t0, k = 8) => (t >= t0 ? Math.exp(-(t - t0) * k) : 0);
  const pop = (t, t0, d = 0.3) => (t < t0 ? 0 : ease.outBack(clamp((t - t0) / d), 2.2));
  const walk = (ph, a = 0.45) => ({ legs: [Math.sin(ph) * a, -Math.sin(ph) * a], arms: [-Math.sin(ph) * 0.35, Math.sin(ph) * 0.35], bob: -Math.abs(Math.cos(ph)) * 3 });
  const blinkAt = (t, seed) => { const p = (t + seed * 1.37) % 3.3; return p < 0.12 ? 1 : 0; };
  const lastStep = (t, steps) => { let k = -1; for (let i = 0; i < steps.length; i++) if (steps[i] <= t) k = i; return k; };
  const grad = (ctx, y0, y1, stops) => { const g = ctx.createLinearGradient(0, y0, 0, y1); stops.forEach((c, i) => g.addColorStop(i / (stops.length - 1), c)); return g; };
  const SKY = ['#ff7d5c', '#ffb877', '#ffe9c2'], DAY = ['#7fd0ff', '#d4f1ff', '#fff3d1'], STORMSKY = ['#2a2160', '#8a4f9a', '#ffa36b'], NIGHT = ['#151840', '#3a407f'];
  const bg = (ctx, stops) => { ctx.fillStyle = grad(ctx, 0, 320, stops); ctx.fillRect(-20, -20, 220, 360); };
  const grass = (ctx, y) => { ctx.fillStyle = grad(ctx, y, 320, ['#7ddc96', '#2f8e57']); ctx.fillRect(-20, y, 220, 360 - y); ctx.lineWidth = 3; ctx.strokeStyle = OUT; ctx.beginPath(); ctx.moveTo(-20, y); ctx.lineTo(200, y); ctx.stroke(); };
  const sand = (ctx, y, h) => { ctx.fillStyle = grad(ctx, y, y + h, ['#ffe6a6', '#eab562']); ctx.fillRect(-20, y, 220, h); ctx.lineWidth = 3; ctx.strokeStyle = OUT; ctx.strokeRect(-20, y, 220, h); };
  const shade = (ctx, x, y, rx) => { R.ell(ctx, x, y, rx, rx * 0.15); ctx.fillStyle = 'rgba(29,27,46,0.2)'; ctx.fill(); };
  const flashFill = (ctx, a, c = '255,255,255') => { if (a > 0.01) { ctx.fillStyle = `rgba(${c},${a})`; ctx.fillRect(-20, -20, 220, 360); } };
  const rain = (ctx, t, n = 40, a = 0.5) => { ctx.strokeStyle = `rgba(200,210,255,${a})`; ctx.lineWidth = 1.5; ctx.beginPath(); for (let i = 0; i < n; i++) { const x = (U.hash(i, 1) * 220 + t * 40) % 200 - 10, y = (U.hash(i, 2) * 360 + t * 420) % 360 - 20; ctx.moveTo(x, y); ctx.lineTo(x - 4, y + 12); } ctx.stroke(); };
  const notes = (ctx, t, x, y, n = 3) => { for (let i = 0; i < n; i++) { const p = ((t * 0.7 + i / n) % 1); R.sfx(ctx, i % 2 ? '♫' : '♪', x + Math.sin(p * 6 + i) * 10 + i * 14, y - p * 60, 18, ['#ff4d4d', '#3fc6e8', '#6b4bd8'][i % 3], 0, 1 - p * 0.3); } };

  // ================= scenes (frame units: 180x320) =================
  const SC = {};

  SC.bed = (ctx, t, u) => {
    const push = 1 + 0.08 * ease.inOutQuad(clamp(u / 4));
    ctx.save(); ctx.translate(60, 200); ctx.scale(push, push); ctx.translate(-60, -200);
    bg(ctx, NIGHT);
    const fl = pulse(t, ev.thunderFar, 6) + 0.6 * pulse(t, ev.thunderFar + 0.18, 9);
    R.rr(ctx, 100, 28, 62, 78, 4); R.fs(ctx, fl > 0.05 ? `rgb(${27 + fl * 200},${31 + fl * 200},${85 + fl * 170})` : '#1b1f55');
    ctx.save(); R.rr(ctx, 100, 28, 62, 78, 4); ctx.clip(); rain(ctx, t, 18, 0.6); if (fl > 0.3) R.bolt(ctx, 140, 30, 0.6); ctx.restore();
    R.ln(ctx, 'M131 28v78M100 67h62', OUT, 3);
    R.circ(ctx, 118, 48, 11); ctx.fillStyle = '#fff3c4'; ctx.fill(); R.circ(ctx, 123, 44, 10); ctx.fillStyle = fl > 0.05 ? '#9aa3e0' : '#1b1f55'; ctx.fill();
    const cs = Math.sin(t * 1.4) * 2;
    R.pf(ctx, `M92 22q${8 + cs} 50 4 92l-8 0q4-46-4-92Z`, '#c94f7c', 3); R.pf(ctx, `M170 22q${-8 - cs} 50-4 92l8 0q-4-46 4-92Z`, '#c94f7c', 3);
    ctx.fillStyle = `rgba(207,224,255,${0.12 + fl * 0.4})`; ctx.beginPath(); ctx.moveTo(100, 106); ctx.lineTo(162, 106); ctx.lineTo(180, 262); ctx.lineTo(60, 262); ctx.fill();
    ctx.save(); ctx.translate(40, 57); ctx.rotate(-0.07); R.rr(ctx, -22, -17, 44, 34, 3); R.fs(ctx, '#ffd98a', 3); R.whale(ctx, -20, -15, 0.14, t); ctx.restore();
    ctx.fillStyle = '#2b2457'; ctx.fillRect(-20, 262, 220, 80);
    R.rr(ctx, 4, 150, 20, 112, 6); R.fs(ctx, '#a86a3a', 3);
    R.rr(ctx, 10, 196, 164, 60, 10); R.fs(ctx, '#4b39b0', 3);
    R.ell(ctx, 46, 190, 30, 12); R.fs(ctx, '#fff', 3);
    R.kid(ctx, 'hero', { x: 14, y: 140, s: 0.55, face: 'sleep', legsHidden: true, tilt: Math.sin(t * 1.2) * 0.03 }, t);
    const br = Math.sin(t * 2.4) * 2.5;
    R.pf(ctx, `M40 196Q100 ${180 - br} 174 196L174 252L40 252Z`, '#8a6cf0', 3);
    for (const [x, y, c] of [[70, 214, '#ffd23f'], [100, 230, '#ffd23f'], [130, 210, '#ffd23f'], [156, 236, '#ffd23f'], [86, 242, '#ff9ecf'], [140, 226, '#ff9ecf']]) { R.circ(ctx, x, y - br * 0.3, 4); ctx.fillStyle = c; ctx.fill(); }
    R.rr(ctx, 140, 270, 30, 16, 3); R.fs(ctx, '#111', 2); R.rr(ctx, 142, 272, 26, 12, 2); ctx.fillStyle = '#4a56b8'; ctx.fill();
    const g = ctx.createRadialGradient(155, 278, 0, 155, 278, 26 + Math.sin(t * 3) * 3); g.addColorStop(0, 'rgba(255,217,138,0.7)'); g.addColorStop(1, 'rgba(255,217,138,0)'); ctx.fillStyle = g; ctx.fillRect(120, 245, 70, 70);
    for (let i = 0; i < 3; i++) { const p = (u * 0.45 + i / 3) % 1; R.sfx(ctx, 'z', 70 + i * 6 + p * 26, 160 - p * 70, 12 + p * 14, '#fff', -0.2, 1 - Math.max(0, p - 0.7) * 3.3); }
    ctx.restore();
  };

  SC.gondola = (ctx, t, u) => {
    ctx.save(); ctx.translate(90, 160); ctx.rotate(Math.sin(t * 1.3) * 0.018); ctx.translate(-90, -160);
    ctx.fillStyle = grad(ctx, 0, 320, ['#c9814a', '#8f522b']); ctx.fillRect(-20, -20, 220, 360);
    R.ln(ctx, 'M-20 40h220M-20 80h220M-20 120h220M-20 160h220M-20 200h220', 'rgba(122,66,32,0.6)', 2);
    R.circ(ctx, 90, 84, 46); R.fs(ctx, '#5a3418');
    ctx.save(); R.circ(ctx, 90, 84, 38); ctx.clip();
    ctx.fillStyle = grad(ctx, 46, 122, STORMSKY); ctx.fillRect(40, 40, 100, 90);
    R.ell(ctx, 90, 112, 18, 5); R.fs(ctx, '#57c27f', 2);
    for (let i = 0; i < 3; i++) R.cloud(ctx, ((i * 50 - u * 30) % 150 + 150) % 150 + 20, 56 + i * 14, 0.4);
    if ((t % 2.3) < 0.1) R.bolt(ctx, 112, 54, 0.3);
    ctx.restore();
    R.circ(ctx, 90, 84, 38); ctx.lineWidth = 3; ctx.strokeStyle = OUT; ctx.stroke();
    R.ln(ctx, 'M70 58a30 30 0 0 1 22-10', 'rgba(255,255,255,0.8)', 3);
    const n = 3 - Math.min(2, Math.floor(u / 1.33));
    const on = (u % 0.66) < 0.45;
    R.rr(ctx, 58, 10, 64, 18, 4); R.fs(ctx, on ? '#d11f3a' : '#7a1020', 3);
    R.sfx(ctx, `ВИСАДКА: ${n}…`, 90, 23, 9, '#fff', 0, 1, 'center');
    ctx.fillStyle = '#b86b3c'; ctx.fillRect(-20, 232, 220, 16); ctx.lineWidth = 3; ctx.strokeStyle = OUT; ctx.strokeRect(-20, 232, 220, 16);
    ctx.fillStyle = '#5a3418'; ctx.fillRect(-20, 286, 220, 60);
    const ph = clock.phase(t), hop = Math.sin(Math.PI * ph) * 2;
    R.kid(ctx, 'shark', { x: -8, y: 178 - hop, s: 0.52, arms: [0.1, 0.4 + Math.sin(t * 5) * 0.3], tilt: 0.12, look: [1, 0], blink: blinkAt(t, 1) }, t);
    R.cactus(ctx, { x: 124, y: 190 - hop * 0.6, s: 0.48, arms: Math.sin(t * 4), rot: Math.sin(t * 2) * 0.04 }, t);
    const lk = Math.sin(t * 3) > 0 ? 1 : -1;
    R.kid(ctx, 'hero', { x: 52, y: 176, s: 0.6, face: 'scared', look: [lk, 0], pillow: true, arms: [0.1, 0.05], rot: Math.sin(t * 25) * 0.008 }, t);
    R.sfx(ctx, '?!', 90, 168, 26, '#ffd23f', 0, pop(t, T(3), 0.25), 'center');
    // swinging lamp glow
    const lx = 90 + Math.sin(t * 1.6) * 8; const g = ctx.createRadialGradient(lx, 0, 0, lx, 0, 40); g.addColorStop(0, 'rgba(255,217,138,0.6)'); g.addColorStop(1, 'rgba(255,217,138,0)'); ctx.fillStyle = g; ctx.fillRect(lx - 40, -10, 80, 50);
    ctx.restore();
  };

  const card = (ctx, x, y, w, h, top, bot, k, rot = 0) => {
    ctx.save(); ctx.translate(x + w / 2, y + h); ctx.rotate(rot); ctx.scale(k, k); ctx.translate(-(x + w / 2), -(y + h));
    const g = ctx.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, top); g.addColorStop(1, bot); R.rr(ctx, x, y, w, h, 6); R.fs(ctx, g, 3);
    return () => ctx.restore();
  };
  SC.skins = (ctx, t, u) => {
    ctx.fillStyle = '#171236'; ctx.fillRect(-20, -20, 220, 360);
    ctx.save(); ctx.translate(90, 210); ctx.rotate(u * 0.25); ctx.fillStyle = 'rgba(107,75,216,0.35)';
    for (let i = 0; i < 8; i++) { ctx.rotate(Math.PI / 4); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-40, -400); ctx.lineTo(40, -400); ctx.fill(); } ctx.restore();
    R.label(ctx, 'СКІНИ ГРАВЦІВ', 90, 28, 9, '#c9cff0');
    const cards = [
      { x: 8, at: T(4, 0.5), c: ['#ffd27a', '#e8641c'], lab: 'ЛЕГЕНДАРНИЙ', lc: '#ffd27a', draw: (cx) => R.kid(cx, 'shark', { x: 8, y: 38 + 12.5, s: 0.417, arms: [0.1, 0.3 + Math.sin(t * 6) * 0.3], blink: blinkAt(t, 2) }, t) },
      { x: 65, at: T(4, 1), c: ['#d9a8ff', '#6b2fd1'], lab: 'ЕПІЧНИЙ', lc: '#e2c2ff', draw: (cx) => R.cactus(cx, { x: 65, y: 38 - 2.5, s: 0.417, arms: Math.sin(t * 5) }, t) },
      { x: 122, at: T(4, 1.5), c: ['#9edcff', '#2c6fd8'], lab: 'РІДКІСНИЙ', lc: '#bfe6ff', draw: (cx) => R.kid(cx, 'knight', { x: 124.3, y: 48.1, s: 0.39, shield: true, arms: [0.2, 0.1], look: [Math.sin(t * 2), 0] }, t) },
    ];
    for (const c of cards) {
      const k = pop(t, c.at, 0.35); if (k <= 0) continue;
      const done = card(ctx, c.x, 38, 50, 86, c.c[0], c.c[1], k);
      ctx.save(); R.rr(ctx, c.x, 38, 50, 72, 6); ctx.clip(); c.draw(ctx);
      const sh = ((t - c.at) * 0.8) % 1.6; ctx.fillStyle = 'rgba(255,255,255,0.35)'; ctx.beginPath(); ctx.moveTo(c.x - 30 + sh * 90, 38); ctx.lineTo(c.x - 16 + sh * 90, 38); ctx.lineTo(c.x - 46 + sh * 90, 124); ctx.lineTo(c.x - 60 + sh * 90, 124); ctx.fill();
      ctx.restore();
      ctx.fillStyle = 'rgba(29,27,46,0.75)'; ctx.fillRect(c.x, 110, 50, 14); R.label(ctx, c.lab, c.x + 25, 120, 6.5, c.lc);
      R.rr(ctx, c.x, 38, 50, 86, 6); ctx.lineWidth = 3; ctx.strokeStyle = OUT; ctx.stroke();
      done();
    }
    if (t >= T(4, 1.7)) R.label(ctx, 'ТВІЙ СКІН', 90, 152, 9, '#c9cff0');
    if (t >= T(5) - 0.4) {
      const d = seg(t, T(5) - 0.4, T(5));
      const y = lerp(-180, 160, ease.inCubic(d)) + (t > T(5) ? -8 * Math.sin((t - T(5)) * 18) * Math.exp(-(t - T(5)) * 6) : 0);
      ctx.save(); ctx.translate(0, y - 160);
      const g = ctx.createLinearGradient(0, 160, 0, 300); g.addColorStop(0, '#e6e9ee'); g.addColorStop(1, '#8a919c'); R.rr(ctx, 40, 160, 100, 140, 8); R.fs(ctx, g, 4);
      ctx.save(); R.rr(ctx, 40, 160, 100, 116, 8); ctx.clip();
      R.kid(ctx, 'hero', { x: 40 + Math.sin(t * 30) * 0.6, y: 160, s: 0.833, face: 'scared', mouth: 0.7, arms: [0.05, 0.05] }, t); ctx.restore();
      ctx.fillStyle = 'rgba(29,27,46,0.85)'; ctx.fillRect(40, 276, 100, 24);
      R.sfx(ctx, 'ПІЖАМА', 90, 288, 10, '#fff', 0, 1, 'center'); R.label(ctx, 'ЗВИЧАЙНИЙ', 90, 297, 6.5, '#c3c9d3');
      ctx.restore();
    }
    R.spark(ctx, 14, 150, 0.5 + 0.2 * Math.sin(t * 5)); R.spark(ctx, 166, 170, 0.4 + 0.2 * Math.sin(t * 4 + 1));
  };

  SC.fall = (ctx, t, u) => {
    bg(ctx, SKY);
    R.sun(ctx, 150, 60, 1, t);
    const opened = t >= ev.pillowPop;
    const speed = opened ? 30 : 160;
    const scroll = opened ? (ev.pillowPop - T(6)) * 160 + (t - ev.pillowPop) * 30 : u * 160;
    for (let i = 0; i < 6; i++) { const y = ((U.hash(i, 5) * 400 - scroll) % 400 + 400) % 400 - 40; R.cloud(ctx, U.hash(i, 6) * 160 - 10, y, 0.5 + U.hash(i, 7) * 0.4); }
    R.whale(ctx, 4, 10 - u * 90, 0.36, t);
    const near = opened ? ease.inOutQuad(seg(t, ev.pillowPop, T(8))) : 0;
    R.ell(ctx, 120, 300, 44 + near * 40, 8 + near * 6); R.fs(ctx, '#57c27f', 2.5); R.palm(ctx, 112, 270 - near * 10, 0.22 + near * 0.12, t);
    ctx.save(); ctx.translate(14 + Math.sin(t * 3) * 6, 104 - (u * 20) % 40); ctx.rotate(t * 4); ctx.translate(-8, -12); R.kid(ctx, 'shark', { x: 0, y: 0, s: 0.12, arms: [1.5, 1.5] }, t); ctx.restore();
    ctx.save(); ctx.translate(150, 190 - (u * 30) % 60); ctx.rotate(-t * 3); ctx.translate(-7, -11); R.kid(ctx, 'toast', { x: 0, y: 0, s: 0.11, arms: [1.2, 1.2] }, t); ctx.restore();
    ctx.strokeStyle = 'rgba(255,255,255,0.9)'; ctx.lineWidth = 3; ctx.beginPath();
    for (let i = 0; i < 7; i++) { const x = 15 + U.hash(i, 8) * 150, y = ((U.hash(i, 9) * 360 - scroll * 2.2) % 360 + 360) % 360 - 20; ctx.moveTo(x, y); ctx.lineTo(x, y + (opened ? 10 : 30)); } ctx.stroke();
    if (!opened) {
      const jx = Math.sin(t * 17) * 3;
      R.kid(ctx, 'hero', { x: 57 + jx, y: 140, s: 0.55, face: 'scared', mouth: 1.2, arms: [1.6 + Math.sin(t * 22) * 0.6, 1.6 + Math.cos(t * 22) * 0.6], legs: [Math.sin(t * 18) * 0.5, -Math.sin(t * 18) * 0.5], rot: Math.sin(t * 6) * 0.15, pillow: false }, t);
      ctx.save(); ctx.translate(118 + jx, 196); ctx.rotate(t * 8); R.pf(ctx, 'M-14 -12q14-6 28 0q4 12 0 26q-14 6-28 0q-4-13 0-26Z', '#fff'); ctx.restore();
      R.sfx(ctx, 'А-А-А!', 16 + Math.sin(t * 30) * 1.5, 96, 22, '#fff', -0.17, 1);
    } else {
      const k = pop(t, ev.pillowPop, 0.35);
      const sw = Math.sin((t - ev.pillowPop) * 2.6) * 0.12 * Math.exp(-(t - ev.pillowPop) * 0.3);
      ctx.save(); ctx.translate(90, 120); ctx.rotate(sw); ctx.translate(-90, -120);
      ctx.save(); ctx.translate(90, 132); ctx.scale(k, k); ctx.translate(-90, -132);
      R.pf(ctx, 'M50 120q40-30 80 0q6 14 0 24q-40 12-80 0q-6-10 0-24Z', '#fff', 3.5); R.ln(ctx, 'M70 108q20-8 40 0', '#cfd6e8', 3);
      for (const [x, y] of [[76, 128], [96, 124], [112, 132]]) { R.circ(ctx, x, y, 3); ctx.fillStyle = '#9fbcff'; ctx.fill(); }
      ctx.restore();
      ctx.globalAlpha = clamp(k); R.ln(ctx, 'M56 142L65 214M124 142L115 214M90 146v34', OUT, 2); ctx.globalAlpha = 1;
      R.kid(ctx, 'hero', { x: 57, y: 158, s: 0.55, face: k > 0.9 ? 'wow' : 'scared', arms: [2.5, 2.5], legs: [Math.sin(t * 3) * 0.2, -Math.sin(t * 3) * 0.2] }, t);
      ctx.restore();
      R.puff(ctx, 50, 130, 1 + (t - ev.pillowPop) * 2, 1 - seg(t, ev.pillowPop, ev.pillowPop + 0.5)); R.puff(ctx, 132, 128, 1 + (t - ev.pillowPop) * 2, 1 - seg(t, ev.pillowPop, ev.pillowPop + 0.5));
      R.sfx(ctx, 'ПУХ!', 130, 104, 18, '#9fdcff', 0.15, pop(t, ev.pillowPop, 0.25) * (1 - seg(t, ev.pillowPop + 0.8, ev.pillowPop + 1.1)));
    }
  };

  SC.box = (ctx, t, u) => {
    bg(ctx, DAY);
    R.cloud(ctx, 10 + u * 4, 30, 0.6); R.cloud(ctx, 120 - u * 3, 70, 0.45);
    R.palm(ctx, 122, 96, 0.85, t, 1, 1); R.palm(ctx, -24, 132, 0.65, t, 1, 2);
    grass(ctx, 240);
    R.tuft(ctx, 18, 262); R.tuft(ctx, 150, 280); R.tuft(ctx, 40, 300); R.flower(ctx, 150, 256); R.flower(ctx, 22, 290, 0.8);
    shade(ctx, 90, 252, 46);
    const land = Math.exp(-u * 9);
    const crack = t >= ev.crack, boxed = t >= ev.poof;
    const jump = crack && !boxed ? Math.sin(Math.PI * seg(t, ev.crack, ev.poof)) * 14 : 0;
    // twig
    if (!crack) R.ln(ctx, 'M128 250h26', '#7a4a2a', 4); else { R.ln(ctx, 'M126 252l12-4M142 246l14 4', '#7a4a2a', 4); R.sfx(ctx, 'ХРУСЬ', 120, 236, 9, '#fff', -0.1, pop(t, ev.crack, 0.2) * (boxed ? 0 : 1)); }
    const lk = boxed ? [Math.sin(t * 2.5) > 0 ? 1 : -1, 0] : crack ? [1, 0.5] : [0, 0];
    const wob = boxed ? Math.sin((t - ev.poof) * 14) * 0.05 * Math.exp(-(t - ev.poof) * 2.5) : 0;
    ctx.save(); ctx.translate(90, 250); ctx.rotate(wob); ctx.translate(-90, -250);
    R.kid(ctx, 'hero', { x: 57, y: 118 - jump + (boxed ? 6 * Math.max(0, Math.sin((t - ev.poof) * 3)) * 0 : 0), s: 0.55, face: crack ? 'scared' : 'happy', look: lk, sy: 1 - 0.3 * land, sx: 1 + 0.2 * land, arms: crack && !boxed ? [1.4, 1.4] : [0.1, 0.1], blink: blinkAt(t, 3) }, t);
    if (boxed) R.box(ctx, 40, 172, 0.9, ease.outBack(seg(t, ev.poof, ev.poof + 0.22), 2.5));
    ctx.restore();
    for (const [x, y, d] of [[30, 246, -1], [152, 242, 1], [140, 196, 1], [36, 200, -1]]) { const a = seg(t, ev.poof, ev.poof + 0.7); if (boxed) R.puff(ctx, x + d * a * 16, y - a * 6, 0.8 + a * 0.8, 1 - a); }
    for (const [x, d] of [[60, -1], [120, 1]]) { const a = seg(t, T(8), T(8) + 0.6); R.puff(ctx, x + d * a * 20, 252, 0.7 + a, 1 - a); }
    R.sfx(ctx, 'ПУФ!', 18, 140, 30, '#ffd23f', -0.21, pop(t, ev.poof, 0.25));
  };

  SC.jelly = (ctx, t, u) => {
    bg(ctx, DAY); R.sun(ctx, 30, 50, 0.9, t); R.cloud(ctx, 100 - u * 3, 40, 0.6);
    grass(ctx, 244); R.tuft(ctx, 20, 270); R.tuft(ctx, 160, 262); R.flower(ctx, 30, 296);
    const wk = seg(u, 0, 1.2), x = lerp(-70, 57, ease.outCubic(wk));
    const walking = u < 1.2;
    const pick = seg(t, T(10, 1), T(10, 1.5)), bitten = t >= ev.bite, bub = t >= ev.bubble;
    const fl = bub ? Math.sin((t - ev.bubble) * 2.4) * 5 : 0;
    shade(ctx, 90, 256, 46 - (bub ? 6 : 0));
    const w = walking ? walk(u * 13) : { legs: [0, 0], arms: [0.1, 0.1], bob: 0 };
    const armR = bub ? 0.4 : pick > 0 ? lerp(0.1, 1.1, pick) : w.arms[1];
    R.kid(ctx, 'hero', { x, y: 136 - fl, s: 0.55, face: bitten && t < ev.bite + 0.4 ? 'cheer' : 'happy', legs: w.legs, arms: [w.arms[0], armR], bob: w.bob, blink: blinkAt(t, 4), look: pick > 0 && !bitten ? [1, 0.3] : [0, 0] }, t);
    const jx = lerp(104, 106, pick), jy = lerp(226, 170, ease.outBack(pick)) - fl;
    if (!bub || true) R.jelly(ctx, jx, jy, 0.5, bitten);
    if (!bitten) R.spark(ctx, jx + 30, jy - 4, 0.6 + 0.3 * Math.sin(t * 8), t);
    if (bitten && t < ev.bite + 0.5) for (let i = 0; i < 4; i++) { const a = seg(t, ev.bite, ev.bite + 0.5); R.circ(ctx, 120 + i * 4, 176 + a * 40 + i * 3, 1.6); ctx.fillStyle = '#ff6fb5'; ctx.fill(); }
    if (bub) {
      const r = 68 * ease.outElastic(seg(t, ev.bubble, ev.bubble + 0.6));
      const g = ctx.createRadialGradient(70, 160 - fl, 4, 90, 192 - fl, r + 1); g.addColorStop(0, 'rgba(255,255,255,0.55)'); g.addColorStop(0.5, 'rgba(159,240,255,0.22)'); g.addColorStop(1, 'rgba(63,198,232,0.45)');
      R.circ(ctx, 90, 192 - fl, r); ctx.fillStyle = g; ctx.fill(); ctx.lineWidth = 3.5; ctx.strokeStyle = '#3fc6e8'; ctx.stroke();
      ctx.save(); ctx.translate(90, 192 - fl); ctx.rotate(t * 0.8); R.ln(ctx, `M${-r * 0.8} ${-r * 0.3}a${r * 0.88} ${r * 0.88} 0 0 1 ${r * 0.55} ${-r * 0.55}`, 'rgba(255,255,255,0.9)', 5); ctx.restore();
      R.spark(ctx, 30, 124, 1, t); R.spark(ctx, 156, 120, 0.8, -t); R.spark(ctx, 160, 268, 0.6, t);
      R.sfx(ctx, 'БУЛЬК!', 84, 112, 22, '#ff6fb5', 0.14, pop(t, ev.bubble, 0.25));
    }
  };

  SC.crab = (ctx, t, u) => {
    bg(ctx, DAY); R.palm(ctx, 110, 40, 0.9, t, 1.2, 3); R.cloud(ctx, 6 + u * 3, 40, 0.55);
    grass(ctx, 252); R.tuft(ctx, 160, 280); R.flower(ctx, 150, 300);
    const claws = t >= ev.clawOut;
    const k = lastStep(t, S.crabSteps);
    let kx, kn = {};
    if (!claws) { const p = seg(u, 0, 1.3); kx = lerp(200, 112, ease.outQuad(p)); kn = u < 1.3 ? walk(u * 12) : { legs: [0, 0], arms: [0.1, 0.1] }; }
    else {
      const side = k < 0 ? 0 : (k % 2 ? -1 : 1);
      const ph = k < 0 ? 0 : seg(t, S.crabSteps[k], S.crabSteps[k] + 0.18);
      const prev = k <= 0 ? 0 : ((k - 1) % 2 ? -1 : 1);
      kx = 112 + lerp(prev, side, ease.outCubic(ph)) * 9;
      kn = { legs: [0.45 + 0.2 * side, -0.45 + 0.2 * side], arms: [1.9 + 0.2 * side, 1.9 - 0.2 * side], bob: -Math.sin(Math.PI * ph) * 5 };
    }
    shade(ctx, kx + 30, 258, 26);
    const open = claws ? pulse(t, k >= 0 ? S.crabSteps[k] : ev.clawOut, 10) : 0;
    R.kid(ctx, 'knight', { x: kx, y: 140, s: 0.5, shield: !claws, claws: claws ? ease.outBack(seg(t, ev.clawOut, ev.clawOut + 0.2)) : 0, clawOpen: open, look: [claws ? 0 : -0.5 + Math.sin(t * 2), 0], rot: claws ? (k % 2 ? -0.08 : 0.08) : 0, ...kn, blink: blinkAt(t, 5) }, t);
    if (claws) notes(ctx, t, 100, 130, 3);
    const peek = ease.outBack(seg(u, 0.2, 0.6));
    R.kid(ctx, 'hero', { x: 16, y: lerp(196, 156, peek), s: 0.5, face: claws ? 'scared' : 'wow', look: [1, 0], blink: blinkAt(t, 6) }, t);
    R.bush(ctx, -6, 192, 1, t);
    R.sfx(ctx, 'КРАБ-КРАБ!', 10, 120, 17, '#ffd23f', -0.14, pop(t, ev.clawOut, 0.25) * (1 + 0.08 * pulse(t, k >= 0 ? S.crabSteps[k] : 0, 12)));
  };

  const islandWide = (ctx, t, seaY = 222) => {
    R.palm(ctx, 66, 104, 0.8, t, 2.2, 4); R.palm(ctx, 96, 132, 0.55, t, 2.2, 5);
    R.ell(ctx, 90, 216, 60, 14); ctx.fillStyle = grad(ctx, 202, 230, ['#ffe6a6', '#eab562']); ctx.fill(); ctx.lineWidth = 3; ctx.strokeStyle = OUT; ctx.stroke();
  };
  SC.storm = (ctx, t, u) => {
    bg(ctx, STORMSKY);
    islandWide(ctx, t);
    const run = Math.sin(u * 1.4), dir = Math.cos(u * 1.4) > 0 ? 1 : -1;
    R.kid(ctx, 'hero', { x: 76 + run * 22, y: 168, s: 0.24, face: 'scared', flip: dir < 0, ...walk(u * 18, 0.6) }, t);
    R.sea(ctx, 222, t, 180, 1.4);
    const close = ease.inOutQuad(clamp(u / 6));
    const fl = Math.max(pulse(t, ev.bolt1, 7), pulse(t, ev.bolt2, 7), pulse(t, ev.stormIn, 5));
    R.stormWall(ctx, lerp(0, 36, close), -1, t, 1, pulse(t, ev.bolt1, 4)); R.stormWall(ctx, lerp(180, 144, close), 1, t, 2, pulse(t, ev.bolt2, 4));
    rain(ctx, t, 45, 0.45);
    for (const [bt, bx] of [[ev.bolt1, 120], [ev.bolt2, 60]]) if (t >= bt && t < bt + 0.35) R.bolt(ctx, bx, 90, 2.2, 1 - seg(t, bt + 0.2, bt + 0.35));
    const bk = pop(t, ev.stormIn + 0.4, 0.4);
    ctx.save(); ctx.translate(90, 26); ctx.scale(bk, bk); ctx.translate(-90, -26);
    R.rr(ctx, 30, 26, 120, 50, 10); R.fs(ctx, '#2b3470'); ctx.fillStyle = 'rgba(255,255,255,0.18)'; ctx.fillRect(34, 30, 112, 8);
    R.sfx(ctx, 'БУРЯ', 90, 56, 20, '#ffe066', 0, 1 + 0.06 * pulse(t, ev.bolt1, 8) + 0.06 * pulse(t, ev.bolt2, 8), 'center');
    const secs = Math.max(0, 30 - Math.floor(u * 2)); R.label(ctx, `звужується через 0:${String(secs).padStart(2, '0')}`, 90, 70, 9.5, '#c9cff0');
    ctx.restore();
    flashFill(ctx, fl * 0.75);
  };

  SC.tower = (ctx, t, u) => {
    bg(ctx, STORMSKY);
    R.cloud(ctx, 116, 80, 0.6, 0.8); R.cloud(ctx, -10, 120, 0.5, 0.8);
    const b2 = ease.outBack(seg(t, ev.box2, ev.box2 + 0.2), 2.5), up = ease.outCubic(seg(t, ev.box2, ev.box2 + 0.22));
    const hit = pulse(t, ev.box3, 6);
    R.box(ctx, 50, 214, 0.8, 1);
    if (t >= ev.box2) R.box(ctx, 50, 150, 0.8, b2);
    const hy = lerp(121, 58, up) - Math.sin(Math.PI * seg(t, ev.box3, ev.box3 + 0.4)) * 8;
    R.kid(ctx, 'hero', { x: 60 + Math.sin(t * 20) * hit * 4, y: hy, s: 0.5, face: 'scared', arms: [1 + Math.sin(t * 14) * 0.5, 1 + Math.cos(t * 14) * 0.5], rot: Math.sin(t * 9) * 0.05 }, t);
    R.sea(ctx, 262 - u * 4, t, 180, 1.6);
    for (const x of [44, 136]) R.puff(ctx, x, 262, 0.8 + hit, 0.6 + hit * 0.4);
    const close = seg(u, 0, 4);
    R.stormWall(ctx, lerp(22, 34, close), -1, t, 3); R.stormWall(ctx, lerp(158, 146, close), 1, t, 4);
    rain(ctx, t, 45, 0.5);
    R.rr(ctx, 12, 14, 156, 22, 11); R.fs(ctx, '#1a1838', 3);
    const bl = (u % 0.5) < 0.3; R.rr(ctx, 16, 18, 14, 14, 7); ctx.fillStyle = bl ? '#ff4d4d' : '#7a1020'; ctx.fill();
    R.sfx(ctx, '1 HP', 96, 30, 12, '#ff7a7a', 0, 1, 'center');
    const pk = pop(t, T(18), 0.3);
    if (pk > 0) { ctx.save(); ctx.translate(90, 300); ctx.scale(pk, pk); ctx.translate(-90, -300); R.rr(ctx, 44, 290, 92, 20, 10); ctx.fillStyle = 'rgba(29,27,46,0.8)'; ctx.fill(); R.sfx(ctx, 'ЗАЛИШИЛОСЬ: 2', 90, 304, 10, '#fff', 0, 1, 'center'); ctx.restore(); }
  };

  SC.faceoff = (ctx, t, u) => {
    let hb = 0; for (let b = 19; b < 22; b++) for (const kk of [0, 0.35]) hb = Math.max(hb, pulse(t, T(b, kk), 9));
    const push = 1 + 0.1 * ease.inOutQuad(seg(t, ev.reveal, ev.reveal + 2)) + 0.025 * hb;
    ctx.save(); ctx.translate(140, 190); ctx.scale(push, push); ctx.translate(-140, -190);
    ctx.fillStyle = '#3b6fd8'; ctx.fillRect(-20, -20, 220, 360);
    ctx.fillStyle = '#ffc93c'; ctx.beginPath(); ctx.moveTo(110, -20); ctx.lineTo(200, -20); ctx.lineTo(200, 340); ctx.lineTo(67, 340); ctx.fill();
    ctx.strokeStyle = 'rgba(255,255,255,0.25)'; ctx.lineWidth = 3; ctx.beginPath();
    for (let i = 0; i < 8; i++) { const y = ((i * 45 + u * 120) % 360) - 20; ctx.moveTo(-10, y); ctx.lineTo(80, y + 30); ctx.moveTo(190, y); ctx.lineTo(110, y + 30); } ctx.stroke();
    R.ln(ctx, 'M110 -20L67 340', OUT, 4);
    sand(ctx, 236, 40); R.sea(ctx, 272, t);
    const tr = (s) => U.noise1(t * 22, s) * 1.2;
    shade(ctx, 38, 242, 22); shade(ctx, 142, 242, 22);
    const rv = t >= ev.reveal;
    R.kid(ctx, 'hero', { x: 2 + tr(1), y: 124, s: 0.6, face: rv ? 'wow' : 'scared', look: [1, 0], blink: blinkAt(t, 7) }, t);
    R.kid(ctx, 'rival', { x: 106 + tr(2), y: 124, s: 0.6, face: rv ? 'wow' : 'scared', look: [-1, 0], hug: true, blink: blinkAt(t, 8) }, t);
    R.bolt(ctx, 88, 120, 0.9, (Math.floor(t * 8) % 3) ? 1 : 0.4);
    R.rr(ctx, 10, 22, 44, 18, 4); ctx.fillStyle = OUT; ctx.fill(); R.label(ctx, 'ТИ', 32, 35, 10, '#fff');
    R.rr(ctx, 120, 22, 50, 18, 4); ctx.fill(); R.label(ctx, 'СОНЯ', 145, 35, 10, '#fff');
    const rk = pop(t, ev.reveal, 0.3);
    if (rk > 0) { ctx.save(); ctx.translate(90, 64); ctx.scale(rk, rk); ctx.translate(-90, -64); R.rr(ctx, 18, 54, 144, 20, 10); ctx.fillStyle = 'rgba(29,27,46,0.85)'; ctx.fill(); R.sfx(ctx, 'ОБОЄ БЕЗ СКІНІВ?!', 90, 68, 9.5, '#ffe066', 0, 1, 'center'); ctx.restore(); }
    R.stormWall(ctx, lerp(-14, -6, clamp(u / 6)), -1, t, 5); R.stormWall(ctx, lerp(194, 186, clamp(u / 6)), 1, t, 6);
    ctx.restore();
  };

  SC.dance = (ctx, t, u) => {
    const k = lastStep(t, S.danceSteps), ph = k < 0 ? 0 : seg(t, S.danceSteps[k], S.danceSteps[k] + 0.2);
    const bnc = 1 + 0.03 * pulse(t, k >= 0 ? S.danceSteps[k] : 0, 10);
    ctx.save(); ctx.translate(90, 200); ctx.scale(bnc, bnc); ctx.translate(-90, -200);
    const g = ctx.createRadialGradient(90, 144, 10, 90, 144, 260); g.addColorStop(0, '#fff3a8'); g.addColorStop(1, '#ff8a4c'); ctx.fillStyle = g; ctx.fillRect(-20, -20, 220, 360);
    ctx.save(); ctx.translate(90, 140); ctx.rotate(u * 0.6); ctx.fillStyle = 'rgba(255,255,255,0.28)';
    for (let i = 0; i < 6; i++) { ctx.rotate(Math.PI / 3); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-45, -400); ctx.lineTo(45, -400); ctx.fill(); } ctx.restore();
    sand(ctx, 244, 40); R.sea(ctx, 278, t);
    const side = k % 2 ? -1 : 1, prev = (k - 1) % 2 ? -1 : 1;
    const off = lerp(prev, side, ease.outCubic(ph)) * 8, hop = -Math.sin(Math.PI * ph) * 6;
    const pose = (s) => ({ legs: [0.45 + 0.2 * s, -0.45 + 0.2 * s], arms: [1.9 + 0.25 * s, 1.9 - 0.25 * s], bob: hop, rot: s * 0.08, claws: 1, clawOpen: pulse(t, k >= 0 ? S.danceSteps[k] : 0, 10) });
    shade(ctx, 46 + off, 250, 24); shade(ctx, 134 - off, 250, 24);
    R.kid(ctx, 'hero', { x: 14 + off, y: 136, s: 0.55, face: 'cheer', ...pose(side), blink: blinkAt(t, 9) }, t);
    R.kid(ctx, 'rival', { x: 100 - off, y: 136, s: 0.55, face: 'happy', ...pose(-side), blink: blinkAt(t, 10) }, t);
    R.teddy(ctx, 90, 236 + hop * 0.5, 0.5, t);
    notes(ctx, t, 60, 110, 3);
    R.spark(ctx, 150, 60, 1 + 0.4 * Math.sin(t * 6), t); R.spark(ctx, 40, 210, 0.7, -t);
    const close = ease.inQuad(clamp(u / 4));
    R.stormWall(ctx, lerp(-14, 2, close), -1, t, 7); R.stormWall(ctx, lerp(194, 178, close), 1, t, 8);
    ctx.restore();
  };

  SC.swallow = (ctx, t, u) => {
    if (t >= ev.black) { ctx.fillStyle = '#000'; ctx.fillRect(-20, -20, 220, 360); return; }
    const g = ctx.createRadialGradient(90, 128, 10, 90, 128, 280); g.addColorStop(0, '#5a66d0'); g.addColorStop(0.5, '#252c66'); g.addColorStop(1, '#0b0e26'); ctx.fillStyle = g; ctx.fillRect(-20, -20, 220, 360);
    ctx.save(); ctx.translate(90, 200); ctx.rotate(u * 0.9); ctx.strokeStyle = 'rgba(107,120,200,0.7)'; ctx.lineWidth = 4; ctx.lineCap = 'round';
    for (let i = 0; i < 9; i++) { ctx.beginPath(); ctx.arc(0, 0, 30 + i * 22, i * 0.9, i * 0.9 + 1.6); ctx.stroke(); } ctx.restore();
    const fk = Math.floor(t * 6);
    if (U.hash(fk, 11) > 0.6) R.bolt(ctx, 20 + U.hash(fk, 12) * 140, 100 + U.hash(fk, 13) * 60, 1.1);
    const heads = [[62, '#f6c9a0', 'M48 196q4-16 26-8', '#7a4a2a'], [118, '#e9b48a', 'M104 198q14-18 28 0', '#2b2233']];
    heads.forEach(([x, skin, hair, hc], i) => {
      const y = 200 + Math.sin(t * 2 + i) * 6;
      ctx.save(); ctx.translate(0, y - 200);
      R.circ(ctx, x, 200, 14); R.fs(ctx, skin, 3); R.pf(ctx, hair, hc, 2.5);
      R.ln(ctx, `M${x - 6} 200h4M${x + 2} 200h4M${x - 4} 208q4 3 8 0`, OUT, 2);
      ctx.restore();
    });
    for (let i = 0; i < 26; i++) { const x = U.hash(i, 21) * 180, y = ((U.hash(i, 22) * 340 + u * 60) % 340) - 10; ctx.save(); ctx.translate(x, y); ctx.rotate(t * 3 + i); ctx.fillStyle = ['#ff6fb5', '#3fc6e8', '#ffd23f'][i % 3]; ctx.fillRect(-3, -5, 6, 10); ctx.restore(); }
    const bk = pop(t, ev.banner, 0.3);
    if (bk > 0) {
      const gl = Math.floor(t * 15), jx = (U.hash(gl, 31) - 0.5) * 6;
      ctx.save(); ctx.translate(90, 77); ctx.scale(bk, bk); ctx.translate(-90 + jx, -77);
      const bg2 = ctx.createLinearGradient(0, 44, 0, 110); bg2.addColorStop(0, '#ffd23f'); bg2.addColorStop(1, '#ff7a3d'); R.rr(ctx, 12, 44, 156, 66, 12); R.fs(ctx, bg2, 4);
      ctx.fillStyle = 'rgba(255,255,255,0.35)'; ctx.fillRect(16, 48, 148, 10);
      ctx.fillStyle = 'rgba(63,198,232,0.6)'; ctx.fillRect(12, 70 + (U.hash(gl, 32) * 30), 156, 4);
      ctx.save(); ctx.font = '12.5px "Russo One"'; ctx.textAlign = 'center';
      ctx.fillStyle = '#3fc6e8'; ctx.fillText('ОСТАННІ НА ОСТРОВІ', 87, 74); ctx.fillStyle = 'rgba(255,77,77,0.8)'; ctx.fillText('ОСТАННІ НА ОСТРОВІ', 93, 76); ctx.restore();
      R.sfx(ctx, 'ОСТАННІ НА ОСТРОВІ', 90, 75, 12.5, '#fff', 0, 1, 'center'); R.sfx(ctx, '…ОБОЄ?', 90, 99, 14, '#fff', 0, 1, 'center');
      ctx.restore();
    }
    // the storm closes in from both sides
    const cl = ease.inCubic(seg(t, T(25, 1), ev.black));
    R.stormWall(ctx, lerp(-10, 95, cl), -1, t, 9); R.stormWall(ctx, lerp(190, 85, cl), 1, t, 10);
    flashFill(ctx, U.hash(fk, 14) > 0.85 ? 0.35 : 0);
  };

  SC.morning = (ctx, t, u) => {
    ctx.fillStyle = '#ffe9c7'; ctx.fillRect(-20, -20, 220, 360);
    const wg = ctx.createLinearGradient(0, 26, 0, 96); wg.addColorStop(0, '#7fd0ff'); wg.addColorStop(1, '#fff3d1'); R.rr(ctx, 8, 26, 70, 70, 4); R.fs(ctx, wg);
    R.sun(ctx, 26, 44, 0.5, t); R.ln(ctx, 'M43 26v70M8 61h70', OUT, 3);
    ctx.fillStyle = 'rgba(255,246,194,0.5)'; ctx.beginPath(); ctx.moveTo(8, 96); ctx.lineTo(78, 96); ctx.lineTo(110, 262); ctx.lineTo(0, 262); ctx.fill();
    for (let i = 0; i < 8; i++) { const p = (u * 0.15 + U.hash(i, 41)) % 1; R.circ(ctx, 20 + U.hash(i, 42) * 70, 100 + p * 150, 1.2); ctx.fillStyle = 'rgba(255,255,255,0.8)'; ctx.fill(); }
    ctx.fillStyle = '#c99a5b'; ctx.fillRect(-20, 262, 220, 80);
    R.ell(ctx, 90, 296, 60, 12); R.fs(ctx, '#ff9ecf', 3);
    // door: swings open at the hit
    const op = ease.outBack(seg(t, ev.door - 0.05, ev.door + 0.12), 1.5);
    ctx.fillStyle = '#8f522b'; ctx.fillRect(102, 70, 72, 194); ctx.lineWidth = 3; ctx.strokeStyle = OUT; ctx.strokeRect(102, 70, 72, 194);
    ctx.fillStyle = '#fff6e0'; ctx.fillRect(108, 76, 60, 188);
    if (op > 0.05) R.mom(ctx, { x: 106, y: 132, s: 0.55, mouth: 1.2, sy: 1 + 0.04 * pulse(t, ev.door, 6) }, t);
    if (op > 0.05) R.sfx(ctx, '?!', 138, 122, 22, '#ff5a1f', 0, pop(t, ev.door, 0.25), 'center');
    const dw = 60 * (1 - clamp(op)); if (dw > 1) { const dg = ctx.createLinearGradient(108, 0, 168, 0); dg.addColorStop(0, '#c9814a'); dg.addColorStop(1, '#a8693c'); R.rr(ctx, 108, 76, dw, 188, 2); R.fs(ctx, dg, 3); R.circ(ctx, 108 + dw - 8, 170, 3); R.fs(ctx, '#ffd23f', 2); }
    // bed + hero
    const boxed = t >= ev.door;
    R.rr(ctx, -6, 214, 94, 50, 8); R.fs(ctx, '#4b39b0', 3);
    const sit = ease.outBack(seg(u, 0.6, 1.1)), stretch = Math.sin(Math.PI * seg(u, 1.1, 1.9));
    if (!boxed) {
      R.kid(ctx, 'hero', { x: 4, y: lerp(176, 148, sit), s: 0.52, face: u < 0.6 ? 'sleep' : 'happy', blink: u < 0.8 ? 1 : blinkAt(t, 11), legsHidden: true, arms: [0.1 + stretch * 2.3, 0.1 + stretch * 2.3], tilt: stretch * 0.1 }, t);
      R.pf(ctx, 'M-6 222Q40 206 88 222L88 262L-6 262Z', '#8a6cf0', 3);
    } else {
      R.kid(ctx, 'hero', { x: 14, y: 150, s: 0.5, face: 'scared', look: [1, 0] }, t);
      R.box(ctx, 2, 196, 0.75, ease.outBack(seg(t, ev.door, ev.door + 0.2), 2.5));
      const a = seg(t, ev.door, ev.door + 0.7); R.puff(ctx, 4 - a * 14, 258, 0.8 + a, 1 - a); R.puff(ctx, 82 + a * 14, 254, 0.8 + a, 1 - a);
      R.sfx(ctx, 'ПУФ!', 8, 146, 24, '#ffd23f', -0.17, pop(t, ev.door, 0.25));
    }
  };

  SC.phone = (ctx, t, u) => {
    ctx.fillStyle = '#1a1530'; ctx.fillRect(-20, -20, 220, 360);
    const g = ctx.createRadialGradient(90, 160, 0, 90, 160, 130); g.addColorStop(0, 'rgba(255,217,138,0.3)'); g.addColorStop(1, 'rgba(255,217,138,0)'); ctx.fillStyle = g; ctx.fillRect(-20, -20, 220, 360);
    let bz = 0; for (const b of ev.buzz) if (t >= b && t < b + 0.32) bz = 1;
    const jx = bz ? Math.sin(t * 120) * 2.2 : 0;
    if (bz) R.ln(ctx, 'M12 120q-6 10 0 20M6 112q-10 18 0 36M168 120q6 10 0 20M174 112q10 18 0 36', '#ffd23f', 3);
    ctx.save(); ctx.translate(jx, 0);
    R.rr(ctx, 22, 14, 136, 294, 24); ctx.fillStyle = '#0d0d14'; ctx.fill(); ctx.lineWidth = 3; ctx.strokeStyle = '#3a3a4a'; ctx.stroke();
    ctx.save(); R.rr(ctx, 27, 19, 126, 284, 19); ctx.clip();
    ctx.fillStyle = grad(ctx, 19, 303, ['#ff9a6b', '#a86bff', '#2e2470']); ctx.fillRect(27, 19, 126, 284);
    R.circ(ctx, 90, 214, 30); ctx.fillStyle = 'rgba(255,217,138,0.55)'; ctx.fill();
    ctx.fillStyle = 'rgba(29,20,80,0.75)'; ctx.fillRect(27, 250, 126, 60); R.ell(ctx, 90, 250, 34, 6); ctx.fillStyle = '#1d1450'; ctx.fill();
    R.ln(ctx, 'M88 250q-3-24 4-40M92 210q-12-8-22 0M92 210q10-10 22-2M92 210q-2-10-12-14', '#1d1450', 3.5);
    R.rr(ctx, 72, 24, 36, 10, 5); ctx.fillStyle = '#000'; ctx.fill();
    R.label(ctx, '07:02', 38, 33, 7, '#fff', 'left');
    R.label(ctx, 'четвер, 26 листопада', 90, 56, 7.5, 'rgba(255,255,255,0.9)', 'center', 500);
    R.label(ctx, '07:02', 90, 90, 36, '#fff', 'center', 800);
    const n1 = ease.outBack(seg(t, ev.buzz[0], ev.buzz[0] + 0.35)), n2 = ease.outBack(seg(t, ev.buzz[2], ev.buzz[2] + 0.35));
    if (n1 > 0) {
      ctx.save(); ctx.translate(0, (1 - n1) * -90); ctx.globalAlpha = clamp(n1);
      R.rr(ctx, 33, 104, 114, 60, 12); ctx.fillStyle = 'rgba(255,255,255,0.92)'; ctx.fill();
      R.rr(ctx, 39, 110, 16, 16, 4.5); ctx.fillStyle = '#34c759'; ctx.fill(); ctx.fillStyle = '#fff'; ctx.fill(new Path2D('M43 115h8a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2h-4l-3 2v-2a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2Z'));
      R.label(ctx, 'ПОВІДОМЛЕННЯ', 59, 116, 5.8, '#6b6b78', 'left'); R.label(ctx, 'зараз', 141, 116, 5.8, '#6b6b78', 'right', 400);
      R.label(ctx, 'Невідомий номер', 59, 125, 7.5, '#13131a', 'left');
      R.label(ctx, 'ти теж танцював краба?', 39, 139, 8.2, '#13131a', 'left', 400);
      R.label(ctx, 'я бачила тебе в бурі…', 39, 151, 8.2, '#13131a', 'left', 400);
      R.claw(ctx, 134, 152, 0.32, 0, pulse(t, ev.buzz[1], 8));
      ctx.restore();
    }
    if (n2 > 0) {
      ctx.save(); ctx.translate(0, (1 - n2) * -150); ctx.globalAlpha = clamp(n2);
      R.rr(ctx, 33, 170, 114, 76, 12); ctx.fillStyle = 'rgba(255,255,255,0.92)'; ctx.fill();
      R.label(ctx, 'НЕВІДОМИЙ НОМЕР · ФОТО', 39, 181, 5.8, '#6b6b78', 'left');
      ctx.save(); R.rr(ctx, 39, 186, 102, 54, 7); ctx.clip();
      const zz = 1 + 0.06 * seg(t, ev.buzz[2], T(30)); ctx.translate(90, 213); ctx.scale(zz, zz); ctx.translate(-90, -213);
      ctx.fillStyle = '#ffc27a'; ctx.fillRect(39, 186, 102, 27); ctx.fillStyle = '#ffe2a0'; ctx.fillRect(39, 200, 102, 13);
      ctx.save(); ctx.translate(39, 213); R.sea(ctx, 0, t, 102, 0.5); ctx.restore();
      ctx.save(); ctx.translate(31, 186); ctx.scale(0.3, 0.17); R.stormWall(ctx, 30, -1, t, 12); ctx.restore();
      ctx.save(); ctx.translate(149, 186); ctx.scale(0.3, 0.17); R.stormWall(ctx, -30, 1, t, 13); ctx.restore();
      R.palm(ctx, 109, 188, 0.2, t, 2);
      R.teddy(ctx, 87, 212, 0.62, t);
      ctx.restore(); ctx.restore();
    }
    ctx.restore();
    ctx.restore();
  };

  // ================= transitions =================
  const DUR = { fadeIn: [0, 0.7], blink: [0.32, 0.42], whip: [0.18, 0.22], slideUp: [0.28, 0.28], flash: [0.06, 0.5], zoom: [0.3, 0.25], storm: [0.5, 0.5], shake: [0, 0.55], diag: [0, 0.45], burst: [0, 0.5], glitch: [0.22, 0.32] };
  let A = null, B = null;
  const paint = (c, idx, t) => {
    c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, W, H); c.save(); c.scale(W / 180, H / 320); c.lineJoin = 'round'; c.lineCap = 'round';
    const s = SCENES[idx]; SC[s.id](c, t, t - s.t0); c.restore();
  };
  const lids = (ctx, k) => {
    if (k <= 0) return; ctx.fillStyle = '#05040c'; const h = (H / 2 + 80) * k;
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(W, 0); ctx.lineTo(W, h - 60 * k); ctx.quadraticCurveTo(W / 2, h + 60 * k, 0, h - 60 * k); ctx.fill();
    ctx.beginPath(); ctx.moveTo(0, H); ctx.lineTo(W, H); ctx.lineTo(W, H - h + 60 * k); ctx.quadraticCurveTo(W / 2, H - h - 60 * k, 0, H - h + 60 * k); ctx.fill();
  };
  function composite(ctx, k, t) {
    const sIn = SCENES[k], c = sIn.t0, type = sIn.tr, [pre, post] = DUR[type];
    const before = t < c;
    if (type === 'fadeIn') { paint(ctx, k, t); ctx.fillStyle = `rgba(0,0,0,${1 - ease.inOutQuad(seg(t, c, c + post))})`; ctx.fillRect(0, 0, W, H); return; }
    paint(A.getContext('2d'), k - 1, t); paint(B.getContext('2d'), k, t);
    const cA = A, cB = B;
    if (type === 'blink') { ctx.drawImage(before ? cA : cB, 0, 0); lids(ctx, before ? ease.inQuad(seg(t, c - pre, c)) : 1 - ease.outQuad(seg(t, c, c + post))); }
    else if (type === 'whip') {
      const p = before ? ease.inCubic(seg(t, c - pre, c)) : 1 - ease.outCubic(seg(t, c, c + post));
      const img = before ? cA : cB, x = before ? -p * W * 0.9 : p * W * 0.9;
      ctx.filter = `blur(${Math.round(p * 26)}px)`; ctx.drawImage(img, x, 0); ctx.globalAlpha = 0.35; ctx.drawImage(img, x + (before ? 60 : -60) * p, 0); ctx.globalAlpha = 1; ctx.filter = 'none';
    } else if (type === 'slideUp') { const p = ease.inOutCubic(seg(t, c - pre, c + post)); ctx.drawImage(cA, 0, -p * H); ctx.drawImage(cB, 0, (1 - p) * H); }
    else if (type === 'flash') { ctx.drawImage(before ? cA : cB, 0, 0); const a = before ? seg(t, c - pre, c) : Math.pow(1 - seg(t, c, c + post), 1.5); ctx.fillStyle = `rgba(255,255,255,${a})`; ctx.fillRect(0, 0, W, H); }
    else if (type === 'zoom') {
      if (before) { const p = ease.inQuad(seg(t, c - pre, c)); ctx.save(); ctx.translate(W / 2, H * 0.6); ctx.scale(1 + 2.2 * p, 1 + 2.2 * p); ctx.translate(-W / 2, -H * 0.6); ctx.drawImage(cA, 0, 0); ctx.restore(); ctx.fillStyle = `rgba(255,255,255,${p * 0.7})`; ctx.fillRect(0, 0, W, H); }
      else { const p = ease.outCubic(seg(t, c, c + post)); const z = 1.3 - 0.3 * p; ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-W / 2, -H / 2); ctx.drawImage(cB, 0, 0); ctx.restore(); ctx.fillStyle = `rgba(255,255,255,${(1 - p) * 0.7})`; ctx.fillRect(0, 0, W, H); }
    } else if (type === 'storm') {
      ctx.drawImage(before ? cA : cB, 0, 0);
      const p = ease.inOutQuad(seg(t, c - pre, c + post)), cx = lerp(-150, 330, p);
      ctx.save(); ctx.scale(W / 180, H / 320);
      ctx.save(); ctx.beginPath(); ctx.rect(cx - 75, -20, 400, 360); ctx.clip(); R.stormWall(ctx, cx + 75, -1, t, 20, 1); ctx.restore();
      ctx.save(); ctx.beginPath(); ctx.rect(-300, -20, cx + 300 + 75, 360); ctx.clip(); R.stormWall(ctx, cx - 75, 1, t, 21); ctx.restore();
      ctx.restore();
      const f = pulse(t, c, 10); if (f > 0.02) { ctx.fillStyle = `rgba(230,235,255,${f * 0.8})`; ctx.fillRect(0, 0, W, H); }
    } else if (type === 'shake') {
      const a = 40 * Math.exp(-(t - c) * 6);
      ctx.save(); ctx.translate(U.noise1(t * 40, 1) * a, U.noise1(t * 40, 2) * a); ctx.drawImage(cB, -20, -20, W + 40, H + 40); ctx.restore();
      const r = ctx.createRadialGradient(W / 2, H / 2, H * 0.1, W / 2, H / 2, H * 0.7); const al = Math.exp(-(t - c) * 5);
      r.addColorStop(0, `rgba(255,60,60,${0.12 * al})`); r.addColorStop(1, `rgba(209,31,58,${0.75 * al})`); ctx.fillStyle = r; ctx.fillRect(0, 0, W, H);
      ctx.fillStyle = `rgba(255,255,255,${0.85 * Math.exp(-(t - c) * 22)})`; ctx.fillRect(0, 0, W, H);
    } else if (type === 'diag') {
      ctx.drawImage(cA, 0, 0); const p = ease.inOutCubic(seg(t, c, c + post)), L = 0.02 + p * (W + H) * 1.05;
      ctx.save(); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(L, 0); ctx.lineTo(0, L); ctx.closePath(); ctx.clip(); ctx.drawImage(cB, 0, 0); ctx.restore();
      if (p < 1) { ctx.strokeStyle = '#fff'; ctx.lineWidth = 26; ctx.beginPath(); ctx.moveTo(L, 0); ctx.lineTo(0, L); ctx.stroke(); }
    } else if (type === 'burst') {
      ctx.drawImage(cA, 0, 0); ctx.fillStyle = 'rgba(0,0,0,0.35)'; ctx.fillRect(0, 0, W, H);
      const p = seg(t, c, c + post), z = 0.15 + 0.85 * ease.outBack(p, 1.8), r = (1 - ease.outCubic(p)) * -0.6;
      ctx.save(); ctx.translate(W / 2, H / 2); ctx.fillStyle = `rgba(255,255,255,${0.8 * (1 - p)})`;
      for (let i = 0; i < 16; i++) { ctx.rotate(Math.PI / 8); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-40, -H); ctx.lineTo(40, -H); ctx.fill(); }
      ctx.rotate(r); ctx.scale(z, z); ctx.drawImage(cB, -W / 2, -H / 2); ctx.restore();
    } else if (type === 'glitch') {
      ctx.drawImage(before ? cA : cB, 0, 0);
      const inten = 1 - Math.abs(t - c) / (before ? pre : post), fr = Math.floor(t * 30);
      for (let i = 0; i < 14; i++) {
        if (U.hash(i, fr) > 0.3 + 0.5 * (1 - inten)) continue;
        const y = U.hash(i, fr, 2) * H, h = 20 + U.hash(i, fr, 3) * 120, dx = (U.hash(i, fr, 4) - 0.5) * 160 * inten;
        ctx.drawImage(U.hash(i, fr, 5) > 0.5 ? cA : cB, 0, y, W, h, dx, y, W, h);
        ctx.fillStyle = U.hash(i, fr, 6) > 0.5 ? 'rgba(63,198,232,0.35)' : 'rgba(255,77,77,0.35)'; ctx.fillRect(0, y, W, h * 0.3);
      }

    }
  }

  function endCard(ctx, t) {
    ctx.fillStyle = '#05040c'; ctx.fillRect(0, 0, W, H);
    const k = pop(t, ev.end + 0.15, 0.4);
    ctx.save(); ctx.scale(W / 180, H / 320);
    R.sfx(ctx, 'ОСТРІВ', 90, 150, 24, '#8f9cff', 0, k, 'center'); R.sfx(ctx, 'БУРІ', 90, 180, 30, '#ff8d57', 0, k, 'center');
    ctx.restore();
  }

  Studio.film({
    async init() {
      const faces = [['assets/russo0.woff2', 'U+0301, U+0400-045F, U+0490-0491, U+04B0-04B1, U+2116'], ['assets/russo2.woff2', 'U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+2000-206F, U+2074, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD'], ['assets/russo1.woff2', 'U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF']];
      for (const [src, range] of faces) { const f = new FontFace('Russo One', `url(${src})`, { weight: '100 900', unicodeRange: range }); document.fonts.add(f); await f.load(); }
      A = G.makeCanvas(W, H); B = G.makeCanvas(W, H);
    },
    draw(ctx, t) {
      ctx.lineJoin = 'round'; ctx.lineCap = 'round';
      if (t >= ev.end) { endCard(ctx, t); return; }
      let i = 0; for (let k = 0; k < SCENES.length; k++) if (t >= SCENES[k].t0) i = k;
      let tk = -1;
      for (let k = 0; k < SCENES.length; k++) { const [pre, post] = DUR[SCENES[k].tr]; if (t >= SCENES[k].t0 - pre && t < SCENES[k].t0 + post) tk = k; }
      if (tk >= 0) composite(ctx, tk, t);
      else { ctx.save(); ctx.scale(W / 180, H / 320); SC[SCENES[i].id](ctx, t, t - SCENES[i].t0); ctx.restore(); }
      for (const m of [ev.poof, ev.bubble, ev.split, ev.glitch]) if (t >= m && t < m + 0.3) { ctx.fillStyle = `rgba(255,255,255,${0.8 * Math.exp(-(t - m) * 20)})`; ctx.fillRect(0, 0, W, H); }
      if (!(t >= ev.black && t < ev.wake)) Subs.draw(ctx, t, S.subtitles, { style: 'pop', fam: 'Russo One', size: 56, y: G.SAFE.y + G.SAFE.h - 30 });
    },
    post: { paper: 0, vignette: 0.28, grain: 0.03 },
    fadeOut: 0.4,
  });
})();
