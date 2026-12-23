import { WgslExec, WgslParser } from 'wgsl_reflect/wgsl_reflect.module.js';
import { describe, expect, it } from 'vitest';
import cull from '../../src/shaders/photometric/tile-cull-count.wgsl?raw';
import raster from '../../src/shaders/photometric/tile-radiative-raster.wgsl?raw';
import bright from '../../src/shaders/photometric/telescope-bright.wgsl?raw';
import march from '../../src/shaders/photometric/dust-volume-march.wgsl?raw';
import field from '../../src/shaders/photometric/stellar-field.wgsl?raw';
import { VT_SAMPLER_WGSL } from '../../src/photometric/volume/fill';
import { skyAndLensingShaderCode } from '../../src/photometric/sky-and-lensing-shader';
import { G_UNITY } from '../../src/photometric/observer/state';
import { brightVariant, cullVariant, marchVariant, patch, rasterVariant, sceneVariant, LIVE_WORD, NODE, NOW_WORD, SCALE_WGSL, TABLE_WORDS } from '../../src/photometric/observer/variants';

describe('observer variants of the engine shaders', () => {
  it('finds every line it changes', () => {
    expect(marchVariant(`${field}\n${VT_SAMPLER_WGSL}\n${march}`)).toContain('ob_turn(m_dir');
    expect(cullVariant(cull)).toContain('ob_image(');
    expect(rasterVariant(raster)).toContain('sh_k[k]');
    expect(brightVariant(bright)).toContain('pl.a_row0.xyz');
    expect(sceneVariant(skyAndLensingShaderCode())).toContain('ob_pixel(');
  });
  it('refuses a shader whose lines moved', () => {
    expect(() => patch('a b a', [['a', 'c']])).toThrow(/2 places instead of 1/);
    expect(() => patch('a', [['b', 'c']])).toThrow(/0 places/);
  });
  it('scales every node to the light the diffuse field holds now', () => {
    const t = new Float32Array(TABLE_WORDS), k = 3, pop = 8 + 3 * 5; // node 3, sixth population
    t.set([2, 4, 6], G_UNITY * NODE.words + pop);   // summed at rest
    t.set([1, 2, 3], LIVE_WORD + pop);              // half of it is left: the rest resolved into stars
    t.set([10, 20, 30], k * NODE.words + pop);
    new WgslExec(new WgslParser().parse(SCALE_WGSL)).dispatchWorkgroups('scale', [5, 1, 1], { 0: [t] });
    expect(Array.from(t.subarray(NOW_WORD + 128 * k + pop, NOW_WORD + 128 * k + pop + 3))).toEqual([5, 10, 15]);
  });
});
