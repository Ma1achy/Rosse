// How far things move: node check-wind.ts
import { Breeze, answer, lean, swayHz } from './sway.ts';
const b = new Breeze({ mean: 7, size: 60, cell: 5 }), t0 = performance.now(), r: string[] = []; const W = (x: number, y: number, t: number) => b.at(x, y, t);
for (let t = 0; t < 9; t += 0.75) { const w = b.at(0, 0, t), a = answer(W, 0, 0, t, swayHz(0.9, 20), 0.09), l = lean(W, 0, 0, t, 0.5); r.push(`${t.toFixed(2)}  wind ${w.map(v => v.toFixed(1))}  trunk ${a.map(v => v.toFixed(1))}  grass ${l.map(v => v.toFixed(2))}`); } console.log(r.join('\n'), '\n', (performance.now() - t0 | 0) + ' ms', swayHz(0.9, 20).toFixed(2), 'Hz oak; left', b.left.toFixed(2));
