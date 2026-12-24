// Sights: what a traveller goes to see. Each has a place, a size, a cause and a sum that it can stand, melt, flow or be seen. Places from our own seeds, not from the game's maps.
import { between, rad } from './num.ts';
import { arch } from './physics.ts';
import { world } from './worlds.ts';
export type Shape = 'arch' | 'basin' | 'canyon' | 'flats' | 'range' | 'cap' | 'sea' | 'islands' | 'volcano' | 'spires' | 'cracks' | 'pits' | 'cliff' | 'storm' | 'ridge' | 'field';
export interface Sight { id: string; world: string; name: string; shape: Shape; lat: number; lon: number; /** m across or long */ size: number; /** m high, or deep if below 0 */ height: number; cause: string; see: string; sum?: Record<string, number> }
const at = (w: string, id: string, name: string, shape: Shape, lat: number, size: number, height: number, cause: string, see: string, sum?: Record<string, number>): Sight => ({ id, world: w, name, shape, lat, lon: Math.round(between(-180, 180, 'sight', w, id) * 10) / 10, size, height, cause, see, ...(sum && { sum }) });
const stands = (w: string, span: number, rise: number) => { const a = arch(2900, world(w).g, span, rise); return { crownMPa: a.crown / 1e6, footMPa: a.foot / 1e6, basaltBearsMPa: 100 }; };
export const SIGHTS: readonly Sight[] = [
  at('crisp', 'polepit', 'the Cool Cupboard', 'pits', 88, 41e3, -3200, 'a crater at the pole whose floor never sees the star; frost lies in it at 90 K, two walks from rock at 600 K', 'the only ice on Crisp, seen as a grey shine by the light of the crater\'s own rim'),
  at('crisp', 'hollows', 'the Colander', 'field', 24, 96e3, -40, 'sulphides boil off in the noon heat and leave flat bright hollows', 'bright holes with no rims, by the thousand'),
  at('regret', 'longsea', 'the Ink', 'sea', -8, 3.9e6, -2100, 'the lowest third of Regret, filled with acid', 'no blue anywhere: a black sheet with a violet glint, and slow heavy waves'),
  at('regret', 'stair', 'the Stair', 'range', 14, 740e3, 7000, 'iron-rich crust pushed up; under 1.7 g rock flows if piled higher', 'at 7 km the air is still thicker than at Here\'s shore'),
  at('regret', 'snowhead', 'the Black Snow', 'cap', 81, 1.1e6, 30, 'iodine falls out of the air where the polar plateau is coldest', 'plates like broken slate, falling at a walk'),
  at('crumb', 'dent', 'the Dent', 'basin', -12, 71e3, -14e3, 'one blow, more than half as wide as the moon, taken up by its pores', 'standing in it one sees only Crumb; standing on the rim, only the dark'),
  at('nearly', 'arches', 'the Three Handles', 'arch', 6, 1150, 470, 'the roof of a lava tube left standing. The tube ran along a rim; both flanks slid into the canyon and the thickest hoops stayed', 'three arches in line, the largest a kilometre from foot to foot, with Here hanging in it once a round for whoever stands in the right place', stands('nearly', 1150, 470)),
  at('nearly', 'bowl', 'the Great Saucer', 'basin', 3, 930e3, -5200, 'one of three blows that let dark lava in', 'dark floor, two rings of hills'), at('nearly', 'second-bowl', 'the Other Saucer', 'basin', -38, 610e3, -4300, 'the second', 'smaller, and with a smaller one in it'), at('nearly', 'dish', 'the Far Dish', 'basin', 22, 480e3, -3900, 'the third, on the side that never sees Here', 'first seen by a crew that was trying to come home'),
  at('nearly', 'canyon', 'the Seam', 'canyon', 9, 640e3, -3600, 'the lid of a cooling moon pulled apart along the Great Saucer\'s outer ring', 'walls 3 km high; the Handles stand on its north rim'),
  at('second', 'lakes', 'the Level', 'flats', -4, 212e3, 0, 'a lake of lava that lay as level as water and froze to glass', 'so flat that it curves: the middle stands 9 km over a straight line from shore to shore, and a wagon left alone rolls nowhere', { bulge: 106e3 ** 2 / (2 * 624e3) }),
  at('second', 'tors', 'the Loaves', 'range', 33, 160e3, 4800, 'hills of the first crust, too light to sink', 'pale green, rounded by ages of small blows, standing straight out of the flats'),
  at('further', 'trench', 'the Way Through', 'canyon', -11, 2.3e6, -7100, 'the crust split when the plain beside it rose; salt water ran in it on summer noons and still does', 'red walls in seven storeys, white salt along the floor, mist until mid-morning'),
  at('further', 'northcap', 'the Lid', 'cap', 84, 780e3, 1900, 'water ice with dust between, one sheet for each lean of the world', 'layers like a cut cake, blue where the wind has polished it'), at('further', 'southcap', 'the Other Lid', 'cap', -86, 520e3, 1400, 'the same, colder, with frozen air on it', 'smokes in spring'),
  at('elbow', 'brow', 'the Frown', 'cliff', -21, 310e3, 5200, 'the side that faces Further bulges where it was drawn out when it froze', 'a dark cliff, exactly where one would wish to land'),
  at('also', 'rift', 'the Reason to Go', 'canyon', 17, 890e3, -11e3, 'the sea under the crust froze, swelled by a tenth, and split its lid a fifth of the way round', '11 km deep and 24 wide, on a world 2870 km across. It was found by the third expedition; the first two had not looked'),
  at('goodness', 'eye', 'the Thumbprint', 'storm', -23, 14e6, 60e3, 'a storm between two winds that blow opposite ways, fed by the giant\'s own heat', 'olive rim and pale middle; it has been turning since before there was anyone to be impressed'),
  at('bath', 'islands', 'the Dry Bits', 'islands', 12, 410e3, 3100, 'volcanoes over the hottest rock; each lasts some hundred thousand years, then goes under', 'black sand, white steam, and Goodness filling thirteen degrees of a pale sky'), at('bath', 'kettle', 'the Kettle', 'volcano', -7, 58e3, 2700, 'tides squeeze the rock below twice in each round', 'boils on a timetable'),
  at('slip', 'scarps', 'the Shelves', 'cliff', 41, 540e3, 2600, 'ice over a deep sea, broken and tilted by tides', 'blue faces, white tops'),
  at('ouch', 'terraces', 'the Long Way Down', 'cliff', -9, 720e3, 9800, 'half of a crater that broke in two; nothing here wears rock away', 'ten kilometres straight down in Here\'s own pull, without Here\'s air'),
  at('lump', 'heap', 'the Heap', 'range', -31, 190e3, 16e3, 'two moons that touched slowly and stayed', 'a mountain sixteen kilometres high which is most of the other moon'),
  at('pip', 'needles', 'the Bristles', 'spires', 8, 60e3, 900, 'ice left between large grains, the grains stayed as caps', 'yellow needles as tall as towers, no two landing legs apart', { bucklesAt: Math.pow(8 * 3e9 * 400 / (2000 * .373), 1 / 3) }),
  at('enough', 'cracks', 'the Glaze', 'cracks', 5, 2.9e6, -600, 'the sea below froze and swelled', 'cream-white with ochre cracks, like a plate that has been in the family'),
  at('here', 'plume', 'the Site', 'field', -.6, 9e3, 0, 'chosen because the sea is to the east and nobody objected in time', 'a hall, a tower, a runway, and to the west a scrapyard four times the size of all three'),
  at('here', 'whitehorn', 'the Old Whitehorn', 'range', 38, 120e3, 6300, 'two plates meeting', 'has been hit eleven times'),
];
export const sights = (w: string) => SIGHTS.filter(s => s.world === w);
export const spot = (s: Sight) => ({ lat: rad(s.lat), lon: rad(s.lon) });
