// Records, stored maps and passes for the shared object march. Runs in a browser without a build step; the checks and the timing page both use it.
const F = GPUBufferUsage, T = GPUTextureUsage, TAU = 2 * Math.PI, ROWS = 16;
const f32b = s => new Float32Array(Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer);
export const get = async (u, as = 'json') => { const r = await fetch(u); if (!r.ok) throw Error(u + ' ' + r.status); return r[as](); };
// The shaders are read where the engine keeps them, so any plain server of the folder `photoreal` (or of the repository) will do.
const shader = n => get(new URL(`../../../src/shaders/photometric/volume/object-${n}.wgsl`, import.meta.url), 'text');
const unzip = async u => { const r = await fetch(u); if (!r.ok) throw Error(u + ' ' + r.status); let b = new Uint8Array(await r.arrayBuffer()); if (b[0] === 0x1f && b[1] === 0x8b) b = new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()); return b; };      // some servers unpack .gz themselves
const half = v => { const f = new Float32Array([v]), x = new Uint32Array(f.buffer)[0], s = x >>> 16 & 0x8000, e = (x >>> 23 & 255) - 112, m = x >>> 13 & 1023; return e <= 0 ? s : e >= 31 ? s | 0x7bff : s | e << 10 | m; };
// The hash of compact-look-2, so that the same seed gives the same disc.
export const rnd = (i, j, k, s) => { let h = Math.imul(i, 0x8da6b343) ^ Math.imul(j, 0xd8163841) ^ Math.imul(k, 0xcb1ab31f) ^ Math.imul(s, 0x9e3779b1); h ^= h >>> 15; h = Math.imul(h, 0x2c1b3c6d); h ^= h >>> 12; h = Math.imul(h, 0x297a2d39); h ^= h >>> 15; return (h >>> 8) / 16777216; };

export async function device(stats) {
  const ad = await navigator.gpu.requestAdapter({ powerPreference: 'high-performance' }); if (!ad) throw Error('no WebGPU');
  const time = ad.features.has('timestamp-query'), d = await ad.requestDevice({ requiredFeatures: time ? ['timestamp-query'] : [], requiredLimits: stats ? { maxStorageBufferBindingSize: ad.limits.maxStorageBufferBindingSize, maxBufferSize: ad.limits.maxBufferSize } : { maxBufferSize: Math.min(ad.limits.maxBufferSize, 1 << 28), maxStorageBufferBindingSize: Math.min(ad.limits.maxStorageBufferBindingSize, 1 << 28) } });
  d.addEventListener('uncapturederror', e => console.log('GPU ' + e.error.message.slice(0, 900))); d.time = time; d.name_ = `${ad.info?.vendor ?? ''} ${ad.info?.architecture ?? ''} ${ad.info?.description ?? ''}`.trim(); return d;
}
export const buffer = (d, data, usage) => { const b = d.createBuffer({ size: Math.max(16, data.byteLength + 3 & ~3), usage: usage | F.COPY_DST }); d.queue.writeBuffer(b, 0, data); return b; };
const texture = (d, size, format, usage, dimension = '2d', mipLevelCount = 1) => d.createTexture({ size, format, usage: usage | T.TEXTURE_BINDING | T.COPY_DST, dimension, mipLevelCount });
async function module(d, code) { const m = d.createShaderModule({ code }); for (const x of (await m.getCompilationInfo()).messages) if (x.type === 'error') console.log(`WGSL ${x.lineNum}: ${x.message} | ${code.split('\n')[x.lineNum - 1]}`); return m; }

