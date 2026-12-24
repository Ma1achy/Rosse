/** The whole of picture codes off the main thread. One question at a time; pixels and files are handed over, not copied. */
import { markFile, readFile, type Answer, type MarkOptions, type Picture, type PictureRecord } from './index.ts';

export type Ask = { id: number } & ({ do: 'mark'; picture: Picture; record: PictureRecord | null; options?: MarkOptions } | { do: 'read'; file: ArrayBuffer; effort: 0 | 1 });
export type Reply = { id: number } & ({ progress: number } | { file: ArrayBuffer; ms: number } | { answer: Answer | null; ms: number } | { error: string });
const post = (r: Reply, move: Transferable[] = []) => (self as unknown as { postMessage(m: unknown, t: Transferable[]): void }).postMessage(r, move);

/** Kinds other than plain PNG: the browser's decoder, asked to leave colours unmultiplied. */
async function decode(file: Uint8Array): Promise<Picture | null> {
  try {
    const b = await createImageBitmap(new Blob([file as BlobPart]), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
    if (b.width * b.height > 1.2e8) { b.close(); return null; }
    const c = new OffscreenCanvas(b.width, b.height).getContext('2d', { willReadFrequently: true }); if (!c) return null;
    c.drawImage(b, 0, 0); const d = c.getImageData(0, 0, b.width, b.height); b.close();
    return { width: d.width, height: d.height, data: d.data };
  } catch { return null; }
}
self.onmessage = async (e: MessageEvent<Ask>) => {
  const q = e.data, t = performance.now();
  try {
    if (q.do === 'mark') { const f = await markFile(q.picture, q.record, q.options); post({ id: q.id, file: f.buffer as ArrayBuffer, ms: performance.now() - t }, [f.buffer as ArrayBuffer]); }
    else { const answer = await readFile(new Uint8Array(q.file), decode, { effort: q.effort, progress: progress => post({ id: q.id, progress }) }); post({ id: q.id, answer, ms: performance.now() - t }); }
  } catch (x) { post({ id: q.id, error: x instanceof Error ? x.message : 'It did not work' }); }
};
