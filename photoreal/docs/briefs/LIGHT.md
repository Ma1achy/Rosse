# LIGHT: scenes must be lit like a film, by real light

The owner on the planet scenes, 24 December: "it's still sort of too flat and not really realistic enough or cinematic enough ... not maybe cinematic or dramatic enough or tasteful enough."

These rules hold for every job that draws ground, water, plants, animals, weather, planets, moons, rings or ships. They come on top of `LOOK.md`.

## Why ours look flat

1. **We iron the light out after tracing it.** `living-ground/develop.py` presses the large-scale brightness toward its middle (`lift` .22 by default, shadows up, highlights down) and adds .45 stop; shaded places are metered in the shade. Sun and shade end up close together. This is a phone's shadow setting, not a film camera.
2. **The sun stands high or behind the camera,** in clear air, so shapes have no shaded side turned to us.
3. **Everything is equally sharp, equally bright and equally important.** There is no subject.
4. **The air is empty.** Haze, dust, spray and mist without shadows in them do not show light at all.
5. **Bounced light is clamped and smoothed,** which takes away bright patches under trees and light thrown from water and rock.

## The rules

1. **Drama comes from choices, never from tricks.** Choose the hour, season, weather, place, lens and exposure. No unseen lamps, no painted glow, no darkening of corners by hand beyond the lens's own.
2. **Leave shade dark.** `lift` is 0 for every main picture. Meter for the lit subject and let the rest fall. Sunlit to shaded ground, as light and before the film curve: report the ratio, from the traced light. Print it so that deep shade comes near black with a little detail and the sun's reflection reaches white.
3. **Look into the light.** Prefer a sun 2 to 20 degrees high, from the side or from behind the subject: rim light on fur, grass and leaves, light through petals, water and thin ice, long shadows that draw the shape of the land. High noon only where it is the point: a desert, a white beach, a sinkhole.
4. **Use weather.** Broken cloud that lights one hillside and leaves the next dark; a storm with a lit edge; sun after rain on wet stone; mist in a valley with shafts between trees; dust, smoke, spray, snow blown off a ridge.
5. **One subject.** Name it before drawing. It has the strongest contrast, and the light leads to it. Three depths: a dark near frame, a lit middle, a far distance gone pale. Leave quiet areas.
6. **The light must be traced, and it must show.** Shadows inside haze and water; colour thrown from one surface to another; soft sky light that knows what blocks it; sun through leaves with round spots; bright moving lines under water; true reflections in water, wet stone and ice; glints. For each main picture make one proof sheet with each effect switched off in turn. An effect nobody can see in any picture is either wrong or the view is.
7. **Colour of the light stays.** A daylight-balanced film, not a white balance that turns evening into noon: warm sun, blue shade, green under leaves, the star's own colour on other worlds, two colours of shadow under two suns.
8. **A lens.** Choose a focal length for a reason; a wide-open lens for small things near, a long one to stack mountains. Real blur, glare from true brightness, a touch of film's own glow round the brightest parts.
9. **Space is harder still.** No fill light but what planets, moons and rings throw back. Crescents, a sun about to clear the limb, ring shadows on clouds and planet shadow on rings, a thin bright line of air, city-black night sides. Expose for the lit part and let stars come and go with exposure.
10. **Taste.** Strong, not loud: colour below what a postcard would do, one bold idea a picture. If it looks like a game's trailer or a phone's sunset filter, it is wrong.

## How to judge

Put ours beside landscape and film stills with the same hour and weather, small and at full size, and also in black and white: if the grey version is dull, the light is dull. Compare the spread of brightness (share near black, share near white, lit to shade) and say the numbers. Ask a fresh judge two things: photograph or rendering, and would you hang it on a wall.

## In the engine

Every effect gets a line: how it is done offline, how it can run live (sun views with depth, shadowed haze in a coarse volume, light cells for bounced light, traced or screen reflections with a stored fallback, blurred sun spots), what it costs in passes, memory and steps, and what may be left out first. All of it goes through the one `light_at` and the one display curve, so that a scene keeps its look when it is ported. The camera's choice of hour, weather and view is data a saved scene can hold.

## Approved, and for everything (owner, 24 December)

On the river at dusk, the storm over the cliffs, the rays in the wood and the sunrise from orbit: "Damn, yeah, this looks so much better. Yeah, the lighting just needs to have drama everywhere", "even on planets", "from space".

So this page holds for every picture of every job, not only for land:
- **From space:** a low sun along the edge of the world, long shadows of cloud and mountain on the ground, the thin bright line of air, night that is truly black with its own small lights, sun glitter on the sea, ring shadows, eclipses, one world lit by another. Not a ball in full flat light.
- **Under water:** light that dies with depth, shafts through moving surface, dark shapes against the bright roof, life that carries its own light.
- **Creatures:** rim light, half in shade, seen through mist or against the sun, as well as the one clear view.
- **Deep space:** dark clouds in front of bright gas, one star cluster as the lamp, black where it is black.
Drama comes from true light, chosen well: the hour, the weather, the place to stand, the exposure. Never from lifted shadows, painted glow or colour laid on top. Keep it readable: a dark picture still needs one place where the eye rests.

## Clouds, dusk and the edge of the world (owner, 24 December: "Good references")

The owner sent six pictures of drawn skies. They are not in this repository; this is what they show and what we take from them.
- **From above the clouds, low sun to the side:** a dark clear sky that goes from near black to blue, towers scattered to the horizon so that size tells distance, and in the haze below them long light and dark bands that all run from the sun. Quiet colour, most of the picture dark, one bright place.
- **One evening from orbit down to the sea, in eight steps:** the sun's broad gold road across cloud and water; storm tops throwing shadows many times their own length; a tower close by, dark in the middle, lit at its rim; the road narrowing as one comes down; at last the sun below the edge, towers grey-violet, only their rims red. The same clouds and the same light at every height.
- **Slices through clouds:** thin bright wrinkled shells, threads, hollow or thin middles, overhangs, anvils. A cloud is not a filled ball.
- **A table of sunsets:** sun height against kind of haze. Fine smoke turns it deep orange and the air above brown-grey, clean air leaves it blue. The hour alone does not make a sunset: the air does. (In some fields the sky has a visible step; ours may not.)
- **Sunrise from orbit:** almost all black, one thin arc, blue above and orange beneath, one point too bright to look at.
