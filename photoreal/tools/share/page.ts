import { addressKey } from '../../src/share/address';
import { harm, PROFILES } from '../../src/share/harm';
import { readText, type Read } from '../../src/share/link';
import { DESIGNS, print, type Design, type Picture } from '../../src/share/print';
import { qr } from '../../src/share/qr';
import { digitsHash } from '../../src/share/link';
import { EXAMPLES } from '../../src/share/scenes';
import { listen, offer, readBlob, send } from '../../src/share/share';
import { withoutPlace } from '../../src/share/record';
import { spaced } from '../../src/share/short';

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const scene = $<HTMLSelectElement>('scene'), design = $<HTMLSelectElement>('design'), service = $<HTMLSelectElement>('service'), base = location.href.replace(/[?#].*$/, '');
EXAMPLES.forEach((e, i) => scene.add(new Option(e.name, String(i))));
scene.value = '14';
design.add(new Option('none (the default)', ''));
for (const [k, v] of Object.entries(DESIGNS)) design.add(new Option(v, k));
for (const p of PROFILES) service.add(new Option(p.name, p.id));
/** A stand-in for a view of the engine: a lit ball, a sky with stars and fine ground. */
const ground: Picture = (() => {
  const w = 1600, h = 1000, data = new Uint8ClampedArray(4 * w * h);
  let a = 7; const chance = () => (a = Math.imul(a ^ (a >>> 15), 0x2c1b3c6d) + 0x9e3779b9 | 0, (a >>> 0) / 4294967296);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const u = (x - 980) / 330, v = (y - 430) / 330, r = u * u + v * v, l = r < 1 ? Math.max(0, -0.6 * u - 0.5 * v + 0.62 * Math.sqrt(1 - r)) * (0.8 + 0.2 * Math.sin(9 * v + 3 * Math.sin(4 * u))) : 0, star = r >= 1 && chance() > 0.9994 ? 200 * chance() : 0, k = 4 * (y * w + x), n = 6 * chance();
    data[k] = 10 + 225 * l + star + n; data[k + 1] = 11 + 190 * l + star + n; data[k + 2] = 18 + 150 * l + star + n; data[k + 3] = 255;
  }
  return { w, h, data };
})();
let blob = new Blob(), exact = '';
const show = (r: Read) => { $('opened').textContent = JSON.stringify(r, (_, v: unknown) => typeof v === 'bigint' ? String(v) : v, 1); };
async function toBlob(p: Picture) { const c = new OffscreenCanvas(p.w, p.h); c.getContext('2d')!.putImageData(new ImageData(new Uint8ClampedArray(p.data), p.w, p.h), 0, 0); return c.convertToBlob({ type: 'image/png' }); }
async function update() {
  const e = EXAMPLES[Number(scene.value)]!, bare = $<HTMLInputElement>('bare').checked, o = offer(e.record, e.short ?? null, base, { clearance: e.clearance, leaveOutPlace: bare });
  exact = o.exact ?? '';
  const code = o.short?.split('#C')[1];
  $('links').textContent = [`exact  ${exact.length}  ${exact}`, `short  ${o.short?.length ?? 0}  ${o.short ?? 'none: this view has no object, or the place is left out'}`, `to read aloud: ${code ? spaced(code) : 'none'}`, `file: ${o.file.size} bytes`].join('\n');
  $('warn').textContent = o.why ?? '';
  const t = $<HTMLTableElement>('fits'); t.replaceChildren();
  for (const f of [null, ...o.fits]) { const r = t.insertRow(); for (const s of f ? [f.channel.name, String(f.channel.text), f.exact ? 'fits' : 'too long', f.short ? 'fits' : 'none'] : ['Sent by', 'characters', 'exact link', 'short link']) r.insertCell().textContent = s; }
  const m = qr(base + digitsHash(bare ? withoutPlace(e.record) : e.record, { clearance: e.clearance }), 'M'), c = $<HTMLCanvasElement>('qr'), n = m.size + 8, x = c.getContext('2d')!;
  c.width = c.height = n; x.fillStyle = '#fff'; x.fillRect(0, 0, n, n); x.fillStyle = '#000'; m.dark.forEach((d, i) => { if (d) x.fillRect(4 + i % m.size, 4 + Math.floor(i / m.size), 1, 1); });
  blob = await toBlob(design.value && e.short && !bare ? print(ground, { design: design.value as Design, name: $<HTMLInputElement>('name').value, short: e.short, base }) : ground);
  const img = $<HTMLImageElement>('shown'); URL.revokeObjectURL(img.src); img.src = URL.createObjectURL(blob);
}
for (const id of ['scene', 'bare', 'design', 'name']) $(id).addEventListener('input', () => void update());
$('share').onclick = () => void send({ text: exact, picture: blob }).then(s => { $('sent').textContent = s; });
const through = async (id: string) => { const h = await harm(blob, PROFILES.find(p => p.id === id)!), r = await readBlob(h); return { h, r, right: r.ok && addressKey(r.found.short?.at ?? {}) === addressKey(EXAMPLES[Number(scene.value)]!.short?.at ?? {}) }; };
$('harm').onclick = () => void through(service.value).then(({ h, r }) => { $('harmed').textContent = ` ${Math.round(h.size / 1000)} kB, ${r.ok ? 'place found' : r.why}`; show(r); });
$('all').onclick = async () => {
  const t = $<HTMLTableElement>('table'); t.replaceChildren();
  for (const p of PROFILES) { const { h, r, right } = await through(p.id), row = t.insertRow(); for (const s of [p.name, `${Math.round(h.size / 1000)} kB`, right ? 'right place' : r.ok ? 'WRONG PLACE' : 'nothing found', `size ${p.evidence.size}, quality ${p.evidence.quality}`]) row.insertCell().textContent = s; }
  t.dataset.done = '1';
};
$('typed').addEventListener('input', e => show(readText((e.target as HTMLInputElement).value)));
listen(document.body, show);
if (location.hash) show(readText(location.hash));
await update();
document.body.dataset.ready = '1';
