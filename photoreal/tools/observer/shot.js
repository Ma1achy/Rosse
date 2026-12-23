// args: see view() in page.js; name = PNG to write, n = most frames to settle.
const r = await view(args); const ms = await settle(args.n ?? 40); await png(args.name + '.png');
return { ms, busy: session.isRefining, exp: await renderer.readAutoExposureState() };
