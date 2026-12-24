// What the game's players publish about its worlds: sizes, pulls, orbits and days (game wiki and player tables; typed from memory (PRIOR), then checked two ways:
// Laythe, Pol, Jool, Dres and Duna's distances against web listings, the rest by sums that must agree, see tests). Numbers only. Nothing else is taken.
/** gravity m/s2, radius m, distance m, long, tilt deg, node deg, near point deg, day s, air Pa at the ground. */
export type Row = [g: number, R: number, a: number, e: number, inc: number, node: number, peri: number, day: number, air: number];
export const PUBLISHED: Record<string, Row> = {
  lamp: [17.1, 2.616e8, 0, 0, 0, 0, 0, 432000, 0],
  crisp: [2.70, 2.5e5, 5263138304, .2, 7, 70, 15, 1210000, 0],
  regret: [16.7, 7e5, 9832684544, .01, 2.1, 15, 0, 80500, 506625],
  crumb: [.049, 1.3e4, 3.15e7, .55, 12, 80, 10, 28255, 0],
  here: [9.81, 6e5, 13599840256, 0, 0, 0, 0, 21549.425, 101325],
  nearly: [1.63, 2e5, 1.2e7, 0, 0, 0, 0, 138984.38, 0],
  second: [.491, 6e4, 4.7e7, 0, 6, 78, 38, 40400, 0],
  further: [2.94, 3.2e5, 20726155264, .051, .06, 135.5, 0, 65517.859, 6755],
  elbow: [1.10, 1.3e5, 3.2e6, .03, .2, 0, 0, 65517.862, 0],
  also: [1.13, 1.38e5, 40839348203, .145, 5, 280, 90, 34800, 0],
  goodness: [7.85, 6e6, 68773560320, .05, 1.304, 52, 0, 36000, 1519875],
  bath: [7.85, 5e5, 2.7184e7, 0, 0, 0, 0, 52980.879, 60795],
  slip: [2.31, 3e5, 4.3152e7, 0, 0, 0, 0, 105962.09, 0],
  ouch: [7.85, 6e5, 6.85e7, 0, .025, 0, 0, 211926.36, 0],
  lump: [.589, 6.5e4, 1.285e8, .235, 15, 10, 25, 544507.43, 0],
  pip: [.373, 4.4e4, 1.7989e8, .171, 4.25, 2, 15, 901902.62, 0],
  enough: [1.69, 2.1e5, 90118820000, .26, 6.15, 50, 260, 19460, 0],
};
