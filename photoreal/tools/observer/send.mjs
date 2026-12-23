// node send.mjs script.js '<json args>'   or   node send.mjs stop
import { readFileSync } from 'node:fs';
import { request } from 'node:http';
const [file, args] = process.argv.slice(2), stop = file === 'stop';
const q = request({ host: '127.0.0.1', port: +(process.env.LIVE_PORT ?? 9341), path: stop ? '/stop' : '/', method: 'POST' },
  r => r.on('data', x => process.stdout.write(x)));
q.setTimeout(0);
q.end(stop ? '' : JSON.stringify({ src: readFileSync(file, 'utf8'), args: args ? JSON.parse(args) : {} }));
