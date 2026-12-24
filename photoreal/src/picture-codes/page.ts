/** The plain test page (tools/picture-codes/index.html). Not the interface of the app. Text from a picture is only ever set as text. */
import type { Ask, Reply } from './worker.ts';
import type { Answer, Picture, PictureRecord } from './index.ts';
import { decodePng } from './png.ts';

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const worker = new Worker(new URL('./worker.ts', import.meta.url), { type: 'module' }), waiting = new Map<number, (r: Reply) => void>();
let last = 0, picture: Picture | null = null, file: Uint8Array | null = null;
worker.onmessage = (e: MessageEvent<Reply>) => { const r = e.data; if ('progress' in r) $<HTMLProgressElement>('bar').value = r.progress; else { waiting.get(r.id)?.(r); waiting.delete(r.id); } };
type Question = Ask extends infer A ? A extends Ask ? Omit<A, 'id'> : never : never;
const ask = (q: Question, move: Transferable[] = []) => new Promise<Reply>(done => { const id = ++last; waiting.set(id, done); worker.postMessage({ ...q, id }, move); });
const say = (t: string) => { $('said').textContent = t; };
const wordy = (a: Answer) => JSON.stringify({ from: a.from, ...a.record, ...(a.found && { grid: { period: a.found.period, turnDegrees: a.found.turn * 180 / Math.PI, mirror: a.found.mirror, sure: a.found.sure } }) }, (_, v: unknown) => typeof v === 'bigint' ? String(v) : typeof v === 'number' ? +v.toPrecision(9) : v, 1);

/** The harms: name, range, resting value. */
const HARMS = [['scale', .1, 2, 1], ['turn', -180, 180, 0], ['crop', .1, 1, 1], ['blur', 0, 4, 0], ['brightness', .4, 1.8, 1], ['contrast', .4, 1.8, 1], ['noise', 0, 30, 0], ['quality', .05, 1, 1]] as const;
const value = new Map<string, number>(HARMS.map(h => [h[0], h[3]]));
for (const [name, lo, hi, rest] of HARMS) {
  const l = document.createElement('label'), i = document.createElement('input'), o = document.createElement('output');
  Object.assign(i, { type: 'range', min: String(lo), max: String(hi), step: String((hi - lo) / 100) }); i.value = String(rest); o.textContent = String(rest); l.append(name, i, o);
  i.oninput = () => { value.set(name, +i.value); o.textContent = (+i.value).toFixed(2); }; i.onchange = () => { void readHarmed(); }; $('harms').append(l);
}
const more = document.createElement('p'); more.innerHTML = '<select id="kind"><option>image/jpeg<option>image/webp<option>image/png</select><input type="checkbox" id="mirror"> mirror <input type="checkbox" id="clear" checked> drop transparency'; $('harms').append(more);
for (const id of ['kind', 'mirror', 'clear']) $(id).onchange = () => { void readHarmed(); };
$('strength').oninput = () => { $('strength').nextElementSibling!.textContent = $<HTMLInputElement>('strength').value; };

