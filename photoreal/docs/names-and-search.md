# Names, numbers and search (24 December 2026)

Every object has a **number** that holds its address and turns back into the object with no list. Most have a **nice name** made by rule from the same address. A **search** finds objects by number, name, kind, property and nearness, best first, off the main thread.

**One large caveat.** The engine has addresses for galaxies and none yet for what is inside them. `src/contents/` is a stand-in that draws stars, clusters, nebulae, planets, moons and landmarks from the galaxy's record. Numbers, names and search work on it; the renderer does not show it. Section 7 says what must stay when the real generators replace it.

MEASURED: by the scripts in `tools/names/`, on a 4-core virtual server, Intel Xeon at 2.30 GHz, Node 22. PRIOR: from memory.

| Code | Holds |
|---|---|
| `src/names/pack.ts` | The address as whole numbers, bytes and signs. No imports but types, so that links and picture codes can share it (`cloud/share-links` uses it as it is; `cloud/picture-codes` has its own form) |
| `src/names/number.ts` | Catalogue numbers, written and read |
| `src/names/sounds.ts`, `refuse.ts`, `words.ts` | Sound rules; words that may not be names; short lists for plain names |
| `src/names/name.ts`, `resolve.ts`, `real.ts` | Name of an object; object of a name; real things |
| `src/contents/` | The stand-in |
| `src/search/` | Questions, walk, book of the user's own names, worker |

## 1. Numbers

    UnG 1Y7W 7214-2                galaxy
    UnC ...   UnH ...              the cluster of galaxies round it; the black hole at its centre
    UnS 1Y7W 7214-EZS 11P 206-b-Z  star, then planet b
    UnN ...   UnK ...              nebula; star cluster

`Un` is for universe. The parts between hyphens are galaxy, thing in it, body, check sign. Spaces only help the eye. All things in one galaxy begin alike. Signs are 0 to 9 and A to Z without I, L, O and U; reading takes O for 0 and I or L for 1, any case, any spacing.

What was taken from real designations (PRIOR): letters for a survey, position in the number, planets from `b` outwards, moons by number (`c2`), `s2` for a second star. Rings are `cr`, a landmark `cp7`, any point on a world `cq` and a code on a cube map (6 faces, up to 31 halvings; 24 halvings are about a metre on an Earth). Constellation letters and provisional numbers were not used: both need a list.

**Bits.** Small fields first; the cell last, where its length costs nothing. Cells are counted in cubic shells from the origin, so near things have short numbers and there is no edge.

| Level | Bits |
|---|---|
| Galaxy: level, slot, number of companions' steps | about 8 |
| Its lattice cell | 23 at 100 Mpc and 45 at 14,000 Mpc for a large galaxy (level 9); 32 and 54 for the smallest (level 12) |
| Each step to a companion | about 13 to 15 |
| In a galaxy, family and number in the cell | about 9 |
| Cell there, 8 kpc from the centre | 17 for a very bright star (512 pc cells), 33 for a sunlike one (8 pc), 36 for a red dwarf (4 pc) |
| Planet, moon, landmark | written out, not packed |

MEASURED: a galaxy's code and check sign take 6 signs (a large one 100 Mpc out) to 14 (the smallest at 14,000 Mpc). For a galaxy some 180 Mpc out, a star 8 kpc from its centre takes 14 to 18, check sign included. Inside one galaxy the first part can be left out: `UnS *-EZS 11P 206-b-Z`. The check is still that of the whole number.

**The check sign** is a sum over the field of 32 elements. It catches every single wrong sign and every swap of neighbours (tested on over 20,000), and 31 in 32 of other errors. What passes may still point at nothing; the search then says so.

The seed is **not** in the number. A number means a place in one universe.

## 2. Nice names

**Sounds.** 22 tongues, each a short list of starts, vowels, middles and endings written for this project. A word is a whole number written in them. A galaxy keeps about four fifths of a tongue's sounds, chosen by its key, so its stars sound related and two galaxies in one tongue still differ. The galaxies of a region share two tongues.

**What is named how**

