// One settled still and one frame in motion, saved for a before and after sheet.
const pose0 = poseAt('move', 0); await settle(pose0); await production(pose0, 16); await meter(pose0)
await png(`${args.step}-${args.view}-still-${args.tag}`, await production(pose0, 16)); check()
return { view: args.view }
