// Writes records/ from the places in stages.ts and, where it exists, their entry for the atlas in atlas.ts. node make.ts
import { mkdirSync, writeFileSync } from 'node:fs';
import { STAGES } from './stages.ts';
const D = import.meta.dirname + '/records/'; mkdirSync(D, { recursive: true }); let atlas: Record<string, object> = {}; try { atlas = (await import('./atlas.ts')).ATLAS; } catch (e) { if ((e as { code?: string }).code !== 'ERR_MODULE_NOT_FOUND') throw e; }
for (const [n, stage] of Object.entries(STAGES)) { const id = n.toLowerCase(); writeFileSync(`${D}${id}.json`, JSON.stringify({ id, name: n, ...atlas[n], stage }, null, 1) + '\n'); } console.log(Object.keys(STAGES).length, 'records');
