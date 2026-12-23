// Off is off. The scene loads with a hole and a speed on (`with`: true) or never sees either, takes the same cameras, and
// ends with the observer off. The two pictures must be the same file, byte for byte. Run each in a fresh live.mjs.
await ready();
await view({ size: [384, 240], eye: [1.734615, 0, 0.0044], to: [0, 0, 0], fov: 60, ...(args.with ? { D: 60, off: [3, 3], seen: { beta: 0.3, direction: 1, colour: 1, brightness: 1 } } : {}) });
if (!args.with) session.setObs({ observer: null });
await settle(60);
session.setObs({ observer: null });
session.setCamera({ mode: 'fly', width: 256, height: 256, flyPos: [1.7346153846153847, 0, 0.0044], flyQuat: [0.5, -0.5, 0.5, 0.5], fovYDeg: 40, flyBankRad: 0, freeZeroGFly: false });
await settle(60);
await png(args.with ? 'off-after.png' : 'off-never.png');
return true;
