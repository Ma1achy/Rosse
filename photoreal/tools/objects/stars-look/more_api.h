void brown(const Brown *B, const f32 *tab, const Cam *C, f32 *out) { if (MAPS) cubeA.bake(MAPN, 3, [&](V n, f32 *q) { brown_map(*B, n, 1.6f / MAPN, q); }); pixels(*C, 5, out, [&](V o, V d, f32 j, f32 *q) { brown_ray(*B, tab, o, d, C->pix, q); }); }
void dead(const Dead *D, const f32 *tab, const Cam *C, f32 *out) { pixels(*C, 5, out, [&](V o, V d, f32 j, f32 *q) { dead_ray(*D, tab, o, d, C->pix, q); }); }
void neb(const Neb *N, const f32 *, const Cam *C, f32 *out) { pixels(*C, 5, out, [&](V o, V d, f32 j, f32 *q) { neb_ray(*N, o, d, j, q); }); }
