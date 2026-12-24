// Builds one place open on all sides, light, for drafts: node choose.ts OUT place. The chooser itself is choose.py.
import { writeFileSync } from 'node:fs';
import { build } from '../living-places/build.ts';
import { PLACES } from '../living-places/places.ts';
import '../living-places/more.ts';
import { SHOTS } from './shots.ts';
const [, , out, name] = process.argv, p = SHOTS[name!]?.place() ?? PLACES[name!]!(), q = { ...p, fov: 340, trees: Math.min(p.trees ?? 160, 170), end: Math.min(p.end ?? 9000, 9000), living: {}, traces: {}, carpet: { ...(p.carpet ?? {}), near: 6, far: 120 } }, v = build(q); v.scene.write(`${out}/${name}.scene`); writeFileSync(`${out}/${name}.eye`, JSON.stringify({ ...p.view, ...SHOTS[name!]?.view, eye: v.view.eye, high: p.high })); console.log(name, JSON.stringify(v.counts));
