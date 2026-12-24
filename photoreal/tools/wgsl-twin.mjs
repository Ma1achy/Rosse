/**
 * WGSL functions as JavaScript with the same 32-bit arithmetic, so that the processor works out what the graphics card does from one text.
 * For a small part of the language: f32, i32, u32, bool, their vectors, structs, arrays, loops and branches; storage arrays of numbers.
 * Entry points are left out. The result is a module: bind({ name: typed array or object }) and the functions. What it does not know is an error.
 */
import { WgslParser } from 'wgsl_reflect/wgsl_reflect.module.js';

const short = { f: 'f32', i: 'i32', u: 'u32' };
const vec = (of, n) => ({ kind: 'vec', of, n }), scalar = (name) => ({ kind: 'scalar', name });
const F = scalar('f32'), I = scalar('i32'), U = scalar('u32'), B = scalar('bool'), WHOLE = scalar('x32');
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const HELP = `const f = Math.fround, bits = new DataView(new ArrayBuffer(4));
const toI = x => x !== x ? 0 : Math.min(2147483647, Math.max(-2147483648, Math.trunc(x))) | 0, toU = x => x !== x ? 0 : Math.min(4294967295, Math.max(0, Math.trunc(x))) >>> 0;
const even = x => { const r = Math.round(x); return r - x === 0.5 && r % 2 ? r - 1 : r; };
const each = (a, b, g) => { const n = (a.length ?? b.length), o = new Array(n); for (let i = 0; i < n; i++) o[i] = g(a.length === undefined ? a : a[i], b.length === undefined ? b : b[i]); return o; };
const all1 = (a, g) => a.map(g), dot = (a, b) => { let s = 0; for (let i = 0; i < a.length; i++) s = f(s + f(a[i] * b[i])); return s; };
const mix = (a, b, t) => f(f(a * f(1 - t)) + f(b * t)), clamp = (x, a, b) => Math.min(Math.max(x, a), b), smoothstep = (a, b, x) => { const t = clamp(f(f(x - a) / f(b - a)), 0, 1); return f(f(t * t) * f(3 - f(2 * t))); };
const copy = v => Array.isArray(v) ? v.map(copy) : v && typeof v === 'object' && !ArrayBuffer.isView(v) ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, copy(x)])) : v;`;

