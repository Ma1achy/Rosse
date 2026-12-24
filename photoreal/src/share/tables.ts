// Words that a link carries as numbers. APPEND ONLY: a number that has been in a released link keeps its
// meaning for ever. A retired word stays in its place. Add new words at the end of a list.
// A number past the end of a list comes from a newer version; the reader drops that one value and says so.

/** Things in the universe with a number of their own instead of a lattice address. */
export const ENTRIES: readonly string[] = `
  milky_way real_m31 real_m33 real_lmc real_m51 real_ngc4565 real_m106 spiral barred flocculent rosse_hand_drawn_arms rosse_tightly_wound
  rosse_loose_open_arms rosse_ringed rosse_disc_no_arms elliptical rosse_cigar_shaped edge_on rosse_merger_parallel_tails antennae_merger
  rosse_merger_minor rosse_merger_spiral_elliptical rosse_merger_dry rosse_merger_polar rosse_merger_three_arm rosse_merger_coalescing
  rosse_sketches_torn_apart einstein_lens rosse_lens_einstein_cross rosse_lens_cluster rosse_lens_double_ring rosse_lens_giant_arc rosse_lens_quad
  rosse_sketch_lensed rosse_layered_star_beside rosse_layered_barred_trail rosse_layered_edge_star rosse_layered_lensed_merger rosse_layered_ring_ghost
  rosse_star_bright rosse_star_faint rosse_artefact_trail rosse_artefact_ghost rosse_artefact_cosmic rosse_deep_field rosse_radio_jet
  rosse_stellar_streams rosse_dusty_spiral rosse_hand_wobble tidal_shells rosse_plates_slipped rosse_stellar_populations clumpy_vdi quenched_s0
  tng_centaurus_a cartwheel_ring polar_ring jellyfish_rps dwarf_irr ring12 gz2_smooth gz2_spiral gz2_barred gz2_edge_on gz2_merger gz2_ring
  gz2_irregular gz2_many_arms gz2_tight_arms gz2_loose_arms
`.trim().split(/\s+/);

/** Cameras. */
export const DEVICES: readonly string[] = `
  ideal_space human_eye alexa65 hst_acs jwst_nircam jwst_miri roman_wfi euclid_vis galex_uv decals_decam sdss_2p5m amateur_cmos jwst_nircam_lw ps1_gpc1
  subaru_hsc vst_omegacam cfht_megacam rubin_lsstcam vista_vircam ukirt_wfcam twomass_camera hst_wfc3_uvis hst_wfc3_ir euclid_nisp_p spitzer_irac
  spitzer_mips24 wise herschel_pacs_phot herschel_spire_phot gaia_astro_photometer cinestill_print portra_lab ektar_lab turquoise_lab purple_lab
  metropolis_lab
`.trim().split(/\s+/);

/** Sets of three bands. */
export const BANDS: readonly string[] = `
  alexa65_rgb hst_true_halpha jwst_feast_rgb roman_fornax_rgb phangs_jwst sdss_opt jwst_nircam jwst_miri galex_uv euclid_ero roman_wfi nir_roman_jwst
  legacy_grz des_gri ps1_gri hsc_gri kids_gri cfht_gri lsst_gri sdss_gri euclid_vis_y_h hst_acs_bvi phangs_hst hst_wfc3ir jwst_nircam_short
  jwst_nircam_long jwst_nircam_sw_lw phangs_miri roman_wfi_3band spitzer_irac wise galex twomass vista_yjks gaia herschel_pacs_spire ps1_yig wise_press
`.trim().split(/\s+/);

