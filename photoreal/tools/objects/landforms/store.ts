// Maps made once and kept on disk, shared by all drawing workers.
import { existsSync, mkdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs';
const DIR = new URL('.cache/', import.meta.url).pathname;
export const made: Record<string, number> = {};
export function keep(name: string, make: () => Float32Array): Float32Array {
  const p = `${DIR}${name}.f32`; if (existsSync(p)) { const b = readFileSync(p); return new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)); }
  const t = performance.now(), a = make(); mkdirSync(DIR, { recursive: true }); writeFileSync(`${p}.${process.pid}`, new Uint8Array(a.buffer, a.byteOffset, a.byteLength)); renameSync(`${p}.${process.pid}`, p); made[name] = (performance.now() - t) / 1000; console.log(`made ${name} in ${made[name]!.toFixed(1)} s`); return a;
}
