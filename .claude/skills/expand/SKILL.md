---
name: expand
description: Grow the Haveth wiki (story bible for the Source series) by N new articles, autonomously and strictly one at a time, each a full write → link → build cycle before the next starts. Runs a /consolidate pass every time the wiki crosses a multiple of 100 pages. Use when the user types /expand N (e.g. /expand 11).
argument-hint: "[N articles, default 1]"
---

# /expand N

Add **N** new pages to the wiki. `N` = `$ARGUMENTS` (default 1; if it isn't a positive integer, use 1 and say so).

## Autonomous

**Never ask the user anything during a run** (no AskUserQuestion, no "should I…?"). Make every choice yourself from canon, the loose threads and `~/work/writing/source/0meta.md`. Where you had to guess (a name, a date, a coordinate, a direction for a secret), pick the option that keeps the most doors open, write it, and append a one-line entry to `meta.open_questions` in `world.json` (`"<page id>: <what was guessed and the alternatives>"`). The user reviews those later; `/consolidate` resolves some.

Stop only if the build can't be made green or a choice would break a Fixed decision in `CLAUDE.md`. Then report where it stopped (k of N) and why.

## The one rule

**Serial, never batched.** Article *k+1* is not chosen, drafted or planned until article *k* is written, wired into `world.json`, reverse-linked, and `python3 build.py` passes. No drafting several pages at once, no parallel subagents, no planning the full list up front. Each article is chosen from the world *as it stands after the previous one*, so later articles build on earlier ones.

## Before the loop (once)

1. Read `CLAUDE.md` and `world.json` (including `meta.author_notes`, which are standing directions from the author).
2. Run `python3 build.py`. If it fails, fix that first (it is not one of the N).
3. Put N steps on the task list: `Article 1/N`, `Article 2/N`, … One in progress at a time.

## Each iteration (k = 1 … N)

1. **Re-read `world.json`** fresh. Gather every *Loose threads* bullet across all pages.
2. **Choose one target**, in this order of preference:
   - a loose thread from an existing page (prefer threads on the oldest or most-linked pages, and threads two pages both point at);
   - an empty spot on the map (place);
   - a gap: someone or something already named on a page, or a `world.json` entry with `"page": null`, that has no page of its own.

   Follow any "next run" direction in `meta.author_notes` first. Keep the run balanced: mix places, people, events and lore, and mix human, Siavar and Vharen subjects; no three of the same kind in a row unless the threads demand it. Don't pull the same thread twice.
3. **Read the source pages** the new article will touch. Re-read `~/work/writing/source/0meta.md` when the topic touches the series' core (wiki wins where it has gone further).
4. **Decide the shape yourself:** the core twist (central secret, conflict or answer), which realms and species it pulls on, what the Source costs here, how it ties to the Steward, the Reckonings or the coming 5000th year, what humans believe versus what is true (`.truth` box), what stays *unknown*. Prefer the direction that creates tension with existing pages without contradicting them, and leave room for the three leads (Aske Farrow, Ruhanne, Thaliven) without settling their arcs or inventing other leads.
5. **Write the page** at `<folder>/<id>.html`, copying the structure of an existing page in the same folder (header, `kind` line, `facts` aside, `lede`, sections, optional `.truth` box, `Loose threads` with exactly 3 bullets in `ul.threads`, `see-also`). Set the `<body>` theme class by subject (see Themes in `CLAUDE.md`). Follow every Fixed decision: dark-but-hopeful tone, encyclopedia voice, AL dates, fully original names, the in-world/truth split.
6. **Register it in `world.json`**: id, name, page, summary, `links` (≥2 existing ids). Place → `type`, `realm`, `x`/`y` on land, off rivers, clear of labels (grow the canvas per CLAUDE.md rule 5 if needed). Event → integer `year` (`approx: true` if circa). New realm → `kind`, `species`, `label`.
7. **Wire it in.**
   - Link from the new page to ≥2 existing pages.
   - Add a reverse link on ≥1 of them (inline in the text, or in `see-also`).
   - If a loose thread was pulled, edit that bullet on its source page so it links to the new page and reads as answered or narrowed (e.g. *"Answered in part: see [The Lamp-tithe]."*). Don't delete it outright.
   - Also check the other open threads: any the new page answers, fully or in part, get the same edit (link to the new page, marked *Answered* or *Answered in part*). Other pages may link to the same thread or answer.
8. **Build:** `python3 build.py`. Fix until it prints `ok`. Never move on with a failing build.
9. **Log one line** and advance the task list:
   `k/N · <Name> (<kind>) · pulled from <source page / map spot>`
10. **Consolidation checkpoint.** Count pages:
    `ls places people events lore | grep -c '\.html$'`
    If `count // 100 > meta.consolidated_at // 100` (missing key = 0), run a full consolidation now: follow `.claude/skills/consolidate/SKILL.md` with no focus, autonomously. It is not one of the N. Then continue with k+1.

## After the loop

- Final `python3 build.py`.
- Short summary: the N articles in order, each with its link; any consolidation pass that ran; which loose threads are now open; the `meta.open_questions` entries added this run.
- **Do not commit** unless the user asks.
