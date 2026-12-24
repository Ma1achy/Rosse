/**
 * A session that can be flown again: where it began, then what was asked for, by step, written only when it changes (docs/clock.md). It holds
 * actions and not keys, so it stays the same when keys are changed. A full mark every ten seconds lets a jump begin near its end.
 */
import type { CameraState } from '../rosse-core/camera';
import { ACTIONS, action, isAmount, type ActionId } from './actions';
import { AMOUNT, LEVEL, NOTHING, STEPS, isSaid, type Said } from './hands';
import { Pilot, type PilotState, type World } from './pilot';

export interface Track { version: 1; steps: number; said: [step: number, said: Said][]; marks: { step: number; camera: CameraState; pilot: PilotState }[] }
const EVERY = 10 * STEPS;
/** The same thing is asked for as in the step before: levels are held; amounts and strokes are written each time. */
const held = (a: Said, b: Said) => !a.struck.length && !b.struck.length && !a.at && !b.at && JSON.stringify([a.axes, a.pairs, a.held]) === JSON.stringify([b.axes, b.pairs, b.held]);

export class Recorder {
  readonly track: Track = { version: 1, steps: 0, said: [], marks: [] };
  private was: Said = NOTHING;
  constructor(camera: CameraState, pilot: PilotState) { this.mark(camera, pilot); }
  private mark(camera: CameraState, pilot: PilotState) { this.track.marks.push(structuredClone({ step: this.track.steps, camera, pilot })); }
  /** After each step, with the camera as it is then. */
  add(s: Said, camera: CameraState, pilot: PilotState): void {
    const n = this.track.steps++;
    if (!held(s, this.was)) { this.track.said.push([n, s]); this.was = s; }
    if (this.track.steps % EVERY === 0) this.mark(camera, pilot);
  }
}
/** What was asked for in step n. */
export function saidAt(t: Track, n: number): Said {
  let a = 0, b = t.said.length; while (a < b) { const m = (a + b) >> 1; if (t.said[m]![0] <= n) a = m + 1; else b = m; }
  return t.said[a - 1]?.[1] ?? NOTHING;
}
/** The camera after `steps` steps, from the last mark before it. `each` sees it after every one of them. */
export function replay(t: Track, world: World = {}, steps = t.steps, each?: (c: CameraState, step: number) => void, from = [...t.marks].reverse().find(m => m.step <= steps)!): CameraState {
  const camera = structuredClone(from.camera), pilot = new Pilot(world); pilot.state = structuredClone(from.pilot);
  for (let n = from.step; n < steps; n++) { const s = saidAt(t, n); pilot.step(camera, s); each?.(camera, n + 1); }
  return camera;
}
export const quiet = (t: Track) => !t.said.some(([, s]) => isSaid(s));

/** As text: whole numbers of the units things are rounded to, so nothing is lost and little is written. */
type Row = [gap: number, moves: (string | number)[], struck?: string, held?: string, at?: readonly [number, number]];
export function write(t: Track): string {
  let was = 0;
  const said = t.said.map(([n, s]): Row => {
    const moves: (string | number)[] = [], unit = (id: string) => isAmount(action(id as ActionId)) ? AMOUNT : LEVEL;
    for (const [id, x] of Object.entries(s.axes)) moves.push(id, x * unit(id));
    for (const [id, [x, y]] of Object.entries(s.pairs)) moves.push(id, x * unit(id), y * unit(id));
    const row: Row = [n - was, moves, s.struck.join(' '), s.held.join(' ')]; was = n; if (s.at) row.push(s.at);
    return row;
  });
  return JSON.stringify({ rosse: 'flight', ...t, said });
}
export function read(text: string): Track {
  const d = JSON.parse(text) as Omit<Track, 'said'> & { rosse?: string; said: Row[] };
  if (d.rosse !== 'flight' || d.version !== 1 || !Array.isArray(d.said) || !d.marks?.length) throw new RangeError('Not a flight of this kind');
  const known = new Map(ACTIONS.map(a => [a.id as string, a])), ids = (s = '') => s.split(' ').filter(i => known.has(i)) as ActionId[]; let n = 0;
  return { version: 1, steps: d.steps, marks: d.marks, said: d.said.map(([gap, moves, struck, held, at]) => {
    const axes: Said['axes'] = {}, pairs: Said['pairs'] = {};
    for (let i = 0; i < moves.length;) {
      const a = known.get(String(moves[i++])); if (!a) throw new RangeError('An action this version does not have');
      const u = isAmount(a) ? AMOUNT : LEVEL, next = () => Number(moves[i++]) / u;
      if (a.kind === 'pair') pairs[a.id] = [next(), next()]; else axes[a.id] = next();
    }
    return [n += gap, { axes, pairs, struck: ids(struck), held: ids(held), ...(at ? { at } : {}) }];
  }) };
}
