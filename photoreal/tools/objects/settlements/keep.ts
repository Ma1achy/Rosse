// A region grown once to its last year and kept on disk. Everything in it carries its year, so any earlier year is read from the same record. The key is the code and the people that made it: change either and it grows again.
import { createHash } from 'node:crypto'; import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'; import { deserialize, serialize } from 'node:v8';
import { Solved } from '../living-places/land.ts'; import { Coast } from './coast.ts'; import { Fields } from './fields.ts'; import { Index } from './geo.ts'; import { World } from './history.ts'; import { Region, SETTINGS } from './land.ts'; import { Sites } from './places.ts'; import { Towns } from './towns.ts'; import { Net } from './ways.ts';
const HOME = process.env.KEEP ? `${process.env.KEEP}/towns` : `${import.meta.dirname}/out`, PARTS = ['geo', 'land', 'ways', 'places', 'fields', 'history', 'towns', 'coast'];
export const LAST: Record<string, number> = { bay: 2020, dry: 1700, wet: 1700 };
export function grown(land: string, who = SETTINGS[land]!.people): Towns {
  const h = createHash('sha256'); for (const p of PARTS) h.update(readFileSync(`${import.meta.dirname}/${p}.ts`)); h.update(readFileSync(`${import.meta.dirname}/records/${who}.json`)); const f = `${HOME}/${land}-${who}-${h.digest('hex').slice(0, 12)}.bin`;
  if (!existsSync(f)) { const T = new Towns(new World(land, who)); T.to(LAST[land] ?? 1700); mkdirSync(HOME, { recursive: true }); writeFileSync(f, serialize(T)); return T; }
  const T = deserialize(readFileSync(f)) as Towns, as = (o: unknown, c: { prototype: object }) => { if (o) Object.setPrototypeOf(o, c.prototype); }; as(T, Towns); as(T.W, World); as(T.W.R, Region); as(T.W.R.S, Solved); as(T.W.R.near, Index); as(T.W.net, Net); as(T.W.net.ix, Index); as(T.W.fields, Fields); as(T.W.fields.ix, Index); as(T.W.sites, Sites); as(T.coast, Coast); as(T.ix, Index); as(T.sx, Index); return T;
}
