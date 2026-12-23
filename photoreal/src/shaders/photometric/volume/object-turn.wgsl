// Which pixel of a block has its turn. Blocks of 1, 2 x 2, 4 x 2 and 4 x 4 pixels; neighbours in time lie far apart. Pasted where //of_pixel stands.
const OF_EIGHT: array<u32, 8> = array<u32, 8>(0u, 2u, 5u, 7u, 4u, 6u, 1u, 3u);
const OF_SIXTEEN: array<u32, 16> = array<u32, 16>(0u, 10u, 2u, 8u, 5u, 15u, 7u, 13u, 1u, 11u, 3u, 9u, 4u, 14u, 6u, 12u);
fn of_pixel(b: vec2i, size: vec2u, turn: u32) -> vec2i {
  var o = vec2u(0u);
  if (size.x == 2u) { o = vec2u((turn + (turn >> 1u)) & 1u, turn & 1u); }
  else if (size.x == 4u) {
    var q = OF_EIGHT[turn & 7u];
    if (size.y == 4u) { q = OF_SIXTEEN[turn & 15u]; }
    o = vec2u(q & 3u, q >> 2u);
  }
  if (size.x > 1u && (b.y & 1) == 1) { o.x = (o.x + size.x / 2u) % size.x; }
  return b * vec2i(size) + vec2i(o);
}
