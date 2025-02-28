"""Generate scaffolding for AI Engineering knowledge base from inv.json."""
import json, re, sys, os, datetime

inv_path, root = sys.argv[1], sys.argv[2]
secs = json.load(open(inv_path))
TODAY = datetime.date.today().isoformat()
SRC = "SOURCE/AI-KNOWLEDGE-BASE.md"
TITLE = "AI Engineering Knowledge Base"

def slug(s):
    s = s.lower().replace("&", "and").replace("/", " ")
    s = re.sub(r"\(.*?\)", "", s)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:60].rstrip("-")

PREREQS = {
    "00": [], "01": ["00"], "02": ["01"], "03": ["02"], "04": ["01", "02"],
    "05": ["04"], "06": ["02", "05"], "07": ["06"], "08": ["06", "07"],
    "09": ["05", "06", "07"], "10": ["02", "03", "06"], "11": ["02", "10"],
    "12": ["05", "06", "07", "08", "09", "10"], "13": ["09", "10", "12"],
}
STAGES = [
    ("2", ["00", "01", "02"]), ("3", ["03", "04"]), ("4", ["05", "06"]),
    ("5", ["07", "08"]), ("6", ["09", "10", "11"]), ("7", ["12", "13"]),
]
OVERLAPS = [
    ("KV cache & prompt prefix caching", "10.1", ["02.3", "06.2", "10.2"]),
    ("Hybrid retrieval & RRF", "04.1", ["05.2"]),
    ("Retrieval & generation evaluation metrics", "09.2", ["01.1", "05.4"]),
    ("Prompt injection & untrusted input defense", "08.2", ["07.3"]),
    ("Sandboxed execution & repair loops", "08.1", ["08.3", "12.3"]),
    ("Token rate limiting & cost modeling", "10.3", ["06.3", "09.3"]),
]

ALLTOPICS = {t["num"]: (s, t) for s in secs for t in s["topics"]}
for c, canon, others in OVERLAPS:
    for x in [canon] + others:
        assert x in ALLTOPICS, (c, x)

def sec_dir(s): return f"docs/{s['num']}-{slug(s['title'])}"
def topic_file(s, t): return f"{sec_dir(s)}/{t['num']}-{slug(t['title'])}.md"
def sub_id(t, i): return f"S{t['num']}.{i:02d}"
def rel(from_file, to_file):
    return os.path.relpath(os.path.join(root, to_file), os.path.dirname(os.path.join(root, from_file)))

