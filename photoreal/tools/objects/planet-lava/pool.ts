// Runs an exported function of a module over 0..n on worker threads. Maps are shared memory, so nothing is copied.
import { Worker, isMainThread, parentPort } from 'node:worker_threads';
const THREADS = +(process.env.THREADS ?? 4); let free: Worker[] = [], all: Worker[] = [];
/** module: import.meta.url of the caller; fn(args, i0, i1) must only depend on its arguments. */
export async function parfor(module: string, fn: string, args: unknown, n: number, chunk = Math.max(1, Math.ceil(n / 64))): Promise<void> {
  if (!all.length) free = all = Array.from({ length: THREADS }, () => new Worker(new URL(import.meta.url)));
  let next = 0; await Promise.all(all.map(w => new Promise<void>((ok, bad) => {
    const give = () => { if (next < n) { const a = next; next += chunk; w.postMessage({ i0: a, i1: Math.min(n, a + chunk) }); } else { w.off('message', give); w.off('error', bad); ok(); } };
    w.on('message', give); w.on('error', bad); w.postMessage({ module, fn, args });
  })));
}
export function done(): void { for (const w of all) void w.terminate(); all = free = []; }
if (!isMainThread) { let f: (a: unknown, i: number, j: number) => void, args: unknown; parentPort!.on('message', async m => { if (m.module) { f = (await import(m.module))[m.fn]; args = m.args; } else f(args, m.i0, m.i1); parentPort!.postMessage(0); }); }
