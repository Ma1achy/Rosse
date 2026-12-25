// Draws the first engine's lens pictures off the page's thread: made once for a scene, asked again when the eye has turned.
import type { ProceduralGalaxyParams } from '../types';
import type { Camera } from './first/camera';
import type { LensAsk } from './first/lens-ask';
import { LensDrawing } from './first/lens-drawing';
import { penRows, stampRows, type Stamp } from './first/placed';
import type { FirstSheets } from './first/scene';
export interface LensSetup { params: ProceduralGalaxyParams; ask: LensAsk; sheets: FirstSheets; fill: number[] }
export interface LensRows { pens: Float32Array<ArrayBuffer>; stamps: Record<Stamp['sheet'], Float32Array<ArrayBuffer>> }
let drawing: LensDrawing | undefined, setup: LensSetup;
self.onmessage = ({ data }: MessageEvent<{ setup?: LensSetup; cam: Camera; spare: [number, number] }>) => {
  if (data.setup) { setup = data.setup; drawing = undefined; } drawing ??= new LensDrawing(setup.params, setup.ask, setup.sheets, setup.fill, data.cam);
  const p = drawing.view(data.cam, data.spare), rows: LensRows = { pens: penRows(p).rows, stamps: { dots: stampRows(p, 'dots', 64, 32, setup.fill).rows, knots: stampRows(p, 'knots', 48, 16).rows, cores: stampRows(p, 'cores', 128, 9).rows, sparks: stampRows(p, 'sparks', 64, 12).rows } };
  self.postMessage(rows, { transfer: [rows.pens, ...Object.values(rows.stamps)].map(v => v.buffer) });
};
