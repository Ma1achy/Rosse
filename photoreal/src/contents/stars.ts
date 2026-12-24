// What a galaxy holds, by address: stars, clusters, nebulae. A STAND-IN.
//
// The engine has addresses for galaxies and none yet below them (docs/modules.md, 4.3, plans
// them). Search and names need something true to walk, so this draws it: every family of
// things has its own cubic lattice round the galaxy's centre, coarse for the rare and bright,
// fine for the common and faint, as the halo levels do. A cell's members follow from the
// galaxy's name, the family and the cell alone. When the engine's own kinds arrive they
// replace this file behind `Contents`; numbers and names stay if cells and order stay.
//
// Rates are round values from memory (Kroupa's initial masses, a steady past), checked only for
// order of magnitude. Bounds are exact: no member is ever outside what `BOUNDS` says.
import { child, uniform, type Name } from '../photometric/census/chance';
import type { Galaxy } from '../photometric/census/galaxy';
import { exp, log, pow } from '../universe/det';
import type { Vec3 } from '../universe/interface';
import { FAMILIES, type Family, type Inner } from '../names/pack';

export type Form = 'disc' | 'young' | 'halo';
/** cell: pc. perStar: how many for each star ever formed (young: for each star formed in the last 10 Myr). light: least and most, Suns. */
interface Law { cell: number; perStar: number; form: Form; mass: [number, number]; light: [number, number]; radius: [number, number] }
export const LAWS: Record<Family, Law> = {
  'great star': { cell: 512, perStar: 1.4e-4, form: 'young', mass: [40, 120], light: [2e5, 3e6], radius: [9, 900] },
  'blue giant': { cell: 256, perStar: 3.5e-3, form: 'young', mass: [8, 40], light: [3e3, 4e5], radius: [3, 1100] },
  'giant': { cell: 32, perStar: 4e-3, form: 'disc', mass: [0.9, 8], light: [20, 5e3], radius: [5, 300] },
  'white star': { cell: 32, perStar: 3e-3, form: 'disc', mass: [2, 8], light: [12, 3e3], radius: [1.6, 5] },
  'yellow-white star': { cell: 8, perStar: 0.018, form: 'disc', mass: [1.1, 2], light: [1.4, 14], radius: [1, 2] },
  'sunlike star': { cell: 8, perStar: 0.09, form: 'disc', mass: [0.6, 1.1], light: [0.08, 1.8], radius: [0.5, 1.3] },
  'red dwarf': { cell: 4, perStar: 0.62, form: 'disc', mass: [0.08, 0.6], light: [2e-4, 0.09], radius: [0.09, 0.62] },
  'brown dwarf': { cell: 4, perStar: 0.18, form: 'disc', mass: [0.013, 0.08], light: [1e-7, 2e-4], radius: [0.08, 0.12] },
  'black hole': { cell: 32, perStar: 1.5e-3, form: 'disc', mass: [4, 60], light: [0, 0], radius: [1e-5, 3e-4] },
  'neutron star': { cell: 16, perStar: 6e-3, form: 'disc', mass: [1.1, 2.2], light: [1e-6, 0.1], radius: [1.4e-5, 2e-5] },
  'white dwarf': { cell: 8, perStar: 0.06, form: 'disc', mass: [0.4, 1.35], light: [1e-5, 0.1], radius: [0.004, 0.018] },
  'open cluster': { cell: 256, perStar: 1e-6, form: 'disc', mass: [100, 3e4], light: [100, 1e6], radius: [0, 0] },
  'globular cluster': { cell: 2048, perStar: 1.5e-9, form: 'halo', mass: [1e4, 4e6], light: [5e3, 2e6], radius: [0, 0] },
  'glowing nebula': { cell: 256, perStar: 2e-4, form: 'young', mass: [50, 1e6], light: [1e3, 1e7], radius: [0, 0] },
  'planetary nebula': { cell: 256, perStar: 6e-8, form: 'disc', mass: [0.1, 1], light: [50, 1e4], radius: [0, 0] },
  'supernova remnant': { cell: 256, perStar: 1.4e-5, form: 'young', mass: [5, 5000], light: [10, 1e5], radius: [0, 0] },
  'dark nebula': { cell: 256, perStar: 3e-8, form: 'disc', mass: [50, 1e5], light: [0, 0], radius: [0, 0] },
};
/** Size, pc: what `biggest` compares for things that are not stars. */
const SIZE: Partial<Record<Family, [number, number]>> = { 'open cluster': [2, 15], 'globular cluster': [10, 60], 'glowing nebula': [1, 150], 'planetary nebula': [0.05, 1.5], 'supernova remnant': [1, 50], 'dark nebula': [0.5, 40] };
export const sizeRange = (f: Family) => SIZE[f] ?? LAWS[f].radius.map(r => r * SUN_PC) as [number, number];
export const SUN_PC = 2.2546e-8;
export const STARS = FAMILIES.slice(0, 11), CLOUDS = FAMILIES.slice(13), CLUSTERS = FAMILIES.slice(11, 13);
export const isStar = (f: Family) => FAMILIES.indexOf(f) < 11;

