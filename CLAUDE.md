# Haveth

A growing wiki + hand-drawn map of **Haveth**, the world of the *Source* series (`~/work/writing/source/0meta.md`). The wiki is the story bible: the books will be written from it.

The previous world (Atlas of the Silence, for the novel *111*) is archived in `archive/`. It is not canon here; don't read from it or link to it.

## Canon order

1. **`world.json` is the single source of truth.** Read it first, every session, including `meta.author_notes` (standing directions from the author) and `meta.open_questions`. Never contradict it.
2. **This wiki is the master canon.** `0meta.md` is the seed; where the wiki has gone further, the wiki wins.
3. **Fully original.** No real-world people, places, nations, events or mythologies. Don't borrow a real culture one-to-one.

## Fixed decisions

- **Tone: dark but hopeful.** Real cost and cruelty; the heroes can still win something. Epic scope.
- **Voice: neutral reference.** Encyclopedia register, past tense for history, present for standing facts. Main text says only what is known *in-world*; mark uncertainty plainly (*unconfirmed*, *disputed*, *unknown*).
- **Two layers of truth.** What really happened (the ship, the AI, the DNA edits, the shield) goes only in a `<div class="truth">` box. Main text never states it as fact. Not every page needs one.
- **Calendar:** years counted **AL — After the Landing** (year 0 = the Lantern comes down at the Mere). Write `4998 AL`, `c. 287 AL`. Present: **4998 AL**. The Reckonings point at 5000 AL; the Wringing falls **a few years after**. Years before the Landing are written **BL** (`c. 5000 BL`), negative on the timeline. The Vharen and Siavar keep their own counts; the wiki converts.
- **Technology:** medieval. Ship technology survives only as rare relics nobody understands.
- **Origin:** humans arrived on a colony ship (in-world: *the Lantern*) 5000 years ago. Humans know it only as myth and religion, which differs by nation. Over the centuries humans forgot their origin and became the dominant species.
- **The Steward:** the ship's AI, still running, cold. Directive: preserve the human line, whatever it costs the natives or the planet. Its predictions became the prophecies (*the Reckonings*). It edited human DNA so ~0.1% can draw the Source (*the Kindled*). Long ago, **before its tools ran out of power**, it built a device: a planet-wide shield that harvests the Source and needs a conduit: **one Vharen + one Siav + one human**. Its last tool was spent at the Glassing (**c. 530 AL**); it still thinks but can't act alone. It can still **look** through its survey relay (the Unmoving Star): eyes, not hands. It **secretly spread the prophecy of the three** to bring the conduit together, through planted copies and relics, Vharen and Siavar lore, dreams through the Source, and the Deep Chapel panels. Saving the world serves its directive, so it helps; it stays cold.
- **The Source:** the planet's energy. Natives draw it by nature; human Kindled draw it through their flesh and *grey* (hair, skin, bone). Kindled are **far rarer but far stronger** than natives: true mages, one can turn a battle single-handed.
- **The Wringing:** the world core soaks up Source like a sponge and, roughly every **10,000 years**, wrings it all out at once. It affects **everyone**: the planet is thrown into instability and every civilization, native or human, is knocked back to the stone age. The last came about 5000 years before the Landing. The Steward **didn't know** of the cycle when it landed; it found out afterwards (early enough to pass on the Reckonings). The next falls **a few years after 5000 AL** (the Steward gave a window; humans fixed it to the 5000th year). **Barely any myth of it survives** among the natives (a stray Vharen song-line; the Siavar Archive simply starts). It is what "the deep will rise" foretells; the Steward's shield is its answer to it. Unknown in-world: only `.truth` boxes state it.
- **The device:** it draws the Source out of the world and its core into a **barrier round the planet** (the roofed sky), which shields Haveth from its star's radiation and some meteorites. Drawn off, the Source can't gather in the core to be wrung out. **Price: the magic leaves the world.**
- **Story goal and ending:** the three MCs (one of each people), with the Steward's help, **find a solution to the Wringing** and save the world using the device the Steward prepared. They run it as built: **all drawing ends**, native and Kindled. Whether the conduit survives is **open**.
- **Scope:** the wiki spans Haveth from the Landing to the saving of the world: events, cities, customs, empires.
- **Species:** humans; **Vharen** (demon-like, horned, heat-born, volcanic south, empire Khaurath); **Siavar** (elf-like, ~700-year lives, northern woods, empire Elunmir). Each native species has its own empire, as large as the biggest human one. Before the last Wringing they shared cities of Elder Stone but stayed two peoples (*the elder peoples*).
- **The First Seven:** the first seven human Kindled (c. 287–330 AL). All died: *time is unforgiving*.
- **Mud volcanoes** (the Boils) exist and are growing.
- **Geography:** one huge continent (Haveth) in the Girdling Sea; other land exists beyond it but stays offstage. Siavar north, Vharen south beyond the Cinderwall, humans in the middle: empires Ostrenn (centre, theocracy) and Varre (east, merchants), smaller countries in the western Marchlands (Brel, Ascoth, Mournay, Teln).
- **The main characters** (the three bloods). Book 1: [Aske Farrow](people/aske-farrow.html), a young human Listener; book 2: [Ruhanne of the Ghurrim](people/ruhanne.html), the Vharen bride at Vesk Hollow; book 3: [Thaliven of Ommerith](people/thaliven.html), a young Siav of the Nameless. Seffra sends Aske up the stair. They meet at the end of their books in the **Elder Stone hall under Vesk Hollow**, then 1–2 more books. Build around them; **don't invent other leads**, and don't settle their arcs past what their pages say (guesses go to `meta.open_questions`).

