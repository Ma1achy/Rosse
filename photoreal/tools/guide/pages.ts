// Pages as they come, none picked: `pages.ts N [voice] [from] [layer] [--facts]`. Text for judges; with --facts, the record beside each.
import type { Guide } from '../../src/guide/record';
import { writer, type VoiceId } from '../../src/guide/text/maker';
import { namer, stars } from './worlds';
import { guidesOf } from '../../src/guide/arrive';
const arg = process.argv.slice(2).filter(a => !a.startsWith('--')), many = Number(arg[0] ?? 40), voice = (arg[1] ?? 'naturalist') as VoiceId, from = Number(arg[2] ?? 0), only = arg[3], facts = process.argv.includes('--facts');
let k = 0; const show = (g: Guide) => { if (only && g.layer !== only) return; const w = writer(g, voice); for (const p of g.pages) { if (k++ < from) continue; if (k > from + many) return; console.log(`${k}. ${p.name}  (${p.layer}: ${p.kind})`); for (const q of w.page(p.id)) console.log(`   [${q.needs}] ${q.text}`); if (facts) console.log(`   = ${p.facts.map(f => `${f.key}${JSON.stringify(f.v)}${f.why ? ' because ' + f.why.key + JSON.stringify(f.why.v) : ''}`).join('; ')}`); } };
for (const s of stars(namer())) { if (only === 'life' && !s.input.system.worlds.some(w => w.life || w.moons.some(m => m.life))) continue; if (only === 'people' && !s.input.system.worlds.some(w => w.people)) continue; for (const g of guidesOf(s.input, s.home)) show(g); if (k > from + many) break; }