| Thing | Name |
|---|---|
| Region (256 Mpc cube) | One word, unique in the universe |
| Galaxy | A word, unique in its region. Its cluster: `Selmine Cluster`. Its black hole: `Heart of Selmine` |
| Companion galaxy | A word, unique with its host |
| Sector (256 pc cube) and ward (64 pc, 1 to 64 in a sector) | `Ralanekoa 17` |
| Very bright star | A word, unique in its galaxy |
| Blue giant, giant, white star | A word, unique in its sector. Others: in their ward |
| Globular cluster | `Old Hinani` |
| Nebula, open cluster | Plain words for its shape, size and warmth: `Trout Eye Nebula`, `Broken Necklace`. Unique in its sector |
| Planets, moons | Words that begin or end alike round one star; or, for a third of stars, plain words for what each world is: `Cold Comfort`, `Hat Brim` for a ringed one |
| Landmarks | One theme a world (weaving, bread, weather, boats and ten more): `Haar Dunes`, `Sea of Dill` |
| With `imaginedPeople` | The world's people add their own word, from a tongue of their own |
| Real things the engine models | Their real names, no number of ours |

**Who gets one: one rule** (`fame` in `finder.ts`). An object shows its name if it would be seen without a telescope from where the reader is, at magnitude 6.5, or if the reader has visited or marked it. Interest counts as light: an ocean world adds 2 magnitudes to its star, life 4, people 6, nebulae and clusters 2 to 4; moons lose 3 and landmarks 8; a galaxy gains 5; a black hole counts as 1,500 Suns. Everything else shows its number. Its name exists already and waits.

**What is refused:** rude words in the larger languages (a hand-written list, stored turned by 13 letters), about 1,600 names of real places, people, gods, brands, stars, and of worlds in films, games and books, and common words that would look silly, also with one letter changed; and words that are hard to say. A refused word is replaced by the next try of the same number.

MEASURED, a million names: 990,216 made, 9,784 numbers without a word, all made names read back to their number, none on the lists, no rude word across two neighbouring names. A looser look found 533 with a known name of six letters or more somewhere after the start, such as `Vegenovan`. The lists are a net, not a proof.

**Five rounds of reading** the sheets changed: syllables twice in a row, three of one consonant, runs of l and r and words over 10 letters (12 when very long) are refused; endings that sounded like medicines or brands went; `Second Jackdaws` became `Lost Jackdaws`; shorter words go to brighter things. I was the only reader. Names of four syllables for small galaxies remain the weakest.

## 3. From a name back to the object

The numbers behind the words are the address in parts, so a full name is like an address on an envelope: `Vawani, Kitinolo, Ralanekoa 17, Loronot, Kepea` is planet, star, ward, galaxy, region.

- **From anywhere:** a region's word alone; any full name. No search: one word, one tile of haloes (0.25 s if new), one cell, one star.
- **From inside the galaxy:** a very bright star, a globular cluster, a sector, by one word.
- **Only near:** a bare word for any other star, planet, nebula or galaxy. Looked for in the reader's star, wards within 2, sectors within 1, galaxies held in the 26 regions around, then among some thousands of bright or near names, which also answer half-typed words.
- **Always:** what is renamed, marked or visited, and real things.
- **Never:** a name whose chain has a `?` (a part without a word) from far away. Use the number.

**How often names are shared** (MEASURED):

| Of | Count | No word | Full name twice | Share a bare name | Most for one name |
|---|---|---|---|---|---|
| Regions, the nearest 200,000 | 200,000 | 123 | 0 | 0 | 1 |
| Galaxies in haloes over 3.3×10¹⁰ Suns within 12 Mpc | 1,140 | 89 | 0 | 39 | 3 |
| Very bright stars of one galaxy | 4,745 | 47 | 0 | 0 | 1 |
| Blue giants within 2.5 kpc | 4,815 | 93 | 0 | 4,216 | 9 |
| Giants within 300 pc | 39,208 | 243 | 0 | 22,725 | 11 |
| Sunlike stars within 100 pc | 32,143 | 278 | 0 | 19,191 | 16 |
| Nebulae and open clusters within 2 kpc | 1,937 | 0 | 0 | 1,673 | 48 |

So a bare star name is like a village name: borne by many, and the nearest is meant. Dwarf galaxies of level 12 (haloes under 3.3×10¹⁰ Suns) have numbers only.

**Slips.** A full name may have one letter wrong in one word. Half-typed or bare words are compared with the names held, one slip from 4 letters and two from 8.

## 4. Search

    const finder = new Finder({ seed: 1 });            // or SearchClient over search/worker.ts
    finder.move({ galaxy, at });                       // pc from its centre
    for await (const hit of finder.ask('ringed planet warmer than 300 K', { max: 20, signal })) ...