## Themes

Every page's `<body>` takes a species theme by subject:
- `theme-human` (blue-white): human realms, people, faiths, and everything from the ship (the Lantern, the Steward, relics).
- `theme-siavar` (green-yellow): Siavar and Elunmir.
- `theme-vharen` (red-purple): Vharen and Khaurath.
- no class (neutral, greyscale only): world-level topics that belong to no one species (the Source, the Reckonings, wars between species).

On the map, realm labels and capital markers take their species' colour from `realms[].species` in `world.json`.

## Structure

- `index.html` — the map. Terrain is hand-drawn SVG; markers, place labels, realm labels, roads and the codex are **generated** between `BEGIN:`/`END:` comments. Don't hand-edit inside those blocks.
- `places/`, `people/`, `events/`, `lore/` — one page each. Path is `<folder>/<id>.html`.
- `world.json` — names, coordinates, years, realms (with `species`), links, roads.
- `style.css` — shared look and the three themes.
- `build.py` — regenerates the map from `world.json` and validates every page.

## Rules for every session

1. Read `world.json` (and the pages you'll touch) before writing.
2. **Every new page links to at least 2 existing pages.** Add the reverse link on at least one of them.
3. Every page ends with **Loose threads**: exactly **3 bullets**. The next session pulls one. When a page answers a thread (pulled on purpose or not), edit that bullet on its source page to link the answering page (*"Answered: see [X]."* or *"Answered in part: see [X]."*). Keep the bullet; don't delete it. Other pages may link to the same thread or answer.
4. New place → coordinates in `world.json`. The canvas is `meta.map_viewbox` (`[0, 0, 2000, 1300]`). Land is roughly x 100–1880, y 70–1230. Elunmir y < 390; Khaurath y > 940 (south of the Cinderwall); Marchlands x < 640; Ostrenn x 640–1260; Varre x > 1260. Keep places on land, off rivers (Veyl, Orm, Ashrun) and the Mere, and clear of existing labels.
5. **The map may grow** (e.g. islands or lands beyond the Girdling Sea). Enlarge `meta.map_viewbox` outward without rescaling. `build.py` syncs the svg viewBox, the canvas and sea rects, and the zoom box. Then draw the new terrain by hand in `index.html` and move the compass and cartouche to the corners.
6. New event → integer `year` in AL. `page` may be `null` for minor events.
7. New realm → `kind` (`empire` or `country`), `species`, `label` position.
8. Run `python3 build.py` at the end. It must pass with no errors.
9. Commit only when asked.

## Session menu

- Pick an empty spot on the map and invent what's there.
- Or open an existing page and add a character, a conflict, a rumour.
- Or pull a loose thread.
- Or `/expand N`: add N pages autonomously, strictly one at a time, each fully built and linked before the next. Guesses go to `meta.open_questions`. Every time the page count crosses a multiple of 100 it runs a full `/consolidate` (`.claude/skills/expand/SKILL.md`).
- Or `/consolidate [focus]`: review and fix inconsistencies, whole wiki or a focus (a realm, a person, a question). Logs to `notes/consolidation-log.md` (`.claude/skills/consolidate/SKILL.md`).

## Later

Timeline page from `events`; random "travel" button; trade routes as dashed lines (`routes` in world.json); a page per realm.
