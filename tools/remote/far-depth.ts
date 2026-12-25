import { openCatalogue } from '../../src/universe/catalogue';
import { ETA_NOW } from '../../src/universe/cosmology';
const HOME: any = { cell: [96, 224, 96], offset: [0, 0, 0] };
const [name, deg, mags] = [process.env.N!, +process.env.DEG!, process.env.MAGS!.split(',').map(Number)];
const s: any = openCatalogue(); let sum = 0, made = 0;
for (const m of mags) { const t = performance.now(), e = s.look({ etaNow: ETA_NOW, s: 1, origin: HOME, apex: HOME, axis: [1, .2, .1], cosHalf: Math.cos(deg * Math.PI / 180), chi: [0, 9600], cut: { magnitude: m } }); const d = (performance.now() - t) / 1000; sum += d;
  const z: number[] = []; const v = new DataView(e.gpu); for (let i = 0; i < e.count; i++) z.push(2 ** (v.getUint16(i * 64 + 30, true) / 5000) - 1); z.sort((a, b) => a - b);
  console.log(name, 'half angle', deg, 'r <', m, 'galaxies', e.count, 'tiles', s.web.made - made, 'web s', s.web.seconds.toFixed(1), 'step s', d.toFixed(1), 'all s', sum.toFixed(1), 'z median', (z[z.length >> 1] ?? 0).toFixed(2), 'by level', s.web.byLevel.slice(6).join('/')); made = s.web.made; }
const saved = s.save(); console.log(name, 'tiles to keep', (saved.byteLength / 1e6).toFixed(1), 'MB');