function show(p: Picture) {
  picture = p; const c = $<HTMLCanvasElement>('view'); c.width = p.width; c.height = p.height;
  c.getContext('2d')!.putImageData(new ImageData(new Uint8ClampedArray(p.data), p.width, p.height), 0, 0); $('size').textContent = `${p.width} x ${p.height}`;
}
async function readBytes(bytes: Uint8Array, note = '') {
  say('Reading ...'); const b = bytes.slice().buffer, r = await ask({ do: 'read', file: b, effort: $<HTMLInputElement>('effort').checked ? 1 : 0 }, [b]);
  if ('answer' in r) say(`${note}${r.answer ? wordy(r.answer) : 'Nothing found.'}\n${r.ms.toFixed(0)} ms`); else if ('error' in r) say(r.error);
}
async function open(bytes: Uint8Array) {
  file = bytes; const own = await decodePng(bytes);
  if (own) show(own); else {
    try { const b = await createImageBitmap(new Blob([bytes as BlobPart])), c = new OffscreenCanvas(b.width, b.height).getContext('2d')!; c.drawImage(b, 0, 0); const d = c.getImageData(0, 0, b.width, b.height); show({ width: d.width, height: d.height, data: d.data }); } catch { say('Not a picture this browser can open.'); return; }
  }
  await readBytes(bytes);
}
async function readHarmed() {
  if (!picture) return;
  const v = (n: string) => value.get(n)!, s = v('scale'), a = v('turn') * Math.PI / 180, k = v('crop'), w = picture.width * k * s, h = picture.height * k * s;
  const W = Math.max(1, Math.round(Math.abs(w * Math.cos(a)) + Math.abs(h * Math.sin(a)))), H = Math.max(1, Math.round(Math.abs(w * Math.sin(a)) + Math.abs(h * Math.cos(a))));
  const c = new OffscreenCanvas(W, H), g = c.getContext('2d')!; if ($<HTMLInputElement>('clear').checked) { g.fillStyle = '#fff'; g.fillRect(0, 0, W, H); }
  g.imageSmoothingQuality = 'high'; g.filter = `blur(${v('blur')}px) brightness(${v('brightness')}) contrast(${v('contrast')})`; g.translate(W / 2, H / 2); g.rotate(a); if ($<HTMLInputElement>('mirror').checked) g.scale(-1, 1);
  const from = $<HTMLCanvasElement>('view'); g.drawImage(from, from.width * (1 - k) * .4, from.height * (1 - k) * .6, from.width * k, from.height * k, -w / 2, -h / 2, w, h);
  if (v('noise') > 0) { const d = g.getImageData(0, 0, W, H); for (let i = 0; i < d.data.length; i++) if (i % 4 < 3) d.data[i]! += (Math.random() + Math.random() - 1) * 2.4 * v('noise'); g.putImageData(d, 0, 0); }
  const blob = await c.convertToBlob({ type: $<HTMLSelectElement>('kind').value, quality: v('quality') });
  await readBytes(new Uint8Array(await blob.arrayBuffer()), `Harmed: ${W} x ${H}, ${(blob.size / 1024).toFixed(0)} kB\n`);
}
const sample: PictureRecord = {
  world: 1, seed: 0x1234567890abcdefn, spot: { at: { level: 9, cell: [12, -7, 3], path: [1, -1, -1, 48213, 2] }, cell: [0, 0, 0], offset: [1234567.25, -5000123.5, 3812345.75] }, direction: [.1, -.2, .3, .927], time: 123456789012345678n, near: 40,
  view: { width: 3024, height: 1890, fov: .87, exposure: 1.5, waves: [.65, .55, .45], look: 1, device: 2, height0: 1.7, delay: 'none', settings: { 'imagined.on': true } }, edits: [],
};
$('mark').onclick = async () => {
  if (!picture) return say('No picture yet.');
  const p = { ...picture, data: new Uint8ClampedArray(picture.data) }, record = $<HTMLInputElement>('without').checked ? null : { ...sample, view: { ...sample.view, width: p.width, height: p.height } };
  const r = await ask({ do: 'mark', picture: p, record, options: { strength: +$<HTMLInputElement>('strength').value } }, [p.data.buffer]);
  if ('file' in r) { const ms = r.ms; await open(new Uint8Array(r.file)); $('size').textContent += `, marked and packed as PNG in ${ms.toFixed(0)} ms`; $<HTMLButtonElement>('save').disabled = false; } else if ('error' in r) say(r.error);
};
$('save').onclick = () => { if (!file) return; const a = document.createElement('a'), u = URL.createObjectURL(new Blob([file as BlobPart], { type: 'image/png' })); a.href = u; a.download = 'picture.png'; a.click(); setTimeout(() => URL.revokeObjectURL(u), 1000); };
$('read').onclick = () => { void readHarmed(); };
$('sample').onclick = () => {
  const width = 1512, height = 945, data = new Uint8ClampedArray(width * height * 4);
  for (let y = 0, i = 0; y < height; y++) for (let x = 0; x < width; x++, i += 4) { const n = 14 * Math.sin(x / 31 + 3 * Math.sin(y / 47)) * Math.cos(y / 23), t = y / height; data[i] = 40 + 150 * t + n; data[i + 1] = 60 + 90 * t + n; data[i + 2] = 130 - 40 * t + n; data[i + 3] = 255; }
  show({ width, height, data }); say('A sample without a mark. Press "Mark it".');
};
$<HTMLInputElement>('file').onchange = async e => { const f = (e.target as HTMLInputElement).files?.[0]; if (f) await open(new Uint8Array(await f.arrayBuffer())); };
const d = $('drop'); d.ondragover = e => { e.preventDefault(); d.classList.add('over'); }; d.ondragleave = () => d.classList.remove('over');
d.ondrop = async e => { e.preventDefault(); d.classList.remove('over'); const f = e.dataTransfer?.files[0]; if (f) await open(new Uint8Array(await f.arrayBuffer())); };
