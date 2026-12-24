/** Pages of ground by the graphics card's own text, run on the processor: body/make.wgsl through tools/wgsl-twin.mjs. */
import makeWgsl from '../../src/shaders/photometric/body/make.wgsl?raw';
import { CELLS, STORE } from '../../src/photometric/body/land/cube';
import { ACROSS, MARGIN, UNIT, firstState, gradients, makeJob, wholeLevel, type MakeJob } from '../../src/photometric/body/land/make';
import type { World } from '../../src/photometric/body/land/relief';
// @ts-expect-error - a tool in plain JavaScript
import { twinOf } from '../../tools/wgsl-twin.mjs';

export interface TwinState { height: number; rough: number; age: number; rock_a: number; rock_b: number; share_b: number; cover: number; grain: number; cover_kind: number; open: number; broken: number; iron: number; drained: number }
export interface TwinSkin { share: number[]; loose: number; cover: number[]; slopes: number }
interface Text { bind(o: object): void; list_craters(o: number, cell: number[]): void; fold_before(i: number, j: number): void; slope_before(i: number, j: number): void; tile_before(i: number, j: number, total: number): void; calls: Record<string, number>; refine(x: number, y: number): TwinState; state_put(slot: number, x: number, y: number, s: TwinState): void; state_at(slot: number, x: number, y: number): TwinState; skin(x: number, y: number): TwinSkin }
const PAGE = 4 * ACROSS * ACROSS;

export class TwinMaker {
  readonly text: Text;
  private readonly state = new Uint32Array(2 * PAGE); private readonly counts = new Uint32Array(1);
  private readonly states = new Map<string, Uint32Array<ArrayBuffer>>();
  craters = new Uint32Array(12 * 1024); total = 0;
  private readonly made = new Uint32Array(52544);
  constructor(readonly w: World, readonly first = wholeLevel(w.radiusM), count = false) { this.text = twinOf(makeWgsl, count) as Text; this.text.bind({ ways: gradients(), state: this.state, craters: this.craters, counts: this.counts, made: this.made, weathered: Float32Array.from(w.weathered) }); }
  begin(face: number, level: number, i: number, j: number): MakeJob {
    const job = makeJob(this.w, face, level, i, j, 0, 1);
    this.state.set(this.stateOf(face, level - 1, i >> 1, j >> 1)); this.craters.set(job.thrown); this.counts[0] = job.thrown.length / 12;
    this.text.bind({ jobs: [job] });
    for (let o = 0; o < job.octaves; o++) { const [a, b, c] = job.octave[o]!.cells; for (let z = 0; z < c; z++) for (let y = 0; y < b; y++) for (let x = 0; x < a; x++) this.text.list_craters(o, [x, y, z]); }
    this.total = Math.min(this.counts[0]!, 1024);
    for (let b = 0; b < 11; b++) for (let a = 0; a < 11; a++) { this.text.slope_before(a, b); if (a < 10 && b < 10) this.text.tile_before(a, b, this.total); }
    for (let b = 0; b < 40; b++) for (let a = 0; a < 40; a++) this.text.fold_before(a, b);
    return job;
  }
  stateOf(face: number, level: number, i: number, j: number): Uint32Array<ArrayBuffer> {
    const name = `${face}/${level}/${i}/${j}`, old = this.states.get(name);
    if (old) return old;
    let made: Uint32Array<ArrayBuffer>;
    if (level <= this.first) made = firstState(this.w, face, level, i, j);
    else {
      this.stateOf(face, level - 1, i >> 1, j >> 1);
      this.begin(face, level, i, j);
      for (let y = -MARGIN; y < ACROSS - MARGIN; y++) for (let x = -MARGIN; x < ACROSS - MARGIN; x++) this.text.state_put(1, x, y, this.text.refine(x, y));
      made = this.state.slice(PAGE);
    }
    this.states.set(name, made);
    return made;
  }
  /** What a state becomes after so many levels, always in the first quarter of a face's first page. */
  passed(own: Uint32Array<ArrayBuffer>, level: number, levels: number): Uint32Array<ArrayBuffer> {
    for (let l = level + 1; l <= level + levels; l++) {
      this.states.set(`0/${l - 1}/0/0`, own); this.begin(0, l, 0, 0);
      for (let y = -MARGIN; y < ACROSS - MARGIN; y++) for (let x = -MARGIN; x < ACROSS - MARGIN; x++) this.text.state_put(1, x, y, this.text.refine(x, y));
      own = this.state.slice(PAGE);
    }
    this.states.clear();
    return own;
  }
  /** Height, m, at the nodes -4 to 67. */
  heights(face: number, level: number, i: number, j: number): Float64Array { const s = new Int32Array(this.stateOf(face, level, i, j).buffer); return Float64Array.from({ length: ACROSS * ACROSS }, (_, k) => s[4 * k]! / UNIT); }
  /** What lies at the nodes -1 to 66. */
  skins(face: number, level: number, i: number, j: number): TwinSkin[] {
    const own = this.stateOf(face, level, i, j);
    this.text.bind({ jobs: [makeJob(this.w, face, level, i, j, 0, 1)] }); this.state.set(own, PAGE);
    return Array.from({ length: STORE * STORE }, (_, k) => this.text.skin(k % STORE - 1, Math.floor(k / STORE) - 1));
  }
}
export { CELLS };