/** Settings that a link may change. A new kind's settings are added when it is ported (docs/modules.md, section 5). */
export const SETTINGS: readonly string[] = `
  galaxy.kpcPerUnit galaxy.seed galaxy.nStellar galaxy.nDustEmit galaxy.nFgStars galaxy.bulge galaxy.bulgeSize galaxy.bulgeFlat galaxy.sersicN
  galaxy.thick galaxy.halo galaxy.arms galaxy.pitchDeg galaxy.pitchOffsetDeg galaxy.armStrength galaxy.armWidth galaxy.flocc galaxy.bar galaxy.barLen
  galaxy.barWidth galaxy.barFraction galaxy.discBreak galaxy.discBreakRadius galaxy.stellarMixing galaxy.barAngleDeg galaxy.ring galaxy.ringR
  galaxy.nRings galaxy.dust galaxy.knots galaxy.intrinsicLum1e6LsunR galaxy.photometricLit galaxy.scaffoldOnly galaxy.unrestricted galaxy.qualityTier
  galaxy.enableDiffuseStellar galaxy.enableFractalDust galaxy.enableHiiNebulae galaxy.smallNebulae galaxy.softHaloEdge galaxy.craftedGas
  galaxy.gatheredClouds galaxy.liveEddies galaxy.regionHistory galaxy.enableStarClusters galaxy.enableCameraStars galaxy.bpPseudobulge
  galaxy.warpStrength galaxy.warpAngleDeg galaxy.lopsidedM1 galaxy.quenchRadius galaxy.agnStrength galaxy.agnConeDeg galaxy.clumpVdi galaxy.tidalShells
  galaxy.streamStrength galaxy.mergerSep galaxy.mergerAngleDeg galaxy.mergerMassRatio galaxy.collisionalRing galaxy.polarRing galaxy.polarTiltDeg
  galaxy.ramPressure galaxy.ramAngleDeg galaxy.gcSwarm galaxy.winding galaxy.vary galaxy.prolate galaxy.boxyA4 galaxy.isophoteTwistDeg galaxy.coreBreak
  galaxy.jetStrength galaxy.jetTiltDeg galaxy.shellTime galaxy.shellAxisDeg galaxy.streamCount galaxy.outerTail galaxy.haloModel galaxy.irregularMode
  galaxy.mergerActive galaxy.mStage galaxy.mTime galaxy.mPeri galaxy.mSpin1 galaxy.mSpin2 galaxy.mTilt galaxy.mEcc galaxy.mFriction galaxy.mType1
  galaxy.mType2 galaxy.mArms1 galaxy.mArms2 galaxy.mBar1 galaxy.mBar2 galaxy.companions galaxy.subjectMode galaxy.starSubjectBright galaxy.alfvenMach
  galaxy.drivingB galaxy.gasFraction galaxy.molecularFraction galaxy.starFormationRate galaxy.gasOH galaxy.ages view.surveyPreset view.bandIds
  view.bandWavelengthsUm view.bandWidths view.bandLabels view.distanceMpc view.redshiftZ view.exposureScale view.enableDust view.presentMode
  view.viewSurveyMode view.telescopeOptics view.provenanceFilter view.dustStepsPerSlab view.displayGainMult view.halphaNarrowbandWeight
  view.shaderDebugMode view.darkMatter view.darkMatterMix view.darkMatterRange view.darkMatterQuantity view.darkMatterPlace view.darkMatterClumps
  view.darkMatterGas view.darkMatterLegend view.darkMatterExposure view.enableDeepField view.deepFieldDensity view.enableForegroundStars view.spikeMode
  view.enableLensing view.einsteinRadius view.lensAxisRatioQ view.lensCoreRadius view.lensPaDeg view.shearGamma view.shearPhiDeg view.enableLensedSource
  view.sourceOffsetX view.sourceOffsetY view.sourceScale view.sourceRedshiftZ view.lensMode view.lensLock view.cirrusStrength view.artefactMode
  view.ccdBleed view.luptonQ view.pressProcessing view.compactBackground view.pressShoulder view.pressDetail view.pressSaturation
  view.volumetricScattering view.godRayStrength view.multiScatterBoost view.directRadiance view.exposureProgram view.surveyReplay view.surveyStretch
  view.iso view.filmProgram view.filmIndex view.filmDevice view.filmSeconds view.filmAperture view.filmAutomatic view.filmTracking view.filmCrop
  view.filmSkyMag view.filmTemperatureC view.filmDevelopmentMin view.filmExposureIndex view.filmGrainPerExposure view.filmLeak view.filmLeakStyle
  view.filmAgeYears view.filmStorageC view.filmPullSpeed view.filmShield view.filmPocket view.filmSpread view.filmPresentation view.filmFrameEdition
  view.filmDoseMRPerYear view.filmDust view.filmHair view.filmScratches view.filmLightPiping view.filmBackingFog view.filmPressureMarks
  view.filmFrameNumber view.cameraPreset view.unlockOptics view.zoomLens view.rotatorDeg view.pulseFuv view.pulseNuv view.apertureDiameterM
  view.focalLengthM view.exposureTimeSec view.gainEPerAdu view.stackCount view.fullWellElectrons view.readNoiseElectrons view.skyMagArcsec2
  view.observerLocation view.eclipticLatitudeDeg view.freezeDetectorNoise view.detectorFrame view.enableSaturationBleed view.look view.showAtRest
  view.tonemapMode view.autoExposure view.meteringMode view.exposureGlide view.meterByArea view.farWings view.adaptationTimeSec view.displayGamut
  view.displayHeadroom view.preferHdrDisplay view.motionBlurStrength
`.trim().split(/\s+/);
