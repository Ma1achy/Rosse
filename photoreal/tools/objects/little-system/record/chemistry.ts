// What the worlds are made of, and why each has its colour. Reflectance by wavelength, not colour: the colour comes out at the end, under this star's light.
// Shapes of the curves are read off well-known laboratory spectra by eye and rounded (PRIOR), unless a source is named in the document. They are good to about a fifth.
import { exp, log, SIGMA, PI } from './num.ts';
import { boils, over, sublimes } from './physics.ts';
import { STAR, facts, gasWeight, world } from './worlds.ts';
/** um */ export const KNOTS = [.35, .40, .45, .50, .55, .60, .65, .70, .85, 1.0, 1.65, 2.2, 10.6] as const;
export interface Stuff { name: string; formula: string; elements: Record<string, number>; /** kg/m3 */ rho: number; melts?: number; /** boils at 1 atm, K, and heat of it, J/mol */ boils?: [number, number]; /** what is seen, by KNOTS; last is 1 - emissivity */ rho_l: number[]; why: string }
const s = (name: string, formula: string, elements: Record<string, number>, rho: number, rho_l: number[], why: string, melts?: number, boils?: [number, number]): Stuff => ({ name, formula, elements, rho, rho_l, why, ...(melts && { melts }), ...(boils && { boils }) });
export const STUFF: Record<string, Stuff> = {
  basalt: s('basalt soil', '(Mg,Fe,Ca)SiO3 with plagioclase', { O: .43, Si: .21, Fe: .14, Ca: .08, Mg: .07, Al: .07 }, 2900, [.05, .06, .07, .08, .088, .095, .102, .108, .12, .115, .17, .17, .06], 'ferrous iron and grains of metal made by the solar wind darken and redden it', 1430),
  highland: s('anorthite highland soil', 'CaAl2Si2O8', { O: .46, Si: .21, Al: .15, Ca: .11, Fe: .04, Mg: .03 }, 2700, [.11, .13, .15, .17, .185, .20, .21, .22, .25, .26, .34, .35, .06], 'almost no iron to take up light', 1820),
  greenglass: s('green volcanic glass', 'MgSiO3-Fe2SiO4 glass', { O: .43, Si: .21, Fe: .15, Mg: .11, Ca: .06, Al: .04 }, 2900, [.10, .20, .33, .45, .50, .45, .39, .36, .26, .20, .33, .36, .07], 'ferrous iron in glass takes up near infrared round 1 um and, by charge transfer, violet; green is what is left', 1650),
  sulphide: s('graphite and sulphide crust', 'C with MgS, FeS and enstatite', { O: .37, Si: .24, Mg: .19, S: .05, C: .03, Fe: .05, Ca: .07 }, 2800, [.045, .052, .062, .073, .084, .095, .106, .115, .14, .155, .2, .22, .08], 'graphite floats on a melt poor in oxygen and stays as the skin', 1700),
  rust: s('rust dust', 'nano-crystalline Fe2O3', { O: .43, Si: .21, Fe: .17, Mg: .05, Ca: .05, Al: .05, S: .03, Cl: .01 }, 2700, [.035, .04, .05, .075, .13, .22, .28, .31, .33, .32, .36, .34, .07], 'ferric iron takes up everything short of .53 um; light that splits water vapour frees the oxygen that makes it'),
  frost: s('water ice, fine', 'H2O', { O: .89, H: .11 }, 920, [.90, .92, .93, .93, .92, .91, .90, .88, .83, .75, .2, .12, .02], 'scatters all it gets until 1 um, where its bonds begin to take it up', 273.15, [373.15, 40660]),
  blueice: s('water ice, coarse and old', 'H2O', { O: .89, H: .11 }, 917, [.50, .57, .61, .61, .58, .51, .44, .38, .25, .14, .02, .01, .02], 'metres of clear path: red is lost first', 273.15, [373.15, 40660]),
  dryice: s('carbon dioxide ice', 'CO2', { C: .27, O: .73 }, 1560, [.70, .73, .75, .76, .76, .76, .75, .75, .73, .7, .55, .4, .2], 'clear grains'),
  tholin: s('tholin', 'C, H, N and O in no fixed order', { C: .55, H: .06, N: .25, O: .14 }, 1300, [.02, .03, .05, .09, .16, .25, .33, .40, .5, .54, .5, .4, .1], 'radiation joins methane and nitrogen into large molecules, which take up blue'),
  burntsalt: s('salt burnt by radiation', 'NaCl with colour centres', { Na: .39, Cl: .61 }, 2160, [.25, .26, .24, .29, .42, .52, .55, .56, .62, .66, .7, .68, .08], 'electrons caught in gaps of the crystal take up .46 um: white salt goes ochre', 1074),
  coal: s('carbon-bearing rock', 'clays with C, FeS and Fe3O4', { O: .42, Si: .13, Fe: .2, Mg: .1, C: .05, S: .06, H: .02, Ca: .02 }, 2300, [.030, .036, .041, .045, .048, .050, .052, .053, .055, .057, .065, .065, .05], 'magnetite and tar take up everything alike: grey'),
  clay: s('grey clay with bright salts', 'Mg silicate hydrate with Na2CO3', { O: .49, Si: .16, Mg: .15, Na: .04, C: .02, Fe: .11, H: .03 }, 2400, [.060, .075, .085, .092, .096, .099, .1, .1, .1, .1, .11, .1, .05], 'brine came up the cracks and left its salts'),
  sulphur: s('sulphur frost', 'S8', { S: 1 }, 2070, [.05, .08, .30, .66, .76, .80, .82, .83, .84, .85, .85, .84, .15], 'rings of eight take up violet; at 105 K the edge moves to .42 um and it is nearly white, so only the thick old beds are yellow', 388, [717.8, 45000]),
  fumarole: s('ferric sulphate and iodine ash', 'Fe2(SO4)3 with I2', { O: .47, S: .2, Fe: .21, Si: .1, I: .02 }, 2500, [.06, .08, .11, .10, .085, .10, .15, .19, .24, .26, .3, .25, .06], 'acid turns the rock to sulphate; iodine taken from the air stains it'),
  acid: s('sulphuric acid, 95 of 100, with dissolved iron and iodine', 'H2SO4', { S: .32, O: .65, H: .03 }, 1700, [.004, .006, .010, .006, .004, .006, .010, .012, .01, .006, .002, .002, .05], 'a few metres of iron sulphate and iodine in solution let nothing back but the glint of the sky', 270, [610, 62000]),
  water: s('sea water', 'H2O with NaCl, MgSO4', { O: .86, H: .11, Cl: .02, Na: .01 }, 1030, [.045, .05, .050, .035, .020, .006, .003, .002, .001, 0, 0, 0, .01], 'water takes up red; what comes back from below is blue', 271, [373.9, 40660]),
  weed: s('dark sea plants', 'cells', { O: .8, H: .1, C: .08, N: .02 }, 1040, [.010, .011, .012, .014, .020, .018, .014, .030, .32, .36, .1, .05, .02], 'light a twenty-sixth of Here\'s: pigments take nearly all of it'),
  leaf: s('green plants of Here', 'cells', { O: .74, H: .1, C: .14, N: .02 }, 900, [.025, .03, .032, .06, .085, .06, .045, .09, .45, .46, .25, .1, .03], 'the common leaf pigment of a yellow star'),
  ash: s('black sand and new lava', 'basaltic glass', { O: .43, Si: .23, Fe: .1, Ca: .08, Mg: .05, Al: .08, Na: .03 }, 2800, [.04, .045, .05, .053, .056, .06, .062, .064, .07, .07, .09, .09, .05], 'quenched before crystals could grow', 1430),
};
const at = (row: readonly number[], um: number) => { if (um <= KNOTS[0]) return row[0]!; for (let i = 1; i < KNOTS.length; i++) if (um <= KNOTS[i]!) { const t = (um - KNOTS[i - 1]!) / (KNOTS[i]! - KNOTS[i - 1]!); return row[i - 1]! + (row[i]! - row[i - 1]!) * t; } return row[row.length - 1]!; };
export const reflect = (id: string, um: number) => at(STUFF[id]!.rho_l, um);
/** Several things in one place, by share of ground. */
export const blend = (parts: Record<string, number>, um: number) => Object.entries(parts).reduce((t, [k, v]) => t + v * reflect(k, um), 0);
const bump = (x: number, a: number, m: number, s1: number, s2: number) => a * exp(-.5 * ((x - m) / (x < m ? s1 : s2)) ** 2);
/** The standard eye (fits of Wyman and others 2013), nm. */
const eye = (n: number): [number, number, number] => [bump(n, 1.056, 599.8, 37.9, 31) + bump(n, .362, 442, 16, 26.7) - bump(n, .065, 501.1, 20.4, 26.2), bump(n, .821, 568.8, 46.9, 40.5) + bump(n, .286, 530.9, 16.3, 31.1), bump(n, 1.217, 437, 11.8, 36) + bump(n, .681, 459, 26, 13.8)];
const planck = (um: number, T: number) => 1 / (um ** 5 * (exp(14387.7688 / (um * T)) - 1));
/** Linear screen channels of something that throws back R(um), under this star, white paper = 1, 1, 1. */
export function seen(R: (um: number) => number): [number, number, number] {
  const X = [0, 0, 0], W = [0, 0, 0]; for (let n = 390; n <= 710; n += 10) { const e = eye(n), l = planck(n / 1000, STAR.T), r = R(n / 1000); for (let i = 0; i < 3; i++) { X[i]! += e[i]! * l * r; W[i]! += e[i]! * l; } }
  const D = [.95047, 1, 1.08883], v = X.map((x, i) => x / W[i]! * D[i]!) as [number, number, number];
  return [3.2406 * v[0] - 1.5372 * v[1] - .4986 * v[2], -.9689 * v[0] + 1.8758 * v[1] + .0415 * v[2], .0557 * v[0] - .204 * v[1] + 1.057 * v[2]].map(x => Math.max(0, x)) as [number, number, number];
}
export const hex = (c: readonly number[], gain = 1) => '#' + c.map(x => { const y = Math.min(1, x * gain), g = y <= .0031308 ? 12.92 * y : 1.055 * exp(log(y) / 2.4) - .055; return Math.round(g * 255).toString(16).padStart(2, '0'); }).join('');

