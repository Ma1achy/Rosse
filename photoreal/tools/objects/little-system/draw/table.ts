import { WORLDS } from '../record/worlds.ts';
console.log(JSON.stringify(WORLDS.map(w => ({ id: w.id, name: w.name, parent: w.parent, R: w.R, a: w.a, e: w.e, node: w.node, peri: w.peri, mean: w.mean }))));
