import re, sys, json
src = sys.argv[1]
sec_re = re.compile(r'^(\d{2})\. (.+)$'); top_re = re.compile(r'^(\d{2})\.(\d+) (.+)$'); sub_re = re.compile(r'^- (.+)$')
secs=[]; issues=[]
for n,line in enumerate(open(src,encoding='utf-8'),1):
    line=line.rstrip('\n')
    if not line.strip(): continue
    if m:=top_re.match(line):
        if m[1]!=secs[-1]['num']: issues.append(f"L{n}: topic {m[1]}.{m[2]} under section {secs[-1]['num']}")
        secs[-1]['topics'].append(dict(num=f"{m[1]}.{m[2]}",title=m[3],line=n,subs=[]))
    elif m:=sec_re.match(line):
        secs.append(dict(num=m[1],title=m[2],line=n,topics=[]))
    elif m:=sub_re.match(line):
        secs[-1]['topics'][-1]['subs'].append(dict(title=m[1],line=n))
    else: issues.append(f"L{n}: unparsed: {line}")
# numbering continuity
for i,s in enumerate(secs):
    if int(s['num'])!=i: issues.append(f"section numbering gap at {s['num']}")
    for j,t in enumerate(s['topics'],1):
        if t['num']!=f"{s['num']}.{j}": issues.append(f"topic numbering gap at {t['num']}")
nt=sum(len(s['topics']) for s in secs); ns=sum(len(t['subs']) for s in secs for t in s['topics'])
print("sections",len(secs),"topics",nt,"subtopics",ns); print("issues",issues)
for s in secs: print(s['num'],len(s['topics']),sum(len(t['subs']) for t in s['topics']), s['title'])
json.dump(secs,open(sys.argv[2],'w'),indent=1)
