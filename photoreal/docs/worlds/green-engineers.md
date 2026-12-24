# The little green engineers

A tribute to the little people of a well known rocket game, with our own proportions, faces, suits, helmets and names. Tools: `photoreal/tools/objects/green-engineers`. Pictures: branch `cloud/green-engineers-images`. Under `imaginedPeople`, off by default, as the rest of the little system.

## 1. Why theirs read and ours read as frogs

The network of this machine does not let the game's wiki, the encyclopedia or its picture store through, so no public picture could be opened. What is said here of theirs comes from the job text, from short descriptions in search results ("googly-eyed little green people") and from general knowledge of the game, not from a fresh look. Ours was looked at.

1. Theirs: one upright rounded box is head and face together, as wide as the shoulders, set on the body without a neck.
2. Theirs: two white balls on the front, far apart, with small dark pupils; they look at things, and not always at the same thing.
3. Theirs: a very wide thin mouth low down, no nose and no ears, so that the whole face is eyes and mouth.
4. Ours: a wide flat skull that narrowed upward, amber eyes with a bar for a pupil on mounds near the top, a pale throat: each of these is a frog's.
5. Ours: wet shine and freckles on the back, lobes, thin limbs with padded fingers, bare feet: a frog in a shirt, whatever the face did.

## 2. The body

A record for the shared body builder (`people/engineer.body`). Measured on seven people with bare feet and no hair: .89 to .97 m tall, 41 to 44 % of it the head bone (a little more than the two fifths that were asked for; the face eats what the neck gives up). With soles and hair they stand at about 1 m. 19 bones: hips, chest, neck, head, and on each side thigh, shin, foot, upper arm, lower arm, hand, thumb, with a root. The head is one loft whose two ends are the builder's own domes; the chin is then cut nearly flat, which makes the barrel. Hands are mittens, one pad and a thumb. Skin is matt (roughness .92, 2 % gloss) pea green in four mixes.

Age, sex, weight and small seeded differences are `mod` and `vary` lines of the record. The hand cannot reach the brow: a salute ends at the cheek.

## 3. Faces

One row of 23 numbers (`src/face.rs`): where each eye looks, size of pupils, upper lid and its lean for each eye, lower lid, eyes wide, mouth half width, height, lift of the corners, skew, opening up and down, teeth, tongue, cheeks, wave of the lips, brows. Any two faces can be mixed.

Seven are named: calm, grin, worry, scream, squint, proud, asleep. `felt(courage, fool, danger)` gives the face for the moment. The brave stay calm; brave and foolish are delighted; brave and wise squint; the timid go through worry to a scream; the foolish notice late, and their eyes point different ways. Picture `dials.png` shows courage upward and foolishness to the right, with danger at .75.

## 4. Kin

`Person::of(seed)` gives sex, age, weight, courage, foolishness, skin, one of twelve ways of hair, six colours, brows, moustache or beard, glasses, freckles, a gap in the teeth, cloth, patches and a name. `kin.png` shows seeds 1 to 24. Names are made from our own syllables and none is a known one.

## 5. Pictures

All are offline drawings, made with the shared tracer of space-builders; the rocket is one of the little system's own.

| File | What |
|---|---|
| `at-work-line-up.png` | six before a rocket: a salute, a hard hat, a wave, a colander, a list, a look back at the rocket |
| `at-work-window.png` | two windows of one cabin under thrust, and two opinions |
| `at-work-flag.png` | one plants a flag, not upright; one thinks it a great moment |
| `at-work-tree.png` | a pilot on a bough, waving, with the wreck below |
| `at-work-table.png` | three readers and a plan that is upside down for all of them |
| `at-work-outside.png` | outside the hull by one mitten; the line is not tied to anything |
| `faces.png`, `dials.png`, `kin.png` | seven poses, the two dials, 24 people |
| `body.png`, `suit.png` | grey body and the same in colour, three sides |
| `before-after.png` | the old Tupple and the new |

## 6. Judges

Fresh assistants, each shown only pictures without words and asked "What is this from?".

