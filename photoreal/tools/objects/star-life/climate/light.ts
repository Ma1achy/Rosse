// node climate/light.ts SEED YEAR...  -> for each year after landing, the share of starlight left in every year up to it, as STARLIGHT for planet-climate (dimmed.patch), with cover and stage. Our Sun and its second planet as the quarry.
import { course, infection } from '../rules.ts'; import { SOL } from '../stars.ts';
const [, , seed, ...years] = process.argv, c = course(SOL, 0, Number(seed), -1, 0, 5)!;
export const share = (y: number): number => { let s = 0; for (let i = 0; i < 24; i++) s += 1 - infection(SOL, c, y + i / 24).cover; return s / 24; };
if (!years.length) for (let y = 30; y < 110; y += 1) { const i = infection(SOL, c, y); console.log(y, i.stage, i.cover.toFixed(4)); }
for (const Y of years) { const y = Number(Y), l = []; for (let k = 30; k <= y; k++) l.push(share(k).toFixed(4)); console.log(l.join(',')); }
