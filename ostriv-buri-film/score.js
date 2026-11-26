// THE SCORE — «Острів Бурі». Single source of truth for music AND picture.
(function () {
  const node = typeof require !== 'undefined';
  const U = node ? require('./engine/util') : globalThis.U;
  const MU = node ? require('./engine/music') : globalThis.MUSIC;
  const { m, makeClock, placeBar, makeChords } = MU;

  const FPS = 30;
  const FORMAT = U.pickFormat('9:16');
  const STYLE = 'flat';
  const [W, H] = U.formatSize(FORMAT);
  const SAFE = U.safeArea(W, H);
  const WIDE = W / H > 1.2;
  const clock = makeClock({ bpm: 120, offset: 0.5 }); // 1 bar = 2 s
  const { T, BEAT } = clock;
  const DURATION = T(30) + 1.2;

  // ---------- scenes (bars) + the transition INTO each scene ----------
  const SCENES = [
    { id: 'bed', b0: 0, b1: 2, tr: 'fadeIn' },
    { id: 'gondola', b0: 2, b1: 4, tr: 'blink' },
    { id: 'skins', b0: 4, b1: 6, tr: 'whip' },
    { id: 'fall', b0: 6, b1: 8, tr: 'slideUp' },
    { id: 'box', b0: 8, b1: 10, tr: 'flash' },
    { id: 'jelly', b0: 10, b1: 12, tr: 'zoom' },
    { id: 'crab', b0: 12, b1: 14, tr: 'whip' },
    { id: 'storm', b0: 14, b1: 17, tr: 'storm' },
    { id: 'tower', b0: 17, b1: 19, tr: 'shake' },
    { id: 'faceoff', b0: 19, b1: 22, tr: 'diag' },
    { id: 'dance', b0: 22, b1: 24, tr: 'burst' },
    { id: 'swallow', b0: 24, b1: 26, tr: 'glitch' },
    { id: 'morning', b0: 26, b1: 28, tr: 'blink' },
    { id: 'phone', b0: 28, b1: 30, tr: 'slideUp' },
  ].map((s) => ({ ...s, t0: T(s.b0), t1: T(s.b1) }));

  const S = {
    night: [0, T(2)], comic: [T(2), T(14)], storm: [T(14), T(19)], faceoff: [T(19), T(22)],
    dance: [T(22), T(24)], swallow: [T(24), T(26)], morning: [T(26), T(28)], phone: [T(28), DURATION],
  };

  // ---------- events (every one is both a sound and a picture) ----------
  const ev = {
    thunderFar: T(1, 0),
    hatch: T(6, 0),          // floor opens, fall starts
    pillowPop: T(7, 0),      // pillow inflates into a parachute
    land: T(8, 0),           // hit the ground: flash
    crack: T(8, 3),          // twig cracks
    poof: T(9, 0),           // box appears
    bite: T(10, 2),
    bubble: T(11, 0),        // shield inflates
    clawOut: T(12, 2),       // the knight's hand becomes a claw
    stormIn: T(14, 0),
    bolt1: T(15, 0), bolt2: T(16, 0),
    hit: T(17, 0),           // thunder + shake
    box2: T(17, 2), box3: T(18, 0),
    split: T(19, 0),
    reveal: T(20, 2),        // "she is in pajamas too"
    burst: T(22, 0),
    glitch: T(24, 0),
    banner: T(25, 0),
    black: T(25, 3),         // storm closes: silence
    wake: T(26, 0),
    door: T(27, 0),          // mom bursts in + box poof
    buzz: [T(28, 1), T(28, 1.5), T(29, 1), T(29, 1.5)],
    end: T(30, 0),
  };
  const crabSteps = []; for (let b = 12; b < 14; b++) for (let k = 0; k < 4; k++) if (T(b, k) >= T(12, 2)) crabSteps.push(T(b, k));
  const danceSteps = []; for (let b = 22; b < 24; b++) for (let k = 0; k < 4; k++) danceSteps.push(T(b, k));

  // ---------- harmony ----------
  const { chords, chordAt } = makeChords(clock, {
    C: { notes: ['E4', 'G4', 'C5'], bass: 'C2' }, G: { notes: ['D4', 'G4', 'B4'], bass: 'G1' },
    Am: { notes: ['E4', 'A4', 'C5'], bass: 'A1' }, F: { notes: ['F4', 'A4', 'C5'], bass: 'F1' },
    Dm: { notes: ['D4', 'F4', 'A4'], bass: 'D2' }, E: { notes: ['E4', 'G#4', 'B4'], bass: 'E2' },
    Fmaj7: { notes: ['E4', 'A4', 'C5'], bass: 'F1' },
  }, [
    [0, 0, 4, 'C'], [1, 0, 4, 'Fmaj7'],
    ...[2, 6, 10].flatMap((b) => [[b, 0, 4, 'C'], [b + 1, 0, 4, 'G'], [b + 2, 0, 4, 'Am'], [b + 3, 0, 4, 'F']]),
    [14, 0, 4, 'Am'], [15, 0, 4, 'F'], [16, 0, 4, 'Dm'], [17, 0, 4, 'E'], [18, 0, 4, 'E'],
    [19, 0, 4, 'Am'], [20, 0, 4, 'F'], [21, 0, 4, 'G'],
    [22, 0, 4, 'C'], [23, 0, 2, 'F'], [23, 2, 2, 'G'],
    [24, 0, 4, 'Am'], [25, 0, 4, 'Am'],
    [26, 0, 4, 'C'], [27, 0, 4, 'Fmaj7'], [28, 0, 4, 'F'], [29, 0, 4, 'C'],
  ]);

  // ---------- melodies (8th grid) ----------
  const LULL = [['E5', 0, 2], ['G5', 2, 2], ['C6', 4, 3]];
  const LULL2 = [['B5', 0, 2], ['A5', 2, 2], ['G5', 4, 4]];
  const HOOK = {
    a: [['C5', 0, 1], ['E5', 1, 1], ['G5', 2, 1], ['E5', 3, 1], ['C6', 4, 2], ['G5', 6, 1], ['E5', 7, 1]],
    b: [['D5', 0, 1], ['G5', 1, 1], ['B5', 2, 2], ['A5', 4, 1], ['G5', 5, 1], ['D5', 6, 2]],
    c: [['E5', 0, 1], ['A5', 1, 1], ['C6', 2, 1], ['A5', 3, 1], ['E5', 4, 2], ['C5', 6, 2]],
    d: [['F5', 0, 2], ['E5', 2, 1], ['D5', 3, 1], ['C5', 4, 3]],
  };
  const lullaby = [...placeBar(clock, LULL, 0), ...placeBar(clock, LULL2, 1)];
  const morningBox = [...placeBar(clock, LULL, 26), ...placeBar(clock, LULL2, 27), { t: T(29), dur: 2, midi: m('C6') }];
  const hook = [];
  for (const b of [4, 8, 12]) hook.push(...placeBar(clock, HOOK.a, b), ...placeBar(clock, HOOK.b, b + 1));
  for (const b of [6, 10]) hook.push(...placeBar(clock, HOOK.c, b), ...placeBar(clock, HOOK.d, b + 1));
  const danceBrass = [...placeBar(clock, HOOK.a, 22), ...placeBar(clock, HOOK.b, 23)];
  const stormLine = [['A3', 0, 4], ['C4', 4, 4]];
  const strings = [...placeBar(clock, stormLine, 14), ...placeBar(clock, [['F3', 0, 4], ['A3', 4, 4]], 15), ...placeBar(clock, [['D4', 0, 8]], 16),
    ...placeBar(clock, [['E4', 0, 8]], 17), ...placeBar(clock, [['G#3', 0, 8]], 18)];

  // ---------- subtitles ----------
  const sub = (b0, b1, text) => ({ t: typeof b0 === 'number' ? b0 : T(...b0), end: typeof b1 === 'number' ? b1 : T(...b1), text });
  const subtitles = [
    sub([0, 1], [1, 3.6], 'Що, якщо ти заснув… а прокинувся всередині гри?'),
    sub([2, 0.6], [3, 0], 'Ти в гондолі летючого кита.'),
    sub([3, 0], [3, 3.7], 'Поруч акула в худі й кактус в окулярах. А ти в піжамі.'),
    sub([4, 0.6], [5, 0], 'У всіх легендарні скіни.'),
    sub([5, 0], [5, 3.7], 'А твій скін — «Піжама». Звичайний.'),
    sub([6, 0.6], [7, 0], 'Парашута нема.'),
    sub([7, 0], [7, 3.7], 'Зате є подушка. І тут вона вміє літати.'),
    sub([8, 0.6], [9, 0], 'Тут свої правила.'),
    sub([9, 0], [9, 3.7], 'Злякався? Ти вже сидиш у коробці.'),
    sub([10, 0.6], [11, 0], 'Хочеш їсти? Кусни желейний кубик —'),
    sub([11, 0], [11, 3.7], 'і ти в бульбашці, яку не проб’є навіть ракета.'),
    sub([12, 0.6], [13, 0], 'Бачиш ворога? Руки стають клешнями,'),
    sub([13, 0], [13, 3.7], 'а ноги самі танцюють Танець Краба.'),
    sub([14, 0.6], [15, 2], 'А потім приходить Буря.'),
    sub([15, 2], [16, 2], 'Стіна з хмар і блискавок, яка з’їдає острів.'),
    sub([16, 2], [16, 3.8], 'Наздожене — і ти не прокинешся.'),
    sub([17, 0.6], [18, 0], 'Ти тікаєш, будуєш, панікуєш.'),
    sub([18, 0], [18, 3.7], '1 HP. Залишились двоє: ти… і ще хтось.'),
    sub([19, 0.6], [20, 2], 'Але вона теж у піжамі.'),
    sub([20, 2], [21, 2], 'У піжамах тут тільки ті, хто справді заснув.'),
    sub([21, 2], [21, 3.8], 'Усі в скінах — боти.'),
    sub([22, 0.6], [23, 3.7], 'Тому ви робите єдине, що має сенс.'),
    sub([24, 0.6], [25, 3], 'Буря накриває обох. І гра не знає, що з цим робити.'),
    sub([26, 0.8], [27, 0], 'Ти прокидаєшся. Це був лише сон…'),
    sub([27, 1], [27, 3.7], 'Майже.'),
    sub([28, 0.6], [29, 3.8], 'А що б зробив ТИ в цій Бурі? Пиши в коментарях!'),
  ];

  const markers = {
    land: { t: ev.land, sync: 'av' }, poof: { t: ev.poof, sync: 'av' }, bubble: { t: ev.bubble, sync: 'av' },
    stormIn: { t: ev.stormIn, sync: 'av' }, bolt1: { t: ev.bolt1, sync: 'av' }, hit: { t: ev.hit, sync: 'av' },
    split: { t: ev.split, sync: 'av' }, burst: { t: ev.burst, sync: 'av' }, glitch: { t: ev.glitch, sync: 'av' },
    door: { t: ev.door, sync: 'av' }, end: { t: ev.end, sync: 'av' },
  };

  const SCORE = { FPS, FORMAT, STYLE, W, H, SAFE, WIDE, DURATION, clock, T, BEAT, S, m, chords, chordAt, SCENES, ev, crabSteps, danceSteps,
    lullaby, morningBox, hook, danceBrass, strings, subtitles, markers };
  if (node) module.exports = SCORE; else globalThis.SCORE = SCORE;
})();
