import { Space } from '../../../src/solid/space';
import { STILL, STAND, step, visitor } from '../../../src/solid/visitor';
import { len, mul, unit } from '../../../src/solid/vec';
import { compass } from './worlds';
import { live } from './paths';
const mid = unit([0.4, 0.55, 0.5]), R = 3.3895e6, s = new Space(live()), w = { space: s, gravity: 3.71 }, v = visitor(mul(mid, R + s.ground.height(mid) + STAND + 0.1), compass(mid)[1]);
const t: number[] = [];
for (let k = 0; k < 120 * 30; k++) { const m = s.ground.made, a = performance.now(); if (k % 60 === 0) for (const b of s.ground.wanted(unit(v.eye), 6)) s.ground.accept(b.face, b.a, b.b, s.contents.relief.heights(b.face, s.ground.level, 8 * b.a, 8 * b.b, 8)); const b = performance.now(); step(w, v, { ...STILL, ahead: 1 }); t.push(performance.now() - b); if (s.ground.made > m) console.log((k / 120).toFixed(2), 'blocks', s.ground.made - m, 'ms', (b - a).toFixed(1)); }
t.sort((a, b) => a - b); console.log('median step', t[1800]!.toFixed(4), '99 %', t[3564]!.toFixed(3), 'most', t[3599]!.toFixed(2), 'over', (len(v.eye) - R - s.ground.height(unit(v.eye))).toFixed(3));
const D = visitor(mul(mid, R + 2e6), mul(mid, -1), 'fly'); let worst = 0, sum = 0; for (let k = 0; k < 1200; k++) { const a = performance.now(); step(w, D, { ...STILL, ahead: 1 }); const m = performance.now() - a; sum += m; worst = Math.max(worst, m); } console.log('dive: mean', (sum / 1200).toFixed(3), 'worst', worst.toFixed(1), 'over', len(D.eye) - R - s.ground.height(unit(D.eye)));
