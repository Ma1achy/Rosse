// Helpers of the page scripts (live.mjs).
const session = window.__live, renderer = session.renderer;
const b64 = (u8) => { let s = ''; for (let i = 0; i < u8.length; i += 32768) s += String.fromCharCode(...u8.subarray(i, i + 32768)); return btoa(s); };
/** Draw until the picture holds, or `most` frames were drawn. Returns seconds per frame. */
const settle = async (most = 99) => {
  const ms = [];
  session.markDirty();
  for (let i = 0; i < most;) {
    const t = performance.now();
    const drew = session.frame(t);
    await renderer.waitForGpuIdle();
    await new Promise(r => setTimeout(r, 0));
    if (!drew) { if (!session.wantsFrame(performance.now())) break; await new Promise(r => setTimeout(r, 30)); continue; }
    ms.push(+((performance.now() - t) / 1000).toFixed(1)); i++;
    console.log('frame', i, ms.at(-1), 's');
    if (!session.isRefining && !session.dirty) break;
  }
  return ms;
};
/** The canvas as PNG: drawn and copied in one task, because a WebGPU canvas is empty afterwards. */
const png = async (name) => {
  const c = document.getElementById('galaxy-canvas');
  session.markDirty();
  session.continuousRender = true;
  while (!session.frame(performance.now())) await new Promise(r => setTimeout(r, 30));
  session.continuousRender = false;
  const o = new OffscreenCanvas(c.width, c.height);
  o.getContext('2d').drawImage(c, 0, 0);
  await window.__put(name, b64(new Uint8Array(await (await o.convertToBlob({ type: 'image/png' })).arrayBuffer())));
};
const ready = async () => { for (;;) { if (session.renderer.ready && globalThis.__dustFieldReady) return; await new Promise(r => setTimeout(r, 100)); } };
const V = { s: (a, b) => a.map((x, i) => x - b[i]), n: a => { const l = Math.hypot(...a); return a.map(x => x / l); }, dot: (a, b) => a.reduce((q, x, i) => q + x * b[i], 0),
  c: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]] };
/** Quaternion of a row-major rotation (rosse-core/camera.ts mat3ToQuat). */
const quat = ([a, b, c, d, e, f, g, h, i]) => {
  const t = a + e + i; let q;
  if (t > 0) { const s = 2 * Math.sqrt(t + 1); q = [(h - f) / s, (c - g) / s, (d - b) / s, s / 4]; }
  else if (a > e && a > i) { const s = 2 * Math.sqrt(1 + a - e - i); q = [s / 4, (b + d) / s, (c + g) / s, (h - f) / s]; }
  else if (e > i) { const s = 2 * Math.sqrt(1 + e - a - i); q = [(b + d) / s, s / 4, (f + h) / s, (c - g) / s]; }
  else { const s = 2 * Math.sqrt(1 + i - a - e); q = [(c + g) / s, (f + h) / s, s / 4, (d - b) / s]; }
  return V.n(q);
};
/** Rows (right-hand axis, down, back) of the camera at `eye` that looks at `to`. */
const lookRows = (eye, to, up = [0, 0, 1]) => { const z = V.n(V.s(eye, to)), y = V.n(V.s(z.map(v => v * V.dot(up, z)), up)); return [V.c(y, z), y, z]; };
const lookAt = (eye, to, fov = 55, up = [0, 0, 1]) =>
  ({ mode: 'fly', flyPos: eye, flyQuat: quat(lookRows(eye, to, up).flat()), fovYDeg: fov, flyBankRad: 0, freeZeroGFly: true });
/** View: size, scenario (once), camera, the hole `D` masses off along the line of sight and `off` = (x, down) masses aside. */
// fall: { r, from: 'far' | 'here' | 'orbit', start: masses, hole: direction of the hole from the camera }: carried down to r.
const view = async ({ size, eye, to, fov, up, D, off = [0, 0], M = 1e-9, seen = {}, params, obs, fall }) => {
  await ready();
  if (size) session.setCamera({ width: size[0], height: size[1] });
  if (params) session.setParams(params);
  if (obs) session.setObs(obs);
  let R;
  if (eye) { session.setCamera({ ...lookAt(eye, to, fov, up) }); R = lookRows(eye, to, up); }
  const o = { beta: 0, direction: 0, colour: 0, brightness: 0, delay: 0, hole: null, ...seen };
  if (D) o.hole = { mass: M, at: [0, 1, 2].map(i => eye[i] + M * (-D * R[2][i] + off[0] * R[0][i] + off[1] * R[1][i])), ...(seen.hole ?? {}) };
  if (fall) {
    const h = V.n(fall.hole), start = fall.start ?? fall.r, x = h.map(v => -v * start), f = new window.__fall.Fall(window.__fall.startFall(x, fall.from ?? 'far'), M, fall.r);
    if (start !== fall.r) f.step(1e9);
    o.hole = f.hole(eye);
  }
  session.setObs({ observer: o });
  return { R, o };
};
