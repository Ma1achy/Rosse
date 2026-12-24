/// <reference lib="webworker" />
import { readPicture } from './incoming';
import type { Read } from './link';

self.onmessage = async (e: MessageEvent<Blob>) => {
  let out: Read = { ok: false, why: 'no place found in the picture' };
  try {
    const i = await createImageBitmap(e.data, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), w = i.width, h = i.height, c = new OffscreenCanvas(w, h).getContext('2d', { willReadFrequently: true })!;
    c.drawImage(i, 0, 0); i.close();
    const found = readPicture({ w, h, data: c.getImageData(0, 0, w, h).data });
    if (found) out = { ok: true, found };
  } catch { out = { ok: false, why: 'the picture could not be unpacked' }; }
  self.postMessage(out);
};
