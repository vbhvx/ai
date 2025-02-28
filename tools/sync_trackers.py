"""Sync LEARNING-PROGRESS.md and INDEX.md from the topic files on disk (the source of truth).
Run from project root:  python3 -I tools/sync_trackers.py
- Reads each docs/NN-*/NN.M-*.md: **Status:**, **Last updated:**, ticked checklist items.
- Rewrites only: topic rows' 'Subtopics covered', 'Doc status', 'Updated' columns (the Mastery column is yours and is preserved),
  section rows' 'Doc status', the summary table, and INDEX.md status markers.
"""
import re, glob, datetime

TODAY = datetime.date.today().isoformat()
MARK = {"Not started": "⬜", "Drafted": "🟨", "Verified": "✅"}

topics = {}
for f in sorted(glob.glob("docs/*/[0-9][0-9].[0-9]*-*.md")):
    num = re.match(r".*/(\d\d\.\d+)-", f).group(1)
    t = open(f).read()
    status = re.search(r"\*\*Status:\*\* ([A-Za-z ]+?)\s{2,}|\*\*Status:\*\* ([A-Za-z ]+)$", t, re.M)
    status = (status.group(1) or status.group(2)).strip()
    upd = re.search(r"\*\*Last updated:\*\* (\S+)", t).group(1)
    items = re.findall(r"^- \[( |x)\] `S" + re.escape(num) + r"\.\d\d`", t, re.M)
    topics[num] = dict(status=status, upd=upd, done=sum(i == "x" for i in items), total=len(items))

# ---- LEARNING-PROGRESS.md ----
p = "LEARNING-PROGRESS.md"
lines = open(p).read().split("\n")
out = []
for ln in lines:
    m = re.match(r"^\| (\d\d\.\d+) \| (\[.*?\]\(.*?\)) \| \d+/\d+ \| [^|]+ \| ([^|]+) \| [^|]+ \|$", ln)
    if m and m.group(1) in topics:
        t = topics[m.group(1)]
        upd = t["upd"] if t["status"] != "Not started" else "—"
        ln = f"| {m.group(1)} | {m.group(2)} | {t['done']}/{t['total']} | {t['status']} | {m.group(3).strip()} | {upd} |"
    m = re.match(r"^\| (\[(\d\d)\. .*?\]\(.*?\)) \| (\d+) \| (\d+) \| (\d+) \| [^|]+ \|$", ln)
    if m:
        sec = [v for k, v in topics.items() if k.startswith(m.group(2) + ".")]
        if all(v["status"] == "Verified" for v in sec): st = "Verified"
        elif any(v["status"] != "Not started" for v in sec): st = "In progress"
        else: st = "Not started"
        ln = f"| {m.group(1)} | {m.group(3)} | {m.group(4)} | {m.group(5)} | {st} |"
    out.append(ln)
text = "\n".join(out)
secs = {}
for k, v in topics.items(): secs.setdefault(k[:2], []).append(v)
n_sec_v = sum(all(v["status"] == "Verified" for v in s) for s in secs.values())
n_top_v = sum(v["status"] == "Verified" for v in topics.values())
n_done = sum(v["done"] for v in topics.values()); n_all = sum(v["total"] for v in topics.values())
text = re.sub(r"\| Sections verified \| .*? \|", f"| Sections verified | {n_sec_v} / {len(secs)} |", text)
text = re.sub(r"\| Topics verified \| .*? \|", f"| Topics verified | {n_top_v} / {len(topics)} |", text)
text = re.sub(r"\| Subtopics covered \| .*? \|", f"| Subtopics covered | {n_done} / {n_all} |", text)
text = re.sub(r"\| Last updated \| .*? \|", f"| Last updated | {TODAY} |", text)
open(p, "w").write(text)

# ---- INDEX.md ----
p = "INDEX.md"
text = open(p).read()
def mark(m):
    return f"- {MARK.get(topics[m.group(2)]['status'], '⬜')} [{m.group(2)}"
text = re.sub(r"^- (⬜|🟨|✅) \[(\d\d\.\d+)", mark, text, flags=re.M)
open(p, "w").write(text)
print(f"synced: {n_sec_v}/{len(secs)} sections, {n_top_v}/{len(topics)} topics verified, {n_done}/{n_all} subtopics")
