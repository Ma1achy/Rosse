import { expect, it } from 'vitest';
import { measure } from './run';
it('measures reptiles', async () => { expect(await measure([["tools/fauna/reptiles.ts", "chameleon", "lizard", "frog", "snake", "tripod-newt", "glass-sail", "streamer", "cistern", "tortoise", "turtle", "crocodile", "diplodocus"]], ["src/fauna/reptiles/sizes.json"])).toBe(''); }, 80 * 60e3);
