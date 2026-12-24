import test from 'node:test'; import assert from 'node:assert/strict'; import { execFileSync } from 'node:child_process';
import { apart, frame, grain, inside, place, type V3 } from '../address.ts'; import { hash, u01, sin, exp, ln } from '../num.ts'; import { auto, contrast, INSTRUMENTS, LIVING, lightLimit, SOLID } from '../instrument.ts'; import { coast, diffusion, jostle, swim } from '../motion.ts'; import { LADDER } from '../ladder.ts';
const PC = 3.0856775814913673e16, AU = 149597870700;
// a planet in a galaxy at 1.4 thousand million parsecs, a grain on it, a cell of its crystal, an atom
const turn = (a: number): number[] => [Math.cos(a), Math.sin(a), 0, -Math.sin(a), Math.cos(a), 0, 0, 0, 1];
const universe = frame('universe', null, PC), galaxy = frame('galaxy', universe, 1000 * PC, [812, -1077, 341], 1e6, [213456.789, -98765.4321, 5.5], turn(.7)), system = frame('system', galaxy, AU, [0, 0, 0], 1, [7.912345678901234, -2.1, .013], turn(1.1)), body = frame('body', system, 1000, [0, 0, 0], 1, [1.0123456789, .3, 0], turn(2.2)), page = frame('page', body, 1, [6370123, -211, 87], 0.001, [0, 0, 0], turn(.3)), stone = frame('grain', page, 1e-6, [512, 77, -9], .0004, [1.7e-5, 2.2e-5, 0], turn(.9)), lattice = frame('lattice', stone, 1e-10, [0, 0, 0], 1, [0, 0, 0], turn(.4));
test('a camera a nanometre from an atom on a planet in a far galaxy: exact to far under a proton', () => {
  const cell: V3 = [412345, -98765, 201234], a = 4.9137, atom = place(lattice, [2.308, 0, 0], cell, a), eye = place(lattice, [2.308, 0, 10], cell, a); const d = apart(eye, atom); assert.equal(d.frame.id, 'lattice'); assert.deepEqual(d.v.map(x => x * 1e10), [0, 0, -10]);
  const near = place(lattice, [2.308 + 1e-8, 0, 10], cell, a); const e = apart(eye, near).v[0]; assert.ok(Math.abs(e - 1e-18) < 1e-25, `a step of 1e-18 m is kept: ${e}`);
  // the same through one flat double, for contrast: at 1.4 Gpc the smallest step is thousands of millions of metres
  const flat = 1.4e9 * PC; assert.ok(flat * 2 ** -52 > 1e9); assert.ok(grain(lattice, 1e7) < 1e-18);
});
test('frames: up to the common one and no further, both ways round', () => {
  const s2 = frame('grain2', page, 1e-6, [513, 77, -9], .0004, [0, 0, 0], turn(2)), l2 = frame('lattice2', s2, 1e-10); const p = place(lattice, [100, 0, 0]), q = place(l2, [0, 50, 0]); const d = apart(p, q), e = apart(q, p); assert.equal(d.frame.id, 'page'); d.v.forEach((x, i) => assert.ok(Math.abs(x + e.v[i]!) < 1e-19)); assert.ok(Math.abs(d.v[0] - 3.83e-4) < 1e-5);
  const w = inside(place(stone, [12.5, -3, 4]), lattice), b = apart(place(stone, [12.5, -3, 4]), w).v; b.forEach(x => assert.ok(Math.abs(x) < 1e-20));
});
test('the hash gives the same bits in TypeScript, Python and C++', () => {
  const w = [[1, 2, 3], [-5, 0, 77], [2147483647, -2147483648, 9], [11, 0, 0]]; const want = w.map(v => hash(...v)); const dir = new URL('..', import.meta.url).pathname;
  const py = execFileSync('python3', ['-c', `import sys;sys.path.insert(0,${JSON.stringify(dir)});from matter import h32;print(*[h32(*w) for w in ${JSON.stringify(w)}])`]).toString().trim().split(' ').map(Number); assert.deepEqual(py, want);
  const src = `#include "z.h"\nint main(){${w.map(v => `printf("%u ",hash((int)${v[0]}LL,(int)${v[1]}LL,(int)${v[2]}LL));`).join('')}}`; const exe = `${dir}draw/bin/h`; execFileSync('g++', ['-std=c++17', '-O2', '-x', 'c++', '-I', `${dir}draw`, '-o', exe, '-', '-lpthread'], { input: src }); assert.deepEqual(execFileSync(exe).toString().trim().split(' ').map(Number), want);
});
test('our own sine, exponential and logarithm', () => { for (let i = -50; i < 50; i++) { const x = i * .37; assert.ok(Math.abs(sin(x) - Math.sin(x)) < 1e-13); assert.ok(Math.abs(exp(x) / Math.exp(x) - 1) < 1e-13); if (i > 0) assert.ok(Math.abs(ln(x) - Math.log(x)) < 1e-13); } });
test('light shows nothing under half its wave; the eye changes without a jump', () => {
  assert.ok(Math.abs(lightLimit(550e-9, 1.4) - 240e-9) < 2e-9); assert.equal(contrast(150e-9, INSTRUMENTS.light.sharp), 0); assert.ok(contrast(2e-6, INSTRUMENTS.light.sharp) > .85);
  for (const order of [SOLID, LIVING]) { let last = new Map<string, number>(); for (let L = -1; L > -18; L -= .01) { const w = auto(10 ** L, order), s = w.reduce((a, b) => a + b.w, 0); assert.ok(Math.abs(s - 1) < 1e-12); const m = new Map(w.map(x => [x.eye as string, x.w])); if (last.size) for (const k of new Set([...m.keys(), ...last.keys()])) assert.ok(Math.abs((m.get(k) ?? 0) - (last.get(k) ?? 0)) < .06); last = m; for (const x of w) if (x.w > .5 && x.eye !== 'drawn') assert.ok(10 ** L / 3024 * 60 > INSTRUMENTS[x.eye].best, `${x.eye} is asked for more than it can show at ${10 ** L}`); } }
});
test('small things do not coast, and jostle as heat says', () => {
  assert.ok(coast(.5e-6, 30e-6) < 2e-11); assert.ok(Math.abs(diffusion(.5e-6) * 1e12 - .43) < .02); const D = diffusion(.5e-6); let s = 0; const n = 3000, dt = .25; for (let i = 0; i < n; i++) { const t = i * 7.31; const a = jostle(5, 1, t, D) - jostle(5, 1, t + dt, D); s += a * a; } assert.ok(Math.abs(s / n / (2 * D * dt) - 1) < .2, `mean square step ${s / n / (2 * D * dt)}`);
});
test('any moment by waiting, jumping or going back: the same bits; speed ends with the push', () => {
  const T = [0, 3.3, 71.25, 1000.125, 3.3]; const A = T.map(t => swim('rod', 9, t)), B = [...T].reverse().map(t => swim('rod', 9, t)).reverse(); assert.deepEqual(A, B); for (let i = 0; i < 400; i++) { const t = i * .031, a = swim('whip', 4, t), b = swim('whip', 4, t + 1e-6); assert.ok(Math.hypot(a.p[0] - b.p[0], a.p[1] - b.p[1]) < 3e-8); }
});
test('the ladder has no gap, no overlap and no made-up photograph', () => {
  assert.equal(LADDER[0]!.from, .1); assert.equal(LADDER.at(-1)!.to, 1e-18); for (let i = 1; i < LADDER.length; i++) assert.equal(LADDER[i]!.from, LADDER[i - 1]!.to); for (const s of LADDER) if (s.to < 5e-10) assert.equal(s.eye, 'drawn'); assert.ok(LADDER.every(s => s.hand.length > 10));
});
void u01;
