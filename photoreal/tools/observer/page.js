// Helpers of the page scripts (live.mjs).
const session = window.__live, renderer = session.renderer;
const b64 = (u8) => { let s = ''; for (let i = 0; i < u8.length; i += 32768) s += String.fromCharCode(...u8.subarray(i, i + 32768)); return btoa(s); };
/** Draw until the picture holds, or `most` frames were drawn. Returns seconds per frame. */
const settle = async (most = 99) => {
  const ms = [];
  session.markDirty();
  for (let i = 0; i < most;) {
    const t = performance.now();
    const drew = session.frame(t);
    await renderer.waitForGpuIdle();
    await new Promise(r => setTimeout(r, 0));
    if (!drew) { if (!session.wantsFrame(performance.now())) break; await new Promise(r => setTimeout(r, 30)); continue; }
    ms.push(+((performance.now() - t) / 1000).toFixed(1)); i++;
    if (!session.isRefining && !session.dirty) break;
  }
  return ms;
};
/** The canvas as PNG: drawn and copied in one task, because a WebGPU canvas is empty afterwards. */
const png = async (name) => {
  const c = document.getElementById('galaxy-canvas');
  session.markDirty();
  session.continuousRender = true;
  while (!session.frame(performance.now())) await new Promise(r => setTimeout(r, 30));
  session.continuousRender = false;
  const o = new OffscreenCanvas(c.width, c.height);
  o.getContext('2d').drawImage(c, 0, 0);
  await window.__put(name, b64(new Uint8Array(await (await o.convertToBlob({ type: 'image/png' })).arrayBuffer())));
};
const ready = async () => { for (;;) { if (session.renderer.ready && globalThis.__dustFieldReady) return; await new Promise(r => setTimeout(r, 100)); } };
