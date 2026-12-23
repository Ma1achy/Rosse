// Grown skeletons and baked skins kept on disk between runs. Off unless a folder is named: `keepIn(dir)`. The key holds the numbers asked for and the code that answers, so a stored thing is only a cache.
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs';
import { deserialize, serialize } from 'node:v8';
let dir = '', code = '';
export function keepIn(d: string): void { dir = d; mkdirSync(d, { recursive: true }); const h = createHash('sha1'); for (const f of ['grow.ts', 'species.ts', 'flora.ts', 'invent.ts', 'bark.ts', 'leaf.ts', 'levels.ts', 'gains.json']) h.update(readFileSync(`${import.meta.dirname}/${f}`)); code = h.digest('hex'); }
export function kept<T>(kind: string, key: () => string, make: () => T): T { if (!dir) return make(); const f = `${dir}/${kind}-${createHash('sha1').update(code + key()).digest('hex').slice(0, 24)}`; if (existsSync(f)) return deserialize(readFileSync(f)) as T; const v = make(), t = `${f}.${process.pid}`; writeFileSync(t, serialize(v)); renameSync(t, f); return v; }
/** Numbers of a record, with the text of its functions. */
export const print = (v: unknown): string => JSON.stringify(v, (_, x: unknown) => typeof x === 'function' ? String(x) : x);
