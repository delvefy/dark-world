#!/usr/bin/env python3
"""Fast, read-only index of the Haveth wiki for /expand and /consolidate.

Reads world.json and every page fresh on each call (no cache; the whole
scan takes a fraction of a second), so output always matches the files.
Stdlib only. Never writes anything.

  python3 tools/index.py canon                  author notes, open questions, calendar, counts
  python3 tools/index.py threads                every Loose-threads bullet with its status
  python3 tools/index.py threads --open         open ones only (add --partial for narrowed ones)
  python3 tools/index.py threads --next         best open thread by the /expand preference
  python3 tools/index.py threads --top 8        the 8 best, to pick one that keeps the run balanced
  python3 tools/index.py threads --random       one random open thread
     filters: --skip-kind people,lore  --skip-theme vharen  --only-kind places  --only-theme siavar
  python3 tools/index.py ids [kind]             one line per entry (kind: places people lore events realms regions)
  python3 tools/index.py gaps                   world.json entries with no page
  python3 tools/index.py find <words…>          does a subject/name already exist? (ids, names, summaries, page text)
  python3 tools/index.py page <id> [<id>…]      page text without HTML chrome
  python3 tools/index.py links <id>             what links to <id> and what it links to
  python3 tools/index.py spots [realm]          empty map spots on land, farthest from places and labels
  python3 tools/index.py spots --check X Y      is X,Y on land, off rivers/the Mere, clear of labels?
"""
import difflib
import html
import json
import random
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDERS = ("places", "people", "events", "lore")
KINDS = ("places", "people", "lore", "events")
THEMES = {"theme-human": "human", "theme-siavar": "siavar", "theme-vharen": "vharen"}
# Realm bounds from CLAUDE.md rule 4 (x0, y0, x1, y1). Land is roughly x 100–1880, y 70–1230.
BOUNDS = {
    "elunmir": (100, 70, 1880, 390),
    "khaurath": (100, 940, 1880, 1230),
    "marchlands": (100, 390, 640, 940),
    "ostrenn": (640, 390, 1260, 940),
    "varre": (1260, 390, 1880, 940),
}
STOP = set("""a an and are as at be been but by can could did do does for from had has have he her his how
i if in into is it its may might more most no not of on one or our she so some than that the their them then
there these they this those to two was we were what when where which who whom whose why will with would yet
said says say also only ever never any all both each other own same such very just still""".split())


# ---------------------------------------------------------------- loading

def load_world():
    return json.loads((ROOT / "world.json").read_text(encoding="utf-8"))


def entries(w, kinds=KINDS):
    for kind in kinds:
        for e in w.get(kind, []):
            yield kind, e


def pages():
    """{id: Path} for every page file on disk."""
    out = {}
    for folder in FOLDERS:
        for p in sorted((ROOT / folder).glob("*.html")):
            out[p.stem] = p
    return out


def read(p):
    return p.read_text(encoding="utf-8")


HREF = re.compile(r'href="(?:\.\./)?(?:places|people|events|lore)/([a-z0-9-]+)\.html')


def strip(s):
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def theme_of(text):
    m = re.search(r'<body class="([^"]*)"', text)
    if m:
        for cls in m.group(1).split():
            if cls in THEMES:
                return THEMES[cls]
    return "neutral"


def threads_of(text):
    m = re.search(r'<ul class="threads">(.*?)</ul>', text, re.S)
    return re.findall(r"<li>(.*?)</li>", m.group(1), re.S) if m else []


def status_of(li):
    has_link = "<a " in li
    answered = re.search(r"\banswered\b", li, re.I)
    partial = re.search(r"answered in part|narrowed|in part:", li, re.I)
    if not has_link and not answered:
        return "open"
    if partial:
        return "partial"
    return "answered"


