// Every frame's time through a flight that starts from nothing, holds, moves on, slows down and turns, and how the first pictures look
// against a fine march of the same frame (exclusive lock). args: view, legs [[frames, speed, turn]], look: frames scored.
const legs = args.legs ?? [[40, 1], [40, 0], [40, 1], [40, .05], [40, 1], [40, 1, 7.8], [40, 1], [40, 0]], poses = [], kinds = []; let at = 0, turn = 0
// A leg's third number: turn about the camera's vertical axis, pixels a frame.
const turned = c => { const m = cam.cameraRotationMatrix(c), t = turn / cam.cameraFocalPx(c), C = Math.cos(t), S = Math.sin(t), R = new Float64Array(9); for (let i = 0; i < 3; i++) { R[i] = C * m[i] + S * m[6 + i]; R[3 + i] = m[3 + i]; R[6 + i] = C * m[6 + i] - S * m[i] } c.flyQuat = cam.mat3ToQuat(R); return c }
for (const [n, v, r = 0] of legs) for (let i = 0; i < n; i++) { const c = poseAt('move', at); poses.push(turn ? turned(c) : c); kinds.push(v); at += v; turn += r }
const look = args.look ?? [0, 4, 9, 16, 30], box = args.box ?? [1060, 660, 900, 560], snap = () => { ctx.drawImage(canvas, 0, 0); return ctx.getImageData(0, 0, W, H).data }
const pg = d.pages, base0 = pg.frame, out = { view: args.view, legs, times: [], look: {} }
pg.frame = () => false; await settle(poses[0]); await meter(poses[0]); const refs = {}, today = {}
for (const i of look) { refs[i] = await fine(poses[i], 4, 1 / 16); today[i] = compare(refs[i], await fine(poses[i], 1, 1)) }
pg.frame = base0; holding(true); await settle(poses[0], true)
const pct = (a, f) => +[...a].sort((x, y) => x - y)[Math.min(a.length - 1, Math.floor(a.length * f))].toFixed(1)
for (let r = 0; r < (args.rounds ?? 3); r++) {
  pg.reset(); d.lastMarch = ''; const t = [], whole = pg.stats.whole
  for (let i = 0; i < poses.length; i++) { o.opticalFrame = null; const s = performance.now(); frame(poses[i]); let x; if (r === 0 && look.includes(i)) x = snap(); await idle(); t.push(+(performance.now() - s).toFixed(1)); check()
    if (x) { const c = compare(refs[i], x); out.look[i] = { shells: [c.p99, +(100 * c.over2).toFixed(1), +c.bias.toFixed(2)], today: [today[i].p99, +(100 * today[i].over2).toFixed(1), +today[i].bias.toFixed(2)] }; t[t.length - 1] = null; for (const [n, y] of [['ref', refs[i]], ['shells', x]]) await png(`start-${args.view}-${i}-${n}`, y) } }
  out.times.push(t); let k = 0
  log(args.view, 'round', r, 'whole marches', pg.stats.whole - whole, legs.map(([n, v, turn]) => { const a = t.slice(k, k += n).filter(x => x !== null); return { v, turn, first: a.slice(0, 3), med: pct(a, .5), p95: pct(a, .95), worst: pct(a, 1) } }))
}
log(args.view, 'look: [p99, over2 %, bias]', out.look); return out
