---
name: consolidate
description: Review the Haveth wiki for inconsistencies (between pages, world.json, the map and the Fixed decisions) and correct them in place. Optional focus narrows the review (a realm, a person, a period, a question). Runs automatically from /expand every 100 pages; use when the user types /consolidate [focus].
argument-hint: "[optional focus, e.g. \"Khaurath\" or \"the First Seven's dates\"]"
---

# /consolidate [focus]

Find and fix contradictions so the wiki reads as one canon. Focus = `$ARGUMENTS`; empty means the whole wiki.

**Autonomous:** never ask the user during the pass. Decide, fix, log. Questions only the author can settle go to `meta.open_questions`.

## Scope

- **No focus:** every page plus `world.json`.
- **Focus given:** the pages it names or implies, plus every page that links to them or that they link to (one hop), plus anything sharing the same people, places or years. Also answer the focus itself if it is a question (e.g. "does the Settling Wars timeline hold up?").

## 1. Read

1. `CLAUDE.md` (Fixed decisions, Themes) and `world.json` (incl. `meta.author_notes`, `meta.open_questions`).
2. `python3 build.py`: fix any failure first.
3. Read every page in scope. For a full pass over many pages you may split the reading across read-only subagents (Explore), each given a slice of pages and the checklist below, returning findings as `page · claim · conflicting page · conflicting claim`. You make all edits yourself, serially.

## 2. Check

- **Facts across pages:** dates, ages, lifespans, reigns, who did what, who knew what, numbers (armies, distances, deaths), titles, kinship, spelling of names.
- **Pages vs `world.json`:** names, summaries, years (`approx`), realms and their `species`, `links` that the page text doesn't actually support, or page links missing from `links`.
- **Map vs text:** a page says "north of X" / "beyond the Cinderwall" / "a day's ride". Do the coordinates agree? Do realms match the region drawn?
- **Fixed decisions:** fully original names (nothing real); dark-but-hopeful tone; neutral encyclopedia voice; dates in AL; medieval tech with relics only; the colony-ship/AI/DNA truth appears only inside `.truth` boxes, never in main text; the three leads are Aske Farrow, Ruhanne and Thaliven (see `meta.author_notes`): no page invents other leads or settles their arcs beyond their own pages; species lifespans hold against dates (a Siav lives ~700 years, a Vhar ~250); `meta.author_notes` respected.
- **Themes:** each page's `<body>` theme matches its subject (human / siavar / vharen / none for world-level).
- **Structure:** every page has exactly 3 *Loose threads*; threads already answered by a later page are marked and link it (*"Answered: see [X]"*), never deleted; no two pages describe the same thing under different names; no page with zero inbound links.
- **Open questions:** any `meta.open_questions` entry that the wiki now answers.

## 3. Fix

Decide each conflict by this order:
1. Fixed decisions in `CLAUDE.md` and `meta.author_notes`.
2. `world.json` structured data.
3. The version stated on more pages, or on the older / more-linked page.
4. The version that keeps more mysteries and loose threads alive.

Rules:
- Edit the losing page(s) to agree; keep the prose in the page's voice. Prefer rewording to cutting.
- Where both versions are interesting, turn the contradiction into an in-world dispute (*disputed: Ostrennic chronicles give c. 600 AL, Varrish ones c. 640 AL*) rather than deleting one.
- Duplicate concepts: make them distinct (different scope, era or claim) or fold one into the other and keep the weaker page as a short pointer page. Never delete a page or a `world.json` entry.
- Moving a place: only if text and map can't both be kept; move the marker, not the prose, unless several pages agree on the old spot.
- A contradiction with `~/work/writing/source/0meta.md` → the wiki wins if it went further on purpose; otherwise fix the wiki. Never edit the story files.
- Resolved open questions: remove them from `meta.open_questions`. New ones only the author can settle: add them.
- `python3 build.py` after each batch of edits; must print `ok`.

## 4. Record

- Set `meta.consolidated_at` in `world.json` to the current page count (`ls places people events lore | grep -c '\.html$'`), only on a full pass (no focus).
- Append a dated entry to `notes/consolidation-log.md` (create it if missing):
  ```
  ## <YYYY-MM-DD> · <full | focus: …> · <page count> pages
  - <page>: <what changed> (<why / which source won>)
  ```
- Report to the user: number of fixes, the notable ones in a line each, open questions added or resolved.
- **Do not commit** unless the user asks.
