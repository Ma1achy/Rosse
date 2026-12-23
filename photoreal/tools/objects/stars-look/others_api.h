void giant(const Giant *G, const f32 *tab, const Cam *C, f32 *out) { pixels(*C, 5, out, [&](V o, V d, f32 j, f32 *q) { giant_ray(*G, tab, o, d, j, C->pix, q); }); }
void wind(const Wind *W, const f32 *tab, const Cam *C, f32 *out) { pixels(*C, 6, out, [&](V o, V d, f32 j, f32 *q) { wind_ray(*W, tab, o, d, j, q); }); }
void shell(const Shell *G, const f32 *tab, const Cam *C, f32 *out) { pixels(*C, 4, out, [&](V o, V d, f32 j, f32 *q) { shell_ray(*G, tab, o, d, j, q); }); }
void pair(const Pair2 *P, const f32 *tab, const Cam *C, f32 *out) { pixels(*C, 5, out, [&](V o, V d, f32 j, f32 *q) { pair_ray(*P, tab, o, d, j, C->pix, q); }); }
void whitelight(const Star *S, const Cam *C, f32 rmax, f32 rms, int nr, const Front *R, f32 *out) { bake_belt(*S); pixels(*C, 3, out, [&](V o, V d, f32 j, f32 *q) { corona_ray(*S, o, d, j, rmax, rms, nr, R, q); }); }

void ball(const Ball *B, const f32 *tab, const Cam *C, f32 *out) { pixels(*C, 5, out, [&](V o, V d, f32 j, f32 *q) { ball_ray(*B, tab, o, d, j, C->pix, q); }); }
#include "more_api.h"
