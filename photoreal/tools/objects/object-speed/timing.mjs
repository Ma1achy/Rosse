// node tools/objects/object-speed/timing.mjs  serves the timing page; open the address it prints in Chrome, Edge or Safari on the machine to be measured.
import { serve } from './check.mjs';
const s = await serve(+(process.argv[2] ?? 8123)); console.log(`Open http://localhost:${s.address().port}/timing.html and wait about a minute. Stop with Ctrl-C.`);
