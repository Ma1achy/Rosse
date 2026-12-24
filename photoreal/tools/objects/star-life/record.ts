// node record.ts SOL seed what ...  -> records as JSON for the drawing side. what: a year, or stage:cover (the first time that stage passes that cover)
import { course, infection } from './rules.ts'; import { SOL } from './stars.ts';
const [, , , seed, ...what] = process.argv, c = course(SOL, 0, Number(seed), -1, 0, 5)!;
const year = (w: string): number => { if (!w.includes(':')) return Number(w); const [stage, v] = w.split(':'), x = Number(v); let was = infection(SOL, c, 0).cover; for (let t = 0; t < 400; t += 0.01) { const i = infection(SOL, c, t); if (i.stage === stage && (i.cover - x) * (was - x) <= 0) return t; was = i.cover; } throw new Error('never ' + w); };
console.log(JSON.stringify({ course: { ...c, hunter: null, visit: null }, at: what.map(w => ({ year: year(w), ...infection(SOL, c, year(w)) })) }));
