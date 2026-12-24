import { describe, expect, it } from 'vitest';
import { attachRecord, mark, markFile, read, readFile, readText, type Picture, type PictureRecord } from '../../src/picture-codes';
import { BadRecord, chance, crc } from '../../src/picture-codes/bits';
import { fft2 } from '../../src/picture-codes/fft';
import { decodePng, encodePng } from '../../src/picture-codes/png';
import { polarDecode, polarEncode } from '../../src/picture-codes/polar';
import { fromLayers, hiddenLayers, packWhole, unpackCore, unpackWhole } from '../../src/picture-codes/record';
import { EDITS, SETTINGS } from '../../src/picture-codes/registry';
import { toRecord, toScene, versionNote, type SavedScene } from '../../src/picture-codes/saved-scene';
import { layout, tilePlaces } from '../../src/picture-codes/tile';
import { coreCheck, decodeLayer } from '../../src/picture-codes/words';
import { steps, YEAR_S } from '../../src/universe/clock';

const scene: SavedScene = {
  format: 1, world: 3, seed: { hi: 0x12345678, lo: 0x9abcdef0 }, clock: { now: steps(1234567.891) + 5n, delay: 'camera', aboard: 86400.5 },
  edits: [{ id: 'a', at: { level: 9, cell: [120, -44, 7], path: [2, -1, -1, 812345, 3] }, set: { radius: 6.5e6, rings: 2 } }], settings: { 'imagined.on': true, 'look.warmth': 5200, 'universe.skyOn': false },
  view: { frame: { level: 9, cell: [120, -44, 7], path: [2, -1, -1, 812345, 3] }, cell: [0, 0, 0], offset: [3123456.789012, -5212345.678901, 1987654.321098], orientation: [.1, -.7, .3, .64], near: 12, fovY: .9, width: 3024, height: 1890,
    heightAboveGround: 1.72, exposure: -3.25, wavelengthsUm: [.64, .55, .46], look: 2, device: 7 },
};
const record: PictureRecord = toRecord(scene);
const plain = (width: number, height: number, f: (x: number, y: number) => number): Picture => {
  const data = new Uint8ClampedArray(width * height * 4);
  for (let y = 0, i = 0; y < height; y++) for (let x = 0; x < width; x++, i += 4) { const v = f(x, y); data[i] = v; data[i + 1] = v * .95; data[i + 2] = v * .85; data[i + 3] = 255; }
  return { width, height, data };
};
const rough = (() => { const c = chance(7); return plain(900, 620, (x, y) => 90 + 40 * Math.sin(x / 37) * Math.cos(y / 53) + (c() >>> 28)); })();
const cut = (p: Picture, x0: number, y0: number, width: number, height: number, turned = false): Picture => {
  const data = new Uint8ClampedArray(width * height * 4);
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) { const s = turned ? ((y0 + x) * p.width + x0 + height - 1 - y) * 4 : ((y0 + y) * p.width + x0 + x) * 4; data.set(p.data.subarray(s, s + 4), (y * width + x) * 4); }
  return { width, height, data };
};
const opaque = (p: Picture): Picture => ({ ...p, data: p.data.map((v, i) => i % 4 === 3 ? 255 : v) });

describe('the parts', () => {
  it('Fourier: back and forth gives the picture again, and a wave lands on its place', () => {
    const n = 32, re = new Float32Array(n * n), im = new Float32Array(n * n);
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) re[y * n + x] = Math.cos(2 * Math.PI * (3 * x + 5 * y) / n);
    const was = re.slice(); fft2(re, im, n, -1);
    expect(re[5 * n + 3]).toBeCloseTo(n * n / 2, 2); fft2(re, im, n, 1);
    for (let i = 0; i < re.length; i += 17) expect(re[i]! / n / n).toBeCloseTo(was[i]!, 5);
  });
  it('checks: the 32-bit one gives the published value', () => { expect(crc(new TextEncoder().encode('123456789'), 32, 0xffffffffn)).toBe(0xfc891918n); });
  it('polar code: mends noise near the limit of its rate', () => {
    const c = chance(5), g = () => Math.sqrt(-2 * Math.log((c() + 1) / 2 ** 32)) * Math.cos(2 * Math.PI * c() / 2 ** 32), bits = Uint8Array.from({ length: 520 }, () => c() >>> 31);
    const word = polarEncode(bits, 2048); let good = 0;
    for (let t = 0; t < 10; t++) { const s = Math.sqrt(10 ** .25); if (polarDecode(Float32Array.from(word, v => 2 * ((v ? -1 : 1) + s * g()) / s / s), 520, 32, b => b.every((v, i) => v === bits[i]))) good++; }
    expect(good).toBeGreaterThanOrEqual(8);
  });
  it('layout: every place is used once, and none by two', () => {
    const L = layout(), all = [...L.core, ...L.view, ...L.edits]; expect(new Set(all).size).toBe(all.length); expect(Math.max(...all)).toBeLessThan(tilePlaces());
    // Frozen: a change here makes every picture ever marked unreadable.
    expect(crc(new Uint8Array(L.core.buffer), 32, 0n) ^ crc(new Uint8Array(L.pilotK.buffer), 32, 0n)).toMatchInlineSnapshot(`1819807957n`);
  });
  it('PNG: colours and transparency come back bit for bit', async () => {
    const p = cut(rough, 0, 0, 65, 40); for (let i = 3; i < p.data.length; i += 4) p.data[i] = 250 + i % 5;
    const q = await decodePng(await encodePng(p)); expect(q!.data).toEqual(p.data); expect([q!.width, q!.height]).toEqual([65, 40]);
  });
});

