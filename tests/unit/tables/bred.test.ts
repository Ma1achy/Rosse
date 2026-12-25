import { expect, it } from 'vitest';
import { measure } from './run';
it('measures bred', async () => { expect(await measure([["tools/fauna/groups.ts"], ["tools/fauna/bred.ts", "spots"], ["tools/fauna/bred.ts", "vesper", "sel", "lyre"]], ["src/fauna/cast/bred.ts", "src/fauna/cast/groups.ts"])).toBe(''); }, 80 * 60e3);
