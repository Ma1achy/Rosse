/** Makes blocks of the deciding ground away from the frame. */
import type { BlocksJob } from './ahead';
import { blocks } from './blocks';
import { Core } from './core';

// Without WebAssembly, or without its file, TypeScript makes the same blocks more slowly.
const ready = fetch(new URL('./ground.wasm', import.meta.url)).then(r => r.ok ? r.arrayBuffer() : Promise.reject(new Error(String(r.status)))).then(b => Core.from(b)).catch(() => undefined).then(blocks);
self.onmessage = ({ data }: MessageEvent<BlocksJob>) => { void ready.then(make => { const made = make(data); self.postMessage(made, { transfer: [made.heights.buffer] }); }); };
