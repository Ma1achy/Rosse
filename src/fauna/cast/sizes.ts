/** Of each animal of each cast: its room, m; the finest cut of its skin, m, that leaves it about a million triangles; triangles at that cut; mean colour. Made by tools/fauna/sizes.ts. */
export interface Size { lo: readonly [number, number, number]; hi: readonly [number, number, number]; px: number; triangles: number; mean: readonly [number, number, number]; kg: number; /** At its finest here. */ hairs?: number }
export const SIZES: Readonly<Record<string, Size>> = {"run a":{"lo":[-0.6879,-0.1284,-0.0762],"hi":[0.2157,0.15,0.3257],"px":0.001456,"triangles":650413,"mean":[0.0309,0.0257,0.0224],"kg":0.5},
  "walk rex":{"lo":[-7.4027,-1.0004,-0.2985],"hi":[4.6929,1.0283,4.6045],"px":0.01225,"triangles":667852,"mean":[0.1403,0.0966,0.0365],"kg":7753.7},
  "nest mother":{"lo":[-6.0026,-0.8039,-0.2425],"hi":[3.9715,0.8527,3.3688],"px":0.012391,"triangles":772704,"mean":[0.1653,0.1125,0.0443],"kg":4647.7}};
/** Cameras of the casts that aim at one of their animals: from and to. */
export const VIEWS: Readonly<Record<string, readonly [readonly number[], readonly number[]]>> = {"run":[[0.3519,-1.25,0.2923],[0.0019,0,0.1723]],"walk":[[3.2599,-15,1.6578],[0.2599,0,2.5578]]};
