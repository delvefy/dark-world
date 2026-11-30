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

## The index (read canon through this, not by hand)

`tools/index.py` reads `world.json` and every page fresh on each call (well under a second, no cache), so it always reflects the files as they stand, including your last edit. **Don't `Read` `world.json` whole, and don't scan pages for threads by hand**: use these.

| Command | Use |
|---|---|
| `python3 tools/index.py canon` | author notes, open questions, calendar, realms, counts, `consolidated_at` |
| `python3 tools/index.py threads --next` | the best open thread by the preference rules (oldest page, most-linked page, echoed by other pages) |
| `python3 tools/index.py threads --top 8 [--skip-kind K] [--skip-theme T]` | shortlist, to keep the run balanced (`K`: places,people,events,lore · `T`: human,siavar,vharen,neutral; also `--only-kind`, `--only-theme`) |
| `python3 tools/index.py threads --random` | one open thread, drawn weighted by score |
| `python3 tools/index.py threads --open --partial` | add "Narrowed"/"Answered in part" threads to the pool |
| `python3 tools/index.py find <words…>` | does this subject or name already exist? (entries, near-spelling clashes, page text) |
| `python3 tools/index.py page <id> [<id>…]` | a page's text without HTML chrome; links shown as `text[id]` |
| `python3 tools/index.py links <id>` | who links to `<id>` and what it links to |
| `python3 tools/index.py ids [kind]` / `gaps` | one line per entry · entries with `"page": null` |
| `python3 tools/index.py spots [realm]` / `spots --check X Y` | empty land away from places, rivers, the Mere and labels · verify a coordinate |

Thread output reads `page#n · kind/theme · score · added · N in · echoed by …` then the bullet text. `page#n` is the n-th bullet in that page's `ul.threads`.

## Before the loop (once)

1. `CLAUDE.md` is already in context. Run `python3 tools/index.py canon` once; it replaces reading `world.json` for `meta.author_notes`, `meta.open_questions` and the calendar. Note any "next run" direction in the author notes.
2. Run `python3 build.py`. If it fails, fix that first (it is not one of the N).
3. Put N steps on the task list: `Article 1/N`, `Article 2/N`, … One in progress at a time.

## Each iteration (k = 1 … N)

1. **Pick a target** (one or two commands, no full scan):
   - `python3 tools/index.py threads --next`. Prefer it unless it would break balance: no three of the same kind in a row, mix human, Siavar and Vharen subjects. Then use `threads --top 8 --skip-kind <last kind> --skip-theme <last theme>` and take the best that fits. A "next run" direction in the author notes overrides the score. Use `--random` when told to, or when the top picks keep circling the same few pages.
   - No usable thread → an empty spot on the map (`spots [realm]`), or a gap (`gaps`: a `world.json` entry with no page, or a name `find` shows on pages with no entry of its own).
   - Don't pull the same thread twice (answered threads carry a link, so the index drops them).
2. **Check it doesn't exist:** `python3 tools/index.py find <key words of the subject>`, and `find <each new name you plan to coin>`. An `ENTRY` hit means the subject already has a page: answer the thread by extending or linking that page instead, or pick another thread. `NEAR NAMES` lists spellings too close to an existing name: rename. `PHRASE` hits show pages that already mention it: read the most relevant one and stay consistent.
3. **Read only what the article touches:** `python3 tools/index.py page <source page> <2–3 neighbours>`, picked from the thread's page, its echoes and `links <id>`. Use `ids <kind>` or `ids` piped through `grep` for one-line facts about anything else. Re-read `~/work/writing/source/0meta.md` only when the topic touches the series' core (wiki wins where it has gone further).
4. **Decide the shape yourself:** the core twist (central secret, conflict or answer), which realms and species it pulls on, what the Source costs here, how it ties to the Steward, the Reckonings or the coming 5000th year, what humans believe versus what is true (`.truth` box), what stays *unknown*. Prefer the direction that creates tension with existing pages without contradicting them, and leave room for the three leads (Aske Farrow, Ruhanne, Thaliven) without settling their arcs or inventing other leads.
5. **Write the page** at `<folder>/<id>.html`, copying the raw HTML structure of the source page if it is in the same folder, else `Read` one short page of that folder (header, `kind` line, `facts` aside, `lede`, sections, optional `.truth` box, `Loose threads` with exactly 3 bullets in `ul.threads`, `see-also`). Set the `<body>` theme class by subject (see Themes in `CLAUDE.md`). Follow every Fixed decision: dark-but-hopeful tone, encyclopedia voice, AL dates, fully original names, the in-world/truth split.
6. **Register it in `world.json`**: id, name, page, summary, `links` (≥2 existing ids). Edit the right array in place (find the insertion point with `grep -n`; don't read the whole file). Place → `type`, `realm`, `x`/`y`: take a spot from `spots`, or check your own with `spots --check X Y` until it prints `OK`; its "realm by bounds" is rough, so set `realm` from the nearest places' realms it lists (grow the canvas per CLAUDE.md rule 5 if needed). Event → integer `year` (`approx: true` if circa). New realm → `kind`, `species`, `label`.
7. **Wire it in.**
   - Link from the new page to ≥2 existing pages.
   - Add a reverse link on ≥1 of them (inline in the text, or in `see-also`).
   - Edit the pulled bullet on its source page so it links to the new page and reads as answered or narrowed (e.g. *"Answered in part: see [The Lamp-tithe]."*). Don't delete it outright.
   - Other threads the page answers: run `python3 tools/index.py threads --open | grep -i -e <name> -e <key word>` with the new page's names and key words, and give each hit the same edit (*Answered* or *Answered in part*). Other pages may link to the same thread or answer.
8. **Build:** `python3 build.py`. Fix until it prints `ok`. Never move on with a failing build.
9. **Log one line** and advance the task list:
   `k/N · <Name> (<kind>) · pulled from <source page#n / map spot / gap>`
10. **Consolidation checkpoint.** `python3 tools/index.py canon | head -1` prints the page count and `consolidated_at`. If `pages // 100 > consolidated_at // 100`, run a full consolidation now: follow `.claude/skills/consolidate/SKILL.md` with no focus, autonomously. It is not one of the N. Then continue with k+1.

## After the loop

- Final `python3 build.py`.
- Short summary: the N articles in order, each with its link; any consolidation pass that ran; how many loose threads are open now (`python3 tools/index.py threads | tail -1`); the `meta.open_questions` entries added this run.
- **Do not commit** unless the user asks.
