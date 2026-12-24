// Faults of all records, or of those in another folder: node check.ts [folder]
import { readFileSync, readdirSync } from 'node:fs';
import { type Studio, faults } from './people.ts';
const D = process.argv[2] ?? `${import.meta.dirname}/records`; let bad = 0, n = 0; for (const f of readdirSync(D).filter(f => f.endsWith('.json') && f !== 'index.json').sort()) { n++; let e: string[]; try { const s = JSON.parse(readFileSync(`${D}/${f}`, 'utf8')) as Studio; e = faults(s); if (s.id + '.json' !== f) e.push('id is not the file name'); } catch (x) { e = [String(x)]; } if (e.length) { bad++; console.log(f, e.join('; ')); } } console.log(`${n} records, ${bad} with faults`);
