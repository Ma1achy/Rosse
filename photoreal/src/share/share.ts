// Sending and receiving, for the page. The interface around it is drawn elsewhere: these are functions only.
import { CHANNELS, SAFE_LINK, fits, type Fit } from './channels';
import { fit } from './image-file';
import { FILE_HEAD, FILE_NAME, readFile, toFile } from './incoming';
import { exactHash, link, readText, shortHash, type Found, type Read } from './link';
import { LIMIT, TooLong, pack, withoutPlace, type PackOptions, type ShareRecord } from './record';
import type { ShortPlace } from './short';

// ---- sending ----
export interface Offer {
  /** Null when the edits do not fit a link: say `why` before sharing, and offer the file. */ exact: string | null;
  short: string | null;
  file: File;
  /** The exact link without the edits, when the whole one is too long. */ withoutEdits?: string;
  why?: string;
  fits: Fit[];
}
/** Everything that can be shared for a view. Call it before the share button is shown, so that the person knows what will go. */
export function offer(record: ShareRecord, short: ShortPlace | null, base: string, o: PackOptions & { leaveOutPlace?: boolean } = {}): Offer {
  const rec = o.leaveOutPlace ? withoutPlace(record) : record, long = (r: ShareRecord) => link(base, exactHash(r, o));
  const file = new File([toFile(pack(rec, { ...o, limit: LIMIT.file }))], FILE_NAME, { type: 'application/octet-stream' });
  const code = short && !o.leaveOutPlace ? link(base, shortHash(short)) : null;
  let exact: string | null = null, withoutEdits: string | undefined, why: string | undefined;
  try { exact = long(rec); } catch (e) { if (!(e instanceof TooLong)) throw e; }
  if (!exact || exact.length > SAFE_LINK) {
    why = `This view carries ${rec.edits?.length ?? 0} edits. ${exact ? `They make the link ${exact.length} characters long, which some apps cut.` : 'They do not fit in a link.'} The file holds all of them.`;
    try { withoutEdits = long({ ...rec, edits: undefined }); } catch (e) { if (!(e instanceof TooLong)) throw e; }
  }
  return { exact, short: code, file, withoutEdits, why, fits: fits(exact?.length ?? Infinity, code?.length ?? null) };
}
export type Sent = 'shared' | 'cancelled' | 'copied-both' | 'copied-link' | 'nothing';
/** The device's own share sheet, picture and link together; without one, both go to the clipboard. Call it from a click. */
export async function send(o: { text: string; picture?: Blob; title?: string }): Promise<Sent> {
  const files = o.picture ? [new File([o.picture], `rosse.${o.picture.type === 'image/jpeg' ? 'jpg' : 'png'}`, { type: o.picture.type })] : undefined;
  // The link goes in as text, not as url: next to a file several apps drop the url. Some drop the text too, which the print and the hidden mark make up for.
  for (const data of [files && { files, text: o.text }, { text: o.text, title: o.title }] as (ShareData | undefined)[]) {
    if (!data || !navigator.share || !navigator.canShare?.(data)) continue;
    if (!data.files && files) break;                                       // a sheet that takes no pictures: the clipboard keeps both together
    try { await navigator.share(data); return 'shared'; } catch (e) { if ((e as DOMException).name === 'AbortError') return 'cancelled'; }
  }
  const plain = new Blob([o.text], { type: 'text/plain' });
  try {
    if (o.picture && typeof ClipboardItem !== 'undefined') {
      const png = o.picture.type === 'image/png' ? o.picture : asPng(o.picture);
      await navigator.clipboard.write([new ClipboardItem({ 'text/plain': plain, 'image/png': png })]);
      return 'copied-both';
    }
  } catch { /* a browser that takes one kind at a time, or none */ }
  try { await navigator.clipboard.writeText(o.text); return 'copied-link'; } catch { return 'nothing'; }
}
async function asPng(b: Blob): Promise<Blob> {
  const i = await createImageBitmap(b), c = new OffscreenCanvas(i.width, i.height);
  c.getContext('2d')!.drawImage(i, 0, 0); i.close();
  return c.convertToBlob({ type: 'image/png' });
}

