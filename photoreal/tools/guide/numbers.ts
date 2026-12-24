/**
 * Numbers over systems as they come: `numbers.ts systems part parts` prints counts as JSON, `numbers.ts join files...` the table of docs/field-guide.md.
 * How long a visit takes and what is never found are worked out with a made-up visitor whose habits are stated below; nobody was timed.
 */
import { readFileSync } from 'node:fs';
import { bodiesOf, guidesOfBody } from '../../src/guide/arrive';
import { systemGuide } from '../../src/guide/layers/system';
import type { Guide, Layer, Page } from '../../src/guide/record';
import { writer } from '../../src/guide/text/maker';
import { FAMILY_KIND, KINDS } from '../../src/guide/layers/universe';
import { namer, stars } from './worlds';
const FAM = ['sunlike star', 'red dwarf', 'yellow-white star', 'white star', 'giant', 'brown dwarf', 'white dwarf'] as const;
/** OURS, guesses: minutes to get to a thing and take its picture, by layer. */
const MINUTES: Record<Layer, number> = { universe: 3, system: 1.5, world: 4, life: 5, people: 3 };
/** Chance that a visitor who gives a thing that time comes away with a picture: day side, water and sky are easy, what hides or flies is not. OURS. */
const ease = (p: Page) => p.hides ? 0.12 : p.rule.doing ? 0.45 : p.group === 'In the air' ? 0.6 : p.group === 'In the water' ? 0.55 : p.kind === 'belt' ? 0.5 : p.layer === 'life' && p.group !== 'What grows' ? 0.75 : 0.95;
interface Out { systems: number; pages: Record<string, number[]>; kinds: Record<string, number>; missed: Record<string, number>; seen: Record<string, number>; minutes: number[]; keys: Record<string, string[]>; first: string[]; /** Pages of one system, and those whose first paragraph stands word for word elsewhere in it. */ here: [number, number]; life: number; people: number; worlds: number; ms: number }
if (process.argv[2] !== 'join') {
  const many = Number(process.argv[2]), part = Number(process.argv[3]), parts = Number(process.argv[4]), o: Out = { systems: 0, pages: {}, kinds: {}, missed: {}, seen: {}, minutes: [], keys: {}, first: [], here: [0, 0], life: 0, people: 0, worlds: 0, ms: 0 }; let k = 0;
  const N = namer(), t0 = performance.now();
  for (const s of stars(N, FAM)) {
    if (k++ % parts !== part) { if (k >= many) break; continue; }
    o.systems++; let min = 0; const own: Guide[] = [systemGuide(s.input)];
    for (const b of bodiesOf(s.input)) { const g = guidesOfBody(s.input, b, s.home); o.worlds++; own.push(...g); if (g.some(q => q.layer === 'life')) o.life++; if (g.some(q => q.layer === 'people')) o.people++; const w = g[0]; if (w?.layer === 'world') (o.keys.world ??= []).push(w.pages.filter(p => p.group === 'Places').map(p => p.kind).sort().join(', ')); }
    o.keys.system = [...(o.keys.system ?? []), own[0]!.pages.map(p => p.kind).join(', ')];
    for (const g of own) { (o.pages[g.layer] ??= []).push(g.pages.length); for (const p of g.pages) { min += MINUTES[p.layer]; o.kinds[`${p.layer}: ${p.kind}`] = (o.kinds[`${p.layer}: ${p.kind}`] ?? 0) + 1; const c = `${p.layer}: ${p.hides ? 'hides' : p.group}`; o.seen[c] = (o.seen[c] ?? 0) + 1; o.missed[c] = (o.missed[c] ?? 0) + 1 - ease(p); } if (o.first.length < 6000) for (const [w] of [[writer(g)]] as const) for (const p of g.pages) { const t = w.page(p.id)[0]?.text; if (t) o.first.push(`${p.layer}|${t}`); } }
    { const t = own.flatMap(g => { const w = writer(g); return g.pages.map(p => w.page(p.id)[0]?.text ?? ''); }), c = new Map<string, number>(); for (const x of t) c.set(x, (c.get(x) ?? 0) + 1); o.here[0] += t.length; for (const q of c.values()) if (q > 1) o.here[1] += q; }
    o.minutes.push(min); if (k >= many) break;
  }
  o.ms = performance.now() - t0; console.log(JSON.stringify(o));
} else {
  const all: Out[] = process.argv.slice(3).map(f => JSON.parse(readFileSync(f, 'utf8'))), sum = (f: (o: Out) => number) => all.reduce((a, o) => a + f(o), 0), sorted = (v: number[]) => v.sort((a, b) => a - b), at = (v: number[], q: number) => v[Math.floor(q * (v.length - 1))]!, add = (f: (o: Out) => Record<string, number>) => { const r: Record<string, number> = {}; for (const o of all) for (const [k, v] of Object.entries(f(o))) r[k] = (r[k] ?? 0) + v; return r; };
  const n = sum(o => o.systems); console.log(`${n} systems, ${sum(o => o.worlds)} planets and moons, ${sum(o => o.life)} with life, ${sum(o => o.people)} with people`);
  for (const l of ['system', 'world', 'life', 'people']) { const v = sorted(all.flatMap(o => o.pages[l] ?? [])); if (v.length) console.log(`${l}: ${v.length} guides, pages: tenth ${at(v, 0.1)}, middle ${at(v, 0.5)}, ninetieth ${at(v, 0.9)}, most ${v[v.length - 1]}`); }
  const m = sorted(all.flatMap(o => o.minutes)); console.log(`whole visit, hours: tenth ${(at(m, 0.1) / 60).toFixed(1)}, middle ${(at(m, 0.5) / 60).toFixed(1)}, ninetieth ${(at(m, 0.9) / 60).toFixed(1)}, most ${(m[m.length - 1]! / 60).toFixed(1)}`);
  for (const key of ['system', 'world']) { const c = new Map<string, number>(), v = all.flatMap(o => o.keys[key] ?? []); for (const x of v) c.set(x, (c.get(x) ?? 0) + 1); let same = 0, half = 0, pairs = 0; for (const q of c.values()) same += q * (q - 1); for (let i = 0; i < 40000; i++) { const a = new Set(v[i * 7919 % v.length]!.split(', ')), b = new Set(v[(i * 104729 + 13) % v.length]!.split(', ')); if (!a.size || !b.size) continue; pairs++; const both = [...a].filter(q => b.has(q)).length; if (both / Math.max(a.size, b.size) >= 0.5) half++; } console.log(`${key}: two at random have the very same list ${(100 * same / v.length / (v.length - 1)).toFixed(1)} %, half or more in common ${(100 * half / pairs).toFixed(1)} %; ${c.size} different lists of ${v.length}`); }
  const t = all.flatMap(o => o.first), seen = new Map<string, number>(); for (const x of t) seen.set(x, (seen.get(x) ?? 0) + 1); for (const l of ['system', 'world', 'life', 'people']) { const v = [...seen].filter(([k]) => k.startsWith(l)); const a = v.reduce((q, [, c]) => q + c, 0), r = v.filter(([, c]) => c > 1).reduce((q, [, c]) => q + c, 0); if (a) console.log(`${l}: first paragraph word for word like another's: ${(100 * r / a).toFixed(1)} % of ${a}`); }
  console.log(`within one system, first paragraphs that stand there twice: ${(100 * sum(o => o.here[1]) / sum(o => o.here[0])).toFixed(1)} %`);
  const seenC = add(o => o.seen), missC = add(o => o.missed); console.log('never found by the made-up visitor, share:'); for (const k of Object.keys(seenC).sort((a, b) => missC[b]! / seenC[b]! - missC[a]! / seenC[a]!)) console.log(`  ${k}: ${(100 * missC[k]! / seenC[k]!).toFixed(0)} % of ${seenC[k]}`);
  console.log('kinds of page:'); for (const [k, v] of Object.entries(add(o => o.kinds)).sort((a, b) => b[1] - a[1])) console.log(`  ${k}: ${v}`);
  const byStars = new Set(Object.values(FAMILY_KIND)); console.log(`real kinds: ${KINDS.length}; told today from the records alone: ${byStars.size}`); console.log(`${(sum(o => o.ms) / n).toFixed(0)} ms a system, stand-in maps and all words included`);
}
