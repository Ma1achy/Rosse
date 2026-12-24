// Bit packing, checksums and the letters-and-digits text form. Everything read here is untrusted:
// every read is bounded and a wrong value throws Damaged, which the callers turn into a refusal.
export class Damaged extends Error {}
export const need = (ok: boolean, why: string): void => { if (!ok) throw new Damaged(why); };

export class BitWriter {
  private out: number[] = [];
  private n = 0;
  get bits() { return this.n; }
  /** Unsigned whole number below 2^width, highest bit first; width to 64. */
  uint(v: number | bigint, width: number): this {
    const x = BigInt(v);
    if (width < 0 || width > 64 || x < 0n || x >> BigInt(width)) throw new RangeError(`${v} does not fit ${width} bits`);
    for (let i = width - 1; i >= 0; i--) this.bit(Number((x >> BigInt(i)) & 1n));
    return this;
  }
  bit(b: number | boolean): this {
    if (!(this.n & 7)) this.out.push(0);
    if (b) this.out[this.n >> 3]! |= 128 >> (this.n & 7);
    this.n++;
    return this;
  }
  /** Two's complement. */
  int(v: number | bigint, width: number): this {
    const x = BigInt(v), half = 1n << BigInt(width - 1);
    if (x < -half || x >= half) throw new RangeError(`${v} does not fit ${width} bits with sign`);
    return this.uint(x < 0n ? x + 2n * half : x, width);
  }
  /** Groups of `group` bits, lowest first, each with a bit that says another follows. */
  vary(v: number | bigint, group = 4): this {
    let x = BigInt(v);
    if (x < 0n || x >> 64n) throw new RangeError(`${v} is out of range`);
    const g = BigInt(group);
    do { const part = x & ((1n << g) - 1n); x >>= g; this.bit(x > 0n).uint(part, group); } while (x > 0n);
    return this;
  }
  f32(v: number): this { return this.uint(new Uint32Array(Float32Array.of(v).buffer)[0]!, 32); }
  f64(v: number): this { return this.uint(new BigUint64Array(Float64Array.of(v).buffer)[0]!, 64); }
  bytes(): Uint8Array { return Uint8Array.from(this.out); }
}

export class BitReader {
  private n = 0;
  constructor(private readonly from: Uint8Array, private readonly end = from.length * 8) {}
  get left() { return this.end - this.n; }
  bit(): number {
    need(this.n < this.end, 'cut short');
    const b = (this.from[this.n >> 3]! >> (7 - (this.n & 7))) & 1;
    this.n++;
    return b;
  }
  big(width: number): bigint { let x = 0n; for (let i = 0; i < width; i++) x = (x << 1n) | BigInt(this.bit()); return x; }
  uint(width: number): number { return Number(this.big(width)); }
  int(width: number): number { const x = this.uint(width); return x >= 2 ** (width - 1) ? x - 2 ** width : x; }
  varyBig(group = 4): bigint {
    let x = 0n, shift = 0n;
    for (;;) {
      const more = this.bit(), part = this.big(group);
      x |= part << shift;
      need(!(x >> 64n), 'number too large');
      need(more === 1 || part > 0n || shift === 0n, 'number not in its shortest form');
      if (!more) return x;
      shift += BigInt(group);
    }
  }
  vary(group = 4, max = Number.MAX_SAFE_INTEGER): number {
    const x = this.varyBig(group);
    need(x <= BigInt(max), 'number too large');
    return Number(x);
  }
  f32(): number { const v = new Float32Array(Uint32Array.of(this.uint(32)).buffer)[0]!; need(Number.isFinite(v), 'not a number'); return v; }
  f64(): number { const v = new Float64Array(BigUint64Array.of(this.big(64)).buffer)[0]!; need(Number.isFinite(v), 'not a number'); return v; }
  /** What is left must be the zeros that fill the last byte. */
  finish(): void { need(this.left < 8, 'more data than expected'); while (this.left) need(!this.bit(), 'more data than expected'); }
}

const CRC = Uint32Array.from({ length: 256 }, (_, i) => { let c = i; for (let k = 0; k < 8; k++) c = c & 1 ? (c >>> 1) ^ 0x82f63b78 : c >>> 1; return c; });
/** CRC-32C (Castagnoli). Finds every burst of up to 32 bits. */
export function crc32c(b: Uint8Array, end = b.length): number {
  let c = 0xffffffff;
  for (let i = 0; i < end; i++) c = CRC[(c ^ b[i]!) & 255]! ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}

// Letters and digits only: nothing a messenger takes for bold, italics, a word break or the end of a link.
const LETTERS = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz';
const BLOCK = 32;                    // bytes; 62^43 > 2^256, so 43 letters a block, as many as base 64 needs
const width = (bytes: number, base: number) => Math.ceil(bytes * 8 / Math.log2(base) - 1e-9);

function toBase(b: Uint8Array, base: number): string {
  let s = '';
  for (let at = 0; at < b.length; at += BLOCK) {
    const part = b.subarray(at, at + BLOCK);
    let x = 0n, t = '';
    for (const v of part) x = (x << 8n) | BigInt(v);
    for (let i = width(part.length, base); i > 0; i--) { t = LETTERS[Number(x % BigInt(base))]! + t; x /= BigInt(base); }
    s += t;
  }
  return s;
}
function fromBase(s: string, base: number): Uint8Array {
  const full = width(BLOCK, base), out: number[] = [];
  for (let at = 0; at < s.length; at += full) {
    const t = s.slice(at, at + full);
    let n = 0;
    while (width(n, base) < t.length) n++;
    need(width(n, base) === t.length, 'wrong length');
    let x = 0n;
    for (const c of t) { const v = LETTERS.indexOf(c); need(v >= 0 && v < base, 'wrong letter'); x = x * BigInt(base) + BigInt(v); }
    need(!(x >> BigInt(8 * n)), 'letters out of range');
    for (let i = n - 1; i >= 0; i--) out.push(Number((x >> BigInt(8 * i)) & 255n));
  }
  return Uint8Array.from(out);
}
export const to62 = (b: Uint8Array) => toBase(b, 62);
export const from62 = (s: string) => fromBase(s, 62);
/** Digits only, for a QR code, whose digit mode wastes 0.3 %. */
export const to10 = (b: Uint8Array) => toBase(b, 10);
export const from10 = (s: string) => fromBase(s, 10);
export const pair62 = (n: number) => LETTERS[Math.floor(n / 62)]! + LETTERS[n % 62]!;
export const unpair62 = (s: string) => LETTERS.indexOf(s[0]!) * 62 + LETTERS.indexOf(s[1]!);
