# Changelog — Lone Hand, Blender version

All notable changes to the Blender version are listed here, newest first.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

**The number.** Up to 0.5.1 this was a trial of three chapters, called "Blender trial", with numbers of its own. Now that it
holds the whole game it carries the number of the Lone Hand version it plays like, shown as `v2.7.2 Blender` on the title
screen (see `VERSIONING.md`). That is why 2.7.2 follows 0.5.1 here: there are no versions in between.

## [2.7.2] - 2026-12-05

The whole game: all nine chapters now come from Blender, and the Blender version takes the number of Lone Hand, 2.7.2.
Lone Hand itself is unchanged and stays the game of record.

### Added

- **Chapters IV to IX can be played**: Ithaca, Jarnvik, Sainte-Aubine, Stalnogorsk, Che La and Tenochtitlan are no longer
  greyed out on the title screen, and after a chapter the game goes on to the next, up to the ninth.
- **Their people, modelled.** Every look of the six chapters is dressed from the same library of parts as before, which
  grew from 61 parts to 123: Corinthian helmets with their crests, the lion skin, Viking helmets, braids and pelts, the
  steel helmets of both armies in Normandy, peaked caps, fur hats with their star, medals and epaulettes, the long coats
  of Tibet, the feather crowns, pectorals and aprons of Tenochtitlan, the morions of the Spaniards; round shields with
  the lambda, armbands, new beards, a pipe, an eye patch.
- **Everything that stands in them, reworked** as in the first three chapters: 9 333 shapes in all (temples, long houses,
  the church and the bunkers of Sainte-Aubine, the blocks and the palace of Stalnogorsk, the monastery of Che La, the
  pyramids and the causeway of Tenochtitlan, fences, furniture) get boards in relief, planed edges, rounder columns,
  roofs with a thickness, and shade where things meet the ground.
- **Their weapons, modelled**, in the hand and as the figures carry them: javelin, the short Greek sword and the bronze
  shield; throwing axes, the long axe and the round shield; the Sten, the rifle with its scope, the knife; the
  dart-thrower and its dart, the obsidian-edged club and the feather shield; spear and club.
- **Their animals and trees, modelled**: the old dog and the pigs of Ithaca, its goats, the sheep of Jarnvik, the yaks of
  Che La; cypresses, the poplars of Normandy, the bare birches of Stalnogorsk, the palms and the big-leaved undergrowth
  of the lake of Mexico. The firs of Jarnvik carry snow.
- **Their air.** Mist lies on the fjord of Jarnvik, on the fields of Normandy before dawn, on the lake of Mexico; the
  shadows of the clouds drift over Ithaca, Che La and Tenochtitlan. Braziers, hearths and campfires burn with a flame
  that moves, embers and smoke.

### Changed

- The name and the number: "Blender version" instead of "Blender trial", and `v2.7.2 Blender` in the corner of the title
  screen: the number of the Lone Hand version this is the same game as.
- The game file grew from 9.8 MB to 19.6 MB (13.4 MB when a web server compresses it): it now carries the models of nine
  chapters.
- `?level=4&pair` (to `9`) shows the looks of the new chapters side by side, as the game builds them and from Blender.

### Not from Blender

- In chapters IV to IX the houses are reworked, not modelled anew as Main Street, the houses of Kagemori and the chalets
  of Uri are: they are the same houses, better made.
- Riders on horseback, dogs that attack and the beasts of the later chapters are still the game's own figures.

## [0.5.1] - 2026-12-02

### Fixed

- **Dry Gulch: the railway no longer runs through rock.** West of town the track goes into one of the mesas, and since 0.5.0 the
  foot of that mesa lay across the rails like a boulder, with the train driving through it. The mesa now has a tunnel: a cutting
  shored with timber leads into the rock, and the train comes out of the dark with its lamp lit.
- **Dry Gulch: nothing stands on the rails.** A rock, a cactus or a bush whose edge reached the track is taken away (one bush was).

## [0.5.0] - 2026-12-02

The air, the far country, and what grows underfoot.

### Added

