import { Space } from '../../../src/solid/space';
import { STILL, STAND, step, visitor } from '../../../src/solid/visitor';
import { add, dot, len, mul, unit, sub, type V3 } from '../../../src/solid/vec';
import { nodeAt, direction } from '../../../src/photometric/body/land/cube';
import { compass } from './worlds';
const mid = unit([0.4, 0.55, 0.5]), R = 6.371e6, [E] = compass(mid);
const f = (x: number) => Math.max(-0.15 * x, -9);
const relief = { radiusM: R, most: 60, least: -9, top: () => 60, block: 1 as const, water: () => 0, heights: (face: number, level: number, x0: number, y0: number) => new Float64Array([f(dot(direction(face, nodeAt(level, x0), nodeAt(level, y0)), E) * R)]) };
const w = { space: new Space({ relief }), gravity: 9.81 }, v = visitor(add(mul(mid, R + STAND + 1), mul(E, -6)), E);
for (let k = 0; k < 13000; k++) { if (k === 5280) { v.ahead = mul(v.ahead, -1); v.top = unit(v.eye); } step(w, v, { ...STILL, ...(k < 3600 ? { ahead: 1 } : k < 5280 ? { crouch: true } : k < 6360 ? { jump: true } : { ahead: 1 }) }); if (k % 400 === 0) console.log((k / 120).toFixed(1), 'x', dot(sub(v.eye, mul(mid, R)), E).toFixed(2), 'alt', (len(v.eye) - R).toFixed(3), 'on', v.on, 'swims', v.swims, 'high', v.high.toFixed(2), 'v', len(v.v).toFixed(2), v.stands, "under", v.under); }
