// How long a text each way of sharing takes, and which form of a link fits it. Numbers and their sources:
// docs/objects/share-links.md. `counts` is what a link costs there whatever its length.
export interface Channel { id: string; name: string; text: number; counts?: number }
export const CHANNELS: readonly Channel[] = [
  { id: 'sms', name: 'Text message, one part', text: 160 }, { id: 'sms-long', name: 'Text message, up to ten parts', text: 1530 },
  { id: 'whatsapp', name: 'WhatsApp', text: 4096 }, { id: 'telegram', name: 'Telegram', text: 4096 }, { id: 'telegram-caption', name: 'Telegram, under a picture', text: 1024 },
  { id: 'discord', name: 'Discord', text: 2000 }, { id: 'x', name: 'X', text: 280, counts: 23 }, { id: 'bluesky', name: 'Bluesky', text: 300 },
  { id: 'mastodon', name: 'Mastodon', text: 500, counts: 23 }, { id: 'threads', name: 'Threads', text: 500 }, { id: 'instagram', name: 'Instagram caption (not clickable)', text: 2200 },
];
/** Browsers and servers all take 2000 characters; many take far more. */
export const SAFE_LINK = 2000;
export interface Fit { channel: Channel; exact: boolean; short: boolean }
/** Room is left for a few words beside the link. */
export const fits = (exact: number, short: number | null, words = 40): Fit[] => CHANNELS.map(channel => {
  const ok = (n: number) => n <= SAFE_LINK && (channel.counts ?? n) + Math.min(words, channel.text / 4) <= channel.text;
  return { channel, exact: ok(exact), short: short !== null && ok(short) };
});
