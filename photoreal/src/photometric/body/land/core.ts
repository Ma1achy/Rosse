/** The deciding ground from the Rust core (tools/objects/exact-ground) through WebAssembly: the bits of maker.ts and footing.ts in about half the time. */
import type { Firm } from './relief';
import type { V3 } from '../light';

type Raw = Record<string, (...a: number[]) => number> & { memory: WebAssembly.Memory };
export class Core {
  private constructor(private readonly x: Raw) {}
  static async from(wasm: BufferSource): Promise<Core> { return new Core((await WebAssembly.instantiate(wasm, {})).instance.exports as unknown as Raw); }
  private io(n: number): Float64Array { return new Float64Array(this.x.memory.buffer, this.x.io!(), n); }
  ground(w: Pick<Firm, 'seed' | 'gravity' | 'oldestGyr' | 'radiusM'>) {
    const { x } = this, k = x.ground_new!(w.seed, w.gravity, w.oldestGyr, w.radiusM);
    return {
      /** As Maker.block. */
      block: (face: number, a: number, b: number): Float64Array => { x.ground_block!(k, face, a, b); return this.io(81).slice(); },
      /** As Footing.at. */
      at: (d: V3): { height: number; rise: V3 } => { x.ground_at!(k, d[0], d[1], d[2]); const o = this.io(4); return { height: o[0]!, rise: [o[1]!, o[2]!, o[3]!] }; },
      free: (): void => { x.ground_free!(k); },
    };
  }
  /** One sum of tools/objects/exact-ground/cases.txt, worked out within the core: its two halves. */
  probe(world: number, kind: number, stride = 7919): [number, number] { this.x.ground_probe!(world, kind, stride); const o = this.io(2); return [o[0]!, o[1]!]; }
}
