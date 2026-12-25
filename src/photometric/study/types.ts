export type V3 = [number, number, number];
/** One of a study's lights: where it lies in the spectrum (um, share of its energy) and what a column of 1 gives, in the study's own unit of light. */
export interface ChannelSpec { name: string; at: [number, number][]; strength: number }
export type StudyKind = 'debris' | 'planetary' | 'net' | 'edge';
/** A studied nebula ready for the march (rows.ts). */
export interface StudyBuild {
  kind: StudyKind; seed: number;
  /** Looks along a ray in one frame. */
  steps: number;
  /** Radius of the ball that holds it, in its own unit, and that unit in pc. */
  reach: number; pcPerUnit: number;
  own: Float32Array<ArrayBuffer>;
  channels: ChannelSpec[];
  /** How the old picture looks at it: the way of the look, up and right on the picture, and half its width in own units. */
  view: V3; up: V3; right: V3; half: number;
}
