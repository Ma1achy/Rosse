// Grown things kept on disk between runs, when KEEP names a folder: a cache made from seeds, safe to throw away. Without KEEP nothing is stored.
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs';
import { deserialize, serialize } from 'node:v8';
/** Everything a species is, its functions too. */
export const spell = (o: unknown): string => JSON.stringify(o, (_k, v) => typeof v === 'function' ? String(v) : v as unknown);
export function keep<T>(key: string, make: () => T): T { const d = process.env.KEEP; if (!d) return make(); const f = `${d}/${createHash('sha1').update(key).digest('hex')}`; if (existsSync(f)) return deserialize(readFileSync(f)) as T; const v = make(); mkdirSync(d, { recursive: true }); writeFileSync(`${f}.${process.pid}`, serialize(v)); renameSync(`${f}.${process.pid}`, f); return v; }
