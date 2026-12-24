// Develops a saved linear picture again: node develop.ts in.f32 out.png width height exposure
import { readFileSync } from 'node:fs';
import { glare, tone } from './draw.ts';
import { writePng } from './png.ts';
const [, , src, out, w, h, ex] = process.argv, b = readFileSync(src!), W = +w!, H = +h!, rgb = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + W * H * 12)); writePng(out!, W, H, tone(glare(rgb, W, H), +ex!));