/** `count`: every function also counts its calls, in the returned `calls`. */
export function twin(code, wanted, count = false) {
  const ast = new WgslParser().parse(code), structs = new Map(), globals = new Map(), functions = new Map(), out = [HELP, 'const calls = {};'];
  const typeOf = (t) => {
    if (!t) return null;
    if (['f32', 'i32', 'u32', 'bool'].includes(t.name)) return scalar(t.name);
    const v = /^vec([234])([fiu])?$/.exec(t.name);
    if (v) return vec(scalar(v[2] ? short[v[2]] : t.format.name), +v[1]);
    if (t.name === 'atomic') return { kind: 'atomic', of: typeOf(t.format) };
    if (t.name === 'array') return { kind: 'array', of: typeOf(t.format), n: +t.count || 0 };
    if (structs.has(t.name)) return { kind: 'struct', name: t.name };
    throw Error(`type ${t.name}`);
  };
  const zero = (t) => t.kind === 'scalar' ? t.name === 'bool' ? 'false' : '0' : t.kind === 'struct' ? `{ ${structs.get(t.name).map(m => `${m.name}: ${zero(m.type)}`).join(', ')} }` : `Array.from({ length: ${t.n} }, () => ${zero(t.kind === 'vec' ? t.of : t.of)})`;
  const cast = (e, to) => {
    if (e.type.kind !== 'scalar') return e.code;
    const from = e.type.name, x = e.code;
    if (from === to.name) return x;
    if (to.name === 'f32') return from === 'bool' ? `(${x} ? 1 : 0)` : `f(${x})`;
    if (to.name === 'bool') return `(${x} !== 0)`;
    if (from === 'bool') return `(${x} ? 1 : 0)`;
    if (from === 'f32') return `${to.name === 'i32' ? 'toI' : 'toU'}(${x})`;
    return to.name === 'i32' ? `(${x} | 0)` : `(${x} >>> 0)`;
  };
  /** A whole number without a kind takes the other's. */
  const settle = (e, t) => e.type === WHOLE || same(e.type, WHOLE) ? { code: t.name === 'f32' ? `f(${e.code})` : e.code, type: t } : e;
  const op2 = (op, t, a, b) => {
    const n = t.name;
    if (n === 'f32') return op === '%' ? `f(${a} % ${b})` : `f(${a} ${op} ${b})`;
    if (n === 'bool') return `(${a} ${op} ${b})`;
    const end = n === 'u32' ? '>>> 0' : '| 0';
    if (op === '*') return `(Math.imul(${a}, ${b}) ${end})`;
    if (op === '>>') return n === 'u32' ? `(${a} >>> ${b})` : `(${a} >> ${b})`;
    return `((${a} ${op} ${b}) ${end})`;
  };
  const FLOAT1 = { floor: 'Math.floor', ceil: 'Math.ceil', sqrt: 'Math.sqrt', exp: 'Math.exp', exp2: '2 **', log: 'Math.log', log2: 'Math.log2', sin: 'Math.sin', cos: 'Math.cos', acos: 'Math.acos', asin: 'Math.asin', atan: 'Math.atan', tanh: 'Math.tanh', round: 'even', trunc: 'Math.trunc' };

  const translate = (fn) => {
    const scopes = [new Map(fn.args.map(a => [a.name, typeOf(a.type)]))], result = typeOf(fn.returnType);
    const find = (name) => { for (let k = scopes.length - 1; k >= 0; k--) if (scopes[k].has(name)) return scopes[k].get(name); if (globals.has(name)) return globals.get(name); throw Error(`${fn.name}: no ${name}`); };
    /** Names of the function's own end in _, apart from the helpers'. */
    const own = (name) => scopes.some(s => s.has(name)) ? `${name}_` : name;
    /** Members, parts of vectors and places in arrays after a name or a call. */
    const after = (e, post) => {
      for (let p = post; p; p = p.postfix) {
        if (p.astNodeType === 'stringExpr') {
          if (e.type.kind === 'struct') { const m = structs.get(e.type.name).find(x => x.name === p.value); if (!m) throw Error(`${fn.name}: ${e.type.name}.${p.value}`); e = { code: `${e.code}.${p.value}`, type: m.type }; }
          else if (e.type.kind === 'vec') {
            const at = [...p.value].map(c => 'xyzw'.indexOf(c) >= 0 ? 'xyzw'.indexOf(c) : 'rgba'.indexOf(c));
            e = at.length === 1 ? { code: `${e.code}[${at[0]}]`, type: e.type.of } : { code: `(v => [${at.map(k => `v[${k}]`).join(', ')}])(${e.code})`, type: vec(e.type.of, at.length) };
          } else throw Error(`${fn.name}: .${p.value} of ${JSON.stringify(e.type)}`);
        } else { const k = expr(p.index); e = { code: `${e.code}[${k.code}]`, type: e.type.of }; }
      }
      return e;
    };
    const call = (name, args) => {
      const a = args.map(expr), t = a[0]?.type, isVec = t?.kind === 'vec';
      if (functions.has(name)) { const g = functions.get(name); return { code: `${name}(${a.map((x, k) => { const to = typeOf(g.args[k].type), y = settle(x, to); if (!same(y.type, to)) throw Error(`${fn.name}: argument ${k} of ${name}`); return y.code; }).join(', ')})`, type: typeOf(g.returnType) }; }
      const float = (x) => settle(x, F).code;
      if (FLOAT1[name]) return isVec ? { code: `all1(${a[0].code}, x => f(${FLOAT1[name]}(x)))`, type: t } : { code: `f(${FLOAT1[name]}(${float(a[0])}))`, type: F };
      if (name === 'inverseSqrt') return { code: `f(1 / Math.sqrt(${float(a[0])}))`, type: F };
      if (name === 'fract') return isVec ? { code: `all1(${a[0].code}, x => f(x - Math.floor(x)))`, type: t } : { code: `(x => f(x - Math.floor(x)))(${float(a[0])})`, type: F };
      if (name === 'pow') return { code: `f(${float(a[0])} ** ${float(a[1])})`, type: F };
      if (name === 'abs') return isVec ? { code: `all1(${a[0].code}, Math.abs)`, type: t } : { code: `Math.abs(${a[0].code})`, type: t };
      if (name === 'sign') return { code: `Math.sign(${a[0].code})`, type: t };
      if (['min', 'max'].includes(name)) { const k = a.find(x => !same(x.type, WHOLE))?.type ?? I; return isVec ? { code: `each(${a[0].code}, ${a[1].code}, Math.${name})`, type: t } : { code: `Math.${name}(${settle(a[0], k).code}, ${settle(a[1], k).code})`, type: k }; }
      if (name === 'clamp') return isVec ? { code: `each(each(${a[0].code}, ${a[1].code}, Math.max), ${a[2].code}, Math.min)`, type: t } : { code: `clamp(${a.map(x => settle(x, t).code).join(', ')})`, type: t };
      if (name === 'mix') { if (isVec) return { code: `((a, b, t) => a.map((x, i) => mix(x, b[i], t.length === undefined ? t : t[i])))(${a.map(x => x.code).join(', ')})`, type: t }; return { code: `mix(${a.map(float).join(', ')})`, type: F }; }
      if (name === 'smoothstep') return { code: `smoothstep(${a.map(float).join(', ')})`, type: F };
      if (name === 'dot') { if (!same(t.of, F)) throw Error('dot of whole numbers'); return { code: `dot(${a[0].code}, ${a[1].code})`, type: F }; }
      if (name === 'length') return { code: isVec ? `(v => f(Math.sqrt(dot(v, v))))(${a[0].code})` : `Math.abs(${a[0].code})`, type: F };
      if (name === 'normalize') return { code: `(v => { const l = f(Math.sqrt(dot(v, v))); return v.map(x => f(x / l)); })(${a[0].code})`, type: t };
      if (name === 'cross') return { code: `((a, b) => [f(f(a[1] * b[2]) - f(a[2] * b[1])), f(f(a[2] * b[0]) - f(a[0] * b[2])), f(f(a[0] * b[1]) - f(a[1] * b[0]))])(${a[0].code}, ${a[1].code})`, type: t };
      if (name === 'select') { const k = a.slice(0, 2).find(x => !same(x.type, WHOLE))?.type ?? I; return { code: `(${a[2].code} ? ${settle(a[1], k).code} : ${settle(a[0], k).code})`, type: k }; }
      // Atomics lie in arrays: one after another here, which is one of the orders the card may take.
      if (name === 'atomicAdd') return { code: `((${a[0].code} += ${a[1].code}) - ${a[1].code})`, type: t.of };
      if (name === 'atomicLoad') return { code: a[0].code, type: t.of };
      throw Error(`${fn.name}: ${name}() is not known`);
    };
    const expr = (e) => {
      const T = e.astNodeType;
      if (T === 'literalExpr') {
        const n = e.type.name, v = e.value.data?.[0];
        if (!['f32', 'i32', 'u32', 'x32', 'bool'].includes(n)) throw Error(`${fn.name}: literal ${n}`);
        return { code: n === 'bool' ? String(!!v) : n === 'f32' ? `f(${v})` : String(v), type: n === 'x32' ? WHOLE : scalar(n) };
      }
      if (T === 'varExpr' || T === 'constExpr') { const v = after({ code: own(e.name), type: find(e.name) }, e.postfix); return v; }
      if (T === 'callExpr') return after(call(e.name, e.args), e.postfix);
      if (T === 'bitcastExpr') {
        const x = expr(e.value), to = typeOf(e.type), key = { f32: 'Float32', i32: 'Int32', u32: 'Uint32' }, one = (from, too) => `(x => { bits.set${key[from.name]}(0, x); return bits.get${key[too.name]}(0); })`;
        return after(to.kind === 'vec' ? { code: `${x.code}.map(${one(x.type.of, to.of)})`, type: to } : { code: `${one(x.type, to)}(${x.code})`, type: to }, e.postfix);
      }
      if (T === 'typecastExpr' || T === 'createExpr') {
        const to = typeOf(e.type), a = (e.args ?? []).map(expr);
        let r;
        if (to.kind === 'scalar') r = a.length ? cast(a[0], to) : zero(to);
        else if (to.kind === 'vec') {
          if (!a.length) r = zero(to);
          else if (a.length === 1 && a[0].type.kind === 'scalar') r = `new Array(${to.n}).fill(${cast(settle(a[0], to.of), to.of)})`;
          else r = `[${a.map(x => x.type.kind === 'vec' ? same(x.type.of, to.of) ? `...${x.code}` : `...${x.code}.map(q => ${cast({ code: 'q', type: x.type.of }, to.of)})` : cast(settle(x, to.of), to.of)).join(', ')}]`;
        } else if (to.kind === 'struct') r = a.length ? `{ ${structs.get(to.name).map((m, k) => `${m.name}: ${settle(a[k], m.type).code}`).join(', ')} }` : zero(to);
        else r = a.length ? `[${a.map(x => settle(x, to.of).code).join(', ')}]` : zero(to);
        return after({ code: r, type: to }, e.postfix);
      }
      if (T === 'unaryOp') {
        const x = expr(e.right);
        if (e.operator === '&') return x;
        if (e.operator === '!') return { code: `!${x.code}`, type: B };
        if (e.operator === '-') return { code: x.type.kind === 'vec' ? `all1(${x.code}, x => -x)` : `(-${x.code})`, type: x.type };
        if (e.operator === '~') return { code: x.type.name === 'u32' ? `(~${x.code} >>> 0)` : `(~${x.code})`, type: x.type };
      }
      if (T === 'binaryOp') {
        let a = expr(e.left), b = expr(e.right);
        const o = e.operator;
        if (o === '&&' || o === '||') return { code: `(${a.code} ${o} ${b.code})`, type: B };
        if (a.type.kind === 'scalar' && b.type.kind === 'scalar') { a = settle(a, o === '<<' || o === '>>' || same(b.type, WHOLE) ? I : b.type); b = settle(b, o === '<<' || o === '>>' ? U : a.type); }
        if (['<', '>', '<=', '>=', '==', '!='].includes(o)) { if (a.type.kind === 'vec') throw Error(`${fn.name}: vectors compared`); if (!same(a.type, b.type)) throw Error(`${fn.name}: ${a.type.name} ${o} ${b.type.name}`); return { code: `(${a.code} ${o === '==' ? '===' : o === '!=' ? '!==' : o} ${b.code})`, type: B }; }
        if (a.type.kind === 'vec' || b.type.kind === 'vec') { const t = a.type.kind === 'vec' ? a.type : b.type, A = settle(a, t.of), C = settle(b, t.of); return { code: `each(${A.code}, ${C.code}, (p, q) => ${op2(o, t.of, 'p', 'q')})`, type: t }; }
        if (o !== '<<' && o !== '>>' && !same(a.type, b.type)) throw Error(`${fn.name}: ${a.type.name} ${o} ${b.type.name}`);
        return { code: op2(o, a.type, a.code, b.code), type: a.type };
      }
      throw Error(`${fn.name}: ${T}`);
    };
    const held = (e) => e.type.kind === 'scalar' ? e.code : `copy(${e.code})`;
    const place = (v) => after({ code: own(v.name), type: find(v.name) }, v.postfix);
    const body = (list) => { scopes.push(new Map()); const text = list.map(stmt).join('\n'); scopes.pop(); return `{\n${text}\n}`; };
    const stmt = (s) => {
      const T = s.astNodeType;
      if (T === 'let' || T === 'var' || T === 'const') {
        const t = typeOf(s.type), v = s.value ? expr(s.value) : null, to = t ?? (same(v.type, WHOLE) ? I : v.type);
        scopes.at(-1).set(s.name, to);
        return `${T === 'var' ? 'let' : 'const'} ${s.name}_ = ${v ? held(settle(v, to)) : zero(to)};`;
      }
      if (T === 'assign') {
        const p = place(s.variable), v = expr(s.value);
        if (s.operator === '=') return `${p.code} = ${held(p.type.kind === 'scalar' ? settle(v, p.type) : v)};`;
        const o = s.operator.slice(0, -1);
        if (p.type.kind === 'vec') return `${p.code} = each(${p.code}, ${settle(v, p.type.of).code}, (p, q) => ${op2(o, p.type.of, 'p', 'q')});`;
        return `${p.code} = ${op2(o, p.type, p.code, settle(v, o === '<<' || o === '>>' ? U : p.type).code)};`;
      }
      if (T === 'increment') { const p = place(s.variable); return `${p.code} = ${op2(s.operator[0], p.type, p.code, '1')};`; }
      if (T === 'if') return `if (${expr(s.condition).code}) ${body(s.body)}${(s.elseif ?? []).map(x => ` else if (${expr(x.condition).code}) ${body(x.body)}`).join('')}${s.else ? ` else ${body(s.else)}` : ''}`;
      if (T === 'for') { scopes.push(new Map()); const a = s.init ? stmt(s.init) : ';', c = s.condition ? expr(s.condition).code : '', n = s.increment ? stmt(s.increment).replace(/;$/, '') : '', b = body(s.body); scopes.pop(); return `for (${a} ${c}; ${n}) ${b}`; }
      if (T === 'loop') return `for (;;) ${body(s.body)}`;
      if (T === 'while') return `while (${expr(s.condition).code}) ${body(s.body)}`;
      if (T === 'break') return 'break;';
      if (T === 'continue') return 'continue;';
      if (T === 'return') return s.value && (s.value.astNodeType !== 'createExpr' || s.value.type) ? `return ${settle(expr(s.value), result).code};` : 'return;';
      if (T === 'call') return `${call(s.name, s.args).code};`;
      throw Error(`${fn.name}: ${T}`);
    };
    const args = fn.args.map(a => `${a.name}_`);
    return `function ${fn.name}(${args.join(', ')}) ${body(fn.body)}`.replace('{', count ? `{ calls.${fn.name} = (calls.${fn.name} ?? 0) + 1;` : '{');
  };

  for (const n of ast) if (n.astNodeType === 'struct') structs.set(n.name, n.members.map(m => ({ name: m.name, type: typeOf(m.type) })));
  for (const n of ast) if (n.astNodeType === 'function') functions.set(n.name, n);
  const bound = [];
  for (const n of ast) {
    if (n.astNodeType === 'const') {
      const t = typeOf(n.type), v = n.value?.value, name = t ?? scalar(n.value.type.name === 'x32' ? 'i32' : n.value.type.name);
      globals.set(n.name, name);
      if (name.kind === 'array') { const { buffer, offset } = v, View = { f32: Float32Array, i32: Int32Array, u32: Uint32Array }[name.of.name]; out.push(`const ${n.name} = [${[...new View(buffer.buffer ?? buffer, offset ?? 0, name.n)].join(', ')}];`); }
      else out.push(`const ${n.name} = ${v.data[0]};`);
    } else if (n.astNodeType === 'var') {
      const t = typeOf(n.type); globals.set(n.name, t);
      if (n.storage === 'private') out.push(`let ${n.name} = ${zero(t)};`); else { bound.push(n.name); out.push(`let ${n.name};`); }
    }
  }
  const made = [...functions.values()].filter(g => !(g.attributes ?? []).some(a => ['compute', 'vertex', 'fragment'].includes(a.name)));
  for (const g of made) out.push(translate(g));
  out.push(`function bind(o) { ${bound.map(n => `if (o.${n} !== undefined) ${n} = o.${n};`).join(' ')} }`);
  return { code: out.join('\n'), names: ['bind', ...made.map(g => g.name)].filter(n => !wanted || n === 'bind' || wanted.includes(n)) };
}
/** Ready to call, for tests. */
export function twinOf(code, count = false) { const { code: js, names } = twin(code, undefined, count); return new Function(`${js}\nreturn { ${names.join(', ')}, calls };`)(); }
