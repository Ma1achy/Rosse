import { describe, expect, it } from 'vitest';
import { CHANNELS, SAFE_LINK, fits } from '../../../src/share/channels';
import { drawable, letters } from '../../../src/share/font';
import { MAX_FILE, fit, head } from '../../../src/share/image-file';
import { readFile, readPicture, toFile } from '../../../src/share/incoming';
import { DESIGNS, OFFERED, print, type Design, type Picture } from '../../../src/share/print';
import { LIMIT, pack } from '../../../src/share/record';
import { EDITED, EXAMPLES } from '../../../src/share/scenes';
import { offer } from '../../../src/share/share';
import { BASE, dice } from './random';

const ascii = (s: string) => [...s].map(c => c.charCodeAt(0));
const png = (w: number, h: number) => Uint8Array.of(0x89, 0x50, 0x4e, 0x47, 13, 10, 26, 10, 0, 0, 0, 13, ...ascii('IHDR'), ...[w, h].flatMap(v => [v >>> 24, v >> 16 & 255, v >> 8 & 255, v & 255]), 8, 6, 0, 0, 0, 0, 0, 0);
describe('picture files', () => {
  it('reads the size before anything is unpacked', () => {
    expect(head(png(3024, 1890))).toEqual({ kind: 'png', w: 3024, h: 1890 });
    expect(head(Uint8Array.of(0xff, 0xd8, 0xff, 0xe0, 0, 4, 0, 0, 0xff, 0xc2, 0, 17, 8, 3, 132, 6, 64, 3, ...new Array(20).fill(0)))).toEqual({ kind: 'jpeg', w: 1600, h: 900 });
    expect(head(Uint8Array.of(...ascii('RIFF'), 0, 0, 0, 0, ...ascii('WEBPVP8X'), 10, 0, 0, 0, 0, 0, 0, 0, 0x3f, 6, 0, 0x83, 3, 0))).toEqual({ kind: 'webp', w: 1600, h: 900 });
  });
  it('refuses pictures that are huge, empty or something else', () => {
    for (const b of [png(100_000, 100_000), png(16_000, 16_000), png(0, 5), new Uint8Array(0), new Uint8Array(100), Uint8Array.from(ascii('<svg xmlns="http://www.w3.org/2000/svg" onload="x()"/>')), new Uint8Array(MAX_FILE + 1)]) expect(fit(b).ok).toBe(false);
  });
  it('survives a hundred thousand made-up heads', () => {
    const d = dice(3), starts = [[0x89, 0x50, 0x4e, 0x47], [0xff, 0xd8, 0xff], ascii('RIFF0000WEBP'), [0, 0, 0, 24, ...ascii('ftypavif')], []];
    for (let k = 0; k < 100_000; k++) { const b = Uint8Array.from({ length: d.below(200) }, () => d.below(256)); b.set(starts[k % 5]!.slice(0, b.length)); const r = fit(b); if (r.ok) expect(r.head.w * r.head.h).toBeLessThanOrEqual(4e7); }
  });
});
it('our own file goes round and refuses harm', () => {
  const b = toFile(pack(EDITED.record)), got = readFile(b);
  expect(got.ok && got.found.record.edits).toHaveLength(40);
  b[20]! ^= 1; expect(readFile(b).ok).toBe(false);
  expect(readFile(new Uint8Array(LIMIT.file + 100)).ok).toBe(false); expect(readFile(new Uint8Array(3)).ok).toBe(false);
});
describe('offer', () => {
  it('warns before sharing when the edits make the link too long, and the file holds them', async () => {
    const at = EDITED.record.place!.at, many = { ...EDITED.record, edits: Array.from({ length: 300 }, (_, i) => ({ at, setting: i, value: i / 7 })) };
    const o = offer(many, EDITED.short!, BASE);
    expect(o.why).toContain('300 edits'); expect(o.withoutEdits!.length).toBeLessThan(SAFE_LINK);
    const back = readFile(new Uint8Array(await o.file.arrayBuffer())); expect(back.ok && back.found.record.edits).toHaveLength(300);
    expect(offer(EXAMPLES[0]!.record, null, BASE).why).toBeUndefined();
  });
  it('leaves no short code when the place is left out', () => expect(offer(EXAMPLES[14]!.record, EXAMPLES[14]!.short!, BASE, { leaveOutPlace: true }).short).toBeNull());
  it('fits galaxies in one text message and one post', () => { for (const f of fits(88, 57)) expect(f.exact && f.short, f.channel.id).toBe(true); expect(CHANNELS.length).toBeGreaterThan(8); });
});
describe('print', () => {
  const d = dice(2), ground = (w: number, h: number): Picture => ({ w, h, data: Uint8ClampedArray.from({ length: 4 * w * h }, (_, i) => i % 4 === 3 ? 255 : 90 + d.below(60)) });
  it('every design with a ground is read back, at several picture sizes', () => {
    for (const [w, h] of [[1600, 900], [1280, 800], [900, 1600], [640, 480]] as const) for (const design of ['edge', 'edge-white', 'wide', 'plate', 'lcd', 'qr'] as Design[]) for (const i of [0, 14]) {
      const p = print(ground(w, h), { design, name: 'Lantern Reach', short: EXAMPLES[i]!.short! });
      expect(readPicture(p)?.short?.at, `${design} ${w}x${h}`).toEqual(EXAMPLES[i]!.short!.at);
    }
  });
  it('leaves the picture above a strip untouched and draws no letter it does not know', () => {
    const g = ground(800, 500), p = print(g, { design: 'edge', name: '北の星 Æthel', short: EXAMPLES[0]!.short! });
    expect(p.data.subarray(0, g.data.length)).toEqual(g.data); expect(drawable('Ærøé’s')).toBe("AEROE'S"); expect(letters('北', () => { /* counted elsewhere */ })).toBe(5);
    expect(OFFERED.every(k => k in DESIGNS)).toBe(true);
  });
});