/** Everything the march binds, and the passes that fill it. `kinds` are the objects' stored parts, `place` puts records into the scene. */
export class Objects {
  static async make(d, base, { count = false, flow = 'data/flow-full.gz', flowRows = 1024, cols = 512, shells = ['data/shell0.bin'], discs = ['disc'], jet = true, tool } = {}) {
    const o = Object.assign(new Objects(), { d, count, cols, flowRows }), src = p => get(base + p, 'text'), buf = async p => new Uint8Array(await get(base + p, 'arrayBuffer'));
    const march = await shader('march'), bake = await shader('bake'), pass = await src(tool ?? 'pass.wgsl'), turn = await shader('turn'), few = (await shader('few')).replace('//of_pixel', () => turn), orbit = await shader('orbit'), fill = (await shader('fill')).replace('//of_pixel', () => turn);
    o.rep = d.createSampler({ addressModeU: 'repeat', magFilter: 'linear', minFilter: 'linear', mipmapFilter: 'linear' }); o.lin = d.createSampler({ magFilter: 'linear', minFilter: 'linear' });
    // Discs
    const fj = await get(base + 'data/flow.json'), dims = flow === 'data/flow' ? [fj.frames, fj.rows, fj.cols] : fj.full, loop = flow.endsWith('.gz') ? await unzip(base + flow) : await buf(flow + '.bin'); o.loopDims = dims;
    o.loop = texture(d, [dims[2], dims[1], dims[0]], 'rg8unorm', 0); d.queue.writeTexture({ texture: o.loop }, loop, { bytesPerRow: 2 * dims[2], rowsPerImage: dims[1] }, [dims[2], dims[1], dims[0]]);
    const nd = Math.max(1, discs.length), mips = 6; o.mips = mips;
    o.flow = texture(d, [cols, flowRows, 2 * nd], 'rgba8unorm', T.STORAGE_BINDING, '2d', mips); o.shape = texture(d, [512, 256, nd], 'rgba16float', T.STORAGE_BINDING); o.table = texture(d, [1024, 2 * nd], 'rgba16float', 0);
    o.discs = []; for (const [i, n] of discs.entries()) o.discs.push(await o.disc(i, await get(base + `data/${n}.json`)));
    o.orbit = texture(d, [512, 512], 'rgba16float', T.STORAGE_BINDING); o.sweep = texture(d, [512, 1], 'rgba32float', T.STORAGE_BINDING); o.orbitU = d.createBuffer({ size: 16, usage: F.UNIFORM | F.COPY_DST });
    // Bricks
    if (jet) {
      const h = o.jet = await get(base + 'data/jet.json'); o.index = texture(d, h.index, 'r32uint', 0, '3d'); d.queue.writeTexture({ texture: o.index }, await buf('data/jet-index.bin'), { bytesPerRow: 4 * h.index[0], rowsPerImage: h.index[1] }, h.index);
      o.atlas = texture(d, h.atlas, 'rgba8unorm', 0, '3d'); d.queue.writeTexture({ texture: o.atlas }, await unzip(base + 'data/jet-atlas.gz'), { bytesPerRow: 4 * h.atlas[0], rowsPerImage: h.atlas[1] }, h.atlas); o.scale = buffer(d, await buf('data/jet-scale.bin'), F.STORAGE);
    } else { o.index = texture(d, [1, 1, 1], 'r32uint', 0, '3d'); o.atlas = texture(d, [1, 1, 1], 'rgba8unorm', 0, '3d'); o.scale = buffer(d, new Float32Array(8), F.STORAGE); }
    // Shells
    const sj = await get(base + 'data/shell.json'); o.shells = shells.map(f => sj.find(s => f.endsWith(s.file))); const S = o.shells[0] ?? { width: 1, height: 1 };
    o.shell = texture(d, [S.width, S.height, Math.max(1, shells.length)], 'rgba16float', 0); for (const [i, f] of shells.entries()) d.queue.writeTexture({ texture: o.shell, origin: [0, 0, i] }, await buf(f), { bytesPerRow: 8 * S.width, rowsPerImage: S.height }, [S.width, S.height, 1]);
    // Pipelines
    const bm = await module(d, bake), code = march + pass; const pipe = (m, entryPoint, constants) => d.createComputePipelineAsync({ layout: 'auto', compute: { module: m, entryPoint, constants } });
    const fm = await module(d, fill); [o.pFlow, o.pHalve, o.pShape, o.pMarch, o.pRays, o.pMoved, o.pFill, o.pOrbit] = await Promise.all([pipe(bm, 'flow'), pipe(bm, 'halve'), pipe(bm, 'shape'), pipe(await module(d, code), 'main', { OM_COUNT: count ? 1 : 0 }), pipe(await module(d, march + few), 'rays'), pipe(fm, 'moved'), pipe(fm, 'fill'), pipe(await module(d, orbit), 'orbit')]);
    o.fine = d.createBuffer({ size: 65536, usage: F.STORAGE | F.COPY_DST }); o.frame = d.createBuffer({ size: 256, usage: F.UNIFORM | F.COPY_DST });
    const e = d.createCommandEncoder(); for (const x of o.discs) o.bakeShape(e, x); d.queue.submit([e.finish()]); for (const x of o.discs) o.turn(x, 0); return o;
  }
  /** One disc's fixed part: tables, ring slots, parameters. Lengths are divided by `unit` so that a hole's mass can be 1. */
  async disc(i, j) {
    const { d } = this, P = j.P, unit = P.bh > 0 ? P.M : P.rd, colour = f32b(j.colour), temp = f32b(j.temperature), row = new Uint16Array(4 * 1024 * 2);
    for (let k = 0; k < 1024; k++) { for (let c = 0; c < 3; c++) row[4 * k + c] = half(colour[3 * k + c]); const t = k < 512 ? temp[511 - k] : temp[0]; row[4 * (1024 + k)] = half(t); }
    d.queue.writeTexture({ texture: this.table, origin: [0, 2 * i] }, row, { bytesPerRow: 8192, rowsPerImage: 2 }, [1024, 2]);
    // Rows of the flow maps: from the inner edge, but no further in than five powers of e (nearer views move the window).
    const top = Math.log(j.high ?? 1.32), low = Math.max(Math.log(P.rin * .9 / P.rd), j.low ?? -99), span = top - low;
    // How strongly each colour grows with a shift of the light, for the gas 8 M from a hole: the slope of the colour table there.
    const lt = P.M > 0 ? temp[Math.min(511, Math.round(-Math.log(8 * P.M / P.rd) / 13.8155 * 511))] : 9, q = Math.max(8, Math.min(1015, Math.round((lt / Math.LN10 - 2.7) / 7.8 * 1023))), power = [0, 1, 2].map(c => (colour[3 * (q + 4) + c] - colour[3 * (q - 4) + c]) / (8 * 7.8 / 1023 * Math.LN10));
    return { i, j, P, power, unit, low, span, uni: [0, 1, 2].map(() => d.createBuffer({ size: 64, usage: F.UNIFORM | F.COPY_DST })), rings: [1, 4].map(() => null), steep: 0, cam: j.cam };
  }
  uniforms(x, k, first) { const { P } = x, mul = k ? 4 : 1; return Float32Array.of(x.low, x.span, this.cols, this.flowRows, mul, first, x.j.seed, k, P.rd, P.shock, P.bulge, P.phi_i, P.r_i, P.warp, P.warp_ph, x.j.span / this.loopDims[0]); }
  bakeShape(e, x) {
    const { d } = this; d.queue.writeBuffer(x.uni[2], 0, this.uniforms(x, 0, 0)); const p = e.beginComputePass(); p.setPipeline(this.pShape);
    p.setBindGroup(0, d.createBindGroup({ layout: this.pShape.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: x.uni[2] } }, { binding: 5, resource: this.shape.createView({ dimension: '2d', baseArrayLayer: x.i, arrayLayerCount: 1 }) }] })); p.dispatchWorkgroups(64, 32); p.end();
    // Steepest height over radius the march must look below: five heights of the thickest place, eddies and warp included.
    const { P: Q } = x; x.steep = 5.2 * Q.hr * 1.02 * (1 + 1.15 * Q.bulge * (Q.bulge > 0 ? 1 : 0) + .45 * Q.shock * .3) + 1.2 * Math.abs(Q.warp);
  }
  /** The disc's clock. Ring phases are kept in double precision here, so any time works. Returns the table for one page. */
  rings(x, t, k) {
    const mul = [1, 4, 17][k], w = .5 / mul, nf = this.loopDims[0], first = Math.floor((x.low - .04) / w) - 1, n = Math.ceil((x.low + x.span) / w) + 2 - first, a = new Float32Array(4 * n), om = x.P.gm * x.P.rd ** -1.5, sd = [0, 50, 90][k];
    for (let q = 0; q < n; q++) {
      const id = first + q, turns = om * Math.exp(-1.5 * id * w) * t / TAU + 32 * rnd(id, mul, 7, x.j.seed + sd), c = turns / x.j.span, f = (c - Math.floor(c)) * nf, i = Math.min(Math.floor(f), nf - 1), off = rnd(id, mul, 9, x.j.seed + sd) - ((mul - 1) * turns) % 1;
      a.set([i, (i + 1) % nf, f - i, off + (k < 2 ? dimsShift(this) : 0)], 4 * q);
    }
    return { a, first };
  }
  /** every: frames between two makings of the same map; in between the march turns the old one, ring by ring. */
  turn(x, t, every = 1) { x.t = t; x.count = (x.count ?? -1) + 1; x.baked ??= [NaN, NaN]; x.due = [0, 1].map(k => every < 2 || Number.isNaN(x.baked[k]) || x.count % every === k * (every >> 1)); x.due.forEach((y, k) => { if (y) x.baked[k] = t; }); for (const k of [0, 1]) { const { a, first } = this.rings(x, t, k); if (!x.rings[k] || x.rings[k].size < a.byteLength) x.rings[k] = buffer(this.d, a, F.STORAGE); else this.d.queue.writeBuffer(x.rings[k], 0, a); this.d.queue.writeBuffer(x.uni[k], 0, this.uniforms(x, k, first)); } x.groups = null;
    const { a, first } = this.rings(x, t, 2); x.fine0 = first; x.fineRow = 0; for (let q = 0; q < x.i; q++) x.fineRow += this.discs[q].fineN; x.fineN = a.length / 4; if (x.fineRow + x.fineN > 4096) throw Error('rings'); this.d.queue.writeBuffer(this.fine, 16 * x.fineRow, a); }
  /** Fill both pages of a disc's flow for its present time, with coarser levels. */
  bakeFlow(p, x) {
    const { d } = this, view = (page, m) => this.flow.createView({ dimension: '2d', baseArrayLayer: page, arrayLayerCount: 1, baseMipLevel: m, mipLevelCount: 1 });
    x.groups ??= [0, 1].map(k => [d.createBindGroup({ layout: this.pFlow.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: x.uni[k] } }, { binding: 1, resource: this.loop.createView({ dimension: '2d-array' }) }, { binding: 2, resource: this.rep }, { binding: 3, resource: { buffer: x.rings[k] } }, { binding: 4, resource: view(2 * x.i + k, 0) }] }),
      ...Array.from({ length: this.mips - 1 }, (_, m) => d.createBindGroup({ layout: this.pHalve.getBindGroupLayout(0), entries: [{ binding: 2, resource: this.rep }, { binding: 4, resource: view(2 * x.i + k, m + 1) }, { binding: 6, resource: view(2 * x.i + k, m) }] }))]);
    for (const [k, g] of x.groups.entries()) if (x.due[k]) { p.setPipeline(this.pFlow); p.setBindGroup(0, g[0]); p.dispatchWorkgroups(Math.ceil(this.cols / 8), Math.ceil(this.flowRows / 8)); p.setPipeline(this.pHalve); for (let m = 1; m < this.mips; m++) { p.setBindGroup(0, g[m]); p.dispatchWorkgroups(Math.max(1, Math.ceil((this.cols >> m) / 8)), Math.max(1, Math.ceil((this.flowRows >> m) / 8))); } }
  }

  /** Light paths round a hole for a camera this many M away. Made again only when that distance changes. */
  paths(r0) {
    if (this.r0 === r0) return; this.r0 = r0; const { d } = this, s = Math.asin(Math.sqrt(27 * (1 - 2 / r0)) / r0); this.edgeAngle = r0 < 3 ? Math.PI - s : s; d.queue.writeBuffer(this.orbitU, 0, Float32Array.of(r0, this.edgeAngle, 9, 512));
    const e = d.createCommandEncoder(), p = e.beginComputePass(); p.setPipeline(this.pOrbit); p.setBindGroup(0, d.createBindGroup({ layout: this.pOrbit.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: this.orbitU } }, { binding: 1, resource: this.orbit.createView() }, { binding: 2, resource: this.sweep.createView() }] })); p.dispatchWorkgroups(512); p.end(); d.queue.submit([e.finish()]);
  }
  /** Records. at: centre in scene units from the scene's origin; size: scene units a unit of the object. */
  layer(x, { at = [0, 0, 0], size = x.unit, X = [1, 0, 0], Y = [0, 1, 0], total = [0, 0, 0], spread = 0, dt = 0 } = {}) {
    const { P, unit: u } = x, r = new Float32Array(4 * ROWS);
    r.set([...at.map(v => v / size), 1, ...X, size, ...Y, 1.25 * P.rd / u, ...total, spread, P.rd / u, P.rin / u, P.hr, P.tau, P.tex, P.heat, P.dtex, .26, P.lit, P.spot_T, P.line, x.t % TAU, x.i, 2 * x.i, 2 * x.i, x.steep, x.low, 1 / x.span, TAU / this.cols, 0, P.bh > 0 ? P.M / u : 0, P.levels > 2 ? 1 : 0, P.gm * P.rd ** -1.5 * dt, dt, P.phi_i, P.r_i / P.rd, P.spot_T > 0 && P.bulge > 0 ? 1 : 0, 0, x.fine0 ?? 0, x.fineRow ?? 0, x.j.span / this.loopDims[0], .5 / this.loopDims[2] + dimsShift(this)]); r.set((x.baked ?? [x.t, x.t]).map(b => P.gm * P.rd ** -1.5 * (x.t - b)), 52); if (P.bh > 0 && P.M > 0) { r.set([0, 9, 512, 0], 48); r.set(x.power, 56); } return r;
  }
  bricks({ gain = [1, 1, 1, 1], total, spread, at = [0, 0, 0], size = 1, X = [1, 0, 0], Y = [0, 1, 0], colours, kappa = [.8, 1.03, 1.3], tint = [1, 1, 1] }) {
    const h = this.jet, r = new Float32Array(4 * ROWS), g = [0, 1, 2].map(c => h.total[0] * colours[0][c] + h.total[1] * colours[1][c] + h.total[2] * colours[2][c] + h.total[3 + c] * tint[c]);
    r.set([...at.map(v => v / size), 2, ...X, size, ...Y, Math.hypot(...h.cells) / 2, ...(total ?? g), spread ?? Math.sqrt((h.spread[0] + h.spread[1] + h.spread[2]) / 3), ...h.cells, h.levels, ...colours[0], kappa[0], ...colours[1], kappa[1], ...colours[2], kappa[2], 1, ...tint, ...gain]); h.first.forEach((f, l) => r.set(f, 40 + 4 * l)); r.set([...h.core, h.core_radius], 60); r[43] = 1e-3 * (g[0] * .2126 + g[1] * .7152 + g[2] * .0722) / 11.99; return r;
  }
  sheet(i, { total, spread, at = [0, 0, 0], size = 1, X = [1, 0, 0], Y = [0, 1, 0], colours, growth = 0 }) {
    const s = this.shells[i], r = new Float32Array(4 * ROWS), g = [0, 1, 2].map(c => colours[0][c] + colours[1][c]);
    r.set([...at.map(v => v / size), 3, ...X, size, ...Y, 1.04 * s.most, ...(total ?? g), spread ?? s.mean / Math.sqrt(3), s.mean, s.least, s.most, .002, ...colours[0], 0, ...colours[1], 0, i, s.n, 0, growth]); return r;
  }
  /** cam: eye f r u pix w h. Which objects each tile of 16 pixels must look at is found here, nearest first. */
  view(cam, records, { step = 1, cut = .004, cubic = 1, dither = 1, every = 1, block = [1, 1], extra = [] } = {}) {
    const { d } = this, w = Math.ceil(cam.w / every), h = Math.ceil(cam.h / every), pix = cam.pix * every, TX = 16 * block[0], TY = 16 * block[1], tw = Math.ceil(w / TX), th = Math.ceil(h / TY), lists = Array.from({ length: tw * th }, () => []);
    const order = records.map((r, i) => { const rel = [0, 1, 2].map(k => r[k] * r[7] - cam.eye[k]), z = dot(rel, cam.f); return { i, z, rel, R: r[11] * r[7] }; }).sort((a, b) => a.z - b.z);
    for (const { i, z, rel, R } of order) {
      let x0 = 0, x1 = tw - 1, y0 = 0, y1 = th - 1;
      if (z > 1.05 * R) { const q = R / Math.sqrt(z * z - R * R) * 1.15 + 5 * pix, x = dot(rel, cam.r) / z, y = -dot(rel, cam.u) / z; x0 = Math.max(0, Math.floor(((x - q) / pix + w / 2) / TX)); x1 = Math.min(tw - 1, Math.floor(((x + q) / pix + w / 2) / TX)); y0 = Math.max(0, Math.floor(((y - q) / pix + h / 2) / TY)); y1 = Math.min(th - 1, Math.floor(((y + q) / pix + h / 2) / TY)); }
      else if (z < -R) continue;
      for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) lists[y * tw + x].push(i);
    }
    // Words: four a tile (place, where its list starts, how many), then the lists.
    const jobs = []; lists.forEach((l, t) => { if (l.length) jobs.push([t % tw | Math.floor(t / tw) << 12, l]); });
    let next = 4 * Math.max(1, jobs.length); const a = new Uint32Array(next + jobs.reduce((n, j) => n + j[1].length, 0)); jobs.forEach(([at, l], q) => { a.set([at, next, l.length], 4 * q); a.set(l, next); next += l.length; });
    // `extra`: records that only plan() uses, kept behind the marched ones.
    records = [...records, ...extra]; const all = new Float32Array(4 * ROWS * Math.max(1, records.length)); records.forEach((r, i) => all.set(r, 4 * ROWS * i));
    // Light bends visibly only while the hole's shadow (5.2 M in radius) covers a third of a pixel; further off its disc is an ordinary one.
    records.forEach((r, i) => { if (r[3] !== 1 || !(r[36] > 0)) return; const r0 = Math.hypot(...[0, 1, 2].map(k => cam.eye[k] / r[7] - r[k])) / r[36]; if (5.2 > .3 * r0 * pix) { this.paths(r0); all[4 * ROWS * i + 48] = this.edgeAngle; } });
    const f = Float32Array.of(...cam.eye, pix, ...cam.r, w, ...cam.u, h, ...cam.f, jobs.length, step, cut, cubic, dither);
    this.last = this.now; this.now = { cam, all, block };
    if (block[0] * block[1] === 1 && !this.few_) if (!this.out || this.outN !== w * h) { this.out?.destroy(); this.out = d.createBuffer({ size: 32 * w * h, usage: F.STORAGE | F.COPY_SRC | F.COPY_DST }); this.outN = w * h; this.bind = null; }
    for (const [k, v] of [['rec', all], ['tiles', a]]) if (!this[k] || this[k].size < v.byteLength) { this[k] = buffer(d, v, F.STORAGE); this.bind = null; this.sets = null; } else d.queue.writeBuffer(this[k], 0, v);
    d.queue.writeBuffer(this.frame, 0, f); this.jobs = jobs.length; this.size = [w, h];
    if (this.out && !this.few_) this.bind ??= d.createBindGroup({ layout: this.pMarch.getBindGroupLayout(0), entries: [{ buffer: this.frame }, { buffer: this.rec }, this.rep, this.lin, this.shape.createView({ dimension: '2d-array' }), this.flow.createView({ dimension: '2d-array' }), this.table.createView(), this.index.createView(), this.atlas.createView(), { buffer: this.scale }, this.shell.createView({ dimension: '2d-array' }), { buffer: this.tiles }, { buffer: this.out }, this.loop.createView({ dimension: '2d-array' }), { buffer: this.fine }, this.orbit.createView(), this.sweep.createView()].map((resource, binding) => ({ binding, resource })) });
  }
  /** Fewer rays (object-few.wgsl, object-fill.wgsl): one ray a block of pixels, then every pixel from these rays and the last frame.
   *  Call begin() for a new size or after a cut, then view() and few() once a frame. The picture is this.picture. */
  begin(w, h, block, { kappa = .5, keep = 0, edge = 0, reuse = true } = {}) {
    const { d } = this, U = T.STORAGE_BINDING | T.RENDER_ATTACHMENT | T.COPY_SRC, g = [Math.ceil(w / block[0]), Math.ceil(h / block[1])]; for (const t of this.targets ?? []) t.destroy();
    const t = (s, f) => texture(d, s, f, U); this.few_ = { w, h, block, kappa, keep, edge: edge || 1.4 / (block[0] * block[1]), reuse, n: 0, turns: block[0] * block[1] };
    this.targets = [t(g, 'rgba16float'), t(g, 'rgba32float'), t(g, 'rgba32float'), t(g, 'rgba16float'), t([w, h], 'rgba16float'), t([w, h], 'rgba16float')]; this.ofu ??= d.createBuffer({ size: 256, usage: F.UNIFORM | F.COPY_DST }); this.sets = null; this.now = this.last = null;
  }
  few(e, times = []) {
    const { d, few_: q, targets: [light, wa, wb, moved, pa, pb] } = this, k = q.n & 1, where = k ? wb : wa, before = k ? wa : wb, pic = k ? pb : pa, old = k ? pa : pb, L = this.last, c = L?.cam ?? this.now.cam, same = (a, b) => a.every((v, i) => v === b[i]), still = L && q.n >= q.turns && L.all.length === this.now.all.length && same(L.all, this.now.all) && ['eye', 'r', 'u', 'f'].every(k => same(c[k], this.now.cam[k])) && c.pix === this.now.cam.pix ? 1 : 0, fresh = !q.reuse || !L || L.all.length !== this.now.all.length || q.n < 1;
    if (!this.was || this.was.size < this.now.all.byteLength) { this.was = buffer(d, this.now.all, F.STORAGE); this.sets = null; } if (L && !fresh) d.queue.writeBuffer(this.was, 0, L.all);
    const u = new ArrayBuffer(96), f = new Float32Array(u), i = new Uint32Array(u); f.set([q.w, q.h]); i.set([q.reuse ? q.n % q.turns : 0, q.turns, ...q.block], 2); f.set([fresh ? 1 : 0, q.kappa, ...c.eye, c.pix, ...c.r, still, ...c.u, q.keep, ...c.f, q.edge], 6); d.queue.writeBuffer(this.ofu, 0, u);
    this.sets ??= [0, 1].map(k => { const [where, before, pic, old] = k ? [wb, wa, pb, pa] : [wa, wb, pa, pb], bg = (p, g, m) => d.createBindGroup({ layout: p.getBindGroupLayout(g), entries: Object.entries(m).map(([b, r]) => ({ binding: +b, resource: r instanceof GPUTexture ? r.createView() : r instanceof GPUBuffer ? { buffer: r } : r })) });
      return [this.marchSet(this.pRays), bg(this.pRays, 1, { 0: this.ofu, 1: this.tiles, 2: light, 3: where }), bg(this.pMoved, 0, { 0: this.ofu, 1: this.frame, 2: this.tiles, 3: this.rec, 4: this.was, 6: where, 7: before, 11: moved }), bg(this.pFill, 0, { 0: this.ofu, 1: this.frame, 2: this.tiles, 3: this.rec, 5: light, 8: moved, 9: old, 10: this.lin, 12: pic })]; });
    // What no tile covers holds no object: cleared by the card's own fast clear.
    const r = e.beginRenderPass({ colorAttachments: [[light, 1], [moved, 0], [pic, 1]].slice(0, 2).map(([t, a]) => ({ view: t.createView(), clearValue: [0, 0, 0, a], loadOp: 'clear', storeOp: 'store' })) }); r.end();
    for (const [t, a] of [[where, 0], [pic, 1]]) e.beginRenderPass({ colorAttachments: [{ view: t.createView(), clearValue: [0, 0, 0, a], loadOp: 'clear', storeOp: 'store' }] }).end();
    const [m, s, v, w] = this.sets[k], N = q.block[0] * q.block[1], x = Math.min(256, this.jobs), y = Math.ceil(this.jobs / 256), run = (name, body) => { const p = e.beginComputePass(times[name] ?? {}); if (this.jobs) body(p); p.end(); };
    run('rays', p => { p.setPipeline(this.pRays); p.setBindGroup(0, m); p.setBindGroup(1, s); p.dispatchWorkgroups(x, y, 4); });
    run('fill', p => { if (!fresh) { p.setPipeline(this.pMoved); p.setBindGroup(0, v); p.dispatchWorkgroups(x, y, 4); } p.setPipeline(this.pFill); p.setBindGroup(0, w); p.dispatchWorkgroups(x, y, 4 * N); });
    q.n++; this.picture = pic; this.where = where;
  }
  marchSet(pipe) { return this.d.createBindGroup({ layout: pipe.getBindGroupLayout(0), entries: [{ buffer: this.frame }, { buffer: this.rec }, this.rep, this.lin, this.shape.createView({ dimension: '2d-array' }), this.flow.createView({ dimension: '2d-array' }), this.table.createView(), this.index.createView(), this.atlas.createView(), { buffer: this.scale }, this.shell.createView({ dimension: '2d-array' }), null, null, this.loop.createView({ dimension: '2d-array' }), { buffer: this.fine }, this.orbit.createView(), this.sweep.createView()].map((resource, binding) => ({ binding, resource })).filter(x => x.resource) }); }
  /** Small objects (object-small.wgsl): one card each, showing a portrait made by the march. list: one record each, in the same order every frame.
   *  budget: portraits made a frame; turn: degrees the view of an object may change before a new one is due; every: seconds after which a disc's is due. */
  async smallPipes() {
    const { d } = this, [draw, bake, march, halve] = await Promise.all(['small', 'small-bake', 'march', 'small-halve'].map(shader)), m = await module(d, draw), over = { srcFactor: 'one', dstFactor: 'src-alpha' };
    [this.pPortrait, this.pSmaller, this.pCards] = await Promise.all([d.createComputePipelineAsync({ layout: 'auto', compute: { module: await module(d, march + bake), entryPoint: 'portrait' } }), d.createComputePipelineAsync({ layout: 'auto', compute: { module: await module(d, halve), entryPoint: 'smaller' } }),
      d.createRenderPipelineAsync({ layout: 'auto', vertex: { module: m, entryPoint: 'card' }, fragment: { module: m, entryPoint: 'show', targets: [{ format: 'rgba16float', blend: { color: over, alpha: { srcFactor: 'zero', dstFactor: 'src-alpha' } } }] }, primitive: { topology: 'triangle-strip' } })]);
    this.tilesAcross = 20; this.tileRows = 20; this.album = texture(d, [1280, 1280], 'rgba16float', T.STORAGE_BINDING, '2d', 5); this.none = [texture(d, [1, 1], 'rgba16float', 0), texture(d, [1, 1], 'rgba32float', 0)];
    this.levels = [1, 2, 3, 4].map(l => buffer(d, Uint32Array.of(l, 0, 0, 0), F.UNIFORM)); this.osu = d.createBuffer({ size: 64, usage: F.UNIFORM | F.COPY_DST }); this.osj = d.createBuffer({ size: 64 * 64, usage: F.STORAGE | F.COPY_DST }); this.free = Array.from({ length: 400 }, (_, i) => 399 - i); this.sitters = new Map();
  }
  /** Decide which portraits are due and write the cards. Call after view(), which must have been given `list` as (part of) its records, from index `first`. */
  plan(cam, list, { budget = 2, turn = 4, every = 1, fade = .25, time = 0, first = 0 } = {}) {
    const { d } = this, cards = [], jobs = [], n = v => { const l = Math.hypot(...v); return v.map(x => x / l); }, X = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
    const seen = list.map((r, i) => { const size = r[7], at = [r[0] * size, r[1] * size, r[2] * size], rel = at.map((v, k) => v - cam.eye[k]), dist = Math.hypot(...rel), R = r[11] * size, f = rel.map(v => v / dist), z = dot(rel, cam.f); let s = this.sitters.get(i); if (!s) this.sitters.set(i, s = { now: -1, was: -1, f: null, since: -9, made: -9 });
      if (s.was >= 0 && time - s.since >= fade) { this.free.push(s.was); s.was = -1; } const off = s.f ? Math.acos(Math.min(1, dot(s.f, f))) * 180 / Math.PI : 1e3; return { r, i, at, dist, R, f, z, s, need: s.was >= 0 || z < R ? 0 : Math.max(off / turn, r[3] === 1 ? (time - s.made) / every : 0), px: R / cam.pix / dist }; });
    const due = seen.filter(o => o.need > 1).sort((a, b) => b.need * b.px - a.need * a.px).slice(0, Math.min(budget, 64));
    for (const o of due) {
      if (!this.free.length) break; const { s, f, R, dist } = o, right = n(X(f, Math.abs(f[2]) > .95 ? [1, 0, 0] : [0, 0, 1])), up = X(right, f), t = this.free.pop();
      jobs.push(...cam.eye, first + o.i, ...right, t % 20 * 64, ...up, Math.floor(t / 20) * 64, ...f, R / 32 / dist); s.was = s.now; s.now = t; s.old = [s.right, s.up]; Object.assign(s, { f, right, up, since: time, made: time });
    }
    seen.sort((a, b) => b.dist - a.dist); for (const { r, at, R, s, z } of seen) if (z > R) cards.push(...at, R, ...(s.right ?? cam.r), s.now, ...(s.up ?? cam.u), s.was, 0, s.was < 0 ? 1 : Math.min(1, (time - s.since) / fade + .02), 0, r[15] * r[7], r[12] * r[7] ** 2, r[13] * r[7] ** 2, r[14] * r[7] ** 2, 0);
    const a = Float32Array.from(cards.length ? cards : Array(20).fill(0)); if (!this.cards_ || this.cards_.size < a.byteLength) { this.cards_ = buffer(d, a, F.STORAGE); this.cardSet = null; } else d.queue.writeBuffer(this.cards_, 0, a); this.cardCount = cards.length / 20;
    if (jobs.length) d.queue.writeBuffer(this.osj, 0, Float32Array.from(jobs)); this.sittings = jobs.length / 16; d.queue.writeBuffer(this.osu, 0, Float32Array.of(...cam.eye, cam.pix, ...cam.r, cam.w, ...cam.u, cam.h, ...cam.f, this.tilesAcross));
    if (!this.crowd || this.crowd.width !== cam.w || this.crowd.height !== cam.h) { this.crowd?.destroy(); this.crowd = texture(d, [cam.w, cam.h], 'rgba16float', T.RENDER_ATTACHMENT | T.COPY_SRC); }
    return this.sittings;
  }
  small(e, { big = null, times = [] } = {}) {
    const { d } = this, bg = (p, g, m) => d.createBindGroup({ layout: p.getBindGroupLayout(g), entries: Object.entries(m).map(([b, r]) => ({ binding: +b, resource: r instanceof GPUTexture ? r.createView() : r instanceof GPUBuffer ? { buffer: r } : r })) }), level = l => this.album.createView({ baseMipLevel: l, mipLevelCount: 1 });
    if (this.sittings) { const p = e.beginComputePass(times.portraits ?? {}); p.setPipeline(this.pPortrait); p.setBindGroup(0, this.marchSet(this.pPortrait)); p.setBindGroup(1, bg(this.pPortrait, 1, { 0: this.osj, 1: level(0) })); p.dispatchWorkgroups(8, 8, this.sittings); p.setPipeline(this.pSmaller); for (let l = 1; l < 5; l++) { p.setBindGroup(0, bg(this.pSmaller, 0, { 0: this.osj, 1: level(l - 1), 2: level(l), 3: this.levels[l - 1] })); p.dispatchWorkgroups(Math.ceil(8 / 2 ** l), Math.ceil(8 / 2 ** l), this.sittings); } p.end(); }
    const p = e.beginRenderPass({ colorAttachments: [{ view: this.crowd.createView(), clearValue: [0, 0, 0, 1], loadOp: 'clear', storeOp: 'store' }], ...(times.cards ?? {}) }); if (this.cardCount) { p.setPipeline(this.pCards); p.setBindGroup(0, bg(this.pCards, 0, { 0: this.osu, 1: this.cards_, 2: this.album, 3: this.trilinear ??= d.createSampler({ magFilter: 'linear', minFilter: 'linear', mipmapFilter: 'linear' }), 4: big ? this.picture : this.none[0], 5: big ? this.where : this.none[1] })); p.draw(4, this.cardCount); } p.end();
  }
  /** A texture of four half floats as numbers. */
  async readPicture(t = this.picture) {
    const { d } = this, row = Math.ceil(t.width * 8 / 256) * 256, r = d.createBuffer({ size: row * t.height, usage: F.MAP_READ | F.COPY_DST }), e = d.createCommandEncoder(); e.copyTextureToBuffer({ texture: t }, { buffer: r, bytesPerRow: row }, [t.width, t.height]); d.queue.submit([e.finish()]); await r.mapAsync(GPUMapMode.READ);
    const a = new Uint8Array(r.getMappedRange()), o = new Uint8Array(t.width * t.height * 8); for (let y = 0; y < t.height; y++) o.set(a.subarray(y * row, y * row + 8 * t.width), 8 * y * t.width); r.destroy(); return o;
  }
  march(p) { p.setPipeline(this.pMarch); p.setBindGroup(0, this.bind); if (this.jobs) p.dispatchWorkgroups(Math.min(256, this.jobs), Math.ceil(this.jobs / 256)); }
  async read() { const { d } = this, r = d.createBuffer({ size: this.out.size, usage: F.MAP_READ | F.COPY_DST }), e = d.createCommandEncoder(); e.copyBufferToBuffer(this.out, 0, r, 0, r.size); d.queue.submit([e.finish()]); await r.mapAsync(GPUMapMode.READ); const a = new Float32Array(r.getMappedRange().slice(0)); r.destroy(); return a; }
}
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
// The half-size loop keeps means of texel pairs, whose middle lies half a full texel further round.
const dimsShift = o => o.loopDims[2] === 512 ? -.5 / 1024 : 0;
export const camera = (eye, at, fov, w, h, up = [0, 0, 1]) => {
  const n = v => { const l = Math.hypot(...v); return v.map(x => x / l); }, X = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], f = n(at.map((v, i) => v - eye[i])), r = n(X(f, up)); return { eye, f, r, u: X(r, f), pix: 2 * Math.tan(fov * Math.PI / 360) / w, w, h };
};
export const LINES = [[1, .035, .16], [1, .09, .02], [.1, 1, .62]];