/** Iodine vapour, m2 a molecule (peak 4.24e-22 at 533 nm and 2.19e-22 at 500 nm: Saiz-Lopez 2004, Spietz 2006; wings PRIOR). */
export function iodine(um: number) { const n = um * 1000; return bump(n, 4.24e-22, 533, 27.6, 42) + bump(n, 2e-24, 400, 60, 60); }
/** Methane, per km-amagat (3.86 at .7265 um: Karkoschka 1994 as quoted by later work; the rest PRIOR). */
export function methane(um: number) { const n = um * 1000; return bump(n, .004, 543, 5, 5) + bump(n, .30, 619, 7, 9) + bump(n, .02, 598, 9, 9) + bump(n, .06, 640, 12, 12) + bump(n, .16, 667, 8, 8) + bump(n, .25, 703, 8, 8) + bump(n, 3.86, 727, 8, 9) + bump(n, 2, 795, 14, 14) + bump(n, 25, 890, 13, 13) + bump(n, 3, 860, 16, 16) + bump(n, 9, 1000, 35, 35) + bump(n, 60, 1665, 60, 70) + bump(n, 90, 2320, 130, 160); }
/** Molecules of a gas over a square metre of a world. */
export const column = (id: string, gas: string) => { const w = world(id), f = facts(w); return w.air[gas]! / f.pressure * f.pressure / (w.g * f.weight * 1.66053907e-27); };
/** Regret's daylight after its air: straight down once, iodine alone. */
export const throughRegret = (um: number, slant = 1) => exp(-iodine(um) * column('regret', 'I2') * slant);
/** The green giant: bright cloud, methane over it going down and up, and a yellow haze of sulphur and tar. */
export function giant(um: number) { const w = world('goodness'), f = facts(w), km = 1.6e5 * .034 / (w.g * f.weight * 1.66053907e-27) / 2.6868e25 / 1000, haze = .55 * exp(-(((um - .33) / .11) ** 2)) + .25 * exp(-(((um - .42) / .07) ** 2)); return .74 * exp(-methane(um) * km * 2.6) * (1 - Math.min(.9, haze)); }

