// node tools/objects/object-speed/timing.mjs [port]  serves the timing page; open the address it prints in Chrome, Edge or Safari on the machine to be measured.
// Any plain server of the folder `photoreal` does as well, for example: python3 -m http.server 8123, then /tools/objects/object-speed/timing.html
import { serve } from './check.mjs';
const s = await serve(+(process.argv[2] ?? 8123)), a = `http://localhost:${s.address().port}/tools/objects/object-speed/timing.html`;
console.log(`Open ${a} and wait about three minutes for the times,\nthen ${a}?mode=fps for frames a second. Stop with Ctrl-C.`);
