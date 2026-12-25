import { expect, it } from 'vitest';
import { measure } from './run';
it('measures bleached', async () => { expect(await measure([["tools/reef/shapes.ts", "bleached"]], ["src/reef/shapes.json", "src/reef/views.json"])).toBe(''); }, 80 * 60e3);