/** Which stuff makes up the face of each world, in its parts. `bright` and `dark` are the two ends that maps mix between. */
export const FACE: Record<string, { bright: Record<string, number>; dark: Record<string, number>; caps?: Record<string, number>; sea?: string }> = {
  crisp: { bright: { sulphide: .7, highland: .3 }, dark: { sulphide: 1 } }, regret: { bright: { fumarole: .8, highland: .2 }, dark: { fumarole: 1 }, sea: 'acid' }, crumb: { bright: { coal: .8, greenglass: .2 }, dark: { coal: 1 } },
  here: { bright: { rust: .5, highland: .5 }, dark: { leaf: 1 }, caps: { frost: 1 }, sea: 'water' }, nearly: { bright: { highland: 1 }, dark: { basalt: 1 } }, second: { bright: { greenglass: .85, highland: .15 }, dark: { greenglass: .6, highland: .4 } },
  further: { bright: { rust: 1 }, dark: { rust: .45, basalt: .55 }, caps: { frost: .75, dryice: .25 } }, elbow: { bright: { basalt: .6, highland: .4 }, dark: { basalt: 1 } }, also: { bright: { clay: 1 }, dark: { coal: .7, clay: .3 } },
  bath: { bright: { ash: .6, sulphur: .15, highland: .25 }, dark: { ash: 1 }, caps: { frost: 1 }, sea: 'water' }, slip: { bright: { frost: .8, blueice: .2 }, dark: { blueice: 1 } }, ouch: { bright: { highland: .8, frost: .2 }, dark: { basalt: .5, highland: .5 } },
  lump: { bright: { coal: .6, tholin: .4 }, dark: { coal: .85, tholin: .15 } }, pip: { bright: { sulphur: .75, frost: .25 }, dark: { sulphur: .5, tholin: .3, coal: .2 } }, enough: { bright: { frost: .95, tholin: .05 }, dark: { burntsalt: .45, tholin: .35, frost: .2 } },
};
/** Elements of a face by weight, for the element view and the instruments. */
export function elements(id: string, dark = .5): Record<string, number> { const out: Record<string, number> = {}, f = FACE[id]!; for (const [part, k] of [[f.bright, 1 - dark], [f.dark, dark]] as const) for (const [n, v] of Object.entries(part)) for (const [e, q] of Object.entries(STUFF[n]!.elements)) out[e] = (out[e] ?? 0) + k * v * q; return out; }

