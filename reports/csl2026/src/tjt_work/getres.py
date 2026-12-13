import json,sys
# extract the result of the last impect_analyze tool call whose input code contains marker
marker=sys.argv[1]; out=sys.argv[2]
L=[json.loads(l) for l in open('/root/.claude/projects/-home-user-gdp-dashboard/0f6cbd63-e617-595d-99be-ce0a12423e8b.jsonl')]
ids={}
for x in L:
    m=x.get('message',{}); c=m.get('content') if isinstance(m,dict) else None
    if isinstance(c,list):
        for b in c:
            if isinstance(b,dict) and b.get('type')=='tool_use' and 'impect' in b.get('name','') and marker in json.dumps(b.get('input',{})):
                ids[b['id']]=1
res=None
for x in L:
    m=x.get('message',{}); c=m.get('content') if isinstance(m,dict) else None
    if isinstance(c,list):
        for b in c:
            if isinstance(b,dict) and b.get('type')=='tool_result' and b.get('tool_use_id') in ids:
                cc=b['content']; t=cc if isinstance(cc,str) else ''.join(i.get('text','') for i in cc if isinstance(i,dict))
                res=t
open(out,'w').write(res); print(len(res))
