# Cinematic light

How the planet scenes are lit, exposed and developed, and how each part can run live. Tools: `photoreal/tools/objects/cinematic-light`. Pictures: branch `cloud/cinematic-light-images`.

@@SUMMARY@@

## 1. The cause, measured

Eight finished scenes were traced once, as they stood, and developed from that same light in three ways: the old way of each scene; the old film curve with the shadow setting off, no extra .45 stop, and the meter on what the sun strikes; and the new shared step. "Lit" is a surface that gets over 80 % of the sun, "shade" one turned to the sun that gets under 5 %, as the tracer itself knows, within 150 m (`pairs.py`).

@@TABLE1@@

What this says:

1. **The shadow setting did press the light flat, but only in the living places.** It took the autumn wood from 17:1 to 7:1, the meadow from 5.9 to 4.9, the river from 5.3 to 4.5. The three photo-real scenes never had it: their own curve already raised contrast.
2. **Taking it out is not enough.** The meadow, river and desert with `lift` 0 still have no black and no white in them, because the old curve is a straight line through the lower tones. The shared curve, steeper in the middle and with a foot, gives 9.8, 8.7 and 6.0.
3. **The rest is choice.** The bog has 1.8:1 in the light itself: a high sun behind thin haze over pale flowers. No developing saves that. Most of the change in this work comes from hour, weather, direction and view.
4. **The sky is not to blame.** With the sun at 45 degrees and little haze the open sky gives .24 of all light on level ground in one tracer and .22 in the other. At 20 degrees it is half, at 8 degrees three quarters. So a low sun gives little contrast on level ground and much on whatever stands upright: the reason to look for faces, trunks, leaves and mist, not floor.

## 2. What was read

The network of this job let no page through, only search. Every source below was therefore read as a **search summary (SECONDHAND)**; numbers from them are marked, and none is used as a constant without a second reason. Real photographs could not be opened either: see section 7.

| Source | What was taken from it |
|---|---|
| Photography Life, "A study in light: directionality and mood" | side light draws the land; back light makes grass, fur, breath and dust shine; one dead tree is subject enough |
| Fstoppers, "The importance of light"; "You're not waiting for better light" | light as structure, not colour; soft backlit grass tops away from the sun |
| Photography Life, "Bad weather makes good photos"; PetaPixel on bad weather | storms give side light and shafts that cross the land; the good minute is short: so the cloud field is moved until it comes (`moment`) |
| Adorama, "How to work with natural light in landscape photography" | silhouettes; hills lit from one side while the other falls away |
| Galen Rowell, *Mountain Light* (review, American Alpine Club; Outdoor Photographer) | the "dynamic landscape": unlike lights meeting, at the edge of the day, in clearing storms |
| Ansel Adams, zone system (Wikipedia; Fstoppers; PetaPixel) | one zone is one stop; place the thing that matters on a zone and let the rest fall: `meter` and `zone` |
| Lighting ratio (Wikipedia; StudioBinder; No Film School) | 2:1 a stop, 4:1 two, 8:1 three; 8:1 reads as dramatic. Target for lit to shade in our light: 8 or more |
| Low-key lighting (Wikipedia) | light a few things, leave the rest as outline |
| Roger Deakins (British Cinematographer; Paris Review; Yahoo) | darkest frames stay readable, depth built from strong contrast; he does not work to a fixed ratio |
| Emmanuel Lubezki on *The Revenant* (British Cinematographer; PetaPixel; No Film School) | sun and fire only; palette set by the hour; wide lenses close in, so that place and subject share a frame |
| Jasmin Patry, "Real-time samurai cinema" (SIGGRAPH 2021) | a film look in a game from haze, sky, particles and a local curve; indirect light in SH probes. We keep the haze and leave the local curve out: that is the shadow setting again |
| Bart Wronski, volumetric fog (SIGGRAPH 2014) | light and density in a grid shaped like the view, then summed along depth; about 1.1 ms on a 2013 console (SECONDHAND, press) |
| Sébastien Hillaire, unified volumetrics in Frostbite (SIGGRAPH 2015) | the same grid on 16 x 16 pixel tiles, one light sample a cell, scattering and loss stored together, volumetric shadow map |
| Fabian Bauer, *Red Dead Redemption 2* (SIGGRAPH 2019) | near air in the view grid, far air by rays; cloud shadows and shadow map decide what is lit |
| Wrenninge, Kulla, Lundqvist, "Oz: the great and volumetric" (2013); "Art-directable multiple scattering" (2015) | many scatterings as a sum of octaves with less loss and rounder phase: our cloud light |
| Evan Wallace, caustics in WebGL; Martin Renou's version | bend a mesh of rays, brightness is old area over new. Our reference sends 1.2 million rays instead; the live form is the mesh |
| Cox and Munk 1954 (and Wentz 1976, IASI studies 2022) | mean square slope of the sea grows straight with the wind. The formula itself, .003 + .00512 U, is PRIOR |
| Minnaert, *Light and Colour in the Open Air* | sun spots under trees are pictures of the sun, 1/108 of the height of the hole; best under beech and lime, long at evening. Ours come out of tracing with a sun of true width |
| Chazdon and Pearcy 1991; Canham and others 1990 (abstract) | flecks carry a third to two thirds of a forest floor's light and rarely reach full sun, because high leaves blur them |
| Lekner and Dorf 1988; Jensen, Legakis, Dorsey 1999; Nguyenová, wet roads | water film traps light: wet ground darker, dark ground more so, and shinier; full wet road about .3 of dry reflectance and 2.5 times the smoothness |
| AgX notes (darktable manual, pixls.us); Khronos PBR Neutral | curves by channel push bright colours to six pure hues; fade to white on purpose instead. Our curve holds hue in Oklab and thins colour near white |
| Anti-halation backing (Wikipedia); Dehancer on halation; ISO 9358 (Imatest) | the red ring is light turned back through the film into its deepest, red layer; veiling glare is a small share of all light over the whole frame. Shares used (.6 % and 1.2 %) are OURS |
| NASA, pictures of orbital sunrise | the ground dark while the air is lit; a thin blue line, orange toward the sun |

@@REST@@
