// The guide to try, in a made-up universe: arrive in a system, take pictures, see the page fill, turn to the next. `npx vite`, then /tools/guide/.
// The viewfinder is a stand-in (scene.ts); records, rules, words and keeping are the real ones of src/guide.
import type { Family, Inner } from '../../src/names/pack';
import type { Vec3 } from '../../src/universe/interface';
import { openCatalogue } from '../../src/universe/catalogue';
import { Namer } from '../../src/names/name';
import { numberOf } from '../../src/names/number';
import { letters } from '../../src/share/font';
import { bodiesOf, guidesOfBody } from '../../src/guide/arrive';
import { FAMILY_KIND, universeGuide } from '../../src/guide/layers/universe';
import { systemGuide, type SystemInput } from '../../src/guide/layers/system';
import type { Guide, Page } from '../../src/guide/record';
import { Book, type Store } from '../../src/guide/keep';
import { leaves, whole, type Leaf } from '../../src/guide/open';
import { VOICES } from '../../src/guide/text/maker';
import { answer, BANDS, draw, H, layout, pencil, W, width, type Thing, type View } from './scene';

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T, esc = (s: string) => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]!);
function px(text: string, size = 2): string { let d = ''; const w = letters(text, (x, y) => { d += `M${x} ${y}h1v1h-1z`; }); return `<svg class="bits" role="img" aria-label="${esc(text)}" width="${w * size}" height="${7 * size}" viewBox="0 0 ${Math.max(1, w)} 7" shape-rendering="crispEdges"><path d="${d}"/></svg>`; }
const GALAXY = { level: 10, cell: [107, 334, 77] as Vec3, path: [0] }, STOPS: [Family, Vec3, number][] = [['sunlike star', [526, 0, 0], 1], ['sunlike star', [508, 8, 0], 3], ['yellow-white star', [515, 0, 0], 0], ['sunlike star', [524, 0, 0], 5], ['sunlike star', [514, 9, 0], 6], ['sunlike star', [516, 0, 0], 2], ['sunlike star', [504, 11, 0], 3], ['sunlike star', [515, 1, 0], 4]];
const store: Store = { get: k => { try { return localStorage.getItem(k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch { /* full or shut: the guide then lasts as long as the page */ } } };
const namer = new Namer(openCatalogue(), 1, { life: true, people: true }), home = namer.home(GALAXY)!, book = new Book(store, '1'), universe = universeGuide();
// Stand-in for the album: the last 60 pictures, by id.
let album: Record<string, string> = {}; try { album = JSON.parse(store.get('rosse.album.try') ?? '{}') as Record<string, string>; } catch { album = {}; }
let input: SystemInput, guides: Guide[] = [], here: Guide, things: Thing[] = [], stop = Number(new URLSearchParams(location.search).get('stop') ?? 0), shots = Date.now() % 1e9, shown: Guide, at = '', open = false, time = 0, last = 0;
const view: View = { x: 0, zoom: 1, t: 0, band: 'visible', span: 0, night: false }, plate = $<HTMLCanvasElement>('view'), ctx = plate.getContext('2d')!; plate.width = W; plate.height = H;

function arrive(n: number) {
  stop = (n % STOPS.length + STOPS.length) % STOPS.length; const [family, cell, index] = STOPS[stop]!, inner: Inner = { family, cell, index }, t = home.contents.thing(inner)!, system = home.system(t);
  input = { id: numberOf({ galaxy: GALAXY, inner }).replace(/ /g, ''), name: namer.name({ galaxy: GALAXY, inner })?.name ?? 'A star', seed: t.name, age: t.age, family, system, names: home.worldNames(t, system) };
  const sys = systemGuide(input); guides = [sys]; stand(sys);
}
function stand(g: Guide) { here = g; shown = g; things = layout(g); view.x = things[0]?.x ?? 0; view.zoom = g.layer === 'system' ? 1.6 : 1.4; words(); }
/** Down to the world in the middle of the picture, or on to its life and people; up again. */
function down() {
  if (here.layer === 'system') { const near = things.filter(t => t.page && (t.page.group === 'Planets' || t.page.kind === 'moon')).sort((a, b) => Math.abs(a.x - view.x) - Math.abs(b.x - view.x))[0]; const b = near && bodiesOf(input).find(q => q.id === near.page!.id); if (!b) return; const g = guidesOfBody(input, b, home); if (!g.length) return say([['Nothing to stand on', '']]); guides = [guides[0]!, ...g]; stand(g[0]!); }
  else { const i = guides.indexOf(here); if (guides[i + 1]) stand(guides[i + 1]!); }
}
function up() { const i = guides.indexOf(here); if (i > 0) stand(guides[i - 1]!); }
const PLACE = { universe: 'The universe', system: 'System', world: 'Places', life: 'Life', people: 'People' };
function words() {
  const i = guides.indexOf(here); $('top').innerHTML = `<span>${px(here.layer === 'system' ? here.title : `${here.title.replace(/^(Life on|The people of) /, '')} . ${PLACE[here.layer]}`, 3)}</span><span class="dim">${px(`${view.band}${view.night ? ' . night' : ''}${view.span ? ' . long' : ''}`)}</span>`;
  $('keys').innerHTML = ([['shoot', 'Shoot'], ['band', 'Band'], ['night', 'Night', view.night], ['long', 'Long', !!view.span], ['in', 'In'], ['out', 'Out'], ...(i + 1 < guides.length || here.layer === 'system' ? [['down', here.layer === 'system' ? 'Land' : PLACE[guides[i + 1]!.layer]]] : []), ...(i > 0 ? [['up', 'Back']] : []), ['next', 'Next star'], ['book', 'Guide']] as [string, string, boolean?][]).map(([a, t, on]) => `<button data-do="${a}" tabindex="-1" class="${on ? 'on' : ''}">${px(t)}</button>`).join('');
}
/** Pictures that would make a better plate, until the visitor looks. */
const offered = new Map<string, string>();
let quiet = 0; function say(rows: [string, string][]) { $('sign').innerHTML = rows.slice(0, 3).map(([a, b]) => `<span>${px(a)}${b ? `<span class="new">${px(b)}</span>` : ''}</span>`).join(''); quiet = performance.now() + 2600; }
const LEARNED: Record<string, string> = { plain: 'seen', near: 'near', scale: 'scale', night: 'by night', motion: 'moving', moment: 'the moment', infrared: 'infrared', ultraviolet: 'ultraviolet', xray: 'x-ray', radio: 'radio', sound: 'sound', measure: 'measured' };
const kinds = (p: Page) => { const k: string[] = []; if (p.kind === 'sun') k.push(FAMILY_KIND[input.family] ?? ''); if (p.group === 'Suns' && input.system.suns.length > 1) k.push('double-star'); if (p.kind === 'rings') k.push('ring-shadow'); return k.filter(Boolean); };
function shoot() {
  const img = draw(things, here, view), id = `t${(++shots).toString(36)}`, pic = answer(img, things, here, view, id, kinds); show(img); plate.style.opacity = '0'; setTimeout(() => { plate.style.opacity = '1'; }, 70);
  // Everything in the visible band can be measured here: a ruler is laid across whatever fills the middle.
  const mid = pic.sights.filter(s => s.across > 0.3 * H).sort((a, b) => b.pixels - a.pixels)[0], news = book.take({ ...pic, ...(mid && { measured: { [mid.id]: ['size'] } }) }, [universe, ...guides], { turnS: p => p.layer === 'system' ? 12 : p.layer === 'life' ? 3 : 8 });
  for (const n of news) if (n.better) offered.set(n.page, id);
  if (news.length) { album[id] = plate.toDataURL('image/png'); const k = Object.keys(album); for (const q of k.slice(0, Math.max(0, k.length - 60))) delete album[q]; store.set('rosse.album.try', JSON.stringify(album)); say(news.sort((a, b) => Number(b.opened) - Number(a.opened)).map(n => [n.name, n.opened ? 'new page' : n.learned.length ? LEARNED[n.learned[n.learned.length - 1]!]! : 'a better plate'])); const first = news.find(n => n.guide === here.id) ?? news[0]!; at = first.page; shown = [universe, ...guides].find(g => g.id === first.guide)!; }
}
function show(p: ReturnType<typeof draw>) { ctx.putImageData(new ImageData(p.rgb as Uint8ClampedArray<ArrayBuffer>, W, H), 0, 0); }

// --- the book ---------------------------------------------------------------------
function turn(on: boolean) { open = on; $('book').hidden = !on; if (on) { bookPage(); ($('list').querySelector('[aria-current=true]') as HTMLElement | null)?.focus(); } else $('cam').focus(); }
function bookPage(focus = false) {
  const all = [universe, ...guides], list = ordered(), s = book.settings; if (!list.some(l => l.id === at)) at = (list.find(l => l.leaf.state === 'found') ?? list[0])?.id ?? '';
  $('tabs').innerHTML = all.map(g => `<button data-guide="${esc(g.id)}" aria-current="${g === shown}">${px(g.layer === 'system' || g.layer === 'universe' ? g.title.replace('The ', '') : PLACE[g.layer])}</button>`).join('') + `<button class="end" data-do="book">${px('Camera')}</button>`;
  let group = ''; $('list').innerHTML = list.map(({ id, leaf }) => { const g = groupOf(leaf), h = g !== group ? `<h2>${px((group = g), 1.5)}</h2>` : ''; return `${h}<button data-page="${esc(id)}" aria-current="${id === at}"${leaf.state === 'empty' ? ' aria-label="A page not yet filled"' : ''}>${leaf.state === 'found' ? px(leaf.shown.page.name, 1.5) : '<i class="hole"></i>'}</button>`; }).join('');
  const now = list.find(l => l.id === at)?.leaf, page = $('page');
  if (!now) page.innerHTML = `<div class="plate none">${px('Nothing here yet')}</div>`;
  else if (now.state === 'empty') page.innerHTML = `<div class="plate none">${now.hint ? '' : px('Not yet seen')}</div>${now.hint ? `<p class="beside">${esc(now.hint)}</p>` : ''}`;
  else {
    const { page: p, find: f, parts, beside } = now.shown, img = album[f.plate], first = parts.filter(q => q.needs === 'plain'), rest = parts.filter(q => q.needs !== 'plain'), src = (q: { source?: string }) => q.source ? ` <a href="${esc(q.source)}" target="_blank" rel="noreferrer noopener">source</a>` : '';
    page.innerHTML = `<div class="plates${s.drawing && img ? ' two' : ''}">${img ? `<img class="plate" src="${img}" alt="Your picture of ${esc(p.name)}">${s.drawing ? '<canvas class="plate" id="pencil" width="288" height="180" role="img" aria-label="Pencil drawing"></canvas>' : ''}` : `<div class="plate none">${px('Picture not in the album')}</div>`}</div>${offered.has(p.id) ? `<button class="swap" data-do="swap">${px('Use the newer picture')}</button>` : ''}<div class="head">${px(p.name, 3)}${p.own ? px(p.own, 2) : ''}<span class="made">${px(p.truth === 'known' ? 'Real knowledge' : 'Of this universe only', 1.5)}</span></div><div class="under">${px(`${p.kind === 'kind' ? p.group : p.kind}${f.theirs ? ' . a friend\'s picture' : ''}`, 1.5)}</div>`
      + (p.truth === 'known' ? first.map(q => `<p>${esc(q.text)}${src(q)}</p>`).join('') : first.map(q => `<p>${esc(q.text)}</p>`).join('')) + (beside ? `<p class="beside">${esc(beside)}</p>` : '') + rest.map(q => `<div class="learned"><span class="px">${px(LEARNED[q.needs]!, 1.5)}</span><p>${esc(q.text)}${src(q)}</p></div>`).join('') + (whole(shown, book) ? `<p class="beside">Every page of this guide is open.</p>` : '') + `<input id="note" maxlength="500" placeholder="A line of your own" aria-label="A line of your own" value="${esc(f.note ?? '')}">`;
    if (s.drawing && img) { const im = new Image(); im.onload = () => { const c = document.getElementById('pencil') as HTMLCanvasElement | null, q = c?.getContext('2d', { willReadFrequently: true }); if (!q) return; q.drawImage(im, 0, 0); const d = q.getImageData(0, 0, W, H); d.data.set(pencil(d.data, W, H)); q.putImageData(d, 0, 0); }; im.src = img; }
    $<HTMLInputElement>('note').onchange = e => book.note(shown.id, p.id, (e.target as HTMLInputElement).value);
  }
  page.scrollTop = 0; const EMPTY = { none: 'Empty pages: off', blank: 'Empty pages: blank', hint: 'Empty pages: hints' };
  $('foot').innerHTML = ([['voice', VOICES[s.voice as keyof typeof VOICES]?.name ?? 'Voice'], ['empty', EMPTY[s.empty]], ['drawing', 'Pencil', s.drawing], ['guide', s.on ? 'Guide on' : 'Guide off', !s.on]] as [string, string, boolean?][]).map(([a, t, on]) => `<button data-do="${a}" class="${on ? 'on' : ''}">${px(t, 1.5)}</button>`).join('') + `<button class="end" data-do="save">${px('Save', 1.5)}</button><button data-do="load">${px('Load', 1.5)}</button>`;
  const cur = $('list').querySelector('[aria-current=true]') as HTMLElement | null; cur?.scrollIntoView({ block: 'nearest', inline: 'nearest' }); if (focus) cur?.focus();
}
/** By group, in the order in which the groups first come. */
function ordered() { const l = leaves(shown, book, [universe, ...guides]), g = [...new Set(l.map(q => groupOf(q.leaf)))]; return l.sort((a, b) => g.indexOf(groupOf(a.leaf)) - g.indexOf(groupOf(b.leaf))); }
const groupOf = (l: Leaf) => l.state === 'found' ? l.shown.page.group : l.group;
function step(d: number) { const l = ordered(); at = l[Math.min(l.length - 1, Math.max(0, l.findIndex(q => q.id === at) + d))]?.id ?? at; bookPage(true); }
function shelf(d: number) { const all = [universe, ...guides]; shown = all[(all.indexOf(shown) + d + all.length) % all.length]!; at = ''; bookPage(true); }
function save() { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([book.export()], { type: 'application/json' })); a.download = 'guide.json'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000); }
function load() { const f = document.createElement('input'); f.type = 'file'; f.accept = 'application/json,.json'; f.onchange = async () => { const t = f.files?.[0]; if (!t) return; try { book.import(await t.text()); bookPage(); } catch (e) { say([[e instanceof Error ? e.message : 'Not a guide', '']]); } }; f.click(); }
const DO: Record<string, () => void> = {
  shoot, book: () => turn(!open), band: () => { view.band = BANDS[(BANDS.indexOf(view.band) + 1) % BANDS.length]!; words(); }, night: () => { view.night = !view.night; words(); }, long: () => { view.span = view.span ? 0 : 6; words(); }, in: () => { view.zoom = Math.min(8, view.zoom * 1.35); }, out: () => { view.zoom = Math.max(0.35, view.zoom / 1.35); }, down, up, next: () => arrive(stop + 1),
  swap: () => { const q = offered.get(at); if (q) { book.plate(shown.id, at, q, 1); offered.delete(at); bookPage(true); } },
  voice: () => { const v = Object.keys(VOICES); book.set({ voice: v[(v.indexOf(book.settings.voice) + 1) % v.length]! }); bookPage(); }, empty: () => { const v = ['none', 'blank', 'hint'] as const; book.set({ empty: v[(v.indexOf(book.settings.empty) + 1) % 3]! }); bookPage(); }, drawing: () => { book.set({ drawing: !book.settings.drawing }); bookPage(); }, guide: () => { book.set({ on: !book.settings.on }); bookPage(); }, save, load,
};
addEventListener('click', e => { const b = (e.target as Element).closest('button'); if (!b) return; if (b.dataset.do) { DO[b.dataset.do]?.(); const again = open && document.querySelector<HTMLElement>(`#book [data-do="${b.dataset.do}"]`); if (again) again.focus(); } else if (b.dataset.page) { at = b.dataset.page; bookPage(true); } else if (b.dataset.guide) { shown = [universe, ...guides].find(g => g.id === b.dataset.guide)!; at = ''; bookPage(true); } });
// Direct keys and a pad for this page only: in the engine these are actions of cloud/controls.
const held = new Set<string>(), KEYS: Record<string, string> = { Space: 'shoot', KeyB: 'band', KeyN: 'night', KeyL: 'long', Enter: 'down', Backspace: 'up', KeyX: 'next', KeyG: 'book' };
addEventListener('keydown', e => { if ((e.target as Element).tagName === 'INPUT') { if (e.key === 'Escape') (e.target as HTMLElement).blur(); return; } if (e.ctrlKey || e.metaKey || e.altKey) return; if (open) { const d: Record<string, () => void> = { ArrowDown: () => step(1), ArrowUp: () => step(-1), ArrowRight: () => shelf(1), ArrowLeft: () => shelf(-1), Escape: () => turn(false), KeyG: () => turn(false) }; if (d[e.code]) { e.preventDefault(); d[e.code]!(); } return; } if (KEYS[e.code]) { e.preventDefault(); if (!e.repeat) DO[KEYS[e.code]!]!(); } else held.add(e.code); });
addEventListener('keyup', e => held.delete(e.code)); addEventListener('blur', () => held.clear());
let drag: { x: number; from: number; id: number } | null = null; const pinch = new Map<number, [number, number]>(); let gap = 0;
$('cam').addEventListener('pointerdown', e => { if ((e.target as Element).closest('button')) return; pinch.set(e.pointerId, [e.clientX, e.clientY]); drag = { x: e.clientX, from: view.x, id: e.pointerId }; gap = 0; }); addEventListener('pointerup', e => { pinch.delete(e.pointerId); drag = null; }); addEventListener('pointercancel', e => { pinch.delete(e.pointerId); drag = null; });
addEventListener('pointermove', e => { if (!pinch.has(e.pointerId)) return; pinch.set(e.pointerId, [e.clientX, e.clientY]); if (pinch.size === 2) { const [a, b] = [...pinch.values()] as [[number, number], [number, number]], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (gap) view.zoom = Math.min(8, Math.max(0.35, view.zoom * d / gap)); gap = d; } else if (drag?.id === e.pointerId) view.x = drag.from - (e.clientX - drag.x) / (plate.clientWidth / W) / view.zoom; });
$('cam').addEventListener('wheel', e => { e.preventDefault(); view.zoom = Math.min(8, Math.max(0.35, view.zoom * Math.exp(-e.deltaY * 0.0015))); }, { passive: false });
let swipe = 0; $('page').addEventListener('touchstart', e => { swipe = e.touches[0]!.clientX; }, { passive: true }); $('page').addEventListener('touchend', e => { const d = e.changedTouches[0]!.clientX - swipe; if (Math.abs(d) > 70) step(d < 0 ? 1 : -1); });
const was: boolean[] = []; function pad(dt: number) {
  const p = [...navigator.getGamepads?.() ?? []].find(q => q?.connected && q.mapping === 'standard'); if (!p) return; const hit = (i: number) => { const n = !!p.buttons[i]?.pressed, r = n && !was[i]; was[i] = n; return r; }, b = Array.from({ length: 16 }, (_, i) => hit(i)), ax = Math.abs(p.axes[0]!) > 0.15 ? p.axes[0]! : 0, ay = Math.abs(p.axes[3] ?? 0) > 0.15 ? p.axes[3]! : 0;
  if (open) { if (b[12]) step(-1); if (b[13]) step(1); if (b[4]) shelf(-1); if (b[5]) shelf(1); if (b[1] || b[3]) turn(false); $('page').scrollTop += ay * dt * 900; return; }
  view.x += ax * 150 * dt / view.zoom; view.zoom = Math.min(8, Math.max(0.35, view.zoom * Math.exp(-ay * dt * 1.5))); if (b[0]) shoot(); if (b[3]) turn(true); if (b[1]) up(); if (b[2]) down(); if (b[5]) DO.band!(); if (b[4]) DO.night!(); if (b[7]) DO.long!(); if (b[9]) DO.next!();
}
function size() { const k = Math.max(1, Math.floor(Math.min(innerWidth / W, innerHeight / H) * devicePixelRatio)) / devicePixelRatio; plate.style.width = `${W * k}px`; plate.style.height = `${H * k}px`; } addEventListener('resize', size); size();
function frame(now: number) { const dt = Math.min(0.1, (now - last) / 1000); last = now; time += dt; view.t = time; pad(dt); if (!open) { const v = 130 * dt / view.zoom; if (held.has('ArrowRight') || held.has('KeyD')) view.x += v; if (held.has('ArrowLeft') || held.has('KeyA')) view.x -= v; if (held.has('ArrowUp') || held.has('KeyW')) view.zoom = Math.min(8, view.zoom * (1 + 1.4 * dt)); if (held.has('ArrowDown') || held.has('KeyS')) view.zoom = Math.max(0.35, view.zoom * (1 - 1.4 * dt)); view.x = Math.min(width(things), Math.max(0, view.x)); show(draw(things, here, view)); } if (quiet && now > quiet) { $('sign').innerHTML = ''; quiet = 0; } requestAnimationFrame(frame); }
arrive(stop); $('cam').focus(); requestAnimationFrame(frame);
Object.assign(window, { guideTest: { book, view, go: (i: number) => { const t = things.filter(q => q.page)[i]; if (t) view.x = t.x; return t?.page?.name; }, count: () => things.filter(q => q.page).length, ids: () => here.pages.map(p => p.id) } });
