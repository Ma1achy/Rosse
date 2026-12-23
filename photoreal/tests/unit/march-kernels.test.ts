import { expect, it } from 'vitest';
import { WgslExec, WgslParser } from 'wgsl_reflect/wgsl_reflect.module.js';
import march from '../../src/shaders/photometric/dust-volume-march.wgsl?raw';

it('sends a dense tile where any ray crosses two systems to the kernel that walks them all', () => {
  const fn = (name: string) => march.match(new RegExp(`fn ${name}\\([\\s\\S]*?\\n?}\\n`))![0];
  const code = `${fn('ks_pixel_bits')}${fn('ks_tile_class')}
    @group(0) @binding(0) var<storage, read_write> d: array<vec4u>;
    @compute @workgroup_size(1) fn main(@builtin(global_invocation_id) g: vec3u) {
      let a = d[g.x];
      d[g.x].x = ks_tile_class(ks_pixel_bits(a.x, a.y) | ks_pixel_bits(a.z, a.w));
    }`;
  // Two pixels of a tile: (class, systems crossed) each, then the tile's class.
  const cases = [
    [0, 0, 0, 0, 0], [0, 0, 1, 0, 1], [1, 1, 1, 2, 1], [1, 1, 2, 1, 2],
    [2, 1, 1, 2, 3], [2, 1, 3, 2, 3], [1, 2, 4, 1, 4], [2, 1, 4, 2, 4],
  ];
  const data = new Uint32Array(cases.flatMap(c => c.slice(0, 4)));
  new WgslExec(new WgslParser().parse(code)).dispatchWorkgroups('main', cases.length, { 0: [data] });
  expect(cases.map((_, i) => data[4 * i])).toEqual(cases.map(c => c[4]));
});
