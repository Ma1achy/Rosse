/** Every kind there is, one line each. The engine reads this list and names none of them. */
import type { AnyKind } from '../engine/kind';
import { alienAnimal } from './alien-animal/index';
import { beechWood } from './beech-wood/index';
import { farWood } from './far-wood/index';
import { alienThings } from './alien-things/index';
import { fern } from './fern/index';
import { floatingIsle } from './floating-isle/index';
import { fungi } from './fungi/index';
import { groundPieces } from './ground-pieces/index';
import { herb } from './herb/index';
import { laidBuilding } from './laid-building/index';
import { looseStones } from './loose-stones/index';
import { placeThings } from './place-things/index';
import { rockRoof } from './rock-roof/index';
import { rockWall } from './rock-wall/index';
import { spaceShip } from './space-ship/index';
import { spaceStation } from './space-station/index';
import { tree } from './tree/index';
import { template } from './template/index';

export const KINDS: readonly AnyKind[] = [template, looseStones, groundPieces, laidBuilding, tree, farWood, fern, spaceStation, spaceShip, herb, rockWall, beechWood, floatingIsle, alienThings, alienAnimal, rockRoof, placeThings, fungi];