/** Things players ask about, each with its cause, a sum that carries it, and an honest word on how good the cause is. */
export interface Cause { id: string; world: string; asks: string; answer: string; sum: () => Record<string, number>; holds: 'well' | 'fairly' | 'badly' }
const T = (id: string) => facts(world(id)).T, Pa = (id: string) => facts(world(id)).pressure;
export const CAUSES: Cause[] = [
  { id: 'violet', world: 'regret', asks: 'What makes the air violet?', holds: 'well', answer: 'Iodine vapour, thirty parts in a thousand million. Hot acid seas take the iodine out of salts, as in any school laboratory. It takes up green light and passes violet and red. Sunlight splits it, and in five atmospheres it is joined again within a blink.',
    sum: () => ({ column: column('regret', 'I2'), depthGreen: iodine(.533) * column('regret', 'I2'), depthBlue: iodine(.45) * column('regret', 'I2') }) },
  { id: 'darksea', world: 'regret', asks: 'What are the dark seas?', holds: 'fairly', answer: 'Sulphuric acid. Water cannot stay on a world with twice Here\'s light and this much air: it went up, was split and was lost. Acid stays liquid from below freezing to over 300 C, and iron and iodine dissolved in it swallow the light. Such seas need sulphur to be given off without end; on a world without rain of water it is.',
    sum: () => ({ ground: T('regret'), freezes: 270, boilsHere: boils(Pa('regret'), 610, 101325, 62000), vapour: over(T('regret'), 419, 133, 70000) }) },
  { id: 'heavy', world: 'regret', asks: 'Why so heavy for its size?', holds: 'fairly', answer: 'Seven tenths of it must be iron, the share Mercury has. A great blow early on could have taken the rest of its rock away.', sum: () => ({ density: facts(world('regret')).density, earths: facts(world('regret')).mass / 5.9722e24 }) },
  { id: 'greenflats', world: 'second', asks: 'What is green, flat and still solid so near a star?', holds: 'well', answer: 'Glass. Ice there would go up into space at metres a day. When Here caught this moon, tides melted it, and lava thin as oil filled the low ground, lay level and froze to green glass, coloured by iron that has met no oxygen. Beads of the same glass were brought from the Moon.',
    sum: () => ({ ground: T('second'), glassSoftens: 950, iceLostMetresADay: sublimes(over(T('second'), 273.16, 611.7, 51000), T('second'), .018) / 920 * 86400 }) },
  { id: 'warmsea', world: 'bath', asks: 'What keeps the sea liquid so far out?', holds: 'badly', answer: 'Tides. The three great moons pull each other\'s orbits long, and the giant kneads Bath seventy times as hard as Jupiter kneads Io. It is enough, but the crust under the sea can only be a few kilometres thick, its islands are all young volcanoes, and the moons drift outward and end it after some hundred million years. One has arrived in its good season.',
    sum: () => ({ tide: facts(world('bath')).tide, sun: facts(world('bath')).light * (1 - world('bath').albedo) / 4, ground: T('bath'), io: 2.5 }) },
  { id: 'oxygen', world: 'bath', asks: 'Why is there oxygen?', holds: 'fairly', answer: 'Dark plants in the sea, living on a twenty-sixth of Here\'s light, which is still a hundred times what they need. Without `imaginedLife` the oxygen falls to what sunlight frees from water, a thousandth of this. One could nearly breathe it: there is enough oxygen for a mountaineer, but sixteen times the carbon dioxide that leaves a head clear, and sulphur.',
    sum: () => ({ oxygen: world('bath').air.O2!, onEverest: 7100, carbonDioxide: world('bath').air.CO2! / 101325 * 1e6 }) },
  { id: 'giantgreen', world: 'goodness', asks: 'Why is the giant green?', holds: 'fairly', answer: 'Methane takes the red, a sulphur haze takes the blue. The clouds lie deep, so that light passes through kilometres of methane twice.', sum: () => { const c = seen(giant); return { red: c[0], green: c[1], blue: c[2] }; } },
  { id: 'redworld', world: 'further', asks: 'Which iron makes Further red?', holds: 'well', answer: 'Ferric oxide in grains of a few millionths of a millimetre, a coat on every other grain.', sum: () => ({ boilsWater: boils(Pa('further'), 373.15, 101325, 43000), noon: T('further') * 1.3 }) },
  { id: 'caps', world: 'further', asks: 'What are the caps?', holds: 'well', answer: 'Water ice, with a skin of frozen air in winter. The air is thick enough for salt water to run in the deep valleys on a summer noon.', sum: () => ({ airFreezes: 1 / (1 / 194.7 - 8.314462 * log(Pa('further') / 101325) / 26200), ground: T('further') }) },
  { id: 'cracked', world: 'enough', asks: 'What is in the cracks of Enough?', holds: 'fairly', answer: 'Salt from a sea that froze, turned ochre by radiation, and tar. Water swells as it freezes: a sea closing over from above splits its lid.', sum: () => ({ ground: T('enough'), swells: 1 / .917 }) },
  { id: 'crispair', world: 'crisp', asks: 'Has Crisp any air?', holds: 'well', answer: 'None that lasts: at noon the ground melts lead.', sum: () => ({ noon: Math.pow(facts(world('crisp')).light * .92 / SIGMA, .25), leadMelts: 600.6 }) },
  { id: 'thinargon', world: 'ouch', asks: 'Why has Ouch any air at all?', holds: 'well', answer: 'Potassium in rock turns to argon, and nothing so heavy leaves a world of this pull. It is far too thin for a parachute, which has been established.', sum: () => ({ pressure: Pa('ouch'), here: Pa('here') }) },
  { id: 'greatmoons', world: 'goodness', asks: 'Can a giant have moons this heavy?', holds: 'badly', answer: 'Not by the usual way: a giant\'s own disc makes moons of a ten thousandth of its mass, and these are nearly a hundredth. The nearest honest story is that Goodness took them from the path of another giant that is no longer here. Nobody has seen it done.', sum: () => ({ share: (facts(world('bath')).mass + facts(world('ouch')).mass + facts(world('slip')).mass) / facts(world('goodness')).mass }) },
  { id: 'ice', world: 'slip', asks: 'Why is Slip blue in places?', holds: 'well', answer: 'Old coarse ice, swept clean and pressed clear: light goes metres into it and loses its red.', sum: () => ({ ground: T('slip'), tide: facts(world('slip')).tide }) },
  { id: 'yellowpip', world: 'pip', asks: 'What makes Pip yellow?', holds: 'fairly', answer: 'Sulphur left behind when its ice went, standing in spires where larger grains shaded the ice beneath.', sum: () => ({ ground: T('pip'), sulphurMelts: 388 }) },
];
void gasWeight; void PI;
