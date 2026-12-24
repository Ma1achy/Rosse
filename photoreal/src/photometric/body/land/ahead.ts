/**
 * Blocks of the deciding ground made ahead on a worker, so that a step seldom waits for one. A block that comes late, early or never changes
 * no answer: Footing makes what it lacks itself, with the same bits. So nothing may ask whether a block has come, only for heights.
 */
import type { BlockName, Footing } from './footing';
import type { Firm, Land } from './relief';
import type { V3 } from '../light';

/** `heights`: 81 a block, one block after the other. */
export interface BlocksJob { id: number; land: Land; radiusM: number; level: number; names: BlockName[] }
export interface BlocksMade { id: number; heights: Float64Array }
/** What is needed of a Worker; node:worker_threads can be dressed as one. */
export interface Port { postMessage(job: BlocksJob): void; onmessage: ((e: { data: BlocksMade }) => void) | null; terminate(): unknown }
export const groundWorker = (): Port => new Worker(new URL('./ahead-worker.ts', import.meta.url), { type: 'module' }) as unknown as Port;

/** Blocks a job: the first of them are back soon, and a turn of the way is answered soon. */
const BATCH = 32;
export class Ahead {
  private waits: { id: number; names: BlockName[] } | undefined; private id = 0; private place: { d: V3; reachM: number } | undefined;
  constructor(private readonly f: Footing, private readonly w: Firm, private readonly port: Port = groundWorker()) {
    port.onmessage = ({ data }) => {
      if (data.id !== this.waits?.id) return;
      this.waits.names.forEach((n, k) => f.put(n.face, n.a, n.b, data.heights.slice(81 * k, 81 * k + 81)));
      this.waits = undefined; this.ask();
    };
  }
  /** Asks for the ground within `reachM` of the place under `d`, nearest first. Call it as often as wished with where the walker will be. */
  near(d: V3, reachM: number): void { this.place = { d: [d[0], d[1], d[2]], reachM }; this.ask(); }
  /** Nothing is on its way: all that was asked for has come. */
  get idle(): boolean { return !this.waits; }
  private ask(): void {
    if (this.waits || !this.place) return;
    const names = this.f.wanted(this.place.d, this.place.reachM).slice(0, BATCH);
    if (!names.length) { this.place = undefined; return; }
    const { seed, gravity, oldestGyr, radiusM } = this.w;
    this.waits = { id: ++this.id, names };
    this.port.postMessage({ id: this.id, land: { seed, gravity, oldestGyr }, radiusM, level: this.f.level, names });
  }
  stop(): void { this.place = undefined; this.waits = undefined; this.port.terminate(); }
}