FORCE = os.environ.get("FORCE") == "1"
def write(path, text, protect=False, once=False):
    p = os.path.join(root, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if once and os.path.exists(p) and not FORCE: return
    if protect and os.path.exists(p) and "**Status:** Not started" not in open(p).read(): return
    open(p, "w").write(text)

totals = dict(sections=len(secs), topics=sum(len(s["topics"]) for s in secs),
              subs=sum(len(t["subs"]) for s in secs for t in s["topics"]))

for s in secs:
    for t in s["topics"]:
        f = topic_file(s, t)
        canon_here = [c for c, canon, o in OVERLAPS if canon == t["num"]]
        linked = [(c, canon) for c, canon, o in OVERLAPS if t["num"] in o]
        L = [f"# {t['num']} {t['title']}", "",
             f"> **Section:** [{s['num']}. {s['title']}](README.md)  ",
             f"> **Source:** `{SRC}` line {t['line']}  ",
             f"> **Status:** Not started  ",
             f"> **Subtopics:** {len(t['subs'])}  ",
             f"> **Last updated:** {TODAY}", ""]
        if canon_here or linked:
            L += ["## Cross-references", ""]
            for c in canon_here: L.append(f"- **Canonical home** for: {c} (other sections link here)")
            for c, canon in linked:
                cs, ct = ALLTOPICS[canon]
                L.append(f"- {c} → deep dive in [{canon} {ct['title']}]({rel(f, topic_file(cs, ct))}); cover here only in this section's context")
            L.append("")
        L += ["## Source coverage checklist", "",
              "Each item must be covered under its own heading before this topic is marked Verified.", ""]
        for i, u in enumerate(t["subs"], 1):
            L.append(f"- [ ] `{sub_id(t, i)}` {u['title']}")
        L += ["", "---", "", "_Content not yet written. Structure: see [topic template]("
              + rel(f, "_templates/topic-template.md") + ")._", ""]
        write(f, "\n".join(L), protect=True)

for s in secs:
    d = sec_dir(s); f = f"{d}/README.md"
    stage = next(n for n, ss in STAGES if s["num"] in ss)
    L = [f"# {s['num']}. {s['title']}", "",
         f"**Stage:** {stage} · **Topics:** {len(s['topics'])} · **Subtopics:** {sum(len(t['subs']) for t in s['topics'])} · **Source line:** {s['line']}", ""]
    pre = PREREQS[s["num"]]
    if pre:
        L.append("**Prerequisites:** " + ", ".join(
            f"[{p}. {secs[int(p)]['title']}]({rel(f, sec_dir(secs[int(p)]) + '/README.md')})" for p in pre))
        L.append("")
    L += ["## Topics", "", "| ID | Topic | Subtopics |", "|---|---|---|"]
    for t in s["topics"]:
        L.append(f"| {t['num']} | [{t['title']}]({os.path.basename(topic_file(s, t))}) | {len(t['subs'])} |")
    L += ["", f"[← Master index]({rel(f, 'INDEX.md')})", ""]
    write(f, "\n".join(L), once=True)

L = ["# Topic Inventory", "",
     f"Generated from `{SRC}` on {TODAY}.", "",
     "| Level | Count |", "|---|---|",
     f"| Sections | {totals['sections']} |", f"| Topics | {totals['topics']} |", f"| Subtopics | {totals['subs']} |", "",
     "## Per-section totals", "", "| Section | Title | Topics | Subtopics |", "|---|---|---|---|"]
for s in secs:
    L.append(f"| S{s['num']} | {s['title']} | {len(s['topics'])} | {sum(len(t['subs']) for t in s['topics'])} |")
L += [""]
for s in secs:
    L += [f"## S{s['num']} — {s['title']}", "", f"Source line {s['line']} · Folder: `{sec_dir(s)}/`", ""]
    for t in s["topics"]:
        L += [f"### S{t['num']} — {t['title']}", "", f"Source line {t['line']} · File: [`{os.path.basename(topic_file(s, t))}`]({topic_file(s, t)})", ""]
        for i, u in enumerate(t["subs"], 1):
            L.append(f"- `{sub_id(t, i)}` {u['title']} _(L{u['line']})_")
        L.append("")
write("TOPIC-INVENTORY.md", "\n".join(L), once=True)

L = ["# Learning Progress", "",
     "## Summary", "", "| Metric | Value |", "|---|---|",
     f"| Sections verified | 0 / {totals['sections']} |",
     f"| Topics verified | 0 / {totals['topics']} |",
     f"| Subtopics covered | 0 / {totals['subs']} |",
     f"| Last updated | {TODAY} |", "",
     "## By section", "", "| Section | Stage | Topics | Subtopics | Doc status |", "|---|---|---|---|---|"]
for s in secs:
    stage = next(n for n, ss in STAGES if s["num"] in ss)
    L.append(f"| [{s['num']}. {s['title']}]({sec_dir(s)}/README.md) | {stage} | {len(s['topics'])} | {sum(len(t['subs']) for t in s['topics'])} | Not started |")
L += ["", "## By topic", "", "| ID | Topic | Subtopics covered | Doc status | Mastery | Updated |", "|---|---|---|---|---|---|"]
for s in secs:
    for t in s["topics"]:
        L.append(f"| {t['num']} | [{t['title']}]({topic_file(s, t)}) | 0/{len(t['subs'])} | Not started | Not started | — |")
L.append("")
write("LEARNING-PROGRESS.md", "\n".join(L), once=True)

L = [f"# {TITLE} — Master Index", "",
     f"{totals['sections']} sections · {totals['topics']} topics · {totals['subs']} subtopics. Status markers: ⬜ not started · 🟨 drafted · ✅ verified.", "",
     "**Project files:** [Roadmap Study Notes](roadmap/README.md) · [Execution plan](EXECUTION-PLAN.md) · [Topic inventory](TOPIC-INVENTORY.md) · [Progress](LEARNING-PROGRESS.md) · [Next session](NEXT-SESSION.md) · [Research backlog](RESEARCH-BACKLOG.md) · [Template](_templates/topic-template.md)", ""]
for s in secs:
    L.append(f"## [{s['num']}. {s['title']}]({sec_dir(s)}/README.md)")
    L.append("")
    for t in s["topics"]:
        L.append(f"- ⬜ [{t['num']} {t['title']}]({topic_file(s, t)})")
    L.append("")
write("INDEX.md", "\n".join(L), once=True)

L = ["# Execution Plan", "", f"_Generated {TODAY} from `{SRC}`._", "",
     "## 1. Audit result", "",
     f"- **{totals['sections']} sections, {totals['topics']} topics, {totals['subs']} subtopics.**", "",
     "## 2. Sections", "", "| # | Section | Topics | Subtopics | Prereqs | Stage | Folder |", "|---|---|---|---|---|---|---|"]
for s in secs:
    stage = next(n for n, ss in STAGES if s["num"] in ss)
    L.append(f"| {s['num']} | {s['title']} | {len(s['topics'])} | {sum(len(t['subs']) for t in s['topics'])} | {', '.join(PREREQS[s['num']]) or '—'} | {stage} | [`{sec_dir(s)}/`]({sec_dir(s)}/README.md) |")
L += ["", "## 3. Overlap map (canonical homes)", "", "| Concept | Canonical topic | Also appears in |", "|---|---|---|"]
for c, canon, others in OVERLAPS:
    L.append(f"| {c} | {canon} | {', '.join(others)} |")
L += ["", "## 4. Stages", "", "| Stage | Sections | Topics | Subtopics | Status |", "|---|---|---|---|---|",
      f"| 1 | Audit, structure, trackers | — | — | ✅ Done {TODAY} |"]
for n, ss in STAGES:
    tt = sum(len(secs[int(x)]["topics"]) for x in ss)
    su = sum(len(t["subs"]) for x in ss for t in secs[int(x)]["topics"])
    L.append(f"| {n} | {', '.join(ss)} | {tt} | {su} | Not started |")
L.append("")
write("EXECUTION-PLAN.md", "\n".join(L), once=True)
print("ok", totals)
