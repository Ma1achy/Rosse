import '../../../src/alien/ossar-code';
import { it } from 'vitest';
import { KINDS } from '../../../src/kinds/index';
import { layoutsOf } from '../../../src/engine/compose';
import { cellsRound, placing, settingsOf, type NearGround } from '../../../src/engine/place';
import { namedPlace } from '../../../src/ui/by-name';
import { systemFrames } from '../../../src/photometric/body/scene';
import { pagesCome } from '../interface/by-name';
import { ItemIndex, FramesNow, seen } from '../../../src/engine/items';
import { inPixels, outOfRange, pick, wanted, MOST_ITEMS } from '../../../src/engine/choose';
import { jobKey } from '../../../src/engine/jobs';
import { cameraFocalPx, defaultCamera } from '../../../src/core/camera';
/** First pass (FIRST): every living place, cells asked for with and without the mend, and rows guessed from a few cells of each layer. Second: the fullest ones whole, what the host would do with them. Nothing is drawn and no mesh is made: their size is what the kind's record says. */
import v8 from 'node:v8'; import vm from 'node:vm';
v8.setFlagsFromString('--expose_gc'); const gc = vm.runInNewContext('gc') as () => void;
const PLACES = (process.env.PLACES ?? 'place-bog place-p-redstar place-p-beech place-meadow place-c-fungi place-p-gale place-p-oakwood place-c-flowers place-p-winter place-p-deadwood place-p-hedgerow').split(' ');
const MB = (w: number) => (w * 4 / 1e6).toFixed(1);
const top = (by: Record<string, number>, show: (x: number) => string | number = x => x, n = 5) => Object.entries(by).filter(x => x[1]).sort((a, b) => b[1] - a[1]).slice(0, n).map(([k, w]) => `${k} ${show(w)}`).join(', ') || '-';
async function open(id: string) {
  const n = namedPlace(id)!; await n.soon(); pagesCome(id); const s = n.make(0n as never), world = s.spheres.find(x => x.id === 'world')!, frames = systemFrames(s), solid = frames.solid.find(x => x.ground.id.endsWith('/world/ground'))!, cam = n.camera(s, 10), eyeM = [...cam.place!.at.offset] as [number, number, number], l = Math.hypot(...eyeM);
  const near: NearGround = { body: 'world', frame: solid.ground.id, radiusM: world.radiusM, gravity: world.gravity!, seed: 1, eyeM, highM: solid.height?.(eyeM.map(x => x / l) as never) ?? 0, land: world.land! };
  const on = KINDS.filter(k => k.wanted?.(s) || k.with && KINDS.find(q => q.id === k.with)?.wanted?.(s)), source = placing(KINDS), chosen = (k: any) => settingsOf(k, ((k.with ? KINDS.find(q => q.id === k.with)! : k).wanted?.(s) ?? {}) as never);
  const run = (k: any, c: any, layer: number) => (source.jobs!.cell!.run as any)({ kind: k.id, cell: { ...c, layer }, ground: { ...near, eyeM: [0, 0, 0], highM: undefined }, settings: chosen(k), on: on.map(x => x.id) }).items as any[];
  return { s, near, on: on.filter(k => k.place && (chosen(k) as any).amount !== 0), run, frames, cam };
}
for (const id of PLACES) it(`counts ${id}`, async () => {
    const t0 = Date.now(), appendFileSync = (_: string, t: string) => console.log('FULL ' + t.trim()), WHOLE = '';
    try {
      gc(); const m0 = process.memoryUsage(), { s, near, on, run, frames, cam } = await open(id);
      const camera = { ...defaultCamera(1600, 1000), ...cam, width: 1600, height: 1000 } as any, sizes = new Map<string, number>(), made = new Map<string, any[]>(), now = new FramesNow(camera, { scene: s.frame, ...frames } as never, s.time), focal = cameraFocalPx(camera);
      for (const mended of [false, true]) {
        const g = mended ? near : { ...near, highM: 0 }, index = new ItemIndex(); let jobs = 0, slowest = 0, items = 0, pieces = 0, wantCells = 0;
        const want = on.flatMap(k => k.place!.layers.flatMap((q, layer) => cellsRound(g, q.cellM, q.reachM).map((c, i, a) => ({ k, c: { ...c, layer }, layer, far: i / a.length })))); wantCells = want.length;
        const list = want.sort((a, b) => a.far - b.far).slice(0, 3000), lost: Record<string, number> = {}; for (const x of want.slice(3000)) lost[x.k.id] = (lost[x.k.id] ?? 0) + 1;
        for (const { k, c, layer } of list) { const t = performance.now(), key = `${k.id} ${JSON.stringify(c)}`, items_ = made.get(key) ?? run(k, c, layer); made.set(key, items_); slowest = Math.max(slowest, performance.now() - t); jobs++; items += items_.length; for (const i of items_) pieces += i.pieces?.length ?? 1; index.put(c, k, items_); }
        const all = [...index.all()].map(e => seen(e, now)).filter(x => !!x) as any[], p = pick(all, camera, focal), free = pick(all, camera, focal, Infinity), cut: Record<string, number> = {}; for (const x of free.items.slice(MOST_ITEMS)) cut[x.entry.kind.id] = (cut[x.entry.kind.id] ?? 0) + 1;
        const inP = new Set(p.items), side = all.filter(x => !inP.has(x) && !outOfRange(x) && x.distM < 1024), beside = side.slice(0, MOST_ITEMS - p.items.length);
        let rows = 0, meshes = 0, real = 0, meshMs = 0, failed = 0; const rby: Record<string, number> = {}; if (mended) made.clear(); gc(); const kept = process.memoryUsage().heapUsed; const by: Record<string, number> = {}, keys = new Set<string>(), mby: Record<string, number> = {};
        for (const x of [...p.items, ...beside]) { const k = x.entry.kind, d = x.entry.item.data, { row, piece } = layoutsOf(k), w = row.words + (x.entry.item.pieces?.length ?? 1) * piece.words; rows += w; by[k.id] = (by[k.id] ?? 0) + w;
          const at = wanted(k.levels, d, inP.has(x) ? inPixels(Math.max(x.distM, .02), focal, 1) : { lengthM: 2 * Math.max(16, x.distM) / 1024, light: 1 }), l = k.levels[at]; for (const q of [l, ...l.more ?? []]) if (q.needs?.job) { const key = jobKey(k, q.needs.job, k.jobs[q.needs.job].of?.(d) ?? d); if (!keys.has(key)) { keys.add(key); const w = l.bytes(d) / 4 / (1 + (l.more?.length ?? 0)); meshes += w; mby[k.id] = (mby[k.id] ?? 0) + w; try { const t = performance.now(); let n = sizes.get(key) ?? -1; if (n < 0) { const m = (k.jobs[q.needs.job] as any).run(k.jobs[q.needs.job].of?.(d) ?? d); n = m.words.length + m.index.length as number; sizes.set(key, n); } real += n; rby[k.id] = (rby[k.id] ?? 0) + n; meshMs += performance.now() - t; } catch (e) { failed++; } } } }
        const m1 = process.memoryUsage();
        appendFileSync(WHOLE, [id, mended ? 'with' : 'without', `cells ${wantCells} (over 3000: ${top(lost)})`, `jobs ${jobs}, slowest ${(slowest / 1e3).toFixed(1)} s`, `things ${items}, pieces ${pieces}`, `in picture ${free.items.length}, over cap ${p.over} (${top(cut)})`, `beside ${side.length}, given a place ${beside.length}`, `rows ${MB(rows)} MB (${top(by, MB)})`, `meshes ${keys.size}, ${MB(meshes)} MB (${top(mby, MB)})`, true ? `really made ${MB(real)} MB (${top(rby, MB)}) in ${(meshMs / 1e3).toFixed(0)} s, failed ${failed}` : '-', `of 134.2 MB`, `things held after a clean-up ${((kept - m0.heapUsed) / 1e6).toFixed(0)} MB`, `one worker for all: heap ${((m1.heapUsed - m0.heapUsed) / 1e6).toFixed(0)} MB, buffers and wasm ${((m1.external - m0.external) / 1e6).toFixed(0)} MB`, `${((Date.now() - t0) / 1e3).toFixed(0)} s`].join('\t') + '\n');
      }
    } catch (e) { appendFileSync(WHOLE, `${id}\tFAILED ${(e as Error).stack!.slice(0, 400).replace(/\n/g, ' ')}\n`); }
}, 3600000);
