import type { ProceduralGalaxyParams } from '../../types';

/** Strength of the departures. The Milky Way's disc is measured, so none there. */
export const unevenScale = (p: ProceduralGalaxyParams) => p.scaffoldOnly || (p.localBubble ?? 0) > 0 ? 0 : Math.max(0, Math.min(3, p.uneven ?? 0));
