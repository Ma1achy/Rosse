// Numbered frames of a film. args: film 'pass' | 'speed' | 'fall', size, first, last, of (frames in all), prefix, samples settle count n.
await ready();
const done = [], eye = args.eye ?? [1.734615, 0, 0.0044];
for (let k = args.first; k <= args.last; k++) {
  const t = k / (args.of - 1);
  if (args.film === 'pass') { // a slow pass: the hole drifts across the middle of the galaxy, 60 masses off
    await view({ size: args.size, eye, to: args.to ?? [0, 0, 0], fov: args.fov ?? 60, D: args.D ?? 60, off: [(args.D ?? 60) * 0.75 * (2 * t - 1), 0.06 * (args.D ?? 60)] });
  } else if (args.film === 'speed') { // from rest to 0.99: rapidity grows evenly
    await view({ size: args.size, eye, to: args.to ?? [0, 0, 0], fov: args.fov ?? 80, seen: { beta: Math.tanh(Math.atanh(0.99) * t), direction: 1, colour: 1, brightness: 1 } });
  }
  const ms = await settle(args.n ?? 1);
  await png(`${args.prefix}${String(k).padStart(3, '0')}.png`);
  done.push(+(ms.reduce((a, b) => a + b, 0)).toFixed(0));
}
return { done, exp: await renderer.readAutoExposureState() };
