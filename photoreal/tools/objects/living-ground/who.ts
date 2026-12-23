// Who lives in a place: asked of ../niches, never listed. A place gives its conditions; the answer is shares by layer, turned here into the names and thicknesses `place.ts` works with.
import { execFileSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import { type World, people } from './invent.ts';
import { PLANTS } from './plants.ts';
import { HERB_WANTS } from './herbs.ts';
import { BUSHES, SPECIES } from './species.ts';
/** The place record of ../niches/src/place.rs. T: year's mean, C. F, R, N, S: water, reaction, food, salt in Ellenberg's figures. cold: coldest month. The rest 0..1 unless said there. */
export interface Asked { T: number; F: number; R?: number; N?: number; S?: number; L?: number; cold?: number; hum?: number; snow?: number; wind?: number; fire?: number; metal?: number; gyps?: number; soil?: number; npp?: number; stage?: number; rock?: number; star?: number; g?: number; imagined?: number; pool?: number }
type Row = [name: string, shape: string, share: number]; interface Said { trees: Row[]; shrubs: Row[]; herbs: Row[]; moss: Row[]; shade: { shrubs: Row[]; herbs: Row[]; moss: Row[]; fungi: Row[] }; sitters: Row[] }
const memo = new Map<string, string>(), tool = `${import.meta.dirname}/../niches/target/release/niches`;
function ask(q: Record<string, number | undefined>): unknown { const a = Object.entries(q).filter(([, v]) => v !== undefined).map(([k, v]) => `${k}=${v}`), k = a.join(' '); let r = memo.get(k); if (!r) { if (!existsSync(tool)) throw new Error('build ../niches first: cargo build --release'); r = execFileSync(tool, ['ask', ...a]).toString(); memo.set(k, r); } return JSON.parse(r); }
/** Trees, bushes and ground plants of a place, with how much of each. `wood`: share of the ground plants that must live in shade. `made`: so many more trees made from the climate by invent.ts, where the table of known kinds is short. */
export function who(c: Asked, o: { wood?: number; made?: [string, World, number, number?]; least?: number } = {}): { trees: string[]; bushes: string[]; herbs: string[]; much: Record<string, number> } {
  const s = ask({ ...c }) as Said, least = o.least ?? 0.045, w = o.wood ?? 0.5, much: Record<string, number> = {}, herbs = new Map<string, number>(), add = (rows: Row[], k: number): void => { for (const [, shape, v] of rows) if (PLANTS[shape]) herbs.set(shape, (herbs.get(shape) ?? 0) + v * k); };
  add(s.herbs, 1 - w); add(s.shade.herbs, w); add(s.moss, 0.6 * (1 - w)); add(s.shade.moss, 0.6 * w); add(s.shade.fungi, 0.3 * w);
  const trees: string[] = []; for (const [, shape, v] of s.trees) if (v >= least && SPECIES[shape]) for (let i = 0; i < Math.max(1, Math.round(v * 5)); i++) trees.push(shape); if (o.made) trees.push(...people(...o.made)); if (!trees.length && s.trees[0]) trees.push(s.trees[0][1]);
  const bushes = [...new Set([...s.shrubs.map(r => [r[1], r[2] * (1 - w)] as const), ...s.shade.shrubs.map(r => [r[1], r[2] * w] as const)].filter(r => r[1] >= 0.05).map(r => r[0]))]; for (const b of bushes) if (PLANTS[b] && !BUSHES[b] && !SPECIES[b]) { herbs.set(b, 0.15); }
  const list = [...herbs].filter(([, v]) => v >= 0.012).sort((a, b) => b[1] - a[1]); for (const [n, v] of list) much[n] = Math.min(4, v * list.length); if (w > 0) { list.push(['twigs', 0]); if (s.trees.some(t => ['spruce', 'pine', 'fir', 'larch'].includes(t[1]) && t[2] > 0.3)) list.push(['needles', 0]); }
  return { trees, bushes: bushes.filter(b => BUSHES[b] || SPECIES[b]), herbs: [...new Set(list.map(x => x[0]))], much };
}
/** What lives on a sea floor: warmth, depth m, food 1..9, waves 0..1. Names with a share. */
export const seabed = (T: number, depth: number, N: number, wave: number): [string, number][] => (ask({ T, sea: depth, N, wave }) as { sea: Row[] }).sea.map(r => [r[1], r[2]]);
void HERB_WANTS;