export interface Thing {
  inner: Inner; name: Name;
  /** From the galaxy's centre on its disc's axes, pc. */ at: Vec3;
  /** Suns. */ mass: number; light: number;
  /** Surface, K; 0 where it means nothing. */ kelvin: number;
  /** Radius, pc. */ size: number;
  /** Gyr. */ age: number;
  /** Nebulae: what they look like. */ shape?: string;
}
/** Where things may lie: outside, there is nothing. All pc. */
interface Support { R: number; z: number; r: number }

const between = (a: number, b: number, u: number) => a <= 0 ? 0 : exp(log(a) + (log(b) - log(a)) * u);
const clamp = (v: number, r: readonly [number, number]) => Math.min(r[1], Math.max(r[0], v));
/** Masses fall as m^-slope. */
const drawMass = (r: readonly [number, number], slope: number, u: number) => { const p = 1 - slope, a = pow(r[0], p), b = pow(r[1], p); return clamp(pow(a + (b - a) * u, 1 / p), r); };
const SLOPE: Partial<Record<Family, number>> = { 'red dwarf': 1.3, 'brown dwarf': 0.3, 'black hole': 2.2, 'neutron star': 3, 'open cluster': 2, 'globular cluster': 1.5, 'glowing nebula': 1.8, 'dark nebula': 1.6, 'supernova remnant': 1.4 };
/** Light of a star that burns hydrogen, Suns. */
const mainLight = (m: number) => m < 0.43 ? 0.23 * pow(m, 2.3) : m < 2 ? pow(m, 4) : m < 20 ? 1.4 * pow(m, 3.5) : 2800 * m * (m / 20);
const SHAPES: Partial<Record<Family, readonly string[]>> = {
  'glowing nebula': ['shell', 'pillars', 'wings', 'bowl', 'arch', 'cave', 'flower', 'veil'], 'planetary nebula': ['ring', 'hourglass', 'disc', 'spiral', 'eye', 'shell'],
  'supernova remnant': ['threads', 'shell', 'broken ring', 'web'], 'dark nebula': ['river', 'finger', 'cloak', 'bird', 'globe'],
};

