/** Makes pages of ground. Each job says all that its page depends on. */
import { firstState } from './make';
import { makePage } from './page';
import { world, type Land, type World } from './relief';

/** `state`: what the finer pages are made from (make.ts) as well. */
export interface PageJob { land: Land; radiusM: number; face: number; level: number; i: number; j: number; state?: boolean }
/** The last few worlds: a planet and its moons are asked for in turn. */
const worlds = new Map<string, World>();
self.onmessage = ({ data: { id, job } }: MessageEvent<{ id: number; job: PageJob }>) => {
  const k = JSON.stringify([job.land, job.radiusM]), w = worlds.get(k) ?? world(job.land, job.radiusM);
  worlds.delete(k); worlds.set(k, w);
  if (worlds.size > 4) worlds.delete(worlds.keys().next().value!);
  const t = performance.now(), page = makePage(w, job.face, job.level, job.i, job.j, false), state = job.state ? firstState(w, job.face, job.level, job.i, job.j) : undefined;
  self.postMessage({ id, page, state, ms: performance.now() - t }, { transfer: [page.height, page.share, page.state, page.cover, page.horizon, page.rest, ...state ? [state] : []].map(x => x.buffer) });
};
