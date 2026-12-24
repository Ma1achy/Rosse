// CPU seconds by stage for one globe and one map of each level, on one core: node stages.ts
import { Land, LEVELS, stage } from './land.ts';
import { earthSource } from './sources.ts';
import { WORLDS } from '../planet-surfaces/worlds.ts';
import { sector, su, sv, type V3 } from '../planet-surfaces/core.ts';
const land = new Land(earthSource(WORLDS.earth), +(process.argv[2] ?? 384)); console.log('globe', land.globe.N, land.globe.seconds.toFixed(1), 's'); const a = -4.35 / 57.29578, b = -37.3 / 57.29578, d: V3 = [Math.cos(b) * Math.cos(a), Math.cos(b) * Math.sin(a), Math.sin(b)], f = sector(d), x = (su + 1) / 2, y = (sv + 1) / 2;
for (const L of LEVELS) { for (const k in stage) delete stage[k]; const m = land.map(L, f, Math.floor(x * 2 ** L), Math.floor(y * 2 ** L)); console.log('level', L, m.dx.toFixed(1), 'm, total', m.seconds.toFixed(1), 's', Object.entries(stage).map(([k, v]) => `${k} ${(v / 1000).toFixed(2)}`).join(', ')); }
