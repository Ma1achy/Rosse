// Time and memory of searches, each from a fresh start and then again. Argument: which group.
import { Finder } from '../../src/search/finder';
const GROUPS: Record<string, [string, boolean][]> = {
  near: [['nearest black hole', true], ['ocean world with two suns', true], ['ringed planet warmer than 300 K', true], ['nearest nebula', true], ['planet with life', true], ['biggest crater', true]],
  most: [['brightest star', true], ['biggest star', true], ['hottest planet', true], ['biggest planet', true], ['biggest nebula', true], ['faintest star', true]],
  galaxies: [['barred spiral', false], ['biggest galaxy', false], ['brightest galaxy', false], ['nearest cluster of galaxies', false], ['heaviest galaxy', false]],
  names: [['teacup', true], ['tolvari', true], ['Milky', true], ['Zqx', true]],
  outside: [['nearest star', false], ['nearest great star', false]],
};
const inside = { galaxy: { level: 10, cell: [107, 334, 77] as [number, number, number], path: [0] }, at: [7000, 30, 5] as [number, number, number] }, outside = { place: { cell: [40, 173, 50] as [number, number, number], offset: [2e5, 0, 0] as [number, number, number] } };
for (const [q, inn] of GROUPS[process.argv[2] ?? 'near']!) {
  const f = new Finder({ imagined: { life: true } });
  if (inn) f.move(inside); else f.move(outside);
  const row: string[] = [];
  for (const again of [false, true]) {
    (globalThis as { gc?: () => void }).gc?.();
    const m0 = process.memoryUsage(), t = performance.now(); let first = 0, n = 0, longest = 0, last = t, peak = 0;
    for (const h of f.walk(q, { max: 10 })) { const now = performance.now(); longest = Math.max(longest, now - last); if (h && !('note' in h)) { n++; first ||= now - t; } if (now - t > 25000) break; if (n % 3 === 0 && now - last > 5) peak = Math.max(peak, process.memoryUsage().heapUsed); last = performance.now(); }
    const all = performance.now() - t, m1 = process.memoryUsage();
    row.push(`${again ? 'again' : 'fresh'}: first ${first.toFixed(0)} ms, ${n} in ${all.toFixed(0)} ms, longest step ${longest.toFixed(0)} ms, heap +${(Math.max(peak, m1.heapUsed) / 1e6 - m0.heapUsed / 1e6).toFixed(0)} MB`);
  }
  const w = f.work; console.log(`${q} | ${row.join(' | ')} | boxes ${w.boxes}, cells ${w.cells}, things ${w.things}, systems ${w.systems}, galaxies ${w.galaxies}, held ${w.held}${w.full ? ', gave up' : ''}`);
}