// ---- receiving ----
const PATIENCE = 20_000;
/** A file, a picture or a text. The picture is unpacked and read in a worker that is stopped after 20 seconds. */
export async function readBlob(b: Blob): Promise<Read> {
  const first = new Uint8Array(await b.slice(0, FILE_HEAD.length).arrayBuffer());
  if (FILE_HEAD.every((v, i) => first[i] === v)) return b.size > LIMIT.file + 16 ? { ok: false, why: 'too long' } : readFile(new Uint8Array(await b.arrayBuffer()));
  const ok = b.size > 0 ? fit(new Uint8Array(await b.slice(0, 1 << 20).arrayBuffer())) : { ok: false as const, why: 'an empty file' };
  if (!ok.ok) return ok;
  const worker = new Worker(new URL('./read-worker.ts', import.meta.url), { type: 'module' });
  try {
    return await new Promise<Read>(done => {
      const timer = setTimeout(() => done({ ok: false, why: 'reading took too long' }), PATIENCE);
      worker.onmessage = (e: MessageEvent<Read>) => { clearTimeout(timer); done(e.data); };
      worker.onerror = () => { clearTimeout(timer); done({ ok: false, why: 'the picture could not be read' }); };
      // The kind comes from the file's own head, never from its name.
      worker.postMessage(new Blob([b], { type: `image/${ok.head.kind}` }));
    });
  } finally { worker.terminate(); }
}
/** What a paste or a drop holds: a file first, then a link, then the address of a picture in another window. */
export async function readTransfer(d: DataTransfer): Promise<Read> {
  const files = [...d.files].slice(0, 4), texts = [d.getData('text/uri-list'), d.getData('text/plain')], html = d.getData('text/html').slice(0, 20_000_000);   // read now: the browser empties `d` after the event
  let last: Read = { ok: false, why: 'no place found' };
  for (const f of files) { last = await readBlob(f); if (last.ok) return last; }
  for (const t of texts) { if (!t) continue; const r = readText(t); if (r.ok) return r; if (r.why !== 'no place found') last = r; }
  if (files.length) return last;
  // Parsed as a dead document: nothing in it runs or loads.
  const src = new DOMParser().parseFromString(html, 'text/html').querySelector('img')?.getAttribute('src') ?? texts[0]?.split('\n')[0]?.trim();
  if (!src || !/^(https:\/\/|data:image\/(png|jpeg|webp|avif)[;,])/i.test(src)) return last;
  try {
    const r = await fetch(src, { credentials: 'omit', referrerPolicy: 'no-referrer', signal: AbortSignal.timeout(PATIENCE) });
    return await readBlob(await r.blob());
  } catch { return { ok: false, why: 'the other page does not hand over its picture: save it first, then drop the file' }; }
}
/** Listens for links opened, pasted and dropped while the page runs. Returns a function that stops it. */
export function listen(target: HTMLElement, tell: (r: Read) => void): () => void {
  const stop = new AbortController(), on = { signal: stop.signal };
  let turn = 0;
  const take = (r: Promise<Read>) => { const mine = ++turn; void r.catch((): Read => ({ ok: false, why: 'it could not be read' })).then(v => { if (mine === turn && !stop.signal.aborted) tell(v); }); };
  const typing = (e: Event) => e.target instanceof HTMLElement && (e.target.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName));
  document.addEventListener('paste', e => { if (typing(e) || !e.clipboardData) return; e.preventDefault(); take(readTransfer(e.clipboardData)); }, on);
  target.addEventListener('dragover', e => { e.preventDefault(); if (e.dataTransfer) e.dataTransfer.dropEffect = 'copy'; }, on);
  target.addEventListener('drop', e => { e.preventDefault(); if (e.dataTransfer) take(readTransfer(e.dataTransfer)); }, on);
  window.addEventListener('hashchange', () => { if (/^#[XNC]/.test(location.hash)) take(Promise.resolve(readText(location.hash))); }, on);
  return () => stop.abort();
}
export { CHANNELS, type Found };