export class Contents {
  private readonly disc: Support; private readonly young0: Support; private readonly halo: Support;
  private readonly h: number; private readonly hz: number; private readonly a: number;
  private readonly total: number; private readonly young: number; private readonly bulge: number;
  /** Number per pc^3 in the middle, for a star formed: disc and round part. */ private readonly d0: number; private readonly y0: number; private readonly b0: number; private readonly g0: number; private readonly ga: number;
  constructor(readonly galaxy: Galaxy) {
    const g = galaxy;
    this.total = g.stars / 0.5; this.young = g.smoothSfr * 1e7 / 0.5;
    this.bulge = Math.min(1, Math.max(0.01, g.bulge)); this.h = g.discScale * 1000; this.hz = this.h * Math.min(0.6, g.thickness) * 0.8; this.a = Math.max(60, g.bulgeRadius * 1000 * 0.77);
    this.disc = { R: 6 * this.h, z: 7 * this.hz, r: Math.min(12 * this.a, 12 * this.h) }; this.young0 = { R: 4.5 * this.h, z: 1.6 * this.hz, r: 0 }; this.ga = Math.max(this.h, 2 * this.a); this.halo = { R: 0, z: 0, r: 12 * this.ga };
    const v = 4 * Math.PI * this.h * this.h * this.hz, plummer = (a: number) => 3 / (4 * Math.PI * a * a * a);
    this.d0 = (1 - this.bulge) / v; this.y0 = 1 / (v * 0.35); this.b0 = this.bulge * plummer(this.a); this.g0 = plummer(this.ga);
  }
  /** Young things end where stars stop forming, 4.5 scale lengths out. */
  private edge(form: Form) { return form === 'young' ? this.young0 : this.disc; }
  /** pc: nothing lies further from the centre on any axis. */
  reach(f: Family) { const s = LAWS[f].form === 'halo' ? this.halo : this.edge(LAWS[f].form); return Math.max(s.R, s.z, s.r); }
  /** Mean number in a cell whose middle is at p. */
  private rate(f: Family, x: number, y: number, z: number) {
    const L = LAWS[f], v = L.cell * L.cell * L.cell, R2 = x * x + y * y, r2 = R2 + z * z, az = Math.abs(z);
    if (L.form === 'halo') { if (r2 > this.halo.r * this.halo.r) return 0; const q = 1 + r2 / (this.ga * this.ga); return v * this.total * L.perStar * this.g0 / (q * q * Math.sqrt(q)); }
    let n = 0;
    const thin = L.form === 'young' ? 0.35 : 1, edge = this.edge(L.form);
    if (R2 < edge.R * edge.R && az < edge.z) n += (thin < 1 ? this.y0 : this.d0) * exp(-Math.sqrt(R2) / this.h - az / (this.hz * thin));
    if (thin === 1 && r2 < this.disc.r * this.disc.r) { const q = 1 + r2 / (this.a * this.a); n += this.b0 / (q * q * Math.sqrt(q)); }
    return n * v * L.perStar * (thin < 1 ? this.young : this.total);
  }
  /** Could the box of cells hold anything? Never wrongly no. lo: first cell; n: cells a side. */
  holds(f: Family, lo: readonly number[], n: number) {
    const c = LAWS[f].cell, near = (v: number) => { const a = v * c, b = (v + n - 1) * c; return a > 0 ? a : b < 0 ? -b : 0; };
    const x = near(lo[0]!), y = near(lo[1]!), z = near(lo[2]!), R2 = x * x + y * y;
    if (LAWS[f].form === 'halo') return R2 + z * z <= this.halo.r * this.halo.r;
    const edge = this.edge(LAWS[f].form);
    return (R2 <= edge.R * edge.R && z <= edge.z) || (LAWS[f].form === 'disc' && R2 + z * z <= this.disc.r * this.disc.r);
  }
  /** How many a cell holds. Cell i covers (i - 1/2) to (i + 1/2) cells. */
  count(f: Family, cell: Vec3) { return this.drawn(f, cell).count; }
  private drawn(f: Family, cell: Vec3) {
    const c = LAWS[f].cell, mean = this.rate(f, cell[0] * c, cell[1] * c, cell[2] * c);
    if (!(mean > 0)) return { count: 0, name: this.galaxy.name };
    const name = child(child(child(child(this.galaxy.name, 5000 + FAMILIES.indexOf(f)), cell[0]), cell[1]), cell[2]), u = uniform(name, 1);
    if (mean > 200) return { count: Math.floor(mean + u), name };
    let p = exp(-mean), s = p, k = 0;
    while (u > s && k < 400) { k++; p *= mean / k; s += p; }
    return { count: k, name };
  }
  /** Members of one cell, in their order for good. */
  cell(f: Family, cell: Vec3): Thing[] { const { count, name } = this.drawn(f, cell); return Array.from({ length: count }, (_, i) => this.make(f, cell, i, child(name, i))); }
  /** One member by address, or null if there is none. */
  thing(i: Inner): Thing | null { const { count, name } = this.drawn(i.family, i.cell); return i.index < count ? this.make(i.family, i.cell, i.index, child(name, i.index)) : null; }
  private make(f: Family, cell: Vec3, index: number, name: Name): Thing {
    const L = LAWS[f], u = (l: number) => uniform(name, l), at = cell.map((v, a) => (v + u(2 + a) - 0.5) * L.cell) as Vec3, inner = { family: f, cell, index };
    const mass = drawMass(L.mass, SLOPE[f] ?? 2.3, u(5)), t: Thing = { inner, name, at, mass, light: 0, kelvin: 0, size: 0, age: 0.05 + 10 * u(6) };
    let light = 0, radius = 0;
    switch (f) {
      case 'great star': case 'blue giant': { light = mainLight(mass) * (0.8 + 0.6 * u(7)); t.age = 0.003 + 0.2 * u(6) / mass; const old = u(8); t.kelvin = old > 0.9 ? 3400 + 1200 * u(9) : old > 0.75 ? 6000 + 9000 * u(9) : 20000 + 24000 * Math.min(1, mass / 60) * (0.7 + 0.3 * u(9)); break; }
      case 'giant': light = between(L.light[0], L.light[1], u(7) * u(8)); t.kelvin = 5100 - 480 * (log(light) / Math.LN10); t.age = Math.min(12, 10 * pow(mass, -2.5)); break;
      case 'white star': case 'yellow-white star': case 'sunlike star': case 'red dwarf': { light = mainLight(mass) * (0.75 + 0.6 * u(7)); radius = mass < 1 ? pow(mass, 0.85) : pow(mass, 0.6); t.kelvin = 0; t.age = Math.min(t.age, 9 * pow(Math.max(0.9, mass), -2.5)); break; }
      case 'brown dwarf': light = between(1e-6, 1e-4, u(7)); radius = 0.1; break;
      case 'black hole': radius = mass * 4.245e-6; break;
      case 'neutron star': light = between(L.light[0], L.light[1], u(7)); radius = 1.7e-5; t.kelvin = between(3e5, 2e6, u(8)); break;
      case 'white dwarf': light = between(L.light[0], L.light[1], u(7) * 0.8); radius = 0.0126 * pow(mass / 0.6, -1 / 3); break;
      default: { light = clamp(mass * between(1, 10, u(7)), L.light); if (f === 'open cluster') t.age = 0.002 + 2 * u(6) * u(6); if (f === 'globular cluster') t.age = 9 + 4 * u(6); if (f === 'planetary nebula') { t.age = 1e-5 * (1 + u(6)); light = between(50, 1e4, u(7)); } if (f === 'supernova remnant') t.age = 3e-5 * u(6); if (L.form === 'young' && f === 'glowing nebula') t.age = 0.004 * u(6); if (f === 'dark nebula') light = 0; }
    }
    t.light = clamp(light, L.light);
    if (isStar(f)) {
      if (!radius) radius = Math.sqrt(t.light) * (5772 / t.kelvin) ** 2;
      radius = clamp(radius, L.radius);
      if (!t.kelvin && t.light > 0) t.kelvin = 5772 * Math.sqrt(Math.sqrt(t.light) / radius);
      t.size = radius * SUN_PC;
    } else { t.size = between(...sizeRange(f), (u(9) + u(10)) / 2); t.shape = SHAPES[f]?.[Math.floor(u(11) * SHAPES[f]!.length)]; if (f === 'glowing nebula') t.kelvin = 8000; }
    return t;
  }
}
export { between };
