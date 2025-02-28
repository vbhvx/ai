"""Heuristic Mermaid lint (no renderer needed). Run from project root: python3 -I tools/lint_mermaid.py
Flags flowchart node labels that are NOT quoted but contain characters that break Mermaid's parser:
( ) ; & { } [ ] # |  — fix by quoting:  A["label (with parens)"].
Also flags any ";" in sequence/state diagrams (statement separator there)."""
import re, glob, sys
bad = 0
node = re.compile(r'\b[A-Za-z_][\w-]*\s*(\[(?!["\[(/\\])([^\]\n]*)\]|\{(?!")([^}\n]*)\}|\((?![("\[])([^)\n]*)\))')
files = sorted(glob.glob("docs/**/*.md", recursive=True) + glob.glob("roadmap/**/*.md", recursive=True))
for f in files:
    text = open(f).read()
    for m in re.finditer(r"```mermaid\n(.*?)```", text, re.S):
        block = m.group(1)
        start = text[:m.start()].count("\n") + 2
        if not block.lstrip().startswith(("flowchart", "graph")):
            for i, line in enumerate(block.split("\n")):
                if ";" in line: bad += 1; print(f"{f}:{start+i}: semicolon in non-flowchart diagram: {line.strip()}")
            continue
        for i, line in enumerate(block.split("\n")):
            for n in node.finditer(line):
                label = next(g for g in n.groups()[1:] if g is not None)
                if re.search(r'[();&{}#|]', label):
                    bad += 1; print(f"{f}:{start+i}: unquoted label with special chars: {n.group(1)}")
print(f"{bad} issue(s)"); sys.exit(1 if bad else 0)
