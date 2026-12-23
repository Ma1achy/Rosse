// The scene pass taken apart: its GPU time with one part switched off, on one still camera; and frames per second in motion with nothing waited on but two frames in flight.
const pose = i => poseAt('move', i), S = window.__scene, out = { view: args.view, ms: {}, flow: {} }
const qs = dev.createQuerySet({ type: 'timestamp', count: 2 }), res = dev.createBuffer({ size: 256, usage: 516 }), rb = dev.createBuffer({ size: 16, usage: 9 })
const off = { stars: ['foreground_stars'], nearby: ['local_candidates', 'local_group'], field: ['tiled_field'], dust: ['foreground'], arcs: ['eval_calibrated_lensed_sources_rgss'], members: ['eval_cluster_member_galaxies'] }
const zero = { local_candidates: 'return;', foreground: 'return vec4f(0);' }
function variant(names) { let c = S.code; for (const n of names) { const r = new RegExp('fn ' + n + '\\s*\\([\\s\\S]*?\\{'), m = c.match(r); if (!m) throw Error('no ' + n); c = c.replace(r, x => x + ' if (obs.flux_cfg.x > 0.) { ' + (zero[n] ?? 'return vec3f(0);') + ' } ') } return c }
const make = async (code, entry, entries) => { const pipe = await dev.createComputePipelineAsync({ layout: 'auto', compute: { module: dev.createShaderModule({ code }), entryPoint: entry } }); return [pipe, dev.createBindGroup({ layout: pipe.getBindGroupLayout(0), entries })] }
await settle(pose(0)); await production(pose(0), 4); check()
const parts = { cells: await make(S.code, 'sky_cells_pass', S.cells), whole: await make(S.code, 'scene_tiles', S.scene) }
for (const k of Object.keys(off)) parts['no ' + k] = await make(variant(off[k]), 'scene_tiles', S.scene)
parts.none = await make(variant(Object.values(off).flat()), 'scene_tiles', S.scene); check()
const time = async ([pipe, bg], cells) => { const e = dev.createCommandEncoder(), p = e.beginComputePass({ timestampWrites: { querySet: qs, beginningOfPassWriteIndex: 0, endOfPassWriteIndex: 1 } }); p.setPipeline(pipe); p.setBindGroup(0, bg)
  for (let i = 0; i < 4; i++) p.dispatchWorkgroups(Math.ceil(W / (cells ? 16 : 8)), Math.ceil(H / (cells ? 16 : 8))); p.end(); e.resolveQuerySet(qs, 0, 2, res, 0); e.copyBufferToBuffer(res, 0, rb, 0, 16); submit([e.finish()]); await rb.mapAsync(1); const x = new BigUint64Array(rb.getMappedRange().slice(0)); rb.unmap(); return Number(x[1] - x[0]) / 4e6 }
for (const k in parts) out.ms[k] = []
for (let i = 0; i < 24; i++) for (const k in parts) { const t = await time(parts[k], k === 'cells'); if (i > 3) out.ms[k].push(t) }
check(); const q2 = a => { a = a.slice().sort((x, y) => x - y); return [a[a.length >> 1], a[a.length >> 3]].map(x => +x.toFixed(2)) }
log(args.view, 'ms per dispatch, median and fast eighth', Object.fromEntries(Object.entries(out.ms).map(([k, a]) => [k, q2(a)])))
if (args.flow) { await settle(pose(0)); const wait = [], at = [], t0 = performance.now(); let i = 0
  while (performance.now() - t0 < 1e4) { i++; const k = i % 400; frame(pose(k < 200 ? k : 400 - k)); wait.push(idle().then(() => at.push(performance.now()))); if (wait.length > 1) await wait.shift() }
  await Promise.all(wait); check(); const gap = at.slice(1).map((t, j) => t - at[j]).sort((x, y) => x - y), g = p => gap[Math.floor(gap.length * p)]
  out.flow = { fps: at.length / (at.at(-1) - t0) * 1e3, p50: g(.5), p95: g(.95), worst: gap.at(-1) }; log(args.view, 'in motion', out.flow) }
return out
