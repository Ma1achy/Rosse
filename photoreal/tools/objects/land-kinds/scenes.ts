import type { Land } from './render.ts'; import { CLOSE } from './lands/close.ts'; import { SPRINGS } from './lands/springs.ts';
export interface Entry<M = any> { maps?: () => M; make(m: M): Land }
export const LANDS: Record<string, Entry> = { ...CLOSE, ...SPRINGS };
