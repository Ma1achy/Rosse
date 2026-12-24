/**
 * Pictures that know where they were taken (docs/objects/picture-codes.md).
 *   mark(picture, record)       a copy with the record hidden in its colours and its transparency
 *   read(picture)               the record, or null; never a wrong one
 *   markFile / readFile         the same for whole files, with the text field as a third carrier
 * Nothing leaves the machine. All of it may run in a worker (worker.ts).
 */
import { markAlpha, readAlpha } from './alpha.ts';
import { BadRecord } from './bits.ts';
import { markColours, tileSize } from './mark.ts';
import { decodePng, encodePng, type Picture } from './png.ts';
import { readHidden, type Found, type ReadOptions } from './read.ts';
import { fromLayers, hiddenLayers, packWhole, unpackWhole, type PictureRecord, type ReadRecord } from './record.ts';
import { attach, detach, textChunk } from './text.ts';
import { drawTile, spectrum } from './tile.ts';
import { codeWords } from './words.ts';

export type { Picture, PictureRecord, ReadRecord, Found, ReadOptions };
export interface MarkOptions {
  /** 1 is meant to be just out of sight; 0 leaves the colours as they are. */ strength?: number;
  /** Also mark the transparency (an opaque picture only). */ alpha?: boolean;
}
export interface Answer { record: ReadRecord; /** What it was read from. */ from: 'text' | 'transparency' | 'colours'; found?: Found }
const BIGGEST = 1.2e8;

/** `record` null: "leave the place out". The picture is returned as it is, with nothing in it. */
export function mark(p: Picture, record: PictureRecord | null, o: MarkOptions = {}): Picture {
  const out = { width: p.width, height: p.height, data: new Uint8ClampedArray(p.data) };
  if (!record) return out;
  const size = tileSize(p.width, p.height), tile = drawTile(spectrum(codeWords(hiddenLayers(record))), size), strength = o.strength ?? 1;
  if (strength > 0) markColours(out.data, p.width, p.height, tile, size, strength);
  if (o.alpha ?? true) markAlpha(out.data, p.width, p.height, tile, size, packWhole(record));
  return out;
}
export function read(p: Picture, o: ReadOptions = {}): Answer | null {
  if (!(p.width > 0 && p.height > 0 && p.width * p.height <= BIGGEST) || p.data.length < p.width * p.height * 4) return null;
  const whole = readAlpha(p.data, p.width, p.height), record = whole && unpackWhole(whole);
  if (record) return { record, from: 'transparency' };
  const found = readHidden(p.data, p.width, p.height, o);
  if (!found) return null;
  try { return { record: fromLayers(found), from: 'colours', found }; } catch (e) { if (e instanceof BadRecord) return null; throw e; }
}
/** A PNG with all three carriers. No canvas in between, which would round colours by their transparency. */
export async function markFile(p: Picture, record: PictureRecord | null, o: MarkOptions = {}): Promise<Uint8Array> {
  return encodePng(mark(p, record, o), record ? [textChunk(packWhole(record))] : []);
}
/** `decode` turns kinds this code does not know (JPEG, WebP, AVIF) into pixels: the browser's own decoder. */
export async function readFile(file: Uint8Array, decode: (file: Uint8Array) => Promise<Picture | null>, o: ReadOptions = {}): Promise<Answer | null> {
  for (const t of detach(file)) { const record = unpackWhole(t); if (record) return { record, from: 'text' }; }
  const p = await decodePng(file) ?? await decode(file);
  return p && read(p, o);
}
/** Text field for a file made elsewhere (JPEG, WebP, PNG). */
export const attachRecord = (file: Uint8Array, record: PictureRecord) => attach(file, packWhole(record));
export const readText = (file: Uint8Array): ReadRecord | null => { for (const t of detach(file)) { const r = unpackWhole(t); if (r) return r; } return null; };
