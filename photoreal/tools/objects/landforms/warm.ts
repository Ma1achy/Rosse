// Makes the stored squares ahead of drawing: node warm.ts name [picture.png]
import { REGIMES, ripples, square } from './dunes.ts'; import { lit } from './shade.ts';
const k = process.argv[2]!, p = process.argv[3]; if (k === 'ripples') { const t = ripples(); if (p) lit(t.lv[0]!, t.n, t.dx, p); } else if (REGIMES[k]) { const q = square(k); if (p) lit(q.h, q.n, q.dx, p); const z = q.h.slice().sort(), c = z.filter(x => x > 0.15).length / z.length; console.log(k, 'top', z.at(-1)!.toFixed(1), 'm; covered', c.toFixed(2)); }
