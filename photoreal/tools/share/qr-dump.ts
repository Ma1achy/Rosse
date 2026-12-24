// Writes QR codes as text for check_qr.py: npx vite-node tools/share/qr-dump.ts [all]
import { digitsHash, exactHash, link, shortHash } from '../../src/share/link';
import { qr, type Level } from '../../src/share/qr';
import { EXAMPLES } from '../../src/share/scenes';

const BASE = 'https://example.github.io/Rosse/', out: object[] = [];
const add = (text: string, level: Level, o = {}) => { const m = qr(text, level, o); out.push({ text, level: m.level, version: m.version, size: m.size, dark: [...m.dark].join('') }); };
for (const e of EXAMPLES) {
  add(link(BASE, digitsHash(e.record, { clearance: e.clearance })), 'M');
  add(link(BASE, exactHash(e.record, { clearance: e.clearance })), 'L');
  if (e.short) add(link(BASE, shortHash(e.short)), 'Q');
}
// Every version at every level, filled near the brim, and every mask.
for (let v = 1; v <= 40; v++) for (const level of ['L', 'M', 'Q', 'H'] as const) {
  let n = 8, last = '';
  for (let step = 4096; step >= 1; step /= 2) { const t = Array.from({ length: n + step }, (_, i) => (i * 7 + v) % 10).join(''); try { if (qr(t, level, { mask: 0 }).version! <= v) { n += step; last = t; } } catch { /* too long */ } }
  if (last) add(last, level, { least: v, mask: (v + level.charCodeAt(0)) % 8 });
}
console.log(JSON.stringify(out));
