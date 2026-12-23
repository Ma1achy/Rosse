/** Three bands (0.627, 0.533, 0.434 micron: the renderer's alexa65_rgb set) in units where sunlight is (1, 1, 1). */
export const BANDS = [0.62662, 0.533175, 0.434162] as const;
const R_UM = 0.617;
const planck = (um: number, T: number) => 1 / (um ** 5 * Math.expm1(14387.77 / (um * T)));
export const T_SUN = 5772;
/** Band light of a body at T for the same r light as the Sun. */
export const bandColour = (T: number): [number, number, number] => BANDS.map(b => planck(b, T) / planck(b, T_SUN) / (planck(R_UM, T) / planck(R_UM, T_SUN))) as [number, number, number];
/** The Sun's f_nu in each band over its f_nu in r: divides the renderer's band tables, which hold f_nu. */
export const SUN_NU = BANDS.map(b => planck(b, T_SUN) * b * b / (planck(R_UM, T_SUN) * R_UM * R_UM));
