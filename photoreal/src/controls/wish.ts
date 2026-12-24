/**
 * What the visitor on foot is asked for (solid/visitor.ts on cloud/solid-ground), one step of 1/120 s from one `Said`. The shape is written out
 * here, so that both can be merged in any order. It takes the place of the key and pad functions in solid/controls.ts.
 */
import { axis, pair, type Said } from './hands';

export interface Wish { ahead: number; aside: number; rise: number; /** Right and up, radians in this step. */ turn: number; tilt: number; run: boolean; jump: boolean; crouch: boolean; fly?: boolean; land?: boolean }
export function wish(s: Said, flying: boolean, cruise = false): Wish {
  const m = pair(s, 'move'), t = pair(s, 'turn'), jump = s.held.includes('jump'), crouch = s.held.includes('crouch'), change = s.struck.includes('land'), zero = (x: number) => x === 0 ? 0 : x;
  return { ahead: cruise && !m[1] ? 1 : zero(-m[1]), aside: m[0], rise: flying ? axis(s, 'rise') : Number(jump) - Number(crouch), turn: t[0], tilt: zero(-t[1]), run: s.held.includes('run'), jump, crouch, fly: change && !flying, land: change && flying };
}
