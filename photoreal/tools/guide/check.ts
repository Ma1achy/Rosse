// Fills every shape of the bank against made-up and generated records: `check.ts systems [part parts]`. Prints what breaks, shapes never used, and pages for which nothing fits.
import { faults } from '../../src/guide/record';
import { universeGuide } from '../../src/guide/layers/universe';
import { BANK, CAUSED } from '../../src/guide/text/bank';
import { fill, VOICES, writer, type VoiceId } from '../../src/guide/text/maker';
import { guidesOf } from '../../src/guide/arrive';
import { namer, stars } from './worlds';
import type { Family } from '../../src/names/pack';
const many = Number(process.argv[2] ?? 60), bad = new Map<string, number>(), fits = new Set<string>(), count = (s: string) => bad.set(s, (bad.get(s) ?? 0) + 1); let n = 0, life = 0, folk = 0, pages = 0;
const ALL: Family[] = ['sunlike star', 'yellow-white star', 'red dwarf', 'giant', 'white dwarf', 'brown dwarf'];
for (const f of faults(universeGuide())) count(f);
for (const s of stars(namer(), ALL)) {
  const has = s.input.system.worlds.some(w => w.life), who = s.input.system.worlds.some(w => w.people); if (n >= many && !(has && life < 40) && !(who && folk < 12)) { if (life >= 40 && folk >= 12) break; continue; }
  n++; if (has) life++; if (who) folk++;
  for (const g of guidesOf(s.input, s.home)) {
    for (const f of faults(g)) count(f.replace(/^[^:]*: /, `${g.layer}: `)); pages += g.pages.length;
    for (const p of g.pages) for (const f of p.facts) { const b = BANK[f.key]; if (!b) { count(`no word for ${f.key}`); continue; } let whole = 0; for (const list of [b.v, b.s, b.w, b.t, b.l]) for (const t of list ?? []) try { if (fill(t, f.v) !== null) { fits.add(`${f.key}|${t}`); if (list === b.v || list === b.s) whole++; } } catch (e) { count(String(e)); } if (!whole) count(`${f.key}: nothing fits ${JSON.stringify(f.v)}`); if (!b.l.some(t => fill(t, f.v) !== null)) count(`${f.key}: no log`);
      if (f.why) { const k = `${f.key}+${f.why.key}`, c = CAUSED[k]; if (!c) count(`no pair ${k}`); else if (!c.some(t => fill(t, { ...f.v, ...f.why!.v }) !== null)) count(`pair ${k} does not fit ${JSON.stringify(f.why.v)}`); } }
    for (const v of Object.keys(VOICES) as VoiceId[]) { try { const w = writer(g, v); for (const p of g.pages) for (const q of w.page(p.id)) if (/[{}\[\]]|undefined|NaN|\.\.|\s[.,]|^[a-z]/.test(q.text)) count(`${v} ${p.kind}: ${q.text}`); } catch (e) { count(`${v} ${g.layer}: ${e}`); } }
  }
}
console.log(`${n} systems, ${life} with life, ${folk} with people, ${pages} pages`);
for (const [k, v] of [...bad].sort((a, b) => b[1] - a[1]).slice(0, 40)) console.log(v, k.slice(0, 220));
const never = Object.entries(BANK).flatMap(([k, b]) => [b.v, b.s, b.w, b.t, b.l].flatMap(l => l ?? []).filter(t => !fits.has(`${k}|${t}`)).map(t => `${k}|${t}`)); console.log(`shapes never fitting: ${never.length}`); if (process.argv.includes('--never')) for (const t of never) console.log('  ', t);
