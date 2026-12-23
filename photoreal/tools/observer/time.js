// args: size, frames, cases. Times each case while the camera turns a little every frame, so every frame marches again.
await ready();
const dev = renderer.device ?? renderer.gpu?.device;
session.setCamera({ width: args.size[0], height: args.size[1] });
const eye = [1.734615, 0, 0.0044], rad = Math.PI / 180, out = [], mid = a => a.slice().sort((x, y) => x - y)[a.length >> 1];
const hovers = (px) => { // distance at which the dark of a hovering camera is `px` pixels across
  const f = args.size[1] / 2 / Math.tan(27.5 * rad); let lo = 3, hi = 1e6;
  for (let i = 0; i < 80; i++) { const D = Math.sqrt(lo * hi), a = Math.asin(Math.min(Math.sqrt(27 * (1 - 2 / D)) / D, 1)); if (2 * f * Math.tan(a) > px) lo = D; else hi = D; }
  return lo;
};
const cases = [
  ['all off', null],
  ['boost only (direction)', { beta: 0.5, direction: 1 }],
  ['boost with colour and brightness', { beta: 0.5, direction: 1, colour: 1, brightness: 1 }],
  ['hole filling the view', { D: 8 }],
  ['hole 100 px wide', { D: hovers(100) }],
  ['all off, again', null],
];
for (const [name, c] of cases) {
  const at = (deg) => [eye[0] - Math.cos(deg * rad), Math.sin(deg * rad), eye[2]];
  const set = async (i) => { const { D, ...seen } = c ?? {}; await view({ eye, to: at(0.02 * i), fov: 55, D, seen }); if (!c) session.setObs({ observer: null }); };
  await set(0); await settle(60);
  const rows = [];
  for (let i = 1; i <= args.frames + 8; i++) {
    await set(i);
    while (!session.frame(performance.now())) await new Promise(r => setTimeout(r, 1));
    await renderer.waitForGpuIdle(); await new Promise(r => setTimeout(r, 4));
    const g = session.telemetry?.gpuPasses;
    if (i > 8 && g?.totalPassesMs) rows.push({ frame: g.gpuSpanMs ?? g.totalPassesMs, march: g.subpasses?.dustVolumeMs ?? 0, deposit: g.subpasses?.dustDepositMs ?? 0, points: g.splatsCullSortMs + g.rasterMs, scene: g.subpasses?.sceneMs ?? 0, passes: g.totalPassesMs });
  }
  const m = Object.fromEntries(Object.keys(rows[0] ?? {}).map(k => [k, +mid(rows.map(r => r[k])).toFixed(3)]));
  out.push({ case: name, n: rows.length, ...m });
}
return { adapter: renderer.telemetry?.adapter ?? '', timestamps: !!session.telemetry?.hasTimestampQuery, out };
