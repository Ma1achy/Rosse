// The people. One Tupple, many Tupple. The record has the shape the settlements read (settlements/people.ts); what they alone have is a value of its own, `recklessness`,
// which can be lent to any other people that builds rockets.
import { pick } from './num.ts';
import { terminal } from './terminal.ts';
export const TUPPLE = {
  v: 1, id: 'tupple', base: 'a small shore people with good hands who build before they reckon', seed: 4242,
  body: { height: .92, mass: 21, door: [.7, 1.15], reach: 1.15, step: .11, limbs: 4, eyes: 'two' },
  senses: { sight: .7, smell: .05, sound: .15, touch: .1, band: [380, 690] }, stands: { T: [4, 31], medium: 'air', solvent: 'water', plough: .15 },
  time: { now: 61, came: -4100, age: 19, here: true }, number: { dense: 160, grow: .004, house: 9, town: .35, steep: 1 },
  food: { grain: .1, paddy: 0, herd: 0, garden: .3, orchard: .2, fish: .4, brought: 0, land: .12, wet: .4 },
  craft: { earth: .8, wood: 1.2, stone: .5, brick: .7, lime: .6, glass: .9, iron: 1, concrete: .8, steel: 1.1, beyond: .02 }, carry: ['foot', 'cart', 'train', 'boat', 'lorry'], piece: 90, power: 2600, lift: true,
  share: { enclosed: .1, split: .9, order: .15, rich: .1 }, sacred: { much: .02, high: .6, water: .8, face: 0, dead: 'garden' }, habits: { green: .9, closed: .4, yard: .2, straight: .05, hedge: .3, curl: .6, avenue: .1, open: .9 },
} as const;
/** What another people needs to be given to run a space program in the same spirit. Lend the whole object, or only `recklessness`. */
export interface Habit { /** 0: checks everything twice. 1: checks whether it is still there. */ recklessness: number; /** steel rods added after each failure */ struts: number; /** boosters added after each failure */ boosters: number; /** share of trials given up for good */ gives_up: number }
export const HABIT: Habit = { recklessness: .8, struts: 6, boosters: .5, gives_up: 0 };
/** Body: how it lives, and what follows for its looks. The builder's record is draw/tupple.body. */
export const BODY = {
  descent: 'shore climbers: wide pads on three fingers and a thumb, for wet rock and later for ladders', eyes: 'large, set apart on low mounds, amber with a level bar of a pupil: the horizon stays sharp when they lean, and nothing else about them does',
  skin: 'moss green on the back with darker freckles, pale at the throat; the green is a pigment over blue-scattering skin, as in tree frogs', crest: 'three soft lobes from brow to nape that stand up when they are pleased or alarmed; nobody has told the two apart by the lobes alone',
  suit: 'undyed sailcloth with brick-red bands, a bell jar for a helmet, tied down with cord', puff: 'at the first jolt the suit fills to a ball of 1.7 m',
} as const;
/** Speed at which a frightened Tupple meets the ground on a world with air, m/s. */ export const landing = (g: number, air: number) => terminal(BALL.mass, g, air, BALL.width);
export const BALL = { mass: 34, width: 1.7 } as const;
const A = ['Bo', 'Wen', 'Dib', 'Tam', 'Ol', 'Mip', 'Hap', 'Nub', 'Fen', 'Lum', 'Pod', 'Quill', 'Sorrel', 'Teasel', 'Ruddy', 'Moss', 'Brim', 'Clop', 'Wick', 'Dabber'], B = ['by', 'dle', 'kin', 'wick', 'per', 'low', 'nock', 'bit', 'mer', 'set', '', ''], C = ['of the Ladder', 'from the Shed', 'the Younger', 'the Sooner', 'of Row Two', 'twice', 'from Downwind', 'the Tall', 'with the Hat', 'next door', '', '', '', '', ''];
export const crewName = (...at: (number | string)[]) => `${pick(A, ...at, 'a')}${pick(B, ...at, 'b')} ${pick(C, ...at, 'c')}`.trim();
