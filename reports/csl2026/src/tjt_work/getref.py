import json,sys,re
# join all tool_result pages containing the given impect result reference; write parsed result JSON
ref=sys.argv[1]; out=sys.argv[2]
pages={}
for l in open('/root/.claude/projects/-home-user-gdp-dashboard/0f6cbd63-e617-595d-99be-ce0a12423e8b.jsonl'):
    x=json.loads(l); m=x.get('message',{}); c=m.get('content') if isinstance(m,dict) else None
    if not isinstance(c,list): continue
    for b in c:
        if isinstance(b,dict) and b.get('type')=='tool_result':
            cc=b['content']; t=cc if isinstance(cc,str) else ''.join(i.get('text','') for i in cc if isinstance(i,dict))
            if ref in t:
                mm=re.match(r'\[Page (\d+) of (\d+)',t)
                pages[int(mm.group(1)) if mm else 1]=t
txt=''
for k in sorted(pages):
    lines=pages[k].split('\n')
    lines=[s for s in lines if not s.startswith('[Page') and not s.startswith('[End of page')]
    txt+='\n'.join(lines)
d=json.loads(txt)
json.dump(d['result'],open(out,'w'),ensure_ascii=False)
print(sorted(pages), list(d['result'].keys())[:50])