| Round | Shown | Said |
|---|---|---|
| 1 | grey body without clothes, grey head | Smiling Friends 30 %, a puppet 20 %; "frog" when asked for an animal |
| 2 | bigger squarer head, flush eyes, grey overalls | the game by name, 85 %; a touch of frog, again when asked. **Not blind:** the folder's name, green-engineers, was in its view |
| 3, 4, 5 | chin cut flat; neutral folder; no question about animals | none named it: original figure, claymation, vinyl toy |
| 6, 7, 8 | grey space suit, clear bowl, pack | none named it: original astronaut, claymation |
| 9, 10 | better teeth and tongue, head a little narrower above | none named it: original astronaut, claymation |

**The test as set was not passed.** In grey, no judge without a hint named the game in ten rounds, so three in a row were never reached. "Frog" fell in rounds 1 and 2, where the question asked for an animal, and in none of the eight after.

Because the owner's own wish is that whoever knows the game says its name at once, and nobody will meet these people in grey, six more fresh judges in the neutral folder each saw one picture in colour:

| Shown | Said |
|---|---|
| green, blue overalls, no space suit | the game by name, 80 % |
| green, our suit (two judges, one picture) | the game by name, 93 % and 93 % |
| the final figure, `suit.png` without its label (three judges) | the game by name, 90 %, 93 % and 93 % |

Six of six, no "frog". So form and green together carry the likeness; the form alone does not. All judges of the suit said that it is not the game's own, which is meant. The judges are language models that see pictures, not players; the owner's eye decides. After round 10 legs and trunk were lengthened by about 5 cm, so the final figure was judged anew.

## 7. What is ours

Ours: the record and its proportions, the row of faces and the two dials, the clothes (undyed canvas with patches and tape, a dial that nobody reads, two food tins and a bed roll for life support, a whisk for an aerial), clear bowl, hard hat, colander, the ladder flag, all names. Not used: any model, texture, picture, emblem, suit or known character of the game. The kind of creature is openly theirs; that is the tribute. Whether so near a likeness may be shown in public is for the owner to decide.

## 8. What the engine needs

Measured with `green-engineers cost`, seed 37; bytes at 20 a point and 6 a triangle (three 16 bit indices).

| Skin (body and head) | Points | Triangles | Bytes |
|---|---|---|---|
| near (`fine` 1) | 30 325 | 60 650 | .97 MB |
| middle (1.9) | 8 361 | 16 718 | .27 MB |
| far (3.6) | 2 972 | 5 940 | .10 MB |
| offline figure in overalls / in suit with pack and bowl | - | 609 000 / 644 000 | not for an engine |

- 19 bones, at most 4 a point. Poses are the builder's own pose text; walking and falling can come from cloud/motion.
- The face is cut into the head by distance, not by moving points. For the engine: grow the head once for each of the seven faces on one net and blend, or draw mouth and lids as a mask on the skin with a dark inside, a row of teeth and two balls. Neither is built.
- Eyes: two balls whose pupil is a disc round a direction, so a look costs two numbers an eye.
- Paints: 4 greens and about fifty more, all plain rows of eight reflectances. The branch cloud/materials was not there, so cloth, hair and skin have shape but no fine surface of the shared maker.
- `little-system/record/people.ts` still describes the Tupple (.92 m, amber eyes, lobes). When these are taken in, `BODY` there has to be written again, and `cast.sh` and the scenes of `draw/` have to call this maker. That was left alone, since only the bodies were asked for.

## 9. Weak points

- The grey test failed (section 6), and theirs could not be looked at (section 1).
- Hair is a moulded cap; several judges called it stuck on. Teeth are still a little like tiles, and the grin can look eerie.
- The shared builder's skin has 0 to 3 pinched edges a body (more than two triangles on one edge; never a hole) on the seven people of the test. Its owner should look at the step that joins short edges; it was not changed here.
- Folds are waves near the joints, not cloth. Where an arm lies on the body the two melt into each other.
- The clear bowl shows as a grey haze, and the breathing hose ends at the arm instead of the pack (final judges).
- Faces cannot be posed on the engine's own skin yet, and the offline head has far more triangles than an engine would want.
- The old and the young differ in size, hair and brows, not in the skin: no wrinkles.
- Two mittens at the table miss their mark by 2 to 4 cm, which the picture hides.
