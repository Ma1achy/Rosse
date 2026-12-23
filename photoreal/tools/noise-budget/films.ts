// vite-node films.ts <out.json>: grain, characteristic curve and scatter of every film in the picker, at the study's frame size.
import { writeFileSync } from 'node:fs';
import { choices } from '../../src/ui/device-picker';
import { library } from '../../src/graph/observe';
import { filmDevice, grainTexture, automaticSeconds, type FilmId } from '../../src/photometric/film/device';
import { filmParameters } from '../../src/photometric/film/parameters';
import { grainPerExposure } from '../../src/photometric/film/rig';

const out = [];
for (const d of choices('hst_true_halpha', library[0]!)) {
  if (!('film' in d)) continue;
  const id = d.film as FilmId, dev = filmDevice(id), seconds = automaticSeconds(id);
  const cfg = filmParameters({ id, cdPerUnit: 1, skyCd: 0, seconds, fNumber: dev.lens.fRange![0]!, automatic: true, program: 'Auto', tracking: true, crop: 1, frame: 1, perPixelFlux: true, metering: dev.cine ? 'spot' : 'centre' }, 1512, 944);
  out.push({ name: d.name, id, iso: dev.stock.params.iso, reflection: dev.reflection, mono: dev.mono, chromogenic: !!dev.stock.chromogenic, impl: dev.stock.impl, perFrame: grainPerExposure(id), k: dev.body.k, cfg: Array.from(cfg) });
}
writeFileSync(process.argv[2]!, JSON.stringify({ grains: Array.from(grainTexture().slice(0, 258)), films: out }));
console.log(out.length);
