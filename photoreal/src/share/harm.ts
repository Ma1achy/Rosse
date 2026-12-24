// The harm profiles inside a browser, for the test page: the browser's own scaler and encoders, so the numbers
// differ a little from tools/share/harm.py, which is the one the tables come from.
import services from '../../data/share/services.json';
interface Step { longest?: number; shortest?: number; area?: number; format: string; quality?: number; bytes?: number }
export interface Profile { id: string; name: string; steps: Step[]; note?: string; evidence: { size: string; quality: string } }
export const PROFILES = services.profiles as Profile[];

export async function harm(picture: Blob, p: Profile): Promise<Blob> {
  let now = picture;
  for (const s of p.steps) {
    const i = await createImageBitmap(now), k = Math.min(1, s.longest ? s.longest / Math.max(i.width, i.height) : s.shortest ? s.shortest / Math.min(i.width, i.height) : s.area ? Math.sqrt(s.area / (i.width * i.height)) : 1);
    const c = new OffscreenCanvas(Math.round(i.width * k), Math.round(i.height * k)), x = c.getContext('2d')!;
    x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.imageSmoothingQuality = 'high'; x.drawImage(i, 0, 0, c.width, c.height); i.close();
    for (let q = s.quality ?? 100; ; q -= 5) { now = await c.convertToBlob({ type: `image/${s.format}`, quality: q / 100 }); if (!s.bytes || now.size <= s.bytes || q <= 25) break; }
  }
  return now;
}
