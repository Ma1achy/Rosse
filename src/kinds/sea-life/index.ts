/**
 * What lives in the seas of other worlds: swimmers, shoals, jellies, stalks, reef builders, rafts, the small lights of the deep (src/alien-seas). Imagined. It has no place of its own until water can hold things
 * below its surface: then the sea of a world says which of these it is.
 */
import { laidKind, shapesOf } from '../../craft/laid/kind';
import { seaMaker, seaScene, type SeaPlace } from '../../alien-seas/seas';

export const seaLaid = (sea: SeaPlace) => shapesOf({ sea }, seaScene(sea));
export const seaLife = laidKind('sea-life', seaMaker, { under: ['body'], imagined: true, sceneMs: 60000, layers: [{ cellM: 6000, reachM: 1 }], *items() { /* none yet */ } });