def added_times():
    """{page id: unix time the page was first committed}. Untracked pages count as now."""
    try:
        out = subprocess.run(
            ["git", "log", "--diff-filter=A", "--format=@%ct", "--name-only", "--", *FOLDERS],
            cwd=ROOT, capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return {}
    times, t = {}, None
    for line in out.splitlines():
        if line.startswith("@"):
            t = int(line[1:])
        elif line.endswith(".html") and t is not None:
            times[Path(line).stem] = t  # log is newest first; keep the oldest add
    return times


def inbound(w, pmap):
    """{id: set of ids that link to it} from world.json links and page hrefs."""
    inc = {}
    for _, e in entries(w):
        for l in e.get("links", []) + e.get("places", []):
            inc.setdefault(l, set()).add(e["id"])
    for pid, p in pmap.items():
        for t in set(HREF.findall(read(p))):
            if t != pid:
                inc.setdefault(t, set()).add(pid)
    return inc


# ---------------------------------------------------------------- commands

def cmd_canon(w, args):
    m, pm = w["meta"], pages()
    print(f"# Canon · present {m.get('present_year')} {w['calendar'].get('era', 'AL')} · "
          f"{len(pm)} pages · consolidated_at {m.get('consolidated_at', 0)}")
    counts = " · ".join(f"{k} {len(w.get(k, []))}" for k in ("realms", "regions", *KINDS))
    print(f"world.json: {counts} · viewbox {m.get('map_viewbox')}")
    print("\n## Author notes (standing directions)")
    for i, n in enumerate(m.get("author_notes", []), 1):
        print(f"{i}. {n}")
    print(f"\n## Open questions ({len(m.get('open_questions', []))})")
    for q in m.get("open_questions", []):
        print(f"- {q}")
    print("\n## Calendar")
    for k, v in w["calendar"].items():
        print(f"- {k}: {v}")
    print("\n## Realms")
    for r in w.get("realms", []):
        print(f"- {r['id']} · {r['name']} · {r.get('kind')} · {r.get('species')}")


def thread_rows(w):
    pm = pages()
    times, inc = added_times(), inbound(w, pm)
    now = int(time.time())
    rows = []
    for pid, p in pm.items():
        text = read(p)
        theme = theme_of(text)
        for n, li in enumerate(threads_of(text), 1):
            rows.append({
                "page": pid, "kind": p.parent.name, "theme": theme, "n": n,
                "status": status_of(li), "text": strip(li),
                "added": times.get(pid, now), "inbound": len(inc.get(pid, ())),
            })
    return rows


def proper_nouns(s):
    """Capitalised words not at a sentence start: the names a thread is about."""
    out = set()
    for m in re.finditer(r"(?<![.?!:]\s)(?<!^)\b([A-Z][a-z]{3,})\b", s):
        wd = m.group(1).lower()
        if wd not in STOP:
            out.add(wd)
    return out


def score(rows):
    """/expand preference: oldest pages, most-linked pages, threads that other pages echo."""
    if not rows:
        return
    ts = sorted({r["added"] for r in rows})
    age_rank = {t: 1 - i / max(1, len(ts) - 1) for i, t in enumerate(ts)}  # oldest = 1
    max_in = max(r["inbound"] for r in rows) or 1
    names = [proper_nouns(r["text"]) for r in rows]
    common = {}
    for ns in names:
        for x in ns:
            common[x] = common.get(x, 0) + 1
    for r, ns in zip(rows, names):
        # an "echo" = another open thread on another page naming the same rare thing
        echo = {o["page"] for o, ons in zip(rows, names)
                if o["page"] != r["page"] and ns & ons and any(common[x] <= 6 for x in ns & ons)}
        r["echo"] = sorted(echo)
        r["score"] = round(age_rank[r["added"]] + r["inbound"] / max_in + 0.5 * min(len(echo), 2), 2)


def opt(args, name):
    """Value of --name a,b in args (as a set), or None."""
    if name in args:
        i = args.index(name)
        if i + 1 < len(args):
            return set(args[i + 1].split(","))
    return None


def cmd_threads(w, args):
    rows = thread_rows(w)
    want = {"open"} | ({"partial"} if "--partial" in args else set())
    picking = any(a in args for a in ("--next", "--random", "--top"))
    if "--open" in args or picking:
        rows = [r for r in rows if r["status"] in want]
    for flag, key, keep in (("--skip-kind", "kind", False), ("--only-kind", "kind", True),
                            ("--skip-theme", "theme", False), ("--only-theme", "theme", True)):
        vals = opt(args, flag)
        if vals:
            rows = [r for r in rows if (r[key] in vals) == keep]
    if "--random" in args:
        score(rows)  # score the whole pool, then draw one weighted by score
        rows = random.choices(rows, weights=[r["score"] + 0.1 for r in rows]) if rows else []
    elif picking:
        score(rows)
        rows.sort(key=lambda r: -r["score"])
        k = 1
        if "--top" in args:
            v = args[args.index("--top") + 1] if args.index("--top") + 1 < len(args) else "10"
            k = int(v) if v.isdigit() else 10
        rows = rows[:k]
    if not rows:
        print("no threads match")
        return
    if picking:
        for r in rows:
            age = time.strftime("%Y-%m-%d %H:%M", time.localtime(r["added"]))
            echo = f" · echoed by {', '.join(r['echo'][:4])}" if r.get("echo") else ""
            print(f"{r['page']}#{r['n']} · {r['kind']}/{r['theme']} · score {r['score']} · "
                  f"added {age} · {r['inbound']} in{echo}\n    {r['text']}")
        return
    tally = {}
    for r in rows:
        tally[r["status"]] = tally.get(r["status"], 0) + 1
        mark = {"open": "OPEN", "partial": "part", "answered": "done"}[r["status"]]
        print(f"{mark} {r['page']}#{r['n']} ({r['kind']}/{r['theme']}): {r['text']}")
    print("# " + " · ".join(f"{k} {v}" for k, v in sorted(tally.items())))


def trim(s, n=120):
    s = s or ""
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def where(kind, e):
    if kind == "places":
        return f"{e.get('realm') or '-'} {e.get('x')},{e.get('y')}"
    if kind == "events":
        y, c = e.get("year"), "c. " if e.get("approx") else ""
        return f"{c}{-y} BL" if isinstance(y, int) and y < 0 else f"{c}{y} AL"
    if kind == "realms":
        return f"{e.get('kind')} · {e.get('species')}"
    return ""


def cmd_ids(w, args):
    kinds = [a for a in args if a in (*KINDS, "realms", "regions")] or list(KINDS)
    for kind in kinds:
        for e in w.get(kind, []):
            nopage = "" if e.get("page") or kind in ("realms", "regions") else " · NO PAGE"
            label = "person" if kind == "people" else kind[:-1]
            parts = [label, e["id"], e["name"], where(kind, e) + nopage, trim(e.get("summary"))]
            print(" · ".join(x.strip(" ·") for x in parts if x.strip(" ·")))


def cmd_gaps(w, args):
    for kind, e in entries(w):
        if not e.get("page"):
            print(f"{kind} · {e['id']} · {e['name']} · {where(kind, e)} · {trim(e.get('summary'))}")


def cmd_find(w, args):
    words = [a.lower() for a in args if not a.startswith("--")]
    if not words:
        sys.exit("usage: find <words…>")
    phrase = " ".join(words)
    pm = pages()
    hits = []
    allnames = {}
    for kind, e in entries(w, (*KINDS, "realms", "regions")):
        allnames[e["name"].lower()] = e["id"]
        hay = f"{e['id']} {e['name']} {e.get('summary', '')}".lower()
        if all(wd in hay for wd in words):
            hits.append(f"ENTRY {kind} · {e['id']} · {e['name']} · {trim(e.get('summary'), 100)}")
    print("\n".join(hits) or "no entry matches all words")
    # near names: spelling clashes (Vesk vs Vesh, Ommerith vs Omerith)
    tokens = {}
    for name, eid in allnames.items():
        for t in re.findall(r"[a-z'-]{4,}", name):
            tokens.setdefault(t, set()).add(eid)
    close = []
    for wd in words:
        for t in difflib.get_close_matches(wd, tokens, n=6, cutoff=0.75):
            if t != wd:
                close.append(f"{t} ({', '.join(sorted(tokens[t])[:3])})")
    if close:
        print("NEAR NAMES: " + "; ".join(dict.fromkeys(close)))
    # page text: phrase first, else all words in one page
    texthits = []
    for pid, p in pm.items():
        t = strip(re.sub(r"<(head|header|footer|aside)\b.*?</\1>", "", read(p), flags=re.S))
        low = t.lower()
        if phrase in low:
            i = low.index(phrase)
            texthits.append((0, -low.count(phrase), pid, t[max(0, i - 70): i + 90]))
        elif all(wd in low for wd in words):
            i = low.index(words[0])
            texthits.append((1, 0, pid, t[max(0, i - 70): i + 90]))
    texthits.sort()
    lim = 15
    for rank, c, pid, snip in texthits[:lim]:
        tag = f"PHRASE×{-c}" if rank == 0 else "WORDS"
        print(f"{tag} {pid}: …{snip}…")
    if len(texthits) > lim:
        print(f"# +{len(texthits) - lim} more pages")
    if not texthits:
        print("no page text matches")


def render(text):
    t = re.sub(r"<(header|footer)\b.*?</\1>", "", text, flags=re.S)
    t = re.sub(r"<head>.*?</head>", "", t, flags=re.S)
    t = re.sub(r'<a [^>]*href="(?:\.\./)?(?:places|people|events|lore)/([a-z0-9-]+)\.html"[^>]*>(.*?)</a>',
               lambda m: f"{m.group(2)}[{m.group(1)}]" if strip(m.group(2)).lower().replace(" ", "-").strip("-") != m.group(1)
               else f"[{m.group(2)}]", t, flags=re.S)
    t = re.sub(r"<h1>(.*?)</h1>", r"\n# \1\n", t, flags=re.S)
    t = re.sub(r"<h2>(.*?)</h2>", r"\n## \1\n", t, flags=re.S)
    t = re.sub(r"<h3>(.*?)</h3>", r"\n### \1\n", t, flags=re.S)
    t = re.sub(r'<div class="truth">', "\n[TRUTH] ", t)
    t = re.sub(r"<dt>(.*?)</dt>\s*<dd>(.*?)</dd>", r"\1: \2 · ", t, flags=re.S)
    t = re.sub(r"<li>", "\n- ", t)
    t = re.sub(r"</p>|</div>|</aside>", "\n", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = html.unescape(t)
    lines = [re.sub(r"[ \t]+", " ", l).strip().rstrip(" ·") for l in t.splitlines()]
    out, blank = [], False
    for l in lines:
        if not l:
            blank = True
            continue
        if blank and out and not l.startswith("- "):
            out.append("")
        out.append(l)
        blank = False
    return "\n".join(out)


def cmd_page(w, args):
    pm = pages()
    byid = {e["id"]: (k, e) for k, e in entries(w, (*KINDS, "realms", "regions"))}
    for pid in args:
        if pid not in pm:
            k, e = byid.get(pid, (None, None))
            print(f"=== {pid}: no page" + (f" · world.json {k}: {e['name']} · {e.get('summary')}" if e else " · unknown id"))
            close = difflib.get_close_matches(pid, list(pm), n=3)
            if close:
                print("did you mean: " + ", ".join(close))
            continue
        k, e = byid.get(pid, (None, {}))
        meta = f" · links {', '.join(e.get('links', []))}" if e else " · NOT IN world.json"
        print(f"=== {pm[pid].relative_to(ROOT)}{meta}")
        print(render(read(pm[pid])))
        print()


def cmd_links(w, args):
    if not args:
        sys.exit("usage: links <id>")
    pid, pm = args[0], pages()
    inc = inbound(w, pm)
    e = next((e for _, e in entries(w) if e["id"] == pid), {})
    outp = sorted(set(HREF.findall(read(pm[pid])))) if pid in pm else []
    print(f"in  ({len(inc.get(pid, ()))}): {', '.join(sorted(inc.get(pid, ())))}")
    print(f"out world.json: {', '.join(e.get('links', []))}")
    print(f"out page: {', '.join(x for x in outp if x != pid)}")


def _bezier_points(d, step=6):
    """Sample an absolute M/L/C/Q/Z SVG path into a list of points."""
    toks = re.findall(r"[MLCQZ]|-?\d+(?:\.\d+)?", d)
    pts, i, cmd, cur = [], 0, None, (0.0, 0.0)
    while i < len(toks):
        if toks[i] in "MLCQZ":
            cmd = toks[i]
            i += 1
            if cmd == "Z":
                continue
        n = {"M": 2, "L": 2, "C": 6, "Q": 4}[cmd]
        try:
            v = [float(x) for x in toks[i:i + n]]
        except ValueError:
            break
        if len(v) < n:
            break
        i += n
        if cmd in "ML":
            cur = (v[0], v[1])
            pts.append(cur)
            continue
        ctrl = [cur] + [(v[j], v[j + 1]) for j in range(0, n, 2)]
        for k in range(1, step + 1):
            t = k / step
            q = ctrl
            while len(q) > 1:
                q = [((1 - t) * a[0] + t * b[0], (1 - t) * a[1] + t * b[1]) for a, b in zip(q, q[1:])]
            pts.append(q[0])
        cur = ctrl[-1]
    return pts


def terrain():
    """Land polygons, river polylines, lakes and label boxes from index.html."""
    t = (ROOT / "index.html").read_text(encoding="utf-8")
    layer = t[t.index('id="layer-terrain"'):]
    layer = layer[:layer.index("BEGIN:")] if "BEGIN:" in layer else layer  # hand-drawn terrain only
    lands = [_bezier_points(d) for d in re.findall(r'<path[^>]* d="([^"]+Z)"[^>]*fill="#e2d3ae"', layer)]
    rivers = [_bezier_points(d) for d in re.findall(r'<path id="r-[^"]+" d="([^"]+)"', layer)]
    lakes = [tuple(float(x) for x in m) for m in
             re.findall(r'<ellipse cx="([\d.]+)" cy="([\d.]+)" rx="([\d.]+)" ry="([\d.]+)" fill="#8fa39b"', layer)]
    boxes = []
    for a, b, name in (("BEGIN:labels", "END:labels", "labels"), ("BEGIN:markers", "END:markers", "markers")):
        if a in t:
            blk = t[t.index(a):t.index(b)]
            for m in re.finditer(r'<text x="([\d.]+)" y="([\d.]+)" font-size="([\d.]+)"[^>]*?(?:text-anchor="(\w+)")?[^>]*>([^<]*)<', blk):
                x, y, fs = float(m.group(1)), float(m.group(2)), float(m.group(3))
                wdt = len(m.group(5)) * fs * 0.55
                x0 = {"middle": x - wdt / 2, "end": x - wdt}.get(m.group(4), x)
                boxes.append((x0, y - fs, x0 + wdt, y + 3, m.group(5)))
    return lands, rivers, lakes, boxes


def _inside(pt, poly):
    x, y, c = pt[0], pt[1], False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def _dline(pt, pts):
    return min(((pt[0] - a) ** 2 + (pt[1] - b) ** 2) ** 0.5 for a, b in pts) if pts else 9e9


def _dbox(pt, b):
    dx = max(b[0] - pt[0], 0, pt[0] - b[2])
    dy = max(b[1] - pt[1], 0, pt[1] - b[3])
    return (dx * dx + dy * dy) ** 0.5


def realm_at(x, y):
    for realm in ("elunmir", "khaurath", "marchlands", "ostrenn", "varre"):
        x0, y0, x1, y1 = BOUNDS[realm]
        if x0 <= x <= x1 and y0 <= y <= y1:
            return realm
    return "-"


def probe(x, y, w, ter):
    lands, rivers, lakes, boxes = ter
    pt = (x, y)
    land = any(_inside(pt, p) for p in lands)
    coast = min((_dline(pt, p) for p in lands), default=9e9)
    river = min((_dline(pt, r) for r in rivers), default=9e9)
    lake = min((((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) ** 0.5 for cx, cy, rx, ry in lakes) if lakes else 9
    near = sorted((((x - p["x"]) ** 2 + (y - p["y"]) ** 2) ** 0.5, f"{p['id']}({p.get('realm') or '-'})")
                  for p in w["places"] if "x" in p)
    label = min(((_dbox(pt, b), b[4]) for b in boxes), default=(9e9, ""))
    return {"land": land, "coast": coast, "river": river, "lake": lake, "near": near, "label": label}


def cmd_spots(w, args):
    """spots [realm]  ·  spots --check X Y"""
    ter = terrain()
    if "--check" in args:
        i = args.index("--check")
        x, y = float(args[i + 1]), float(args[i + 2])
        r = probe(x, y, w, ter)
        ok = r["land"] and r["coast"] >= 15 and r["river"] >= 15 and r["lake"] > 1.4 and r["label"][0] >= 12 \
            and r["near"][0][0] >= 30
        print(f"{x:g},{y:g} · realm by bounds {realm_at(x, y)} · {'on land' if r['land'] else 'IN THE SEA'} · "
              f"coast {int(r['coast'])} · river {int(r['river'])} · nearest label {int(r['label'][0])} ({r['label'][1]})")
        print("nearest places: " + ", ".join(f"{pid} {int(d)}" for d, pid in r["near"][:5]))
        print("OK" if ok else "NOT OK: needs land, coast/river >= 15, off the Mere, label >= 12, place >= 30")
        return
    want = args[0] if args else None
    res = []
    for realm, (x0, y0, x1, y1) in BOUNDS.items():
        if want and realm != want:
            continue
        for x in range(x0 + 20, x1 - 19, 20):
            for y in range(y0 + 20, y1 - 19, 20):
                r = probe(x, y, w, ter)
                if not r["land"] or r["coast"] < 25 or r["river"] < 25 or r["lake"] < 1.6 or r["label"][0] < 25:
                    continue
                res.append((min(r["near"][0][0], r["label"][0] + 30), realm, x, y, r["near"][0][1]))
    res.sort(reverse=True)
    taken = []
    for d, realm, x, y, nid in res:
        if all(abs(x - a) + abs(y - b) > 160 for a, b in taken):
            taken.append((x, y))
            print(f"{realm} {x},{y} · nearest place {nid} {int(d)}")
        if len(taken) >= 8:
            break
    print("# on land, >=25 from coast, rivers, the Mere and labels. Verify a final pick: spots --check X Y")


COMMANDS = {"canon": cmd_canon, "threads": cmd_threads, "ids": cmd_ids, "gaps": cmd_gaps,
            "find": cmd_find, "page": cmd_page, "links": cmd_links, "spots": cmd_spots}


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print(__doc__.strip())
        sys.exit(1)
    COMMANDS[sys.argv[1]](load_world(), sys.argv[2:])


if __name__ == "__main__":
    main()