Kinds of galaxy, star, nebula, cluster, world, moon and landmark; nearest (when nothing is said), brightest, faintest, biggest, smallest, hottest, coldest, heaviest; warmer, colder, between, bigger, heavier, brighter than; with rings, life, people, a number of suns or moons; within a distance; `in` or `near` a name; bookmarks, visited, renamed.

**How it walks.** One queue. A box of space, a galaxy or a star waits there with a rank that nothing inside it can beat: its nearest point, or the most its family can have. What comes out first is truly first, and most boxes are never opened. Tests compare 15 questions at 3 places with a look into every cell, and galaxies with a full list: same objects, same order.

- Planets count as at the distance of their star.
- `Brightest galaxy` means as seen from here; `brightest star` means most light, in this galaxy. `Biggest galaxy` is by stars, within 20 Mpc.
- The most of planets is looked for within 60 pc, landmarks 25 pc, the faintest, smallest or coldest stars 40 pc, unless a reach is given. The search says so in a note.
- It rests every 6 ms, stops when told, after 30 s, or at a million boxes held.

**Cost** (MEASURED; ten results; a galaxy like ours, 7 kpc from its centre):

| Question | First hit | All ten | Heap |
|---|---|---|---|
| Nearest black hole | 8 ms | 15 ms | 5 MB |
| Ocean world with two suns | 10 ms | 34 ms | 6 MB |
| Ringed planet warmer than 300 K | 7 ms | 22 ms | 8 MB |
| Brightest star of the galaxy | 0.24 s | 0.24 s | 26 MB |
| Biggest star of the galaxy | 1.5 s | 1.5 s | 212 MB |
| Biggest planet within 60 pc | 0.53 s | 0.54 s | 104 MB |
| Barred spiral, no haloes held; again | 8.8 s; 0.07 s | 10.7 s; 0.12 s | 24 MB |
| Biggest galaxy within 20 Mpc, the same | 12 s; 0.01 s | 12 s; 0.04 s | 17 MB |
| Region by name | 6 ms | 5 s, then 14 ms | 15 MB |
| Nearest star, asked from between galaxies | 6.4 s | 16 s | 211 MB |

The cold seconds are the catalogue making its web (`universe-catalogue.md`, section 6). Three groups ran side by side, so times may be somewhat high. In Chromium on the same machine, through the worker: the ocean world question took 44 ms for 30 results, the biggest star 1.9 s.

## 5. The user's own names

`Book` keeps renames, marks and visits. A rename is shown first, the number and the made name stay, and both names find the object. Renames and marks can be undone and redone. `save()` gives plain data for the scene; `load()` takes only what is well formed, at most 60 letters a name, without invisible signs. Names are text and must be shown as text.

## 6. Trying it

`npx vite`, then `/tools/names/`: one line, plain rows. Sample sheets are on `cloud/names-and-search-images`. Tests: `tests/unit/names-*.test.ts`.

## 7. Limits, and what remains

- **When real stars, systems and nebulae arrive** they should replace `Contents`, `systemOf` and `landmarks`. Numbers and names stay valid only if lattices, order in a cell and order of planets stay. If they do not, change them before anyone shares numbers. The family list in `pack.ts` must only grow at its end.
- Shares and sizes in the stand-in are round values from memory. Only their order of magnitude was looked at.
- A galaxy's name follows its rank by mass in its tile. A change to halo masses renames galaxies; numbers hold as long as cell and slot do.
- The galaxy record uses `Math.exp`, whose last bit a browser may choose. A star at the edge of a draw could then exist in one browser and not in another. Not seen, not tested across browsers.
- Places of stars in the universe need the disc's axes. The turn about the axis is taken from a rule of mine (`axesOf`); the renderer must use the same one.
- While new haloes are made, one step can last up to 4.5 s, and a stop waits for it. The worker keeps the page free.
- From outside a galaxy, `nearest star` looks through millions of thin outer cells.
- The question reader knows English and a fixed set of phrases.
- The Milky Way and other real galaxies are presets, not yet objects of the universe. Earth is not in the engine.
- Names are for the state today. Nothing here follows the clock.
- `src/universe/catalogue.ts` gained two small methods, `holds` and `tilesNear`. Nothing else outside the new folders changed.
- `galaxy-census.test.ts` has one failing test, `keeps the mass, gas and star formation of the record`. It fails the same way on `foundation-next` without this work.