describe('the record', () => {
  it('fits the core in 60 bytes with a body on a planet, and comes back', () => {
    const l = hiddenLayers(record), r = fromLayers(l); expect(l.core.length).toBe(60);
    expect(r).toMatchObject({ world: 3, seed: record.seed, time: record.time, coarse: false, left: { settings: 0, edits: 0 } }); expect(r.spot.at).toEqual(record.spot.at);
    expect(r.view).toMatchObject({ width: 3024, height: 1890, look: 2, device: 7, delay: 'camera', aboard: 86400.5, settings: scene.settings, exposure: -3.25 });
    expect(r.edits[0]).toEqual({ at: scene.edits[0]!.at, set: { radius: 6.5e6, rings: 2 } });
  });
  it('gives the same view to a pixel: no point moves by half of one', () => {
    const c = chance(11), u = () => c() / 2 ** 32 * 2 - 1, turn = (q: readonly number[], v: number[]) => {
      const [x, y, z, w] = q as [number, number, number, number], n = x * x + y * y + z * z + w * w, a = [y * v[2]! - z * v[1]!, z * v[0]! - x * v[2]!, x * v[1]! - y * v[0]!].map(t => 2 * t / n);
      return [v[0]! - w * a[0]! + y * a[2]! - z * a[1]!, v[1]! - w * a[1]! + z * a[0]! - x * a[2]!, v[2]! - w * a[2]! + x * a[1]! - y * a[0]!];
    };
    let worst = 0, seen = 0;
    for (let t = 0; t < 300; t++) {
      const near = 10 ** (4 * u()), fov = 10 ** (-1.5 + 1.5 * u()), far = 10 ** (6 * (u() + 1)), s = { ...record, near, spot: { ...record.spot, offset: [u() * far, u() * far, u() * far] as [number, number, number] }, direction: [u(), u(), u(), u() + .01] as [number, number, number, number], view: { ...record.view, fov } };
      const r = fromLayers(hiddenLayers(s)), h = 1890, look = (q: readonly number[], at: number[], p: number[], f: number) => { const v = turn(q, p.map((x, i) => x - at[i]!)); return [v[0]! / v[2]! * h / 2 / Math.tan(f / 2), v[1]! / v[2]! * h / 2 / Math.tan(f / 2)]; };
      if (r.coarse) continue;   // finer than doubles can hold
      seen++;
      const n = Math.hypot(...s.direction), back = [-s.direction[0]! / n, -s.direction[1]! / n, -s.direction[2]! / n, s.direction[3]! / n], d = near * (1 + 3 * Math.abs(u()));
      const p = turn(back, [u() * Math.tan(fov / 2) * d, u() * Math.tan(fov / 2) * d, d]).map((x, i) => x + s.spot.offset[i]!);
      const a = look(s.direction, s.spot.offset, p, fov), b = look(r.direction, r.spot.offset, p, r.view!.fov); worst = Math.max(worst, Math.hypot(a[0]! - b[0]!, a[1]! - b[1]!));
    }
    expect(seen).toBeGreaterThan(150); expect(worst).toBeLessThan(.5);
  });
  it('time: every step of the clock, both ends of its range', () => {
    for (const time of [0n, 1n, -1n, steps(-13.787e9 * YEAR_S), (1n << 95n) - 1n, -(1n << 95n)]) expect(unpackCore(hiddenLayers({ ...record, time }).core).time).toBe(time);
  });
  it('edits that do not fit are left out whole and counted; the full record keeps them', () => {
    const edits = Array.from({ length: 12 }, (_, i) => ({ at: { level: 9, cell: [i, 2, 3] as [number, number, number], path: [1, -1] }, set: { logStars: 10 + i / 4, arms: 4 } })), p = { ...record, edits };
    const h = fromLayers(hiddenLayers(p)), w = unpackWhole(packWhole(p))!; expect(h.edits.length + h.left.edits!).toBe(12); expect(h.left.edits).toBeGreaterThan(0); expect(h.edits[0]).toEqual(edits[0]); expect(w.edits).toEqual(edits);
  });
  it('to a saved scene and back', () => {
    const s = toScene(fromLayers(hiddenLayers(record)), { width: 1, height: 1, exposure: 0, wavelengthsUm: [1, 1, 1], look: 0, device: 0 });
    expect(s.seed).toEqual(scene.seed); expect(s.clock).toEqual(scene.clock); expect(s.settings).toEqual(scene.settings); expect(s.view.offset[0]).toBeCloseTo(scene.view.offset[0], 2);
    expect(versionNote(3, [2, 3], 3)).toEqual({ world: 3, exact: true, say: '' }); expect(versionNote(9, [3], 3)).toMatchObject({ world: 3, exact: false });
  });
  it('lists of settings only grow', () => { expect(SETTINGS.length).toBeLessThan(512); expect(SETTINGS[0]!.path).toBe('imagined.on'); expect(EDITS[15]!.path).toBe('radius'); expect(new Set(SETTINGS.map(k => k.path)).size).toBe(SETTINGS.length); });
});

