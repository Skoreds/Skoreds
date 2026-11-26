// RIG — the cast and props of «Острів Бурі», drawn in the storyboard's own units
// (characters in a 120x200 box, scenes in a 180x320 frame). Pure functions of their options.
(function () {
  const OUT = '#1d1b2e';
  const PC = {};
  const P = (d) => PC[d] || (PC[d] = new Path2D(d));
  const R = {};

  R.fs = (ctx, fill, lw = 4) => { if (fill) { ctx.fillStyle = fill; ctx.fill(); } if (lw) { ctx.lineWidth = lw; ctx.strokeStyle = OUT; ctx.stroke(); } };
  R.pf = (ctx, d, fill, lw = 4) => { const p = P(d); if (fill) { ctx.fillStyle = fill; ctx.fill(p); } if (lw) { ctx.lineWidth = lw; ctx.strokeStyle = OUT; ctx.stroke(p); } };
  R.ln = (ctx, d, color, lw) => { ctx.lineWidth = lw; ctx.strokeStyle = color; ctx.stroke(P(d)); };
  R.rr = (ctx, x, y, w, h, r) => { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); };
  R.circ = (ctx, x, y, r) => { ctx.beginPath(); ctx.arc(x, y, Math.max(0.01, r), 0, Math.PI * 2); };
  R.ell = (ctx, x, y, rx, ry, rot = 0) => { ctx.beginPath(); ctx.ellipse(x, y, Math.max(0.01, rx), Math.max(0.01, ry), rot, 0, Math.PI * 2); };
  const { fs, pf, ln, rr, circ, ell } = R;
  const dot = (ctx, x, y, r, c) => { circ(ctx, x, y, r); ctx.fillStyle = c; ctx.fill(); };

  // ---------------- faces (120x200 space) ----------------
  R.face = (ctx, f = 'happy', o = {}) => {
    const lx = (o.look ? o.look[0] : 0) * 3, ly = (o.look ? o.look[1] : 0) * 3, dy = o.dy || 0, blink = o.blink || 0;
    ctx.save(); ctx.translate(0, dy);
    if (f === 'sleep' || blink > 0.5) {
      ctx.lineWidth = 4; ctx.strokeStyle = OUT; ctx.beginPath(); ctx.moveTo(40, 52); ctx.quadraticCurveTo(47, 58, 54, 52); ctx.moveTo(66, 52); ctx.quadraticCurveTo(73, 58, 80, 52); ctx.stroke();
    }
    if (f === 'sleep') { ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(55, 70); ctx.quadraticCurveTo(60, 74, 65, 70); ctx.stroke(); ctx.restore(); return; }
    if (f === 'happy' || f === 'cheer') {
      if (blink <= 0.5) {
        ell(ctx, 47 + lx, 52 + ly, 4.5, 6.5); ctx.fillStyle = OUT; ctx.fill(); ell(ctx, 73 + lx, 52 + ly, 4.5, 6.5); ctx.fill();
        dot(ctx, 48.5 + lx, 49 + ly, 1.8, '#fff'); dot(ctx, 74.5 + lx, 49 + ly, 1.8, '#fff');
      }
      ctx.lineWidth = 3; ctx.strokeStyle = OUT; ctx.beginPath(); ctx.moveTo(40, 40); ctx.quadraticCurveTo(46, 36, 52, 39); ctx.moveTo(68, 39); ctx.quadraticCurveTo(74, 36, 80, 40); ctx.stroke();
      if (f === 'cheer') { ell(ctx, 60, 71, 9, 8); fs(ctx, '#5a1f2a', 3.5); ell(ctx, 60, 75, 5, 3); ctx.fillStyle = '#ff7a8a'; ctx.fill(); }
      else { pf(ctx, 'M50 68Q60 79 70 68Z', '#c0392b', 3.5); }
    }
    if (f === 'scared' || f === 'wow') {
      if (blink <= 0.5) {
        circ(ctx, 46, 50, 8.5); fs(ctx, '#fff', 3); circ(ctx, 74, 50, 8.5); fs(ctx, '#fff', 3);
        dot(ctx, 46 + lx, 51 + ly, 3.4, OUT); dot(ctx, 74 + lx, 51 + ly, 3.4, OUT);
        dot(ctx, 47 + lx, 49.5 + ly, 1.1, '#fff'); dot(ctx, 75 + lx, 49.5 + ly, 1.1, '#fff');
      }
      ctx.lineWidth = 3; ctx.strokeStyle = OUT; ctx.beginPath();
      if (f === 'scared') { ctx.moveTo(36, 36); ctx.lineTo(48, 39); ctx.moveTo(84, 36); ctx.lineTo(72, 39); } else { ctx.moveTo(38, 34); ctx.quadraticCurveTo(46, 30, 54, 34); ctx.moveTo(66, 34); ctx.quadraticCurveTo(74, 30, 82, 34); }
      ctx.stroke();
      if (f === 'scared') { ell(ctx, 60, 73, 6, 8 * (o.mouth ?? 1)); fs(ctx, '#5a1f2a', 3); pf(ctx, 'M92 30q5 8 0 12q-5-4 0-12Z', '#8fe3ff', 2); }
      else { ctx.lineWidth = 3.5; ctx.beginPath(); ctx.moveTo(52, 70); ctx.quadraticCurveTo(60, 76, 68, 70); ctx.stroke(); }
    }
    ctx.restore();
  };

  // ---------------- humanoid rig ----------------
  const PAL = {
    hero: { leg: ['#3b6fd8', '#2f5cc0'], shoe: ['#f4f4f4', '#e2e2ea'], arm: ['#5b8cf0', '#4878de'], body: '#5b8cf0', skin: '#f6c9a0', hand: '#f6c9a0' },
    rival: { leg: ['#f0a21c', '#d98b10'], shoe: ['#ff9ecf', '#f286bd'], arm: ['#ffc93c', '#f0b020'], body: '#ffc93c', skin: '#e9b48a', hand: '#e9b48a' },
    shark: { leg: ['#3d4a5c', '#323e4f'], shoe: ['#ffffff', '#f0f0f5'], arm: ['#6f8aa8', '#5f7a98'], body: '#6f8aa8', skin: '#f0c29a', hand: '#f0c29a' },
    knight: { leg: ['#9aa6b2', '#808c99'], shoe: ['#5a4636', '#4a382a'], arm: ['#b8c2cc', '#9aa6b2'], body: '#b8c2cc', skin: '#b8c2cc', hand: '#6b5a4a' },
    toast: { leg: ['#e9eef5', '#d3dbe6'], shoe: ['#7a8494', '#687282'], arm: ['#e9eef5', '#d3dbe6'], body: '#e9eef5', skin: '#ffe3a6', hand: '#ff7a3d' },
  };

  R.claw = (ctx, x, y, s, rot, open = 0) => {
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
    ctx.save(); ctx.rotate(-open * 0.5); pf(ctx, 'M0 0Q-12-6-8-20Q-2-14 2-14Q2-6 0 0Z', '#ff4d4d', 3); ctx.restore();
    ctx.save(); ctx.rotate(open * 0.3); pf(ctx, 'M0 0Q2-6 2-14Q2-24 12-22Q16-8 0 0Z', '#ff4d4d', 3); ctx.restore();
    ctx.restore();
  };

  function leg(ctx, hx, ang, fill, shoe, pom) {
    ctx.save(); ctx.translate(hx, 140); ctx.rotate(ang);
    rr(ctx, -9, -2, 18, 48, 7); fs(ctx, fill);
    ell(ctx, (hx < 60 ? -2 : 2), 50, 14, 7); fs(ctx, shoe);
    if (pom) dot(ctx, (hx < 60 ? -7 : 7), 46, 3, pom);
    ctx.restore();
  }
  function arm(ctx, side, ang, fill, hand, o) {
    const sx = side < 0 ? 22 : 98;
    ctx.save(); ctx.translate(sx, 96); ctx.rotate(side < 0 ? 0.31 + ang : -(0.31 + ang));
    rr(ctx, -8, -2, 16, 44, 8); fs(ctx, fill);
    if (o.claws) R.claw(ctx, 0, 46, 1.4 * o.claws, Math.PI, o.clawOpen || 0);
    else { circ(ctx, 0, 44, 7); fs(ctx, hand); }
    if (o.shield && side < 0) {
      ctx.save(); ctx.translate(0, 26); ctx.rotate(-(0.31 + ang));
      pf(ctx, 'M-26 -10L24 -2L-4 60Z', '#ffd166'); ln(ctx, 'M-26 -10L24 -2', '#c27f3a', 10); ln(ctx, 'M-26 -10L24 -2', '#e8a560', 5);
      circ(ctx, -6, 10, 6); fs(ctx, '#e8545a', 2.5); circ(ctx, 10, 14, 5); fs(ctx, '#e8545a', 2.5); circ(ctx, -2, 32, 5); fs(ctx, '#e8545a', 2.5);
      ctx.restore();
    }
    ctx.restore();
  }

  function bodyDetails(ctx, k) {
    const shade = () => pf(ctx, 'M70 86Q92 88 92 110V130Q92 150 70 150Q82 118 70 86Z', 'rgba(29,27,46,0.14)', 0);
    if (k === 'hero') {
      ln(ctx, 'M33 106h54M31 126h58', '#cfe0ff', 6); shade();
      pf(ctx, 'M48 86l12 12l12-12', '#cfe0ff', 3); dot(ctx, 60, 112, 2.5, '#fff'); dot(ctx, 60, 132, 2.5, '#fff');
    } else if (k === 'rival') {
      shade(); ctx.fillStyle = '#fff6d8'; ctx.fill(P('M40 96l2 4l4 1l-3 3l1 4l-4-2l-4 2l1-4l-3-3l4-1Z M82 138l2 4l4 1l-3 3l1 4l-4-2l-4 2l1-4l-3-3l4-1Z M78 100l2 3l3 1l-2 2l1 3l-3-2l-3 2l1-3l-2-2l3-1Z'));
    } else if (k === 'shark') {
      pf(ctx, 'M40 112h40v20q-20 8-40 0Z', '#5a7290'); shade(); ln(ctx, 'M50 90v14M70 90v14', '#fff', 3);
    } else if (k === 'knight') {
      pf(ctx, 'M36 92q24-8 48 0v22q-24 10-48 0Z', '#dfe5ea'); shade();
      rr(ctx, 28, 128, 64, 9, 0); fs(ctx, '#8a5a32'); rr(ctx, 54, 126, 12, 13, 2); fs(ctx, '#ffd23f', 3);
    } else if (k === 'toast') {
      shade(); rr(ctx, 40, 104, 40, 24, 5); fs(ctx, '#2b3470', 3);
      dot(ctx, 50, 116, 4, '#ff4d4d'); dot(ctx, 62, 116, 4, '#ffd23f'); dot(ctx, 72, 116, 4, '#34c759'); ln(ctx, 'M28 140h64', '#ff7a3d', 5);
    }
  }

  function head(ctx, k, o, t) {
    const pal = PAL[k];
    if (k === 'hero' || k === 'rival') {
      if (k === 'rival') {
        circ(ctx, 34, 18, 13); fs(ctx, '#2b2233'); circ(ctx, 86, 18, 13); fs(ctx, '#2b2233');
        ln(ctx, 'M44 14q-10-6-18 0M94 14q-6-6-16-2', OUT, 8); ln(ctx, 'M44 14q-10-6-18 0M94 14q-6-6-16-2', '#ff6fb5', 5);
      }
      circ(ctx, 60, 50, 36); fs(ctx, pal.skin);
      pf(ctx, 'M72 17A36 36 0 0 1 62 86A30 34 0 0 0 72 17Z', 'rgba(160,80,30,0.2)', 0);
      if (k === 'hero') { pf(ctx, 'M24 46C20 16 48 6 64 12C82 6 100 22 96 46C90 34 80 38 72 28C64 38 50 32 42 40C36 36 30 42 24 46Z', '#7a4a2a'); ln(ctx, 'M40 22q12-8 26-6M74 18q10 2 14 10', '#b9875c', 3.5); }
      else { pf(ctx, 'M24 52C20 20 42 12 60 12C78 12 100 20 96 52C90 40 78 34 60 34C42 34 30 40 24 52Z', '#2b2233'); ln(ctx, 'M42 22q10-6 22-6', '#5a4a6a', 3.5); }
      dot(ctx, 38, 64, 5.5, 'rgba(247,154,138,0.85)'); dot(ctx, 82, 64, 5.5, 'rgba(247,154,138,0.85)');
      R.face(ctx, o.face, o);
    } else if (k === 'shark') {
      pf(ctx, 'M50 4L64 -26L80 8Z', '#5a7290');
      pf(ctx, 'M12 60Q12 4 60 2Q108 4 108 60Q108 94 60 96Q12 94 12 60Z', '#6f8aa8');
      pf(ctx, 'M18 70Q22 92 60 94Q98 92 102 70Q96 86 60 88Q24 86 18 70Z', '#e8f0f8', 3);
      dot(ctx, 22, 38, 5, OUT); dot(ctx, 98, 38, 5, OUT); dot(ctx, 23.5, 36.5, 1.6, '#fff'); dot(ctx, 99.5, 36.5, 1.6, '#fff');
      circ(ctx, 60, 58, 28); fs(ctx, pal.skin);
      pf(ctx, 'M34 46L40 56L44 40L50 52L55 34L60 48L65 34L70 52L76 40L80 56L86 46', '#fff', 2.5);
      dot(ctx, 42, 70, 4.5, 'rgba(247,154,138,0.85)'); dot(ctx, 78, 70, 4.5, 'rgba(247,154,138,0.85)');
      ctx.save(); ctx.translate(60, 64); ctx.scale(0.8, 0.8); ctx.translate(-60, -58); R.face(ctx, o.face || 'happy', o); ctx.restore();
    } else if (k === 'knight') {
      const sw = Math.sin(t * 6) * 0.08;
      ctx.save(); ctx.translate(64, 16); ctx.rotate(sw); ctx.translate(-64, -16); pf(ctx, 'M60 16Q70 -22 98 -12Q78 -4 72 18Z', '#e8545a'); ln(ctx, 'M66 4q8-12 22-14', '#ff9e9e', 3); ctx.restore();
      circ(ctx, 60, 50, 36); fs(ctx, '#b8c2cc');
      pf(ctx, 'M72 17A36 36 0 0 1 62 86A30 34 0 0 0 72 17Z', 'rgba(29,27,46,0.16)', 0);
      ln(ctx, 'M34 28q26-14 52 0', '#e8eef3', 4);
      rr(ctx, 30, 44, 60, 13, 5); fs(ctx, OUT);
      if ((o.blink || 0) < 0.5) { dot(ctx, 46 + (o.look ? o.look[0] * 3 : 0), 50.5, 3.4, '#ffe066'); dot(ctx, 74 + (o.look ? o.look[0] * 3 : 0), 50.5, 3.4, '#ffe066'); }
      ln(ctx, 'M60 60v22M50 66v12M70 66v12', '#7f8a96', 3);
    } else if (k === 'toast') {
      pf(ctx, 'M24 72V36Q24 10 44 12Q60 2 76 12Q96 10 96 36V72Q96 86 82 86H38Q24 86 24 72Z', '#d98b3a');
      pf(ctx, 'M32 70V40Q32 20 46 21Q60 12 74 21Q88 20 88 40V70Q88 78 80 78H40Q32 78 32 70Z', '#ffe3a6', 0);
      dot(ctx, 42, 66, 2, '#e8b070'); dot(ctx, 80, 36, 2, '#e8b070'); dot(ctx, 70, 70, 2, '#e8b070');
      R.face(ctx, o.face || 'happy', o);
      circ(ctx, 60, 46, 48); ctx.fillStyle = 'rgba(191,232,255,0.22)'; ctx.fill(); ctx.lineWidth = 3; ctx.strokeStyle = '#fff'; ctx.stroke();
      ln(ctx, 'M24 30a40 40 0 0 1 26-24', 'rgba(255,255,255,0.9)', 5);
      ln(ctx, 'M60 -2v-10', OUT, 3); circ(ctx, 60, -14, 4); fs(ctx, (Math.floor(t * 3) % 2) ? '#ff4d4d' : '#ffd23f', 3);
    }
  }

  // o: {x, y, s, rot, sx, sy, arms:[l,r], legs:[l,r], face, look, blink, bob, tilt, claws, clawOpen, pillow, hug, legsHidden}
  R.kid = (ctx, k, o, t = 0) => {
    const pal = PAL[k];
    ctx.save();
    ctx.translate(o.x || 0, o.y || 0); ctx.scale(o.s || 1, o.s || 1);
    if (o.flip) { ctx.translate(120, 0); ctx.scale(-1, 1); }
    ctx.translate(60, 196); ctx.rotate(o.rot || 0); ctx.scale(o.sx || 1, o.sy || 1); ctx.translate(-60, -196);
    ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    const legs = o.legs || [0, 0], arms = o.arms || [0, 0];
    if (!o.legsHidden) {
      leg(ctx, 47, legs[0], pal.leg[0], pal.shoe[0], k === 'hero' ? '#ff9ecf' : null);
      leg(ctx, 73, legs[1], pal.leg[1], pal.shoe[1], k === 'hero' ? '#ff9ecf' : null);
    }
    ctx.translate(0, o.bob || 0);
    const hug = o.hug && k === 'rival';
    if (!hug) { arm(ctx, -1, arms[0], pal.arm[0], pal.hand, o); arm(ctx, 1, arms[1], pal.arm[1], pal.hand, o); }
    rr(ctx, 28, 84, 64, 66, 20); fs(ctx, pal.body);
    bodyDetails(ctx, k);
    ctx.save(); ctx.translate(60, 86); ctx.rotate(o.tilt || 0); ctx.translate(-60, -86);
    head(ctx, k, o, t);
    ctx.restore();
    if (hug) { R.teddy(ctx, 60, 118, 1, t); circ(ctx, 42, 124, 8); fs(ctx, pal.hand); circ(ctx, 78, 124, 8); fs(ctx, pal.hand); }
    if (o.pillow) { ctx.save(); ctx.translate(0, 0); pf(ctx, 'M92 104q14-6 28 0q4 12 0 26q-14 6-28 0q-4-13 0-26Z', '#fff'); ln(ctx, 'M96 128q12 4 22 0', '#cfd6e8', 3); ctx.restore(); }
    ctx.restore();
  };

  R.teddy = (ctx, x, y, s, t = 0) => {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.lineWidth = 3;
    ell(ctx, 0, 14, 16, 14); fs(ctx, '#a8693c', 3); ell(ctx, 0, 17, 8, 7); ctx.fillStyle = '#d9a06c'; ctx.fill();
    circ(ctx, -11, -14, 6); fs(ctx, '#a8693c', 3); circ(ctx, 11, -14, 6); fs(ctx, '#a8693c', 3);
    dot(ctx, -11, -14, 2.5, '#f1b9a0'); dot(ctx, 11, -14, 2.5, '#f1b9a0');
    circ(ctx, 0, -4, 14); fs(ctx, '#c27f4c', 3); ell(ctx, 0, 0, 6, 4); fs(ctx, '#f1d2a8', 3);
    dot(ctx, -5, -8, 2.2, OUT); dot(ctx, 5, -8, 2.2, OUT); dot(ctx, 0, -1, 2, OUT);
    ln(ctx, 'M-6 6l12 0', '#ff6fb5', 4);
    ctx.restore();
  };

  // cactus boss: pot hops instead of legs
  R.cactus = (ctx, o, t = 0) => {
    ctx.save(); ctx.translate(o.x, o.y); ctx.scale(o.s, o.s);
    ctx.translate(60, 194); ctx.rotate(o.rot || 0); ctx.scale(o.sx || 1, o.sy || 1); ctx.translate(-60, -194);
    ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    const a = o.arms || 0;
    ctx.save(); ctx.translate(30, 104); ctx.rotate(-a * 0.3); ctx.translate(-30, -104); ln(ctx, 'M30 104H12V70', OUT, 20); ln(ctx, 'M30 104H12V70', '#57c27f', 12); ctx.restore();
    ctx.save(); ctx.translate(90, 118); ctx.rotate(a * 0.3); ctx.translate(-90, -118); ln(ctx, 'M90 118H108V88', OUT, 20); ln(ctx, 'M90 118H108V88', '#3fa66b', 12); ctx.restore();
    pf(ctx, 'M28 158h64l-6 36H34Z', '#d9774a'); ln(ctx, 'M26 158h68', OUT, 5); ln(ctx, 'M36 172h48', '#ffb27a', 3);
    rr(ctx, 28, 26, 64, 134, 32); fs(ctx, '#57c27f');
    pf(ctx, 'M74 30Q92 40 92 70V130Q92 156 72 158Q84 100 74 30Z', 'rgba(29,27,46,0.14)', 0);
    ln(ctx, 'M44 44V152M60 30V156M76 44V152', '#3a9e62', 3);
    ln(ctx, 'M36 60l-5-3M36 96l-5-3M36 130l-5-3M84 70l5-3M84 112l5-3M84 140l5-3M52 50l-2-5M68 50l2-5', '#fff6c2', 2.5);
    rr(ctx, 32, 62, 24, 14, 5); fs(ctx, OUT); rr(ctx, 64, 62, 24, 14, 5); fs(ctx, OUT); ln(ctx, 'M56 67h8', OUT, 3);
    const sh = (t * 0.6) % 1; ln(ctx, `M${36 + sh * 14} 66l6-2M${68 + sh * 14} 66l6-2`, '#7fe3ff', 2.5);
    ctx.lineWidth = 3.5; ctx.strokeStyle = OUT; ctx.beginPath(); ctx.moveTo(50, 92); ctx.quadraticCurveTo(60, 97, 70, 89); ctx.stroke();
    pf(ctx, 'M48 108l12 6l12-6v12l-12-6l-12 6Z', '#ff4d4d', 3); circ(ctx, 60, 114, 3); fs(ctx, '#ffd23f', 2);
    R.flower(ctx, 60, 24, 1.5);
    ctx.restore();
  };

  R.mom = (ctx, o, t = 0) => {
    ctx.save(); ctx.translate(o.x, o.y); ctx.scale(o.s, o.s);
    ctx.translate(60, 222); ctx.rotate(o.rot || 0); ctx.scale(o.sx || 1, o.sy || 1); ctx.translate(-60, -222);
    ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    rr(ctx, 42, 190, 14, 30, 6); fs(ctx, '#e9b48a'); rr(ctx, 64, 190, 14, 30, 6); fs(ctx, '#e9b48a');
    ell(ctx, 47, 222, 13, 6); fs(ctx, '#ff9ecf'); ell(ctx, 73, 222, 13, 6); fs(ctx, '#f286bd');
    const up = o.armsUp || 0;
    const armPath = up > 0.5 ? ['M30 128L14 104L20 80', 'M90 128L106 104L100 80'] : ['M30 128L18 150L34 164', 'M90 128L102 150L86 164'];
    ln(ctx, armPath[0], OUT, 18); ln(ctx, armPath[0], '#8e5bd6', 11); ln(ctx, armPath[1], OUT, 18); ln(ctx, armPath[1], '#7a48c4', 11);
    pf(ctx, 'M36 92Q60 84 84 92L96 196Q60 204 24 196Z', '#a06ee8');
    pf(ctx, 'M70 90Q86 92 96 196Q82 200 72 200Q80 140 70 90Z', 'rgba(29,27,46,0.14)', 0);
    ln(ctx, 'M60 92v104', '#d9c4ff', 5); ln(ctx, 'M34 150h52', '#ff9ecf', 6);
    circ(ctx, 60, 18, 15); fs(ctx, '#4a2c1f'); circ(ctx, 60, 54, 32); fs(ctx, '#e9b48a');
    pf(ctx, 'M28 52C26 26 44 20 60 20C78 20 96 28 92 52C86 40 74 34 60 36C46 34 34 40 28 52Z', '#4a2c1f');
    ln(ctx, 'M40 38l12-4M68 34l12 4', OUT, 4);
    dot(ctx, 47, 52, 5.5, OUT); dot(ctx, 73, 52, 5.5, OUT); dot(ctx, 48.5, 50, 1.6, '#fff'); dot(ctx, 74.5, 50, 1.6, '#fff');
    ell(ctx, 60, 72, 7, 6 * (o.mouth ?? 1)); fs(ctx, '#5a1f2a');
    dot(ctx, 40, 64, 5, 'rgba(240,138,122,0.8)'); dot(ctx, 80, 64, 5, 'rgba(240,138,122,0.8)');
    ctx.restore();
  };

  // ---------------- props ----------------
  R.flower = (ctx, x, y, s = 1) => { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); for (const [a, b] of [[-4, 0], [4, 0], [0, -4], [0, 4]]) dot(ctx, a, b, 4, '#ff9ecf'); dot(ctx, 0, 0, 3, '#ffd23f'); ctx.restore(); };
  R.tuft = (ctx, x, y, s = 1) => { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); pf(ctx, 'M0 0L-6-14L-1-6L2-18L5-6L10-13L8 0Z', '#2f8e57', 2); ctx.restore(); };
  R.cloud = (ctx, x, y, s = 1, alpha = 1) => {
    ctx.save(); ctx.globalAlpha = alpha; ctx.translate(x, y); ctx.scale(s, s);
    pf(ctx, 'M8 34Q-2 34 2 24Q4 14 16 16Q20 2 36 4Q50 0 56 14Q70 10 74 22Q84 24 80 34Z', '#fff', 2.5);
    ln(ctx, 'M10 30Q40 36 76 30', '#ffd1c2', 3); ctx.restore();
  };
  R.sun = (ctx, x, y, s, t) => {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const g = ctx.createRadialGradient(0, 0, 0, 0, 0, 46 + Math.sin(t * 2) * 3);
    g.addColorStop(0, 'rgba(255,246,194,0.95)'); g.addColorStop(0.4, 'rgba(255,227,138,0.55)'); g.addColorStop(1, 'rgba(255,209,102,0)');
    ctx.fillStyle = g; circ(ctx, 0, 0, 50); ctx.fill();
    circ(ctx, 0, 0, 17); ctx.fillStyle = '#fff4b8'; ctx.fill(); ctx.lineWidth = 3; ctx.strokeStyle = '#ffd166'; ctx.stroke();
    ctx.restore();
  };
  R.spark = (ctx, x, y, s, rot = 0, c = '#fff') => { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.fillStyle = c; ctx.fill(P('M0-9L2.4-2.4L9 0L2.4 2.4L0 9L-2.4 2.4L-9 0L-2.4-2.4Z')); ctx.restore(); };
  R.palm = (ctx, x, y, s, t, wind = 1, seed = 0) => {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    const sw = Math.sin(t * 1.6 + seed) * 0.05 * wind + (wind > 1.5 ? Math.sin(t * 7 + seed) * 0.04 : 0);
    ctx.save(); ctx.translate(38, 140); ctx.rotate(sw * 0.4); ctx.translate(-38, -140);
    ln(ctx, 'M38 140Q30 90 44 40', OUT, 13); ln(ctx, 'M38 140Q30 90 44 40', '#a8693c', 7); ln(ctx, 'M34 120h8M33 100h8M35 80h8M38 60h8', '#7a4a2a', 2.5);
    ctx.translate(44, 40); ctx.rotate(sw); ctx.translate(-44, -40);
    pf(ctx, 'M44 40Q20 20 0 34Q22 30 44 40Z', '#3fa66b'); pf(ctx, 'M44 40Q66 16 80 32Q62 30 44 40Z', '#3fa66b');
    pf(ctx, 'M44 40Q40 10 22 6Q38 22 44 40Z', '#57c27f'); pf(ctx, 'M44 40Q60 50 70 72Q56 54 44 40Z', '#57c27f'); pf(ctx, 'M44 40Q28 50 18 70Q32 52 44 40Z', '#3a9e62');
    circ(ctx, 40, 44, 5); fs(ctx, '#7a4a2a', 3); circ(ctx, 49, 45, 5); fs(ctx, '#6a3a1a', 3);
    ctx.restore(); ctx.restore();
  };
  R.sea = (ctx, y0, t, w = 180, amp = 1) => {
    ctx.save();
    const g = ctx.createLinearGradient(0, y0, 0, y0 + 220); g.addColorStop(0, '#3fd3dc'); g.addColorStop(0.35, '#1a97ae'); g.addColorStop(1, '#0b4f66');
    const wy = (x, ph) => y0 - 4 * amp - 4 * amp * Math.sin((2 * Math.PI * (x + t * 22 + ph)) / 30);
    ctx.beginPath(); ctx.moveTo(-5, wy(-5, 0)); for (let x = -5; x <= w + 5; x += 3) ctx.lineTo(x, wy(x, 0)); ctx.lineTo(w + 5, y0 + 240); ctx.lineTo(-5, y0 + 240); ctx.closePath();
    ctx.fillStyle = g; ctx.fill(); ctx.lineWidth = 3; ctx.strokeStyle = OUT; ctx.stroke();
    ctx.beginPath(); for (let x = -5; x <= w + 5; x += 3) { const yy = wy(x, 7) + 7; x === -5 ? ctx.moveTo(x, yy) : ctx.lineTo(x, yy); }
    ctx.lineWidth = 3; ctx.strokeStyle = 'rgba(223,252,255,0.85)'; ctx.stroke();
    ctx.strokeStyle = 'rgba(191,246,255,0.7)'; ctx.lineWidth = 3;
    for (let i = 0; i < 6; i++) { const gx = ((i * 47 + t * 14) % (w + 40)) - 20, gy = y0 + 22 + (i % 3) * 16; ctx.beginPath(); ctx.moveTo(gx, gy); ctx.lineTo(gx + 14 + (i % 2) * 8, gy); ctx.stroke(); }
    ctx.restore();
  };
  R.box = (ctx, x, y, s, pop = 1) => {
    if (pop <= 0) return;
    ctx.save(); ctx.translate(x + 50 * s, y + 88 * s); ctx.scale(s * pop, s * pop); ctx.translate(-50, -88); ctx.lineJoin = 'round';
    pf(ctx, 'M4 18L-8 6L38 6L50 18Z', '#e8c48c'); pf(ctx, 'M96 18L108 6L62 6L50 18Z', '#d4a766');
    const g = ctx.createLinearGradient(4, 18, 96, 88); g.addColorStop(0, '#e0b373'); g.addColorStop(1, '#b5813f');
    rr(ctx, 4, 18, 92, 70, 4); fs(ctx, g);
    ctx.fillStyle = 'rgba(29,27,46,0.15)'; ctx.fillRect(6, 20, 88, 8); ctx.fillStyle = 'rgba(240,223,182,0.9)'; ctx.fillRect(42, 20, 16, 66);
    ln(ctx, 'M14 68h18M14 77h11', OUT, 3); ln(ctx, 'M70 66l8 10l8-10M78 76V60', OUT, 3);
    rr(ctx, 66, 34, 22, 14, 2); fs(ctx, '#fff', 2.5); ln(ctx, 'M70 40h14M70 44h9', '#ff4d4d', 2);
    ctx.restore();
  };
  R.jelly = (ctx, x, y, s, bite = 0) => {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.lineJoin = 'round';
    ell(ctx, 30, 54, 24, 5); ctx.fillStyle = 'rgba(255,111,181,0.35)'; ctx.fill();
    pf(ctx, 'M30 6L54 18L30 30L6 18Z', '#ffb3dc', 3); pf(ctx, 'M6 18L30 30L30 56L6 44Z', '#ff6fb5', 3); pf(ctx, 'M54 18L30 30L30 56L54 44Z', '#e8559e', 3);
    ell(ctx, 24, 16, 8, 3); ctx.fillStyle = 'rgba(255,255,255,0.85)'; ctx.fill();
    if (bite) { ctx.save(); ctx.globalCompositeOperation = 'destination-out'; circ(ctx, 52, 14, 9); ctx.fill(); circ(ctx, 46, 8, 7); ctx.fill(); ctx.restore(); }
    ctx.restore();
  };
  R.bush = (ctx, x, y, s = 1, t = 0) => {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const w = Math.sin(t * 3) * 1.5;
    circ(ctx, 30 + w, 50, 28); fs(ctx, '#3fa66b'); circ(ctx, 110 - w, 50, 28); fs(ctx, '#3a9e62'); circ(ctx, 70, 40 + w * 0.5, 34); fs(ctx, '#57c27f');
    ctx.fillStyle = '#3a9e62'; ctx.fillRect(4, 54, 132, 30);
    ln(ctx, 'M56 24q8-6 16 0M90 46q6-4 12 0M20 40q6-4 12 0', '#9eeab8', 3);
    for (const [bx, by] of [[44, 62], [100, 66], [76, 58]]) { circ(ctx, bx, by, 4); fs(ctx, '#ff4d4d', 2); }
    ctx.restore();
  };
  R.puff = (ctx, x, y, s, a = 1) => {
    if (a <= 0) return; ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); ctx.scale(s, s);
    for (const [px, py, r] of [[0, 0, 9], [10, -4, 7], [-9, -3, 6]]) { circ(ctx, px, py, r); fs(ctx, '#fff', 2.5); }
    ctx.restore();
  };
  R.bolt = (ctx, x, y, s, a = 1) => {
    if (a <= 0) return; ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); ctx.scale(s, s); ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    ln(ctx, 'M10 0L-4 30h12L-6 64', OUT, 8); ln(ctx, 'M10 0L-4 30h12L-6 64', '#ffe066', 4); ctx.restore();
  };
  R.whale = (ctx, x, y, s, t) => {
    ctx.save(); ctx.translate(x, y + Math.sin(t * 2) * 4); ctx.scale(s, s); ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    ln(ctx, 'M110 136L104 158M190 134L196 158M150 138v18', OUT, 4);
    rr(ctx, 94, 154, 112, 24, 8); fs(ctx, '#ff7a3d'); ln(ctx, 'M98 170h104', '#d65a24', 3);
    for (const wx of [118, 140, 162, 184]) { circ(ctx, wx, 164, 5); fs(ctx, '#ffe38a', 3); }
    const fl = Math.sin(t * 8) * 4; pf(ctx, `M206 160l18 ${-4 + fl}l-4 8l4 ${8 + fl}l-18-4`, '#ffd23f', 3);
    ctx.save(); ctx.translate(266, 96); ctx.rotate(Math.sin(t * 3) * 0.15); ctx.translate(-266, -96); pf(ctx, 'M262 92L296 62L290 96L296 128Z', '#2c78b3'); ctx.restore();
    const g = ctx.createLinearGradient(0, 30, 0, 138); g.addColorStop(0, '#6cc6f0'); g.addColorStop(1, '#2c78b3');
    pf(ctx, 'M30 90C30 40 110 20 190 30C250 38 280 70 270 100C262 128 200 140 140 138C80 136 30 124 30 90Z', g);
    pf(ctx, 'M38 102C80 124 200 130 264 104C250 128 200 140 140 138C80 136 44 124 38 102Z', '#e8f6fd');
    ln(ctx, 'M70 116q60 14 150 2M80 124q60 10 130 2', '#a9d6ee', 3); ln(ctx, 'M70 46q40-20 100-16', 'rgba(168,226,255,0.8)', 5);
    const bl = (t % 3.1) < 0.12;
    if (bl) ln(ctx, 'M64 80h16', OUT, 4); else { circ(ctx, 72, 80, 8); fs(ctx, OUT); dot(ctx, 74.5, 77, 2.8, '#fff'); }
    dot(ctx, 80, 96, 6, 'rgba(255,158,207,0.8)'); ln(ctx, 'M44 98q12 8 26 4', OUT, 4);
    ctx.save(); ctx.translate(166, 108); ctx.rotate(Math.sin(t * 3 + 1) * 0.2); ctx.translate(-166, -108); pf(ctx, 'M150 112Q168 142 196 128Q178 116 166 108Z', '#2c78b3'); ctx.restore();
    rr(ctx, 150, 12, 9, 22, 0); fs(ctx, '#9aa6b2');
    ell(ctx, 154.5, 11, 34 * Math.abs(Math.cos(t * 18)) + 3, 5); fs(ctx, '#ffd166');
    ctx.restore();
  };
  // storm wall: side -1 covers the left of edgeX, +1 the right of edgeX (frame units)
  R.stormWall = (ctx, edgeX, side, t, seed = 0, flash = 0) => {
    ctx.save(); ctx.lineJoin = 'round';
    const ex = (y) => edgeX + side * -(7 * Math.sin(y * 0.045 + t * 2.1 + seed) + 4 * Math.sin(y * 0.11 - t * 3.3 + seed * 2));
    const far = side < 0 ? -40 : 220;
    const g = ctx.createLinearGradient(edgeX, 0, edgeX + side * 110, 0);
    g.addColorStop(0, '#4a56b8'); g.addColorStop(0.35, '#2b3470'); g.addColorStop(1, '#0f1330');
    ctx.beginPath(); ctx.moveTo(far, -20); for (let y = -20; y <= 340; y += 8) ctx.lineTo(ex(y), y); ctx.lineTo(far, 340); ctx.closePath();
    ctx.fillStyle = g; ctx.fill();
    for (let i = 0; i < 18; i++) { const y = i * 20 - 10 + ((t * 8 + seed * 5) % 20); const r = 11 + 4 * Math.sin(i * 1.7 + seed); circ(ctx, ex(y) + side * 2, y, r); ctx.fillStyle = '#3a4590'; ctx.fill(); ctx.lineWidth = 3; ctx.strokeStyle = OUT; ctx.stroke(); }
    ctx.beginPath(); for (let i = 0; i < 18; i++) { const y = i * 20 - 10 + ((t * 8 + seed * 5) % 20); const r = 11 + 4 * Math.sin(i * 1.7 + seed); const cx2 = ex(y) + side * 2; ctx.moveTo(cx2 + r * 0.78 * Math.cos(side < 0 ? -0.6 : 2.7), y + r * 0.78 * Math.sin(side < 0 ? -0.6 : 2.7)); ctx.arc(cx2, y, r * 0.78, side < 0 ? -0.6 : 2.7, side < 0 ? 0.4 : 3.7); }
    ctx.lineWidth = 2.5; ctx.strokeStyle = 'rgba(154,168,255,0.8)'; ctx.stroke();
    ctx.strokeStyle = 'rgba(107,120,200,0.8)'; ctx.lineWidth = 3;
    for (let i = 0; i < 5; i++) { const y = ((i * 70 + t * 20) % 380) - 30, x = edgeX + side * (30 + (i % 3) * 18); ctx.beginPath(); ctx.arc(x, y, 14 + (i % 2) * 6, 0.2 + t, 2.2 + t); ctx.stroke(); }
    ctx.strokeStyle = 'rgba(188,198,255,0.6)'; ctx.lineWidth = 2;
    for (let i = 0; i < 16; i++) { const yy = ((i * 37 + t * 260) % 360) - 20, xx = edgeX + side * (8 + ((i * 23) % 70)); ctx.beginPath(); ctx.moveTo(xx, yy); ctx.lineTo(xx - 4, yy + 12); ctx.stroke(); }
    const fk = Math.floor(t * 5 + seed * 3);
    if (U.hash(fk, seed) > 0.78 || flash > 0) R.bolt(ctx, edgeX + side * (28 + U.hash(fk, 2) * 30), 30 + U.hash(fk, 3) * 200, 0.9 + flash * 0.5, 1);
    ctx.restore();
  };

  // comic sound-effect word
  R.sfx = (ctx, str, x, y, size, fill, rot = 0, k = 1, align = 'left') => {
    if (k <= 0) return;
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(k, k);
    ctx.font = `${size}px "Russo One", Inter, sans-serif`; ctx.textAlign = align; ctx.textBaseline = 'alphabetic';
    ctx.lineJoin = 'round'; ctx.lineWidth = size * 0.2; ctx.strokeStyle = OUT; ctx.strokeText(str, 0, 0); ctx.fillStyle = fill; ctx.fillText(str, 0, 0);
    ctx.restore();
  };
  R.label = (ctx, str, x, y, size, fill, align = 'center', weight = 700) => {
    ctx.save(); ctx.font = `${weight} ${size}px Inter, sans-serif`; ctx.textAlign = align; ctx.fillStyle = fill; ctx.fillText(str, x, y); ctx.restore();
  };

  globalThis.R = R;
})();