- **The air.** The haze takes the colour of the sun where you look towards it, and a mist lies on the low ground: thick in the
  bamboo of Kagemori at dusk, faint over the lake of Uri, the colour of dust in Dry Gulch. The shadows of the clouds drift over
  Dry Gulch and Uri.
- **Fire.** The campfire of the Habsburg camp and the hearths of Uri and of the charcoal burners of Kagemori burn: a flame that
  moves, embers that rise, smoke. Lamps and fires flicker. The chimneys of the chalets smoke, and so does the thatch of the
  farmhouses of Kagemori. In Dry Gulch the wind drives dust along the ground.
- **Far off, from Blender.** The mesas round Dry Gulch stand on a skirt of fallen rock, with cliffs in five beds and buttresses
  between the gullies. The hills round Kagemori have ridges and hollows; the great mountain behind the shrine has its gullies,
  its crater and snow that reaches down them. In Uri the rock of the mountains shows its beds, and snow lies in the hollows below
  the snow line.
- **Underfoot, from Blender.** Near the paths of Kagemori the bamboo tapers, bows, and its knots stand out. Grass grows in tufts
  of nine blades. Ferns cover the floor of the bamboo wood; reeds stand round the pond of Kagemori and along the lake and the
  stream of Uri; the flowers of Uri have petals.

### Changed

- `?classic` in the address still shows the game without anything from Blender, but with the new air and the fires: they are
  the game's own doing, not Blender's.
- You bump into nothing new: ferns, reeds and the far country are only to be looked at.
- The game file is 9.8 MB (0.4.0: 9.6 MB).

## [0.4.0] - 2026-11-29

What you hold, what grows and what lives: the weapons and the hands, the trees and the rocks, the animals; and a castle and a keep of their own.

### Added

- **Hands and weapons from Blender.** The hand has fingers, knuckles and a thumb; the sleeve has folds and a cuff, in the colours of your
  hero. In it: a revolver with a fluted drum that turns and a hammer that falls; a lever-action carbine; a cavalry sabre with a brass
  guard; a katana with a bound hilt; the long bow of Kagemori with its arrow; a crossbow with a steel bow lashed to its tiller, and
  its bolt; a halberd; a sword. The enemies carry the same weapons, and drop them.
- **Trees, bushes and rocks from Blender.** The saguaro is fluted; the firs of Uri have tiers of boughs whose tips hang; cherry, maple
  and pine of Kagemori carry their leaves in clumps on a bent trunk with its limbs; the rocks are broken boulders instead of lumps.
- **Animals from Blender.** Horses and mules with a neck, a head, a mane and hooves; the cows of Uri with their patches, horns, udder
  and bell; the ox of Kagemori; the goat; the hens.
- **Kagemori: the castle is a model of its own.** A base of great stones that leans in, long stones up its corners; three storeys of white
  plaster over black boards, barred windows, rafters under every roof, a gable front and back, the gilded fish on the ridge.
- **Uri: the keep above the masons' store is a model of its own.** Courses of ashlar, long and short stones up the corners, arrow loops,
  the holes the scaffold sits in, merlons with their caps; one merlon is still to be built, its stones lie ready.
- **Dry Gulch: the windmill has a new wheel**: eighteen sails of sheet iron between two rims.

### Changed

- You bump into trees, rocks and animals exactly where you did before: where they stand and how wide they are is still decided by the game.
- The game file is 9.6 MB (0.3.0: 8.8 MB).

## [0.3.0] - 2026-11-28

The landmarks of the three chapters, redrawn.

### Added

- **Dry Gulch: the train is new.** The engine has a banded boiler, a flared stack, domes, a bell, a headlamp that
  glows, spoked wheels and a cow-catcher of slats; behind it a tender heaped with coal, a boarded boxcar and a
  coach with lit windows.
- **Dry Gulch: the Silver Queen mine has a headframe** with its wheel, on top of the outcrop, and an ore cart
  stands on the rails outside.
- **Dry Gulch: the church, the station and the water tower.** Corner boards, a frieze, door and window frames with
  pointed hoods on the church; a water tank of staves bound with iron hoops.
