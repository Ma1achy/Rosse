import { expect, it } from 'vitest';
import { measure } from './run';
it('measures near', async () => { expect(await measure([["tools/fauna/sizes.ts", "NEAR"]], ["src/fauna/cast/sizes.ts"])).toBe(''); }, 80 * 60e3);
