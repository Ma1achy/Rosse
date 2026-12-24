// The places of 100 worlds with ground as they come, none picked, for judges: `places.ts [worlds] [from]`.
import { bodiesOf, guidesOfBody } from '../../src/guide/arrive';
import { solid, stateOf } from '../../src/guide/standin/world';
import { writer } from '../../src/guide/text/maker';
import { namer, stars } from './worlds';
const many = Number(process.argv[2] ?? 100), from = Number(process.argv[3] ?? 0); let k = 0;
all: for (const s of stars(namer())) for (const b of bodiesOf(s.input)) {
  const up = s.input.system.worlds[b.planet]!, st = stateOf(b.world, s.input.system.suns, s.t.age, b.moon === undefined ? undefined : { days: 5, au: up.far }); if (!solid(st)) continue;
  if (k++ < from) continue; if (k > from + many) break all;
  const g = guidesOfBody(s.input, b, s.home).find(q => q.layer === 'world'); console.log(`\nWORLD ${k}: ${b.name}, ${b.moon === undefined ? '' : 'moon, '}${b.world.kind}, ${Math.round(st.t)} C, sea ${Math.round(st.sea * 100)} %, pull ${st.g.toFixed(1)}`); if (!g) { console.log('  nothing'); continue; }
  const w = writer(g); for (const p of g.pages.filter(q => q.group === 'Places')) console.log(`  - ${p.name} (${p.kind}): ${w.page(p.id)[0]?.text ?? ''}`);
}
