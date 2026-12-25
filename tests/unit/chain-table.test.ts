import { expect, it } from 'vitest';
/** Never joins: prints the counts of tools/systems/occurrence.ts and tools/objects/universe/satellites.ts into the log. */
it('counts a thousand systems and the satellites', async () => {
  process.argv = ['node', 'counts', '1000']; console.log('TABLE-BEGIN'); await import('../../tools/systems/occurrence');
  process.argv = ['node', 'counts', '300']; await import('../../tools/objects/universe/satellites'); console.log('TABLE-END'); expect(1).toBe(1);
}, 5400000);
