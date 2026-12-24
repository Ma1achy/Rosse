/** Looks for good places to stand away from the frame (arrive.ts). A job holds all that the answer depends on; the suns come as their ways at even steps of the day. */
import { heightsOf, stand, type Ground, type Stand, type Sun } from './arrive';
import type { V3 } from './light';
import { world, type Land } from './land/relief';

export interface StandJob extends Omit<Ground, 'suns' | 'height'> { land: Land | null; /** of each sun, from now over a day, first and last the same place */ ways: V3[][]; lights: number[]; most: number }
/** Between two steps the way is taken straight and made of length one again: 193 steps a day are right to 0.02 degrees. */
export function sunsOf(job: Pick<StandJob, 'ways' | 'lights' | 'dayS'>): (t: number) => Sun[] {
  return t => job.ways.map((w, k) => { const x = Math.min(Math.max(t / job.dayS, 0), 1) * (w.length - 1) || 0, i = Math.min(Math.floor(x), Math.max(w.length - 2, 0)), a = w[i]!, b = w[Math.min(i + 1, w.length - 1)]!, v = [0, 1, 2].map(c => a[c]! + (b[c]! - a[c]!) * (x - i)), l = Math.hypot(...v); return { way: v.map(c => c / l) as V3, light: job.lights[k]! }; });
}
export const answer = (job: StandJob): Stand[] => stand({ ...job, suns: sunsOf(job), height: job.land ? heightsOf(world(job.land, job.radiusM), job.radiusM) : () => 0 }, job.most);
if (typeof self !== 'undefined' && 'postMessage' in self && typeof document === 'undefined') self.onmessage = ({ data }: MessageEvent<StandJob>) => { self.postMessage(answer(data)); };
