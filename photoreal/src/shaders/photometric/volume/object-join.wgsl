// How the galaxy's march takes in what the object pass found (docs/objects/object-speed.md, section 5). The pass leaves two texels a ray: light and its
// depth, and the share of what lies behind that still shows. An object is far thinner than a step of the galaxy, so it is one event at one depth:
// dust in front dims it, and it hides or tints what lies behind. Call it for every piece [a, b) of the ray, before the piece's own light is added.
struct OmJoin { light: vec3f, trans: vec3f }
fn om_join(seen: vec4f, shows: vec3f, a: f32, b: f32, trans: vec3f) -> OmJoin {
  if (seen.w < a || seen.w >= b) { return OmJoin(vec3f(0.0), trans); }
  return OmJoin(trans * seen.xyz, trans * shows);
}
