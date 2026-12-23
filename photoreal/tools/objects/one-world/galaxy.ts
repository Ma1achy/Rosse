/**
 * The one galaxy of the journey, from its seed: the renderer's own procedural galaxy (generateProceduralSplats),
 * a Milky Way-like record without the Sun's special neighbourhood. Everything else in this folder asks this file.
 */
import { MILKY_WAY, MILKY_WAY_FREE, MILKY_WAY_STRUCTURE } from '../../../src/photometric/milky-way';
import { PRESETS } from '../../../src/photometric/generated/config';
import { generateProceduralSplats } from '../../../src/photometric/procedural';
import { evalLocalGalaxyDensity3D, generateBaseStars, regionStars } from '../../../src/photometric/subsystems/camera-starfield';
import { evalDiscWarpZ, type GalaxyStructureContext } from '../../../src/photometric/subsystems/galaxy-field';
import { clusterStarLum } from '../../../src/photometric/volume/hii-clusters';
import { resolvedStarLumOf } from '../../../src/photometric/scene/populations';
import { Word } from '../../../src/photometric/types';
import { f16BitsToF32 as unpackHalf } from '../../../src/photometric/procedural';
import type { ProceduralGalaxyParams } from '../../../src/photometric/types';

export type V3 = [number, number, number];
export interface BrightStar { at: V3; lum: number; age: number }
export interface Galaxy {
  seed: number; params: ProceduralGalaxyParams; ctx: GalaxyStructureContext;
  /** Parsecs per scene unit. */ pc: number;
  /** Diffuse stars' light, 1e6 Lsun(r), and light per unit volume per unit of `density`. */ smoothLum: number; lightPerDensity: number;
  /** The galaxy's brightest stars, one list for every observer. */ bright: BrightStar[];
}

export function galaxyParams(seed: number): ProceduralGalaxyParams {
  return { ...PRESETS.spiral, ...MILKY_WAY_STRUCTURE, ...MILKY_WAY_FREE, seed, solarNeighbourhood: false, localIsm: 0, localBubble: 0,
    // r-band light of 5e10 Msun of stars at M/L_r = 1.8 (PRIOR, disc of this colour).
    intrinsicLum1e6LsunR: MILKY_WAY.stellarMassMsun / 1.8 / 1e6 } as ProceduralGalaxyParams;
}

/** Star density in the renderer's own units (0 to 4.2) and the share of it that is star forming. */
export function density(g: Pick<Galaxy, 'ctx'>, p: V3) {
  const d = evalLocalGalaxyDensity3D(g.ctx, p[0], p[1], p[2]);
  return { total: d.totalDens, young: d.sfFrac };
}

/** Integral of the density over the galaxy, scene units cubed: cells in log radius, azimuth and height over the layer's own thickness. */
export function densityIntegral(ctx: GalaxyStructureContext, nR = 72, nPhi = 96, nZ = 28) {
  const thick = Math.max(ctx.params.thick * 0.68, 0.015); let sum = 0;
  for (let i = 0; i < nR; i++) {
    const r0 = 5.2 * (i / nR) ** 2, r1 = 5.2 * ((i + 1) / nR) ** 2, r = Math.sqrt((r0 * r0 + r1 * r1) / 2), area = Math.PI * (r1 * r1 - r0 * r0) / nPhi;
    for (let j = 0; j < nPhi; j++) {
      const a = 2 * Math.PI * (j + 0.5) / nPhi, x = r * Math.cos(a), y = r * Math.sin(a), z0 = evalDiscWarpZ(ctx, r, a);
      for (let k = 0; k < nZ; k++) {
        // heights spread evenly in 1 - exp(-z / thick) up to 1.6 units
        const z = (u: number) => -2 * thick * Math.log(1 - u * (1 - Math.exp(-1.6 / (2 * thick)))), h0 = z(k / nZ), h1 = z((k + 1) / nZ), h = z((k + 0.5) / nZ);
        for (const s of [-1, 1]) sum += area * (h1 - h0) * evalLocalGalaxyDensity3D(ctx, x, y, z0 + s * h).totalDens;
      }
    }
  }
  return sum;
}

const cache = new Map<number, Galaxy>();
export function galaxy(seed: number): Galaxy {
  const held = cache.get(seed); if (held) return held;
  const params = galaxyParams(seed), g = generateProceduralSplats(params), ctx = g.structureCtx;
  if (!ctx.gas || !ctx.hii) throw new Error('galaxy without gas');
  const pc = 1000 * ctx.gas.kpcPerUnit, resolved = resolvedStarLumOf(ctx.params, ctx);
  const base = generateBaseStars(ctx, resolved - clusterStarLum(ctx), params.nStellar, 1), bright: BrightStar[] = [];
  for (const part of [base, regionStars(ctx)]) {
    const F = part.buf, U = new Uint32Array(F.buffer, F.byteOffset, F.length);
    for (let i = 0; i < part.count; i++) {
      const o = 16 * i, a = F[o + Word.log_amp]!, lum = a < 30 ? Math.log1p(Math.exp(a)) : a;
      bright.push({ at: [F[o + Word.pos]!, F[o + Word.pos + 1]!, F[o + Word.pos + 2]!], lum, age: unpackHalf(U[o + Word.spec01]! & 0xffff) });
    }
  }
  const smoothLum = params.intrinsicLum1e6LsunR - resolved - ctx.gas.ionised.mappedStars;
  const out: Galaxy = { seed, params, ctx, pc, smoothLum, lightPerDensity: smoothLum / densityIntegral(ctx), bright };
  cache.set(seed, out); return out;
}
