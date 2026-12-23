// Foam on the drawn sea: share covered at several footprints beside the measured law. node measure-foam.ts [view]
import { foam, foamOut } from './foam.ts';
import { done } from './pool.ts';
import { prepare, render } from './scene.ts';
import { whitecaps } from './spectrum.ts';
import { VIEWS } from './views.ts';
const v = VIEWS[process.argv[2] ?? 'gale-boat']!, s = await prepare({ ...v, layers: [], W: 160, H: 90 }, { k: 1, ss: 1 }); await render(s, v.t);
for (const l of s.foam.lv) for (const fp of [0.05, 0.5, 3, 20]) { let c = 0, f = 0; const N = 4000; for (let i = 0; i < N; i++) { foam(s.foam, l.cx + (Math.sin(i * 12.9) * 0.7) * l.half, l.cy + Math.sin(i * 78.2) * 0.7 * l.half, v.U, fp); c += foamOut.cover / N; f += foamOut.fresh / N; } console.log('half', l.half, 'fp', fp, 'cover', c.toFixed(3), 'fresh', f.toFixed(3), 'law', whitecaps(v.U).toFixed(3)); }
for (const l of s.foam.lv) { const a = Float32Array.from(l.G).sort(), q = (p: number) => a[Math.floor(a.length * p)]!.toFixed(2); console.log('G', l.half, q(0.1), q(0.5), q(0.9), q(0.99)); }
done();
