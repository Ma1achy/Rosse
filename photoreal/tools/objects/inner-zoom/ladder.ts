// The ladder: every step from a hand's breadth to a millionth of a proton's width. One table that the renderer, the document and the tests all read. fields in metres across.
import { INSTRUMENTS, type Eye } from './instrument.ts';
/** made: 'shader' worked out at the pixel, 'parts' a list of placed things made in the background, 'table' a small stored curve. reads, ops: a pixel. */
export interface Step { from: number; to: number; id: string; what: string; maker: string; eye: Eye; made: 'shader' | 'parts' | 'table'; reads: number; ops: number; bytes: number; hand: string }
const S = (from: number, to: number, id: string, what: string, maker: string, eye: Eye, made: Step['made'], reads: number, ops: number, bytes: number, hand: string): Step => ({ from, to, id, what, maker, eye, made, reads, ops, bytes, hand });
export const LADDER: Step[] = [
  S(1e-1, 1e-2, 'bed', 'ground, leaf, water by the hand', 'grain.h bed(), leaf veins', 'light', 'parts', 6, 900, 3.2e6, 'grains under 2 px are the page: cover, slope spread, self shadow'),
  S(1e-2, 1e-3, 'grain', 'single grains, net of veins, small animals', 'grain.h make()', 'light', 'parts', 8, 1500, 8e5, 'the plain form of a grain gains its skin as octaves grow over a pixel'),
  S(1e-3, 1e-4, 'skin', 'one grain, skin cells, plankton', 'grain.h skin(), small_life', 'light', 'shader', 6, 2600, 2e5, 'light gives way to electrons over a third of a decade; the shape is the same function'),
  S(1e-4, 1e-5, 'marks', 'blows, chips; guard cells; one diatom', 'grain.h marks()', 'sem', 'shader', 2, 3200, 6e4, 'each octave fades in between 1.5 and 4 px'),
  S(1e-5, 1e-6, 'ledges', 'trains of ledges, etch pits; bacteria, chloroplasts', 'grain.h rise[]', 'sem', 'shader', 2, 3400, 6e4, 'trains of 90, 21, 4 and 1 nm, coarsest first'),
  S(1e-6, 1e-7, 'sheets', 'single sheets of the lattice; membranes, viruses', 'quartz.sheets(), leaf.sheets()', 'probe', 'shader', 2, 900, 6e4, 'a sheet is there where its middle lies under the skin'),
  S(1e-7, 1e-8, 'crowd', 'edges of sheets; proteins and ribosomes in their crowd', 'atoms(), crowd.cpp', 'probe', 'parts', 10, 2200, 2e6, 'step heights equal the sum of the atoms that make them'),
  S(1e-8, 1e-9, 'lattice', 'atoms in their order or disorder; molecules', 'matter.py', 'drawn', 'shader', 10, 700, 2e4, 'the probe height is a level of the same density that is drawn next'),
  S(1e-9, 1e-10, 'bond', 'single atoms and what holds them', 'atoms.json, H2plus', 'drawn', 'table', 8, 220, 8e3, 'same sum over atoms, fewer in view'),
  S(1e-10, 1e-12, 'shells', 'inner shells of one atom', 'atoms.json', 'drawn', 'table', 1, 60, 8e3, 'brightness by logarithm; one curve all the way in'),
  S(1e-12, 1e-13, 'empty', 'an even mist of electrons and nothing else', 'n(0) of the same curve', 'drawn', 'table', 1, 20, 0, 'the nucleus is a point of its own charge until it reaches 2 px'),
  S(1e-13, 2e-15, 'nucleus', 'charge of the nucleus, soft-edged', 'dense.nuclear()', 'drawn', 'table', 1, 40, 2e3, 'charge along the line of sight, same total as the point'),
  S(2e-15, 1e-16, 'proton', 'charge of one proton, an exponential; pressure and spin only as curves', "dense.nuclear('H')", 'drawn', 'table', 1, 30, 1e3, 'one of the nucleus\' own, picked by seed'),
  S(1e-16, 1e-18, 'unknown', 'quarks are smaller than 4.3e-19 m, if they have a size. No picture is offered', '-', 'drawn', 'table', 0, 4, 0, 'the picture stays as it is, blurs out, and says why'),
];
export const step = (field: number): Step => LADDER.find(s => field > s.to * (1 - 1e-12)) ?? LADDER[LADDER.length - 1]!;
export const cost = (s: Step, w = 3024, h = 1890) => ({ reads: s.reads * w * h, ops: s.ops * w * h, bytes: s.bytes });
if (process.argv[1]?.endsWith('ladder.ts')) for (const s of LADDER) console.log(`| ${s.from} to ${s.to} m | ${s.what} | ${s.maker} | ${INSTRUMENTS[s.eye].label} | ${s.made}, ${s.reads} reads, ${s.ops} ops, ${(s.bytes / 1024).toFixed(0)} kB; ${(cost(s).ops / 1e9).toFixed(1)} G ops a frame | ${s.hand} |`);