describe('safe with anything', () => {
  it('random bytes behind a right check never break out or give a number out of range', () => {
    const c = chance(99), b = (n: number) => Uint8Array.from({ length: n }, () => c() >>> 24); let some = 0;
    for (let i = 0; i < 20000; i++) {
      const core = b(i & 1 ? 60 : 84); core[0] = 0x10 | core[0]! & 15;
      if (i % 3 === 0) core.fill(0, 30 + i % 25);
      try {
        const r = fromLayers({ core, view: b(36), edits: b(40) }); some++;
        expect(r.spot.offset.every(Number.isFinite)).toBe(true); expect(Math.hypot(...r.direction)).toBeCloseTo(1, 3); expect(r.edits.length).toBeLessThan(256); expect(r.world).toBeLessThan(1024);
      } catch (e) { if (!(e instanceof BadRecord)) throw e; }
    }
    expect(some).toBeGreaterThan(0);
  });
  it('a changed bit anywhere in the full record is refused', () => { const w = packWhole(record); for (let i = 0; i < w.length * 8; i++) { const x = w.slice(); x[i >> 3]! ^= 1 << (i & 7); expect(unpackWhole(x)).toBeNull(); } });
  it('odd sizes, empty pictures and broken files give nothing', async () => {
    for (const [w, h] of [[0, 0], [1, 1], [48, 48], [2000, 3]]) expect(read(plain(w!, h!, () => 9))).toBeNull();
    expect(read({ width: 1e6, height: 1e6, data: new Uint8ClampedArray(4) })).toBeNull();
    const f = await markFile(cut(rough, 0, 0, 200, 200), null), c = chance(3);
    for (let i = 0; i < 40; i++) { const x = f.slice(0, 1 + c() % f.length); x[c() % x.length]! ^= 1 + (c() & 127); await decodePng(x); await readFile(x.subarray(0, 60), async () => null); }
  });
  it('a layer from another picture is not taken', () => { const c = Uint8Array.from({ length: 60 }, (_, i) => i); expect(coreCheck(c)).not.toBe(coreCheck(c.map(v => v ^ 1))); });
  it('noise gives no layer', () => { const c = chance(17); for (let t = 0; t < 30; t++) expect(decodeLayer(Float32Array.from({ length: 2048 }, () => c() / 2 ** 31 - 1), 'core', null, 8)).toBeNull(); });
});

describe('a picture', () => {
  const m = mark(rough, record), want = { seed: record.seed, time: record.time };
  it('stays the same to the eye: at most a few levels', () => { let most = 0, sum = 0; m.data.forEach((v, i) => { const d = Math.abs(v - rough.data[i]!); most = Math.max(most, d); sum += d * d; }); expect(most).toBeLessThan(30); expect(10 * Math.log10(255 ** 2 / (sum / m.data.length))).toBeGreaterThan(36); });
  it('from the transparency at once, cropped and turned too', () => {
    expect(read(m)).toMatchObject({ from: 'transparency', record: want }); expect(read(cut(m, 101, 57, 400, 300))).toMatchObject({ from: 'transparency', record: want }); expect(read(cut(m, 33, 20, 300, 420, true))).toMatchObject({ from: 'transparency', record: want });
  });
  it('from the colours alone: whole, cropped, turned by a quarter', () => {
    for (const p of [m, cut(m, 101, 57, 500, 400), cut(m, 33, 20, 420, 500, true)]) expect(read(opaque(p))).toMatchObject({ from: 'colours', record: want });
  });
  it('nothing in an unmarked one, and nothing written when the place is left out', () => { expect(read(rough)).toBeNull(); expect(mark(rough, null).data).toEqual(rough.data); });
  it('a really transparent picture keeps its transparency', () => { const p = cut(rough, 0, 0, 300, 300); p.data[3] = 7; const q = mark(p, record); for (let i = 3; i < q.data.length; i += 4) if (q.data[i] !== p.data[i]) throw Error('changed'); });
  it('files: PNG, and the text field in JPEG and WebP shells', async () => {
    const f = await markFile(rough, record); expect(await readFile(f, async () => null)).toMatchObject({ from: 'text', record: want });
    const jpeg = Uint8Array.from([0xff, 0xd8, 0xff, 0xd9]), webp = new Uint8Array(30); webp.set(new TextEncoder().encode('RIFF\x16\0\0\0WEBPVP8 \x0a\0\0\0')); webp[26] = 64; webp[28] = 48;
    for (const s of [jpeg, webp]) expect(readText(attachRecord(s, record)!)).toMatchObject(want);
    expect(await decodePng(attachRecord(f, record)!)).not.toBeNull();
  });
});
