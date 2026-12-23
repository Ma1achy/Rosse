// Surface pages of planet-surfaces kept on disk, one file each, shared by every worker and run (as in ../ground.ts, but as an export).
import { mkdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs';
import { CHANNELS } from '../../planet-surfaces/height.ts';
import { STORE, bake, type Page, type Surface } from '../../planet-surfaces/pages.ts';
export function keepPages(surf: Surface, dir: string): void {
  mkdirSync(dir, { recursive: true }); const n = STORE * STORE, size = n * (1 + CHANNELS);
  surf.page = (f, level, i, j): Page => {
    const key = (j * 33554432 + i) * 6 + f; if (key === surf.lastKey && level === surf.lastLevel) return surf.last!; const memo = surf.memo[level] ??= new Map<number, Page>(); let p = memo.get(key);
    if (!p) { const file = `${dir}/${level}_${f}_${i}_${j}`;
      try { const b = readFileSync(file), a = new Float64Array(b.buffer.slice(b.byteOffset, b.byteOffset + 40)), q = new Float32Array(b.buffer.slice(b.byteOffset + 40, b.byteOffset + 40 + 4 * size)); p = { h: q.subarray(0, n), c: q.subarray(n), hi: a[0]!, lo: a[1]!, step: a[2]!, u0: a[3]!, v0: a[4]! }; }
      catch { p = bake(surf.w, f, level, i, j); surf.baked++; const q = new Float32Array(size); q.set(p.h); q.set(p.c, n); const t = `${file}.${process.pid}.${Math.random()}`; writeFileSync(t, Buffer.concat([Buffer.from(Float64Array.of(p.hi, p.lo, p.step, p.u0, p.v0).buffer), Buffer.from(q.buffer)])); renameSync(t, file); }
      if (memo.size >= 400) memo.clear(); memo.set(key, p); }
    surf.lastLevel = level; surf.last = p; surf.lastKey = key; return p;
  };
}
