"""Knowledge-base integrity check. Run from project root:
    python3 -I tools/check_kb.py"""
import os, re, sys, glob, subprocess, json, tempfile

SRC = "SOURCE/AI-KNOWLEDGE-BASE.md"
fail = []

with tempfile.TemporaryDirectory() as tmpdir:
    tmp = os.path.join(tmpdir, "inv.json")
    subprocess.run([sys.executable, "-I", "tools/audit_source.py", SRC, tmp], check=True, capture_output=True)
    secs = json.load(open(tmp))
n_t = sum(len(s["topics"]) for s in secs)
n_s = sum(len(t["subs"]) for s in secs for t in s["topics"])
inv = open("TOPIC-INVENTORY.md").read()
for label, n in (("Sections", len(secs)), ("Topics", n_t), ("Subtopics", n_s)):
    if f"| {label} | {n} |" not in inv:
        fail.append(f"TOPIC-INVENTORY {label} count != source ({n})")

progress = []
for s in secs:
    for t in s["topics"]:
        files = glob.glob(f"docs/{s['num']}-*/{t['num']}-*.md")
        if len(files) != 1:
            fail.append(f"{t['num']}: expected 1 file, found {files}"); continue
        text = open(files[0]).read()
        items = re.findall(r"^- \[( |x)\] `S" + re.escape(t["num"]) + r"\.(\d\d)` (.+)$", text, re.M)
        titles = [u["title"] for u in t["subs"]]
        if [i[2].strip() for i in items] != titles:
            fail.append(f"{t['num']}: checklist does not match source subtopics")
        status = re.search(r"\*\*Status:\*\* ([A-Za-z ]+)", text)
        progress.append((t["num"], sum(i[0] == "x" for i in items), len(titles), status.group(1).strip() if status else "?"))

link_re = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")
n_links = 0
for f in glob.glob("**/*.md", recursive=True):
    if f.startswith(("SOURCE/", "_templates/")): continue
    body = re.sub(r"^```.*?^```", "", open(f).read(), flags=re.S | re.M)
    for m in link_re.finditer(body):
        target = m.group(1)
        if re.match(r"^[a-z]+:", target): continue
        n_links += 1
        if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(f), target))):
            fail.append(f"broken link in {f}: {target}")

lint = subprocess.run([sys.executable, "-I", "tools/lint_mermaid.py"], capture_output=True, text=True)
if lint.returncode != 0:
    fail += [l for l in lint.stdout.splitlines() if "issue(s)" not in l]

done = sum(p[1] for p in progress)
print(f"source: {len(secs)} sections, {n_t} topics, {n_s} subtopics")
print(f"links checked: {n_links}")
print(f"subtopics ticked: {done}/{n_s}")
for p in progress:
    if p[1] or p[3] != "Not started":
        print(f"  {p[0]}: {p[1]}/{p[2]} [{p[3]}]")
if fail:
    print("\nFAILURES:"); [print(" -", x) for x in fail]; sys.exit(1)
print("ALL CHECKS PASSED")