- **Kagemori: the shrine, the pagoda and the castle.** Rafters under every curved roof, plaster walls between dark
  timbers.
- **Uri: the chapel, the keep and the mill.** Stone plinths, quoins up the corners, lintels and sills round doors
  and windows.

### Changed

- **The foot of the title screen is tidied up.** Sound and graphics on the left, the game for two in the middle,
  the version on the right, in one row that no longer runs into the chapters or over itself, whatever the size of
  the window. "Choose a chapter" now stands above the chapters.
- Around the headframe and the ore cart you now walk round four posts, a winding drum and the cart.
- The game file is 8.8 MB (0.2.0: 7.9 MB).

### Removed

- **Dry Gulch: the mission is gone.** The white mission south-west of town was a second church beside the first; the
  chapter here has the wooden church only, and the train now comes in across open desert. Lone Hand keeps its mission.

## [0.2.0] - 2026-11-28

Everything that stands in the three chapters now comes from Blender, and the trial shows only what it changed.

### Added

- **The other buildings, reworked in Blender.** The church, the mission, the station, the barn, the water tower
  and the mine of Dry Gulch; the shrine, the pagoda, the castle, the gates and the bridges of Kagemori; the
  chapel, the keep, the mill, the camp and the landing of Uri; and with them the fences, the stairs and the
  furniture: 3 650 shapes in all. Wooden walls, floors and doors are made of boards you can tell apart, edges are
  planed off, roofs have a thickness, and shade and dirt gather where things meet.
- These reworked walls can still be shot through and broken, as in Lone Hand.

### Changed

- **Only Dry Gulch, Kagemori and Uri can be played.** The six chapters that have nothing from Blender are greyed
  out on the title screen and are no longer offered for a game for two; play them in Lone Hand.
- The game file is 7.9 MB (0.1.0: 5.4 MB).

## [0.1.0] - 2026-11-28

The first trial: Lone Hand 2.7.0 with the people and the houses of three chapters modelled in Blender.

### Added

- **Dry Gulch, Kagemori and Uri: people from Blender.** Every figure of the three chapters (enemies, heroes,
  duel villains, bystanders: 39 looks) is dressed from one library of Blender parts: bodies in one piece instead
  of separate blocks, knees that bend, hats with curled brims, coats and skirts that follow the legs, armour,
  helmets, beards and hairstyles. They move, aim, fall and are dressed in random colours as before.
- **Dry Gulch: Main Street from Blender.** The twelve houses of the street, inside and out: clapboard walls,
  cornices on brackets, window frames, porches on rafters, the balconies of the saloon and the hotel, the flat
  roofs with their ladders.
- **Kagemori: the six houses from Blender.** Timber frames, verandas, mat floors, tiled and thatched roofs with
  their curved eaves and ridges. The paper screens are still the game's, and can still be broken.
- **Uri: the chalets and the barns from Blender.** Squared logs crossing at the corners, stone ground floors,
  balconies, shutters, roofs on purlins, firewood stacked by the wall.
- `?classic` in the address shows the game without the Blender models; `?level=1&pair` (or 2, 3) puts every
  look of the chapter in front of you, old and new side by side.

### Changed

- The walls of the Blender houses cannot be shot through or broken.
- The game file is 5.4 MB (Lone Hand 2.7.0: 2.2 MB).

[2.7.2]: https://github.com/iago-swi/outlaws/releases/tag/lone-hand-blender-v2.7.2
[0.5.1]: https://github.com/iago-swi/outlaws/releases/tag/lone-hand-blender-v0.5.1
[0.5.0]: https://github.com/iago-swi/outlaws/releases/tag/lone-hand-blender-v0.5.0
[0.4.0]: https://github.com/iago-swi/outlaws/releases/tag/lone-hand-blender-v0.4.0
[0.3.0]: https://github.com/iago-swi/outlaws/releases/tag/lone-hand-blender-v0.3.0
[0.2.0]: https://github.com/iago-swi/outlaws/releases/tag/lone-hand-blender-v0.2.0
[0.1.0]: https://github.com/iago-swi/outlaws/releases/tag/lone-hand-blender-v0.1.0
